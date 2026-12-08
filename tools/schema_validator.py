#!/usr/bin/env python3
"""
Deterministic Data-Contract & JSON-Schema Validator (Section 3).
Uses `jsonschema` when installed and always enforces strict Python structural, hex,
privacy (no image bytes/data-URLs), and schema Version=2 invariants.
"""
from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any, Dict, List

ROOT = Path(__file__).resolve().parent.parent
HEX_RE = re.compile(r"^#[0-9A-Fa-f]{6}$")
FORBIDDEN_IMAGE_PAT = re.compile(r"data:image/|blob:|base64,|JFIF|iVBORw0KGgo", re.IGNORECASE)

SEASON_NAMES_16 = {
    "True Spring", "Warm Spring", "Light Spring", "Bright Spring",
    "True Summer", "Cool Summer", "Light Summer", "Soft Summer",
    "True Autumn", "Warm Autumn", "Soft Autumn", "Deep Autumn",
    "True Winter", "Cool Winter", "Bright Winter", "Deep Winter",
}


def _optional_jsonschema_validate(instance: Any, schema_path: Path) -> None:
    try:
        import jsonschema  # type: ignore
    except ImportError:
        return
    schema = json.loads(schema_path.read_text(encoding="utf-8"))
    try:
        jsonschema.validate(instance=instance, schema=schema)
    except jsonschema.ValidationError as exc:
        raise ValueError(f"JSON Schema validation failed ({schema_path.name}): {exc.message}") from exc


def validate_swatch_list(items: Any, expected_len: int, label: str, require_pending: bool = False) -> None:
    if not isinstance(items, list) or len(items) != expected_len:
        raise ValueError(f"{label}: expected list of {expected_len}, got {type(items).__name__} len={len(items) if isinstance(items, list) else 'N/A'}")
    for idx, sw in enumerate(items):
        if not isinstance(sw, dict) or not sw.get("name") or not HEX_RE.match(str(sw.get("hex", ""))):
            raise ValueError(f"{label}[{idx}] invalid swatch: {sw!r}")
        if require_pending and sw.get("review_status") not in ("pending", "approved", "changes_requested"):
            raise ValueError(f"{label}[{idx}] missing review_status: {sw!r}")


def validate_master_seasons(seasons: List[Dict[str, Any]], require_v2: bool = True) -> None:
    _optional_jsonschema_validate(seasons, ROOT / "schemas" / "master_16_seasons.schema.json")
    if not isinstance(seasons, list) or len(seasons) != 16:
        raise ValueError("master_16_seasons.json must contain exactly 16 seasons")

    seen_seasons = set()
    global_core_and_new_names = set()
    all_existing_names = {
        c["name"].strip().lower()
        for s in seasons
        for grp in ("core_colors", "avoid_colors")
        for c in s.get(grp, [])
    } | {
        c["name"].strip().lower()
        for s in seasons
        for c in s.get("power_neutrals", [])[:6]
    }
    for s in seasons:
        sname = s.get("season_name", "")
        if sname not in SEASON_NAMES_16 or sname in seen_seasons:
            raise ValueError(f"Invalid or duplicate season_name: {sname!r}")
        seen_seasons.add(sname)
        if not s.get("crosswalk_12"):
            raise ValueError(f"Missing crosswalk_12 on {sname}")

        validate_swatch_list(s.get("core_colors"), 12, f"{sname}.core_colors")
        validate_swatch_list(s.get("avoid_colors"), 4, f"{sname}.avoid_colors")

        if require_v2:
            if s.get("schema_version") != 2:
                raise ValueError(f"{sname}: expected schema_version=2")
            if s.get("family") not in ("Spring", "Summer", "Autumn", "Winter"):
                raise ValueError(f"{sname}: invalid family {s.get('family')!r}")
            validate_swatch_list(s.get("extended_core_colors"), 8, f"{sname}.extended_core_colors", require_pending=True)
            validate_swatch_list(s.get("accent_colors"), 8, f"{sname}.accent_colors", require_pending=True)
            validate_swatch_list(s.get("power_neutrals"), 8, f"{sname}.power_neutrals")
            for n_ext in s["power_neutrals"][6:8]:
                if n_ext.get("review_status") not in ("pending", "approved", "changes_requested"):
                    raise ValueError(f"{sname}.power_neutrals new entry missing review_status: {n_ext}")
            groups = (
                s["core_colors"]
                + s["extended_core_colors"]
                + s["accent_colors"]
                + s["power_neutrals"]
                + s["avoid_colors"]
            )
            if len(groups) != 40:
                raise ValueError(f"{sname}: expected 40 total swatches, got {len(groups)}")
            hexes_in_s = {c["hex"].upper() for c in groups}
            if len(hexes_in_s) != 40:
                raise ValueError(f"{sname}: duplicate hex within season (unique={len(hexes_in_s)}/40)")
            names_in_s = {c["name"].strip().lower() for c in groups}
            if len(names_in_s) != 40:
                raise ValueError(f"{sname}: duplicate colour name within season (unique={len(names_in_s)}/40)")
            # Enforce global uniqueness across all 192 core colours + all 448 new F1 colours (and no new colour colliding with existing neutrals/caution)
            for c in s["core_colors"]:
                low_nm = c["name"].strip().lower()
                if low_nm in global_core_and_new_names:
                    raise ValueError(f"Duplicate core colour name across file: {c['name']!r} in {sname}")
                global_core_and_new_names.add(low_nm)
            for c in s["extended_core_colors"] + s["accent_colors"] + s["power_neutrals"][6:8]:
                low_nm = c["name"].strip().lower()
                if low_nm in global_core_and_new_names or low_nm in all_existing_names:
                    raise ValueError(f"Duplicate new F1 colour name across file: {c['name']!r} in {sname}")
                global_core_and_new_names.add(low_nm)
        else:
            p_len = len(s.get("power_neutrals", []))
            if p_len not in (6, 8):
                raise ValueError(f"{sname}.power_neutrals must have 6 (v1) or 8 (v2) items")


