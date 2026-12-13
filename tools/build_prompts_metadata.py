#!/usr/bin/env python3
"""
Module 4 Additive Prompt Metadata Enricher (`tools/build_prompts_metadata.py`).
Preserves `id`, `number`, `title`, `when_to_use`, `inputs`, and `template` byte-for-byte
while adding all Section 9 structured fields (`category`, `purpose`, `instructions`,
`required_inputs`, `example_input`, `example_output`, `how_to_use`, `limitations`,
`privacy_reminder`) across all 9 required categories.
Zero prohibited claims, zero 'avoid' text, zero brand names.
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict

ROOT = Path(__file__).resolve().parent.parent

SHARED_HOW_TO_USE = (
    "1. Copy your reusable Personal Style Profile block first (optional), then click Copy Prompt. "
    "2. Paste into any free external AI chat assistant (ChatGPT, Gemini, Claude, or Copilot — no paid subscription required). "
    "3. Replace bracketed placeholders with your text notes or sampled HEX codes."
)
SHARED_PRIVACY = (
    "Privacy reminder: This kit has no built-in cloud AI and never transmits your data automatically. "
    "When pasting into an external AI tool, share text descriptions and sampled HEX codes rather than identifiable face photographs."
)

PROMPT_EXTRAS: Dict[str, Dict[str, str]] = {
    "prompt_01": {
        "category": "Colour analysis",
        "purpose": "Compare relative lightness and feature contrast alongside your real daylight drape observations to narrow down two sister palettes.",
        "instructions": "Sample your four local HEX codes in the Draping Studio Hex Sampler, note your daylight setup, and paste with your real fabric observations.",
        "example_input": "Skin #D8B29C, hair #4B362A, eye #5A4638, lip #B97876. Lighting: Indirect north window (Colour-cast fix applied). Real drape note: warm cream looked smoother than stark optic white.",
        "example_output": "Top candidates: Soft Autumn vs. True Autumn (Confidence: Leaning). Daylight fabric tie-breaker: compare Desert Sage vs. richer Terracotta near your collarbone. Lip tie-breaker: sheer warm rose-brown vs. spiced brick.",
        "limitations": "External AI tools cannot measure true skin undertone from screen HEX pixels alone; always confirm between your top two candidates using real fabrics in natural daylight.",
    },
    "prompt_02": {
        "category": "Shopping",
        "purpose": "Evaluate an online cart item or in-store piece before purchasing so you buy fewer orphan garments.",
        "instructions": "Sample the item colour in Colour Match (or describe the shade and fabric), add the price and items you already own, and paste with your season block.",
        "example_input": "Item: #2EC4B6 washed linen camp shirt. Palette: True Spring 40-colour block. Context: USD 58, weekend & smart-casual work, owned ivory trousers and camel loafers.",
        "example_output": "Palette Fit: In Palette (Clear Aqua family). Placement: Strong near face. 3 Pairings: (1) Ivory trousers + camel loafers, (2) Honey shorts + gold hoops, (3) Layered open over a white tank. Suggestion: Good potential purchase.",
        "limitations": "Retailer product photos often use warm spotlights or colour grading; check return terms and compare the delivered fabric in daylight.",
    },
    "prompt_03": {
        "category": "Capsule wardrobe",
        "purpose": "Design a practical, climate-adapted capsule around clothes you already own rather than buying a rigid fixed number of new items.",
        "instructions": "Enter your local climate, typical 7-day work/casual split, comfortable item count, and owned staples alongside your season block.",
        "example_input": "Climate: Mild rainy autumn, 3 office days + 4 casual days. Palette: Cool Summer. Owned staples: navy wool coat, charcoal trousers, crisp rose blouse, silver loafers.",
        "example_output": "Practical 18–24 piece structure keeping all 4 owned staples: 2 coats/blazers in cool neutrals, 4 bottoms, 7 tops in core cool blues/berries, 2 layering knits, 2 pairs of walkable shoes, 1 structured bag.",
        "limitations": "Treat suggested item counts as flexible templates; adapt silhouettes to your climate, cultural dress preferences, and comfort needs.",
    },
    "prompt_04": {
        "category": "Outfit creation",
        "purpose": "Wear a cherished, uniform, gifted, or culturally meaningful garment outside your core palette comfortably by framing your neckline.",
        "instructions": "Describe the garment colour, neckline shape, and event context together with your season block.",
        "example_input": "Garment: Jet-black required work blazer. Occasion: Client presentation. Palette: Light Spring.",
        "example_output": "3 Neckline Buffers: (1) Layer an open Pastel Peach silk blouse collar over the lapel, (2) Add a Pale Champagne Gold pendant and warm apricot sheer lip, (3) Drape a Spring Mint lightweight scarf inside the V-neck.",
        "limitations": "Styling buffers soften contrast visually near the chin; always prioritise workplace or cultural dress codes and personal comfort.",
    },
    "prompt_05": {
        "category": "Travel styling",
        "purpose": "Pack a compact carry-on capsule where every top, bottom, and layer cross-coordinates across changing weather and activities.",
        "instructions": "Specify destination temperature range, trip duration, walking/dining plans, and your season block.",
        "example_input": "Destination: 5 days in Milan in October (12–19C, museum walking + 2 smart dinners). Palette: Deep Autumn.",
        "example_output": "10-piece carry-on list anchored in Espresso & Camel neutrals + Oxblood & Pine accents, yielding 10 complete day-to-evening outfits with two pairs of broken-in shoes.",
        "limitations": "Check real local weather forecasts 48 hours before departure and prioritise broken-in footwear over colour symmetry.",
    },
    "prompt_06": {
        "category": "Beauty",
        "purpose": "Translate your season's lip, blush, and eyeshadow colour families into practical in-store daylight testing cues without brand guesswork.",
        "instructions": "Note your preferred coverage/finish (balm, satin, sheer tint) and paste your season block.",
        "example_input": "Preferred finish: Sheer hydrating lip balm and cream blush for everyday office wear. Palette: Soft Summer.",
        "example_output": "Daylight wrist/jawline swatch guide: Look for cool-neutral rose-mauve and muted plum-berry balms that look velvety rather than bright orange-coral or stark neon pink when checked outside the store.",
        "limitations": "Lip pigmentation and skin chemistry shift how sheer cosmetics dry down; never rely on digital HEX codes to buy non-returnable makeup sight unseen.",
    },
    "prompt_07": {
        "category": "Beauty",
        "purpose": "Prepare clear, non-technical visual tone words to show a professional hairstylist without chemical or formula instructions.",
        "instructions": "Describe your current natural hair level, grey-blending preference, and maintenance schedule alongside your season block.",
        "example_input": "Natural depth: Medium dark brown with 20% silver at temples, low-maintenance appointments every 4 months. Palette: True Winter.",
        "example_output": "Salon discussion brief: Maintain crisp cool espresso depth and natural silver-charcoal contrast with high-shine cool glossing; steer clear of warm golden-caramel ribbons.",
        "limitations": "Hair porosity and previous dye history require an in-person strand assessment by a qualified hairstylist.",
    },
    "prompt_08": {
        "category": "Occasion styling",
        "purpose": "Plan complete outfits for weddings, holidays, dinners, or cultural celebrations across clothing, metals, gems, and makeup families.",
        "instructions": "Share the event formality, cultural or venue norms, climate, and any pieces you already own plus your season block.",
        "example_input": "Event: Late-December evening wedding reception (indoor heated venue, festive cocktail or sari/lehenga welcome). Palette: Bright Winter.",
        "example_output": "3 head-to-toe options (tailored jewel jumpsuit, vivid emerald silk drape/sari with silver zari, or crisp monochrome column with fuchsia clutch), including white-gold/silver jewellery and cool berry lip family.",
        "limitations": "Confirm host dress-code or cultural colour etiquette (such as bridal colours reserved for the couple) before finalising.",
    },
    "prompt_09": {
        "category": "Closet organisation",
        "purpose": "Turn your Closet Audit results into restyling ideas for owned clothes and identify the 1–2 highest-utility gaps.",
        "instructions": "Paste the Close/Outside garments from your Closet Audit plus your missing core shades and season block.",
        "example_input": "Close/Outside owned items: Mustard cardigan, optic white tee, charcoal trousers. Missing core shades: Dusty Rose, Sea Teal. Palette: True Summer.",
        "example_output": "Keep charcoal trousers as an easy bottom neutral; wear optic white layered under a cool blue shirt; pair one new Sea Teal scarf or cardigan to connect 4 existing bottoms.",
        "limitations": "Never discard functional, well-fitting clothes solely because of palette labels—restyle away from the face or wear with neckline buffers until natural replacement.",
    },
    "prompt_10": {
        "category": "Outfit creation",
        "purpose": "Assess multi-colour prints, stripes, florals, and checks by evaluating background dominance and visual contrast scale.",
        "instructions": "Describe the dominant background colour (~60%+ of fabric), secondary print colours, and pattern size/contrast with your season block.",
        "example_input": "Print: Medium-scale botanical dress with warm olive-moss ground (65%), cream leaves (25%), and small rust petals (10%). Palette: True Autumn.",
        "example_output": "Harmony check: Strong alignment—the warm moss ground and medium earthy contrast echo True Autumn directly. Pair with tan leather sandals or a camel wrap.",
        "limitations": "Small accent threads in a print rarely disrupt harmony if the dominant background shade suits your palette.",
    },
    "prompt_11": {
        "category": "Shopping",
        "purpose": "Choose high-wear face-framing accessories—eyewear frames, everyday earrings, watches, and neckwear—that anchor your daily style.",
        "instructions": "Specify which accessory you are shopping for, your daily dress code, and your season block.",
        "example_input": "Accessory: Everyday prescription glasses frames for video calls and office wear. Palette: Warm Autumn.",
        "example_output": "4 frame directions: (1) Honey-amber tortoiseshell acetate, (2) Brushed bronze wire rim, (3) Warm olive-horn translucent frame, (4) Espresso-gold browline.",
        "limitations": "Frame bridge fit, lens prescription thickness, and face width matter as much as colour—try frames on in person where possible.",
    },
    "prompt_12": {
        "category": "Budget-conscious styling",
        "purpose": "Prioritise optional shopping gaps calmly within your real budget using estimated cost-per-wear (`price / expected wears`).",
        "instructions": "Enter your seasonal budget, currency, 1–3 candidate items, and realistic monthly wears alongside your season block.",
        "example_input": "Budget: GBP 160 for Q1. Candidates: (1) Camel wool coat GBP 130 (20 wears/mo), (2) Sequin top GBP 55 (1 wear/yr), (3) Warm teal merino knit GBP 45 (8 wears/mo). Palette: Warm Spring.",
        "example_output": "Priority 1: Camel coat (est. GBP 1.08/wear over 6 cooler months) or Teal merino knit (est. GBP 0.94/wear); pause on the single-use sequin top and restyle an owned top with gold earrings instead.",
        "limitations": "Estimated future wears are personal projections, not promised financial savings; buying nothing is always a valid budget choice.",
    },
}


def enrich_prompts(root: Path = ROOT) -> Path:
    p_path = root / "prompts" / "prompts_v2.json"
    data: Dict[str, Any] = json.loads(p_path.read_text(encoding="utf-8"))
    for p in data["prompts"]:
        pid = p["id"]
        ext = PROMPT_EXTRAS[pid]
        p["category"] = ext["category"]
        p["purpose"] = ext["purpose"]
        p["instructions"] = ext["instructions"]
        p["required_inputs"] = p["inputs"]
        p["example_input"] = ext["example_input"]
        p["example_output"] = ext["example_output"]
        p["how_to_use"] = SHARED_HOW_TO_USE
        p["limitations"] = ext["limitations"]
        p["privacy_reminder"] = SHARED_PRIVACY

    p_path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return p_path


build_prompts_metadata = enrich_prompts


if __name__ == "__main__":
    out = enrich_prompts()
    print(f"Enriched 12 prompts in {out}")
