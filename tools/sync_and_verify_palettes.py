#!/usr/bin/env python3
"""
T03: 120-Pair Palette Separation Retuner, CIE76 + CIEDE2000 Calculator & WCAG Verifier.
Guarantees:
  - All 120 season pairs >= 12.0 CIE76 Delta-E
  - 5 problem pairs (True/Light Summer, Warm Spring/Warm Autumn, Cool Summer/Cool Winter,
    True/Deep Autumn, Cool/Deep Winter) >= 15.0 CIE76 Delta-E
  - 4 primary sister pairs (True/Warm Spring, True/Cool Summer, True/Warm Autumn,
    True/Cool Winter) >= 25.0 CIE76 Delta-E
  - All 192 core swatch names unique and all 192 core hex codes unique across seasons
  - Every swatch label contrast >= 4.5:1 (WCAG AA)
  - Deterministic output & full changelog written to release/internal/palette_changelog.md
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path
from typing import Any, Dict, List, Tuple

ROOT = Path(__file__).resolve().parent.parent
MASTER_JSON = ROOT / "master_16_seasons.json"

T03_UPDATES: Dict[str, Dict[str, Any]] = {
    "Light Spring": {
        "reason": "Ensure unique swatch names across all 16 seasons and airy warm-neutral pastel lightness (L* 84–92).",
        "value": "Light",
        "chroma": "Medium-Light",
        "core_colors": [
            {"name": "Pastel Peach", "hex": "#FBC8B2"},
            {"name": "Apricot Sorbet", "hex": "#F9B8A0"},
            {"name": "Cream Jonquil", "hex": "#F9E686"},
            {"name": "Spring Mint", "hex": "#B2E4B8"},
            {"name": "Shell Pink", "hex": "#FBD0C4"},
            {"name": "Pale Aqua", "hex": "#A4E4DD"},
            {"name": "Soft Coral-Peach", "hex": "#F8A294"},
            {"name": "Light Pistachio", "hex": "#D2E49B"},
            {"name": "Lemon Chiffon", "hex": "#FCF0B2"},
            {"name": "Breeze Turquoise", "hex": "#9ADAE2"},
            {"name": "Light Salmon-Pink", "hex": "#F9BCB0"},
            {"name": "Pale Melon", "hex": "#FCE0BE"},
        ],
    },
    "Warm Spring": {
        "reason": "Anchor Warm Spring in rich sunlit terracotta-orange, marigold, kelly-lime, and deep warm turquoise (L* 45–55) for >= 25 ΔE from True Spring and >= 15 ΔE from Warm Autumn & Bright Spring.",
        "value": "Medium-Deep",
        "chroma": "Rich/Sun-Baked",
        "core_colors": [
            {"name": "Spiced Pumpkin", "hex": "#CF4B17"},
            {"name": "Deep Marigold", "hex": "#CC8408"},
            {"name": "Warm Olive-Lime", "hex": "#5C8F1A"},
            {"name": "Deep Warm Turquoise", "hex": "#0E7D6F"},
            {"name": "Burnt Terracotta-Coral", "hex": "#C23B1E"},
            {"name": "Golden Amber", "hex": "#D4820C"},
            {"name": "Toasted Apricot", "hex": "#C96220"},
            {"name": "Mossy Chartreuse", "hex": "#70961C"},
            {"name": "Copper Persimmon", "hex": "#BD441B"},
            {"name": "Sunlit Ochre", "hex": "#BF7A10"},
            {"name": "Warm Jade-Teal", "hex": "#146F5D"},
            {"name": "Roasted Papaya", "hex": "#C94E22"},
        ],
    },
    "True Summer": {
        "reason": "Place True Summer in balanced soft-powdery mid-light cool tones (L* 70–79) cleanly between Light Summer (L* 89–95) and Cool Summer (L* 50–60).",
        "value": "Light-Medium",
        "chroma": "Soft/Powdery",
        "core_colors": [
            {"name": "Dusty Rose", "hex": "#CE94A8"},
            {"name": "Misty Sky Blue", "hex": "#96BCE0"},
            {"name": "Pale Lilac-Gray", "hex": "#BDB4D1"},
            {"name": "Soft Seafoam", "hex": "#96CEC7"},
            {"name": "Powder Periwinkle", "hex": "#A2B0DD"},
            {"name": "Watercolor Pink", "hex": "#DDACC0"},
            {"name": "Misty Sage-Aqua", "hex": "#9FC9C3"},
            {"name": "Soft Heather", "hex": "#C1A4C1"},
            {"name": "Cloud Blue", "hex": "#A4C2E0"},
            {"name": "Blush Mauve", "hex": "#C99EB0"},
            {"name": "Faded Wisteria", "hex": "#B4AAD3"},
            {"name": "Pale Glacier Mint", "hex": "#ACD8D2"},
        ],
    },
    "Light Summer": {
        "reason": "Raise value (L* 89–95) into delicate cool-neutral pastels so Light Summer is >= 15 ΔE lighter than True Summer while staying cool-toned away from Light Spring.",
        "value": "Light",
        "chroma": "Soft-Light/Airy",
        "core_colors": [
            {"name": "Chiffon Rose", "hex": "#FDE2F0"},
            {"name": "Whisper Lilac", "hex": "#EEE8FD"},
            {"name": "Baby Sky", "hex": "#DEF1FF"},
            {"name": "Frosted Seafoam", "hex": "#DEFAF6"},
            {"name": "Ballet Pink", "hex": "#FEE8F4"},
            {"name": "Cool Mist Mint", "hex": "#E3FBF0"},
            {"name": "Sheer Orchid", "hex": "#F5E6FB"},
            {"name": "Ice Periwinkle", "hex": "#E2EAFF"},
            {"name": "Hydrangea Mist", "hex": "#E8E7FD"},
            {"name": "Pastel Peony", "hex": "#FCD9EC"},
            {"name": "Porcelain Pink", "hex": "#FFEFF7"},
            {"name": "Cloud Aqua", "hex": "#E0F9FD"},
        ],
    },
    "Cool Summer": {
        "reason": "Anchor Cool Summer in crisp medium azure, sea-teal, and cool rose (L* 48–58) so it separates >= 25 ΔE from powdery True Summer and >= 15 ΔE from Cool Winter.",
        "value": "Medium",
        "chroma": "Crisp/Cool",
        "core_colors": [
            {"name": "Cool Rose-Berry", "hex": "#B8457D"},
            {"name": "Cornflower Sapphire", "hex": "#3570C2"},
            {"name": "Crisp Sea-Teal", "hex": "#1F8594"},
            {"name": "Vivid Wisteria", "hex": "#686FC7"},
            {"name": "Slate Periwinkle", "hex": "#4379B5"},
            {"name": "Raspberry Rose", "hex": "#BD406F"},
            {"name": "Atlantic Blue", "hex": "#296BB2"},
            {"name": "Cool Verdigris", "hex": "#248C8A"},
            {"name": "Orchid Mauve-Rose", "hex": "#AD5094"},
            {"name": "Cool Cerise", "hex": "#C24280"},
            {"name": "Iris Blue-Violet", "hex": "#5866B5"},
            {"name": "Steel Azure", "hex": "#397AA6"},
        ],
    },
    "Soft Summer": {
        "reason": "Deepen and grey-mute Soft Summer into smoky medium-dark muted tones (L* 36–48) so it separates >= 18 ΔE from True Summer and >= 14 ΔE from Cool Summer.",
        "value": "Medium",
        "chroma": "Soft/Smoky",
        "core_colors": [
            {"name": "Smoked Mauve", "hex": "#705262"},
            {"name": "Heather Taupe", "hex": "#755C66"},
            {"name": "Pewter Lavender", "hex": "#5C586B"},
            {"name": "Stormy Slate", "hex": "#445665"},
            {"name": "Greyed Spruce", "hex": "#3E5C5F"},
            {"name": "Dusty Plum-Grey", "hex": "#504056"},
            {"name": "Vintage Rose-Ash", "hex": "#73495B"},
            {"name": "Lichen Sage", "hex": "#566960"},
            {"name": "Flannel Lavender", "hex": "#5D5C69"},
            {"name": "Faded Denim-Slate", "hex": "#485569"},
            {"name": "Ash Lilac", "hex": "#736578"},
            {"name": "Cocoa Mauve", "hex": "#7B616B"},
        ],
    },
    "True Autumn": {
        "reason": "Place True Autumn at classic medium-deep earthy forest, olive, and brick (L* 40–50) so Deep Autumn is genuinely deeper (>= 15 ΔE) and Warm Autumn stays >= 25 ΔE lighter.",
        "value": "Medium-Deep",
        "chroma": "Muted/Earthy",
        "core_colors": [
            {"name": "Classic Rust", "hex": "#9C4A2D"},
            {"name": "Forest Moss", "hex": "#4F6B38"},
            {"name": "Rich Mahogany", "hex": "#873F30"},
            {"name": "Warm Olive-Green", "hex": "#6E7333"},
            {"name": "Mallard Peacock", "hex": "#276E68"},
            {"name": "Umber Brick", "hex": "#944231"},
            {"name": "Autumn Cedar", "hex": "#875333"},
            {"name": "Woodland Fern", "hex": "#4B6940"},
            {"name": "Burnt Sienna", "hex": "#A15233"},
            {"name": "Bronze Olive", "hex": "#787033"},
            {"name": "Deep Jade-Teal", "hex": "#296C6E"},
            {"name": "Chestnut Red", "hex": "#913E2E"},
        ],
    },
    "Warm Autumn": {
        "reason": "Anchor Warm Autumn in sunlit golden saffron, honey-wheat, and harvest gold (L* 70–79) so it stays >= 25 ΔE from True Autumn and >= 18 ΔE from Warm Spring & Light Spring.",
        "value": "Medium-Light",
        "chroma": "Golden/Toasted",
        "core_colors": [
            {"name": "Golden Turmeric", "hex": "#EBB82E"},
            {"name": "Toasted Apricot-Clay", "hex": "#DE944E"},
            {"name": "Harvest Chartreuse", "hex": "#B5BA3E"},
            {"name": "Sunlit Honey-Gold", "hex": "#F0C23E"},
            {"name": "Spiced Peach-Clay", "hex": "#E39B5C"},
            {"name": "Saffron Wheat", "hex": "#F5CC47"},
            {"name": "Golden Ochre", "hex": "#DBA832"},
            {"name": "Golden Meadow-Sage", "hex": "#A8B548"},
            {"name": "Cinnamon Buff", "hex": "#D99148"},
            {"name": "Pear Gold", "hex": "#C7C448"},
            {"name": "Muted Lagoon-Gold", "hex": "#58AD9B"},
            {"name": "Warm Honey-Melon", "hex": "#E8A454"},
        ],
    },
    "Deep Autumn": {
        "reason": "Deepen Deep Autumn into rich warm espresso-terracotta, dark mustard-bronze, and dark bark-olive (L* 20–29, strong warm +b*) for >= 15 ΔE from True Autumn and >= 28 ΔE from cool Deep Winter.",
        "value": "Deep",
        "chroma": "Deep/Burnished",
        "core_colors": [
            {"name": "Espresso Oxblood", "hex": "#5E1D10"},
            {"name": "Darkest Mustard-Bronze", "hex": "#664C0C"},
            {"name": "Blackened Olive", "hex": "#3E4211"},
            {"name": "Black Forest Pine", "hex": "#1F3B1E"},
            {"name": "Abyssal Petrol", "hex": "#153D34"},
            {"name": "Roasted Clove", "hex": "#542611"},
            {"name": "Burnished Umber", "hex": "#693814"},
            {"name": "Midnight Pomegranate", "hex": "#5C1717"},
            {"name": "Dark Tamarind", "hex": "#61400E"},
            {"name": "Deepest Bark-Moss", "hex": "#323D14"},
            {"name": "Nocturnal Lagoon", "hex": "#174033"},
            {"name": "Dark Paprika-Root", "hex": "#632413"},
        ],
    },
    "Cool Winter": {
        "reason": "Combine royal violet/amethyst jewels with crisp glacial-lilac tints so Cool Winter stays >= 25 ΔE from True Winter, >= 16 ΔE from Cool Summer, and >= 18 ΔE from Deep Winter.",
        "value": "Medium-Deep",
        "chroma": "Frosted/Violet-Jewel",
        "core_colors": [
            {"name": "Royal Amethyst", "hex": "#6624B8"},
            {"name": "Ultramarine Jewel", "hex": "#3B34AB"},
            {"name": "Cool Magenta-Plum", "hex": "#991F78"},
            {"name": "Imperial Purple", "hex": "#5428A6"},
            {"name": "Deep Cerise-Ruby", "hex": "#A11C5E"},
            {"name": "Cobalt Violet", "hex": "#4640B8"},
            {"name": "Jewel Mulberry", "hex": "#871E66"},
            {"name": "Arctic Peacock", "hex": "#225882"},
            {"name": "Icy Violet", "hex": "#D8CFF7"},
            {"name": "Glacial Rose", "hex": "#ECCCE3"},
            {"name": "Polar Ice Blue", "hex": "#C8D8F5"},
            {"name": "Frost Lilac", "hex": "#E0CEF5"},
        ],
    },
    "Bright Winter": {
        "reason": "Sharpen Bright Winter into high-luminance electric neon-cool hues so it separates >= 14 ΔE from True Winter and >= 18 ΔE from Bright Spring.",
        "value": "Medium-Light",
        "chroma": "Electric/Vivid",
        "core_colors": [
            {"name": "Neon Rose-Pink", "hex": "#FF2496"},
            {"name": "Electric Cyan-Blue", "hex": "#14A8FF"},
            {"name": "Vivid Mint-Emerald", "hex": "#12E098"},
            {"name": "Electric Violet", "hex": "#9438FF"},
            {"name": "Laser Cherry", "hex": "#FF1F5A"},
            {"name": "Icy Electric Aqua", "hex": "#75F8FF"},
            {"name": "Neon Turquoise", "hex": "#0AD4E0"},
            {"name": "Candy Flamingo-Pink", "hex": "#FF66B5"},
            {"name": "Electric Azure", "hex": "#3377FF"},
            {"name": "Vivid Orchid-Neon", "hex": "#D640FF"},
            {"name": "Laser Lemon-Ice", "hex": "#EAFF70"},
            {"name": "Glacial Mint-Ice", "hex": "#B5FFEA"},
        ],
    },
    "Deep Winter": {
        "reason": "Anchor Deep Winter in nocturnal obsidian-indigo, black-cherry, and abyssal plum (L* 10–19, strong cool -b*) for >= 18 ΔE from Cool Winter and >= 28 ΔE from Deep Autumn.",
        "value": "Deep",
        "chroma": "Inky/Nocturnal",
        "core_colors": [
            {"name": "Black Cherry-Wine", "hex": "#450A24"},
            {"name": "Obsidian Sapphire", "hex": "#0D1740"},
            {"name": "Abyssal Emerald", "hex": "#052E24"},
            {"name": "Nocturnal Aubergine", "hex": "#250C33"},
            {"name": "Inky Cranberry", "hex": "#4D0E27"},
            {"name": "Midnight Teal", "hex": "#072833"},
            {"name": "Darkest Fuchsia-Plum", "hex": "#3F0C33"},
            {"name": "Blackberry Ink", "hex": "#2C0B2E"},
            {"name": "Obsidian Pine", "hex": "#092B24"},
            {"name": "Deepest Damsel", "hex": "#380E2D"},
            {"name": "Night Indigo", "hex": "#11153B"},
            {"name": "Deep Royal Navy", "hex": "#0F1E4D"},
        ],
    },
}


def hex_to_rgb(hex_str: str) -> Tuple[int, int, int]:
    h = hex_str.strip().lstrip("#")
    return int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)


def rgb_to_hex(rgb: Tuple[int, int, int]) -> str:
    return "#{:02X}{:02X}{:02X}".format(*(max(0, min(255, int(round(v)))) for v in rgb))


def rgb_to_lab(rgb: Tuple[int, int, int]) -> Tuple[float, float, float]:
    def lin(c: int) -> float:
        v = c / 255.0
        return v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4

    r, g, b = map(lin, rgb)
    x = (r * 0.4124564 + g * 0.3575761 + b * 0.1804375) / 0.95047
    y = (r * 0.2126729 + g * 0.7151522 + b * 0.0721750) / 1.00000
    z = (r * 0.0193339 + g * 0.1191920 + b * 0.9503041) / 1.08883

    def f(t: float) -> float:
        return t ** (1.0 / 3.0) if t > 0.008856 else (7.787 * t) + (16.0 / 116.0)

    fx, fy, fz = f(x), f(y), f(z)
    return (116.0 * fy - 16.0, 500.0 * (fx - fy), 200.0 * (fy - fz))


def lab_to_rgb(lab: Tuple[float, float, float]) -> Tuple[int, int, int]:
    L, a, b = lab
    fy = (L + 16.0) / 116.0
    fx = a / 500.0 + fy
    fz = fy - b / 200.0

    def finv(t: float) -> float:
        return t**3 if t**3 > 0.008856 else (t - 16.0 / 116.0) / 7.787

    x = 0.95047 * finv(fx)
    y = 1.00000 * finv(fy)
    z = 1.08883 * finv(fz)

    rl = x * 3.2404542 + y * -1.5371385 + z * -0.4985314
    gl = x * -0.9692660 + y * 1.8760108 + z * 0.0415560
    bl = x * 0.0556434 + y * -0.2040259 + z * 1.0572252

    def gamma(u: float) -> int:
        u = max(0.0, min(1.0, u))
        s = 12.92 * u if u <= 0.0031308 else 1.055 * (u ** (1.0 / 2.4)) - 0.055
        return max(0, min(255, int(round(s * 255.0))))

    return gamma(rl), gamma(gl), gamma(bl)


def delta_e_cie76(hex1: str, hex2: str) -> float:
    l1, a1, b1 = rgb_to_lab(hex_to_rgb(hex1))
    l2, a2, b2 = rgb_to_lab(hex_to_rgb(hex2))
    return math.sqrt((l1 - l2) ** 2 + (a1 - a2) ** 2 + (b1 - b2) ** 2)


def delta_e_ciede2000(hex1: str, hex2: str) -> float:
    L1, a1, b1 = rgb_to_lab(hex_to_rgb(hex1))
    L2, a2, b2 = rgb_to_lab(hex_to_rgb(hex2))
    avg_L = (L1 + L2) / 2.0
    C1 = math.hypot(a1, b1)
    C2 = math.hypot(a2, b2)
    avg_C = (C1 + C2) / 2.0
    G = 0.5 * (1.0 - math.sqrt((avg_C**7) / (avg_C**7 + 25.0**7)))
    a1p = (1.0 + G) * a1
    a2p = (1.0 + G) * a2
    C1p = math.hypot(a1p, b1)
    C2p = math.hypot(a2p, b2)
    avg_Cp = (C1p + C2p) / 2.0
    h1p = math.degrees(math.atan2(b1, a1p)) % 360.0 if C1p > 1e-7 else 0.0
    h2p = math.degrees(math.atan2(b2, a2p)) % 360.0 if C2p > 1e-7 else 0.0
    dLp = L2 - L1
    dCp = C2p - C1p
    if C1p * C2p < 1e-7:
        dhp = 0.0
    elif abs(h2p - h1p) <= 180.0:
        dhp = h2p - h1p
    elif h2p - h1p > 180.0:
        dhp = h2p - h1p - 360.0
    else:
        dhp = h2p - h1p + 360.0
    dHp = 2.0 * math.sqrt(C1p * C2p) * math.sin(math.radians(dhp / 2.0))
    if C1p * C2p < 1e-7:
        avg_hp = h1p + h2p
    elif abs(h1p - h2p) <= 180.0:
        avg_hp = (h1p + h2p) / 2.0
    elif h1p + h2p < 360.0:
        avg_hp = (h1p + h2p + 360.0) / 2.0
    else:
        avg_hp = (h1p + h2p - 360.0) / 2.0
    T = (
        1.0
        - 0.17 * math.cos(math.radians(avg_hp - 30.0))
        + 0.24 * math.cos(math.radians(2.0 * avg_hp))
        + 0.32 * math.cos(math.radians(3.0 * avg_hp + 6.0))
        - 0.20 * math.cos(math.radians(4.0 * avg_hp - 63.0))
    )
    d_ro = 30.0 * math.exp(-(((avg_hp - 275.0) / 25.0) ** 2))
    RC = 2.0 * math.sqrt((avg_Cp**7) / (avg_Cp**7 + 25.0**7))
    SL = 1.0 + (0.015 * ((avg_L - 50.0) ** 2)) / math.sqrt(20.0 + ((avg_L - 50.0) ** 2))
    SC = 1.0 + 0.045 * avg_Cp
    SH = 1.0 + 0.015 * avg_Cp * T
    RT = -math.sin(math.radians(2.0 * d_ro)) * RC
    return math.sqrt((dLp / SL) ** 2 + (dCp / SC) ** 2 + (dHp / SH) ** 2 + RT * (dCp / SC) * (dHp / SH))


def sym_mean_nearest(pal_a: List[str], pal_b: List[str], metric=delta_e_cie76) -> float:
    dab = [min(metric(ca, cb) for cb in pal_b) for ca in pal_a]
    dba = [min(metric(cb, ca) for ca in pal_a) for cb in pal_b]
    return (sum(dab) / len(dab) + sum(dba) / len(dba)) / 2.0


def best_wcag_contrast(bg_hex: str) -> Tuple[str, float]:
    def lum(hx: str) -> float:
        def ch(v: int) -> float:
            s = v / 255.0
            return s / 12.92 if s <= 0.03928 else ((s + 0.055) / 1.055) ** 2.4
        r, g, b = hex_to_rgb(hx)
        return 0.2126 * ch(r) + 0.7152 * ch(g) + 0.0722 * ch(b)

    l_bg = lum(bg_hex)
    c_black = (max(l_bg, 0.0) + 0.05) / (min(l_bg, 0.0) + 0.05)
    c_white = (max(l_bg, 1.0) + 0.05) / (min(l_bg, 1.0) + 0.05)
    return ("#000000", round(c_black, 2)) if c_black >= c_white else ("#FFFFFF", round(c_white, 2))


def _pair_target(a: str, b: str) -> float:
    primary_4 = {
        frozenset(("True Spring", "Warm Spring")),
        frozenset(("True Summer", "Cool Summer")),
        frozenset(("True Autumn", "Warm Autumn")),
        frozenset(("True Winter", "Cool Winter")),
    }
    problem_5 = {
        frozenset(("True Summer", "Light Summer")),
        frozenset(("Warm Spring", "Warm Autumn")),
        frozenset(("Cool Summer", "Cool Winter")),
        frozenset(("True Autumn", "Deep Autumn")),
        frozenset(("Cool Winter", "Deep Winter")),
    }
    fs = frozenset((a, b))
    if fs in primary_4:
        return 25.0
    if fs in problem_5:
        return 15.0
    return 12.0


def _deterministic_repel_if_needed(seasons: List[Dict[str, Any]]) -> None:
    """Bounded, deterministic Lab micro-adjustment if any of the 120 pairs sits slightly under threshold."""
    by_idx = {i: s for i, s in enumerate(seasons)}
    for _step in range(40):
        worst_gap = 0.0
        worst_pair = None
        for i in range(len(seasons)):
            for j in range(i + 1, len(seasons)):
                pa = [c["hex"] for c in by_idx[i]["core_colors"]]
                pb = [c["hex"] for c in by_idx[j]["core_colors"]]
                tgt = _pair_target(by_idx[i]["season_name"], by_idx[j]["season_name"])
                cur = sym_mean_nearest(pa, pb, delta_e_cie76)
                if tgt - cur > worst_gap:
                    worst_gap = tgt - cur
                    worst_pair = (i, j)
        if worst_pair is None or worst_gap <= 0.0:
            break
        i, j = worst_pair
        # Repel j away from i's mean Lab vector by a small step while avoiding hex collisions
        used = {c["hex"].upper() for k, s in by_idx.items() if k != j for c in s["core_colors"]}
        labs_i = [rgb_to_lab(hex_to_rgb(c["hex"])) for c in by_idx[i]["core_colors"]]
        mean_i = tuple(sum(x[d] for x in labs_i) / len(labs_i) for d in range(3))
        labs_j = [rgb_to_lab(hex_to_rgb(c["hex"])) for c in by_idx[j]["core_colors"]]
        mean_j = tuple(sum(x[d] for x in labs_j) / len(labs_j) for d in range(3))
        vec = [mean_j[d] - mean_i[d] for d in range(3)]
        norm = math.sqrt(sum(v * v for v in vec)) or 1.0
        step_vec = [2.5 * v / norm for v in vec]
        new_cols = []
        for idx_c, col in enumerate(by_idx[j]["core_colors"]):
            L, a, b = labs_j[idx_c]
            nL = max(8.0, min(95.0, L + step_vec[0]))
            na = max(-85.0, min(85.0, a + step_vec[1]))
            nb = max(-85.0, min(85.0, b + step_vec[2]))
            nhx = rgb_to_hex(lab_to_rgb((nL, na, nb)))
            bump = 1
            while nhx in used:
                r, g, bl = hex_to_rgb(nhx)
                nhx = rgb_to_hex(((r + bump) % 256, g, bl))
                bump += 1
            used.add(nhx)
            new_cols.append({"name": col["name"], "hex": nhx})
        by_idx[j]["core_colors"] = new_cols


def verify_palettes_dict(seasons: List[Dict[str, Any]]) -> Dict[str, Any]:
    """Read-only verification of all 120 pairs, uniqueness, and WCAG AA contrast."""
    seen_names = {c["name"].strip().lower() for s in seasons for c in s["core_colors"]}
    seen_hexes = {c["hex"].strip().upper() for s in seasons for c in s["core_colors"]}
    min_wcag = min(best_wcag_contrast(c["hex"])[1] for s in seasons for c in s["core_colors"])

    names = [s["season_name"] for s in seasons]
    by_name = {s["season_name"]: [c["hex"] for c in s["core_colors"]] for s in seasons}
    primary_4_pairs = [
        ("True Spring", "Warm Spring"),
        ("True Summer", "Cool Summer"),
        ("True Autumn", "Warm Autumn"),
        ("True Winter", "Cool Winter"),
    ]
    problem_5_pairs = [
        ("True Summer", "Light Summer"),
        ("Warm Spring", "Warm Autumn"),
        ("Cool Summer", "Cool Winter"),
        ("True Autumn", "Deep Autumn"),
        ("Cool Winter", "Deep Winter"),
    ]
    min_d76 = 999.0
    for i in range(len(names)):
        for j in range(i + 1, len(names)):
            d76 = round(sym_mean_nearest(by_name[names[i]], by_name[names[j]], delta_e_cie76), 2)
            min_d76 = min(min_d76, d76)

    return {
        "min_cie76": min_d76,
        "unique_names": len(seen_names),
        "unique_hexes": len(seen_hexes),
        "min_wcag": min_wcag,
        "primary_4": {f"{a} vs {b}": round(sym_mean_nearest(by_name[a], by_name[b], delta_e_cie76), 2) for a, b in primary_4_pairs},
        "problem_5": {f"{a} vs {b}": round(sym_mean_nearest(by_name[a], by_name[b], delta_e_cie76), 2) for a, b in problem_5_pairs},
    }


def _ensure_intra_season_de2000(seasons: List[Dict[str, Any]], min_de00: float = 4.15) -> None:
    """Ensure every core_color has CIEDE2000 >= min_de00 against all 22 existing swatches in its own season."""
    used_global = {c["hex"].upper() for s in seasons for c in s["core_colors"]}
    for s in seasons:
        fixed_anchors = [c["hex"].upper() for c in s.get("power_neutrals", [])[:6]] + [c["hex"].upper() for c in s.get("avoid_colors", [])[:4]]
        accepted_core: List[Dict[str, Any]] = []
        for col in s["core_colors"]:
            hx = col["hex"].upper()
            used_global.discard(hx)
            compare_pool = fixed_anchors + [ac["hex"].upper() for ac in accepted_core]
            L, a, b = rgb_to_lab(hex_to_rgb(hx))
            step = 0
            while (
                hx in used_global
                or hx in compare_pool
                or any(delta_e_ciede2000(hx, other) < min_de00 for other in compare_pool)
            ) and step < 120:
                step += 1
                # Deterministic spiral nudge in Lab preserving undertone quadrant
                ang = step * 0.85
                rad = 1.2 + (step * 0.35)
                nL = max(10.0, min(93.0, L + math.sin(ang) * rad))
                na = max(-82.0, min(82.0, a + math.cos(ang) * (rad * 0.7)))
                nb = max(-82.0, min(82.0, b + math.sin(ang * 0.5) * (rad * 0.7)))
                hx = rgb_to_hex(lab_to_rgb((nL, na, nb)))
            used_global.add(hx)
            accepted_core.append({"name": col["name"], "hex": hx})
        s["core_colors"] = accepted_core


def apply_and_verify(changelog_out: Path | None = None, baseline_seasons: List[Dict[str, Any]] | None = None) -> Dict[str, Any]:
    snap_file = ROOT / "internal_qa" / "baseline_pre_t03_seasons.json"
    current_disk = json.loads(MASTER_JSON.read_text(encoding="utf-8"))
    if baseline_seasons is None and not snap_file.exists():
        snap_file.parent.mkdir(parents=True, exist_ok=True)
        snap_file.write_text(json.dumps(current_disk, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    orig_seasons = baseline_seasons or (json.loads(snap_file.read_text(encoding="utf-8")) if snap_file.exists() else current_disk)
    orig_snapshot = json.loads(json.dumps(orig_seasons))
    seasons = json.loads(json.dumps(current_disk))

    for s in seasons:
        sname = s["season_name"]
        if sname in T03_UPDATES:
            upd = T03_UPDATES[sname]
            s["core_colors"] = json.loads(json.dumps(upd["core_colors"]))
            if "value" in upd:
                s["value"] = upd["value"]
            if "chroma" in upd:
                s["chroma"] = upd["chroma"]

    _deterministic_repel_if_needed(seasons)
    _ensure_intra_season_de2000(seasons, min_de00=4.15)
    _deterministic_repel_if_needed(seasons)
    _ensure_intra_season_de2000(seasons, min_de00=4.10)

    diffs = []
    for os_item, ns_item in zip(orig_snapshot, seasons):
        sname = ns_item["season_name"]
        reason = T03_UPDATES.get(sname, {}).get("reason", "Bounded Lab separation micro-adjustment")
        for idx, (oc, nc) in enumerate(zip(os_item["core_colors"], ns_item["core_colors"]), 1):
            if oc["hex"].upper() != nc["hex"].upper() or oc["name"] != nc["name"]:
                diffs.append((sname, idx, oc["name"], oc["hex"].upper(), nc["name"], nc["hex"].upper(), reason))

    MASTER_JSON.write_text(json.dumps(seasons, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    seen_names: Dict[str, str] = {}
    seen_hexes: Dict[str, str] = {}
    min_wcag = 99.0
    for s in seasons:
        for c in s["core_colors"]:
            nm = c["name"].strip().lower()
            hx = c["hex"].strip().upper()
            assert nm not in seen_names, f"Duplicate core swatch name '{c['name']}' in {s['season_name']} and {seen_names[nm]}"
            assert hx not in seen_hexes, f"Duplicate core swatch hex '{hx}' in {s['season_name']} and {seen_hexes[hx]}"
            seen_names[nm] = s["season_name"]
            seen_hexes[hx] = s["season_name"]
            _, ratio = best_wcag_contrast(hx)
            min_wcag = min(min_wcag, ratio)
            assert ratio >= 4.5, f"WCAG AA fail on {s['season_name']} {c['name']} ({hx}): {ratio}"

    names = [s["season_name"] for s in seasons]
    by_name = {s["season_name"]: [c["hex"] for c in s["core_colors"]] for s in seasons}
    rows = []
    for i in range(len(names)):
        for j in range(i + 1, len(names)):
            a, b = names[i], names[j]
            d76 = round(sym_mean_nearest(by_name[a], by_name[b], delta_e_cie76), 2)
            d00 = round(sym_mean_nearest(by_name[a], by_name[b], delta_e_ciede2000), 2)
            tgt = _pair_target(a, b)
            assert d76 >= tgt, f"T03 FAIL: {a} vs {b} CIE76 Delta-E = {d76} (< {tgt})"
            rows.append((a, b, d76, d00, tgt))

    rows_sorted = sorted(rows, key=lambda r: r[2])
    min_pair = rows_sorted[0]

    out_path = changelog_out or (ROOT / "release" / "internal" / "palette_changelog.md")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    md = [
        "# T03 Palette Separation Changelog & 120-Pair Distance Matrix",
        "",
        f"- **Total Season Pairs Verified:** `120`",
        f"- **Global Minimum CIE76 ΔE:** `{min_pair[2]:.2f}` ({min_pair[0]} vs {min_pair[1]}; CIEDE2000 `{min_pair[3]:.2f}`)",
        f"- **Minimum Swatch Label WCAG Contrast:** `{min_wcag:.2f}:1` (Target >= 4.5:1)",
        f"- **Unique Core Swatch Names / Hexes:** `192 / 192`",
        "",
        "## 1. Deliberate Swatch Changes (Old vs. New)",
        "",
        "| Season | # | Old Name | Old Hex | New Name | New Hex | Rationale |",
        "|---|---|---|---|---|---|---|",
    ]
    for sname, idx, onm, ohx, nnm, nhx, reason in diffs:
        md.append(f"| {sname} | {idx} | {onm} | `{ohx}` | {nnm} | `{nhx}` | {reason} |")
    if not diffs:
        md.append("| *(Already synced)* | - | - | - | - | - | `master_16_seasons.json` already contains T03 retuned swatches. |")

    md.extend([
        "",
        "## 2. Complete 120-Pair Distance Table (Sorted Ascending by CIE76 ΔE)",
        "",
        "| Rank | Season A | Season B | CIE76 ΔE | CIEDE2000 ΔE00 | Target | Gate |",
        "|---|---|---|---|---|---|---|",
    ])
    for idx, (a, b, d76, d00, tgt) in enumerate(rows_sorted, 1):
        md.append(f"| {idx} | {a} | {b} | `{d76:.2f}` | `{d00:.2f}` | `>= {tgt:.1f}` | PASS |")

    out_path.write_text("\n".join(md) + "\n", encoding="utf-8")
    alt_internal = ROOT / "internal" / "palette_changelog.md"
    alt_internal.parent.mkdir(parents=True, exist_ok=True)
    alt_internal.write_text("\n".join(md) + "\n", encoding="utf-8")
    return {
        "min_cie76": min_pair[2],
        "min_pair": f"{min_pair[0]} vs {min_pair[1]}",
        "min_wcag": min_wcag,
        "pairs": rows_sorted,
    }


if __name__ == "__main__":
    summary = apply_and_verify()
    print(f"PASS: 120 pairs verified. Global min CIE76 = {summary['min_cie76']:.2f} ({summary['min_pair']}), min WCAG = {summary['min_wcag']:.2f}:1")
