#!/usr/bin/env python3
"""
Stage A (A1, A2 & B3): Colour-Name Vocabulary, Hue-vs-Name Validator,
Deterministic Name Generator, and 12-Season Crosswalk Display Helper.

Used as the single source of truth by:
  - tools/audit_names.py (T00 before/after audit)
  - tools/build_deep_palettes.py (A1 original check, A2 naming, A3 neutral naming, D1 review pack)
  - tools/apply_review.py (D1 human review import validation)
  - package_release.py (A5 release gates)
  - tests/test_palette_names.py (A1/A2 calibration fixtures & 640-swatch invariants)
"""
from __future__ import annotations

import colorsys
import math
import re
from dataclasses import dataclass
from typing import Dict, List, Optional, Sequence, Set, Tuple

from color_science import hex_to_lab, hex_to_rgb

# ---------------------------------------------------------------------------
# A1. Non-overlapping HSL hue families (arc_start_deg, arc_end_deg) and nouns
# ---------------------------------------------------------------------------
# Each family is a single contiguous arc on [0, 360). For 'red' (352-360 and 0-10),
# arc_start=352.0, arc_end=10.0 wraps across 0 deg.
HUE_FAMILY_SPECS: List[Tuple[str, float, float, List[str], List[str]]] = [
    ("red", 352.0, 10.0, ["Ruby", "Cherry", "Scarlet", "Cardinal", "Poppy", "Garnet", "Cranberry", "Crimson"], ["red", "blue-red"]),
    ("coral", 10.0, 25.0, ["Coral", "Vermilion", "Tomato", "Salmon", "Persimmon", "Flame", "Terracotta"], []),
    ("orange", 25.0, 42.0, ["Tangerine", "Pumpkin", "Apricot", "Amber", "Copper", "Rust", "Cinnamon"], ["orange"]),
    ("gold", 42.0, 64.0, ["Honey", "Butterscotch", "Saffron", "Buttercup", "Daffodil", "Lemon", "Goldenrod", "Straw"], ["yellow", "gold"]),
    ("lime", 64.0, 95.0, ["Chartreuse", "Pear", "Citron", "Olive", "Moss", "Matcha"], ["olive"]),
    ("green", 95.0, 150.0, ["Leaf", "Emerald", "Forest", "Pine", "Fern", "Mint", "Sage", "Basil", "Juniper"], ["green"]),
    ("teal", 150.0, 180.0, ["Jade", "Teal", "Lagoon", "Peacock", "Verdigris", "Spruce", "Seafoam"], ["teal"]),
    ("cyan", 180.0, 200.0, ["Aqua", "Turquoise", "Cyan", "Capri", "Pool"], ["turquoise"]),
    ("azure", 200.0, 218.0, ["Sky", "Azure", "Cerulean", "Cornflower", "Denim", "Ocean"], []),
    ("blue", 218.0, 245.0, ["Cobalt", "Sapphire", "Ultramarine", "Navy", "Lapis"], ["blue", "navy"]),
    ("indigo", 245.0, 265.0, ["Indigo", "Periwinkle", "Iris", "Twilight"], []),
    ("violet", 265.0, 295.0, ["Violet", "Amethyst", "Grape", "Lilac", "Lavender", "Heather"], ["purple"]),
    ("magenta", 295.0, 325.0, ["Magenta", "Fuchsia", "Orchid", "Plum", "Berry", "Raspberry", "Mulberry"], []),
    ("pink", 325.0, 352.0, ["Rose", "Pink", "Blush", "Cerise", "Flamingo", "Carnation", "Peony", "Begonia"], ["pink"]),
]

FAMILY_ARCS: Dict[str, Tuple[float, float]] = {
    fam: (start, end) for fam, start, end, _, _ in HUE_FAMILY_SPECS
}

FAMILY_NOUNS: Dict[str, List[str]] = {
    fam: list(nouns) for fam, _, _, nouns, _ in HUE_FAMILY_SPECS
}

