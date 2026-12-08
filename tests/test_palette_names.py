#!/usr/bin/env python3
"""
Stage A (A1, A2, A3, A4) Unit & Cross-Asset Palette Tests (`tests/test_palette_names.py`).
Verifies:
  1. All 7 FAIL and 9 PASS mandatory calibration fixtures in A1 behave exactly as listed.
  2. Zero validator mismatches over all 640 colours in `master_16_seasons.json`.
  3. All 288 new names (and any renamed originals) are unique across the file, <= 28 chars, and free of numbers.
  4. All 32 regenerated neutrals have C* <= 20, min CIEDE2000 >= 6.0 to original neutrals & each other, unique hex across file.
  5. Deterministic name generation across two independent runs.
  6. Cross-asset (name, hex) set equality across `master_16_seasons.json`, `draping-studio/index.html`, and all 16 Lookbook PDFs.
"""
from __future__ import annotations

import json
import re
import sys
import unittest
from pathlib import Path

from pypdf import PdfReader

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))

from color_names import (  # noqa: E402
    CALIBRATION_FAIL_FIXTURES,
    CALIBRATION_PASS_FIXTURES,
    compute_color_metrics,
    crosswalk_distinct_label,
    generate_deterministic_name,
    validate_color_name,
)
from color_science import ciede2000_lab, hex_to_lab  # noqa: E402


class PaletteNamesAndCrossAssetTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.seasons = json.loads((ROOT / "master_16_seasons.json").read_text(encoding="utf-8"))

    def test_a1_calibration_fixtures_exact(self) -> None:
        for name, hx in CALIBRATION_FAIL_FIXTURES:
            res = validate_color_name(name, hx)
            self.assertFalse(res.passed, f"Expected FAIL fixture ({name!r}, {hx}) to fail, but it passed!")
        for name, hx in CALIBRATION_PASS_FIXTURES:
            res = validate_color_name(name, hx)
            self.assertTrue(res.passed, f"Expected PASS fixture ({name!r}, {hx}) to pass, but failed: {res.reasons}")

    def test_a1_a2_640_zero_mismatches_uniqueness_and_determinism(self) -> None:
        mismatches = []
        new_names_seen = set()
        for s in self.seasons:
            intra_names = set()
            for grp in ("core_colors", "extended_core_colors", "accent_colors", "power_neutrals", "avoid_colors"):
                for idx, sw in enumerate(s.get(grp, [])):
                    nm = sw["name"]
                    hx = sw["hex"]
                    self.assertLessEqual(len(nm), 28, f"Name > 28 chars: {nm!r}")
                    self.assertIsNone(re.search(r"\d", nm), f"Digits forbidden in colour name: {nm!r}")
                    low = nm.strip().lower()
                    self.assertNotIn(low, intra_names, f"Intra-season duplicate name {nm!r} in {s['season_name']}")
                    intra_names.add(low)
                    res = validate_color_name(nm, hx)
                    if not res.passed:
                        mismatches.append((s["season_name"], grp, nm, hx, res.reasons))
                    is_new = ("review_status" in sw) or grp in ("extended_core_colors", "accent_colors") or (grp == "power_neutrals" and idx >= 6)
                    if is_new:
                        self.assertNotIn(low, new_names_seen, f"Duplicate new name across file: {nm!r}")
                        new_names_seen.add(low)
        self.assertEqual(mismatches, [], f"Expected 0 validator mismatches over 640 colours, got {len(mismatches)}: {mismatches[:5]}")
        self.assertEqual(len(new_names_seen), 288)

        # Determinism across two independent generator runs
        sample_inputs = [
            ("#FF6F61", "Spring", 0, False),
            ("#2EC4B6", "Spring", 0, False),
            ("#3A404D", "Winter", 12, True),
            ("#7A5E48", "Autumn", 8, True),
            ("#B8457D", "Summer", 5, False),
        ]
        used1, used2 = set(), set()
        run1 = [generate_deterministic_name(hx, fam, si, used1, is_neutral=neu) for hx, fam, si, neu in sample_inputs]
        run2 = [generate_deterministic_name(hx, fam, si, used2, is_neutral=neu) for hx, fam, si, neu in sample_inputs]
        self.assertEqual(run1, run2)

    def test_a3_regenerated_neutrals_chroma_and_separation(self) -> None:
        all_other_hexes = {
            c["hex"].upper()
            for s in self.seasons
            for grp in ("core_colors", "extended_core_colors", "accent_colors", "avoid_colors")
            for c in s.get(grp, [])
        } | {
            c["hex"].upper()
            for s in self.seasons
            for c in s["power_neutrals"][:6]
        }
        seen_new_neut_hexes = set()
        for s in self.seasons:
            orig6 = s["power_neutrals"][:6]
            new2 = s["power_neutrals"][6:8]
            self.assertEqual(len(new2), 2)
            orig6_labs = [hex_to_lab(c["hex"]) for c in orig6]
            for on in orig6:
                self.assertLessEqual(compute_color_metrics(on["hex"]).lab_C, 44.5)
            for nn in new2:
                hx = nn["hex"].upper()
                self.assertEqual(nn.get("review_status"), "pending")
                self.assertNotIn(hx, all_other_hexes, f"New neutral hex {hx} collides with existing hex")
                self.assertNotIn(hx, seen_new_neut_hexes, f"Duplicate new neutral hex {hx}")
                seen_new_neut_hexes.add(hx)
                cm = compute_color_metrics(hx)
                self.assertLessEqual(cm.lab_C, 20.0, f"{s['season_name']} {nn['name']} C*={cm.lab_C:.2f} > 20")
                min_d = min(ciede2000_lab(hex_to_lab(hx), ol) for ol in orig6_labs)
                self.assertGreaterEqual(min_d, 6.0, f"{s['season_name']} {nn['name']} min DE00 to orig6 = {min_d:.2f} < 6.0")
            d12 = ciede2000_lab(hex_to_lab(new2[0]["hex"]), hex_to_lab(new2[1]["hex"]))
            self.assertGreaterEqual(d12, 6.0)

    def test_a4_cross_asset_name_hex_parity_json_studio_lookbooks(self) -> None:
        json_pairs = {
            (c["name"], c["hex"].upper())
            for s in self.seasons
            for grp in ("core_colors", "extended_core_colors", "accent_colors", "power_neutrals", "avoid_colors")
            for c in s.get(grp, [])
        }

        # 1. Extract from Studio HTML
        studio_html = (ROOT / "release" / "web" / "draping-studio" / "index.html").read_text(encoding="utf-8")
        m_s = re.search(r"const SEASONS = (\[.*?\]);\n", studio_html, flags=re.DOTALL)
        self.assertIsNotNone(m_s)
        studio_seasons = json.loads(m_s.group(1))
        studio_pairs = {
            (c["name"], c["hex"].upper())
            for s in studio_seasons
            for grp in ("core_colors", "extended_core_colors", "accent_colors", "power_neutrals", "caution_colors")
            for c in s.get(grp, [])
        }
        self.assertEqual(json_pairs, studio_pairs, f"JSON vs Studio mismatch: {json_pairs ^ studio_pairs}")

        # 2. Extract every (name, hex) pair from the 16 Lookbook PDFs (excluding the 8 hair shades on Page 2)
        guides = json.loads((ROOT / "data" / "season_guides.json").read_text(encoding="utf-8"))
        hair_pairs_by_season = {
            sn: {(h["name"], h["hex"].upper()) for h in g["hair"]["shades"]}
            for sn, g in guides.items()
        }
        lb_dir = ROOT / "release" / "customer_bundle" / "google_drive_bundle" / "04_1Page_Season_Style_Lookbooks"
        lookbook_pairs = set()
        for idx, s in enumerate(self.seasons, start=1):
            prefix = f"{idx:02d}_{s['season_name'].replace(' ', '_')}"
            pdf_p = lb_dir / f"{prefix}_Cheat_Sheet.pdf"
            self.assertTrue(pdf_p.is_file(), f"Missing lookbook {pdf_p.name}")
            raw_txt = "\n".join((pg.extract_text() or "") for pg in PdfReader(str(pdf_p)).pages)
            norm_txt = re.sub(r"\s+", " ", raw_txt)
            # Verify every swatch of this season appears as 'Name · #HEX' in its lookbook
            season_expected = {
                (c["name"], c["hex"].upper())
                for grp in ("core_colors", "extended_core_colors", "accent_colors", "power_neutrals", "avoid_colors")
                for c in s.get(grp, [])
            }
            for nm, hx in season_expected:
                pat = re.escape(nm) + r"\s*[·\u00b7]\s*" + re.escape(hx)
                self.assertIsNotNone(
                    re.search(pat, norm_txt),
                    f"Lookbook {pdf_p.name} missing '{nm} · {hx}'",
                )
                lookbook_pairs.add((nm, hx))
            # Also ensure every '· #HEX' chip in the lookbook (40 palette + 8 hair = 48 chips) matches its exact expected name
            allowed_chips = season_expected | hair_pairs_by_season[s["season_name"]]
            names_for_hex: dict[str, set[str]] = {}
            for nm, hx in allowed_chips:
                names_for_hex.setdefault(hx, set()).add(nm)
            dot_matches = list(re.finditer(r"\s*[·\u00b7]\s*(#[0-9A-Fa-f]{6})\b", norm_txt))
            self.assertEqual(
                len(dot_matches),
                48,
                f"Expected 48 swatch+hair chips in {pdf_p.name}, got {len(dot_matches)}",
            )
            for dm in dot_matches:
                hx = dm.group(1).upper()
                self.assertIn(hx, names_for_hex, f"Unexpected chip hex {hx} in {pdf_p.name}")
                preceding = norm_txt[max(0, dm.start() - 40):dm.start()].strip()
                self.assertTrue(
                    any(preceding.endswith(exp_nm) for exp_nm in names_for_hex[hx]),
                    f"Chip hex {hx} in {pdf_p.name} preceded by {preceding!r}, expected suffix in {names_for_hex[hx]}",
                )

        self.assertEqual(json_pairs, lookbook_pairs)

    def test_b3_crosswalk_title_deduplication_over_all_16_seasons(self) -> None:
        expected_non_empty = {
            "Warm Spring": "True Spring / Warm Spring",
            "Cool Summer": "True Summer / Cool Summer",
            "Warm Autumn": "True Autumn / Warm Autumn",
            "Cool Winter": "True Winter / Cool Winter",
        }
        for s in self.seasons:
            sn = s["season_name"]
            got = crosswalk_distinct_label(sn, s["crosswalk_12"])
            self.assertEqual(got, expected_non_empty.get(sn, ""), f"Crosswalk mismatch on {sn}: got {got!r}")


if __name__ == "__main__":
    unittest.main(verbosity=2)
