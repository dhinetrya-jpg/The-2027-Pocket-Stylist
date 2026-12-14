#!/usr/bin/env python3
"""T18: Generate all 9 compliant plain-text email templates into release/internal/email/."""
from __future__ import annotations

import json
from pathlib import Path

from build_web_studios import load_policy_tokens

ROOT = Path(__file__).resolve().parent.parent


def build_emails(root: Path = ROOT) -> Path:
    cfg = json.loads((root / "links.config.json").read_text(encoding="utf-8"))
    pol = load_policy_tokens(root)
    out_dir = root / "release" / "internal" / "email"
    out_dir.mkdir(parents=True, exist_ok=True)

    brand = cfg["brand_name"]
    prod = f"{cfg['product_name']} ({cfg['edition_label']})"
    web = cfg["web_base_url"].rstrip("/")
    help_u = cfg["help_url"]
    gift_u = cfg.get("checkout_url_gift", "").strip() or f"{web}/checkout/?sku=gift_2027"
    taster_u = cfg["free_taster_url"]
    sup = cfg["support_email"]
    ref = pol["REFUND_SENTENCE"]
    one_p = pol["ONE_PAYMENT_LINE"]
    sla = pol["SUPPORT_SLA_LINE"]

    templates = {
        "01_transactional_delivery.txt": f"""[TYPE: TRANSACTIONAL RECEIPT & DELIVERY — NO MARKETING OPT-IN REQUIRED]
Subject: Your {prod} is ready — Start Here

Hi {{{{first_name}}}},

Thank you for your order! Your self-guided {prod} is attached and linked below ({one_p}).

1. Download your Start Here PDF (attached) or open the Digital Draping Studio directly:
   {web}/draping-studio/
2. Opening from Instagram or TikTok on your phone? Tap the three dots (...) and choose "Open in browser" (Safari or Chrome) so file downloads and Google Sheets copies work smoothly.
3. Need offline or non-Google access? Your Google Drive bundle and Offline Backup ZIP include all 16 Pocket Cards, 16 A4 Lookbooks, the 7-page Guide, the 12-Prompt Vault, and the Microsoft Excel (.xlsx) Wardrobe Tracker.

Need help? Visit {help_u} or reply to {sup} ({sla}).
{ref}
""",
        "02_day1_first_10_minutes.txt": f"""[TYPE: TRANSACTIONAL ONBOARDING — DAY 1 ACTIVATION]
Subject: Your first 10 minutes with the {prod}

Hi {{{{first_name}}}},

If you haven't tried your drapes yet, here is the calm 3-step way to get your starting shortlist in 10 minutes:

1. Stand 2–3 feet facing an open daytime window with indoor bulbs switched off, turn off True Tone / Night Shift, and tap-and-hold on your cheek to lock exposure.
2. Open {web}/draping-studio/ (your photo stays on your device and is never uploaded). Compare Warm Gold vs. Cool Silver in Tab 1, check Tab 2 Inclusive Calibration, and pick your top two seasons in Tab 3.
3. Save your 12-swatch Pocket Card PNG to your phone Favourites so it is ready next time you shop.

Stuck on anything? Check {help_u} or reply to {sup} ({sla}).
{ref}
""",
        "03_day3_tiebreakers_and_gift.txt": f"""[TYPE: ONBOARDING / MARKETING — REQUIRE MARKETING CONSENT IF PROMOTIONAL]
Subject: Torn between two close seasons? Try this 60-second daylight tie-breaker

Hi {{{{first_name}}}},

Almost everyone narrows down to two close sister seasons on screen! Here is the easiest way to settle a tie:

1. Open Tab 4 (Sister Tie-Breakers) at {web}/draping-studio/ to compare both palettes side by side.
2. Test two real tops—or two lip shades—near a window in natural daylight. Remember: any skin depth can suit any season, and your personal preference counts too.

Want to send a separate gift copy to a sister or friend?
- Order a single-recipient gift copy here: {gift_u}
- Create a matching greeting card in 30 seconds: {web}/gift-studio/

Support: {sup} ({sla})
Unsubscribe: {{{{unsubscribe_url}}}}
""",
        "04_day7_honest_feedback_request.txt": f"""[TYPE: FEEDBACK REQUEST — REQUIRE CONSENT; NEVER INCENTIVISE POSITIVE REVIEWS]
Subject: Quick question on your {prod} experience

Hi {{{{first_name}}}},

You have had your {prod} for a week now, and I would love your honest feedback—including anything that felt confusing or could be improved:

1. Did your season shortlist feel right once you checked it in daylight?
2. Was saving your Pocket Swatch Card or opening the tracker straightforward on your phone?

Reply directly to this email or leave an honest note here: {{{{review_or_survey_url}}}}
(We ask for candid feedback—positive, mixed, or critical—with zero rewards tied to rating scores.)

And if any file or link gave you trouble, remember your order is backed by our {ref}

Support: {sup}
Unsubscribe: {{{{unsubscribe_url}}}}
""",
        "05_dec_gifting_reminder.txt": f"""[TYPE: MARKETING — SEND ONLY TO EXPLICIT OPT-IN SUBSCRIBERS]
Subject: Thoughtful digital style gift (instant delivery, no shipping cut-off)

Hi {{{{first_name}}}},

Looking for a practical holiday gift for a sister, mum, or friend without worrying about postal cut-offs?

You can gift a separate single-recipient copy of the {prod} ({one_p}):
- Order a gift copy: {gift_u}
- Personalise a 4:5 WhatsApp card or printable 5x7" card in the Gift Voucher Studio: {web}/gift-studio/

One copy per recipient. Covered by our 7-Day Fix-or-Refund Promise.

Unsubscribe anytime: {{{{unsubscribe_url}}}}
""",
        "06_dec26_new_year_reset.txt": f"""[TYPE: MARKETING — SEND ONLY TO EXPLICIT OPT-IN SUBSCRIBERS]
Subject: Calm closet reset for the new year (use what you already own)

Hi {{{{first_name}}}},

Before browsing winter sales, spend 15 minutes auditing five pieces you already own:
1. Pull your saved Pocket Swatch Card up on your phone.
2. Open your Google Sheets or Excel (.xlsx) Wardrobe Tracker and log 5 pieces in the Closet Audit tab.
3. Use the 48-Hour Impulse Shield tab before buying anything on clearance—most unplanned cart items look much clearer after a two-day pause!

Need the free 60-second taster link to share with a friend? {taster_u}?utm_source=email&utm_campaign=ny_reset

Unsubscribe anytime: {{{{unsubscribe_url}}}}
""",
        "07_jan6_italy_epiphany_befana.txt": f"""[TYPE: MARKETING (ITALY / EUROPE) — SEND ONLY TO EXPLICIT OPT-IN SUBSCRIBERS]
Subject: Un pensiero digitale per l'Epifania / An Epiphany style gift & 12+4 guide

Hi {{{{first_name}}}},

Celebrating Epiphany (6 January)? Our {prod} includes a full 16-to-12 season crosswalk compatible with the classic 12+4 seasonal palette approach, plus printable A4 lookbooks and a personalised greeting card studio.

- Gift a separate copy: {gift_u}
- {one_p} Covered by our 7-Day Fix-or-Refund Promise (in addition to your statutory rights).

Unsubscribe anytime: {{{{unsubscribe_url}}}}
""",
        "08_feb_evergreen_wardrobe_update.txt": f"""[TYPE: MARKETING — SEND ONLY TO EXPLICIT OPT-IN SUBSCRIBERS]
Subject: Planning spring layers & occasion outfits with your pocket palette

Hi {{{{first_name}}}},

As seasons shift, remember: your personal colour season describes your natural colouring harmony, not the weather outside! Every Spring, Summer, Autumn, and Winter palette works year-round:
- Use lighter core shades and breathable fabrics in warmer weather, and grounded Power Neutrals for outerwear in cooler weather.
- Try Prompt 3 (24-Piece Capsule Architect) or Prompt 8 (Occasion Outfit Builder) in your AI Prompt Vault using sampled hex codes.

Unsubscribe anytime: {{{{unsubscribe_url}}}}
""",
        "09_2028_edition_refresh.txt": f"""[TYPE: MARKETING — SEND ONLY TO EXPLICIT OPT-IN SUBSCRIBERS]
Subject: Your updated Capsule Tracker refresh is ready

Hi {{{{first_name}}}},

We have refreshed the Capsule & Cost-Per-Wear Tracker templates for the upcoming year so you can start a clean 12-month spend log while keeping your existing Closet Audit insights.

- Open your kit hub or Help Centre for the refreshed Sheets /copy and Excel (.xlsx) download links: {help_u}
- Thank you for being part of {brand}!

Unsubscribe anytime: {{{{unsubscribe_url}}}}
""",
    }

    for fn, content in templates.items():
        (out_dir / fn).write_text(content, encoding="utf-8")
    return out_dir


if __name__ == "__main__":
    d = build_emails()
    print(f"Generated 9 plain-text email templates in {d}")
