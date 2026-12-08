#!/usr/bin/env python3
"""
Prompt Amendment 1 (G5): Gumroad Listing Pack & Brand-Token Product Graphics Generator
(`tools/build_gumroad_pack.py`).

Generates from `links.config.json`, `policy.md`, `master_16_seasons.json`, and `get_product_counts()`:
  1. `internal/gumroad_listing_copy.md` (ready-to-paste Global Kit listing, Separate Gift Copy listing,
     FAQ, verbatim `policy.md` refund promise, 10-minute post-purchase message with all 7 links + support
     email, and exact 3-file upload list; zero invented Gumroad features — uncertain dashboard settings
     explicitly state "verify in the Gumroad dashboard"; passes `run_claim_linter` with 0 violations).
  2. Three brand-token PNG images (legible typography, seasonal swatch grids, zero photos of people):
     - `internal/gumroad_assets/gumroad_cover_1280x720.png` (1280 x 720)
     - `internal/gumroad_assets/gumroad_thumbnail_600x600.png` (600 x 600)
     - `internal/gumroad_assets/gumroad_social_1080x1080.png` (1080 x 1080)
"""
from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Dict, List, Tuple

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
if str(ROOT / "tools") not in sys.path:
    sys.path.insert(0, str(ROOT / "tools"))

from apply_360_hardening import fit_font, load_font  # noqa: E402
from build_web_studios import get_product_counts, load_policy_tokens  # noqa: E402
from package_release import run_claim_linter  # noqa: E402

# Brand colour tokens (matching CSS :root across web & print assets)
TOK_BG = "#FAF7F2"
TOK_INK = "#1E1E1E"
TOK_ESPRESSO = "#4A423B"
TOK_GOLD = "#C8A97E"
TOK_SAND = "#EAE2D6"
TOK_WHITE = "#FFFFFF"


def _sample_16_anchor_hexes(seasons: List[Dict]) -> List[Tuple[str, str]]:
    """Pick 1 representative signature core swatch (season_name, hex) from each of the 16 seasons."""
    return [(s["season_name"], s["core_colors"][0]["hex"].upper()) for s in seasons[:16]]


def _draw_cover_1280x720(
    out_path: Path,
    cfg: dict,
    counts: Dict[str, int],
    pol: Dict[str, str],
    anchors: List[Tuple[str, str]],
) -> None:
    w, h = 1280, 720
    im = Image.new("RGB", (w, h), TOK_BG)
    dr = ImageDraw.Draw(im)

    # Double editorial frame
    dr.rectangle([24, 24, w - 25, h - 25], outline=TOK_GOLD, width=3)
    dr.rectangle([34, 34, w - 35, h - 35], outline=TOK_SAND, width=1)

    # Left editorial copy column (x: 68..740)
    f_kick = load_font(18, bold=True)
    dr.text(
        (68, 68),
        f"{cfg['brand_name'].upper()}  ·  {cfg['edition_label'].upper()}",
        fill=TOK_ESPRESSO,
        font=f_kick,
    )

    f_h1 = fit_font(dr, "Personal Color &", 650, start_size=54, min_size=36, bold=True)
    dr.text((68, 108), "Personal Color &", fill=TOK_INK, font=f_h1)
    dr.text((68, 170), "Capsule Styling Kit", fill=TOK_INK, font=f_h1)

    dr.line([(68, 246), (340, 246)], fill=TOK_GOLD, width=3)

    f_sub = load_font(22, bold=False)
    dr.text(
        (68, 266),
        "Self-guided 16-season daylight draping & wardrobe planner.",
        fill=TOK_ESPRESSO,
        font=f_sub,
    )
    dr.text(
        (68, 298),
        "100% on-device browser tools — photos never leave your device.",
        fill=TOK_ESPRESSO,
        font=f_sub,
    )

    # Feature pills box
    bullets = [
        f"• {counts['seasons']} Seasons × {counts['colours_per_season']} Harmonised Shades ({counts['total_colours']} Swatches)",
        f"• {counts['pocket_cards']} Phone Swatch Cards (Quick + Full 40-Shade PNGs)",
        f"• {counts['lookbooks']} Printable {counts['lookbook_pages']}-Page A4 Lookbooks + 7-Page Method Guide",
        "• Settle-It Split Drape, Garment Colour Match & Closet Audit",
        f"• {counts['prompts']} AI Stylist Prompts + Sheets & Excel (.xlsx) Tracker",
    ]
    f_bul = load_font(20, bold=False)
    y_b = 354
    for btxt in bullets:
        dr.text((68, y_b), btxt, fill=TOK_INK, font=f_bul)
        y_b += 38

    # Bottom badge bar
    dr.rectangle([68, 578, 728, 646], fill=TOK_INK, outline=TOK_GOLD, width=2)
    f_badge = fit_font(
        dr,
        f"US${cfg['prices']['USD']}  ·  {pol['ONE_PAYMENT_LINE']}",
        620,
        start_size=22,
        min_size=17,
        bold=True,
    )
    dr.text((92, 599), f"US${cfg['prices']['USD']}  ·  {pol['ONE_PAYMENT_LINE']}", fill=TOK_BG, font=f_badge)

    # Right 4x4 seasonal swatch card panel (x: 770..1212, y: 68..646)
    dr.rectangle([768, 68, 1212, 646], fill=TOK_WHITE, outline=TOK_GOLD, width=2)
    f_phead = load_font(17, bold=True)
    dr.text((792, 86), "ALL 16 SEASON PALETTES INCLUDED", fill=TOK_ESPRESSO, font=f_phead)

    grid_x0, grid_y0 = 792, 124
    cell_w, cell_h, gap = 90, 112, 12
    f_lbl = load_font(13, bold=True)
    for idx, (sname, hx) in enumerate(anchors):
        col = idx % 4
        row = idx // 4
        cx = grid_x0 + col * (cell_w + gap)
        cy = grid_y0 + row * (cell_h + gap)
        dr.rectangle([cx, cy, cx + cell_w, cy + 76], fill=hx, outline=TOK_INK, width=1)
        short_nm = sname.replace("Spring", "Spr").replace("Summer", "Sum").replace("Autumn", "Aut").replace("Winter", "Win")
        dr.text((cx + 2, cy + 83), short_nm, fill=TOK_INK, font=f_lbl)

    out_path.parent.mkdir(parents=True, exist_ok=True)
    im.save(str(out_path), format="PNG", optimize=True)


