#!/usr/bin/env python3
"""
Stage A (A1, A2, A3, A4) & Stage D (D1):
Deterministic 40-Colour Deep Palette Builder, Original Flagged-Name Remediator,
A3 Low-Chroma Neutral Regenerator, `.gs` Palette Sync, and 3-Sheet Human Expert Review Pack.
"""
from __future__ import annotations

import csv
import html
import json
import math
import re
import zipfile
from pathlib import Path
from typing import Any, Dict, List, Set, Tuple

from audit_names import ensure_pre_v3_snapshot
from build_tracker_xlsx import _sheet_xml
from color_names import (
    compute_color_metrics,
    crosswalk_distinct_label,
    generate_deterministic_name,
    validate_color_name,
)
from color_science import (
    best_label_color,
    ciede2000_lab,
    classify_colour_match,
    hex_to_lab,
    lab_to_hex,
    lab_to_lch,
    lab_to_xyz,
    lch_to_lab,
    xyz_to_linear_rgb,
)
from schema_validator import validate_master_seasons

ROOT = Path(__file__).resolve().parent.parent

FAMILY_MAP = {
    "True Spring": "Spring", "Warm Spring": "Spring", "Light Spring": "Spring", "Bright Spring": "Spring",
    "True Summer": "Summer", "Cool Summer": "Summer", "Light Summer": "Summer", "Soft Summer": "Summer",
    "True Autumn": "Autumn", "Warm Autumn": "Autumn", "Soft Autumn": "Autumn", "Deep Autumn": "Autumn",
    "True Winter": "Winter", "Cool Winter": "Winter", "Bright Winter": "Winter", "Deep Winter": "Winter",
}

CROSS_FAMILY_SISTERS = {
    "Warm Spring": {"Warm Autumn"},
    "Warm Autumn": {"Warm Spring"},
    "Light Spring": {"Light Summer"},
    "Light Summer": {"Light Spring"},
    "Bright Spring": {"Bright Winter"},
    "Bright Winter": {"Bright Spring"},
    "Soft Autumn": {"Soft Summer"},
    "Soft Summer": {"Soft Autumn"},
    "Deep Autumn": {"Deep Winter"},
    "Deep Winter": {"Deep Autumn"},
    "True Summer": {"True Winter"},
    "True Winter": {"True Summer"},
}

NEUTRAL_LEANING_SEASONS = {"Soft Summer", "Soft Autumn", "Light Spring", "Light Summer"}


def neutral_lab_hue_range(season_name: str, undertone: str) -> Tuple[int, int]:
    """
    A3 Undertone -> Lab hue range mapping (logged in docs/DECISIONS.md):
      - Neutral-leaning Light/Soft sub-seasons (Soft Summer, Soft Autumn, Light Spring, Light Summer): 35..55 deg
      - Warm seasons (undertone starts with 'Warm'): 70..80 deg
      - Cool seasons (undertone starts with 'Cool'): 255..290 deg
    """
    if season_name in NEUTRAL_LEANING_SEASONS:
        return (35, 55)
    if undertone.strip().startswith("Warm"):
        return (70, 80)
    return (255, 290)


def _sisters_of(sname: str) -> Set[str]:
    fam = FAMILY_MAP[sname]
    same_fam = {k for k, v in FAMILY_MAP.items() if v == fam}
    return same_fam | CROSS_FAMILY_SISTERS.get(sname, set())


def _local_core_de00(lab: Tuple[float, float, float], core_labs: List[Tuple[float, float, float]], k: int = 3) -> float:
    dists = sorted(ciede2000_lab(lab, cl) for cl in core_labs)
    return sum(dists[:k]) / k


def _hue_diff_deg(h1: float, h2: float) -> float:
    d = abs(h1 - h2) % 360.0
    return 360.0 - d if d > 180.0 else d