CHROMATIC_TOKEN_TO_FAMILY: Dict[str, str] = {}
for _fam, _, _, _nouns, _plain in HUE_FAMILY_SPECS:
    for _tok in list(_nouns) + list(_plain):
        CHROMATIC_TOKEN_TO_FAMILY[_tok.lower()] = _fam

# Free non-colour modifier words (never validated)
FREE_MODIFIER_WORDS: Set[str] = {
    w.lower()
    for w in [
        "Sunlit", "Fresh", "Clear", "Misty", "Soft", "Dusty", "Burnished", "Harvest",
        "Smoky", "Spiced", "Crisp", "Icy", "Glacial", "Jewel", "Pale", "Light",
        "Deep", "Dark", "Vivid", "Muted", "Silk", "Velvet", "Frost", "Mist", "Glow", "Wash",
    ]
}

# Neutral and brown tokens (A1)
ACHROMATIC_NOUNS_PROPER: List[str] = [
    "White", "Ivory", "Cream", "Pearl", "Ash", "Silver", "Platinum",
    "Pewter", "Slate", "Charcoal", "Graphite", "Black", "Ink", "Dove", "Mist-Grey",
]
ACHROMATIC_TOKENS: Set[str] = {w.lower() for w in ACHROMATIC_NOUNS_PROPER}

BROWN_NOUNS_PROPER: List[str] = [
    "Camel", "Caramel", "Mocha", "Cocoa", "Chestnut", "Walnut", "Espresso",
    "Chocolate", "Taupe", "Sand", "Stone", "Oatmeal", "Almond", "Bronze",
]
BROWN_TOKENS: Set[str] = {w.lower() for w in BROWN_NOUNS_PROPER}

ALL_COLOUR_TOKENS: Set[str] = set(CHROMATIC_TOKEN_TO_FAMILY.keys()) | ACHROMATIC_TOKENS | BROWN_TOKENS
COMPOUND_HYPHEN_TOKENS: Set[str] = {"mist-grey", "blue-red"}

# A2 Season flavour words by season family
SEASON_FLAVOUR_WORDS: Dict[str, List[str]] = {
    "Spring": ["Sunlit", "Fresh", "Clear"],
    "Summer": ["Misty", "Soft", "Dusty"],
    "Autumn": ["Burnished", "Harvest", "Smoky", "Spiced"],
    "Winter": ["Crisp", "Icy", "Glacial", "Jewel"],
}

# A1 explicit free finish words (used only as deterministic Stage-2 collision reserve if all Stage-1 A2 forms collide)
FREE_FINISH_WORDS: List[str] = ["Silk", "Velvet", "Frost", "Mist", "Glow", "Wash"]

# Mandatory A1 Calibration Fixtures
CALIBRATION_FAIL_FIXTURES: List[Tuple[str, str]] = [
    ("Turquoise Reef", "#FF585D"),
    ("Royal Fuchsia", "#369365"),
    ("Coral Hibiscus", "#00B3CF"),
    ("Dragonfruit Pink", "#48BC1E"),
    ("Fjord Blue", "#E3A0B7"),
    ("Burnished Gold", "#006E72"),
    ("Harvest Teal", "#9B9C36"),
]

CALIBRATION_PASS_FIXTURES: List[Tuple[str, str]] = [
    ("Fresh Coral", "#FF6F61"),
    ("Clear Aqua", "#2EC4B6"),
    ("Bright Buttercup", "#FFD13B"),
    ("Spring Leaf", "#6ECB63"),
    ("Pure Blue-Red", "#D90429"),
    ("Electric Fuchsia", "#F20089"),
    ("Primary Electric Cobalt", "#0047AB"),
    ("Optic White", "#FFFFFF"),
    ("Jet Black", "#000000"),
]


@dataclass(frozen=True)
class ColorMetrics:
    hex: str
    rgb: Tuple[int, int, int]
    hsl_h_deg: float
    hsl_s: float
    hsl_l: float
    lab_L: float
    lab_a: float
    lab_b: float
    lab_C: float
    hue_family: str


@dataclass(frozen=True)
class ValidationResult:
    passed: bool
    matched_tokens: Tuple[str, ...]
    reasons: Tuple[str, ...]
    metrics: ColorMetrics


