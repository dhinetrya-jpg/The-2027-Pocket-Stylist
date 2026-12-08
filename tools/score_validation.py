#!/usr/bin/env python3
"""
Stage D (D2): Blind Validation Scorer (`tools/score_validation.py`).
Computes from `validation_scoring_template.csv`:
  1. Season-family agreement (Top-1 studio family vs panel consensus, and 2-season shortlist family vs panel consensus)
  2. Exact sub-season agreement (Top-1 exact and Top-2 shortlist exact, reported separately)
  3. 4x4 Season-Family Confusion Matrix (rows = Panel Consensus Family, cols = Studio Top Family)
  4. Breakdown split by `skin_depth_group` + olive/brown/deep quota check (>= 8 of >= 20 volunteers)
Pass line: Season-family agreement >= 80% (`0.80`).
"""
from __future__ import annotations

import argparse
import collections
import csv
import json
import sys
from pathlib import Path
from typing import Any, Dict, List

ROOT = Path(__file__).resolve().parent.parent
FAMILIES = ["Spring", "Summer", "Autumn", "Winter"]
OLIVE_BROWN_DEEP_GROUPS = {"olive_medium", "warm_brown", "deep_rich", "olive", "brown", "deep"}

SEASON_TO_FAMILY = {
    "True Spring": "Spring", "Warm Spring": "Spring", "Light Spring": "Spring", "Bright Spring": "Spring",
    "True Summer": "Summer", "Cool Summer": "Summer", "Light Summer": "Summer", "Soft Summer": "Summer",
    "True Autumn": "Autumn", "Warm Autumn": "Autumn", "Soft Autumn": "Autumn", "Deep Autumn": "Autumn",
    "True Winter": "Winter", "Cool Winter": "Winter", "Bright Winter": "Winter", "Deep Winter": "Winter",
}


def _derive_consensus(vals: List[str]) -> str:
    clean = [v.strip() for v in vals if v and v.strip()]
    if not clean:
        return ""
    counts = collections.Counter(clean).most_common()
    if len(counts) == 1 or (len(counts) > 1 and counts[0][1] > counts[1][1]):
        return counts[0][0]
    return "split"


def score_validation_rows(rows: List[Dict[str, str]]) -> Dict[str, Any]:
    completed = []
    for r in rows:
        top_s = r.get("studio_top_season", "").strip()
        cons_f = r.get("panel_consensus_family", "").strip() or _derive_consensus([
            r.get("analyst1_family", ""),
            r.get("analyst2_family", ""),
            r.get("analyst3_family", ""),
        ])
        if top_s and cons_f and cons_f in FAMILIES:
            completed.append((r, cons_f))

    if not completed:
        return {
            "status": "NO_COMPLETED_SCORES",
            "completed_count": 0,
            "pass": False,
        }

    confusion: Dict[str, Dict[str, int]] = {f: {f2: 0 for f2 in FAMILIES} for f in FAMILIES}
    by_depth: Dict[str, Dict[str, int]] = {}

    fam_top1_matches = 0
    fam_shortlist_matches = 0
    sub_top1_matches = 0
    sub_shortlist_matches = 0
    sub_evaluable = 0
    obd_count = 0

    for r, cons_f in completed:
        top_s = r.get("studio_top_season", "").strip()
        run_s = r.get("studio_runner_up", "").strip()
        stu_f = r.get("studio_family", "").strip() or SEASON_TO_FAMILY.get(top_s, "")
        run_f = SEASON_TO_FAMILY.get(run_s, "")
        depth = r.get("skin_depth_group", "unspecified").strip().lower()
        olive_flag = r.get("olive_overtone", "").strip().lower() == "yes"
        if depth in OLIVE_BROWN_DEEP_GROUPS or olive_flag:
            obd_count += 1

        if stu_f in FAMILIES:
            confusion[cons_f][stu_f] += 1

        top1_ok = (stu_f == cons_f)
        short_ok = (cons_f in {stu_f, run_f})
        if top1_ok:
            fam_top1_matches += 1
        if short_ok:
            fam_shortlist_matches += 1

        d_bucket = by_depth.setdefault(depth, {"n": 0, "family_top1": 0, "family_shortlist": 0, "exact_subseason": 0})
        d_bucket["n"] += 1
        if top1_ok:
            d_bucket["family_top1"] += 1
        if short_ok:
            d_bucket["family_shortlist"] += 1

        cons_sub = r.get("panel_consensus_subseason", "").strip() or _derive_consensus([
            r.get("analyst1_subseason", ""),
            r.get("analyst2_subseason", ""),
            r.get("analyst3_subseason", ""),
        ])
        if cons_sub and cons_sub != "split":
            sub_evaluable += 1
            if top_s == cons_sub:
                sub_top1_matches += 1
                d_bucket["exact_subseason"] += 1
            if cons_sub in {top_s, run_s}:
                sub_shortlist_matches += 1

    n = len(completed)
    fam_top1_rate = fam_top1_matches / n
    fam_short_rate = fam_shortlist_matches / n
    sub_top1_rate = (sub_top1_matches / sub_evaluable) if sub_evaluable else 0.0
    sub_short_rate = (sub_shortlist_matches / sub_evaluable) if sub_evaluable else 0.0

    depth_summary = {
        k: {
            "n": v["n"],
            "family_top1_agreement": round(v["family_top1"] / v["n"], 4),
            "family_shortlist_agreement": round(v["family_shortlist"] / v["n"], 4),
            "exact_subseason_top1_agreement": round(v["exact_subseason"] / v["n"], 4),
        }
        for k, v in sorted(by_depth.items())
    }

    meets_sample = (n >= 20 and obd_count >= 8)
    passes = (meets_sample and fam_short_rate >= 0.80)

    return {
        "status": "SCORED",
        "completed_count": n,
        "olive_brown_deep_count": obd_count,
        "meets_quota_20_and_8": meets_sample,
        "family_top1_agreement": round(fam_top1_rate, 4),
        "family_shortlist_agreement": round(fam_short_rate, 4),
        "exact_subseason_top1_agreement": round(sub_top1_rate, 4),
        "exact_subseason_shortlist_agreement": round(sub_short_rate, 4),
        "pass_threshold_family": 0.80,
        "pass": passes,
        "confusion_matrix": confusion,
        "by_skin_depth_group": depth_summary,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Score blind 20-volunteer real-face validation CSV (D2).")
    parser.add_argument(
        "--input",
        default=str(ROOT / "internal_qa" / "validation_scoring_template.csv"),
        help="Path to validation CSV",
    )
    args = parser.parse_args()

    with open(args.input, "r", encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))

    res = score_validation_rows(rows)
    print(json.dumps(res, indent=2))
    if res["status"] == "NO_COMPLETED_SCORES":
        print("NOTE: Template contains 0 completed volunteer scores yet (human validation study required).")
        sys.exit(1)
    sys.exit(0 if res["pass"] else 1)


if __name__ == "__main__":
    main()