def validate_season_guides(guides: Dict[str, Any], seasons: List[Dict[str, Any]]) -> None:
    _optional_jsonschema_validate(guides, ROOT / "schemas" / "season_guides.schema.json")
    if set(guides.keys()) != SEASON_NAMES_16:
        raise ValueError(f"season_guides.json keys mismatch: {set(guides.keys()) ^ SEASON_NAMES_16}")

    by_season_names = {}
    for s in seasons:
        palette_names = {
            c["name"]
            for grp in ("core_colors", "extended_core_colors", "accent_colors", "power_neutrals", "avoid_colors")
            for c in s.get(grp, [])
        }
        by_season_names[s["season_name"]] = palette_names

    for sname, g in guides.items():
        if g.get("review_status") not in ("pending", "approved", "changes_requested"):
            raise ValueError(f"{sname}: missing top-level review_status")
        hair = g["hair"]
        validate_swatch_list(hair.get("shades"), 8, f"{sname}.hair.shades", require_pending=True)
        if len(hair.get("ask_your_colourist", [])) != 3 or len(hair.get("test_with_caution", [])) != 3:
            raise ValueError(f"{sname}.hair must have 3 ask_your_colourist and 3 test_with_caution lines")
        mk = g["makeup"]
        for k, cnt in (("lip", 4), ("blush", 3), ("eye", 3)):
            arr = mk.get(k, [])
            if len(arr) != cnt:
                raise ValueError(f"{sname}.makeup.{k} expected {cnt} items, got {len(arr)}")
            for item in arr:
                if not item.get("name") or not HEX_RE.match(str(item.get("hex_example", ""))) or not item.get("note"):
                    raise ValueError(f"{sname}.makeup.{k} invalid item: {item}")
                if item.get("review_status") not in ("pending", "approved", "changes_requested"):
                    raise ValueError(f"{sname}.makeup.{k} missing review_status")
        ga = g["gems_accessories"]
        if len(ga.get("gems", [])) != 6 or len(ga.get("metal_finishes", [])) != 3 or len(ga.get("frames_scarves", [])) != 3:
            raise ValueError(f"{sname}.gems_accessories counts must be 6/3/3")
        obs = g.get("outfit_boards", [])
        if len(obs) != 4:
            raise ValueError(f"{sname}.outfit_boards expected 4 boards")
        for ob in obs:
            cnames = ob.get("colour_names", [])
            if not ob.get("name") or len(cnames) != 5:
                raise ValueError(f"{sname}.outfit_boards invalid board: {ob}")
            unknown = [cn for cn in cnames if cn not in by_season_names[sname]]
            if unknown:
                raise ValueError(f"{sname} outfit board '{ob['name']}' references unknown palette colour(s): {unknown}")


