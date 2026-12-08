#!/usr/bin/env python3
"""
T16: Pure-Python OpenXML (.xlsx) Wardrobe & Cost-Per-Wear Tracker Generator.
Builds a standards-compliant Microsoft Excel / Apple Numbers / LibreOffice workbook
from the exact same 5-tab schema and sample dataset as build_2027_wardrobe_tracker.gs,
with live Excel formulas for Cost-Per-Wear, Annual Budget Remaining, In-Season Harmony %,
and the 48-Hour Impulse Shield ("Skipped - Saved Money!").
Zero third-party pip packages required.
"""
from __future__ import annotations

import html
import json
import zipfile
from pathlib import Path
from typing import Any, List, Tuple

ROOT = Path(__file__).resolve().parent.parent


def _col_letter(col_idx_1: int) -> str:
    res = ""
    n = col_idx_1
    while n > 0:
        n, rem = divmod(n - 1, 26)
        res = chr(65 + rem) + res
    return res


def _sheet_xml(rows: List[List[Tuple[str, Any]]]) -> str:
    """
    rows: list of rows; each cell is ('s', str_val) | ('n', num_val) | ('f', (formula_str, cached_val))
    """
    lines = [
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>',
        '<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">',
        "<sheetData>",
    ]
    for r_i, row in enumerate(rows, 1):
        lines.append(f'<row r="{r_i}">')
        for c_i, (kind, val) in enumerate(row, 1):
            ref = f"{_col_letter(c_i)}{r_i}"
            if val is None or val == "":
                continue
            if kind == "s":
                esc = html.escape(str(val))
                lines.append(f'<c r="{ref}" t="inlineStr"><is><t>{esc}</t></is></c>')
            elif kind == "n":
                lines.append(f'<c r="{ref}"><v>{val}</v></c>')
            elif kind == "f":
                f_str, cached = val
                esc_f = html.escape(f_str)
                if isinstance(cached, (int, float)):
                    lines.append(f'<c r="{ref}"><f>{esc_f}</f><v>{cached}</v></c>')
                else:
                    esc_c = html.escape(str(cached))
                    lines.append(f'<c r="{ref}" t="str"><f>{esc_f}</f><v>{esc_c}</v></c>')
        lines.append("</row>")
    lines.append("</sheetData></worksheet>")
    return "".join(lines)


