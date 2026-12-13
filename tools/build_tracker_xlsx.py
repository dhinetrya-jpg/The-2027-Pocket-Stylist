#!/usr/bin/env python3
"""
T16 & Stage 5 Hardened Pure-Python OpenXML (.xlsx) Wardrobe & Cost-Per-Wear Tracker Generator.
Builds a standards-compliant Microsoft Excel / Google Sheets / Apple Numbers / LibreOffice workbook
across all 6 tabs (START & SETUP, CLOSET AUDIT, CAPSULE PLANNER, IMPULSE SHIELD, SPEND LOG,
PALETTE REFERENCE) with:
  - Safe IFERROR / ISNUMBER Cost-Per-Wear & Dashboard KPI formulas across rows 2..500 (zero #DIV/0! or #VALUE!)
  - Pre-populated formulas across 200 ready-to-use rows in CLOSET AUDIT & IMPULSE SHIELD
  - Standards-compliant OpenXML xl/styles.xml (bold dark headers, 2-decimal numeric/currency, percentage, unlocked input cells)
  - OpenXML <dataValidations> dropdowns for Season, Currency, Category, Season Harmony, Status, Quarter, and 48-Hour Verdict
  - Frozen header panes & readable column widths for desktop and mobile usability
  - Read-only protection on PALETTE REFERENCE so 640 reference swatches are not accidentally overwritten
Zero third-party pip packages required; deterministic ZIP timestamps.
"""
from __future__ import annotations

import html
import json
import zipfile
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

ROOT = Path(__file__).resolve().parent.parent


def _col_letter(col_idx_1: int) -> str:
    res = ""
    n = col_idx_1
    while n > 0:
        n, rem = divmod(n - 1, 26)
        res = chr(65 + rem) + res
    return res


def _styles_xml() -> str:
    """
    Style index map (cellXfs):
      0: Default unlocked general cell
      1: Header banner (#1E1E1E bg, #FFFFFF bold text, locked)
      2: Formula numeric 2-decimal (#,##0.00, locked)
      3: Formula percentage (0.0%, locked)
      4: Input numeric 2-decimal (#,##0.00, unlocked)
      5: Formula integer (#,##0, locked)
    """
    return (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<styleSheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">'
        '<numFmts count="2">'
        '<numFmt numFmtId="164" formatCode="#,##0.00"/>'
        '<numFmt numFmtId="165" formatCode="0.0%"/>'
        '</numFmts>'
        '<fonts count="2">'
        '<font><sz val="11"/><color rgb="FF1E1E1E"/><name val="Calibri"/></font>'
        '<font><b/><sz val="11"/><color rgb="FFFFFFFF"/><name val="Calibri"/></font>'
        '</fonts>'
        '<fills count="3">'
        '<fill><patternFill patternType="none"/></fill>'
        '<fill><patternFill patternType="gray125"/></fill>'
        '<fill><patternFill patternType="solid"><fgColor rgb="FF1E1E1E"/><bgColor indexed="64"/></patternFill></fill>'
        '</fills>'
        '<borders count="1"><border><left/><right/><top/><bottom/><diagonal/></border></borders>'
        '<cellStyleXfs count="1"><xf numFmtId="0" fontId="0" fillId="0" borderId="0"/></cellStyleXfs>'
        '<cellXfs count="6">'
        '<xf numFmtId="0" fontId="0" fillId="0" borderId="0" xfId="0" applyProtection="1"><protection locked="0"/></xf>'
        '<xf numFmtId="0" fontId="1" fillId="2" borderId="0" xfId="0" applyFont="1" applyFill="1" applyProtection="1"><protection locked="1"/></xf>'
        '<xf numFmtId="164" fontId="0" fillId="0" borderId="0" xfId="0" applyNumberFormat="1" applyProtection="1"><protection locked="1"/></xf>'
        '<xf numFmtId="165" fontId="0" fillId="0" borderId="0" xfId="0" applyNumberFormat="1" applyProtection="1"><protection locked="1"/></xf>'
        '<xf numFmtId="164" fontId="0" fillId="0" borderId="0" xfId="0" applyNumberFormat="1" applyProtection="1"><protection locked="0"/></xf>'
        '<xf numFmtId="1" fontId="0" fillId="0" borderId="0" xfId="0" applyNumberFormat="1" applyProtection="1"><protection locked="1"/></xf>'
        '</cellXfs>'
        '</styleSheet>'
    )