def _generate_chromatic_candidates_for_season(
    sname: str,
    core_labs: List[Tuple[float, float, float]],
    neut_labs: List[Tuple[float, float, float]],
    caut_labs: List[Tuple[float, float, float]],
    all_core_by_season: Dict[str, List[Tuple[float, float, float]]],
    existing_season_hexes: Set[str],
    global_new_hexes: Set[str],
    count: int = 16,
) -> List[str]:
    sisters = _sisters_of(sname)
    non_sisters = [k for k in all_core_by_season if k not in sisters]

    existing_22_labs = core_labs + neut_labs + caut_labs
    L_vals = [x[0] for x in existing_22_labs]
    lch_vals = [lab_to_lch(x) for x in existing_22_labs]
    C_vals = [x[1] for x in lch_vals]

    L_span = max(L_vals) - min(L_vals)
    C_span = max(C_vals) - min(C_vals)
    L_min = max(6.0, min(L_vals) - 0.10 * L_span)
    L_max = min(96.0, max(L_vals) + 0.10 * L_span)
    C_min = max(2.0, min(C_vals) - 0.10 * C_span)
    C_max = min(94.0, max(C_vals) + 0.10 * C_span)

    core_lch = [lab_to_lch(x) for x in core_labs]
    chosen_hexes: List[str] = []
    chosen_labs: List[Tuple[float, float, float]] = [hex_to_lab(h) for h in existing_season_hexes]

    buckets: List[List[Tuple[float, str, Tuple[float, float, float]]]] = [[] for _ in range(len(core_lch))]
    dL_steps = [0.0, -3.0, 3.0, -5.5, 5.5, -8.5, 8.5, -12.0, 12.0, -16.0, 16.0, -21.0, 21.0, -27.0, 27.0]
    c_mults = [0.92, 1.06, 0.82, 1.14, 0.72, 1.22, 1.00, 0.62, 1.30]
    dh_steps = [0.0, 3.2, -3.2, 5.6, -5.6, 7.8, -7.8]

    for idx_a, (L0, C0, h0) in enumerate(core_lch):
        seen_in_bucket: Set[str] = set()
        for dL in dL_steps:
            nL = L0 + dL
            if not (L_min <= nL <= L_max):
                continue
            for cm in c_mults:
                nC = C0 * cm
                if not (C_min <= nC <= C_max):
                    continue
                for dh in dh_steps:
                    nh = (h0 + dh) % 360.0
                    if min(_hue_diff_deg(nh, prev_lch[2]) for prev_lch in lch_vals if prev_lch[1] >= 4.0) > 8.0:
                        continue
                    cand_hex = lab_to_hex(lch_to_lab((nL, nC, nh)))
                    if cand_hex in seen_in_bucket or cand_hex in existing_season_hexes or cand_hex in global_new_hexes:
                        continue
                    seen_in_bucket.add(cand_hex)
                    if best_label_color(cand_hex)[1] < 4.5:
                        continue
                    cand_lab = hex_to_lab(cand_hex)
                    own_d = _local_core_de00(cand_lab, core_labs, k=3)
                    min_non_sis_d = min(_local_core_de00(cand_lab, all_core_by_season[ns], k=3) for ns in non_sisters)
                    margin = min_non_sis_d - own_d
                    if margin <= 0.05:
                        continue
                    buckets[idx_a].append((margin, cand_hex, cand_lab))
        buckets[idx_a].sort(key=lambda item: -item[0])

    made_progress = True
    while len(chosen_hexes) < count and made_progress:
        made_progress = False
        for b_list in buckets:
            if len(chosen_hexes) >= count:
                break
            while b_list:
                _, cand_hex, cand_lab = b_list.pop(0)
                if cand_hex in existing_season_hexes or cand_hex in global_new_hexes or cand_hex in chosen_hexes:
                    continue
                if any(ciede2000_lab(cand_lab, prev) < 4.12 for prev in chosen_labs):
                    continue
                chosen_hexes.append(cand_hex)
                chosen_labs.append(cand_lab)
                global_new_hexes.add(cand_hex)
                made_progress = True
                break

    if len(chosen_hexes) < count:
        raise RuntimeError(f"Could not find {count} valid F1 chromatic swatches for {sname} (found {len(chosen_hexes)})")
    return chosen_hexes


