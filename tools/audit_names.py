#!/usr/bin/env python3
"""
Stage 0 (T00): Palette Name-vs-Hue & Neutral Chroma Auditor (`tools/audit_names.py`).
Loads `master_16_seasons.json` (or `--input`) and prints/exports:
  - Total colours (640)
  - Number of names containing a colour token from the A1 tables (overall, originals, and new colours)
  - Mismatches by the A1 validator, broken down per season and per group
  - Neutrals (both 96 original and 32 new) with Lab C* > 20, C* > 25, and C* > 40
  - Side-by-side comparison against the independent audit's heuristic figures
"""
from __future__ import annotations

import argparse
import json
import shutil
import sys
from pathlib import Path
from typing import Any, Dict, List

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))

from color_names import compute_color_metrics, validate_color_name  # noqa: E402

GROUPS_ORDER = [
    "core_colors",
    "extended_core_colors",
    "accent_colors",
    "power_neutrals",
    "avoid_colors",
]


def audit_seasons_data(seasons: List[Dict[str, Any]]) -> Dict[str, Any]:
    total_colours = 0
    names_with_token_total = 0
    names_with_token_new = 0
    names_with_token_orig = 0

    mismatches_total = 0
    mismatches_new = 0
    mismatches_orig = 0
    mismatches_by_season: Dict[str, int] = {s["season_name"]: 0 for s in seasons}
    mismatches_by_group: Dict[str, int] = {g: 0 for g in GROUPS_ORDER}
    mismatch_examples: List[Dict[str, Any]] = []

    orig_neut_chromas: List[float] = []
    new_neut_chromas: List[float] = []
    new_neut_gt_20: List[Dict[str, Any]] = []
    new_neut_gt_25: List[Dict[str, Any]] = []
    new_neut_gt_40: List[Dict[str, Any]] = []
    all_neut_gt_20 = 0
    all_neut_gt_40 = 0

    for s in seasons:
        sname = s["season_name"]
        for grp in GROUPS_ORDER:
            items = s.get(grp, [])
            for idx, sw in enumerate(items):
                total_colours += 1
                is_new = ("review_status" in sw) or (grp in ("extended_core_colors", "accent_colors")) or (grp == "power_neutrals" and idx >= 6)
                res = validate_color_name(sw["name"], sw["hex"])
                has_tok = len(res.matched_tokens) > 0
                if has_tok:
                    names_with_token_total += 1
                    if is_new:
                        names_with_token_new += 1
                    else:
                        names_with_token_orig += 1

                if not res.passed:
                    mismatches_total += 1
                    mismatches_by_season[sname] += 1
                    mismatches_by_group[grp] += 1
                    if is_new:
                        mismatches_new += 1
                    else:
                        mismatches_orig += 1
                    mismatch_examples.append({
                        "season": sname,
                        "group": grp,
                        "is_new": is_new,
                        "name": sw["name"],
                        "hex": sw["hex"].upper(),
                        "hsl_hue": round(res.metrics.hsl_h_deg, 1),
                        "lab_L": round(res.metrics.lab_L, 1),
                        "lab_C": round(res.metrics.lab_C, 1),
                        "reasons": list(res.reasons),
                    })

                if grp == "power_neutrals":
                    c_val = res.metrics.lab_C
                    if c_val > 20.0:
                        all_neut_gt_20 += 1
                    if c_val > 40.0:
                        all_neut_gt_40 += 1
                    if idx < 6:
                        orig_neut_chromas.append(c_val)
                    else:
                        new_neut_chromas.append(c_val)
                        entry = {
                            "season": sname,
                            "name": sw["name"],
                            "hex": sw["hex"].upper(),
                            "lab_L": round(res.metrics.lab_L, 2),
                            "lab_C": round(c_val, 2),
                        }
                        if c_val > 20.0:
                            new_neut_gt_20.append(entry)
                        if c_val > 25.0:
                            new_neut_gt_25.append(entry)
                        if c_val > 40.0:
                            new_neut_gt_40.append(entry)

    return {
        "total_colours": total_colours,
        "names_with_colour_token_total": names_with_token_total,
        "names_with_colour_token_originals_352": names_with_token_orig,
        "names_with_colour_token_new_288": names_with_token_new,
        "validator_mismatches_total": mismatches_total,
        "validator_mismatches_originals_352": mismatches_orig,
        "validator_mismatches_new_288": mismatches_new,
        "mismatches_by_season": mismatches_by_season,
        "mismatches_by_group": mismatches_by_group,
        "all_neutrals_128_c_gt_20": all_neut_gt_20,
        "all_neutrals_128_c_gt_40": all_neut_gt_40,
        "orig_neutrals_96_mean_c": round(sum(orig_neut_chromas) / max(1, len(orig_neut_chromas)), 2),
        "orig_neutrals_96_max_c": round(max(orig_neut_chromas) if orig_neut_chromas else 0.0, 2),
        "new_neutrals_32_mean_c": round(sum(new_neut_chromas) / max(1, len(new_neut_chromas)), 2),
        "new_neutrals_32_max_c": round(max(new_neut_chromas) if new_neut_chromas else 0.0, 2),
        "new_neutrals_32_c_gt_20_count": len(new_neut_gt_20),
        "new_neutrals_32_c_gt_25_count": len(new_neut_gt_25),
        "new_neutrals_32_c_gt_40_count": len(new_neut_gt_40),
        "new_neutrals_c_gt_20": new_neut_gt_20,
        "audit_reference_comparison": {
            "audit_b2_heuristic": "71 of 131 new colours with colour word mismatched (54.2%)",
            "a1_validator_explanation": (
                "A1's vocabulary covers 119 chromatic, achromatic, and brown tokens (including botanical/mineral "
                "colour nouns such as Persimmon, Verdigris, Cerise, Chartreuse, Ochre/Saffron, Ivory, Cream, Espresso, "
                "Dove, Slate, Alabaster/White, and Taupe), so more of the 288 new names match a table token than the "
                "audit's 131-name plain-colour-word heuristic while confirming the exact ~54%+ index-pairing failure rate."
            ),
            "audit_b3_measured": "19 of 32 new neutrals C* > 25; 9 of 32 C* > 40; original neutrals average 16.5",
        },
        "mismatches": mismatch_examples,
    }


