#!/usr/bin/env python3
"""
Stage D (D1): Human Colour-Analyst Review Importer & Gate (`tools/apply_review.py`).
Reads a returned `.csv` or `.xlsx` review sheet (standard-library XML reader — zero third-party deps),
validates every rating and suggested hex/name (running Task A1 `validate_color_name` on every
suggested name and enforcing `C* <= 20` on new neutrals), applies approved changes to
`master_16_seasons.json` (and `data/season_guides.json` if Sheet 2 is present in `.xlsx`),
sets `review_status` to `"approved"` or `"changes_requested"`, and writes `internal/review_log.md`.

With `--require-review`, exits non-zero (`1`) if any colour or guide still has `review_status != "approved"`.
"""
from __future__ import annotations

import argparse
import csv
import json
import re
import sys
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path
from typing import Dict, List, Set, Tuple

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))

from color_names import compute_color_metrics, validate_color_name  # noqa: E402
from color_science import best_label_color  # noqa: E402

HEX_RE = re.compile(r"^#[0-9A-Fa-f]{6}$")
NS_MAIN = {"s": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}


def _col_letters_to_idx0(cell_ref: str) -> int:
    letters = "".join(ch for ch in cell_ref if ch.isalpha()).upper()
    idx = 0
    for ch in letters:
        idx = idx * 26 + (ord(ch) - 64)
    return max(0, idx - 1)


def _read_xlsx_sheets(xlsx_path: Path) -> Dict[str, List[List[str]]]:
    sheets_out: Dict[str, List[List[str]]] = {}
    with zipfile.ZipFile(xlsx_path, "r") as zf:
        shared_strings: List[str] = []
        if "xl/sharedStrings.xml" in zf.namelist():
            sst = ET.fromstring(zf.read("xl/sharedStrings.xml"))
            for si in sst.findall("s:si", NS_MAIN):
                shared_strings.append("".join(t.text or "" for t in si.findall(".//s:t", NS_MAIN)))

        wb = ET.fromstring(zf.read("xl/workbook.xml"))
        rels = ET.fromstring(zf.read("xl/_rels/workbook.xml.rels"))
        rel_map = {r.attrib["Id"]: r.attrib["Target"].lstrip("/") for r in rels}

        for sh in wb.findall(".//s:sheet", NS_MAIN):
            name = sh.attrib["name"]
            rid = sh.attrib.get("{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id", "")
            target = rel_map.get(rid, "")
            if not target.startswith("xl/"):
                target = f"xl/{target}"
            if target not in zf.namelist():
                continue
            ws = ET.fromstring(zf.read(target))
            rows_list: List[List[str]] = []
            for row_el in ws.findall(".//s:sheetData/s:row", NS_MAIN):
                cells_dict: Dict[int, str] = {}
                max_c = -1
                for c_el in row_el.findall("s:c", NS_MAIN):
                    c_idx = _col_letters_to_idx0(c_el.attrib.get("r", "A1"))
                    max_c = max(max_c, c_idx)
                    c_type = c_el.attrib.get("t", "")
                    val = ""
                    if c_type == "inlineStr":
                        val = "".join(t.text or "" for t in c_el.findall(".//s:t", NS_MAIN))
                    elif c_type == "s":
                        v_txt = c_el.findtext("s:v", default="", namespaces=NS_MAIN)
                        if v_txt.isdigit() and int(v_txt) < len(shared_strings):
                            val = shared_strings[int(v_txt)]
                    else:
                        val = c_el.findtext("s:v", default="", namespaces=NS_MAIN)
                    cells_dict[c_idx] = val.strip()
                if max_c >= 0:
                    rows_list.append([cells_dict.get(i, "") for i in range(max_c + 1)])
            sheets_out[name] = rows_list
    return sheets_out


def load_review_rows(input_path: Path) -> Tuple[List[Dict[str, str]], List[Dict[str, str]]]:
    if input_path.suffix.lower() == ".csv":
        with open(input_path, "r", encoding="utf-8-sig", newline="") as f:
            return list(csv.DictReader(f)), []

    if input_path.suffix.lower() == ".xlsx":
        sheets = _read_xlsx_sheets(input_path)
        pal_raw = sheets.get("Palette Review (640)", [])
        guides_raw = sheets.get("Guides Review (16)", [])

        def _to_dicts(rows: List[List[str]]) -> List[Dict[str, str]]:
            if not rows:
                return []
            hdr = rows[0]
            out = []
            for r in rows[1:]:
                padded = r + [""] * max(0, len(hdr) - len(r))
                out.append({hdr[i]: padded[i] for i in range(len(hdr))})
            return out

        return _to_dicts(pal_raw), _to_dicts(guides_raw)

    raise ValueError(f"Unsupported review file extension: {input_path.suffix} (use .csv or .xlsx)")