def _draw_thumbnail_600x600(
    out_path: Path,
    cfg: dict,
    counts: Dict[str, int],
    anchors: List[Tuple[str, str]],
) -> None:
    w, h = 600, 600
    im = Image.new("RGB", (w, h), TOK_INK)
    dr = ImageDraw.Draw(im)

    dr.rectangle([18, 18, w - 19, h - 19], outline=TOK_GOLD, width=3)
    dr.rectangle([30, 30, w - 31, h - 31], fill=TOK_BG, outline=TOK_GOLD, width=1)

    f_kick = load_font(16, bold=True)
    dr.text((54, 54), cfg["brand_name"].upper(), fill=TOK_ESPRESSO, font=f_kick)

    f_title = load_font(36, bold=True)
    dr.text((54, 86), "16-Season Color", fill=TOK_INK, font=f_title)
    dr.text((54, 128), "& Capsule Kit", fill=TOK_INK, font=f_title)

    dr.line([(54, 182), (240, 182)], fill=TOK_GOLD, width=3)

    f_meta = load_font(19, bold=True)
    dr.text(
        (54, 198),
        f"{counts['total_colours']} Shades · {counts['pocket_cards']} Cards · On-Device",
        fill=TOK_ESPRESSO,
        font=f_meta,
    )

    # 4x4 crisp swatch mosaic (x: 54..546, y: 244..484)
    gx0, gy0 = 54, 244
    cw, ch, gap = 114, 52, 12
    for idx, (_, hx) in enumerate(anchors):
        col = idx % 4
        row = idx // 4
        x = gx0 + col * (cw + gap)
        y = gy0 + row * (ch + gap)
        dr.rectangle([x, y, x + cw, y + ch], fill=hx, outline=TOK_INK, width=1)

    dr.rectangle([54, 502, 546, 548], fill=TOK_INK, outline=TOK_GOLD, width=2)
    f_bot = load_font(18, bold=True)
    dr.text(
        (76, 514),
        f"{cfg['edition_label'].upper()}  ·  ONE PAYMENT, NO SUBSCRIPTION",
        fill=TOK_BG,
        font=f_bot,
    )

    out_path.parent.mkdir(parents=True, exist_ok=True)
    im.save(str(out_path), format="PNG", optimize=True)