def hex_to_hsl_deg(hex_str: str) -> Tuple[float, float, float]:
    """Return (hue_degrees [0, 360), saturation [0, 1], lightness [0, 1]) via colorsys.rgb_to_hls."""
    r, g, b = hex_to_rgb(hex_str)
    h, l_val, s_val = colorsys.rgb_to_hls(r / 255.0, g / 255.0, b / 255.0)
    h_deg = (h * 360.0) % 360.0
    return h_deg, s_val, l_val


def _in_arc_mod360(deg: float, start_deg: float, end_deg: float, eps: float = 1e-9) -> bool:
    h = deg % 360.0
    if start_deg <= end_deg:
        return (start_deg - eps) <= h <= (end_deg + eps)
    return h >= (start_deg - eps) or h <= (end_deg + eps)


def hue_to_family(h_deg: float) -> str:
    """Map an HSL hue in [0, 360) to its unique non-overlapping A1 hue family."""
    h = h_deg % 360.0
    for fam, start, end, _, _ in HUE_FAMILY_SPECS:
        if start <= end:
            if start <= h < end:
                return fam
        else:
            if h >= start or h < end:
                return fam
    return "red"


def hue_in_extended_family(h_deg: float, family: str, tolerance_deg: float = 15.0) -> bool:
    start, end = FAMILY_ARCS[family]
    ext_start = (start - tolerance_deg) % 360.0
    ext_end = (end + tolerance_deg) % 360.0
    return _in_arc_mod360(h_deg, ext_start, ext_end)


def compute_color_metrics(hex_str: str) -> ColorMetrics:
    rgb = hex_to_rgb(hex_str)
    h_deg, hsl_s, hsl_l = hex_to_hsl_deg(hex_str)
    L, a, b = hex_to_lab(hex_str)
    C = math.hypot(a, b)
    if hsl_s < 0.12 and C <= 30.0:
        fam = "achromatic"
    else:
        fam = hue_to_family(h_deg)
    return ColorMetrics(
        hex=hex_str.strip().upper(),
        rgb=rgb,
        hsl_h_deg=h_deg,
        hsl_s=hsl_s,
        hsl_l=hsl_l,
        lab_L=L,
        lab_a=a,
        lab_b=b,
        lab_C=C,
        hue_family=fam,
    )


def tokenise_color_name(name: str) -> List[str]:
    """
    Lowercase and split on spaces and hyphens, preserving exact compound table tokens
    ('mist-grey', 'blue-red') before splitting other hyphenated words.
    """
    cleaned = re.sub(r"[^a-z0-9\s\-]", " ", name.lower())
    out: List[str] = []
    for chunk in cleaned.split():
        w = chunk.strip("-")
        if not w:
            continue
        if w in COMPOUND_HYPHEN_TOKENS:
            out.append(w)
        else:
            for part in w.split("-"):
                if part:
                    out.append(part)
    return out


def validate_color_name(name: str, hex_str: str) -> ValidationResult:
    """
    Validate a (name, hex) pair against the exact A1 rules:
      - Chromatic tokens: hue within family range +- 15 deg (exempt if HSL s < 0.12 or L* > 96 or L* < 8).
      - Achromatic tokens: require C* <= 30.
      - Brown tokens: require HSL hue in [8, 50] and L* <= 75 and C* <= 60.
      - Multi-token names pass only if every matched token passes.
    """
    m = compute_color_metrics(hex_str)
    tokens = tokenise_color_name(name)
    matched: List[str] = []
    reasons: List[str] = []

    chromatic_exempt = (m.hsl_s < 0.12) or (m.lab_L > 96.0) or (m.lab_L < 8.0)

    for tok in tokens:
        if tok in CHROMATIC_TOKEN_TO_FAMILY:
            matched.append(tok)
            if not chromatic_exempt:
                fam = CHROMATIC_TOKEN_TO_FAMILY[tok]
                if not hue_in_extended_family(m.hsl_h_deg, fam, tolerance_deg=15.0):
                    start, end = FAMILY_ARCS[fam]
                    reasons.append(
                        f"token '{tok}' expects {fam} ({start:.0f}-{end:.0f}+-15 deg), got HSL hue {m.hsl_h_deg:.1f} deg"
                    )
        elif tok in ACHROMATIC_TOKENS:
            matched.append(tok)
            if m.lab_C > 30.0:
                reasons.append(f"achromatic token '{tok}' requires C* <= 30, got C*={m.lab_C:.1f}")
        elif tok in BROWN_TOKENS:
            matched.append(tok)
            if not (8.0 <= m.hsl_h_deg <= 50.0 and m.lab_L <= 75.0 and m.lab_C <= 60.0):
                reasons.append(
                    f"brown token '{tok}' requires HSL hue 8-50, L*<=75, C*<=60; "
                    f"got hue={m.hsl_h_deg:.1f}, L*={m.lab_L:.1f}, C*={m.lab_C:.1f}"
                )

    return ValidationResult(
        passed=(len(reasons) == 0),
        matched_tokens=tuple(matched),
        reasons=tuple(reasons),
        metrics=m,
    )