def apply_review(
    seasons: List[Dict],
    guides: Dict,
    palette_rows: List[Dict[str, str]],
    guide_rows: List[Dict[str, str]],
) -> List[str]:
    """Validate and apply reviewer decisions in-place; return markdown log lines."""
    by_season = {s["season_name"]: s for s in seasons}
    log_entries: List[str] = []

    # Build lookup of existing names (excluding rows that are about to be renamed)
    all_current_names: Dict[Tuple[str, str, int], str] = {}
    for s in seasons:
        sn = s["season_name"]
        for grp in ("core_colors", "extended_core_colors", "accent_colors", "power_neutrals", "avoid_colors"):
            for idx, sw in enumerate(s.get(grp, [])):
                all_current_names[(sn, grp, idx)] = sw["name"].strip().lower()

    # Track per-(season, group) cursor in order
    cursors: Dict[Tuple[str, str], int] = {}

    for r_num, row in enumerate(palette_rows, start=2):
        sname = row.get("season", "").strip()
        grp = row.get("group", "").strip()
        if not sname or not grp:
            continue
        if sname not in by_season:
            raise ValueError(f"Row {r_num}: unknown season {sname!r}")
        s_obj = by_season[sname]
        arr = s_obj.get(grp)
        if not isinstance(arr, list):
            raise ValueError(f"Row {r_num}: unknown group {grp!r} on {sname}")

        idx = cursors.get((sname, grp), 0)
        cursors[(sname, grp)] = idx + 1
        if idx >= len(arr):
            raise ValueError(f"Row {r_num}: too many rows for {sname}.{grp}")

        sw = arr[idx]
        belongs = row.get("Belongs to this season (Yes/No/Unsure)", "").strip().title()
        name_fits = row.get("Name fits colour (Yes/No)", "").strip().title()
        sug_hex = row.get("Suggested hex", "").strip().upper()
        sug_name = row.get("Suggested name", "").strip()
        comment = row.get("Comment", "").strip()

        if belongs and belongs not in ("Yes", "No", "Unsure"):
            raise ValueError(f"Row {r_num}: invalid 'Belongs to this season' value {belongs!r}")
        if name_fits and name_fits not in ("Yes", "No"):
            raise ValueError(f"Row {r_num}: invalid 'Name fits colour' value {name_fits!r}")

        target_hex = sw["hex"].upper()
        target_name = sw["name"]
        changed = False

        if sug_hex:
            if not HEX_RE.match(sug_hex):
                raise ValueError(f"Row {r_num}: invalid Suggested hex {sug_hex!r}")
            if best_label_color(sug_hex)[1] < 4.5:
                raise ValueError(f"Row {r_num}: Suggested hex {sug_hex} fails WCAG 4.5:1 label contrast")
            if grp == "power_neutrals" and idx >= 6 and compute_color_metrics(sug_hex).lab_C > 20.0:
                raise ValueError(f"Row {r_num}: Suggested new neutral hex {sug_hex} exceeds C* <= 20")
            target_hex = sug_hex
            changed = True

        if sug_name:
            if len(sug_name) > 28 or re.search(r"\d", sug_name):
                raise ValueError(f"Row {r_num}: Suggested name {sug_name!r} must be <= 28 chars with no digits")
            other_names: Set[str] = {
                v for k, v in all_current_names.items() if k != (sname, grp, idx)
            }
            if sug_name.lower() in other_names:
                raise ValueError(f"Row {r_num}: Suggested name {sug_name!r} duplicates an existing palette name")
            target_name = sug_name
            changed = True

        # Always run Task A1 validator on any changed hex or name!
        if changed:
            vres = validate_color_name(target_name, target_hex)
            if not vres.passed:
                raise ValueError(
                    f"Row {r_num}: Suggested ({target_name!r}, {target_hex}) failed A1 validator: {'; '.join(vres.reasons)}"
                )
            old_desc = f"{sw['name']} ({sw['hex']})"
            sw["name"] = target_name
            sw["hex"] = target_hex
            all_current_names[(sname, grp, idx)] = target_name.lower()
            sw["review_status"] = "approved"
            log_entries.append(f"- **UPDATED & APPROVED** `{sname}` `{grp}[{idx}]`: {old_desc} -> **{target_name} ({target_hex})** {f'— {comment}' if comment else ''}")
        elif belongs == "Yes" and name_fits == "Yes":
            if "review_status" in sw:
                sw["review_status"] = "approved"
            log_entries.append(f"- **APPROVED** `{sname}` `{grp}[{idx}]`: {sw['name']} (`{sw['hex']}`)")
        elif belongs in ("No", "Unsure") or name_fits == "No":
            sw["review_status"] = "changes_requested"
            log_entries.append(
                f"- **CHANGES REQUESTED** `{sname}` `{grp}[{idx}]`: {sw['name']} (`{sw['hex']}`) "
                f"[Belongs={belongs or '-'}, NameFits={name_fits or '-'}] {f'— {comment}' if comment else ''}"
            )

    # Process Guides Review (16) if provided
    if guide_rows and guides:
        decisions_by_season: Dict[str, List[str]] = {}
        for gr in guide_rows:
            gsn = gr.get("season", "").strip()
            dec = gr.get("Decision (Approve/Change/Remove)", "").strip().title()
            gcmt = gr.get("Comment", "").strip()
            gsec = gr.get("guide_section", "").strip()
            if not gsn or not dec:
                continue
            if dec not in ("Approve", "Change", "Remove"):
                raise ValueError(f"Guides row for {gsn} ({gsec}): invalid Decision {dec!r}")
            decisions_by_season.setdefault(gsn, []).append(dec)
            if dec in ("Change", "Remove"):
                log_entries.append(f"- **GUIDE {dec.upper()}** `{gsn}` ({gsec}): {gcmt or 'No comment'}")
        for gsn, decs in decisions_by_season.items():
            if gsn in guides:
                if all(d == "Approve" for d in decs) and len(decs) >= 4:
                    guides[gsn]["review_status"] = "approved"
                    for h in guides[gsn]["hair"]["shades"]:
                        h["review_status"] = "approved"
                    for mk_k in ("lip", "blush", "eye"):
                        for m_item in guides[gsn]["makeup"][mk_k]:
                            m_item["review_status"] = "approved"
                else:
                    guides[gsn]["review_status"] = "changes_requested"

    return log_entries


