#!/usr/bin/env python3
"""
F6: Hair, Makeup, Gems & Outfit Boards Generator -> `data/season_guides.json`.
Generates complete, culturally inclusive, brand-free, chemical-free shade-family guides
for all 16 seasons, strictly validated against `schemas/season_guides.schema.json`.
Every entry is marked `review_status: "pending"` until human colourist/MUA sign-off.
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, List

from schema_validator import validate_season_guides

ROOT = Path(__file__).resolve().parent.parent

# Season-family hair, gem, frame & cultural styling profiles (zero brand, product, or chemical terms)
FAMILY_PROFILES: Dict[str, Dict[str, Any]] = {
    "True Spring": {
        "hair": [
            ("Honey Flax Blonde", "#DFBE7D", "Warm sunlit golden reflection"),
            ("Golden Wheat", "#CFA55D", "Soft translucent warm blonde-brown"),
            ("Light Copper Gold", "#C67D43", "Clear warm apricot-copper sheen"),
            ("Butterscotch Chestnut", "#9E6838", "Medium golden-warm brown"),
            ("Warm Caramel Gloss", "#8A562D", "Rich golden-caramel dimension"),
            ("Sunlit Cinnamon Brown", "#734423", "Warm medium-deep chestnut"),
            ("Golden Espresso", "#4B2E1E", "Deep brunette with subtle honey ribboning"),
            ("Warm Sable", "#332018", "Rich dark brown with warm golden luster"),
        ],
        "ask": [
            "Ask your colourist for clear golden or honey-warm tonal reflection rather than smoky or neutral-ash finishes.",
            "Request face-framing ribbons one to two levels lighter than your natural base to echo spring clarity.",
            "Keep dark brunette bases glossy and warm-neutral so depth never turns flat or blue-black.",
        ],
        "caution_hair": [
            "Icy silver-ash or platinum-grey tones near the hairline",
            "Flat blue-black all-over depth without warm reflection",
            "Dusty violet-burgundy tones that mute warm clarity",
        ],
        "gems": ["Peridot", "Warm Turquoise", "Citrine", "Peach Moonstone", "Coral Cabochon", "Honey Amber"],
        "metals": ["Polished Yellow Gold", "Light Brushed Gold", "Warm Champagne Gold"],
        "frames": ["Warm Honey Tortoise", "Translucent Peach-Nude Acetate", "Champagne Wire & Clear Aqua Silk"],
    },
    "Warm Spring": {
        "hair": [
            ("Golden Apricot Blonde", "#D8A15A", "Rich sunlit honey-apricot warmth"),
            ("Ginger Marigold", "#C46B2E", "Vibrant warm copper-gold"),
            ("Toasted Butterscotch", "#A66A33", "Medium golden-toffee brown"),
            ("Copper Chestnut", "#8F4A24", "Warm russet-copper brunette"),
            ("Spiced Honey Brunette", "#784822", "Golden-amber medium-dark brown"),
            ("Warm Pecan", "#61391D", "Grounded warm brown with golden ribbons"),
            ("Burnished Bronze Brown", "#4A2B18", "Deep brown with copper-gold warmth"),
            ("Rich Clove Espresso", "#341F14", "Deepest warm-undertone brunette"),
        ],
        "ask": [
            "Ask your colourist for rich golden, apricot, or copper-warm tonal warmth throughout mid-lengths.",
            "Choose sunlit caramel or copper-gold dimension around the cheekbones rather than pale icy ribbons.",
            "Maintain a warm golden sheen on deeper brown or natural coiled textures.",
        ],
        "caution_hair": [
            "Cool ash-blonde or frosty mushroom tones",
            "Inky blue-violet black",
            "Cool plum-magenta fashion tones",
        ],
        "gems": ["Carnelian", "Golden Topaz", "Warm Jade", "Tiger's Eye", "Spessartine Garnet", "Turquoise Matrix"],
        "metals": ["Brushed Yellow Gold", "Satin Champagne Gold", "Polished Warm Brass"],
        "frames": ["Amber Tortoiseshell", "Warm Caramel Acetate", "Brushed Gold & Marigold Print Silk"],
    },
    "Light Spring": {
        "hair": [
            ("Champagne Cream Blonde", "#EFE0B9", "Airy warm-neutral vanilla blonde"),
            ("Strawberry Honey", "#E0AC84", "Delicate peach-gold pastel warmth"),
            ("Light Golden Almond", "#CEAE82", "Soft sunlit beige-gold"),
            ("Honeyed Oat Light Brown", "#B39068", "Light low-contrast warm brown"),
            ("Soft Caramel Tea", "#997452", "Gentle golden-milk-chocolate tone"),
            ("Warm Hazelnut", "#7E5C40", "Medium warm brown with soft lightness"),
            ("Sunlit Cocoa", "#5E4330", "Softened deep brown with honey glow"),
            ("Warm Truffle", "#423024", "Rich brown kept airy with warm face-framing"),
        ],
        "ask": [
            "Ask your colourist for delicate champagne, honey, or peach-warm dimension that preserves soft contrast.",
            "Keep root transitions blended and airy rather than heavy dark-to-light blocks.",
            "On deeper natural hair, place soft honey-caramel ribbons gently away from the root for subtle lift.",
        ],
        "caution_hair": [
            "Stark jet-black or opaque blue-black",
            "Steely grey-ash toning",
            "Heavy dark burgundy that overwhelms delicate contrast",
        ],
        "gems": ["Morganite", "Aquamarine", "Lemon Quartz", "Freshwater Cream Pearl", "Light Peridot", "Rose Quartz"],
        "metals": ["Pale Champagne Gold", "Polished Light Rose Gold", "Fine Satin Yellow Gold"],
        "frames": ["Crystal Peach Acetate", "Light Honey Blonde Tortoise", "Rose-Gold Wire & Petal Silk"],
    },
    "Bright Spring": {
        "hair": [
            ("Luminous Golden Blonde", "#E6C267", "High-shine clear golden blonde"),
            ("Vivid Copper Apricot", "#D4652F", "Clear radiant copper"),
            ("Clear Honey Chestnut", "#9E6637", "Glossy warm-neutral medium brown"),
            ("Golden Toffee", "#825029", "Crisp caramel-brown with high shine"),
            ("Radiant Cinnamon", "#783B22", "Clear warm red-brown"),
            ("Glossy Mocha Gold", "#543422", "Rich high-luster warm brunette"),
            ("Clear Espresso", "#38231A", "Deep crisp dark brown with mirror shine"),
            ("Luminous Sable", "#241814", "High-contrast warm-neutral black-brown"),
        ],
        "ask": [
            "Ask your colourist for high-shine, clear warm or neutral-warm tones rather than dusty or matte finishes.",
            "Keep your natural depth crisp so eye-and-hair contrast stays lively.",
            "Request clear honey or copper accents rather than muted beige-ash.",
        ],
        "caution_hair": [
            "Dusty matte ash-brown",
            "Smoky grey-lavender toning",
            "Muddy olive-drab blonde",
        ],
        "gems": ["Paraiba-Style Teal Tourmaline", "Vivid Coral Stone", " imperial Topaz".strip().title(), "Emerald Cut Peridot", "Clear Citrine", "Luminous Pearl"],
        "metals": ["Polished Champagne Gold", "High-Shine Yellow Gold", "Bright Rose Gold"],
        "frames": ["Glossy Tortoise with Clear Bridge", "Crisp Espresso & Gold Rim", "Vivid Turquoise or Coral Silk Scarf"],
    },
    "True Summer": {
        "hair": [
            ("Cool Pearl Blonde", "#DDD6CE", "Soft silvery-pearl blonde without yellow cast"),
            ("Ash Flaxen", "#BEB3A8", "Powdery cool-beige blonde"),
            ("Rosewood Taupe", "#998784", "Soft cool rose-taupe light brown"),
            ("Cool Mushroom Brown", "#7E706D", "Classic balanced ash-mushroom brunette"),
            ("Misty Walnut", "#665856", "Medium cool-neutral cocoa"),
            ("Soft Espresso Ash", "#4E4344", "Muted cool dark brown"),
            ("Cool Bitter Cocoa", "#393033", "Deep velvety cool brunette"),
            ("Soft Charcoal Brunette", "#282226", "Deepest softened cool brown-black"),
        ],
        "ask": [
            "Ask your colourist for cool pearl, mushroom, or neutral-ash reflection with zero brassy orange warmth.",
            "Request softly diffused ribbons so transitions look watercolour-smooth rather than striped.",
            "On deep hair, keep reflections cool cocoa or espresso rather than golden-red.",
        ],
        "caution_hair": [
            "Fiery orange-copper or marigold gold",
            "Yellow-brass blonde",
            "Harsh unblended neon highlights",
        ],
        "gems": ["Rose Quartz", "Blue Chalcedony", "White Akoya-Style Pearl", "Aquamarine", "Amethyst Cabochon", "Moonstone"],
        "metals": ["Satin Silver", "Brushed White Gold", "Soft Pewter"],
        "frames": ["Cool Grey-Taupe Acetate", "Translucent Dusty Rose Frame", "Brushed Silver & Misty Blue Silk"],
    },
    "Cool Summer": {
        "hair": [
            ("Silver Pearl Blonde", "#D8DAE2", "Crisp cool silver-champagne"),
            ("Cool Nordic Beige", "#B2B1BC", "Refined cool beige-ash"),
            ("Slate Ash Light Brown", "#84808C", "Crisp medium-light cool brown"),
            ("Cool Mink Brunette", "#66606B", "Balanced cool mink brown"),
            ("Cocoa Ash", "#504954", "Medium-deep cool brunette"),
            ("Plum-Hinted Espresso", "#423442", "Subtle cool berry-brown reflection"),
            ("Deep Cool Coffee", "#302833", "Rich cool dark brown"),
            ("Graphite Sable", "#201B24", "Deep cool black-brown"),
        ],
        "ask": [
            "Ask your colourist for true cool ash, mink, or cool-cocoa reflection that neutralises red/orange warmth.",
            "Keep dimension crisp yet blended in cool beige or silver-pearl tones.",
            "On dark hair, opt for cool espresso or subtle plum-cocoa luster.",
        ],
        "caution_hair": [
            "Golden caramel or honey-copper",
            "Warm rust-auburn",
            "Brassy yellow highlights",
        ],
        "gems": ["Blue Sapphire", "Rhodolite Garnet", "Iolite", "Cool Grey Pearl", "Tanzanite", "Lapis Lazuli"],
        "metals": ["Brushed Silver", "Satin Platinum", "Polished White Gold"],
        "frames": ["Cool Navy Tortoise", "Pewter Wire Frame", "Berry & Cornflower Twill Scarf"],
    },
    "Light Summer": {
        "hair": [
            ("Icy Linen Blonde", "#EAE6E8", "Delicate cool-neutral pale blonde"),
            ("Pearl Champagne", "#D6CED2", "Airy cool-beige pastel blonde"),
            ("Cool Oat Blonde", "#BC8F8F".replace("8F8F", "B4B8"), "Light silvery-oatmeal tone"),
            ("Light Ash Fawn", "#A2989E", "Gentle fawn light brown"),
            ("Soft Rose-Beige Brown", "#8C7D84", "Delicate cool-neutral medium-light brown"),
            ("Misty Almond", "#73666C", "Softened medium cool brown"),
            ("Cool Milk-Cocoa", "#594E54", "Medium-deep cool brown with airy face-framing"),
            ("Soft Velvet Espresso", "#3E363B", "Deep cool brown lifted softly near cheeks"),
        ],
        "ask": [
            "Ask your colourist for airy pearl, cool-oat, or beige-ash dimension with low-contrast blending.",
            "Keep any lightening gentle and cool-toned so yellow warmth never dominates.",
            "On deeper bases, add whisper-fine cool beige or cocoa-pearl dimension around the face.",
        ],
        "caution_hair": [
            "Heavy jet-black all-over colour",
            "Warm orange-ginger or copper",
            "Dark mahogany-red",
        ],
        "gems": ["Pink Opal", "Celestite Blue", "White Seed Pearl", "Light Kunzite", "Milky Aquamarine", "Lavender Jade"],
        "metals": ["Light Satin Silver", "Polished White Gold", "Delicate Cool Rose Gold"],
        "frames": ["Crystal Lilac-Grey Acetate", "Fine Silver Rim", "Chiffon Rose & Baby Sky Scarf"],
    },
    "Soft Summer": {
        "hair": [
            ("Smoky Suede Blonde", "#C2B8BA", "Muted suede-ash blonde"),
            ("Driftwood Ash", "#A19699", "Soft greyed-beige bronde"),
            ("Mushroom Taupe", "#82767A", "Signature smoky mushroom brown"),
            ("Muted Rosewood Brown", "#6E5E64", "Soft cool-neutral mauve-brown"),
            ("Ash Walnut", "#5A4F54", "Velvety medium-dark muted brown"),
            ("Smoky Mocha", "#473E43", "Softened dark cocoa-ash"),
            ("Charcoal Umber", "#362F34", "Deep muted cool-neutral brunette"),
            ("Softened Graphite", "#262226", "Natural off-black with velvety finish"),
        ],
        "ask": [
            "Ask your colourist for smoky mushroom, suede-beige, or neutral-cool tones with a soft satin finish.",
            "Keep root-to-tip transitions low-contrast and seamless (‘lived-in’ blending).",
            "Steer clear of both brassy orange warmth and stark icy-white streaks.",
        ],
        "caution_hair": [
            "Bright fiery copper",
            "High-contrast platinum stripes",
            "Saturated cherry-red",
        ],
        "gems": ["Labradorite", "Smoky Quartz", "Tahitian-Style Grey Pearl", "Amethyst Sage", "Chalcedony", "Blue Lace Agate"],
        "metals": ["Oxidized Silver", "Muted Rose Gold", "Brushed Pewter"],
        "frames": ["Smoky Mauve-Tortoise", "Matte Pewter Frame", "Heather & Eucalyptus Modal Scarf"],
    },
    "True Autumn": {
        "hair": [
            ("Golden Honey-Spice", "#BA8B4E", "Warm earthy golden-amber"),
            ("Muted Copper Leaf", "#A65830", "Classic rich autumn russet-copper"),
            ("Warm Chestnut", "#854A2A", "Full-bodied medium reddish-gold brown"),
            ("Toasted Pecan Brown", "#6E4427", "Earthy warm walnut-brown"),
            ("Rich Auburn", "#6B2F22", "Deep warm cinnamon-auburn"),
            ("Bronze Espresso", "#523321", "Deep brown with warm bronze luster"),
            ("Roasted Coffee", "#3D261A", "Grounded dark warm-undertone brown"),
            ("Warm Mahogany Sable", "#2B1B14", "Deepest brown with subtle russet warmth"),
        ],
        "ask": [
            "Ask your colourist for warm chestnut, copper, bronze, or golden-caramel richness.",
            "Choose multi-tonal earthy dimension rather than stark blonde highlights.",
            "Keep deep brown hair rich with warm bronze or cinnamon reflection.",
        ],
        "caution_hair": [
            "Icy platinum or silver-grey",
            "Cool ash-mushroom toning",
            "Blue-violet black",
        ],
        "gems": ["Amber", "Moss Agate", "Carnelian", "Red Jasper", "Malachite", "Golden South-Sea-Style Pearl"],
        "metals": ["Antique Brass", "Hammered Yellow Gold", "Burnished Copper"],
        "frames": ["Rich Havana Tortoise", "Olive Horn Acetate", "Rust & Forest Moss Wool-Silk Scarf"],
    },
    "Warm Autumn": {
        "hair": [
            ("Sunlit Ginger Gold", "#CA8E3E", "Radiant golden-ginger honey"),
            ("Burnished Copper", "#B55B28", "Warm spiced copper-amber"),
            ("Golden Cinnamon", "#965428", "Toasted golden-cinnamon brown"),
            ("Honeyed Chestnut", "#7D4B26", "Medium brown with sunlit gold glow"),
            ("Amber Pecan", "#693E20", "Rich golden-bronze brunette"),
            ("Toasted Nutmeg", "#54321B", "Warm medium-deep nutmeg brown"),
            ("Spiced Cacao", "#402616", "Deep cacao with golden-amber ribbons"),
            ("Golden Umber", "#2E1C12", "Deepest brunette with warm golden sheen"),
        ],
        "ask": [
            "Ask your colourist for sunlit golden, honey, cinnamon, or burnished copper warmth.",
            "Blend golden-amber ribbons softly around the face for effortless warmth.",
            "Ensure brown toners lean golden-warm rather than neutral-ash.",
        ],
        "caution_hair": [
            "Cool blue-ash or grey-blonde",
            "Stark icy-white highlights",
            "Cool magenta-plum",
        ],
        "gems": ["Citrine", "Hessonite Garnet", "Golden Tiger's Eye", "Peridot Olive", "Warm Coral Stone", "Imperial Topaz"],
        "metals": ["Antique Yellow Gold", "Brushed Copper", "Warm Satin Bronze"],
        "frames": ["Honey-Amber Tortoise", "Brushed Bronze Wire", "Turmeric & Lagoon Printed Scarf"],
    },
    "Soft Autumn": {
        "hair": [
            ("Oatmeal Honey Bronde", "#C7AE8B", "Soft muted warm-beige blonde"),
            ("Toasted Almond Brown", "#A6896B", "Gentle sandy warm-neutral light brown"),
            ("Soft Caramel Suede", "#8E6F54", "Muted caramel-chestnut"),
            ("Muted Cinnamon", "#7D5844", "Softened rose-copper brown"),
            ("Driftwood Chestnut", "#695040", "Velvety medium warm-neutral brown"),
            ("Warm Mushroom-Cocoa", "#574338", "Balanced neutral-warm mocha"),
            ("Softened Walnut", "#45352C", "Deep muted warm brown"),
            ("Velvet Espresso-Bark", "#332721", "Deep brown with soft golden-beige dimension"),
        ],
        "ask": [
            "Ask your colourist for muted honey, toasted almond, or soft caramel tones with gentle transitions.",
            "Keep saturation refined and blended—neither brassy orange nor steely grey.",
            "Use subtle warm-beige face-framing to keep deeper bases soft.",
        ],
        "caution_hair": [
            "Icy platinum-white",
            "Stark jet-black",
            "Vivid neon copper-red",
        ],
        "gems": ["Smoky Topaz", "Green Aventurine", "Peach Aventurine", "Champagne Pearl", "Dendritic Agate", "Sunstone"],
        "metals": ["Satin Antique Brass", "Soft Brushed Rose Gold", "Muted Champagne Gold"],
        "frames": ["Matte Sand-Tortoise", "Champagne-Rose Wire", "Clay Rose & Desert Sage Linen Scarf"],
    },
    "Deep Autumn": {
        "hair": [
            ("Burnished Caramel", "#8F5A32", "Rich toasted caramel accent tone"),
            ("Deep Copper-Auburn", "#753522", "Dark spiced auburn"),
            ("Roasted Chestnut", "#5E3422", "Full-bodied deep warm brown"),
            ("Dark Spiced Mocha", "#4B2B1E", "Deep mocha with bronze warmth"),
            ("Mahogany Espresso", "#42211B", "Rich oxblood-mahogany dark brown"),
            ("Dark Bronze Umber", "#362219", "Grounded deep brown with subtle gold"),
            ("Bitter Cacao", "#291A14", "Near-black warm cacao"),
            ("Warm Obsidian-Brown", "#1F1410", "Deepest natural brown-black with warm luster"),
        ],
        "ask": [
            "Ask your colourist to honour rich natural depth with warm bronze, chestnut, or subtle auburn dimension.",
            "Keep any highlights within two to three levels of your base (caramel or bronze rather than pale blonde).",
            "Maintain a glossy warm-neutral finish rather than flat blue-ash.",
        ],
        "caution_hair": [
            "Pale icy-ash blonde",
            "Frosty silver-violet",
            "Pastel pink or lilac washes",
        ],
        "gems": ["Almandine Garnet", " smoky Citrine".strip().title(), "Dark Green Tourmaline", "Tiger's Eye", "Red Carnelian", "Bronze Pearl"],
        "metals": ["Antique Brass", "Deep Brushed Yellow Gold", "Burnished Bronze"],
        "frames": ["Dark Espresso Tortoise", "Gold-Bridge Horn Frame", "Oxblood & Pine Jacquard Scarf"],
    },
    "True Winter": {
        "hair": [
            ("Icy Platinum", "#ECEEF4", "Pure high-clarity cool platinum"),
            ("Crisp Silver-Salt", "#B4BAC6", "Natural silver-and-charcoal contrast"),
            ("Cool Ash Espresso", "#4B444C", "Crisp cool medium-dark brown"),
            ("Deep Cool Coffee", "#383138", "High-gloss cool dark brunette"),
            ("Inky Mulberry-Black", "#2B1E2B", "Subtle cool berry-black sheen"),
            ("Glossy Raven Brown", "#221E24", "Deep mirror-shine cool brown-black"),
            ("Pure Jet", "#16161B", "Crisp neutral-cool black"),
            ("Blue-Black Luster", "#101320", "High-contrast cool onyx black"),
        ],
        "ask": [
            "Ask your colourist for high-gloss, cool-toned depth (cool espresso, raven, or crisp silver/platinum if going light).",
            "Preserve crisp natural root depth rather than warming the base with golden-caramel.",
            "Request clear mirror-shine glossing with zero brassy warmth.",
        ],
        "caution_hair": [
            "Golden copper or honey-orange",
            "Warm butterscotch balayage",
            "Muted dusty olive-blonde",
        ],
        "gems": ["Emerald", "Ruby", "Royal Blue Sapphire", "Clear Quartz / Diamond-Cut Crystal", "Black Onyx", "White South-Sea-Style Pearl"],
        "metals": ["Polished Silver", "Mirror Platinum", "Crisp White Gold"],
        "frames": ["Glossy Jet Black Acetate", "Polished Silver Rim", "Pure Crimson & Cobalt Silk Scarf"],
    },
    "Cool Winter": {
        "hair": [
            ("Glacial Platinum", "#E6E8F2", "Frosted cool violet-white blonde"),
            ("Pewter Silver", "#9FA5B5", "Refined cool silver-grey"),
            ("Cool Mink Espresso", "#4F4854", "Medium-deep cool ash-brown"),
            ("Inky Violet-Brunette", "#3F3047", "Cool dark brown with subtle amethyst reflection"),
            ("Cool Damsel-Brown", "#382838", "Deep cool plum-espresso"),
            ("Nordic Dark Cocoa", "#2D2733", "Crisp cool dark brown"),
            ("Slate Raven", "#1E1B26", "Deep cool off-black"),
            ("Midnight Onyx", "#14141F", "Pure cool nocturnal black"),
        ],
        "ask": [
            "Ask your colourist for cool espresso, violet-ash, or silver-platinum tones with zero golden cast.",
            "Keep dimension cool and refined (icy-ash or cool plum-espresso rather than caramel).",
            "Embrace natural silver threads—they harmonise effortlessly with Cool Winter.",
        ],
        "caution_hair": [
            "Orange-gold or brassy honey highlights",
            "Warm cinnamon-red",
            "Yellow-cream blonde",
        ],
        "gems": ["Amethyst", "Blue Sapphire", "Rhodolite", "Icy Chalcedony", "Silver Tahitian-Style Pearl", "Spinel"],
        "metals": ["Polished White Gold", "High-Shine Silver", "Cool Rhodium"],
        "frames": ["Crystal Plum-Navy Acetate", "White-Gold Rim", "Royal Amethyst & Polar Ice Scarf"],
    },
    "Bright Winter": {
        "hair": [
            ("Diamond Ice Blonde", "#F0F4FA", "High-clarity icy white-blonde"),
            ("Sterling Silver", "#C0C6D4", "Bright metallic-look natural silver"),
            ("Glossy Cool Chestnut-Ash", "#524952", "Clear cool medium-dark brown"),
            ("Luminous Dark Mocha", "#3B333B", "Crisp glossy dark brunette"),
            ("Cherry-Cola Noir", "#361C28", "High-shine cool cherry-black reflection"),
            ("Mirror Espresso", "#262129", "Ultra-glossy cool-neutral dark brown"),
            ("Crisp Onyx", "#17171F", "High-contrast glossy black"),
            ("Electric Blue-Black", "#101524", "Deepest luminous cool black"),
        ],
        "ask": [
            "Ask your colourist for maximum shine and crisp cool-neutral clarity rather than muted or smoky toners.",
            "Keep dark hair deep and mirror-glossy so facial contrast pops.",
            "If wearing silver or icy blonde, keep it crisp and bright rather than beige-grey.",
        ],
        "caution_hair": [
            "Muted dusty mushroom-brown",
            "Warm golden-caramel",
            "Flat matte warm brown",
        ],
        "gems": ["Blue Topaz", "Fuchsia Tourmaline", "Vivid Emerald", "Clear Rock Crystal", "Black Spinel", "Bright White Pearl"],
        "metals": ["Mirror Silver", "Polished Rhodium", "High-Shine White Gold"],
        "frames": ["Crisp Black & Crystal Duo-Tone", "Polished Chrome Wire", "Neon Rose & Electric Cyan Silk"],
    },
    "Deep Winter": {
        "hair": [
            ("Cool Dark Chocolate", "#42353B", "Rich cool-neutral dark brown"),
            ("Blackberry Brunette", "#382233", "Deep brown with cool blackberry luster"),
            ("Abyssal Espresso", "#2E242B", "Grounded cool espresso"),
            ("Dark Plum-Noir", "#2B1929", "Subtle nocturnal plum-black"),
            ("Cool Ebony-Brown", "#211B22", "Deepest cool-neutral brown-black"),
            ("Charcoal Silver-Blend", "#4A4D57", "High-depth salt-and-pepper blend"),
            ("Obsidian Jet", "#15151C", "Rich velvety black"),
            ("Midnight Indigo-Black", "#0F1220", "Deepest cool nocturnal black"),
        ],
        "ask": [
            "Ask your colourist to preserve deep, rich cool-neutral darkness with glossy blackberry or espresso reflection.",
            "Keep any subtle dimension cool cocoa or plum-noir within two levels of your natural depth.",
            "Keep the hairline rich and grounded rather than over-lightened so natural brow-and-eye depth stays anchored.",
        ],
        "caution_hair": [
            "Bright golden-copper or ginger",
            "Pale yellow-blonde highlights",
            "Warm butterscotch ombré",
        ],
        "gems": ["Garnet Wine", "Deep Blue Sapphire", "Black Onyx", "Dark Green Emerald", "Amethyst Deep", "Peacock Dark Pearl"],
        "metals": ["Polished White Gold", "Dark Gunmetal", "Burnished Sterling Silver"],
        "frames": ["Deep Obsidian Acetate", "Gunmetal & Silver Rim", "Black Cherry & Sapphire Velvet Scarf"],
    },
}


def build_season_guides(root: Path = ROOT) -> Path:
    seasons = json.loads((root / "master_16_seasons.json").read_text(encoding="utf-8"))
    guides: Dict[str, Any] = {}

    for s in seasons:
        sname = s["season_name"]
        prof = FAMILY_PROFILES[sname]
        c = s["core_colors"]
        ext = s.get("extended_core_colors") or c[:8]
        acc = s.get("accent_colors") or c[4:12]
        neu = s["power_neutrals"]
        mg = s["makeup_guide"]

        guides[sname] = {
            "review_status": "pending",
            "hair": {
                "shades": [
                    {"name": nm, "hex": hx, "note": nt, "review_status": "pending"}
                    for nm, hx, nt in prof["hair"]
                ],
                "ask_your_colourist": prof["ask"],
                "test_with_caution": prof["caution_hair"],
            },
            "makeup": {
                "lip": [
                    {"name": f"{mg['lip']['everyday'].title()} Sheer Balm", "hex_example": c[0]["hex"], "note": "Effortless daytime lip family; confirm in natural daylight.", "review_status": "pending"},
                    {"name": f"{mg['lip']['everyday'].title()} Satin", "hex_example": ext[0]["hex"], "note": "Polished workwear & smart-casual lip family.", "review_status": "pending"},
                    {"name": f"{mg['lip']['bold'].title()} Crème", "hex_example": c[4]["hex"], "note": "Statement dinner & celebration lip family.", "review_status": "pending"},
                    {"name": f"{mg['lip']['bold'].title()} Velvet", "hex_example": acc[0]["hex"], "note": "Festive, bridal-guest & formal occasion lip family.", "review_status": "pending"},
                ],
                "blush": [
                    {"name": f"{mg['blush'].title()} Soft Wash", "hex_example": c[5]["hex"], "note": "Natural daytime cheek flush.", "review_status": "pending"},
                    {"name": f"{c[0]['name']} Glow", "hex_example": c[0]["hex"], "note": "Luminous lifted cheek harmony.", "review_status": "pending"},
                    {"name": f"{neu[2]['name']} Sculpt", "hex_example": neu[2]["hex"], "note": "Subtle cheekbone warmth/contour harmony.", "review_status": "pending"},
                ],
                "eye": [
                    {"name": f"{neu[0]['name']} Lid Base", "hex_example": neu[0]["hex"], "note": "Clean brow-bone & inner-corner wash.", "review_status": "pending"},
                    {"name": f"{mg['eyeshadow'].title()} Crease", "hex_example": neu[3]["hex"], "note": "Everyday softly blended crease definition.", "review_status": "pending"},
                    {"name": f"{c[1]['name']} Evening Accent", "hex_example": c[1]["hex"], "note": "Festive liner or outer-corner jewel accent.", "review_status": "pending"},
                ],
            },
            "gems_accessories": {
                "gems": prof["gems"],
                "metal_finishes": prof["metals"],
                "frames_scarves": prof["frames"],
            },
            "outfit_boards": [
                {
                    "name": "1. Everyday Work & Desk-to-Dinner",
                    "colour_names": [neu[0]["name"], neu[5]["name"], c[0]["name"], c[1]["name"], neu[2]["name"]],
                },
                {
                    "name": "2. Relaxed Weekend & Travel Layering",
                    "colour_names": [neu[1]["name"], neu[3]["name"], c[3]["name"], ext[1]["name"], acc[1]["name"]],
                },
                {
                    "name": "3. Wedding Guest & Evening Occasion",
                    "colour_names": [c[4]["name"], acc[0]["name"], ext[2]["name"], neu[0]["name"], neu[4]["name"]],
                },
                {
                    "name": "4. Cultural Festive & Ceremonial Harmony",
                    "colour_names": [c[2]["name"], acc[2]["name"], c[0]["name"], neu[0]["name"], ext[3]["name"]],
                },
            ],
        }

    validate_season_guides(guides, seasons)
    out = root / "data" / "season_guides.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(guides, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return out


if __name__ == "__main__":
    p = build_season_guides()
    print(f"F6 Season Guides built & validated: {p}")