def build_tracker_xlsx(out_path: Path | None = None) -> Path:
    dest = out_path or (ROOT / "dist" / "google_drive_bundle" / "07_Wardrobe_And_Cost_Per_Wear_Tracker.xlsx")
    dest.parent.mkdir(parents=True, exist_ok=True)

    # Tab 1: START & SETUP (Dashboard KPIs matching Apps Script sample arithmetic)
    tab1 = [
        [("s", "CAPSULE GLOW STUDIO · WARDROBE & COST-PER-WEAR TRACKER (EXCEL EDITION)")],
        [("s", "Setting / KPI"), ("s", "Value"), ("s", "Notes")],
        [("s", "Your Name"), ("s", "Sample Wardrobe"), ("s", "Replace with your name")],
        [("s", "My Winning Season"), ("s", "True Spring"), ("s", "Any of the 16 kit seasons")],
        [("s", "Currency Symbol"), ("s", "$"), ("s", "Supports $, €, £, CHF, CA$, A$")],
        [("s", "Annual Clothing Budget"), ("n", 1200), ("s", "Planned 12-month clothing budget")],
        [("s", ""), ("s", ""), ("s", "")],
        [("s", "LIVE DASHBOARD KPI"), ("s", "RESULT"), ("s", "FORMULA EXPLANATION")],
        [("s", "Total Closet Items"), ("f", ("COUNTA('CLOSET AUDIT'!A2:A500)", 5)), ("s", "Named items in Closet Audit")],
        [("s", "In-Season Harmony Ratio"), ("f", ("(COUNTIF('CLOSET AUDIT'!D2:D500,\"Yes - Core\")+COUNTIF('CLOSET AUDIT'!D2:D500,\"Yes - Neutral\"))/COUNTA('CLOSET AUDIT'!D2:D500)", 0.6)), ("s", "Share of Core + Neutral items (0.60 = 60%)")],
        [("s", "Total Logged Spend"), ("f", ("SUM('SPEND LOG'!E2:E500)", 289)), ("s", "Sum of actual purchases in Spend Log")],
        [("s", "Annual Budget Remaining"), ("f", ("B6-B11", 911)), ("s", "Annual Budget minus Total Logged Spend")],
        [("s", "Average Cost-Per-Wear"), ("f", ("AVERAGE('CLOSET AUDIT'!G2:G6)", 14.65)), ("s", "Mean item Cost-Per-Wear across Closet Audit")],
        [("s", "Impulse Shield Money Saved"), ("f", ("'IMPULSE SHIELD'!G2", 129)), ("s", "Sum of items marked Skipped - Saved Money!")],
    ]

    # Tab 2: CLOSET AUDIT (5 sample items -> CPW: 6.00, 5.00, 21.67, 1.57, 39.00 -> avg 14.648)
    tab2: List[List[Tuple[str, Any]]] = [
        [("s", "Item Name"), ("s", "Category"), ("s", "Primary Color"), ("s", "Matches My Season?"), ("s", "Purchase Price"), ("s", "Times Worn"), ("s", "Cost-Per-Wear"), ("s", "Status")],
        [("s", "Tailored trousers"), ("s", "Bottom"), ("s", "Espresso"), ("s", "Yes - Neutral"), ("n", 72), ("n", 12), ("f", ("IF(E2=\"\",\"\",IF(F2>0,E2/F2,E2))", 6.0)), ("s", "Keep")],
        [("s", "Merino knit"), ("s", "Top"), ("s", "Muted teal"), ("s", "Yes - Core"), ("n", 45), ("n", 9), ("f", ("IF(E3=\"\",\"\",IF(F3>0,E3/F3,E3))", 5.0)), ("s", "Keep")],
        [("s", "Occasion blazer"), ("s", "Outerwear"), ("s", "Deep plum"), ("s", "No - Style Around"), ("n", 65), ("n", 3), ("f", ("IF(E4=\"\",\"\",IF(F4>0,E4/F4,E4))", round(65 / 3, 4))), ("s", "Alter")],
        [("s", "Canvas tote"), ("s", "Bag"), ("s", "Sand"), ("s", "Yes - Neutral"), ("n", 22), ("n", 14), ("f", ("IF(E5=\"\",\"\",IF(F5>0,E5/F5,E5))", round(22 / 14, 4))), ("s", "Keep")],
        [("s", "Printed dress"), ("s", "Dress"), ("s", "Bright pink"), ("s", "No - Donate/Sell"), ("n", 39), ("n", 0), ("f", ("IF(E6=\"\",\"\",IF(F6>0,E6/F6,E6))", 39.0)), ("s", "Donate/Sell")],
    ]

    # Tab 3: CAPSULE PLANNER
    tab3 = [
        [("s", "Quarter"), ("s", "Category"), ("s", "Item or Outfit Gap"), ("s", "Already Own (Y/N)"), ("s", "Need to Buy (Y/N)"), ("s", "Target Palette Shade"), ("s", "Target Budget")],
        [("s", "Q1 · Jan–Mar"), ("s", "Tops"), ("s", "Lightweight knit"), ("s", "Y"), ("s", "N"), ("s", "Core shade"), ("n", 0)],
        [("s", "Q1 · Jan–Mar"), ("s", "Dresses/Occasion"), ("s", "Celebration outfit"), ("s", "N"), ("s", "Y"), ("s", "Statement shade"), ("n", 100)],
        [("s", "Q2 · Apr–Jun"), ("s", "Bottoms"), ("s", "Straight-leg trousers"), ("s", "Y"), ("s", "N"), ("s", "Power neutral"), ("n", 0)],
        [("s", "Q3 · Jul–Sep"), ("s", "Footwear"), ("s", "Walkable loafers"), ("s", "N"), ("s", "Y"), ("s", "Power neutral"), ("n", 80)],
        [("s", "Q4 · Oct–Dec"), ("s", "Layers"), ("s", "Evening wrap"), ("s", "N"), ("s", "Y"), ("s", "Power neutral"), ("n", 65)],
    ]

    # Tab 4: IMPULSE SHIELD (48-Hour Pause: skips = 38 + 62 + 29 = 129)
    tab4 = [
        [("s", "Date Spotted"), ("s", "Item & Store"), ("s", "Price"), ("s", "Matches Palette?"), ("s", "Pairs With 3+ Items?"), ("s", "48-Hour Verdict"), ("s", "Money Saved")],
        [("s", "TOTAL SAVED"), ("s", ""), ("s", ""), ("s", ""), ("s", ""), ("s", ""), ("f", ("SUM(G3:G500)", 129))],
        [("s", "2027-01-07"), ("s", "Sequin clutch · sample"), ("n", 38), ("s", "No"), ("s", "No"), ("s", "Skipped - Saved Money!"), ("f", ("IF(F3=\"Skipped - Saved Money!\",C3,0)", 38))],
        [("s", "2027-01-16"), ("s", "Neutral boots · sample"), ("n", 78), ("s", "Yes"), ("s", "Yes"), ("s", "Bought - Planned"), ("f", ("IF(F4=\"Skipped - Saved Money!\",C4,0)", 0))],
        [("s", "2027-02-02"), ("s", "Bright blazer · sample"), ("n", 62), ("s", "No"), ("s", "No"), ("s", "Skipped - Saved Money!"), ("f", ("IF(F5=\"Skipped - Saved Money!\",C5,0)", 62))],
        [("s", "2027-03-06"), ("s", "Linen scarf · sample"), ("n", 25), ("s", "Yes"), ("s", "Yes"), ("s", "Still Thinking"), ("f", ("IF(F6=\"Skipped - Saved Money!\",C6,0)", 0))],
        [("s", "2027-04-02"), ("s", "Beaded earrings · sample"), ("n", 29), ("s", "Yes"), ("s", "No"), ("s", "Skipped - Saved Money!"), ("f", ("IF(F7=\"Skipped - Saved Money!\",C7,0)", 29))],
    ]

    # Tab 5: SPEND LOG (117 + 78 + 65 + 29 = 289)
    tab5 = [
        [("s", "Purchase Date"), ("s", "Month"), ("s", "Category"), ("s", "Store / Notes"), ("s", "Price"), ("s", "In-Season?")],
        [("s", "2027-01-08"), ("s", "Jan"), ("s", "Top"), ("s", "Sample knit"), ("n", 49), ("s", "Yes")],
        [("s", "2027-01-19"), ("s", "Jan"), ("s", "Bottom"), ("s", "Sample trousers"), ("n", 68), ("s", "Yes")],
        [("s", "2027-02-05"), ("s", "Feb"), ("s", "Shoes"), ("s", "Neutral boots"), ("n", 78), ("s", "Yes")],
        [("s", "2027-03-11"), ("s", "Mar"), ("s", "Outerwear"), ("s", "Light layer"), ("n", 65), ("s", "Yes")],
        [("s", "2027-04-12"), ("s", "Apr"), ("s", "Accessory"), ("s", "Silk scarf"), ("n", 29), ("s", "Yes")],
    ]

    sheets = [
        ("START & SETUP", tab1),
        ("CLOSET AUDIT", tab2),
        ("CAPSULE PLANNER", tab3),
        ("IMPULSE SHIELD", tab4),
        ("SPEND LOG", tab5),
    ]

    # F1: Automatically include 6th sheet `PALETTE REFERENCE` from master_16_seasons.json when present
    seasons_file = ROOT / "master_16_seasons.json"
    if seasons_file.exists():
        seasons_data = json.loads(seasons_file.read_text(encoding="utf-8"))
        pal_rows: List[List[Tuple[str, Any]]] = [
            [("s", "Season"), ("s", "12-Season Match"), ("s", "Group"), ("s", "Shade Name"), ("s", "Hex")]
        ]
        for s in seasons_data:
            for grp_lbl, grp_key in [
                ("Core", "core_colors"),
                ("Extended Core", "extended_core_colors"),
                ("Accent", "accent_colors"),
                ("Power Neutral", "power_neutrals"),
                ("Style with Caution", "avoid_colors"),
            ]:
                for c in s.get(grp_key, []):
                    pal_rows.append([
                        ("s", s["season_name"]),
                        ("s", s["crosswalk_12"]),
                        ("s", grp_lbl),
                        ("s", c["name"]),
                        ("s", c["hex"].upper()),
                    ])
        sheets.append(("PALETTE REFERENCE", pal_rows))

    content_types = [
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>',
        '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">',
        '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>',
        '<Default Extension="xml" ContentType="application/xml"/>',
        '<Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/>',
    ]
    for idx in range(1, len(sheets) + 1):
        content_types.append(
            f'<Override PartName="/xl/worksheets/sheet{idx}.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>'
        )
    content_types.append("</Types>")

    root_rels = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
        '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="xl/workbook.xml"/>'
        "</Relationships>"
    )

    wb_sheets = "".join(
        f'<sheet name="{html.escape(name)}" sheetId="{idx}" r:id="rId{idx}"/>'
        for idx, (name, _) in enumerate(sheets, 1)
    )
    workbook_xml = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" '
        'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">'
        f"<sheets>{wb_sheets}</sheets></workbook>"
    )

    wb_rels = "".join(
        f'<Relationship Id="rId{idx}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet{idx}.xml"/>'
        for idx in range(1, len(sheets) + 1)
    )
    workbook_rels_xml = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        f'<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">{wb_rels}</Relationships>'
    )

    # Fixed timestamp inside ZIP entries for deterministic hashes (T01)
    def _writestr_det(zf: zipfile.ZipFile, arcname: str, data: str) -> None:
        zi = zipfile.ZipInfo(arcname, date_time=(2026, 12, 5, 0, 0, 0))
        zi.compress_type = zipfile.ZIP_DEFLATED
        zf.writestr(zi, data.encode("utf-8"))

    with zipfile.ZipFile(dest, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        _writestr_det(zf, "[Content_Types].xml", "".join(content_types))
        _writestr_det(zf, "_rels/.rels", root_rels)
        _writestr_det(zf, "xl/workbook.xml", workbook_xml)
        _writestr_det(zf, "xl/_rels/workbook.xml.rels", workbook_rels_xml)
        for idx, (_, rows) in enumerate(sheets, 1):
            _writestr_det(zf, f"xl/worksheets/sheet{idx}.xml", _sheet_xml(rows))

    return dest


if __name__ == "__main__":
    p = build_tracker_xlsx()
    print(f"Built Excel tracker: {p} ({p.stat().st_size} B)")