def validate_saved_results_payload(raw_json_or_obj: Any, max_items: int = 20) -> List[Dict[str, Any]]:
    raw_str = raw_json_or_obj if isinstance(raw_json_or_obj, str) else json.dumps(raw_json_or_obj)
    if FORBIDDEN_IMAGE_PAT.search(raw_str):
        raise ValueError("Rejected saved results payload: image data or data-URL detected!")
    data = json.loads(raw_str) if isinstance(raw_json_or_obj, str) else raw_json_or_obj
    _optional_jsonschema_validate(data, ROOT / "schemas" / "saved_results.schema.json")
    if not isinstance(data, list) or len(data) > max_items:
        raise ValueError(f"Saved results must be a list of at most {max_items} items")
    allowed_keys = {
        "schemaVersion", "id", "createdAt", "appVersion", "season", "runnerUp",
        "confidence", "method", "candidates", "votes", "lighting",
        "castFixApplied", "sampledHex", "note",
    }
    for idx, entry in enumerate(data):
        if not isinstance(entry, dict) or set(entry.keys()) != allowed_keys:
            raise ValueError(f"Saved result[{idx}] failed key check: {entry!r}")
        if entry["schemaVersion"] != 2:
            raise ValueError(f"Saved result[{idx}] unsupported schemaVersion")
        if entry["season"] not in SEASON_NAMES_16 or entry["runnerUp"] not in SEASON_NAMES_16:
            raise ValueError(f"Saved result[{idx}] invalid season name")
        if entry["confidence"] not in ("Clear", "Leaning", "Close call"):
            raise ValueError(f"Saved result[{idx}] invalid confidence")
        if entry["method"] not in ("settle-it", "manual"):
            raise ValueError(f"Saved result[{idx}] invalid method")
        if not isinstance(entry["castFixApplied"], bool):
            raise ValueError(f"Saved result[{idx}] castFixApplied must be bool")
        sh = entry["sampledHex"]
        if sh is not None:
            if not isinstance(sh, dict) or set(sh.keys()) != {"skin", "hair", "eye", "lip"}:
                raise ValueError(f"Saved result[{idx}] invalid sampledHex")
            for hk, hv in sh.items():
                if hv is not None and not HEX_RE.match(str(hv)):
                    raise ValueError(f"Saved result[{idx}] invalid sampledHex.{hk}: {hv!r}")
    return data


def migrate_saved_results(raw_items: List[Dict[str, Any]], max_items: int = 20) -> List[Dict[str, Any]]:
    """Migrate v1 / partial saved records into strict schemaVersion=2 records, stripping any unknown fields."""
    migrated: List[Dict[str, Any]] = []
    for i, item in enumerate(raw_items[:max_items]):
        if FORBIDDEN_IMAGE_PAT.search(json.dumps(item)):
            raise ValueError("Cannot migrate saved entry containing image data")
        season = item.get("season") or item.get("season_name") or "True Spring"
        runner = item.get("runnerUp") or item.get("runner_up") or "Warm Spring"
        migrated.append({
            "schemaVersion": 2,
            "id": str(item.get("id") or f"migrated-{i + 1:03d}"),
            "createdAt": str(item.get("createdAt") or "2026-12-05T00:00:00Z"),
            "appVersion": str(item.get("appVersion") or "2.0.0"),
            "season": season if season in SEASON_NAMES_16 else "True Spring",
            "runnerUp": runner if runner in SEASON_NAMES_16 else "Warm Spring",
            "confidence": item.get("confidence") if item.get("confidence") in ("Clear", "Leaning", "Close call") else "Leaning",
            "method": item.get("method") if item.get("method") in ("settle-it", "manual") else "manual",
            "candidates": list(item.get("candidates") or [season, runner])[:2],
            "votes": {
                "A": int((item.get("votes") or {}).get("A", 1)),
                "B": int((item.get("votes") or {}).get("B", 0)),
                "tie": int((item.get("votes") or {}).get("tie", 0)),
            },
            "lighting": str(item.get("lighting") or "Window daylight")[:80],
            "castFixApplied": bool(item.get("castFixApplied", False)),
            "sampledHex": item.get("sampledHex") if isinstance(item.get("sampledHex"), dict) else None,
            "note": str(item.get("note") or "")[:200],
        })
    return validate_saved_results_payload(migrated, max_items=max_items)


def validate_configs(root: Path = ROOT) -> None:
    thr = json.loads((root / "config" / "thresholds.json").read_text(encoding="utf-8"))
    req_thr = [
        "match_in_de2000", "match_close_de2000", "caution_de2000",
        "cast_patch_px", "cast_gain_min", "cast_gain_max", "cast_skip_below_chroma",
        "reference_max_chroma", "kmeans_k", "closet_max_items",
        "closet_downscale_px", "closet_center_fraction",
    ]
    for k in req_thr:
        if k not in thr or not isinstance(thr[k], (int, float)):
            raise ValueError(f"config/thresholds.json missing numeric key '{k}'")

    feat = json.loads((root / "config" / "features.json").read_text(encoding="utf-8"))
    req_feat = [
        "deep_palette", "settle_it", "cast_fix", "sampler", "colour_match",
        "saved_results", "guides", "closet_audit", "pwa",
        "human_review", "drape_duel", "palette_twins",
    ]
    for k in req_feat:
        if k not in feat or not isinstance(feat[k], bool):
            raise ValueError(f"config/features.json missing boolean flag '{k}'")