def _generate_a3_neutrals_for_season(
    sname: str,
    undertone: str,
    orig_6_neut_labs: List[Tuple[float, float, float]],
    other_38_labs: List[Tuple[float, float, float]],
    existing_season_hexes: Set[str],
    global_used_hexes: Set[str],
) -> List[str]:
    """
    A3 Neutral Regenerator:
      - Search L* in 12..96 (step 1), C* in {6, 10, 14, 18, 20}, Lab hue in undertone range (step 5).
      - Convert Lab -> sRGB with gamut check (round-trip CIEDE2000 < 1.0; out-of-gamut rejected).
      - Require actual hex C* <= 20.0, WCAG label contrast >= 4.5:1, intra-season CIEDE2000 >= 4.0,
        and distance to all 6 original neutrals >= 6.0.
      - Pick pair (cand1, cand2) maximising min(d(cand1, orig6), d(cand2, orig6), d(cand1, cand2)),
        subject to d(cand1, cand2) >= 6.0. Ties: lowest L* first.
    """
    h_min, h_max = neutral_lab_hue_range(sname, undertone)
    seen_hex: Set[str] = set()
    # Tuple: (d_orig6, grid_L, rt_lab, hex_str)
    valid_cands: List[Tuple[float, int, Tuple[float, float, float], str]] = []

    for L_grid in range(12, 97, 1):
        for C_grid in (6, 10, 14, 18, 20):
            for h_grid in range(h_min, h_max + 1, 5):
                target_lab = lch_to_lab((float(L_grid), float(C_grid), float(h_grid)))
                lin_rgb = xyz_to_linear_rgb(lab_to_xyz(target_lab))
                if any(ch < -0.02 or ch > 1.02 for ch in lin_rgb):
                    continue
                cand_hex = lab_to_hex(target_lab)
                if cand_hex in seen_hex or cand_hex in existing_season_hexes or cand_hex in global_used_hexes:
                    continue
                rt_lab = hex_to_lab(cand_hex)
                if ciede2000_lab(target_lab, rt_lab) >= 1.0:
                    continue
                rt_C = math.hypot(rt_lab[1], rt_lab[2])
                if rt_C > 20.0:
                    continue
                if best_label_color(cand_hex)[1] < 4.5:
                    continue
                d_orig = min(ciede2000_lab(rt_lab, nl) for nl in orig_6_neut_labs)
                if d_orig < 6.0:
                    continue
                if any(ciede2000_lab(rt_lab, ol) < 4.0 for ol in other_38_labs):
                    continue
                seen_hex.add(cand_hex)
                valid_cands.append((d_orig, L_grid, rt_lab, cand_hex))

    if len(valid_cands) < 2:
        raise RuntimeError(f"A3: fewer than 2 valid neutral candidates for {sname} (found {len(valid_cands)})")

    # Sort descending by d_orig so we can prune pairs whose upper bound < best_min_dist
    sorted_by_d = sorted(valid_cands, key=lambda x: (-x[0], x[1], x[2][0], x[3]))

    best_pair: Tuple[str, str] | None = None
    best_score = -1.0
    best_tie_key: Tuple[float, float, str, str] = (999.0, 999.0, "", "")

    n_cands = len(sorted_by_d)
    for i in range(n_cands):
        d_i, _, lab_i, hex_i = sorted_by_d[i]
        if d_i < best_score - 1e-7:
            break
        for j in range(i + 1, n_cands):
            d_j, _, lab_j, hex_j = sorted_by_d[j]
            ub = min(d_i, d_j)
            if ub < best_score - 1e-7:
                break
            d_ij = ciede2000_lab(lab_i, lab_j)
            if d_ij < 6.0:
                continue
            score = min(ub, d_ij)
            # Order pair by lowest L* first
            if (lab_i[0], hex_i) <= (lab_j[0], hex_j):
                tie_k = (round(lab_i[0], 4), round(lab_j[0], 4), hex_i, hex_j)
                pair_hexes = (hex_i, hex_j)
            else:
                tie_k = (round(lab_j[0], 4), round(lab_i[0], 4), hex_j, hex_i)
                pair_hexes = (hex_j, hex_i)

            if score > best_score + 1e-6 or (abs(score - best_score) <= 1e-6 and tie_k < best_tie_key):
                best_score = score
                best_tie_key = tie_k
                best_pair = pair_hexes

    if best_pair is None:
        raise RuntimeError(f"A3: no neutral pair with mutual CIEDE2000 >= 6.0 found for {sname}")

    global_used_hexes.add(best_pair[0])
    global_used_hexes.add(best_pair[1])
    return [best_pair[0], best_pair[1]]


def sync_apps_script_palette_tab(seasons: List[Dict[str, Any]], root: Path = ROOT) -> None:
    """
    A4: Sync the 640-swatch PALETTE REFERENCE tab into dist/INTERNAL_CREATOR_ONLY/build_2027_wardrobe_tracker.gs
    so Google Sheets `/copy` has 6 tabs matching the standalone `.xlsx` workbook.
    """
    gs_path = root / "dist" / "INTERNAL_CREATOR_ONLY" / "build_2027_wardrobe_tracker.gs"
    if not gs_path.exists():
        return

    rows_payload: List[List[str]] = []
    for s in seasons:
        cw = crosswalk_distinct_label(s["season_name"], s["crosswalk_12"]) or s["season_name"]
        for grp_lbl, grp_key in [
            ("Core", "core_colors"),
            ("Extended Core", "extended_core_colors"),
            ("Accent", "accent_colors"),
            ("Power Neutral", "power_neutrals"),
            ("Style with Caution", "avoid_colors"),
        ]:
            for c in s.get(grp_key, []):
                rows_payload.append([s["season_name"], cw, grp_lbl, c["name"], c["hex"].upper()])

    gs = gs_path.read_text(encoding="utf-8")
    # Ensure 6th tab in TRACKER.tabs
    gs = re.sub(
        r"tabs:\s*\[[^\]]+\]",
        "tabs: ['START & SETUP', 'CLOSET AUDIT', '2027 CAPSULE PLANNER', 'IMPULSE SHIELD', '2027 SPEND LOG', 'PALETTE REFERENCE']",
        gs,
        count=1,
    )
    # Guard applyCurrency_ so it only formats the 5 currency tabs
    gs = gs.replace(
        "TRACKER.tabs.forEach((name, index) => book.getSheetByName(name)",
        "TRACKER.tabs.slice(0, 5).forEach((name, index) => book.getSheetByName(name)",
    )
    # Ensure 6th sheet creation call in buildWardrobeTracker
    if "if (index === 5) buildPaletteRef_(sheet);" not in gs:
        gs = gs.replace(
            "if (index === 4) buildSpend_(sheet, book.getSpreadsheetTimeZone());",
            "if (index === 4) buildSpend_(sheet, book.getSpreadsheetTimeZone());\n        if (index === 5) buildPaletteRef_(sheet);",
        )
    gs = gs.replace("book.getSheets().length === 6", "book.getSheets().length === 7")

    pal_json = json.dumps(rows_payload, ensure_ascii=False)
    helper_block = (
        "\n/* PALETTE_REF_START */\n"
        f"const PALETTE_REFERENCE_ROWS = {pal_json};\n"
        "function buildPaletteRef_(sheet) {\n"
        "  const headers = ['Season', '12-Season Match', 'Group', 'Shade Name', 'Hex'];\n"
        "  base_(sheet, 5);\n"
        "  sheet.getRange(1, 1, 1, 5).merge().setValue('PALETTE REFERENCE (16 SEASONS x 40 SHADES)').setFontSize(18);\n"
        "  banner_(sheet.getRange(1, 1, 1, 5));\n"
        "  sheet.getRange(2, 1, 1, 5).setValues([headers]);\n"
        "  banner_(sheet.getRange(2, 1, 1, 5));\n"
        "  sheet.getRange(3, 1, PALETTE_REFERENCE_ROWS.length, 5).setValues(PALETTE_REFERENCE_ROWS);\n"
        "  sheet.setFrozenRows(2);\n"
        "  [150, 185, 145, 210, 100].forEach((w, i) => sheet.setColumnWidth(i + 1, w));\n"
        "}\n"
        "/* PALETTE_REF_END */\n"
    )
    if "/* PALETTE_REF_START */" in gs:
        gs = re.sub(r"\n?/\* PALETTE_REF_START \*/.*?/\* PALETTE_REF_END \*/\n?", helper_block, gs, flags=re.DOTALL)
    else:
        gs = gs.rstrip() + "\n" + helper_block

    gs_path.write_text(gs, encoding="utf-8")


