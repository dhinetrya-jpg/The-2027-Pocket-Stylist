# T26 Partner & Co-Brand Distribution Pack

## 1. One-Page Partner Pitch (Beauty, Fashion, Bridal & Gifting Brands)
**Headline:** Turn Colour Uncertainty Into Confident Checkout Decisions—Without Selfies Leaving Your Shopper’s Phone.

 Shoppers abandon lipstick, eyewear, bridesmaid dress, and knitwear carts when they are unsure whether warm peach or cool berry suits them. We provide a **zero-upload, mobile-first 60-Second Season Taster** co-branded for your store or newsletter—giving your audience a helpful 6-swatch starting shortlist while routing deeper wardrobe planners to the `$19` Self-Guided Styling Kit on a **35–40% revenue share** (or bulk gift-copy licensing for bridal/corporate boxes).

## 2. Co-Brand Configuration Schema (`partner_config.json` / URL Params)
The Free Taster (`/free-taster/`) natively supports instant co-branding via query parameters (and optional build-time config):
- `partner`: Partner Display Name (renders `{Partner Name} × {Brand Name}` in the header)
- `ref`: Partner Referral / Affiliate Code (passes straight through to Checkout & Share PNG Card)
- `utm_source`: Partner channel identifier

```json
{
  "partner_slug": "atelier-bridal",
  "partner_display_name": "Atelier Bridal",
  "logo_slot_svg": "assets/partners/atelier-logo.svg",
  "accent_hex": "#C8A97E",
  "ref_code": "atelier2027",
  "utm_campaign": "bridal_party_palette"
}
```

## 3. Three Partnership Models
1. **Newsletter / Bio Embed (Zero Tech Lift):** Partner shares `https://your-domain.com/free-taster/?partner=BrandName&ref=brandcode` and earns 35–40% on `$19` upgrades.
2. **Bridal & Gifting Bulk Packs:** Wholesale block of single-recipient gift copies (`20+` copies at 30% partner discount) for bridesmaids, salon clients, or holiday VIP gifting.
3. **In-Store QR Swatch Helper:** Boutique prints a table-tent QR linking to the co-branded Free Taster so shoppers identify Warm vs. Cool & Clear vs. Soft right at the mirror.
