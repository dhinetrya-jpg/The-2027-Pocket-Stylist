#!/usr/bin/env python3
"""
Shared Colour Science Library (Python side — exact twin of dist/deploy_web/js/color_science.js).
Implements exact IEC 61966-2-1 sRGB <-> linear RGB <-> CIE XYZ (D65, 2°) <-> CIE 1976 L*a*b* <-> LCh,
CIE76 Delta-E, WCAG 2.1 relative luminance & contrast, and the exact Sharma, Wu & Dalal (2005)
CIEDE2000 colour-difference formula + all 34 published Table 1 reference test pairs.
"""
from __future__ import annotations

import math
from typing import Dict, List, Sequence, Tuple

# Exact CIE standard constants (216/24389 and 24389/27) and D65 2-degree white point
CIE_EPSILON = 216.0 / 24389.0       # 0.008856451679035631
CIE_KAPPA = 24389.0 / 27.0          # 903.2962962962963
D65_XN = 0.95047
D65_YN = 1.00000
D65_ZN = 1.08883


def hex_to_rgb(hex_str: str) -> Tuple[int, int, int]:
    h = hex_str.strip().lstrip("#")
    if len(h) != 6:
        raise ValueError(f"Invalid 6-digit hex color: {hex_str!r}")
    return int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)


def rgb_to_hex(rgb: Sequence[float]) -> str:
    r, g, b = (max(0, min(255, int(round(c)))) for c in rgb[:3])
    return f"#{r:02X}{g:02X}{b:02X}"


def srgb_channel_to_linear(c8: float) -> float:
    v = max(0.0, min(255.0, float(c8))) / 255.0
    return v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4


def linear_channel_to_srgb(lin: float) -> int:
    u = max(0.0, min(1.0, float(lin)))
    v = 12.92 * u if u <= 0.0031308 else 1.055 * (u ** (1.0 / 2.4)) - 0.055
    return max(0, min(255, int(round(v * 255.0))))


def srgb_to_linear_rgb(rgb: Sequence[float]) -> Tuple[float, float, float]:
    return (
        srgb_channel_to_linear(rgb[0]),
        srgb_channel_to_linear(rgb[1]),
        srgb_channel_to_linear(rgb[2]),
    )


def linear_rgb_to_srgb(lin_rgb: Sequence[float]) -> Tuple[int, int, int]:
    return (
        linear_channel_to_srgb(lin_rgb[0]),
        linear_channel_to_srgb(lin_rgb[1]),
        linear_channel_to_srgb(lin_rgb[2]),
    )


def linear_rgb_to_xyz(lin_rgb: Sequence[float]) -> Tuple[float, float, float]:
    r, g, b = lin_rgb[0], lin_rgb[1], lin_rgb[2]
    x = r * 0.4124564 + g * 0.3575761 + b * 0.1804375
    y = r * 0.2126729 + g * 0.7151522 + b * 0.0721750
    z = r * 0.0193339 + g * 0.1191920 + b * 0.9503041
    return x, y, z


def xyz_to_linear_rgb(xyz: Sequence[float]) -> Tuple[float, float, float]:
    x, y, z = xyz[0], xyz[1], xyz[2]
    r = x * 3.2404542 + y * -1.5371385 + z * -0.4985314
    g = x * -0.9692660 + y * 1.8760108 + z * 0.0415560
    b = x * 0.0556434 + y * -0.2040259 + z * 1.0572252
    return r, g, b


def xyz_to_lab(xyz: Sequence[float]) -> Tuple[float, float, float]:
    xr = xyz[0] / D65_XN
    yr = xyz[1] / D65_YN
    zr = xyz[2] / D65_ZN

    def f(t: float) -> float:
        return t ** (1.0 / 3.0) if t > CIE_EPSILON else (CIE_KAPPA * t + 16.0) / 116.0

    fx, fy, fz = f(xr), f(yr), f(zr)
    L = 116.0 * fy - 16.0
    a = 500.0 * (fx - fy)
    b = 200.0 * (fy - fz)
    return L, a, b


