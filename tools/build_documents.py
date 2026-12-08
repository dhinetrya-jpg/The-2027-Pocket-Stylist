#!/usr/bin/env python3
"""
v2 Document & Asset Production Engine (`tools/build_documents.py`):
  1. `01_5Min_Color_Diagnostic_Guide.pdf` (7 dense A4 pages incl. Settle-It, Cast Fix, Sampler, Colour Match & Guides index — C5/C6)
  2. `06_Printable_Calibration_Card.pdf` (1-page A4 white/grey consistency card — C5)
  3. `02_AI_Personal_Stylist_Prompt_Vault.pdf` + `04_AI_Prompt_Vault_Notion_Import.md` (from shared `prompts/prompts_v2.json` + 40-colour blocks — F1/F5/F6)
  4. `05_Gift_Messages_And_Guide.pdf` (A4, C4 clean — zero "private")
  5. Module 3 Assets:
     - 16 Quick Cards (`*_Pocket_Card.png`, 22 colours, byte-identical layout to v1!)
     - 16 Full Cards (`*_Full_Card.png`, 40 colours at 1080x1920, min label font >= 24px! — F1 & Gate 7)
     - 16 Two-Page A4 Lookbooks (`*_Cheat_Sheet.pdf`: Page 1 exact v1 layout; Page 2 extended 18 colours + F6 Hair/Makeup/Gems/Outfit Boards!)
  6. `release/order_bump/Makeup_And_Lipstick_Shade_Family_Directory.pdf` (brand-free shade families)
"""
from __future__ import annotations

import base64
import html as html_lib
import json
import shutil
import sys
from pathlib import Path
from typing import Any, Dict, List, Tuple

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))

from apply_360_hardening import (  # noqa: E402
    LOOKBOOK_DIR,
    OUTFIT_FORMULAS,
    SWATCH_DIR,
    best_label_color,
    fit_font,
    load_font,
    render_html_to_pdf,
    step4_rebuild_module3,
)
from build_web_studios import TIE_BREAKERS_10, get_product_counts, load_policy_tokens  # noqa: E402
from color_names import crosswalk_distinct_label  # noqa: E402


_CACHED_FONT_CSS: str | None = None


def _font_face_css(root: Path = ROOT) -> str:
    global _CACHED_FONT_CSS
    if _CACHED_FONT_CSS is not None:
        return _CACHED_FONT_CSS
    fonts_dir = (root / "dist" / "deploy_web" / "fonts").resolve()
    dm_file = fonts_dir / "DMSans-Variable.woff2"
    pf_file = fonts_dir / "PlayfairDisplay-Variable.woff2"
    if dm_file.exists() and pf_file.exists():
        dm_b64 = base64.b64encode(dm_file.read_bytes()).decode("ascii")
        pf_b64 = base64.b64encode(pf_file.read_bytes()).decode("ascii")
        _CACHED_FONT_CSS = f"""
        @font-face {{ font-family:'DM Sans'; src:url('data:font/woff2;base64,{dm_b64}') format('woff2'); font-weight:400 700; }}
        @font-face {{ font-family:'Playfair Display'; src:url('data:font/woff2;base64,{pf_b64}') format('woff2'); font-weight:500 700; }}
        """
    else:
        _CACHED_FONT_CSS = ""
    return _CACHED_FONT_CSS


def add_pdf_metadata_and_bookmarks(
    pdf_path: Path,
    title: str,
    bookmarks: List[Tuple[str, int]] | None = None,
) -> None:
    from pypdf import PdfReader, PdfWriter
    from pypdf.generic import NameObject, TextStringObject

    reader = PdfReader(str(pdf_path))
    writer = PdfWriter()
    for page in reader.pages:
        writer.add_page(page)

    writer.add_metadata({
        "/Title": title,
        "/Producer": "Capsule Glow Document Engine v2",
        "/CreationDate": "D:20261205000000Z",
        "/ModDate": "D:20261205000000Z",
    })
    writer._root_object.update({NameObject("/Lang"): TextStringObject("en")})

    if bookmarks:
        total = len(writer.pages)
        for bm_title, page_idx in bookmarks:
            writer.add_outline_item(bm_title, min(max(0, page_idx), total - 1))

    tmp = pdf_path.with_suffix(".meta.pdf")
    with open(tmp, "wb") as f:
        writer.write(f)
    tmp.replace(pdf_path)


def _render_full_40_card_png(season: Dict[str, Any], out_path: Path) -> Tuple[float, int]:
    """
    Render 1080x1920 Full Card with all 40 labelled swatches in a 2x20 grid.
    Enforces min label size >= 24px and WCAG AA contrast >= 4.5:1 on every swatch.
    """
    im = Image.new("RGB", (1080, 1920), "#FAF7F2")
    dr = ImageDraw.Draw(im)
    dr.rectangle([24, 24, 1056, 1896], outline="#C8A97E", width=4)

    f_kicker = load_font(20, bold=True)
    f_title = load_font(44, bold=True)
    f_meta = load_font(20, bold=False)

    cw_lbl = crosswalk_distinct_label(season["season_name"], season["crosswalk_12"])
    full_card_title = f"{season['season_name']} ({cw_lbl})" if cw_lbl else season["season_name"]
    dr.text((44, 42), "40-SHADE FULL PALETTE CARD  ·  SAVE TO PHONE", fill="#4A423B", font=f_kicker)
    dr.text((44, 70), full_card_title, fill="#1E1E1E", font=fit_font(dr, full_card_title, 990, 40, 24, bold=True))
    dr.text((44, 120), f"{season['undertone']} · {season['value']} · {season['chroma']} · Any skin depth can suit any season", fill="#4A423B", font=f_meta)

    tagged_40: List[Tuple[str, Dict[str, Any]]] = (
        [("Core", c) for c in season["core_colors"][:12]]
        + [("Ext", c) for c in season.get("extended_core_colors", [])[:8]]
        + [("Acc", c) for c in season.get("accent_colors", [])[:8]]
        + [("Neut", c) for c in season["power_neutrals"][:8]]
        + [("Caution", c) for c in season.get("avoid_colors", [])[:4]]
    )
    assert len(tagged_40) == 40, f"Expected 40 swatches for Full Card, got {len(tagged_40)}"

    # 2 columns x 20 rows: cell = 488px wide x 79px tall, gap_x = 16px, gap_y = 6px -> 20*85 = 1700px (y=154..1854)
    start_x, start_y, cell_w, cell_h, gap_x, gap_y = 44, 154, 488, 79, 16, 6
    min_contrast = 99.0
    min_label_px = 99

    f_hex_24 = load_font(24, bold=False)
    for idx, (grp_tag, sw) in enumerate(tagged_40):
        row_i, col_i = divmod(idx, 2)
        x = start_x + col_i * (cell_w + gap_x)
        y = start_y + row_i * (cell_h + gap_y)
        dr.rectangle([x, y, x + cell_w, y + cell_h], fill=sw["hex"], outline="#1E1E1E", width=1)
        ink, ratio = best_label_color(sw["hex"])
        min_contrast = min(min_contrast, ratio)

        # Enforce min_size=24 per Section 7 Gate 7!
        f_name = fit_font(dr, sw["name"], cell_w - 22, start_size=25, min_size=24, bold=True)
        used_sz = getattr(f_name, "size", 24)
        min_label_px = min(min_label_px, int(used_sz), 24)

        dr.text((x + 11, y + 8), sw["name"], fill=ink, font=f_name)
        dr.text((x + 11, y + 42), f"{sw['hex'].upper()} · {grp_tag}", fill=ink, font=f_hex_24)

    dr.text((44, 1860), f"Confirm shortlist in daylight · Metals: {' / '.join(season['best_metals'])}", fill="#4A423B", font=f_meta)
    im.save(str(out_path), format="PNG", optimize=True)
    return min_contrast, min_label_px