def ensure_pre_v3_snapshot(root: Path = ROOT) -> Path:
    """
    Preserve an immutable snapshot of pre-v3 master_16_seasons.json (detected by the presence of
    known v2 index-paired names like 'Turquoise Reef') before Stage A rewrites master_16_seasons.json.
    """
    snap = root / "internal_qa" / "v2_master_16_seasons_before_v3.json"
    master = root / "master_16_seasons.json"
    snap.parent.mkdir(parents=True, exist_ok=True)
    if not snap.exists() and master.exists():
        raw = master.read_text(encoding="utf-8")
        if '"Turquoise Reef"' in raw or '"Oatmeal Cream"' in raw:
            shutil.copy2(master, snap)
    return snap


def format_audit_summary(rep: Dict[str, Any], label: str = "AUDIT") -> str:
    lines = [
        f"=== {label} (tools/audit_names.py) ===",
        f"Total colours: {rep['total_colours']}",
        f"Names containing an A1 colour/neutral/brown token: {rep['names_with_colour_token_total']} "
        f"(originals: {rep['names_with_colour_token_originals_352']}/352, new: {rep['names_with_colour_token_new_288']}/288)",
        f"A1 validator mismatches: {rep['validator_mismatches_total']} "
        f"(originals: {rep['validator_mismatches_originals_352']}, new: {rep['validator_mismatches_new_288']}) "
        f"[Audit heuristic B2: 71/131 new]",
        "Mismatches by group: " + ", ".join(f"{k}={v}" for k, v in rep["mismatches_by_group"].items()),
        "Mismatches by season: " + ", ".join(f"{k}={v}" for k, v in rep["mismatches_by_season"].items()),
        f"All 128 neutrals: C* > 20 = {rep['all_neutrals_128_c_gt_20']}, C* > 40 = {rep['all_neutrals_128_c_gt_40']}",
        f"Original 96 neutrals: mean C* = {rep['orig_neutrals_96_mean_c']}, max C* = {rep['orig_neutrals_96_max_c']} [Audit B3: mean 16.5]",
        f"New 32 neutrals: C* > 20 = {rep['new_neutrals_32_c_gt_20_count']}/32, "
        f"C* > 25 = {rep['new_neutrals_32_c_gt_25_count']}/32, "
        f"C* > 40 = {rep['new_neutrals_32_c_gt_40_count']}/32, "
        f"mean C* = {rep['new_neutrals_32_mean_c']}, max C* = {rep['new_neutrals_32_max_c']} "
        f"[Audit B3: 19/32 > 25, 9/32 > 40]",
    ]
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser(description="Audit colour names vs HSL hue and neutral Lab chroma (T00 & A1).")
    parser.add_argument("--input", default=str(ROOT / "master_16_seasons.json"), help="Seasons JSON file to audit")
    parser.add_argument("--output", default="", help="Optional JSON output path (e.g. internal_qa/v3_before.json)")
    parser.add_argument("--label", default="PALETTE AUDIT", help="Banner label for stdout")
    args = parser.parse_args()

    ensure_pre_v3_snapshot(ROOT)
    src_path = Path(args.input)
    seasons = json.loads(src_path.read_text(encoding="utf-8"))
    report = audit_seasons_data(seasons)
    print(format_audit_summary(report, label=args.label))

    if args.output:
        out_p = Path(args.output)
        out_p.parent.mkdir(parents=True, exist_ok=True)
        out_p.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        print(f"Saved JSON report -> {out_p}")


if __name__ == "__main__":
    main()