# ---------------------------------------------------------------------------
# A2. Deterministic Colour-Name Generator
# ---------------------------------------------------------------------------
def _lightness_chroma_words(lab_L: float, lab_C: float) -> List[str]:
    if lab_L >= 85.0:
        l_word: Optional[str] = "Pale"
    elif lab_L >= 70.0:
        l_word = "Light"
    elif lab_L >= 45.0:
        l_word = None
    elif lab_L >= 28.0:
        l_word = "Deep"
    else:
        l_word = "Dark"

    if lab_C < 28.0:
        c_word: Optional[str] = "Muted"
    elif lab_C >= 70.0:
        c_word = "Vivid"
    else:
        c_word = None

    words: List[str] = []
    if l_word:
        words.append(l_word)
    if c_word:
        words.append(c_word)
    if l_word and c_word:
        words.append(f"{l_word} {c_word}")
    return words


def _select_nouns_for_target(metrics: ColorMetrics, is_neutral: bool) -> List[str]:
    if is_neutral:
        nouns: List[str] = []
        if 8.0 <= metrics.hsl_h_deg <= 50.0 and 18.0 <= metrics.lab_L <= 75.0 and metrics.lab_C <= 60.0 and metrics.hsl_s >= 0.12:
            nouns.extend(BROWN_NOUNS_PROPER)
        if metrics.lab_C <= 30.0:
            # Lightness-coherent ordering of A1's achromatic nouns so dark neutrals never pick 'White' and light neutrals never pick 'Black'
            if metrics.lab_L >= 78.0:
                achrom = ["Ivory", "Cream", "Pearl", "White", "Silver", "Platinum", "Dove", "Mist-Grey"]
            elif metrics.lab_L >= 35.0:
                achrom = ["Ash", "Silver", "Platinum", "Pewter", "Slate", "Dove", "Mist-Grey", "Graphite"]
            else:
                achrom = ["Slate", "Charcoal", "Graphite", "Black", "Ink", "Pewter", "Ash"]
            for w in achrom:
                if w not in nouns:
                    nouns.append(w)
        # Fallback for untouched warm/light original power_neutrals[:6] (e.g. #DCB986 L*=77.1, C*=31.1, hue=35.6)
        # where C* > 30 forbids A1 achromatic tokens and L* > 75 (or hue outside 8-50) forbids A1 brown tokens:
        if not nouns:
            fam = hue_to_family(metrics.hsl_h_deg)
            nouns.extend(FAMILY_NOUNS[fam])
        return nouns

    if metrics.rgb[0] == metrics.rgb[1] == metrics.rgb[2]:
        if metrics.lab_L >= 78.0:
            return ["White", "Ivory", "Pearl", "Silver", "Platinum"]
        if metrics.lab_L >= 35.0:
            return ["Silver", "Pewter", "Slate", "Ash", "Dove"]
        return ["Charcoal", "Graphite", "Black", "Ink", "Slate"]

    fam = hue_to_family(metrics.hsl_h_deg)
    return list(FAMILY_NOUNS[fam])