def lab_to_xyz(lab: Sequence[float]) -> Tuple[float, float, float]:
    L, a, b = lab[0], lab[1], lab[2]
    fy = (L + 16.0) / 116.0
    fx = a / 500.0 + fy
    fz = fy - b / 200.0

    xr = fx**3 if fx**3 > CIE_EPSILON else (116.0 * fx - 16.0) / CIE_KAPPA
    yr = ((L + 16.0) / 116.0) ** 3 if L > CIE_KAPPA * CIE_EPSILON else L / CIE_KAPPA
    zr = fz**3 if fz**3 > CIE_EPSILON else (116.0 * fz - 16.0) / CIE_KAPPA
    return xr * D65_XN, yr * D65_YN, zr * D65_ZN


def rgb_to_lab(rgb: Sequence[float]) -> Tuple[float, float, float]:
    return xyz_to_lab(linear_rgb_to_xyz(srgb_to_linear_rgb(rgb)))


def lab_to_rgb(lab: Sequence[float]) -> Tuple[int, int, int]:
    return linear_rgb_to_srgb(xyz_to_linear_rgb(lab_to_xyz(lab)))


def hex_to_lab(hex_str: str) -> Tuple[float, float, float]:
    return rgb_to_lab(hex_to_rgb(hex_str))


def lab_to_hex(lab: Sequence[float]) -> str:
    return rgb_to_hex(lab_to_rgb(lab))


def lab_to_lch(lab: Sequence[float]) -> Tuple[float, float, float]:
    L, a, b = lab[0], lab[1], lab[2]
    C = math.hypot(a, b)
    h = 0.0 if C < 1e-9 else (math.degrees(math.atan2(b, a)) % 360.0)
    return L, C, h


def lch_to_lab(lch: Sequence[float]) -> Tuple[float, float, float]:
    L, C, h = lch[0], lch[1], lch[2]
    hr = math.radians(h)
    return L, C * math.cos(hr), C * math.sin(hr)


def delta_e_cie76_lab(lab1: Sequence[float], lab2: Sequence[float]) -> float:
    return math.sqrt((lab1[0] - lab2[0]) ** 2 + (lab1[1] - lab2[1]) ** 2 + (lab1[2] - lab2[2]) ** 2)


def delta_e_cie76(hex1: str, hex2: str) -> float:
    return delta_e_cie76_lab(hex_to_lab(hex1), hex_to_lab(hex2))


def ciede2000_lab(
    lab1: Sequence[float],
    lab2: Sequence[float],
    kL: float = 1.0,
    kC: float = 1.0,
    kH: float = 1.0,
) -> float:
    """
    Exact Sharma, Wu & Dalal (2005) CIEDE2000 implementation.
    Matches all 34 supplementary test dataset pairs to 4 decimal places.
    """
    L1, a1, b1 = float(lab1[0]), float(lab1[1]), float(lab1[2])
    L2, a2, b2 = float(lab2[0]), float(lab2[1]), float(lab2[2])

    C1 = math.hypot(a1, b1)
    C2 = math.hypot(a2, b2)
    C_bar = (C1 + C2) / 2.0

    c_bar7 = C_bar**7
    p25_7 = 6103515625.0  # 25^7
    G = 0.5 * (1.0 - math.sqrt(c_bar7 / (c_bar7 + p25_7)))

    a1p = (1.0 + G) * a1
    a2p = (1.0 + G) * a2
    C1p = math.hypot(a1p, b1)
    C2p = math.hypot(a2p, b2)

    h1p = 0.0 if (a1p == 0.0 and b1 == 0.0) else (math.degrees(math.atan2(b1, a1p)) % 360.0)
    h2p = 0.0 if (a2p == 0.0 and b2 == 0.0) else (math.degrees(math.atan2(b2, a2p)) % 360.0)

    dLp = L2 - L1
    dCp = C2p - C1p

    if C1p * C2p == 0.0:
        dhp = 0.0
    else:
        diff = h2p - h1p
        if abs(diff) <= 180.0:
            dhp = diff
        elif diff > 180.0:
            dhp = diff - 360.0
        else:
            dhp = diff + 360.0

    dHp = 2.0 * math.sqrt(C1p * C2p) * math.sin(math.radians(dhp / 2.0))

    Lp_bar = (L1 + L2) / 2.0
    Cp_bar = (C1p + C2p) / 2.0

    if C1p * C2p == 0.0:
        hp_bar = h1p + h2p
    else:
        adiff = abs(h1p - h2p)
        hsum = h1p + h2p
        if adiff <= 180.0:
            hp_bar = hsum / 2.0
        elif hsum < 360.0:
            hp_bar = (hsum + 360.0) / 2.0
        else:
            hp_bar = (hsum - 360.0) / 2.0

    T = (
        1.0
        - 0.17 * math.cos(math.radians(hp_bar - 30.0))
        + 0.24 * math.cos(math.radians(2.0 * hp_bar))
        + 0.32 * math.cos(math.radians(3.0 * hp_bar + 6.0))
        - 0.20 * math.cos(math.radians(4.0 * hp_bar - 63.0))
    )

    d_theta = 30.0 * math.exp(-(((hp_bar - 275.0) / 25.0) ** 2))
    cp_bar7 = Cp_bar**7
    RC = 2.0 * math.sqrt(cp_bar7 / (cp_bar7 + p25_7))
    lm50_sq = (Lp_bar - 50.0) ** 2
    SL = 1.0 + (0.015 * lm50_sq) / math.sqrt(20.0 + lm50_sq)
    SC = 1.0 + 0.045 * Cp_bar
    SH = 1.0 + 0.015 * Cp_bar * T
    RT = -math.sin(math.radians(2.0 * d_theta)) * RC

    tL = dLp / (kL * SL)
    tC = dCp / (kC * SC)
    tH = dHp / (kH * SH)
    return math.sqrt(tL * tL + tC * tC + tH * tH + RT * tC * tH)


