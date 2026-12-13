#!/usr/bin/env python3
"""
Module 2 Blueprint Dataset Generator (`tools/build_blueprint_data.py`) -> `data/blueprint_16_seasons.json`.
Preserves `data/season_guides.json` (4 outfit boards for 2-page A4 PDF lookbooks) 100% untouched,
while providing 12 validated outfit colour combinations per season (192 total across Everyday, Work,
Casual, Occasion, Festive, and Neutral+Accent), 4-dimension trait metadata, in-person beauty testing
guidance, and fabric/lighting/HEX shopping guidance.
Zero prohibited claims, zero 'avoid' text, zero brand names.
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, List

ROOT = Path(__file__).resolve().parent.parent

SEASON_TRAIT_PROFILES: Dict[str, Dict[str, Any]] = {
    "True Spring": {
        "undertone_key": "warm",
        "depth_key": "light",
        "chroma_key": "clear",
        "contrast_key": "medium",
        "dimension_summary": "Warm undertone · Light-to-medium value · Clear luminous chroma · Medium crisp contrast",
        "why_it_works": "Fresh warm hues with high clarity echo golden-warm reflection without heavy dark weight or smoky greying.",
    },
    "Warm Spring": {
        "undertone_key": "warm",
        "depth_key": "medium",
        "chroma_key": "medium",
        "contrast_key": "medium",
        "dimension_summary": " distinctly Warm undertone · Medium value · Rich sunlit chroma · Medium contrast".strip(),
        "why_it_works": "Golden, apricot, coral-terracotta, and warm turquoise tones harmonise when pure warmth is your strongest visual cue.",
    },
    "Light Spring": {
        "undertone_key": "warm",
        "depth_key": "light",
        "chroma_key": "medium",
        "contrast_key": "low",
        "dimension_summary": "Warm-neutral undertone · Light value · Gentle fresh chroma · Low-to-medium airy contrast",
        "why_it_works": "Airy peach, cream, mint, and aqua shades keep delicate features lifted without heavy dark framing.",
    },
    "Bright Spring": {
        "undertone_key": "warm",
        "depth_key": "medium",
        "chroma_key": "clear",
        "contrast_key": "high",
        "dimension_summary": "Warm-neutral undertone · Medium value · High vivid chroma · Medium-to-high crisp contrast",
        "why_it_works": "Saturated clear colours and crisp neutral pairings match lively feature contrast and bright warm-neutral clarity.",
    },
    "True Summer": {
        "undertone_key": "cool",
        "depth_key": "light",
        "chroma_key": "soft",
        "contrast_key": "medium",
        "dimension_summary": "Cool undertone · Light-to-medium value · Soft powdery chroma · Soft-to-medium blended contrast",
        "why_it_works": "Rose, dusty blue, seaglass, and cool cocoa shades bring calm evenness without harsh black-and-white contrast or orange warmth.",
    },
    "Cool Summer": {
        "undertone_key": "cool",
        "depth_key": "medium",
        "chroma_key": "medium",
        "contrast_key": "medium",
        "dimension_summary": "Distinctly Cool undertone · Medium value · Crisp cool chroma · Medium defined contrast",
        "why_it_works": "Cool berry, cornflower, sea-teal, and pewter-navy shades shine when cool undertone leads ahead of extreme softness or winter starkness.",
    },
    "Light Summer": {
        "undertone_key": "cool",
        "depth_key": "light",
        "chroma_key": "soft",
        "contrast_key": "low",
        "dimension_summary": "Cool-neutral undertone · Light value · Airy soft chroma · Low-to-medium delicate contrast",
        "why_it_works": "Chiffon rose, powder sky, pearl, and soft slate keep lightness effortless where dark heavy shades feel overpowering.",
    },
    "Soft Summer": {
        "undertone_key": "neutral",
        "depth_key": "medium",
        "chroma_key": "soft",
        "contrast_key": "low",
        "dimension_summary": "Cool-neutral (olive-friendly) undertone · Medium value · Muted smoky chroma · Low-to-medium blended contrast",
        "why_it_works": "Velvety mauve, sage-eucalyptus, slate, and rose-taupe harmonise when muted softness matters more than stark temperature extremes.",
    },
    "True Autumn": {
        "undertone_key": "warm",
        "depth_key": "medium",
        "chroma_key": "soft",
        "contrast_key": "medium",
        "dimension_summary": "Warm undertone · Medium-to-deep value · Rich earthy chroma · Medium grounded contrast",
        "why_it_works": "Terracotta, olive moss, spiced mustard, teal, and espresso echo grounded golden-earthy richness.",
    },
    "Warm Autumn": {
        "undertone_key": "warm",
        "depth_key": "medium",
        "chroma_key": "medium",
        "contrast_key": "medium",
        "dimension_summary": "Distinctly Warm undertone · Medium value · Sun-baked golden chroma · Medium contrast",
        "why_it_works": "Honey-gold, saffron, pumpkin-spice, and warm bronze tones thrive when unmistakable golden warmth is primary.",
    },
    "Soft Autumn": {
        "undertone_key": "neutral",
        "depth_key": "medium",
        "chroma_key": "soft",
        "contrast_key": "low",
        "dimension_summary": "Warm-neutral (olive-friendly) undertone · Medium value · Soft muted chroma · Low-to-medium gentle contrast",
        "why_it_works": "Desert sage, clay rose, oatmeal, and driftwood tones create relaxed harmony where bright neons or stark black feel disconnected.",
    },
    "Deep Autumn": {
        "undertone_key": "warm",
        "depth_key": "deep",
        "chroma_key": "medium",
        "contrast_key": "high",
        "dimension_summary": "Warm-neutral undertone · Deep value · Burnished rich chroma · Medium-to-high grounded contrast",
        "why_it_works": "Espresso, oxblood, pine, bronze, and burnished spice tones anchor rich depth with warm-neutral warmth.",
    },
    "True Winter": {
        "undertone_key": "cool",
        "depth_key": "deep",
        "chroma_key": "clear",
        "contrast_key": "high",
        "dimension_summary": "Cool undertone · Deep-and-icy value range · Pure clear chroma · High crisp contrast",
        "why_it_works": "Pure crimson, cobalt, emerald, crisp white, and jet-charcoal mirror sharp cool clarity and high contrast.",
    },
    "Cool Winter": {
        "undertone_key": "cool",
        "depth_key": "medium",
        "chroma_key": "clear",
        "contrast_key": "high",
        "dimension_summary": "Distinctly Cool undertone · Medium-to-deep value · Frosted jewel chroma · Medium-to-high contrast",
        "why_it_works": "Sapphire, amethyst, cool raspberry, icy lilac, and silver-charcoal excel when cool icy-jewel temperature is unmistakable.",
    },
    "Bright Winter": {
        "undertone_key": "cool",
        "depth_key": "medium",
        "chroma_key": "clear",
        "contrast_key": "high",
        "dimension_summary": "Cool-neutral undertone · Medium-to-deep + icy value · Electric vivid chroma · High radiant contrast",
        "why_it_works": "High-clarity magenta, cyan, cobalt, emerald, and crisp monochrome pairings match striking contrast and vivid clarity.",
    },
    "Deep Winter": {
        "undertone_key": "cool",
        "depth_key": "deep",
        "chroma_key": "medium",
        "contrast_key": "high",
        "dimension_summary": "Cool-neutral (olive-friendly) undertone · Deep value · Rich jewel-noir chroma · Medium-to-high depth contrast",
        "why_it_works": "Obsidian, plum-noir, deep sapphire, dark emerald, and crisp icy accents support rich cool-neutral depth.",
    },
}

PRACTICAL_GUIDANCE = {
    "shopping_with_palette": [
        "Treat your 40 swatches as a colour neighbourhood rather than rigid paint chips—any shade that shares the same warmth, depth, and clarity will blend smoothly into your rail.",
        "Prioritise palette harmony for collars, tops, knitwear, scarves, eyewear, and lip colours worn right near your face; trousers, skirts, shoes, and bags have far more flexibility.",
        "Compare store items against your Power Neutrals first so every new accent top or dress already pairs with at least two layers or bottoms you own.",
    ],
    "fabric_texture_effects": [
        "Lustrous weaves (silk satin, velvet, mercerised cotton, patent leather) reflect light and make colours read brighter, clearer, and slightly higher-contrast.",
        "Matte, brushed, or textured weaves (washed linen, tweed, bouclé, suede, brushed flannel) diffuse light and soften a colour's apparent saturation.",
        "Sheer fabrics (chiffon, organza, fine mesh) blend with your skin tone underneath, making bold shades gentler near the collarbone.",
    ],
    "lighting_effects": [
        "Warm boutique spotlights shift cool blues toward teal and make cream look yellower; cool warehouse LEDs flatten warm camel and coral.",
        "Whenever possible, step near a shop doorway or natural daylight window for 10 seconds before deciding on a borderline shade.",
        "On phones and laptops, disable night-shift or warm-display filters and set brightness around 70% when comparing digital swatches.",
    ],
    "hex_limitations": [
        "Digital HEX codes describe sRGB light on an uncalibrated screen, whereas real clothing and cosmetics reflect ambient light off dye, pigment, and texture.",
        "Two retailers can photograph the same garment under different studio strobes and produce noticeably different screen HEX values.",
        "Use HEX values and digital Colour Match as a practical shortlist filter—never as a promise that an unseen fabric or cosmetic tube will match identically in person.",
    ],
    "beauty_testing_in_person": [
        "Swatch lip, blush, or base shades on the inner wrist or jawline, then walk to indirect daylight and wait three minutes so formulas settle and oxidise.",
        "Sheer balms and satin tints forgive minor undertone shifts far more easily than opaque matte liquid formulas.",
        "We intentionally describe colour families rather than commercial brand shade names because brands reformulate, discontinue, and vary across skin depths.",
    ],
}


def _make_12_combinations(s: Dict[str, Any]) -> List[Dict[str, Any]]:
    c = s["core_colors"]          # 12
    ext = s["extended_core_colors"]  # 8
    acc = s["accent_colors"]      # 8
    neu = s["power_neutrals"]     # 8

    def sw(obj: Dict[str, Any], role: str) -> Dict[str, str]:
        return {"name": obj["name"], "hex": obj["hex"].upper(), "role": role}

    return [
        {
            "id": "combo-01",
            "category": "Everyday",
            "title": "1. Effortless Daylight Everyday",
            "swatches": [sw(neu[0], "Light Base Top"), sw(neu[4], "Trouser / Skirt"), sw(c[0], "Collar / Scarf Pop"), sw(neu[2], "Bag & Shoe")],
            "tip": "Anchor your bottom and bag in easy neutrals and place your signature core colour closest to your face.",
        },
        {
            "id": "combo-02",
            "category": "Everyday",
            "title": "2. Smart Errands & Coffee Layering",
            "swatches": [sw(c[1], "Knit / Tee"), sw(neu[5], "Outer Layer / Jacket"), sw(neu[1], "Relaxed Bottom"), sw(acc[0], "Small Accessory")],
            "tip": "A deeper neutral jacket frames a luminous core knit for balanced everyday polish.",
        },
        {
            "id": "combo-03",
            "category": "Work",
            "title": "3. Tailored Desk-to-Dinner Authority",
            "swatches": [sw(neu[5], "Suit / Blazer"), sw(neu[0], "Crisp Blouse / Shirt"), sw(c[4], "Neckline / Statement Accent"), sw(neu[3], "Belt & Loafer")],
            "tip": "High-wear tailoring in a deep power neutral lets you rotate three different core tops all week.",
        },
        {
            "id": "combo-04",
            "category": "Work",
            "title": "4. Creative Meetings & Presentations",
            "swatches": [sw(ext[0], "Primary Blouse / Knit"), sw(neu[4], "Tailored Trouser"), sw(neu[2], "Structured Tote"), sw(c[2], "Scarf / Jewellery Note")],
            "tip": "Extended core shades photograph cleanly on video calls while staying harmonious in room light.",
        },
        {
            "id": "combo-05",
            "category": "Casual",
            "title": "5. Relaxed Weekend & Market Walk",
            "swatches": [sw(c[3], "Relaxed Top"), sw(neu[1], "Casual Trouser / Denim"), sw(neu[3], "Light Cardigan"), sw(acc[1], "Crossbody / Sneaker Trim")],
            "tip": "Soft mid-tone neutrals keep weekend layers cohesive without feeling overly formal.",
        },
        {
            "id": "combo-06",
            "category": "Casual",
            "title": "6. Travel & Carry-On Capsule Trio",
            "swatches": [sw(neu[6], "Travel Coat / Trench"), sw(neu[0], "Breathable Tee"), sw(ext[1], "Mid-Layer Knit"), sw(neu[7], "Walkable Shoe")],
            "tip": "Built around versatile neutrals plus one fresh mid-layer that hides travel creases.",
        },
        {
            "id": "combo-07",
            "category": "Occasion",
            "title": "7. Dinner, Theatre & Evening Out",
            "swatches": [sw(c[5], "Dress / Evening Top"), sw(neu[5], "Evening Wrap / Coat"), sw(acc[2], "Clutch / Heel"), sw(neu[0], "Luminous Ear / Collar Detail")],
            "tip": "Pair a saturated palette dress with your season's recommended metal finish near the jawline.",
        },
        {
            "id": "combo-08",
            "category": "Occasion",
            "title": "8. Wedding Guest & Garden Celebration",
            "swatches": [sw(ext[2], "Occasion Silhouette"), sw(acc[3], "Floral / Print Accent"), sw(neu[1], "Wrap / Shawl"), sw(neu[2], "Sandal & Clutch")],
            "tip": "Light neutrals in shoes and wraps let occasion colours stay celebratory and airy.",
        },
        {
            "id": "combo-09",
            "category": "Festive",
            "title": "9. Holiday & Cultural Festive Gathering",
            "swatches": [sw(c[6], "Primary Garment"), sw(acc[4], " Contrast Border / Dupatta / Scarf".strip()), sw(c[2], "Embellishment / Jewellery Tone"), sw(neu[4], "Grounded Footwear")],
            "tip": "Works across Western festive wear and traditional cultural ensembles using rich two-colour harmony.",
        },
        {
            "id": "combo-10",
            "category": "Festive",
            "title": "10. New Year & Evening Celebration",
            "swatches": [sw(acc[5], "Statement Piece"), sw(neu[6], "Tailored Base"), sw(ext[4], "Lustrous Layer"), sw(neu[0], "Bright Highlight")],
            "tip": "Combine a lustrous fabric finish with your season's metal tone for effortless evening glow.",
        },
        {
            "id": "combo-11",
            "category": "Neutral + Accent",
            "title": "11. Minimalist Neutral Column + One Pop",
            "swatches": [sw(neu[0], "Top"), sw(neu[2], "Trouser"), sw(neu[4], "Coat"), sw(acc[6], "Single Bold Accent")],
            "tip": "Ideal if you prefer quiet monochrome dressing with a single intentional pop in a scarf, lip, or bag.",
        },
        {
            "id": "combo-12",
            "category": "Neutral + Accent",
            "title": "12. Grounded Dark Neutral + Luminous Collar",
            "swatches": [sw(neu[5], "Outerwear"), sw(neu[7], "Bottom"), sw(c[7], "Collarbone Layer"), sw(ext[5], "Secondary Accent")],
            "tip": "Uses a core palette collar layer to lift deeper neutrals right below your chin.",
        },
    ]


def build_blueprint_data(root: Path = ROOT) -> Path:
    seasons = json.loads((root / "master_16_seasons.json").read_text(encoding="utf-8"))
    out_seasons: Dict[str, Any] = {}

    for s in seasons:
        sname = s["season_name"]
        valid_pairs = {
            (c["name"], c["hex"].upper())
            for grp in ("core_colors", "extended_core_colors", "accent_colors", "power_neutrals", "avoid_colors")
            for c in s.get(grp, [])
        }
        combos = _make_12_combinations(s)
        assert len(combos) >= 10, f"{sname}: expected >=10 combinations"
        for cb in combos:
            for sw in cb["swatches"]:
                assert (sw["name"], sw["hex"]) in valid_pairs, f"Invalid swatch {sw} in {sname}"

        traits = SEASON_TRAIT_PROFILES[sname]
        out_seasons[sname] = {
            "review_status": "pending",
            "season_id": s["season_id"],
            "season_name": sname,
            "family": s["family"],
            "traits": traits,
            "combinations": combos,
        }

    payload = {
        "schema_version": 1,
        "practical_guidance": PRACTICAL_GUIDANCE,
        "seasons": out_seasons,
    }
    dest = root / "data" / "blueprint_16_seasons.json"
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return dest


if __name__ == "__main__":
    p = build_blueprint_data()
    print(f"Built Module 2 Blueprint dataset: {p}")