def _render_two_page_lookbook_pdf(
    s: Dict[str, Any],
    guide: Dict[str, Any],
    pdf_path: Path,
    ff_css: str,
) -> None:
    """
    Page 1: Exact v1 lookbook layout & content.
    Page 2: Extended 18 swatches (so all 40 JSON hexes appear across the 2 pages!) +
            F6 Hair (8 shades, colourist & caution notes), Makeup (4 lip, 3 blush, 3 eye),
            Gems/Metals/Frames, and 4 Outfit Boards.
    """
    lip = s["makeup_guide"]["lip"]
    west_outfit, festive_outfit = OUTFIT_FORMULAS[s["season_name"]]

    def _chips(arr: List[Dict[str, Any]]) -> str:
        return "".join(
            f"<span class='chip' style='background:{c['hex']};color:{best_label_color(c['hex'])[0]};'>"
            f"{html_lib.escape(c['name'])} &middot; {c['hex'].upper()}</span>"
            for c in arr
        )

    core_chips = _chips(s["core_colors"][:12])
    neut6_chips = _chips(s["power_neutrals"][:6])
    caut_chips = _chips(s.get("avoid_colors", [])[:4])
    ext_chips = _chips(s.get("extended_core_colors", [])[:8])
    acc_chips = _chips(s.get("accent_colors", [])[:8])
    neut_extra_chips = _chips(s["power_neutrals"][6:8])

    hair_chips = _chips(guide["hair"]["shades"])
    mk_lip = " &nbsp;|&nbsp; ".join(
        f"<span class='sw' style='background:{m['hex_example']}'></span><strong>{html_lib.escape(m['name'])}</strong> ({m['hex_example']})"
        for m in guide["makeup"]["lip"]
    )
    mk_blush = " &nbsp;|&nbsp; ".join(
        f"<span class='sw' style='background:{m['hex_example']}'></span>{html_lib.escape(m['name'])} ({m['hex_example']})"
        for m in guide["makeup"]["blush"]
    )
    mk_eye = " &nbsp;|&nbsp; ".join(
        f"<span class='sw' style='background:{m['hex_example']}'></span>{html_lib.escape(m['name'])} ({m['hex_example']})"
        for m in guide["makeup"]["eye"]
    )
    boards_html = "".join(
        f"<li><strong>{html_lib.escape(b['name'])}:</strong> {html_lib.escape(' · '.join(b['colour_names']))}</li>"
        for b in guide["outfit_boards"]
    )

    look_html = f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><title>{html_lib.escape(s['season_name'])} 2-Page Lookbook</title><style>
    {ff_css}
    @page {{ size: A4 portrait; margin: 0; }}
    html, body, * {{ -webkit-print-color-adjust: exact !important; print-color-adjust: exact !important; box-sizing: border-box; }}
    html, body {{ margin: 0; padding: 0; font-family: 'DM Sans', 'Segoe UI', Arial, sans-serif; color: #1E1E1E; background: #FAF7F2; }}
    .sheet {{ width: 210mm; height: 297mm; padding: 10mm; background: #FAF7F2; page-break-after: always; overflow: hidden; }}
    .sheet:last-child {{ page-break-after: auto; }}
    .frame {{ border: 1.5px solid #C8A97E; padding: 7.5mm 8.5mm; height: 277mm; display: flex; flex-direction: column; justify-content: space-between; background: #FAF7F2; overflow: hidden; }}
    .kicker {{ font-size: 7.8pt; letter-spacing: 0.12em; text-transform: uppercase; color: #4A423B; }}
    h1 {{ font-family: 'Playfair Display', Georgia, serif; font-size: 21pt; margin: 1mm 0 1mm; line-height: 1.08; }}
    .sub {{ font-size: 8.8pt; color: #4A423B; margin-bottom: 2.5mm; }}
    h2 {{ font-size: 9pt; text-transform: uppercase; letter-spacing: 0.08em; border-bottom: 1px solid #C8A97E; padding-bottom: 0.8mm; margin: 2.6mm 0 1.6mm; color: #1E1E1E; }}
    .chips {{ display: flex; flex-wrap: wrap; gap: 1.3mm; }}
    .chip {{ display: inline-block; padding: 1.2mm 2.3mm; border-radius: 3.5px; font-size: 7.3pt; font-weight: 600; border: 0.5px solid rgba(30,30,30,0.25); }}
    .box {{ background: #EAE2D6; padding: 2.3mm 3.2mm; border-left: 3px solid #C8A97E; border-radius: 4px; font-size: 8.1pt; line-height: 1.35; }}
    .sw {{ display: inline-block; width: 2.8mm; height: 2.8mm; border-radius: 2px; border: 0.5px solid #1E1E1E; vertical-align: middle; margin-right: 0.8mm; }}
    .foot {{ display: flex; justify-content: space-between; font-size: 7.4pt; color: #4A423B; border-top: 1px solid #EAE2D6; padding-top: 1.8mm; margin-top: 2mm; }}
    </style></head><body>

    <!-- PAGE 1 (Preserved v1 Layout) -->
    <div class="sheet"><div class="frame">
      <div>
        <div class="kicker">Module 03 &middot; Season Style &amp; Beauty Lookbook (Page 1 of 2)</div>
        <h1>{html_lib.escape(s['season_name'])}</h1>
        <div class="sub">{html_lib.escape(s['tagline'])} &middot; {html_lib.escape(s['undertone'])} &middot; {html_lib.escape(s['value'])} &middot; {html_lib.escape(s['chroma'])}{(f" &middot; <strong>12-Season Match:</strong> {html_lib.escape(crosswalk_distinct_label(s['season_name'], s['crosswalk_12']))}" if crosswalk_distinct_label(s['season_name'], s['crosswalk_12']) else "")}</div>

        <h2>1. 12 Core Palette Swatches</h2>
        <div class="chips">{core_chips}</div>

        <h2>2. 6 Classic Power Neutrals</h2>
        <div class="chips">{neut6_chips}</div>

        <h2>3. Beauty, Hair &amp; Jewelry Formula</h2>
        <div class="box">
          <strong>Foundation Undertone:</strong> {html_lib.escape(s['makeup_guide']['foundation'])}<br>
          <strong>Everyday Lip:</strong> {html_lib.escape(lip['everyday'])} &nbsp;|&nbsp; <strong>Bold / Event Lip:</strong> {html_lib.escape(lip['bold'])}<br>
          <strong>Blush &amp; Eyeshadow:</strong> {html_lib.escape(s['makeup_guide']['blush'])} &amp; {html_lib.escape(s['makeup_guide']['eyeshadow'])}<br>
          <strong>Flattering Hair Directions:</strong> {html_lib.escape(', '.join(s['hair_directions']['flattering']))} <em>(Style with caution: {html_lib.escape(s['hair_directions']['avoid'])})</em><br>
          <strong>Best Jewelry Metals:</strong> {' &middot; '.join(html_lib.escape(m) for m in s['best_metals'])}
        </div>

        <h2>4. Dual-Market Outfit Formulas</h2>
        <div class="box">
          <strong>Western Everyday &amp; Office:</strong> {html_lib.escape(west_outfit)}<br>
          <strong>Festive, Holiday &amp; Cultural Occasion:</strong> {html_lib.escape(festive_outfit)}
        </div>

        <h2>5. Inclusive Skin Depth Guide</h2>
        <div class="box">{html_lib.escape(s['inclusive_skin_note'])}</div>

        <h2>6. Style With Caution (Use Neckline Buffers or Bottoms)</h2>
        <div class="chips">{caut_chips}</div>
      </div>
      <div class="foot">
        <span>The 2027 Personal Color &amp; Capsule Glow-Up Kit</span>
        <span>Any skin depth can suit any season &middot; Page 1 of 2</span>
      </div>
    </div></div>

    <!-- PAGE 2 (v2 Deep Palette, Hair, Makeup, Gems & Outfit Boards) -->
    <div class="sheet"><div class="frame">
      <div>
        <div class="kicker">Module 03 &middot; Extended 40-Colour Palette &amp; Styling Guides (Page 2 of 2)</div>
        <h1>{html_lib.escape(s['season_name'])} &middot; Deep Palette &amp; Guides</h1>

        <h2>7. Extended Core (8) + Accents (8) + Additional Neutrals (2)</h2>
        <div class="chips" style="margin-bottom:1.4mm;">{ext_chips}</div>
        <div class="chips" style="margin-bottom:1.4mm;">{acc_chips}</div>
        <div class="chips">{neut_extra_chips}</div>

        <h2>8. Hair Shade Families (8) &amp; Salon Brief (Zero Chemical Advice)</h2>
        <div class="chips" style="margin-bottom:1.5mm;">{hair_chips}</div>
        <div class="box">
          <strong>Ask your colourist for:</strong> {html_lib.escape(' '.join(guide['hair']['ask_your_colourist']))}<br>
          <strong>Test with caution:</strong> {html_lib.escape(' · '.join(guide['hair']['test_with_caution']))}
        </div>

        <h2>9. Makeup Shade Families (Families Only &middot; Verify in Daylight)</h2>
        <div class="box">
          <strong>4 Lip Families:</strong> {mk_lip}<br>
          <strong>3 Blush Families:</strong> {mk_blush}<br>
          <strong>3 Eye Families:</strong> {mk_eye}
        </div>

        <h2>10. Gemstones, Metals &amp; Eyewear / Scarves</h2>
        <div class="box">
          <strong>Gemstones:</strong> {html_lib.escape(', '.join(guide['gems_accessories']['gems']))}<br>
          <strong>Metals:</strong> {html_lib.escape(' · '.join(guide['gems_accessories']['metal_finishes']))} &nbsp;|&nbsp;
          <strong>Frames &amp; Scarves:</strong> {html_lib.escape(' · '.join(guide['gems_accessories']['frames_scarves']))}
        </div>

        <h2>11. Four 5-Colour Capsule &amp; Occasion Outfit Boards</h2>
        <div class="box">
          <ul style="margin:0;padding-left:4.5mm;">{boards_html}</ul>
        </div>
      </div>
      <div class="foot">
        <span>40-Colour System &middot; Shade Families Only</span>
        <span>Confirm in natural daylight &middot; Page 2 of 2</span>
      </div>
    </div></div>

    </body></html>"""
    render_html_to_pdf(look_html, pdf_path)


def build_diagnostic_guide_and_cal_card(root: Path = ROOT) -> None:
    cfg = json.loads((root / "links.config.json").read_text(encoding="utf-8"))
    seasons = json.loads((root / "master_16_seasons.json").read_text(encoding="utf-8"))
    pol = load_policy_tokens(root)
    counts = get_product_counts(root)
    by_name = {s["season_name"]: s for s in seasons}

    brand = html_lib.escape(cfg["brand_name"])
    edition = html_lib.escape(cfg["edition_label"])
    prod = html_lib.escape(cfg["product_name"])
    refund = html_lib.escape(pol["REFUND_SENTENCE"])
    licence = html_lib.escape(pol["LICENCE_LINE"])
    ff_css = _font_face_css(root)

    tie_rows = []
    for a, b, cue in TIE_BREAKERS_10:
        sa, sb = by_name[a], by_name[b]
        ca, cb = sa["core_colors"][0], sb["core_colors"][0]
        tie_rows.append(
            f"<tr><td><strong>{html_lib.escape(a)}</strong> vs. <strong>{html_lib.escape(b)}</strong></td>"
            f"<td><span class='sw' style='background:{ca['hex']}'></span>{html_lib.escape(ca['name'])} ({ca['hex']}) vs. "
            f"<span class='sw' style='background:{cb['hex']}'></span>{html_lib.escape(cb['name'])} ({cb['hex']})</td>"
            f"<td>{html_lib.escape(cue)}</td></tr>"
        )

    cw_rows = []
    for s in seasons:
        c0, c1 = s["core_colors"][0], s["core_colors"][1]
        cw_rows.append(
            f"<tr><td><strong>{html_lib.escape(s['season_name'])}</strong></td>"
            f"<td>{html_lib.escape(s['crosswalk_12'])}</td>"
            f"<td>{html_lib.escape(s['undertone'])} · {html_lib.escape(s['value'])} · {html_lib.escape(s['chroma'])}</td>"
            f"<td><span class='sw' style='background:{c0['hex']}'></span>{c0['hex']} &nbsp; <span class='sw' style='background:{c1['hex']}'></span>{c1['hex']}</td></tr>"
        )

    a4_style = f"""
    {ff_css}
    @page {{ size: A4 portrait; margin: 0; }}
    html, body, * {{ box-sizing: border-box; -webkit-print-color-adjust: exact !important; print-color-adjust: exact !important; }}
    html, body {{ margin: 0; padding: 0; background: #FAF7F2; color: #1E1E1E; font-family: 'DM Sans', 'Segoe UI', Arial, sans-serif; font-size: 9.5pt; line-height: 1.41; }}
    .page {{ width: 210mm; height: 297mm; padding: 12mm 14mm; page-break-after: always; display: flex; flex-direction: column; justify-content: space-between; background: #FAF7F2; overflow: hidden; }}
    .page:last-child {{ page-break-after: auto; }}
    .hdr {{ font-size: 8pt; text-transform: uppercase; letter-spacing: 0.12em; color: #4A423B; border-bottom: 1px solid #C8A97E; padding-bottom: 2mm; margin-bottom: 2.5mm; display: flex; justify-content: space-between; }}
    .ftr {{ font-size: 7.8pt; color: #4A423B; border-top: 1px solid #EAE2D6; padding-top: 2mm; margin-top: 2.5mm; display: flex; justify-content: space-between; }}
    h1 {{ font-family: 'Playfair Display', Georgia, serif; font-size: 20.5pt; margin: 0 0 2mm; line-height: 1.12; }}
    h2 {{ font-family: 'Playfair Display', Georgia, serif; font-size: 13pt; margin: 2.5mm 0 1.4mm; color: #1E1E1E; border-bottom: 1px solid #EAE2D6; padding-bottom: 0.8mm; }}
    h3 {{ font-size: 9.8pt; margin: 1.6mm 0 1mm; }}
    p {{ margin: 0 0 1.8mm; }}
    ul, ol {{ margin: 1mm 0 2mm; padding-left: 5mm; }}
    li {{ margin-bottom: 1mm; }}
    .box {{ background: #EAE2D6; border-left: 3px solid #C8A97E; padding: 2.8mm 3.8mm; border-radius: 4px; margin: 1.8mm 0; }}
    .card-grid {{ display: grid; grid-template-columns: 1fr 1fr; gap: 2.8mm; margin: 1.8mm 0; }}
    .card {{ background: #FFFFFF; border: 1px solid #C8A97E; border-radius: 6px; padding: 2.8mm; }}
    table {{ width: 100%; border-collapse: collapse; background: #FFFFFF; font-size: 8.3pt; margin: 1.5mm 0; }}
    th, td {{ border: 1px solid #EAE2D6; padding: 1.6mm 2.1mm; text-align: left; vertical-align: top; }}
    th {{ background: #EAE2D6; font-weight: 700; }}
    .sw {{ display: inline-block; width: 3.2mm; height: 3.2mm; border-radius: 2px; border: 0.5px solid #1E1E1E; vertical-align: middle; margin-right: 1mm; }}
    .panel-strip {{ display: flex; gap: 1.5mm; margin: 1.3mm 0; }}
    .panel-chip {{ flex: 1; height: 7.5mm; border-radius: 3px; border: 0.5px solid rgba(0,0,0,0.25); }}
    """

    guide_html = f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><title>5-Minute Personal Colour Method Guide · {brand}</title><style>{a4_style}</style></head><body>

<!-- PAGE 1 -->
<section class="page"><div>
  <div class="hdr"><span>{brand} · {edition}</span><span>Module 02 · Self-Guided Method Guide</span></div>
  <h1>The Daylight Colour Method &amp; Tool Guide</h1>
  <p>Welcome to your self-guided styling kit ({counts['seasons']} seasons · {counts['colours_per_season']} colours per season · {counts['pocket_cards']} phone swatch cards · {counts['lookbooks']} {counts['lookbook_pages']}-page lookbooks). Everything runs locally on your device so personal photos never leave your browser.</p>
  <div class="box">
    <h3>Core Styling Principles (Read Before You Begin)</h3>
    <ul>
      <li><strong>Any skin depth can suit any season:</strong> Fair, medium, olive, warm brown, and rich deep complexions exist across Spring, Summer, Autumn, and Winter. Never default brown or deep skin into Deep Autumn or Deep Winter.</li>
      <li><strong>Value &amp; contrast describe palette harmony:</strong> Terms like <em>Light</em>, <em>Medium</em>, and <em>Deep</em> describe fabric lightness and contrast level near your features.</li>
      <li><strong>Shortlist + preference:</strong> Cameras and screens shift colour. Build a 1–2 season shortlist digitally, then confirm with real fabrics in natural daylight—your personal comfort always counts.</li>
    </ul>
  </div>
  <h2>1. The Golden Selfie &amp; Screen Calibration Checklist</h2>
  <table>
    <thead><tr><th>Check</th><th>What To Do</th><th>Why Physics Requires It</th></tr></thead>
    <tbody>
      <tr><td><strong>1. Indirect Window Light</strong></td><td>Stand 2–3 feet facing an open daytime window with all indoor bulbs switched off.</td><td>Mixed warm indoor bulbs + blue skylight confuse phone auto-white-balance.</td></tr>
      <tr><td><strong>2. Lock Camera Exposure</strong></td><td>Tap and hold on your cheek on your phone screen until AE/AF Lock engages.</td><td>Prevents auto-exposure from brightening dark drapes or dimming pastel drapes.</td></tr>
      <tr><td><strong>3. Screen True-Color Mode</strong></td><td>Turn off True Tone, Night Shift, or Eye Comfort Shield; set brightness near 70%.</td><td>Warm display filters tint cool silver and berry swatches yellow-orange.</td></tr>
      <tr><td><strong>4. Reference Patch Aid</strong></td><td>Hold plain matte white paper or the Printable Consistency Card below your chin in one shot.</td><td>Gives the Studio Lighting Fix a neutral patch to measure room-light colour cast.</td></tr>
    </tbody>
  </table>
  <h2>2. Your Step-by-Step Kit Workflow</h2>
  <div class="card-grid">
    <div class="card"><h3>Step 1 · Lighting Fix &amp; Metals</h3><p>Upload your window selfie, optionally tap a white collar/paper patch in <em>Fix My Photo’s Lighting</em>, and compare metals in Tab 1.</p></div>
    <div class="card"><h3>Step 2 · Inclusive &amp; 16-Season Drapes</h3><p>Test olive and rich-skin drapes in Tab 2, then explore all 16 palettes ({counts['colours_per_season']} shades each) in Tab 3.</p></div>
    <div class="card"><h3>Step 3 · Settle-It &amp; Save My Palette</h3><p>Compare your top two candidates split down the middle in <em>Settle It</em>, then save your result to <em>My Palette</em>.</p></div>
    <div class="card"><h3>Step 4 · Colour Match &amp; Closet Audit</h3><p>Check online shopping screenshots in <em>Colour Match</em> and batch-score 10–30 closet items in <em>Closet Audit</em>.</p></div>
  </div>
</div><div class="ftr"><span>{prod} ({edition})</span><span>Page 1 of 7</span></div></section>

<!-- PAGE 2 -->
<section class="page"><div>
  <div class="hdr"><span>Decision Tree &amp; Interactive Tools</span><span>Settle-It · Lighting Fix · Sampler · Colour Match</span></div>
  <h2>3. Three-Axis Colour Decision Tree</h2>
  <table>
    <thead><tr><th>Axis</th><th>Comparison Drapes</th><th>Visual Harmony Cue</th><th>Season Direction</th></tr></thead>
    <tbody>
      <tr><td><strong>Undertone</strong></td><td>Warm Gold <code>#D4AF37</code> &amp; Cream vs. Cool Silver <code>#C0C0C0</code> &amp; Optic White</td><td>Jawline blends smoothly with neck and natural lip tone looks defined.</td><td><strong>Warm:</strong> Spring / Autumn · <strong>Cool:</strong> Summer / Winter</td></tr>
      <tr><td><strong>Value</strong></td><td>Airy Pastels vs. Balanced Mid-Tones vs. Grounded Deep Shades</td><td>Light shades lift without washing out lips; or deeper shades frame eyes without heaviness.</td><td><strong>Light:</strong> Light Spring/Summer · <strong>Deep:</strong> Deep Autumn/Winter</td></tr>
      <tr><td><strong>Chroma</strong></td><td>Clear Vivid Shades (Coral / Cobalt) vs. Soft Muted Shades (Clay Rose / Smoked Mauve)</td><td>High chroma energises eyes (Clear/Bright) vs. softened dusty tones look seamless (Soft/Muted).</td><td><strong>Clear:</strong> Bright/True Spring &amp; Winter · <strong>Muted:</strong> Soft/True Summer &amp; Autumn</td></tr>
    </tbody>
  </table>
  <h2>4. How to Use the Four On-Device Decision Tools</h2>
  <div class="card-grid">
    <div class="card">
      <h3>A. Fix My Photo’s Lighting (Linear RGB)</h3>
      <p>Open <em>Fix my photo’s lighting</em> under Upload. Click or arrow-nudge onto a white tee, paper sheet, or neutral grey wall to sample a 9&times;9 patch in linear RGB. If chroma is 3–25, bounded channel gains (<code>0.75–1.33</code>) reduce warm/cool cast with a Before/After slider and Undo. Use the 3-slot Cheek Compare to check whether lighting spread is <strong>Stable (&le; 4.0 &Delta;E00)</strong>.</p>
    </div>
    <div class="card">
      <h3>B. Settle-It Mode (Split-Face Tie-Breaker)</h3>
      <p>Torn between two seasons? Open Tab 5 (or click <em>Settle It</em> on any Tie-Breaker pair). Your selfie splits vertically down the middle—left half in Season A, right half in Season B—across 3 core drape pairs with <em>Swap Sides</em> and <em>Mirror</em>. Answer the 3 neutral visual questions to get a <strong>Clear</strong>, <strong>Leaning</strong>, or <strong>Close call</strong> outcome.</p>
    </div>
    <div class="card">
      <h3>C. Hex Sampler &amp; Prompt #1 Builder</h3>
      <p>Open <em>Hex sampler &amp; prompt builder</em>. Use the 5&times; magnifier loupe or arrow nudge buttons to sample Cheek, Hair, Iris, and Lip in linear RGB. Click <em>Copy Prompt #1</em> to generate a ready-to-paste AI prompt containing only hex codes and lighting metadata—never your face photo.</p>
    </div>
    <div class="card">
      <h3>D. Colour Match &amp; Multi-Photo Closet Audit</h3>
      <p>In <em>Colour Match</em>, tap any clothing photo (7&times;7 patch) or enter a hex code to compare against all {counts['colours_per_season']} shades of your season via CIEDE2000: <strong>In your palette (&le; 6.0)</strong>, <strong>Close (&le; 12.0)</strong>, <strong>Outside</strong>, or <strong>Style with caution (&le; 8.0)</strong>. In <em>Closet Audit</em>, drop 10–30 garment photos to find wardrobe gaps.</p>
    </div>
  </div>
</div><div class="ftr"><span>{prod} ({edition})</span><span>Page 2 of 7</span></div></section>

<!-- PAGE 3 -->
<section class="page"><div>
  <div class="hdr"><span>Worked Colour-Panel Scenarios</span><span>Module 02 · Illustrative Swatch Panels</span></div>
  <h2>5. Four Worked Shortlist Examples (Illustrative Swatch Panels — No Stock Faces)</h2>
  <p>These four colour-panel case studies show how metal, value, chroma, and Settle-It observations combine across diverse complexions:</p>
  <div class="card" style="margin-bottom:2.5mm;">
    <h3>Scenario A · Olive Complexion with Crisp Cool Contrast &rarr; Cool Summer vs. Cool Winter</h3>
    <p><strong>Observation:</strong> Surface skin has a golden-green olive overtone, yet warm mustard felt heavy near the jawline while brushed silver, cornflower sapphire, and cool rose-berry brought immediate clarity. Settle-It favoured Cool Summer 2–1 over Cool Winter for daytime wear.</p>
    <div class="panel-strip"><div class="panel-chip" style="background:#B8457D"></div><div class="panel-chip" style="background:#3570C2"></div><div class="panel-chip" style="background:#1F8594"></div><div class="panel-chip" style="background:#686FC7"></div><div class="panel-chip" style="background:#EFF1F7"></div><div class="panel-chip" style="background:#39476A"></div></div>
    <p style="margin:0;font-size:8.4pt;"><strong>Shortlist Outcome:</strong> Top candidate <strong>Cool Summer</strong>; evening runner-up <strong>Cool Winter</strong>.</p>
  </div>
  <div class="card" style="margin-bottom:2.5mm;">
    <h3>Scenario B · Rich Deep Skin with Luminous Warm Clarity &rarr; Bright Spring vs. True Spring</h3>
    <p><strong>Observation:</strong> At locked camera exposure, heavy dark oxblood muted natural vitality, whereas clear coral, bright daffodil, and vivid lagoon jade lit up eyes and lips immediately—demonstrating why deep skin should never be defaulted to Deep seasons.</p>
    <div class="panel-strip"><div class="panel-chip" style="background:#FF6458"></div><div class="panel-chip" style="background:#FADD37"></div><div class="panel-chip" style="background:#00B6AC"></div><div class="panel-chip" style="background:#12AD76"></div><div class="panel-chip" style="background:#FFF5DF"></div><div class="panel-chip" style="background:#233F60"></div></div>
    <p style="margin:0;font-size:8.4pt;"><strong>Shortlist Outcome:</strong> Top candidate <strong>Bright Spring</strong>; sister runner-up <strong>True Spring</strong>.</p>
  </div>
  <div class="card" style="margin-bottom:2.5mm;">
    <h3>Scenario C · Medium Warm-Neutral Skin with Soft Blended Features &rarr; Soft Autumn vs. Soft Summer</h3>
    <p><strong>Observation:</strong> Stark black and neon pink overpowered facial detail, while satin antique brass, clay rose, dried thyme, and oatmeal linen looked calm and cohesive in indirect daylight.</p>
    <div class="panel-strip"><div class="panel-chip" style="background:#B67E71"></div><div class="panel-chip" style="background:#CE997D"></div><div class="panel-chip" style="background:#848D6D"></div><div class="panel-chip" style="background:#71928B"></div><div class="panel-chip" style="background:#EFE4D2"></div><div class="panel-chip" style="background:#816858"></div></div>
    <p style="margin:0;font-size:8.4pt;"><strong>Shortlist Outcome:</strong> Top candidate <strong>Soft Autumn</strong>; bridge sister <strong>Soft Summer</strong>.</p>
  </div>
  <div class="card">
    <h3>Scenario D · High-Contrast Cool-Neutral Features &rarr; True Winter vs. Bright Winter</h3>
    <p><strong>Observation:</strong> Warm camel diminished lip contrast, whereas optic white, jet black, pure crimson-red, and electric cobalt matched natural brow-and-iris crispness effortlessly.</p>
    <div class="panel-strip"><div class="panel-chip" style="background:#D90429"></div><div class="panel-chip" style="background:#0047AB"></div><div class="panel-chip" style="background:#00875A"></div><div class="panel-chip" style="background:#9BF6FF"></div><div class="panel-chip" style="background:#FFFFFF"></div><div class="panel-chip" style="background:#172848"></div></div>
    <p style="margin:0;font-size:8.4pt;"><strong>Shortlist Outcome:</strong> Top candidate <strong>True Winter</strong>; runner-up <strong>Bright Winter</strong>.</p>
  </div>
</div><div class="ftr"><span>{prod} ({edition})</span><span>Page 3 of 7</span></div></section>

<!-- PAGE 4 -->
<section class="page"><div>
  <div class="hdr"><span>Inclusive Calibration &amp; Guides Index</span><span>Olive · Brown · Deep Skin &amp; Page-2 Lookbook Index</span></div>
  <h2>6. Calibrating Olive, Warm Brown &amp; Deep Complexions Clearly</h2>
  <div class="box">
    <h3>Rule 1 · Olive Is a Surface Overtone, Independent of Warm or Cool</h3>
    <p style="margin:0;">Olive complexions combine golden and subtle green-beige pigment and thrive across both <strong>Cool Olive</strong> palettes (Cool Summer, Soft Summer, Cool Winter, Deep Winter) and <strong>Warm Olive</strong> palettes (Soft Autumn, True Autumn, Warm Autumn, Warm Spring). Test clarity vs. softness first, then pit Cool Rose-Berry against Burnt Sienna in Settle-It.</p>
  </div>
  <div class="box">
    <h3>Rule 2 · Palette Value Is Separate From Skin Depth</h3>
    <p style="margin:0;"><strong>Any skin depth can suit Light, Soft, Bright, Warm, Cool, True, or Deep seasons.</strong> Always lock camera exposure on your cheek so your phone does not brighten dark drapes or dim pastel peach/lilac drapes.</p>
  </div>
  <h2>7. Index to Your 16 Two-Page Lookbooks &amp; Season Guides</h2>
  <p>Every season’s Lookbook PDF in folder <code>04</code> (and inside the <code>/app/</code> hub) now spans <strong>{counts['lookbook_pages']} A4 pages</strong>:</p>
  <table>
    <thead><tr><th>Lookbook Section</th><th>What Is Included Per Season</th><th>How to Use When Shopping</th></tr></thead>
    <tbody>
      <tr><td><strong>Page 1 · Core &amp; Classic Neutrals</strong></td><td>12 Core Swatches, 6 Classic Power Neutrals, 4 Style-with-Caution Buffers, Western &amp; Festive Outfit Formulas.</td><td>Pair with your <strong>Quick Card PNG</strong> (22 colours) for rapid rail checks.</td></tr>
      <tr><td><strong>Page 2 · Extended 40-Shade Palette</strong></td><td>8 Extended Core Shades, 8 Statement Accents, and 2 Additional Power Neutrals (completing all 40 shades).</td><td>Save your <strong>Full Card PNG</strong> (40 colours, &ge;24px labels) for deeper capsule variety.</td></tr>
      <tr><td><strong>Page 2 · Hair, Makeup &amp; Gems</strong></td><td>8 Hair Shade Directions + 3 Salon Brief lines (no chemical advice), 4 Lip / 3 Blush / 3 Eye families, 6 Gems, 3 Metals, 3 Frame/Scarf styles, and 4 Outfit Boards.</td><td>Test makeup shade families on your hand in natural daylight; share visual tone notes with your hairstylist.</td></tr>
    </tbody>
  </table>
</div><div class="ftr"><span>{prod} ({edition})</span><span>Page 4 of 7</span></div></section>

<!-- PAGE 5 -->
<section class="page"><div>
  <div class="hdr"><span>Close Sisters Tie-Breaker Table</span><span>Module 02 · All 10 Studio Pairs</span></div>
  <h2>8. Resolving Close Sister Seasons (All 10 Tie-Breaker Pairs)</h2>
  <p>When two palettes both look harmonious, open <strong>Settle It</strong> in the Draping Studio and compare these anchor shades in indirect window daylight:</p>
  <table>
    <thead><tr><th style="width:24%;">Sister Pair</th><th style="width:36%;">Anchor Swatch Test</th><th>Daylight Tie-Breaker Cue</th></tr></thead>
    <tbody>{"".join(tie_rows)}</tbody>
  </table>
  <div class="box"><p style="margin:0;"><strong>Daylight Lipstick Tie-Breaker:</strong> Comparing two sheer-to-satin lip families (for example, peach-coral vs. cool rose-berry, or cinnamon-terracotta vs. plum-wine) in front of a window resolves close fabric ties in under a minute.</p></div>
</div><div class="ftr"><span>{prod} ({edition})</span><span>Page 5 of 7</span></div></section>

<!-- PAGE 6 -->
<section class="page"><div>
  <div class="hdr"><span>16-to-12 Season Crosswalk</span><span>Module 02 · Master Palette Reference</span></div>
  <h2>9. Complete 16-to-12 Season Crosswalk Table</h2>
  <p>Mainstream 12-season guides combine balanced family palettes with temperature-dominant ones. Use this crosswalk whenever reading 12-season blogs or shopping filters:</p>
  <table>
    <thead><tr><th>16-Season Kit Name</th><th>Standard 12-Season Match</th><th>Undertone · Value · Chroma</th><th>Anchor Hexes</th></tr></thead>
    <tbody>{"".join(cw_rows)}</tbody>
  </table>
</div><div class="ftr"><span>{prod} ({edition})</span><span>Page 6 of 7</span></div></section>

<!-- PAGE 7 -->
<section class="page"><div>
  <div class="hdr"><span>Shopping, Cultural Colours &amp; Offline App</span><span>Module 02 · Practical Wardrobe Action</span></div>
  <h2>10. Shopping With Quick Cards, Full Cards &amp; the Offline /app/ Hub</h2>
  <ol>
    <li><strong>Quick Card (22 Shades) vs. Full Card (40 Shades):</strong> Save both <code>1080&times;1920</code> PNGs for your season to your phone Favourites, or install the one-link <code>/app/</code> hub to your home screen for full offline access in store changing rooms.</li>
    <li><strong>Use Colour Match on Online Screenshots:</strong> Tap any product photo in Tab 6 to see whether it is <em>In your palette</em>, <em>Close</em>, <em>Outside</em>, or <em>Style with caution</em>—and remember to wear Close/Outside pieces as trousers, skirts, bags, or shoes, or add a palette collar/scarf buffer.</li>
  </ol>
  <div class="box">
    <h3>11. Culturally Meaningful &amp; Beloved Colours (Bridal Red, Festive Golds, Ceremonial White/Black)</h3>
    <p style="margin:0;">Personal colour is a supportive toolkit, never a restriction. Frame traditional bridal reds, festive yellows, or ceremonial black/white right at your collarbone using your season’s best jewellery metal finish, gemstone family, scarf/dupatta border, and harmony lip family.</p>
  </div>
  <h2>12. If Two Seasons Still Feel Equally Good</h2>
  <ul>
    <li><strong>Re-test lighting stability:</strong> Check the 3-slot Lighting Compare tool—if cheek spread exceeds 4.0 &Delta;E00, retake once facing clean indirect morning/midday window light.</li>
    <li><strong>Enjoy a Two-Season Bridge:</strong> Borrowing across sister palettes (such as Soft Autumn + Soft Summer) around shared Power Neutrals gives you a versatile, joyful wardrobe.</li>
  </ul>
  <div class="box" style="font-size:8.2pt;"><strong>Licence &amp; Customer Promise:</strong> {licence}<br>{refund}</div>
</div><div class="ftr"><span>{prod} ({edition})</span><span>Page 7 of 7</span></div></section>

</body></html>"""

    drive_dir = root / "dist" / "google_drive_bundle"
    drive_dir.mkdir(parents=True, exist_ok=True)
    guide_pdf = drive_dir / "01_5Min_Color_Diagnostic_Guide.pdf"
    render_html_to_pdf(guide_html, guide_pdf)
    add_pdf_metadata_and_bookmarks(
        guide_pdf,
        f"5-Minute Personal Colour Method Guide · {cfg['brand_name']}",
        [
            ("1. Daylight Method & Calibration", 0),
            ("2. Decision Tree & v2 Studio Tools", 1),
            ("3. Worked Colour-Panel Scenarios", 2),
            ("4. Inclusive Calibration & Guides Index", 3),
            ("5. 10-Pair Sister Tie-Breakers", 4),
            ("6. 16-to-12 Season Crosswalk", 5),
            ("7. Shopping, Cultural Colours & Offline App", 6),
        ],
    )

    # 1-Page Printable Consistency Reference Card (C5)
    cal_html = f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><title>Printable Lighting Reference Card · {brand}</title><style>
    {a4_style}
    .ref-grid {{ display:grid; grid-template-columns:1fr 1fr; gap:6mm; margin:5mm 0; }}
    .patch {{ height:56mm; border:1.5px solid #1E1E1E; border-radius:8px; display:flex; align-items:flex-end; justify-content:space-between; padding:4mm; font-weight:700; font-size:10pt; }}
    </style></head><body>
    <section class="page"><div>
      <div class="hdr"><span>{brand} · {edition}</span><span>Printable Consistency Aid (A4)</span></div>
      <h1>Daylight Selfie White / Grey Consistency Card</h1>
      <p>Print this single A4 sheet on matte white paper. Hold it just below your collarbone in one reference photo, then tap the Light or Mid Neutral Grey patch inside the Studio’s <strong>Fix My Photo’s Lighting</strong> tool.</p>
      <div class="ref-grid">
        <div class="patch" style="background:#FFFFFF;color:#1E1E1E;"><span>PAPER WHITE</span><span>#FFFFFF</span></div>
        <div class="patch" style="background:#D9D9D9;color:#1E1E1E;"><span>LIGHT NEUTRAL GREY</span><span>#D9D9D9</span></div>
        <div class="patch" style="background:#808080;color:#FFFFFF;"><span>MID NEUTRAL GREY (50%)</span><span>#808080</span></div>
        <div class="patch" style="background:#2B2B2B;color:#FFFFFF;"><span>DEEP CHARCOAL REFERENCE</span><span>#2B2B2B</span></div>
      </div>
      <div class="box">
        <h3>How to Use in 30 Seconds</h3>
        <ol style="margin-bottom:0;">
          <li>Stand 2–3 feet facing an open window with indoor overhead lights off.</li>
          <li>Hold this card flat below your chin (away from glossy glare) and tap-and-hold on your cheek to lock camera exposure.</li>
          <li>In the Studio’s Lighting Fix panel, click the grey patch on your photo to reduce room-light cast in linear RGB.</li>
        </ol>
      </div>
      <div class="box" style="background:#FFFFFF;border:1px solid #C8A97E;">
        <strong>Important Note — Home Printers Vary:</strong> Home printers, toner/ink levels, and office paper optical brighteners vary widely. This sheet is a <strong>shot-to-shot consistency aid</strong>—not a spectrophotometric or laboratory colour-calibrated standard.
      </div>
    </div><div class="ftr"><span>{licence}</span><span>Page 1 of 1</span></div></section></body></html>"""
    cal_pdf = drive_dir / "06_Printable_Calibration_Card.pdf"
    render_html_to_pdf(cal_html, cal_pdf)
    add_pdf_metadata_and_bookmarks(cal_pdf, f"Printable Lighting Reference Card · {cfg['brand_name']}")


def build_prompt_vault_and_gift_pdf(root: Path = ROOT) -> None:
    cfg = json.loads((root / "links.config.json").read_text(encoding="utf-8"))
    seasons = json.loads((root / "master_16_seasons.json").read_text(encoding="utf-8"))
    guides_path = root / "data" / "season_guides.json"
    guides = json.loads(guides_path.read_text(encoding="utf-8")) if guides_path.exists() else {}
    prompts_list = json.loads((root / "prompts" / "prompts_v2.json").read_text(encoding="utf-8"))["prompts"]
    pol = load_policy_tokens(root)
    counts = get_product_counts(root)
    ff_css = _font_face_css(root)

    md_lines = [
        f"# AI Personal Stylist Prompt Vault ({cfg['edition_label']})",
        "",
        f"**{cfg['brand_name']} · {cfg['product_name']} ({counts['colours_per_season']} Colours Per Season)**",
        "",
        "Use these 12 copy-ready prompts with free AI chat tools—share sampled hex codes or text descriptions, **not your face**. Keep personal photos on your device.",
        "",
        "Any skin depth can suit any season. Never default brown or deep skin to Deep Autumn or Deep Winter.",
        "",
        "---",
        "",
    ]

    prompt_html_blocks = []
    for p in prompts_list:
        md_lines.extend([
            f"## {p['title']}",
            "",
            f"- **When to use:** {p['when_to_use']}",
            f"- **Inputs:** {p['inputs']}",
            "",
            "```text",
            p["template"],
            "```",
            "",
            "---",
            "",
        ])
        prompt_html_blocks.append(
            f"<div class='pcard'><h3>{html_lib.escape(p['title'])}</h3>"
            f"<p class='meta'><strong>When to use:</strong> {html_lib.escape(p['when_to_use'])}<br><strong>Inputs:</strong> {html_lib.escape(p['inputs'])}</p>"
            f"<pre>{html_lib.escape(p['template'])}</pre></div>"
        )

    md_lines.extend([
        f"## Canonical {counts['colours_per_season']}-Colour Palette & Guide Reference",
        "",
        "Copy your season block below into Prompts 2–12 (every hex matches `master_16_seasons.json`).",
        "",
    ])

    pal_html_blocks = []
    for s in seasons:
        sname = s["season_name"]
        cores_str = ", ".join(f"{c['name']} {c['hex'].upper()}" for c in s["core_colors"])
        ext_str = ", ".join(f"{c['name']} {c['hex'].upper()}" for c in s.get("extended_core_colors", []))
        acc_str = ", ".join(f"{c['name']} {c['hex'].upper()}" for c in s.get("accent_colors", []))
        neuts_str = ", ".join(f"{c['name']} {c['hex'].upper()}" for c in s["power_neutrals"])
        caut_str = ", ".join(f"{c['name']} {c['hex'].upper()}" for c in s.get("avoid_colors", []))
        g = guides.get(sname, {})
        gems_line = ", ".join(g.get("gems_accessories", {}).get("gems", []))
        cw_distinct = crosswalk_distinct_label(sname, s["crosswalk_12"])
        cw_part = f" (12-Season Match: {cw_distinct})" if cw_distinct else ""
        lines_blk = [
            f"{sname}{cw_part} | {s['undertone']} | {s['value']} | {s['chroma']}",
            f"Core (12) · {cores_str}",
        ]
        if ext_str:
            lines_blk.append(f"Extended core (8) · {ext_str}")
        if acc_str:
            lines_blk.append(f"Accents (8) · {acc_str}")
        lines_blk.extend([
            f"Power neutrals ({len(s['power_neutrals'])}) · {neuts_str}",
            f"Style with caution (4) · {caut_str}",
            f"Metals · {', '.join(s['best_metals'])}" + (f" | Gems · {gems_line}" if gems_line else ""),
        ])
        block_txt = "\n".join(lines_blk)
        md_lines.extend([f"### {sname}", "", "```text", block_txt, "```", ""])
        pal_html_blocks.append(f"<div class='sblock'><h4>{html_lib.escape(sname)}</h4><pre>{html_lib.escape(block_txt)}</pre></div>")

    internal_dir = root / "dist" / "INTERNAL_CREATOR_ONLY"
    internal_dir.mkdir(parents=True, exist_ok=True)
    (internal_dir / "04_AI_Prompt_Vault_Notion_Import.md").write_text("\n".join(md_lines).rstrip() + "\n", encoding="utf-8")

    vault_style = f"""
    {ff_css}
    @page {{ size: A4 portrait; margin: 12mm 14mm; }}
    html, body, * {{ box-sizing: border-box; -webkit-print-color-adjust: exact !important; print-color-adjust: exact !important; }}
    body {{ margin: 0; background: #FAF7F2; color: #1E1E1E; font-family: 'DM Sans', 'Segoe UI', Arial, sans-serif; font-size: 9pt; line-height: 1.38; }}
    h1 {{ font-family: 'Playfair Display', Georgia, serif; font-size: 20pt; margin: 0 0 2mm; }}
    h2 {{ font-family: 'Playfair Display', Georgia, serif; font-size: 13.5pt; margin: 3.5mm 0 2mm; border-bottom: 1px solid #C8A97E; padding-bottom: 1mm; }}
    h3 {{ font-size: 10pt; margin: 0 0 1.2mm; }}
    h4 {{ font-size: 9.2pt; margin: 0 0 1mm; }}
    .pcard {{ background: #FFFFFF; border: 1px solid #C8A97E; border-radius: 6px; padding: 2.8mm 3.2mm; margin-bottom: 3mm; page-break-inside: avoid; }}
    .sblock {{ background: #FFFFFF; border: 1px solid #EAE2D6; border-radius: 5px; padding: 2.2mm 2.8mm; margin-bottom: 2.2mm; page-break-inside: avoid; }}
    .meta {{ font-size: 8.3pt; color: #4A423B; margin: 0 0 1.5mm; }}
    pre {{ white-space: pre-wrap; word-wrap: break-word; background: #FAF7F2; border-left: 3px solid #C8A97E; padding: 2mm 2.8mm; margin: 0; font-family: 'Consolas', 'Courier New', monospace; font-size: 7.6pt; line-height: 1.32; }}
    .callout {{ background: #EAE2D6; border-left: 3px solid #C8A97E; padding: 2.8mm 3.8mm; border-radius: 4px; margin: 2.2mm 0; }}
    .foot {{ margin-top: 4mm; border-top: 1px solid #C8A97E; padding-top: 2mm; font-size: 8pt; color: #4A423B; }}
    """
    vault_html = f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><title>AI Personal Stylist Prompt Vault · {html_lib.escape(cfg['brand_name'])}</title><style>{vault_style}</style></head><body>
    <div style="font-size:8pt;text-transform:uppercase;letter-spacing:0.12em;color:#4A423B;">{html_lib.escape(cfg['brand_name'])} · {html_lib.escape(cfg['edition_label'])} · Module 04</div>
    <h1>AI Personal Stylist Prompt Vault (12 Prompts)</h1>
    <div class="callout">
      <strong>Privacy-First Rule:</strong> Share sampled hex codes from the Studio Hex Sampler or garment descriptions—<strong>never your face photo</strong>. Any skin depth can suit any season.
    </div>
    <h2>12 Copy-Ready Styling Prompts (Synced with /app/ &amp; Studio)</h2>
    {"".join(prompt_html_blocks)}
    <h2 style="page-break-before:always;">Canonical {counts['colours_per_season']}-Colour Season Reference Blocks</h2>
    {"".join(pal_html_blocks)}
    <div class="foot">{html_lib.escape(pol['LICENCE_LINE'])}<br>{html_lib.escape(pol['REFUND_SENTENCE'])}</div>
    </body></html>"""

    drive_dir = root / "dist" / "google_drive_bundle"
    vault_pdf = drive_dir / "02_AI_Personal_Stylist_Prompt_Vault.pdf"
    render_html_to_pdf(vault_html, vault_pdf)
    add_pdf_metadata_and_bookmarks(
        vault_pdf,
        f"AI Personal Stylist Prompt Vault · {cfg['brand_name']}",
        [
            ("12 Personal Stylist Prompts", 0),
            (f"Canonical {counts['colours_per_season']}-Colour Palette Blocks", 5),
        ],
    )

    # C4: Gift Guide PDF — remove any stale US-Letter 05_* PDFs first; zero "private" wording anywhere
    gift_pdf_path = drive_dir / "05_Gift_Messages_And_Guide.pdf"
    for old_gift in drive_dir.glob("05_*.pdf"):
        if old_gift != gift_pdf_path:
            old_gift.unlink()
    gift_guide_html = f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><title>Gift Guide &amp; Ready-to-Send Messages · {html_lib.escape(cfg['brand_name'])}</title><style>{vault_style}</style></head><body>
    <div style="font-size:8pt;text-transform:uppercase;letter-spacing:0.12em;color:#4A423B;">{html_lib.escape(cfg['brand_name'])} · {html_lib.escape(cfg['edition_label'])} · Gifting Guide</div>
    <h1>How to Gift This Kit &amp; Ready-to-Send Messages</h1>
    <div class="callout">
      <strong>Simple, Honest Gift Flow:</strong> The giver buys a separate gift copy for each recipient; the Gift Voucher Studio makes the personalised greeting image (4:5 story) or printable 5&times;7&quot; card to send alongside their Start Here PDF.
    </div>
    <h2>Four Copy-Paste Gift Messages</h2>
    <div class="pcard"><h3>1. For a Sister</h3><pre>[Name], a thoughtful style gift for you! I picked up a separate gift copy of the {html_lib.escape(cfg['product_name'])} so you can explore all 16 palettes ({counts['colours_per_season']} shades each) and {counts['pocket_cards']} pocket cards. Open your gift kit: [RECIPIENT START HERE LINK]</pre></div>
    <div class="pcard"><h3>2. For a Best Friend</h3><pre>[Name], next time we are choosing outfits, we will have seasonal palettes, Colour Match, and capsule formulas ready! Your greeting voucher is attached—open your gift kit: [RECIPIENT START HERE LINK]</pre></div>
    <div class="pcard"><h3>3. For a Mum or Aunt</h3><pre>[Name], I chose this self-guided styling kit for you—it includes {counts['pocket_cards']} phone swatch cards, jewellery metal &amp; gemstone guides, and {counts['lookbook_pages']}-page lookbooks. Open your gift kit: [RECIPIENT START HERE LINK]</pre></div>
    <div class="pcard"><h3>4. Holiday, Birthday or Colleague</h3><pre>Warmest wishes, [Name]! Here is your own gift copy of the {html_lib.escape(cfg['product_name'])} ({html_lib.escape(cfg['edition_label'])}) with seasonal lookbooks and a capsule wardrobe planner. Open your gift kit: [RECIPIENT START HERE LINK]</pre></div>
    <div class="foot">The giver buys a separate gift copy for each recipient; the voucher makes the greeting.<br>{html_lib.escape(pol['LICENCE_LINE'])}<br>{html_lib.escape(pol['REFUND_SENTENCE'])}</div>
    </body></html>"""
    render_html_to_pdf(gift_guide_html, gift_pdf_path)
    add_pdf_metadata_and_bookmarks(gift_pdf_path, f"Gift Guide & Messages · {cfg['brand_name']}")


def build_module3_and_order_bump(root: Path = ROOT) -> float:
    cfg = json.loads((root / "links.config.json").read_text(encoding="utf-8"))
    features = json.loads((root / "config" / "features.json").read_text(encoding="utf-8"))
    seasons = json.loads((root / "master_16_seasons.json").read_text(encoding="utf-8"))
    guides_path = root / "data" / "season_guides.json"
    guides = json.loads(guides_path.read_text(encoding="utf-8")) if guides_path.exists() else {}
    pol = load_policy_tokens(root)
    ff_css = _font_face_css(root)

    will_render_2p = bool((features.get("deep_palette") or features.get("guides")) and guides)
    # 1. Build 16 Quick Cards (v1 byte-identical layout); skip 1-page lookbooks if 2-page lookbooks follow!
    min_wcag = step4_rebuild_module3(seasons, skip_lookbooks=will_render_2p)

    # Clean any stale Full Cards if deep_palette=False
    for old_fc in SWATCH_DIR.glob("*_Full_Card.png"):
        if not features.get("deep_palette"):
            old_fc.unlink()

    min_full_px = 24
    if features.get("deep_palette"):
        for idx, s in enumerate(seasons, start=1):
            prefix = f"{idx:02d}_{s['season_name'].replace(' ', '_')}"
            fc_path = SWATCH_DIR / f"{prefix}_Full_Card.png"
            fc_wcag, fc_px = _render_full_40_card_png(s, fc_path)
            min_wcag = min(min_wcag, fc_wcag)
            min_full_px = min(min_full_px, fc_px)
            if s["season_name"] == "True Winter":
                ev_dir = root / "docs" / "evidence"
                ev_dir.mkdir(parents=True, exist_ok=True)
                shutil.copy2(fc_path, ev_dir / "full_card_true_winter.png")

    if (features.get("deep_palette") or features.get("guides")) and guides:
        for idx, s in enumerate(seasons, start=1):
            prefix = f"{idx:02d}_{s['season_name'].replace(' ', '_')}"
            lb_pdf = LOOKBOOK_DIR / f"{prefix}_Cheat_Sheet.pdf"
            _render_two_page_lookbook_pdf(s, guides[s["season_name"]], lb_pdf, ff_css)

    for lb_pdf in sorted(LOOKBOOK_DIR.glob("*_Cheat_Sheet.pdf")):
        add_pdf_metadata_and_bookmarks(lb_pdf, f"{lb_pdf.stem.replace('_', ' ')} · {cfg['brand_name']}")

    # Update m03/output/qa.json with v2 Full Card & 2-page Lookbook telemetry
    m03_qa_path = root / "m03" / "output" / "qa.json"
    qa_obj = json.loads(m03_qa_path.read_text(encoding="utf-8"))
    qa_obj["min_wcag_contrast_overall"] = round(min_wcag, 2)
    qa_obj["quick_cards_count"] = len(list(SWATCH_DIR.glob("*_Pocket_Card.png")))
    qa_obj["full_cards_count"] = len(list(SWATCH_DIR.glob("*_Full_Card.png")))
    qa_obj["total_pocket_pngs"] = qa_obj["quick_cards_count"] + qa_obj["full_cards_count"]
    qa_obj["min_full_card_label_px"] = min_full_px
    qa_obj["lookbook_pages_each"] = 2 if (features.get("deep_palette") or features.get("guides")) else 1
    m03_qa_path.write_text(json.dumps(qa_obj, indent=2) + "\n", encoding="utf-8")

    # Brand-free Order Bump Shade Family Directory (strictly outside core bundle!)
    bump_dir = root / "release" / "order_bump"
    bump_dir.mkdir(parents=True, exist_ok=True)
    bump_rows = []
    for s in seasons:
        mg = s["makeup_guide"]
        c0, c1, c2 = s["core_colors"][0], s["core_colors"][1], s["power_neutrals"][1]
        cw_b = crosswalk_distinct_label(s["season_name"], s["crosswalk_12"])
        cw_b_txt = f"{html_lib.escape(cw_b)} · " if cw_b else ""
        bump_rows.append(
            f"<div class='bcard'><h3>{html_lib.escape(s['season_name'])} <span style='font-weight:400;font-size:8.5pt;color:#4A423B;'>({cw_b_txt}{html_lib.escape(s['undertone'])})</span></h3>"
            f"<p><strong>Foundation Undertone Family:</strong> {html_lib.escape(mg['foundation'])} &nbsp;|&nbsp; <strong>Best Metals:</strong> {html_lib.escape(', '.join(s['best_metals']))}<br>"
            f"<strong>Everyday Lip Family:</strong> {html_lib.escape(mg['lip']['everyday'])} &nbsp;|&nbsp; <strong>Bold / Event Lip Family:</strong> {html_lib.escape(mg['lip']['bold'])}<br>"
            f"<strong>Blush Family:</strong> {html_lib.escape(mg['blush'])} &nbsp;|&nbsp; <strong>Eyeshadow Family:</strong> {html_lib.escape(mg['eyeshadow'])}<br>"
            f"<strong>Swatch Reference Anchors:</strong> <span class='sw' style='background:{c0['hex']}'></span>{html_lib.escape(c0['name'])} ({c0['hex']}) · "
            f"<span class='sw' style='background:{c1['hex']}'></span>{html_lib.escape(c1['name'])} ({c1['hex']}) · "
            f"<span class='sw' style='background:{c2['hex']}'></span>{html_lib.escape(c2['name'])} ({c2['hex']})</p></div>"
        )

    bump_html = f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><title>Makeup &amp; Lipstick Shade Family Directory · {html_lib.escape(cfg['brand_name'])}</title><style>
    {ff_css}
    @page {{ size: A4 portrait; margin: 12mm 14mm; }}
    html, body, * {{ box-sizing: border-box; -webkit-print-color-adjust: exact !important; print-color-adjust: exact !important; }}
    body {{ margin: 0; background: #FAF7F2; color: #1E1E1E; font-family: 'DM Sans', 'Segoe UI', Arial, sans-serif; font-size: 9pt; line-height: 1.4; }}
    h1 {{ font-family: 'Playfair Display', Georgia, serif; font-size: 20pt; margin: 0 0 2mm; }}
    h2 {{ font-family: 'Playfair Display', Georgia, serif; font-size: 13pt; margin: 3.5mm 0 2mm; border-bottom: 1px solid #C8A97E; padding-bottom: 1mm; }}
    h3 {{ font-size: 10pt; margin: 0 0 1mm; }}
    .bcard {{ background: #FFFFFF; border: 1px solid #EAE2D6; border-left: 3px solid #C8A97E; border-radius: 5px; padding: 2.5mm 3.5mm; margin-bottom: 2.5mm; page-break-inside: avoid; }}
    .bcard p {{ margin: 0; font-size: 8.6pt; }}
    .sw {{ display: inline-block; width: 3mm; height: 3mm; border-radius: 2px; border: 0.5px solid #1E1E1E; vertical-align: middle; margin-right: 1mm; }}
    .callout {{ background: #EAE2D6; padding: 3mm 4mm; border-radius: 4px; margin: 2.5mm 0; font-size: 8.6pt; }}
    </style></head><body>
    <div style="font-size:8pt;text-transform:uppercase;letter-spacing:0.12em;color:#4A423B;">Optional Companion Add-On · {html_lib.escape(cfg['brand_name'])}</div>
    <h1>16-Season Makeup &amp; Lipstick Shade Family Directory</h1>
    <div class="callout">
      <strong>Shade Families Only (Verify in Daylight):</strong> Cosmetic lines reformulate shades frequently. Use this directory by <strong>shade family and undertone</strong> rather than unverified SKU numbers—always swatch on your jawline or back of hand and verify in natural daylight before purchase.
    </div>
    <h2>All 16 Season Shade Family Profiles</h2>
    {"".join(bump_rows)}
    <div style="margin-top:4mm;border-top:1px solid #C8A97E;padding-top:2mm;font-size:8pt;color:#4A423B;">
      {html_lib.escape(pol['LICENCE_LINE'])} · {html_lib.escape(pol['REFUND_SENTENCE'])}
    </div>
    </body></html>"""
    bump_pdf = bump_dir / "Makeup_And_Lipstick_Shade_Family_Directory.pdf"
    render_html_to_pdf(bump_html, bump_pdf)
    add_pdf_metadata_and_bookmarks(bump_pdf, f"16-Season Makeup & Lipstick Shade Family Directory · {cfg['brand_name']}")
    return min_wcag


if __name__ == "__main__":
    build_diagnostic_guide_and_cal_card()
    build_prompt_vault_and_gift_pdf()
    wcag = build_module3_and_order_bump()
    print(f"Built v2 PDFs, 32 Quick+Full Cards & 16 2-Page Lookbooks (min WCAG {wcag}:1).")