def delta_e_ciede2000(hex1: str, hex2: str) -> float:
    return ciede2000_lab(hex_to_lab(hex1), hex_to_lab(hex2))


def relative_luminance(hex_str: str) -> float:
    r, g, b = srgb_to_linear_rgb(hex_to_rgb(hex_str))
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def wcag_contrast_ratio(hex1: str, hex2: str) -> float:
    l1, l2 = relative_luminance(hex1), relative_luminance(hex2)
    hi, lo = max(l1, l2), min(l1, l2)
    return (hi + 0.05) / (lo + 0.05)


def best_label_color(bg_hex: str) -> Tuple[str, float]:
    c_black = wcag_contrast_ratio(bg_hex, "#000000")
    c_white = wcag_contrast_ratio(bg_hex, "#FFFFFF")
    if c_black >= c_white:
        return "#000000", round(c_black, 2)
    return "#FFFFFF", round(c_white, 2)


# Published Sharma, Wu & Dalal (2005) Table 1 CIEDE2000 34-Pair Reference Dataset
# Format: (L1, a1, b1, L2, a2, b2, expected_dE00)
SHARMA_WU_DALAL_2005_DATASET: List[Tuple[float, float, float, float, float, float, float]] = [
    (50.0000, 2.6772, -79.7751, 50.0000, 0.0000, -82.7485, 2.0425),
    (50.0000, 3.1571, -77.2803, 50.0000, 0.0000, -82.7485, 2.8615),
    (50.0000, 2.8361, -74.0200, 50.0000, 0.0000, -82.7485, 3.4412),
    (50.0000, -1.3802, -84.2814, 50.0000, 0.0000, -82.7485, 1.0000),
    (50.0000, -1.1848, -84.8006, 50.0000, 0.0000, -82.7485, 1.0000),
    (50.0000, -0.9009, -85.5211, 50.0000, 0.0000, -82.7485, 1.0000),
    (50.0000, 0.0000, 0.0000, 50.0000, -1.0000, 2.0000, 2.3669),
    (50.0000, -1.0000, 2.0000, 50.0000, 0.0000, 0.0000, 2.3669),
    (50.0000, 2.4900, -0.0010, 50.0000, -2.4900, 0.0009, 7.1792),
    (50.0000, 2.4900, -0.0010, 50.0000, -2.4900, 0.0010, 7.1792),
    (50.0000, 2.4900, -0.0010, 50.0000, -2.4900, 0.0011, 7.2195),
    (50.0000, 2.4900, -0.0010, 50.0000, -2.4900, 0.0012, 7.2195),
    (50.0000, -0.0010, 2.4900, 50.0000, 0.0009, -2.4900, 4.8045),
    (50.0000, -0.0010, 2.4900, 50.0000, 0.0010, -2.4900, 4.8045),
    (50.0000, -0.0010, 2.4900, 50.0000, 0.0011, -2.4900, 4.7461),
    (50.0000, 2.5000, 0.0000, 50.0000, 0.0000, -2.5000, 4.3065),
    (50.0000, 2.5000, 0.0000, 73.0000, 25.0000, -18.0000, 27.1492),
    (50.0000, 2.5000, 0.0000, 61.0000, -5.0000, 29.0000, 22.8977),
    (50.0000, 2.5000, 0.0000, 56.0000, -27.0000, -3.0000, 31.9030),
    (50.0000, 2.5000, 0.0000, 58.0000, 24.0000, 15.0000, 19.4535),
    (50.0000, 2.5000, 0.0000, 50.0000, 3.1736, 0.5854, 1.0000),
    (50.0000, 2.5000, 0.0000, 50.0000, 3.2972, 0.0000, 1.0000),
    (50.0000, 2.5000, 0.0000, 50.0000, 1.8634, 0.5757, 1.0000),
    (50.0000, 2.5000, 0.0000, 50.0000, 3.2592, 0.3350, 1.0000),
    (60.2574, -34.0099, 36.2677, 60.4626, -34.1751, 39.4387, 1.2644),
    (63.0109, -31.0961, -5.8663, 62.8187, -29.7946, -4.0864, 1.2630),
    (61.2901, 3.7196, -5.3901, 61.4292, 2.2480, -4.9620, 1.8731),
    (35.0831, -44.1164, 3.7933, 35.0232, -40.0716, 1.5901, 1.8645),
    (22.7233, 20.0904, -46.6940, 23.0331, 14.9730, -42.5619, 2.0373),
    (36.4612, 47.8580, 18.3852, 36.2715, 50.5065, 21.2231, 1.4146),
    (90.8027, -2.0831, 1.4410, 91.1528, -1.6435, 0.0447, 1.4441),
    (90.9257, -0.5406, -0.9208, 88.6381, -0.8985, -0.7239, 1.5381),
    (6.7747, -0.2908, -2.4247, 5.8714, -0.0985, -2.2286, 0.6377),
    (2.0776, 0.0795, -1.1350, 0.9033, -0.0636, -0.5514, 0.9082),
]