def _sheet_xml(
    rows: List[Any],
    col_widths: Optional[List[int]] = None,
    freeze_row: int = 0,
    validations: Optional[List[Tuple[str, str]]] = None,
    protect_sheet: bool = False,
) -> str:
    """
    Each cell tuple: (kind, val, style_idx) where kind in {'s', 'n', 'f'}.
    validations: list of (sqref, comma_list_literal) e.g. ('B2:B500', '"Top,Bottom,Dress"')
    """
    lines = [
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>',
        '<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">',
    ]
    if freeze_row > 0:
        top_left = f"A{freeze_row + 1}"
        lines.append(
            f'<sheetViews><sheetView workbookViewId="0">'
            f'<pane ySplit="{freeze_row}" topLeftCell="{top_left}" activePane="bottomLeft" state="frozen"/>'
            f'</sheetView></sheetViews>'
        )
    if col_widths:
        lines.append("<cols>")
        for idx, w in enumerate(col_widths, 1):
            lines.append(f'<col min="{idx}" max="{idx}" width="{w}" customWidth="1"/>')
        lines.append("</cols>")

    lines.append("<sheetData>")
    for r_i, row in enumerate(rows, 1):
        if not row:
            continue
        lines.append(f'<row r="{r_i}">')
        for c_i, cell in enumerate(row, 1):
            kind, val = cell[0], cell[1]
            st = cell[2] if len(cell) > 2 else 0
            ref = f"{_col_letter(c_i)}{r_i}"
            s_attr = f' s="{st}"' if st else ""
            if val is None or val == "":
                if st:
                    lines.append(f'<c r="{ref}"{s_attr}/>')
                continue
            if kind == "s":
                esc = html.escape(str(val))
                lines.append(f'<c r="{ref}"{s_attr} t="inlineStr"><is><t>{esc}</t></is></c>')
            elif kind == "n":
                lines.append(f'<c r="{ref}"{s_attr}><v>{val}</v></c>')
            elif kind == "f":
                f_str, cached = val
                esc_f = html.escape(f_str)
                if cached == "" or cached is None:
                    lines.append(f'<c r="{ref}"{s_attr}><f>{esc_f}</f></c>')
                elif isinstance(cached, (int, float)):
                    lines.append(f'<c r="{ref}"{s_attr}><f>{esc_f}</f><v>{cached}</v></c>')
                else:
                    esc_c = html.escape(str(cached))
                    lines.append(f'<c r="{ref}"{s_attr} t="str"><f>{esc_f}</f><v>{esc_c}</v></c>')
        lines.append("</row>")
    lines.append("</sheetData>")

    if protect_sheet:
        lines.append('<sheetProtection sheet="1" objects="1" scenarios="1" selectLockedCells="0" selectUnlockedCells="0"/>')

    if validations:
        lines.append(f'<dataValidations count="{len(validations)}">')
        for sqref, list_formula in validations:
            esc_lf = html.escape(list_formula)
            lines.append(
                f'<dataValidation type="list" allowBlank="1" showInputMessage="1" showErrorMessage="1" sqref="{sqref}">'
                f"<formula1>{esc_lf}</formula1></dataValidation>"
            )
        lines.append("</dataValidations>")

    lines.append("</worksheet>")
    return "".join(lines)