def _draw_social_1080x1080(
    out_path: Path,
    cfg: dict,
    counts: Dict[str, int],
    pol: Dict[str, str],
    anchors: List[Tuple[str, str]],
) -> None:
    w, h = 1080, 1080
    im = Image.new("RGB", (w, h), TOK_BG)
    dr = ImageDraw.Draw(im)

    dr.rectangle([28, 28, w - 29, h - 29], outline=TOK_GOLD, width=4)
    dr.rectangle([42, 42, w - 43, h - 43], outline=TOK_SAND, width=2)

    f_kick = load_font(22, bold=True)
    dr.text(
        (78, 78),
        f"{cfg['brand_name'].upper()}  ·  {cfg['edition_label'].upper()}  ·  SELF-GUIDED KIT",
        fill=TOK_ESPRESSO,
        font=f_kick,
    )

    f_h1 = load_font(58, bold=True)
    dr.text((78, 124), "Personal Color &", fill=TOK_INK, font=f_h1)
    dr.text((78, 192), "Capsule Styling Kit", fill=TOK_INK, font=f_h1)

    dr.line([(78, 276), (420, 276)], fill=TOK_GOLD, width=4)

    f_sub = load_font(25, bold=False)
    dr.text(
        (78, 298),
        "Drape 16 palettes on your device · Zero photo uploads · Any skin depth",
        fill=TOK_ESPRESSO,
        font=f_sub,
    )

    # 4x4 Seasonal Swatch Grid with full season labels (y: 356..776)
    dr.rectangle([78, 352, 1002, 784], fill=TOK_WHITE, outline=TOK_GOLD, width=2)
    gx0, gy0 = 102, 376
    cw, ch, gap_x, gap_y = 204, 62, 20, 36
    f_sw = load_font(16, bold=True)
    for idx, (sname, hx) in enumerate(anchors):
        col = idx % 4
        row = idx // 4
        x = gx0 + col * (cw + gap_x)
        y = gy0 + row * (ch + gap_y)
        dr.rectangle([x, y, x + cw, y + ch], fill=hx, outline=TOK_INK, width=1)
        dr.text((x + 2, y + ch + 5), f"{sname} · {hx}", fill=TOK_INK, font=f_sw)

    # Key module highlights
    f_feat = load_font(23, bold=True)
    dr.text(
        (78, 812),
        f"✓ {counts['seasons']} Seasons × {counts['colours_per_season']} Shades ({counts['total_colours']} Total) + {counts['pocket_cards']} Phone Cards",
        fill=TOK_INK,
        font=f_feat,
    )
    dr.text(
        (78, 850),
        f"✓ Settle-It Split Drape · Colour Match · Closet Audit · {counts['lookbooks']} {counts['lookbook_pages']}p Lookbooks",
        fill=TOK_INK,
        font=f_feat,
    )
    dr.text(
        (78, 888),
        f"✓ {counts['prompts']} AI Stylist Prompts · Google Sheets & Excel (.xlsx) Tracker",
        fill=TOK_INK,
        font=f_feat,
    )

    # Footer pill
    dr.rectangle([78, 942, 1002, 1012], fill=TOK_INK, outline=TOK_GOLD, width=2)
    f_cta = load_font(24, bold=True)
    dr.text(
        (108, 963),
        f"US${cfg['prices']['USD']}  ·  {pol['ONE_PAYMENT_LINE']}",
        fill=TOK_BG,
        font=f_cta,
    )

    out_path.parent.mkdir(parents=True, exist_ok=True)
    im.save(str(out_path), format="PNG", optimize=True)