def classify_colour_match(
    sample_lab: Sequence[float],
    season_obj: Dict,
    thresholds: Dict[str, float],
) -> Dict:
    """
    Exact F3 Colour Match classifier (mirrored in JS):
    Compares sample_lab against all 36 non-caution colours and 4 caution colours of season_obj.
    """
    non_caution = (
        list(season_obj.get("core_colors", []))
        + list(season_obj.get("extended_core_colors", []))
        + list(season_obj.get("accent_colors", []))
        + list(season_obj.get("power_neutrals", []))
    )
    caution = list(season_obj.get("avoid_colors", []))

    best_nc = min(non_caution, key=lambda c: ciede2000_lab(sample_lab, hex_to_lab(c["hex"])))
    d_nc = ciede2000_lab(sample_lab, hex_to_lab(best_nc["hex"]))

    best_c = min(caution, key=lambda c: ciede2000_lab(sample_lab, hex_to_lab(c["hex"]))) if caution else None
    d_c = ciede2000_lab(sample_lab, hex_to_lab(best_c["hex"])) if best_c else 999.0

    caut_thr = float(thresholds.get("caution_de2000", 8.0))
    in_thr = float(thresholds.get("match_in_de2000", 6.0))
    close_thr = float(thresholds.get("match_close_de2000", 12.0))

    if best_c is not None and d_c <= caut_thr and d_c < d_nc:
        return {
            "classification": "Style with caution",
            "icon": "⚠",
            "nearest": best_c,
            "distance": round(d_c, 2),
            "advice": "Wear it away from your face (bottom, bag, shoes) or add a neckline buffer in a palette colour.",
        }
    if d_nc <= in_thr:
        return {
            "classification": "In your palette",
            "icon": "✓",
            "nearest": best_nc,
            "distance": round(d_nc, 2),
            "advice": "Strong match for tops, knitwear, scarves, and collars right near your face.",
        }
    if d_nc <= close_thr:
        return {
            "classification": "Close",
            "icon": "≈",
            "nearest": best_nc,
            "distance": round(d_nc, 2),
            "advice": "Wear it away from your face (bottom, bag, shoes) or add a neckline buffer in a palette colour.",
        }
    return {
        "classification": "Outside",
        "icon": "○",
        "nearest": best_nc,
        "distance": round(d_nc, 2),
        "advice": "Wear it away from your face (bottom, bag, shoes) or add a neckline buffer in a palette colour.",
    }
