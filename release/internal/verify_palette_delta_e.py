#!/usr/bin/env python3
"""Verify CIE76 Delta-E separation across the 4 retuned season pairs."""
import json, math, sys
from pathlib import Path


def hex_to_lab(h):
    h = h.strip().lstrip("#")
    rgb = [int(h[i:i+2], 16) / 255.0 for i in (0, 2, 4)]
    lin = [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in rgb]
    x = (lin[0] * 0.4124564 + lin[1] * 0.3575761 + lin[2] * 0.1804375) / 0.95047
    y = (lin[0] * 0.2126729 + lin[1] * 0.7151522 + lin[2] * 0.0721750) / 1.00000
    z = (lin[0] * 0.0193339 + lin[1] * 0.1191920 + lin[2] * 0.9503041) / 1.08883
    f = [t ** (1.0 / 3.0) if t > 0.008856 else (7.787 * t) + (16.0 / 116.0) for t in (x, y, z)]
    return (116.0 * f[1] - 16.0, 500.0 * (f[0] - f[1]), 200.0 * (f[1] - f[2]))


def de(h1, h2):
    l1, a1, b1 = hex_to_lab(h1)
    l2, a2, b2 = hex_to_lab(h2)
    return math.sqrt((l1 - l2) ** 2 + (a1 - a2) ** 2 + (b1 - b2) ** 2)


def mean_nearest(pa, pb):
    dab = [min(de(a, b) for b in pb) for a in pa]
    dba = [min(de(b, a) for a in pa) for b in pb]
    return (sum(dab) / len(dab) + sum(dba) / len(dba)) / 2.0


def main():
    root = Path(__file__).resolve().parent.parent
    raw = json.loads((root / "master_16_seasons.json").read_text(encoding="utf-8"))
    seasons = raw["seasons"] if isinstance(raw, dict) and "seasons" in raw else raw
    by_name = {s["season_name"]: [c["hex"] for c in s["core_colors"]] for s in seasons}
    pairs = [
        ("True Spring", "Warm Spring"),
        ("True Summer", "Cool Summer"),
        ("True Autumn", "Warm Autumn"),
        ("True Winter", "Cool Winter"),
    ]
    failed = False
    for a, b in pairs:
        score = mean_nearest(by_name[a], by_name[b])
        status = "PASS" if score >= 15.0 else "FAIL"
        print(f"{status}: {a} vs {b} -> mean nearest CIE76 Delta-E = {score:.2f} (threshold >= 15.0)")
        if score < 15.0:
            failed = True
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