def build_gumroad_pack(root: Path = ROOT) -> Dict[str, str]:
    cfg = json.loads((root / "links.config.json").read_text(encoding="utf-8"))
    seasons = json.loads((root / "master_16_seasons.json").read_text(encoding="utf-8"))
    pol = load_policy_tokens(root)
    counts = get_product_counts(root)
    anchors = _sample_16_anchor_hexes(seasons)

    assets_dir = root / "internal" / "gumroad_assets"
    cover_p = assets_dir / "gumroad_cover_1280x720.png"
    thumb_p = assets_dir / "gumroad_thumbnail_600x600.png"
    social_p = assets_dir / "gumroad_social_1080x1080.png"

    _draw_cover_1280x720(cover_p, cfg, counts, pol, anchors)
    _draw_thumbnail_600x600(thumb_p, cfg, counts, anchors)
    _draw_social_1080x1080(social_p, cfg, counts, pol, anchors)

    web_base = cfg["web_base_url"].rstrip("/")
    app_url = cfg["app_url"].strip()
    draping_url = f"{web_base}/draping-studio/"
    gift_studio_url = f"{web_base}/gift-studio/"
    help_url = cfg["help_url"].strip()
    taster_url = cfg["free_taster_url"].strip()
    drive_url = cfg["google_drive_bundle_url"].strip()
    notion_url = cfg["notion_prompt_vault_url"].strip()
    sheet_url = cfg["google_sheet_copy_url"].strip()
    sup_email = cfg["support_email"].strip()
    usd = cfg["prices"]["USD"]

    md = f"""# Gumroad Listing & Delivery Pack (`internal/gumroad_listing_copy.md`)

Prepared per **Prompt Amendment 1 (`G5`)**. Every count below is generated directly from the build data (`{counts['seasons']}` seasons, `{counts['colours_per_season']}` colours/season = `{counts['total_colours']}` swatches, `{counts['pocket_cards']}` pocket cards, `{counts['lookbooks']}` `{counts['lookbook_pages']}`-page lookbooks, `{counts['prompts']}` prompts). Where Gumroad UI controls or Merchant-of-Record options vary by account or buyer location, **verify in the Gumroad dashboard**.

---

## 1. Exact Files to Upload to Both Gumroad Products

Upload these **3 files** from `release/ship/customer_bundle/` to **Product 1 (Personal Kit)** and **Product 2 (Separate Gift Copy)**:

1. `START_HERE_2027_Glow_Up_Kit.pdf` *(2-page A4 Start Here portal with all 7 direct kit links)*
2. `START_HERE_Mobile_9x16.pdf` *(2-page 9:16 phone-screen Start Here portal with all 7 direct kit links)*
3. `OPTIONAL_OFFLINE_BACKUP.zip` *(Complete offline bundle: all `{counts['pocket_cards']}` PNG cards, `{counts['lookbooks']}` `{counts['lookbook_pages']}`-page A4 lookbooks, 7-page Method Guide PDF, Prompt Vault PDF, Gift Guide PDF, Printable Calibration Card PDF, 6-tab `.xlsx` Wardrobe Tracker, and `START_HERE_2027_Glow_Up_Kit.pdf`)*

### Generated Brand-Token Product Graphics (No Photos of People)

Upload from `internal/gumroad_assets/` (also copied to `release/internal/gumroad_assets/` — *verify image slot labels in the Gumroad dashboard*):

- **Cover (`1280 × 720` PNG):** `internal/gumroad_assets/gumroad_cover_1280x720.png`
- **Thumbnail (`600 × 600` PNG):** `internal/gumroad_assets/gumroad_thumbnail_600x600.png`
- **Social / Square Share (`1080 × 1080` PNG):** `internal/gumroad_assets/gumroad_social_1080x1080.png`

---

## 2. Product 1 — Global Personal Kit (Ready to Paste)

### Product Title
`{cfg['brand_name']} — {cfg['product_name']} ({cfg['edition_label']})`

### One-Line Summary
`Self-guided 16-season on-device draping studio, {counts['pocket_cards']} phone swatch cards, {counts['lookbooks']} {counts['lookbook_pages']}-page lookbooks, {counts['prompts']} AI prompts, and capsule wardrobe tracker — one payment, no subscription.`

### Suggested Price & Settings
- **Price:** `US${usd}` ({pol['ONE_PAYMENT_LINE']})
- **Tax / VAT / GST:** Gumroad acts as Merchant of Record (*verify tax and digital-goods category settings in the Gumroad dashboard*).
- **Refund Policy Dropdown / Setting:** Set to match our 7-day promise below (*verify available refund-policy settings in the Gumroad dashboard*).

### Long Description (Paste into Gumroad Description)

Find colours that work for you in natural daylight, save your seasonal pocket palette to your phone, and plan a capsule wardrobe you enjoy wearing.

**{cfg['brand_name']} ({cfg['edition_label']})** is a **self-guided styling kit** built around `{counts['seasons']}` seasonal palettes (`{counts['colours_per_season']}` harmonised shades per season, `{counts['total_colours']}` total swatches) and interactive browser tools that run locally on your phone or laptop. **{pol['ONE_PAYMENT_LINE']}**

**Privacy-first by design:** {pol['PRIVACY_LINE']}

**Inclusive across every complexion:** Olive undertone is calibrated independently of warm or cool direction, we never default brown or deep skin into Deep Autumn or Deep Winter, and any skin depth can suit any season. Camera white balance and displays vary, so use the digital drapes to narrow a 1–2 season shortlist and confirm with real fabrics in natural daylight—your personal preference counts too.

### What Is Inside

1. **On-Device Digital Draping Studio & Installable `/app/` Hub:**
   - Compare Warm Gold vs. Cool Silver, olive & rich-skin calibration drapes, and all `{counts['seasons']}` palettes (`{counts['colours_per_season']}` shades each).
   - **Settle-It Split Mode:** Compare two close sister seasons split vertically across 3 drape pairs (`Clear`, `Leaning`, or `Close call`).
   - **Linear-RGB Photo Lighting Fix & 4-Point Hex Sampler:** Reduce indoor bulb cast from a neutral white/grey patch and sample cheek, hair, iris, and lip hex codes with a 5× loupe.
   - **Garment Colour Match & Multi-Photo Closet Audit:** Check online shopping screenshots via CIEDE2000 colour distance and batch-audit `10–30` closet photos on your device to spot wardrobe gaps.
2. **`{counts['pocket_cards']}` Phone Pocket Swatch Cards (`1080 × 1920` PNGs):**
   - `16` Quick Cards (`22` core, neutral & style-with-caution shades) + `16` Full Cards (all `{counts['colours_per_season']}` shades) ready for your phone Favourites album.
3. **`{counts['lookbooks']}` Printable `{counts['lookbook_pages']}`-Page A4 Season Lookbooks (PDF):**
   - Core, extended, accent, power-neutral, and style-with-caution swatches, 8 hair shade families + colourist notes, makeup shade families, gemstones, metals, eyewear frames, and 4 five-colour outfit boards per season.
4. **7-Page Daylight Colour Method Guide & Printable Calibration Card (A4 PDFs):**
   - Step-by-step window-light checklist, three-axis decision tree, 10 sister-season tie-breakers, 16-to-12 season crosswalk, and neutral reference card.
5. **`{counts['prompts']}`-Prompt AI Personal Stylist Vault (PDF + Notion Template + `/app/` Copy Buttons):**
   - Copy-ready prompts for ChatGPT, Gemini, or Claude using sampled hex codes and garment descriptions—never your face photo.
6. **Capsule & Cost-Per-Wear Tracker (Google Sheets `/copy` + Standalone Excel `.xlsx`):**
   - 6-tab workbook (`START & SETUP`, `CLOSET AUDIT`, `2027 CAPSULE PLANNER`, `IMPULSE SHIELD`, `2027 SPEND LOG`, and `PALETTE REFERENCE`)—no Google account required.
7. **30-Second Gift Voucher Studio & Ready-to-Send Messages:**
   - Create a personalised 4:5 greeting image or printable 5×7" card whenever you buy a separate gift copy for a friend or family member.

### Frequently Asked Questions

- **Is this an in-person consultant service?**
  No—this is a self-guided styling kit for personal wardrobe planning. Build your 1–2 season shortlist on screen, then confirm in natural daylight.
- **Do my selfies or closet photos get uploaded anywhere?**
  No. {pol['PRIVACY_LINE']}
- **Does it work for olive, warm brown, and deep skin tones?**
  Yes. Olive is tested independently of warm/cool direction, brown and deep complexions are never defaulted to Deep palettes, and any skin depth can suit any season.
- **Do I need paid apps or a Google account?**
  No paid apps are needed. All tools run in Safari, Chrome, Edge, or Firefox, and the tracker is included in both Google Sheets and standalone Microsoft Excel (`.xlsx`).
- **Can I preview the approach before buying?**
  Yes—try the free 5-question offline colour taster at {taster_url}
- **How does gifting work?**
  Buy one separate gift copy per recipient using our Gift listing so each recipient receives their own files and licence. {pol['GIFT_FOOTER_LINE']}

### Refund Policy & Licence (Identical to `policy.md`)

{pol['REFUND_SENTENCE']}

- **Payment Terms:** {pol['ONE_PAYMENT_LINE']}
- **Australian Buyers:** {pol['AUSTRALIA_NOTICE']}
- **Licence:** {pol['LICENCE_LINE']}
- **Customer Support:** `{sup_email}` — {pol['SUPPORT_SLA_LINE']}

---

## 3. Product 2 — Separate Gift Copy Listing (Ready to Paste)

### Gift Product Title
`GIFT COPY: {cfg['brand_name']} — {cfg['product_name']} ({cfg['edition_label']})`

### Gift One-Line Summary
`One gift copy per recipient — instant self-guided 16-season colour & capsule styling kit ({counts['pocket_cards']} pocket cards, {counts['lookbooks']} lookbooks, on-device studio & greeting card maker).`

### Gift Product Description

Give a thoughtful, practical style gift with **one gift copy per recipient** (**US${usd}** — {pol['ONE_PAYMENT_LINE']}).

- **How gifting works:** Purchase **one gift copy per recipient** (*verify Gumroad's gift-checkout / recipient-email toggle in the Gumroad dashboard, or download the Start Here PDF to forward directly to your one recipient*). Then open the included **Gift Voucher Studio** ({gift_studio_url}) to generate a personalised 4:5 WhatsApp/Story greeting card or printable 5×7" card in 30 seconds.
- **Everything your recipient gets:** Full access to the On-Device Digital Draping Studio & Offline `/app/` Hub (`{counts['seasons']}` seasons × `{counts['colours_per_season']}` shades, zero photo uploads), `{counts['pocket_cards']}` Phone Pocket Swatch Cards, `{counts['lookbooks']}` `{counts['lookbook_pages']}`-page A4 Lookbooks, 7-page Method Guide, `{counts['prompts']}` AI Stylist Prompts, and the 6-tab Google Sheets + Excel (`.xlsx`) Wardrobe Tracker.
- **Terms & Refund Promise:** {pol['GIFT_FOOTER_LINE']} {pol['REFUND_SENTENCE']}
- **Licence:** {pol['LICENCE_LINE']}

---

## 4. Post-Purchase Message / Receipt Content (All 7 Direct Kit Links)

*(Paste into Gumroad's post-purchase receipt note / content page — verify character limits and button formatting in the Gumroad dashboard.)*

Welcome to **{cfg['brand_name']} — {cfg['product_name']} ({cfg['edition_label']})**!

### How to Start in 10 Minutes
1. **Minutes 0–2 (Daylight Setup):** Stand 2–3 feet facing an open daytime window with indoor bulbs off, turn off True Tone / Night Shift, and tap-and-hold your cheek on your phone camera to lock exposure. *(Opening from Instagram or TikTok? Tap `•••` and choose **Open in Browser** — Safari or Chrome.)*
2. **Minutes 2–5 (Drape & Settle Close Sisters):** Open the App Hub or Digital Draping Studio below. Your photo stays 100% on your device. Compare metals in Tab 1, inclusive drapes in Tab 2, all 16 palettes in Tab 3, and your top two seasons split side-by-side in Tab 5 (`Settle It`).
3. **Minutes 5–8 (Save Your Phone Cards):** Save your Quick Card (`22` shades) and Full Card (`{counts['colours_per_season']}` shades) to your phone Favourites album, or install `/app/` to your home screen for offline shopping.
4. **Minutes 8–10 (Closet & Capsule):** Open your `{counts['lookbook_pages']}`-page season lookbook, test `10–30` garments in `Closet Audit`, and copy your Google Sheets or Excel (`.xlsx`) tracker.

### Your 7 Direct Kit Links
1. **All-in-One Offline App Hub (`/app/`):** {app_url}
2. **Digital Draping Studio:** {draping_url}
3. **`{counts['pocket_cards']}` Pocket Cards, `{counts['lookbooks']}` Lookbooks, Guide & `.xlsx` Bundle (Google Drive):** {drive_url}
4. **`{counts['prompts']}`-Prompt AI Personal Stylist Vault (Notion):** {notion_url}
5. **Wardrobe & Cost-Per-Wear Tracker (1-Click Google Sheets `/copy`):** {sheet_url}
6. **Gift Voucher Studio (Greeting Card Maker):** {gift_studio_url}
7. **Customer Support (`{sup_email}` · {pol['SUPPORT_SLA_LINE']}):** mailto:{sup_email} *(Help & Troubleshooting guide: {help_url})*

**Refund Promise:** {pol['REFUND_SENTENCE']}
"""

    # Lint the entire Gumroad listing pack so zero prohibited claims ever enter storefront copy!
    lint_errs = run_claim_linter(md, "internal/gumroad_listing_copy.md", check_brands=True)
    if lint_errs:
        raise ValueError(f"Gumroad listing copy failed claim/brand linter: {lint_errs}")

    out_md = root / "internal" / "gumroad_listing_copy.md"
    out_md.parent.mkdir(parents=True, exist_ok=True)
    out_md.write_text(md, encoding="utf-8")

    return {
        "markdown": str(out_md),
        "cover_1280x720": str(cover_p),
        "thumbnail_600x600": str(thumb_p),
        "social_1080x1080": str(social_p),
    }


if __name__ == "__main__":
    info = build_gumroad_pack()
    print(f"G5 Gumroad listing pack & 3 PNGs built: {info}")