def check_pending_counts(seasons: List[Dict], guides: Dict) -> Tuple[int, int]:
    pending_colours = sum(
        1
        for s in seasons
        for grp in ("core_colors", "extended_core_colors", "accent_colors", "power_neutrals", "avoid_colors")
        for c in s.get(grp, [])
        if c.get("review_status") in ("pending", "changes_requested")
    )
    pending_guides = sum(
        1 for g in guides.values() if g.get("review_status") in ("pending", "changes_requested")
    )
    return pending_colours, pending_guides


def main() -> None:
    parser = argparse.ArgumentParser(description="Validate & apply human colour-expert review file (D1).")
    parser.add_argument("--input", default="", help="Path to returned palette_review.xlsx or palette_review.csv")
    parser.add_argument("--require-review", action="store_true", help="Exit 1 if any colour or guide is still pending/changes_requested")
    parser.add_argument("--dry-run", action="store_true", help="Validate without overwriting master_16_seasons.json")
    args = parser.parse_args()

    master_p = ROOT / "master_16_seasons.json"
    guides_p = ROOT / "data" / "season_guides.json"
    seasons = json.loads(master_p.read_text(encoding="utf-8"))
    guides = json.loads(guides_p.read_text(encoding="utf-8")) if guides_p.exists() else {}

    log_lines: List[str] = []
    if args.input:
        in_p = Path(args.input)
        pal_rows, guide_rows = load_review_rows(in_p)
        log_lines = apply_review(seasons, guides, pal_rows, guide_rows)
        if not args.dry_run:
            master_p.write_text(json.dumps(seasons, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
            if guides:
                guides_p.write_text(json.dumps(guides, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    pend_c, pend_g = check_pending_counts(seasons, guides)
    md = [
        "# Colour-Expert Review Log (`internal/review_log.md`)",
        "",
        f"- **Source File Processed:** `{args.input or '(status check only)'}`",
        f"- **Swatches Pending / Changes Requested:** `{pend_c}`",
        f"- **Season Guides Pending / Changes Requested:** `{pend_g}`",
        "",
        "## Logged Decisions",
        "",
    ] + (log_lines if log_lines else ["- *(No returned analyst ratings applied yet — all 288 v2 swatches and 16 guides remain `pending`.)*"])

    for out_log in [ROOT / "internal" / "review_log.md", ROOT / "release" / "internal" / "review_log.md"]:
        out_log.parent.mkdir(parents=True, exist_ok=True)
        out_log.write_text("\n".join(md) + "\n", encoding="utf-8")

    print(f"Review check complete: {pend_c} swatch(es) pending/flagged, {pend_g} guide(s) pending/flagged.")
    if args.require_review and (pend_c > 0 or pend_g > 0):
        print(
            f"ERROR (--require-review): Build blocked because {pend_c} swatch(es) and {pend_g} guide(s) are not yet 'approved'.",
            file=sys.stderr,
        )
        sys.exit(1)


if __name__ == "__main__":
    main()