def _write_multi_sheet_xlsx(dest: Path, sheets: List[Tuple[str, List[List[Tuple[str, Any]]]]]) -> None:
    dest.parent.mkdir(parents=True, exist_ok=True)
    ct = [
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>',
        '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">',
        '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>',
        '<Default Extension="xml" ContentType="application/xml"/>',
        '<Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/>',
    ]
    for idx in range(1, len(sheets) + 1):
        ct.append(
            f'<Override PartName="/xl/worksheets/sheet{idx}.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>'
        )
    ct.append("</Types>")

    rels = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
        '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="xl/workbook.xml"/>'
        "</Relationships>"
    )
    wb_sheets = "".join(
        f'<sheet name="{html.escape(name)}" sheetId="{idx}" r:id="rId{idx}"/>'
        for idx, (name, _) in enumerate(sheets, 1)
    )
    wb = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" '
        'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">'
        f"<sheets>{wb_sheets}</sheets></workbook>"
    )
    wb_rels_items = "".join(
        f'<Relationship Id="rId{idx}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet{idx}.xml"/>'
        for idx in range(1, len(sheets) + 1)
    )
    wb_rels = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        f'<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">{wb_rels_items}</Relationships>'
    )

    def _put(zf: zipfile.ZipFile, arc: str, txt: str) -> None:
        zi = zipfile.ZipInfo(arc, date_time=(2026, 12, 5, 0, 0, 0))
        zi.compress_type = zipfile.ZIP_DEFLATED
        zf.writestr(zi, txt.encode("utf-8"))

    with zipfile.ZipFile(dest, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        _put(zf, "[Content_Types].xml", "".join(ct))
        _put(zf, "_rels/.rels", rels)
        _put(zf, "xl/workbook.xml", wb)
        _put(zf, "xl/_rels/workbook.xml.rels", wb_rels)
        for idx, (_, rows) in enumerate(sheets, 1):
            _put(zf, f"xl/worksheets/sheet{idx}.xml", _sheet_xml(rows))


def write_palette_and_guides_review_pack(root: Path = ROOT) -> None:
    """
    D1: Build internal/palette_review.xlsx (3 sheets: Palette Review (640), Guides Review (16), Summary)
    and internal/palette_review.csv (+ release/internal copies).
    """
    seasons = json.loads((root / "master_16_seasons.json").read_text(encoding="utf-8"))
    guides_path = root / "data" / "season_guides.json"
    guides = json.loads(guides_path.read_text(encoding="utf-8")) if guides_path.exists() else {}

    all_core_by_season = {
        s["season_name"]: [hex_to_lab(c["hex"]) for c in s["core_colors"]]
        for s in seasons
    }

    palette_header = [
        ("s", "season"),
        ("s", "group"),
        ("s", "name"),
        ("s", "hex"),
        ("s", "L*"),
        ("s", "a*"),
        ("s", "b*"),
        ("s", "hue_family"),
        ("s", "validator_result"),
        ("s", "nearest_other_season"),
        ("s", "nearest_other_distance"),
        ("s", "review_status"),
        ("s", "Belongs to this season (Yes/No/Unsure)"),
        ("s", "Name fits colour (Yes/No)"),
        ("s", "Suggested hex"),
        ("s", "Suggested name"),
        ("s", "Comment"),
    ]
    palette_rows: List[List[Tuple[str, Any]]] = [palette_header]
    pending_count = 0
    approved_count = 0

    for s in seasons:
        sname = s["season_name"]
        other_seasons = [k for k in all_core_by_season if k != sname]
        for grp in ("core_colors", "extended_core_colors", "accent_colors", "power_neutrals", "avoid_colors"):
            for idx, sw in enumerate(s.get(grp, [])):
                vres = validate_color_name(sw["name"], sw["hex"])
                m = vres.metrics
                v_str = "PASS" if vres.passed else ("FAIL: " + "; ".join(vres.reasons))
                la = (m.lab_L, m.lab_a, m.lab_b)
                nearest_other = min(other_seasons, key=lambda k: _local_core_de00(la, all_core_by_season[k], k=3))
                nearest_d = _local_core_de00(la, all_core_by_season[nearest_other], k=3)
                rev_st = sw.get("review_status", "approved_v1")
                if rev_st == "pending":
                    pending_count += 1
                elif rev_st in ("approved", "approved_v1"):
                    approved_count += 1
                palette_rows.append([
                    ("s", sname),
                    ("s", grp),
                    ("s", sw["name"]),
                    ("s", sw["hex"].upper()),
                    ("n", round(m.lab_L, 2)),
                    ("n", round(m.lab_a, 2)),
                    ("n", round(m.lab_b, 2)),
                    ("s", m.hue_family),
                    ("s", v_str),
                    ("s", nearest_other),
                    ("n", round(nearest_d, 2)),
                    ("s", rev_st),
                    ("s", ""),
                    ("s", ""),
                    ("s", ""),
                    ("s", ""),
                    ("s", ""),
                ])

    guides_rows: List[List[Tuple[str, Any]]] = [[
        ("s", "season"),
        ("s", "guide_section"),
        ("s", "items_summary"),
        ("s", "review_status"),
        ("s", "Decision (Approve/Change/Remove)"),
        ("s", "Comment"),
    ]]
    for s in seasons:
        sname = s["season_name"]
        g = guides.get(sname, {})
        if not g:
            continue
        rst = g.get("review_status", "pending")
        hair_sum = ", ".join(f"{h['name']} ({h['hex']})" for h in g["hair"]["shades"])
        mk_sum = (
            "Lip: " + ", ".join(m["name"] for m in g["makeup"]["lip"])
            + " | Blush: " + ", ".join(m["name"] for m in g["makeup"]["blush"])
            + " | Eye: " + ", ".join(m["name"] for m in g["makeup"]["eye"])
        )
        gem_sum = (
            "Gems: " + ", ".join(g["gems_accessories"]["gems"])
            + " | Metals: " + ", ".join(g["gems_accessories"]["metal_finishes"])
            + " | Frames/Scarves: " + ", ".join(g["gems_accessories"]["frames_scarves"])
        )
        ob_sum = " || ".join(f"{b['name']}: {', '.join(b['colour_names'])}" for b in g["outfit_boards"])
        for sec_lbl, summary_txt in [
            ("Hair Shades & Salon Brief", hair_sum),
            ("Makeup Shade Families", mk_sum),
            ("Gemstones, Metals & Frames", gem_sum),
            ("4 Outfit Boards", ob_sum),
        ]:
            guides_rows.append([
                ("s", sname),
                ("s", sec_lbl),
                ("s", summary_txt),
                ("s", rst),
                ("s", ""),
                ("s", ""),
            ])

    g_end = max(2, len(guides_rows))
    summary_rows: List[List[Tuple[str, Any]]] = [
        [("s", "Metric"), ("s", "Count"), ("s", "Notes")],
        [("s", "Total Palette Swatches"), ("f", ("COUNTA('Palette Review (640)'!A2:A641)", len(palette_rows) - 1)), ("s", "16 seasons x 40 colours")],
        [("s", "Validator PASS Count"), ("f", ("COUNTIF('Palette Review (640)'!I2:I641,\"PASS\")", len(palette_rows) - 1)), ("s", "Must equal 640")],
        [("s", "Review Status: pending"), ("f", ("COUNTIF('Palette Review (640)'!L2:L641,\"pending\")", pending_count)), ("s", "Awaiting analyst review")],
        [("s", "Review Status: approved / approved_v1"), ("f", ("COUNTIF('Palette Review (640)'!L2:L641,\"approved*\")", approved_count)), ("s", "Approved entries")],
        [("s", "Belongs to season = Yes"), ("f", ("COUNTIF('Palette Review (640)'!M2:M641,\"Yes\")", 0)), ("s", "Reviewer column M")],
        [("s", "Belongs to season = No"), ("f", ("COUNTIF('Palette Review (640)'!M2:M641,\"No\")", 0)), ("s", "Reviewer column M")],
        [("s", "Belongs to season = Unsure"), ("f", ("COUNTIF('Palette Review (640)'!M2:M641,\"Unsure\")", 0)), ("s", "Reviewer column M")],
        [("s", "Name fits colour = Yes"), ("f", ("COUNTIF('Palette Review (640)'!N2:N641,\"Yes\")", 0)), ("s", "Reviewer column N")],
        [("s", "Name fits colour = No"), ("f", ("COUNTIF('Palette Review (640)'!N2:N641,\"No\")", 0)), ("s", "Reviewer column N")],
        [("s", "Guides Decision = Approve"), ("f", (f"COUNTIF('Guides Review (16)'!E2:E{g_end},\"Approve\")", 0)), ("s", "Guides sheet column E")],
        [("s", "Guides Decision = Change"), ("f", (f"COUNTIF('Guides Review (16)'!E2:E{g_end},\"Change\")", 0)), ("s", "Guides sheet column E")],
        [("s", "Guides Decision = Remove"), ("f", (f"COUNTIF('Guides Review (16)'!E2:E{g_end},\"Remove\")", 0)), ("s", "Guides sheet column E")],
    ]

    sheets = [
        ("Palette Review (640)", palette_rows),
        ("Guides Review (16)", guides_rows),
        ("Summary", summary_rows),
    ]
    for out_dir in [root / "internal", root / "release" / "internal"]:
        out_dir.mkdir(parents=True, exist_ok=True)
        _write_multi_sheet_xlsx(out_dir / "palette_review.xlsx", sheets)
        with open(out_dir / "palette_review.csv", "w", newline="", encoding="utf-8") as cf:
            writer = csv.writer(cf)
            for r in palette_rows:
                writer.writerow([v[0] if isinstance(v, tuple) else v for _, v in r])


def _append_v3_changelog_section(
    root: Path,
    renamed_originals: List[Dict[str, str]],
    regenerated_neutrals: List[Dict[str, Any]],
) -> None:
    lines = [
        "",
        "## 3. v3 Audit Remediation: Flagged Original Renames (A1/A2) & Neutral Regeneration (A3)",
        "",
        f"- **Flagged Original Colours Renamed (out of 352 originals):** `{len(renamed_originals)}` (all passing originals left 100% untouched)",
        f"- **Regenerated New Power Neutrals (`power_neutrals[6:8]`):** `{len(regenerated_neutrals)}` (all `C* <= 20.0`, `min CIEDE2000 >= 6.0` to original neutrals & each other)",
        "",
        "### 3A. Flagged Original Renames (`old -> new`)",
        "",
        "| Season | Group | Hex | Old Name | New Name | Validator Finding on Old Name |",
        "|---|---|---|---|---|---|",
    ]
    for item in renamed_originals:
        lines.append(
            f"| {item['season']} | `{item['group']}` | `{item['hex']}` | {item['old_name']} | **{item['new_name']}** | {item['reason']} |"
        )
    if not renamed_originals:
        lines.append("| *(None)* | - | - | - | - | All 352 originals passed A1 |")

    lines.extend([
        "",
        "### 3B. Regenerated New Neutrals (`power_neutrals[6:8]`, Task A3)",
        "",
        "| Season | Undertone -> Lab Hue | Slot | New Name | New Hex | L* | C* | Min DE00 to Orig 6 |",
        "|---|---|---|---|---|---|---|---|",
    ])
    for nitem in regenerated_neutrals:
        lines.append(
            f"| {nitem['season']} | `{nitem['hue_range']}` | {nitem['slot']} | **{nitem['name']}** | `{nitem['hex']}` | `{nitem['L']:.1f}` | `{nitem['C']:.2f}` | `{nitem['min_de_orig']:.2f}` |"
        )

    block = "\n".join(lines) + "\n"
    marker = "## 3. v3 Audit Remediation:"
    for ch_path in [root / "internal" / "palette_changelog.md", root / "release" / "internal" / "palette_changelog.md"]:
        ch_path.parent.mkdir(parents=True, exist_ok=True)
        existing = ch_path.read_text(encoding="utf-8") if ch_path.exists() else "# Palette Changelog\n"
        if marker in existing:
            existing = existing.split(marker, 1)[0].rstrip() + "\n"
        ch_path.write_text(existing + block, encoding="utf-8")


def build_deep_palettes(root: Path = ROOT, require_review: bool = False) -> Dict[str, Any]:
    ensure_pre_v3_snapshot(root)
    pre_v3_path = root / "internal_qa" / "v2_master_16_seasons_before_v3.json"

    features = json.loads((root / "config" / "features.json").read_text(encoding="utf-8"))
    thresholds = json.loads((root / "config" / "thresholds.json").read_text(encoding="utf-8"))
    master_path = root / "master_16_seasons.json"
    seasons = json.loads(master_path.read_text(encoding="utf-8"))

    # Restore exact pre-v3 original 352 names before running A1 so rebuilds are 100% deterministic & idempotent
    if pre_v3_path.exists():
        pre_v3_seasons = json.loads(pre_v3_path.read_text(encoding="utf-8"))
        pre_by_name = {s["season_name"]: s for s in pre_v3_seasons}
        for s in seasons:
            ps = pre_by_name.get(s["season_name"])
            if ps:
                for i in range(12):
                    s["core_colors"][i]["name"] = ps["core_colors"][i]["name"]
                    s["core_colors"][i].pop("review_status", None)
                s["power_neutrals"] = [
                    {"name": ps["power_neutrals"][i]["name"], "hex": s["power_neutrals"][i]["hex"]}
                    for i in range(6)
                ]
                for i in range(4):
                    s["avoid_colors"][i]["name"] = ps["avoid_colors"][i]["name"]
                    s["avoid_colors"][i].pop("review_status", None)

    # Strip any prior v2 additive swatches first
    for s in seasons:
        s["power_neutrals"] = s["power_neutrals"][:6]
        s.pop("extended_core_colors", None)
        s.pop("accent_colors", None)
        s.pop("schema_version", None)
        s.pop("family", None)

    # Step A1: Validate all 352 original colours; keep passing originals untouched, rename flagged ones via A2
    global_used_names: Set[str] = set()
    flagged_slots: List[Tuple[int, Dict[str, Any], str, int]] = []
    for s_idx, s in enumerate(seasons):
        for grp in ("core_colors", "power_neutrals", "avoid_colors"):
            for i, sw in enumerate(s[grp]):
                vres = validate_color_name(sw["name"], sw["hex"])
                if vres.passed:
                    global_used_names.add(sw["name"].strip().lower())
                else:
                    flagged_slots.append((s_idx, s, grp, i))

    renamed_originals: List[Dict[str, str]] = []
    for s_idx, s, grp, i in flagged_slots:
        sw = s[grp][i]
        old_nm = sw["name"]
        vres = validate_color_name(old_nm, sw["hex"])
        fam = FAMILY_MAP[s["season_name"]]
        new_nm = generate_deterministic_name(
            sw["hex"],
            season_family=fam,
            season_index=s_idx,
            used_names_lower=global_used_names,
            is_neutral=(grp == "power_neutrals"),
            max_len=28,
        )
        sw["name"] = new_nm
        renamed_originals.append({
            "season": s["season_name"],
            "group": grp,
            "hex": sw["hex"].upper(),
            "old_name": old_nm,
            "new_name": new_nm,
            "reason": "; ".join(vres.reasons),
        })

    if not features.get("deep_palette", True):
        master_path.write_text(json.dumps(seasons, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        sync_apps_script_palette_tab(seasons, root)
        _append_v3_changelog_section(root, renamed_originals, [])
        return {"enabled": False, "seasons": 16, "colours_per_season": 22, "renamed_originals": len(renamed_originals)}

    all_core_by_season = {
        s["season_name"]: [hex_to_lab(c["hex"]) for c in s["core_colors"]]
        for s in seasons
    }
    global_used_hexes: Set[str] = {
        c["hex"].upper()
        for s in seasons
        for grp in ("core_colors", "power_neutrals", "avoid_colors")
        for c in s[grp]
    }

    min_intra_overall = 999.0
    regenerated_neutrals_log: List[Dict[str, Any]] = []

    for s_idx, s in enumerate(seasons):
        sname = s["season_name"]
        fam = FAMILY_MAP[sname]
        s["schema_version"] = 2
        s["family"] = fam

        existing_hexes = {
            c["hex"].upper()
            for grp in ("core_colors", "power_neutrals", "avoid_colors")
            for c in s[grp]
        }
        core_labs = all_core_by_season[sname]
        neut6_labs = [hex_to_lab(c["hex"]) for c in s["power_neutrals"][:6]]
        caut4_labs = [hex_to_lab(c["hex"]) for c in s["avoid_colors"][:4]]

        # 1. Generate 16 chromatic swatches (8 extended_core + 8 accent)
        ext_acc_hexes = _generate_chromatic_candidates_for_season(
            sname, core_labs, neut6_labs, caut4_labs, all_core_by_season,
            existing_hexes, global_used_hexes, count=16,
        )
        existing_hexes.update(ext_acc_hexes)
        ext_acc_labs = [hex_to_lab(hx) for hx in ext_acc_hexes]

        # 2. Generate 2 A3 low-chroma neutrals (C* <= 20, min DE00 >= 6.0 to orig 6 & each other)
        other_38_labs = core_labs + ext_acc_labs + neut6_labs + caut4_labs
        new_neut_hexes = _generate_a3_neutrals_for_season(
            sname=sname,
            undertone=s["undertone"],
            orig_6_neut_labs=neut6_labs,
            other_38_labs=other_38_labs,
            existing_season_hexes=existing_hexes,
            global_used_hexes=global_used_hexes,
        )

        # 3. Deterministic A2 naming across all 18 new swatches
        s["extended_core_colors"] = [
            {
                "name": generate_deterministic_name(ext_acc_hexes[i], fam, s_idx, global_used_names, is_neutral=False, max_len=28),
                "hex": ext_acc_hexes[i],
                "review_status": "pending",
            }
            for i in range(8)
        ]
        s["accent_colors"] = [
            {
                "name": generate_deterministic_name(ext_acc_hexes[8 + i], fam, s_idx, global_used_names, is_neutral=False, max_len=28),
                "hex": ext_acc_hexes[8 + i],
                "review_status": "pending",
            }
            for i in range(8)
        ]

        h_lo, h_hi = neutral_lab_hue_range(sname, s["undertone"])
        new_neut_objs = []
        for n_slot, nhx in enumerate(new_neut_hexes, start=7):
            nnm = generate_deterministic_name(nhx, fam, s_idx, global_used_names, is_neutral=True, max_len=28)
            new_neut_objs.append({"name": nnm, "hex": nhx, "review_status": "pending"})
            nm_metrics = compute_color_metrics(nhx)
            n_lab = (nm_metrics.lab_L, nm_metrics.lab_a, nm_metrics.lab_b)
            min_d_orig = min(ciede2000_lab(n_lab, nl) for nl in neut6_labs)
            regenerated_neutrals_log.append({
                "season": sname,
                "hue_range": f"{s['undertone']} -> {h_lo}-{h_hi} deg",
                "slot": n_slot,
                "name": nnm,
                "hex": nhx,
                "L": nm_metrics.lab_L,
                "C": nm_metrics.lab_C,
                "min_de_orig": min_d_orig,
            })

        s["power_neutrals"] = list(s["power_neutrals"][:6]) + new_neut_objs

        # Verify all 40 swatches in this season pass A1, WCAG >= 4.5, intra-season >= 4.0, A3 neutral bounds, & F3 self-match
        all_40 = (
            s["core_colors"]
            + s["extended_core_colors"]
            + s["accent_colors"]
            + s["power_neutrals"]
            + s["avoid_colors"]
        )
        assert len(all_40) == 40, f"{sname}: expected 40 swatches, got {len(all_40)}"
        labs_40 = [hex_to_lab(c["hex"]) for c in all_40]
        for idx_a, col in enumerate(all_40):
            vres = validate_color_name(col["name"], col["hex"])
            assert vres.passed, f"A1 validator mismatch on {sname} {col['name']} ({col['hex']}): {vres.reasons}"
            assert len(col["name"]) <= 28, f"Name exceeds 28 chars: {col['name']!r}"
            _, wcag = best_label_color(col["hex"])
            assert wcag >= 4.5, f"WCAG < 4.5 in {sname} ({col['name']}): {wcag}"
            min_intra = min(ciede2000_lab(labs_40[idx_a], labs_40[idx_b]) for idx_b in range(40) if idx_b != idx_a)
            min_intra_overall = min(min_intra_overall, min_intra)
            assert min_intra >= 4.0, f"Intra-season DE00 < 4.0 in {sname} ({col['name']}): {min_intra:.2f}"

        for orig_n in s["power_neutrals"][:6]:
            assert compute_color_metrics(orig_n["hex"]).lab_C <= 44.5, (
                f"Original neutral C* > 44.5 in {sname}: {orig_n}"
            )
        for new_n in s["power_neutrals"][6:8]:
            nm_c = compute_color_metrics(new_n["hex"]).lab_C
            assert nm_c <= 20.0, f"New neutral C* > 20 in {sname}: {new_n} C*={nm_c:.2f}"
        d_pair = ciede2000_lab(hex_to_lab(s["power_neutrals"][6]["hex"]), hex_to_lab(s["power_neutrals"][7]["hex"]))
        assert d_pair >= 6.0, f"New neutral pair distance < 6.0 in {sname}: {d_pair:.2f}"

        for sw in s["core_colors"] + s["extended_core_colors"] + s["accent_colors"] + s["power_neutrals"]:
            assert classify_colour_match(hex_to_lab(sw["hex"]), s, thresholds)["classification"] == "In your palette"
        for csw in s["avoid_colors"]:
            assert classify_colour_match(hex_to_lab(csw["hex"]), s, thresholds)["classification"] == "Style with caution"

    validate_master_seasons(seasons, require_v2=True)
    master_path.write_text(json.dumps(seasons, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    sync_apps_script_palette_tab(seasons, root)
    _append_v3_changelog_section(root, renamed_originals, regenerated_neutrals_log)
    write_palette_and_guides_review_pack(root)

    if require_review:
        pending_sw = [
            f"{s['season_name']}:{c['name']}"
            for s in seasons
            for grp in ("extended_core_colors", "accent_colors", "power_neutrals")
            for c in s.get(grp, [])
            if c.get("review_status") == "pending"
        ]
        if pending_sw:
            raise RuntimeError(f"--require-review failed: {len(pending_sw)} palette swatches are still 'pending'")

    return {
        "enabled": True,
        "seasons": 16,
        "colours_per_season": 40,
        "total_colours": 640,
        "renamed_originals": len(renamed_originals),
        "min_intra_de2000": round(min_intra_overall, 2),
    }


if __name__ == "__main__":
    import argparse

    p = argparse.ArgumentParser(description="Build 16x40 palettes, remediate names/neutrals & write review pack.")
    p.add_argument("--require-review", action="store_true", help="Fail if any colour still has review_status='pending'")
    ns = p.parse_args()
    out = build_deep_palettes(ROOT, require_review=ns.require_review)
    print(f"Stage A deep palettes built: {out}")