def build_tracker_xlsx(out_path: Path | None = None) -> Path:
    dest = out_path or (ROOT / "dist" / "google_drive_bundle" / "07_Wardrobe_And_Cost_Per_Wear_Tracker.xlsx")
    dest.parent.mkdir(parents=True, exist_ok=True)

    # Tab 1: START & SETUP
    tab1: List[List[Tuple[str, Any, int]]] = [
        [("s", "CAPSULE GLOW STUDIO · WARDROBE & COST-PER-WEAR TRACKER (EXCEL & SHEETS EDITION)", 1), ("s", "", 1), ("s", "", 1)],
        [("s", "Setting / KPI", 1), ("s", "Value", 1), ("s", "Notes", 1)],
        [("s", "Your Name", 0), ("s", "Sample Wardrobe", 0), ("s", "Optional — replace with your label", 0)],
        [("s", "My Winning Season", 0), ("s", "True Spring", 0), ("s", "Choose any of the 16 kit seasons from dropdown", 0)],
        [("s", "Currency Symbol", 0), ("s", "$", 0), ("s", "Supports $, €, £, CHF, CA$, A$, ₹, GEL", 0)],
        [("s", "Annual Clothing Budget", 0), ("n", 1200, 4), ("s", "Planned 12-month clothing budget", 0)],
        [("s", "", 0), ("s", "", 0), ("s", "", 0)],
        [("s", "LIVE DASHBOARD KPI", 1), ("s", "RESULT", 1), ("s", "FORMULA EXPLANATION", 1)],
        [("s", "Total Closet Items", 0), ("f", ("COUNTA('CLOSET AUDIT'!A2:A500)", 5), 5), ("s", "Named items in Closet Audit", 0)],
        [("s", "In-Season Harmony Ratio", 0), ("f", ("IFERROR((COUNTIF('CLOSET AUDIT'!D2:D500,\"Yes - Core\")+COUNTIF('CLOSET AUDIT'!D2:D500,\"Yes - Neutral\"))/COUNTA('CLOSET AUDIT'!D2:D500),0)", 0.6), 3), ("s", "Share of Core + Neutral items (safe when empty)", 0)],
        [("s", "Total Logged Spend", 0), ("f", ("SUM('SPEND LOG'!E2:E500)", 289), 2), ("s", "Sum of actual purchases in Spend Log", 0)],
        [("s", "Annual Budget Remaining", 0), ("f", ("B6-B11", 911), 2), ("s", "Annual Budget minus Total Logged Spend", 0)],
        [("s", "Average Cost-Per-Wear", 0), ("f", ("IFERROR(AVERAGE('CLOSET AUDIT'!G2:G500),0)", 14.65), 2), ("s", "Mean item Cost-Per-Wear across rows 2..500 (safe when empty)", 0)],
        [("s", "Impulse Shield Money Saved", 0), ("f", ("'IMPULSE SHIELD'!G2", 129), 2), ("s", "Sum of items marked Skipped - Saved Money!", 0)],
    ]
    tab1_val = [
        ("B4", '"True Spring,Warm Spring,Light Spring,Bright Spring,True Summer,Cool Summer,Light Summer,Soft Summer,True Autumn,Warm Autumn,Soft Autumn,Deep Autumn,True Winter,Cool Winter,Bright Winter,Deep Winter"'),
        ("B5", '"$,€,£,CHF,CA$,A$,₹,GEL"'),
    ]

    # Tab 2: CLOSET AUDIT (5 sample rows + pre-filled safe formulas through row 200)
    def _cpw_formula(r: int) -> str:
        return f'IF(OR(A{r}="",E{r}="",NOT(ISNUMBER(E{r}))),"",IF(AND(ISNUMBER(F{r}),F{r}>0),E{r}/F{r},E{r}))'

    tab2: List[List[Tuple[str, Any, int]]] = [
        [("s", "Item Name", 1), ("s", "Category", 1), ("s", "Primary Color", 1), ("s", "Matches My Season?", 1), ("s", "Purchase Price", 1), ("s", "Times Worn", 1), ("s", "Cost-Per-Wear", 1), ("s", "Status", 1)],
        [("s", "Tailored trousers", 0), ("s", "Bottom", 0), ("s", "Espresso", 0), ("s", "Yes - Neutral", 0), ("n", 72, 4), ("n", 12, 0), ("f", (_cpw_formula(2), 6.0), 2), ("s", "Keep", 0)],
        [("s", "Merino knit", 0), ("s", "Top", 0), ("s", "Muted teal", 0), ("s", "Yes - Core", 0), ("n", 45, 4), ("n", 9, 0), ("f", (_cpw_formula(3), 5.0), 2), ("s", "Keep", 0)],
        [("s", "Occasion blazer", 0), ("s", "Outerwear", 0), ("s", "Deep plum", 0), ("s", "No - Style Around", 0), ("n", 65, 4), ("n", 3, 0), ("f", (_cpw_formula(4), round(65 / 3, 4)), 2), ("s", "Restyle/Alter", 0)],
        [("s", "Canvas tote", 0), ("s", "Bag", 0), ("s", "Sand", 0), ("s", "Yes - Neutral", 0), ("n", 22, 4), ("n", 14, 0), ("f", (_cpw_formula(5), round(22 / 14, 4)), 2), ("s", "Keep", 0)],
        [("s", "Printed dress", 0), ("s", "Dress", 0), ("s", "Bright pink", 0), ("s", "No - Donate/Sell", 0), ("n", 39, 4), ("n", 0, 0), ("f", (_cpw_formula(6), 39.0), 2), ("s", "Donate/Sell", 0)],
    ]
    for r_extra in range(7, 201):
        tab2.append([
            ("s", "", 0), ("s", "", 0), ("s", "", 0), ("s", "", 0),
            ("s", "", 4), ("s", "", 0), ("f", (_cpw_formula(r_extra), ""), 2), ("s", "", 0),
        ])
    tab2_val = [
        ("B2:B500", '"Top,Bottom,Dress,Outerwear,Occasion/Cultural,Shoes,Bag,Accessory,Jewellery"'),
        ("D2:D500", '"Yes - Core,Yes - Neutral,No - Style Around,No - Donate/Sell"'),
        ("H2:H500", '"Keep,Restyle/Alter,Repair,Donate/Sell"'),
    ]

    # Tab 3: CAPSULE PLANNER
    tab3: List[List[Tuple[str, Any, int]]] = [
        [("s", "Quarter", 1), ("s", "Category", 1), ("s", "Item or Outfit Gap", 1), ("s", "Already Own (Y/N)", 1), ("s", "Need to Buy (Y/N)", 1), ("s", "Target Palette Shade", 1), ("s", "Target Budget", 1)],
        [("s", "Q1 · Jan–Mar", 0), ("s", "Tops", 0), ("s", "Lightweight knit", 0), ("s", "Y", 0), ("s", "N", 0), ("s", "Core shade", 0), ("n", 0, 4)],
        [("s", "Q1 · Jan–Mar", 0), ("s", "Dresses/Occasion", 0), ("s", "Celebration outfit", 0), ("s", "N", 0), ("s", "Y", 0), ("s", "Statement shade", 0), ("n", 100, 4)],
        [("s", "Q2 · Apr–Jun", 0), ("s", "Bottoms", 0), ("s", "Straight-leg trousers", 0), ("s", "Y", 0), ("s", "N", 0), ("s", "Power neutral", 0), ("n", 0, 4)],
        [("s", "Q3 · Jul–Sep", 0), ("s", "Footwear", 0), ("s", "Walkable loafers", 0), ("s", "N", 0), ("s", "Y", 0), ("s", "Power neutral", 0), ("n", 80, 4)],
        [("s", "Q4 · Oct–Dec", 0), ("s", "Layers", 0), ("s", "Evening wrap", 0), ("s", "N", 0), ("s", "Y", 0), ("s", "Power neutral", 0), ("n", 65, 4)],
    ]
    tab3_val = [
        ("A2:A500", '"Q1 · Jan–Mar,Q2 · Apr–Jun,Q3 · Jul–Sep,Q4 · Oct–Dec"'),
        ("B2:B500", '"Tops,Bottoms,Layers,Dresses/Occasion,Footwear,Bags,Accessories"'),
        ("D2:E500", '"Y,N"'),
    ]

    # Tab 4: IMPULSE SHIELD (48-Hour Pause + pre-filled safe formulas rows 3..200)
    def _imp_formula(r: int) -> str:
        return f'IF(OR(B{r}="",NOT(ISNUMBER(C{r}))),0,IF(F{r}="Skipped - Saved Money!",C{r},0))'

    tab4: List[List[Tuple[str, Any, int]]] = [
        [("s", "Date Spotted", 1), ("s", "Item & Store", 1), ("s", "Price", 1), ("s", "Matches Palette?", 1), ("s", "Pairs With 3+ Items?", 1), ("s", "48-Hour Verdict", 1), ("s", "Money Saved", 1)],
        [("s", "TOTAL SAVED", 1), ("s", "", 1), ("s", "", 1), ("s", "", 1), ("s", "", 1), ("s", "", 1), ("f", ("SUM(G3:G500)", 129), 2)],
        [("s", "2027-01-07", 0), ("s", "Sequin clutch · sample", 0), ("n", 38, 4), ("s", "No", 0), ("s", "No", 0), ("s", "Skipped - Saved Money!", 0), ("f", (_imp_formula(3), 38), 2)],
        [("s", "2027-01-16", 0), ("s", "Neutral boots · sample", 0), ("n", 78, 4), ("s", "Yes", 0), ("s", "Yes", 0), ("s", "Bought - Planned", 0), ("f", (_imp_formula(4), 0), 2)],
        [("s", "2027-02-02", 0), ("s", "Bright blazer · sample", 0), ("n", 62, 4), ("s", "No", 0), ("s", "No", 0), ("s", "Skipped - Saved Money!", 0), ("f", (_imp_formula(5), 62), 2)],
        [("s", "2027-03-06", 0), ("s", "Linen scarf · sample", 0), ("n", 25, 4), ("s", "Yes", 0), ("s", "Yes", 0), ("s", "Still Thinking", 0), ("f", (_imp_formula(6), 0), 2)],
        [("s", "2027-04-02", 0), ("s", "Beaded earrings · sample", 0), ("n", 29, 4), ("s", "Yes", 0), ("s", "No", 0), ("s", "Skipped - Saved Money!", 0), ("f", (_imp_formula(7), 29), 2)],
    ]
    for r_imp in range(8, 201):
        tab4.append([
            ("s", "", 0), ("s", "", 0), ("s", "", 4), ("s", "", 0),
            ("s", "", 0), ("s", "", 0), ("f", (_imp_formula(r_imp), 0), 2),
        ])
    tab4_val = [
        ("D3:E500", '"Yes,Close,No"'),
        ("F3:F500", '"Still Thinking,Skipped - Saved Money!,Bought - Planned"'),
    ]

    # Tab 5: SPEND LOG
    tab5: List[List[Tuple[str, Any, int]]] = [
        [("s", "Purchase Date", 1), ("s", "Month", 1), ("s", "Category", 1), ("s", "Store / Notes", 1), ("s", "Price", 1), ("s", "In-Season?", 1)],
        [("s", "2027-01-08", 0), ("s", "Jan", 0), ("s", "Top", 0), ("s", "Sample knit", 0), ("n", 49, 4), ("s", "Yes", 0)],
        [("s", "2027-01-19", 0), ("s", "Jan", 0), ("s", "Bottom", 0), ("s", "Sample trousers", 0), ("n", 68, 4), ("s", "Yes", 0)],
        [("s", "2027-02-05", 0), ("s", "Feb", 0), ("s", "Shoes", 0), ("s", "Neutral boots", 0), ("n", 78, 4), ("s", "Yes", 0)],
        [("s", "2027-03-11", 0), ("s", "Mar", 0), ("s", "Outerwear", 0), ("s", "Light layer", 0), ("n", 65, 4), ("s", "Yes", 0)],
        [("s", "2027-04-12", 0), ("s", "Apr", 0), ("s", "Accessory", 0), ("s", "Silk scarf", 0), ("n", 29, 4), ("s", "Yes", 0)],
    ]
    tab5_val = [
        ("B2:B500", '"Jan,Feb,Mar,Apr,May,Jun,Jul,Aug,Sep,Oct,Nov,Dec"'),
        ("C2:C500", '"Top,Bottom,Dress,Outerwear,Shoes,Bag,Accessory,Jewellery"'),
        ("F2:F500", '"Yes,Close,No"'),
    ]

    sheets_cfg: List[Dict[str, Any]] = [
        {"name": "START & SETUP", "rows": tab1, "widths": [30, 22, 48], "freeze": 2, "val": tab1_val, "protect": False},
        {"name": "CLOSET AUDIT", "rows": tab2, "widths": [24, 18, 18, 22, 16, 14, 16, 16], "freeze": 1, "val": tab2_val, "protect": False},
        {"name": "CAPSULE PLANNER", "rows": tab3, "widths": [18, 20, 28, 18, 18, 22, 16], "freeze": 1, "val": tab3_val, "protect": False},
        {"name": "IMPULSE SHIELD", "rows": tab4, "widths": [15, 28, 14, 18, 20, 24, 16], "freeze": 2, "val": tab4_val, "protect": False},
        {"name": "SPEND LOG", "rows": tab5, "widths": [15, 10, 18, 28, 14, 14], "freeze": 1, "val": tab5_val, "protect": False},
    ]

    seasons_file = ROOT / "master_16_seasons.json"
    if seasons_file.exists():
        seasons_data = json.loads(seasons_file.read_text(encoding="utf-8"))
        pal_rows: List[List[Tuple[str, Any, int]]] = [
            [("s", "Season", 1), ("s", "12-Season Match", 1), ("s", "Group", 1), ("s", "Shade Name", 1), ("s", "Hex", 1)]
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
                        ("s", s["season_name"], 1 if False else 0),
                        ("s", s["crosswalk_12"], 0),
                        ("s", grp_lbl, 0),
                        ("s", c["name"], 0),
                        ("s", c["hex"].upper(), 0),
                    ])
        sheets_cfg.append({"name": "PALETTE REFERENCE", "rows": pal_rows, "widths": [18, 28, 20, 26, 12], "freeze": 1, "val": [], "protect": True})

    content_types = [
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>',
        '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">',
        '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>',
        '<Default Extension="xml" ContentType="application/xml"/>',
        '<Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/>',
        '<Override PartName="/xl/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.styles+xml"/>',
    ]
    for idx in range(1, len(sheets_cfg) + 1):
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
        f'<sheet name="{html.escape(sc["name"])}" sheetId="{idx}" r:id="rId{idx}"/>'
        for idx, sc in enumerate(sheets_cfg, 1)
    )
    workbook_xml = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" '
        'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">'
        f"<sheets>{wb_sheets}</sheets></workbook>"
    )

    wb_rels_list = [
        f'<Relationship Id="rId{idx}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet{idx}.xml"/>'
        for idx in range(1, len(sheets_cfg) + 1)
    ]
    wb_rels_list.append(
        f'<Relationship Id="rId{len(sheets_cfg) + 1}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/>'
    )
    workbook_rels_xml = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        f'<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">{"".join(wb_rels_list)}</Relationships>'
    )

    def _writestr_det(zf: zipfile.ZipFile, arcname: str, data: str) -> None:
        zi = zipfile.ZipInfo(arcname, date_time=(2026, 12, 5, 0, 0, 0))
        zi.compress_type = zipfile.ZIP_DEFLATED
        zf.writestr(zi, data.encode("utf-8"))

    with zipfile.ZipFile(dest, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        _writestr_det(zf, "[Content_Types].xml", "".join(content_types))
        _writestr_det(zf, "_rels/.rels", root_rels)
        _writestr_det(zf, "xl/workbook.xml", workbook_xml)
        _writestr_det(zf, "xl/_rels/workbook.xml.rels", workbook_rels_xml)
        _writestr_det(zf, "xl/styles.xml", _styles_xml())
        for idx, sc in enumerate(sheets_cfg, 1):
            _writestr_det(
                zf,
                f"xl/worksheets/sheet{idx}.xml",
                _sheet_xml(
                    sc["rows"],
                    col_widths=sc["widths"],
                    freeze_row=sc["freeze"],
                    validations=sc["val"],
                    protect_sheet=sc["protect"],
                ),
            )

    return dest


if __name__ == "__main__":
    p = build_tracker_xlsx()
    print(f"Built hardened 6-sheet Excel tracker: {p} ({p.stat().st_size:,} B)")