def generate_deterministic_name(
    hex_str: str,
    season_family: str,
    season_index: int,
    used_names_lower: Set[str],
    is_neutral: bool = False,
    max_len: int = 28,
) -> str:
    """
    Deterministic A2 name generator:
      1. Family from HSL hue table (chromatic) or neutral/brown tokens (neutrals).
      2. Lightness word from L*, chroma word from C*.
      3. Season flavour word by season family (Spring / Summer / Autumn / Winter).
      4. Noun index = (r + g + b + season_index) mod len(nouns).
      5. Candidate order per noun:
         flavour + noun -> lightness/chroma word + noun -> flavour + lightness/chroma word + noun,
         then advance to the next noun and repeat.
      6. Only if all Stage-1 combinations across every noun in the family are already globally taken,
         deterministic Stage-2 reserve appends A1's free finish words (Silk, Velvet, Frost, Mist, Glow, Wash).
    Picks the first candidate <= 28 chars, globally unique (case-insensitive), and passing A1.
    Never appends numbers or random suffixes; raises RuntimeError if exhausted.
    """
    m = compute_color_metrics(hex_str)
    nouns = _select_nouns_for_target(m, is_neutral=is_neutral)
    if not nouns:
        raise RuntimeError(f"A2 generator found empty noun list for {hex_str} (neutral={is_neutral})")

    flavours = SEASON_FLAVOUR_WORDS[season_family]
    lc_words = _lightness_chroma_words(m.lab_L, m.lab_C)
    r, g, b = m.rgb
    start_idx = (r + g + b + int(season_index)) % len(nouns)

    for offset in range(len(nouns)):
        noun = nouns[(start_idx + offset) % len(nouns)]
        candidates: List[str] = []
        # 1) flavour + noun
        for flav in flavours:
            candidates.append(f"{flav} {noun}")
        # 2) lightness/chroma word + noun
        for lc in lc_words:
            candidates.append(f"{lc} {noun}")
        # 3) flavour + lightness/chroma word + noun
        for flav in flavours:
            for lc in lc_words:
                candidates.append(f"{flav} {lc} {noun}")

        for cand in candidates:
            if len(cand) > max_len:
                continue
            low = cand.lower()
            if low in used_names_lower:
                continue
            if not validate_color_name(cand, hex_str).passed:
                continue
            used_names_lower.add(low)
            return cand

    # Stage-2 deterministic collision reserve using A1's explicit free finish words
    for offset in range(len(nouns)):
        noun = nouns[(start_idx + offset) % len(nouns)]
        reserve: List[str] = []
        for fin in FREE_FINISH_WORDS:
            for flav in flavours:
                reserve.append(f"{flav} {noun} {fin}")
            for lc in lc_words:
                reserve.append(f"{lc} {noun} {fin}")
        for cand in reserve:
            if len(cand) > max_len:
                continue
            low = cand.lower()
            if low in used_names_lower:
                continue
            if not validate_color_name(cand, hex_str).passed:
                continue
            used_names_lower.add(low)
            return cand

    raise RuntimeError(
        f"A2 name generator exhausted all candidates for {hex_str} "
        f"(family={season_family}, season_index={season_index}, neutral={is_neutral}, L*={m.lab_L:.1f}, C*={m.lab_C:.1f}, hue={m.hsl_h_deg:.1f})"
    )


# ---------------------------------------------------------------------------
# B3. 12-Season Crosswalk Heading Helper (H1 fix)
# ---------------------------------------------------------------------------
def crosswalk_distinct_label(season_name: str, crosswalk_12: str) -> str:
    """
    Return crosswalk_12 only if it meaningfully differs from season_name.
    Example:
      - ('Cool Summer', 'True Summer / Cool Summer') -> 'True Summer / Cool Summer'
      - ('True Winter', 'True Winter (12-Season Core)') -> ''
      - ('Light Spring', 'Light Spring') -> ''
    """
    cleaned = re.sub(r"\s*\(12-Season Core\)\s*$", "", (crosswalk_12 or "").strip(), flags=re.IGNORECASE).strip()
    if not cleaned or cleaned.lower() == season_name.strip().lower():
        return ""
    return cleaned
