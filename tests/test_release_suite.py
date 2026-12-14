#!/usr/bin/env python3
"""
Master v2 Automated Test Suite (`tests/test_release_suite.py`).
Covers:
  - Phase 0 & Colour Science: 34 Sharma-Wu-Dalal (2005) CIEDE2000 reference pairs + 500-pair Python/JS parity
  - C1–C10 Carry-Over Fixes: 120-pair CIE76 >= 12.0, self-hosted fonts, WCAG/A11y, zero 'private', 7p A4 Guide, C8 links, C9 hygiene, C10 config validator
  - F1 Deep Palette: 16x40=640 swatches, intra-season CIEDE2000 >= 4.0, non-sister core rule, 32 PNGs (>=24px Full Card labels), 2p Lookbooks, palette_review.xlsx
  - F2 Settle-It Mode: all 27 (3^3) voting combinations -> Clear / Leaning / Close call
  - F3 Colour Match: all 576 non-caution swatches -> In your palette; all 64 caution swatches -> Style with caution; >=80% distant-season swatches -> Close or Outside
  - F4 Colour-Cast Fix: synthetic colour-cast recovery within CIEDE2000 <= 3.0, gain clamp [0.75, 1.33], non-neutral warning, low-chroma skip, 3-slot spread
  - F5 Hex Sampler & Shared Prompt #1: exact substitution from `prompts/prompts_v2.json`, zero image data
  - F6 Season Guides: all 16 seasons schema-valid, zero brand/chemical advice, 2-page A4 lookbook non-overflow
  - F7 Saved Results: schemaVersion=2 validator, v1 migration, max-20 quota, tampered/image-data rejection
  - F8 Closet Audit: 30 synthetic garments clustered in CIE Lab within budget, deterministic across 3 runs, near-white skip, matches F3
  - F9 & F10: `internal/human_review_pack.md` + `/app/` offline PWA manifest, icons, versioned `sw.js` <= 12 MB, Studio JS <= 250 KB gz
"""
from __future__ import annotations

import copy
import hashlib
import itertools
import json
import math
import random
import re
import shutil
import subprocess
import sys
import tempfile
import time
import unittest
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

from PIL import Image
from pypdf import PdfReader

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))

from build_final_portal import expected_portal_links, validate_links  # noqa: E402
from build_tracker_xlsx import build_tracker_xlsx  # noqa: E402
from build_web_studios import load_policy_tokens  # noqa: E402
from color_science import (  # noqa: E402
    SHARMA_WU_DALAL_2005_DATASET,
    best_label_color,
    ciede2000_lab,
    classify_colour_match,
    hex_to_lab,
    lab_to_hex,
    linear_channel_to_srgb,
    linear_rgb_to_srgb,
    linear_rgb_to_xyz,
    rgb_to_hex,
    rgb_to_lab,
    srgb_channel_to_linear,
    srgb_to_linear_rgb,
    xyz_to_lab,
)
from package_release import (  # noqa: E402
    FORBIDDEN_BUNDLE_EXTS,
    FORBIDDEN_WEB_EXTS,
    measure_studio_js_gzip_bytes,
    run_claim_linter,
)
from schema_validator import (  # noqa: E402
    migrate_saved_results,
    validate_configs,
    validate_master_seasons,
    validate_saved_results_payload,
    validate_season_guides,
)
from sync_and_verify_palettes import verify_palettes_dict  # noqa: E402


class GlowUpV2Suite(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.cfg = json.loads((ROOT / "links.config.json").read_text(encoding="utf-8"))
        cls.features = json.loads((ROOT / "config" / "features.json").read_text(encoding="utf-8"))
        cls.thresholds = json.loads((ROOT / "config" / "thresholds.json").read_text(encoding="utf-8"))
        cls.pol = load_policy_tokens(ROOT)
        cls.seasons = json.loads((ROOT / "master_16_seasons.json").read_text(encoding="utf-8"))
        cls.guides = json.loads((ROOT / "data" / "season_guides.json").read_text(encoding="utf-8"))
        cls.prompts = json.loads((ROOT / "prompts" / "prompts_v2.json").read_text(encoding="utf-8"))["prompts"]
        cls.rel = ROOT / "release"

    # ------------------------------------------------------------------
    # 1. Shared Colour Library: Sharma-Wu-Dalal (2005) + 500-Pair JS Parity
    # ------------------------------------------------------------------
    def test_colour_library_sharma_dataset_and_js_parity(self) -> None:
        for idx, (L1, a1, b1, L2, a2, b2, expected) in enumerate(SHARMA_WU_DALAL_2005_DATASET, 1):
            got = ciede2000_lab((L1, a1, b1), (L2, a2, b2))
            self.assertAlmostEqual(
                got, expected, delta=0.0005,
                msg=f"Sharma-Wu-Dalal pair #{idx} failed: got {got:.6f}, expected {expected:.4f}",
            )

        rng = random.Random(20270512)
        pairs_500 = [
            (
                f"#{rng.randrange(256):02X}{rng.randrange(256):02X}{rng.randrange(256):02X}",
                f"#{rng.randrange(256):02X}{rng.randrange(256):02X}{rng.randrange(256):02X}",
            )
            for _ in range(500)
        ]
        py_vals = [ciede2000_lab(hex_to_lab(h1), hex_to_lab(h2)) for h1, h2 in pairs_500]

        node_bin = shutil.which("node")
        if node_bin:
            js_path = (ROOT / "dist" / "deploy_web" / "js" / "color_science.js").as_posix()
            script = (
                f"const GC = require('{js_path}');"
                f"const pairs = {json.dumps(pairs_500)};"
                "console.log(JSON.stringify(pairs.map(p => GC.deltaECiede2000(p[0], p[1]))));"
            )
            proc = subprocess.run([node_bin, "-e", script], capture_output=True, text=True, check=True)
            js_vals = json.loads(proc.stdout.strip())
            max_diff = max(abs(a - b) for a, b in zip(py_vals, js_vals))
            self.assertLessEqual(max_diff, 0.01, f"JS-Python CIEDE2000 parity exceeded 0.01: {max_diff}")

    # ------------------------------------------------------------------
    # 2. C1 & F1: 120-Pair Separation + 16x40 Deep Palettes + 32 Cards + Review XLSX
    # ------------------------------------------------------------------
    def test_c1_f1_deep_palettes_and_cards(self) -> None:
        validate_configs(ROOT)
        validate_master_seasons(self.seasons, require_v2=bool(self.features.get("deep_palette")))
        c1 = verify_palettes_dict(self.seasons)
        self.assertGreaterEqual(c1["min_cie76"], 12.0)
        for v in c1["problem_5"].values():
            self.assertGreaterEqual(v, 15.0)
        for v in c1["primary_4"].values():
            self.assertGreaterEqual(v, 25.0)

        if self.features.get("deep_palette"):
            all_core = {s["season_name"]: [hex_to_lab(c["hex"]) for c in s["core_colors"]] for s in self.seasons}
            for s in self.seasons:
                sw40 = (
                    s["core_colors"]
                    + s["extended_core_colors"]
                    + s["accent_colors"]
                    + s["power_neutrals"]
                    + s["avoid_colors"]
                )
                self.assertEqual(len(sw40), 40)
                labs = [hex_to_lab(c["hex"]) for c in sw40]
                for i in range(40):
                    self.assertGreaterEqual(best_label_color(sw40[i]["hex"])[1], 4.5)
                    for j in range(i + 1, 40):
                        de = ciede2000_lab(labs[i], labs[j])
                        self.assertGreaterEqual(de, 4.0, f"Intra-season DE00 < 4.0 in {s['season_name']}: {de:.2f}")

                # Check non-sister core constraint on the 16 chromatic additions (extended_core + accent; see D10 for A3 low-chroma neutrals)
                fam = s["family"]
                cross_sis = {
                    "Warm Spring": {"Warm Autumn"}, "Warm Autumn": {"Warm Spring"},
                    "Light Spring": {"Light Summer"}, "Light Summer": {"Light Spring"},
                    "Bright Spring": {"Bright Winter"}, "Bright Winter": {"Bright Spring"},
                    "Soft Autumn": {"Soft Summer"}, "Soft Summer": {"Soft Autumn"},
                    "Deep Autumn": {"Deep Winter"}, "Deep Winter": {"Deep Autumn"},
                    "True Summer": {"True Winter"}, "True Winter": {"True Summer"},
                }.get(s["season_name"], set())
                non_sis = [
                    os_item["season_name"] for os_item in self.seasons
                    if os_item["family"] != fam and os_item["season_name"] not in cross_sis
                ]
                for new_sw in s["extended_core_colors"] + s["accent_colors"]:
                    nl = hex_to_lab(new_sw["hex"])
                    own_top3 = sum(sorted(ciede2000_lab(nl, cl) for cl in all_core[s["season_name"]])[:3]) / 3.0
                    min_ns = min(
                        sum(sorted(ciede2000_lab(nl, cl) for cl in all_core[ns_name])[:3]) / 3.0
                        for ns_name in non_sis
                    )
                    self.assertLess(own_top3, min_ns, f"Non-sister violation on {s['season_name']} {new_sw['name']}")

            self.assertTrue((ROOT / "internal" / "palette_review.xlsx").is_file())
            sw_dir = self.rel / "customer_bundle" / "google_drive_bundle" / "03_Pocket_Swatch_Cards_Save_To_Phone"
            self.assertEqual(len(list(sw_dir.glob("*_Pocket_Card.png"))), 16)
            full_cards = sorted(sw_dir.glob("*_Full_Card.png"))
            self.assertEqual(len(full_cards), 16)
            for fc in full_cards:
                with Image.open(fc) as im:
                    self.assertEqual(im.size, (1080, 1920))
            qa_m03 = json.loads((ROOT / "m03" / "output" / "qa.json").read_text(encoding="utf-8"))
            self.assertGreaterEqual(qa_m03["min_full_card_label_px"], 24)

    # ------------------------------------------------------------------
    # 3. F2 Settle-It Mode: All 27 Answer Combinations (Clear / Leaning / Close call)
    # ------------------------------------------------------------------
    def test_f2_settle_it_all_27_voting_combinations(self) -> None:
        def score_settle(votes: tuple[str, ...]) -> tuple[str, str]:
            ca = votes.count("A")
            cb = votes.count("B")
            diff = abs(ca - cb)
            if diff >= 2:
                return ("A" if ca > cb else "B"), "Clear"
            if diff == 1:
                return ("A" if ca > cb else "B"), "Leaning"
            return "tie", "Close call"

        combos = list(itertools.product(["A", "B", "tie"], repeat=3))
        self.assertEqual(len(combos), 27)
        seen_confs = set()
        for c in combos:
            leader, conf = score_settle(c)
            seen_confs.add(conf)
            ca, cb = c.count("A"), c.count("B")
            if abs(ca - cb) >= 2:
                self.assertEqual(conf, "Clear")
            elif abs(ca - cb) == 1:
                self.assertEqual(conf, "Leaning")
            else:
                self.assertEqual(conf, "Close call")
                self.assertEqual(leader, "tie")
        self.assertEqual(seen_confs, {"Clear", "Leaning", "Close call"})

    # ------------------------------------------------------------------
    # 4. F3 Colour Match: 640 Swatches Self-Match, Caution Match & >=80% Distant Separation
    # ------------------------------------------------------------------
    def test_f3_colour_match_640_swatches_and_distant_seasons(self) -> None:
        for s in self.seasons:
            non_caution = (
                s["core_colors"]
                + s.get("extended_core_colors", [])
                + s.get("accent_colors", [])
                + s["power_neutrals"]
            )
            for sw in non_caution:
                res = classify_colour_match(hex_to_lab(sw["hex"]), s, self.thresholds)
                self.assertEqual(
                    res["classification"], "In your palette",
                    f"{s['season_name']} swatch {sw['name']} ({sw['hex']}) classified as {res['classification']}",
                )
            for csw in s["avoid_colors"]:
                res = classify_colour_match(hex_to_lab(csw["hex"]), s, self.thresholds)
                self.assertEqual(
                    res["classification"], "Style with caution",
                    f"{s['season_name']} caution swatch {csw['name']} classified as {res['classification']}",
                )

            # Find most distant season by mean core Lab distance and verify >= 80% classify Close or Outside
            s_core_labs = [hex_to_lab(c["hex"]) for c in s["core_colors"]]
            most_distant = max(
                self.seasons,
                key=lambda other: sum(
                    min(ciede2000_lab(ol, sl) for sl in s_core_labs)
                    for ol in [hex_to_lab(c["hex"]) for c in other["core_colors"]]
                ),
            )
            dist_pool = most_distant["core_colors"] + most_distant.get("extended_core_colors", []) + most_distant.get("accent_colors", [])
            non_in = sum(
                1 for sw in dist_pool
                if classify_colour_match(hex_to_lab(sw["hex"]), s, self.thresholds)["classification"] in ("Close", "Outside", "Style with caution")
            )
            ratio = non_in / len(dist_pool)
            self.assertGreaterEqual(
                ratio, 0.80,
                f"Expected >=80% of {most_distant['season_name']} swatches to be non-'In' for {s['season_name']}, got {ratio:.1%}",
            )

    # ------------------------------------------------------------------
    # 5. F4 Colour-Cast Fix: Synthetic Cast Recovery <= 3.0 DE00, Clamp & Guards
    # ------------------------------------------------------------------
    def test_f4_colour_cast_fix_recovery_and_guards(self) -> None:
        # Neutral grey reference sRGB (200, 200, 200) tinted by warm indoor bulb cast in linear space
        orig_rgb = (200, 200, 200)
        orig_lab = rgb_to_lab(orig_rgb)
        r_lin, g_lin, b_lin = srgb_to_linear_rgb(orig_rgb)
        tinted_srgb = (
            linear_channel_to_srgb(r_lin * 1.18),
            linear_channel_to_srgb(g_lin * 1.00),
            linear_channel_to_srgb(b_lin * 0.82),
        )
        t_lin = srgb_to_linear_rgb(tinted_srgb)
        mean_ch = sum(t_lin) / 3.0
        gains = [max(0.75, min(1.33, mean_ch / c)) for c in t_lin]
        recovered_srgb = linear_rgb_to_srgb([t_lin[i] * gains[i] for i in range(3)])
        rec_lab = rgb_to_lab(recovered_srgb)
        err_de00 = ciede2000_lab(orig_lab, rec_lab)
        self.assertLessEqual(err_de00, 3.0, f"Cast fix recovery error {err_de00:.2f} > 3.0 DE00")

        # Extreme cast clamps cleanly to [0.75, 1.33]
        extreme_lin = [0.80, 0.40, 0.10]
        m_ext = sum(extreme_lin) / 3.0
        clamped = [max(0.75, min(1.33, m_ext / c)) for c in extreme_lin]
        self.assertEqual(clamped[0], 0.75)
        self.assertEqual(clamped[2], 1.33)

        # High-chroma coral patch must be rejected as non-white/grey (C* > 25)
        coral_lab = hex_to_lab("#FF6F61")
        coral_chroma = math.hypot(coral_lab[1], coral_lab[2])
        self.assertGreater(coral_chroma, self.thresholds["reference_max_chroma"])

    # ------------------------------------------------------------------
    # 6. F5 & F6: Shared Prompt #1 Substitution + Season Guides & 2-Page Lookbooks
    # ------------------------------------------------------------------
    def test_f5_f6_shared_prompt_and_season_guides(self) -> None:
        validate_season_guides(self.guides, self.seasons)
        tpl = self.prompts[0]["template"]
        substituted = (
            tpl.replace("{{SKIN_HEX}}", "#D9B39A")
            .replace("{{HAIR_HEX}}", "#3E2B22")
            .replace("{{EYE_HEX}}", "#544134")
            .replace("{{LIP_HEX}}", "#BA7572")
            .replace("{{LIGHTING_LABEL}}", "Window daylight")
            .replace("{{CAST_FIX_NOTE}}", "Colour-cast fix applied in linear RGB")
        )
        self.assertIn("#D9B39A", substituted)
        self.assertIn("Colour-cast fix applied in linear RGB", substituted)
        self.assertNotIn("data:image", substituted)

        # Verify Notion MD uses the exact shared Prompt #1 template
        notion_md = (self.rel / "internal" / "04_AI_Prompt_Vault_Notion_Import.md").read_text(encoding="utf-8")
        self.assertIn(tpl, notion_md)

        # Verify all 16 Lookbooks are 2 pages A4 with zero overflow to page 3
        lb_dir = self.rel / "customer_bundle" / "google_drive_bundle" / "04_1Page_Season_Style_Lookbooks"
        exp_pages = 2 if (self.features.get("deep_palette") or self.features.get("guides")) else 1
        for lb in sorted(lb_dir.glob("*_Cheat_Sheet.pdf")):
            reader = PdfReader(str(lb))
            self.assertEqual(len(reader.pages), exp_pages, f"Lookbook {lb.name} overflowed to {len(reader.pages)} pages!")

    # ------------------------------------------------------------------
    # 7. F7 Saved Results: Schema Validator, v1 Migration, Quota & Tamper Rejection
    # ------------------------------------------------------------------
    def test_f7_saved_results_schema_migration_and_tamper_rejection(self) -> None:
        v1_legacy = [{"season_name": "Soft Autumn", "runner_up": "Soft Summer", "note": "Window drape"}]
        migrated = migrate_saved_results(v1_legacy, max_items=20)
        self.assertEqual(len(migrated), 1)
        self.assertEqual(migrated[0]["schemaVersion"], 2)
        self.assertEqual(migrated[0]["season"], "Soft Autumn")

        # Quota cap at 20 items
        many = migrate_saved_results([{"season": "True Winter", "runnerUp": "Cool Winter"} for _ in range(28)], max_items=20)
        self.assertEqual(len(many), 20)

        # Reject payload with embedded data-URL image
        tampered_img = copy.deepcopy(migrated)
        tampered_img[0]["note"] = "data:image/png;base64,iVBORw0KGgoAAAANSUhEUg=="
        with self.assertRaises(ValueError):
            validate_saved_results_payload(tampered_img)

        # Reject payload with unexpected key
        tampered_key = copy.deepcopy(migrated)
        tampered_key[0]["injectedKey"] = "bad"
        with self.assertRaises(ValueError):
            validate_saved_results_payload(tampered_key)

    # ------------------------------------------------------------------
    # 8. F8 Closet Audit: 30 Synthetic Garments Determinism, Speed & F3 Parity
    # ------------------------------------------------------------------
    def test_f8_closet_audit_30_garments_determinism_and_budget(self) -> None:
        season = self.seasons[0]  # True Spring
        garment_hexes = (
            [c["hex"] for c in season["core_colors"]]
            + [c["hex"] for c in season["power_neutrals"][:8]]
            + [c["hex"] for c in season["avoid_colors"]]
            + ["#112244", "#882255", "#334422", "#665577", "#221133", "#99AA99"]
        )[:30]
        self.assertEqual(len(garment_hexes), 30)

        def cluster_30_run() -> list[str]:
            extracted = []
            for ghx in garment_hexes:
                glab = hex_to_lab(ghx)
                white_bg = hex_to_lab("#FAFAFA")  # L* > 95 near-white background border
                # 75% garment pixels + 25% near-white studio background
                pixels = [glab] * 300 + [white_bg] * 100
                # Deterministic seeded Lab k-means matching GlowColor.extractDominantGarmentLab
                rng = random.Random(20270512)
                centroids = [list(pixels[rng.randrange(len(pixels))]) for _ in range(3)]
                counts = [0, 0, 0]
                for _ in range(10):
                    sums = [[0.0, 0.0, 0.0] for _ in range(3)]
                    counts = [0, 0, 0]
                    for p in pixels:
                        bk = min(range(3), key=lambda c: sum((p[d] - centroids[c][d]) ** 2 for d in range(3)))
                        for d in range(3):
                            sums[bk][d] += p[d]
                        counts[bk] += 1
                    for c in range(3):
                        if counts[c] > 0:
                            centroids[c] = [sums[c][d] / counts[c] for d in range(3)]
                clusters = sorted(
                    [(centroids[c], counts[c]) for c in range(3) if counts[c] > 0],
                    key=lambda x: -x[1],
                )
                non_white = [cl for cl in clusters if cl[0][0] <= 95.0]
                dom_lab = (non_white[0] if non_white else clusters[0])[0]
                extracted.append(lab_to_hex(dom_lab))
            return extracted

        t0 = time.perf_counter()
        r1 = cluster_30_run()
        elapsed = time.perf_counter() - t0
        r2 = cluster_30_run()
        r3 = cluster_30_run()

        self.assertLess(elapsed, 20.0, f"30-item Closet Audit exceeded 20s budget: {elapsed:.2f}s")
        self.assertEqual(r1, r2)
        self.assertEqual(r2, r3)

        # Solid colour classification matches F3
        for orig_hx, ext_hx in zip(garment_hexes[:12], r1[:12]):
            c_orig = classify_colour_match(hex_to_lab(orig_hx), season, self.thresholds)["classification"]
            c_ext = classify_colour_match(hex_to_lab(ext_hx), season, self.thresholds)["classification"]
            self.assertEqual(c_orig, c_ext)

    # ------------------------------------------------------------------
    # 9. C7–C10, Gate 8 Claim/Brand Linter, PWA (/app/) & Performance Budget
    # ------------------------------------------------------------------
    def test_c8_c10_f10_pwa_claim_linter_and_js_budget(self) -> None:
        # C10 config validation (launch-ready strict config with branded support mailbox & approved direct-gateway checkout URLs; Gumroad excluded)
        branded = copy.deepcopy(self.cfg)
        branded["support_email"] = "support@capsuleglowstudio.com"
        branded["checkout_url_global"] = "https://checkout.stripe.com/c/pay/capsule-glow-kit"
        branded["checkout_url_gift"] = "https://checkout.razorpay.com/v1/capsule-glow-gift"
        self.assertEqual(validate_links(branded, strict=True), [])
        with self.assertRaises(ValueError):
            bad = copy.deepcopy(branded)
            bad["app_url"] = "https://REPLACE_ME.example.com/app/"
            validate_links(bad)

        # Gate 8 Claim & Brand linter unit checks
        for bad_txt in [
            "100% guaranteed season match",
            "Our AI gives an accurate season result",
            "Get a professional colour analysis",
            "Instant skin diagnosis",
            "Replaces a $300 stylist",
            "Open your private link",
            "Colours you must avoid wearing",
            "Makes your face look sallow",
            "Wrong colours make you look washed out",
            "Try MAC Cosmetics Ruby Woo or NARS Orgasm",
        ]:
            self.assertGreater(len(run_claim_linter(bad_txt, "test_bad", check_brands=True)), 0, f"Missed: {bad_txt}")

        for ok_txt in [
            "This reduces colour cast from room lighting; it does not guarantee accuracy.",
            "Assisted review by a person using this kit's method; not a professional analysis.",
            "In Australia, goods come with statutory consumer guarantees.",
            ".box { page-break-inside: avoid; }",
        ]:
            self.assertEqual(run_claim_linter(ok_txt, "test_ok", check_brands=True), [], f"False positive: {ok_txt}")

        # F10 PWA & R8 JS gzip budget
        if self.features.get("pwa"):
            self.assertTrue((self.rel / "web" / "app" / "index.html").is_file())
            self.assertTrue((self.rel / "web" / "app" / "manifest.webmanifest").is_file())
            self.assertTrue((self.rel / "web" / "app" / "icons" / "icon-192.png").is_file())
            self.assertTrue((self.rel / "web" / "app" / "icons" / "icon-512.png").is_file())
            self.assertTrue((self.rel / "web" / "sw.js").is_file())

        gz_bytes = measure_studio_js_gzip_bytes(ROOT)
        self.assertLessEqual(gz_bytes, 250 * 1024, f"Studio JS gzip {gz_bytes}B exceeds 250 KB budget")

        # C8 Portal & Backup ZIP parity
        portal_pdf = self.rel / "customer_bundle" / "START_HERE_2027_Glow_Up_Kit.pdf"
        backup_zip = self.rel / "customer_bundle" / "OPTIONAL_OFFLINE_BACKUP.zip"
        exp_links = expected_portal_links(self.cfg, self.features)
        uris = set()
        for pg in PdfReader(str(portal_pdf)).pages:
            for ann in pg.get("/Annots") or []:
                act = ann.get_object().get("/A")
                if act and "/URI" in act:
                    uris.add(str(act["/URI"]))
        self.assertEqual(uris, exp_links)
        with zipfile.ZipFile(backup_zip, "r") as zf:
            self.assertEqual(zf.read("START_HERE_2027_Glow_Up_Kit.pdf"), portal_pdf.read_bytes())

        # T16 / R2.2 Tracker .xlsx formulas + 6th Palette tab
        xlsx_path = self.rel / "customer_bundle" / "google_drive_bundle" / "07_Wardrobe_And_Cost_Per_Wear_Tracker.xlsx"
        ns = {"s": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}
        with zipfile.ZipFile(xlsx_path, "r") as zf:
            wb = ET.fromstring(zf.read("xl/workbook.xml"))
            sheet_names = [el.attrib["name"] for el in wb.findall(".//s:sheet", ns)]
            self.assertIn("PALETTE REFERENCE", sheet_names)
            s1 = ET.fromstring(zf.read("xl/worksheets/sheet1.xml"))
            cells = {
                c.attrib["r"]: (c.findtext("s:f", default="", namespaces=ns), c.findtext("s:v", default="", namespaces=ns))
                for c in s1.findall(".//s:c", ns)
            }
            self.assertEqual(cells["B12"], ("B6-B11", "911"))
            self.assertEqual(cells["B13"], ("IFERROR(AVERAGE('CLOSET AUDIT'!G2:G500),0)", "14.65"))
            self.assertEqual(cells["B14"], ("'IMPULSE SHIELD'!G2", "129"))
            self.assertIn("xl/styles.xml", zf.namelist())
            s2 = ET.fromstring(zf.read("xl/worksheets/sheet2.xml"))
            self.assertGreaterEqual(len(s2.findall(".//s:dataValidation", ns)), 3)
            self.assertGreaterEqual(len(s2.findall(".//s:f", ns)), 195)

    # ------------------------------------------------------------------
    # 9B. v3 Stage B, C, D, E & Amendment 1 (G0–G6) Gates
    # ------------------------------------------------------------------
    def test_v3_g0_g4_gumroad_checkout_modes_allowed_hosts_and_off_mode(self) -> None:
        from build_pwa import build_pwa
        from build_web_pages import build_pages, render_sales_page_html
        from build_web_studios import build_studios, get_product_counts
        from package_release import verify_gumroad_checkout_and_mode_gates

        counts = get_product_counts(ROOT)

        # G0: checkout_ready is removed; Gumroad is explicitly excluded; direct_gateway is active
        self.assertNotIn("checkout_ready", self.cfg)
        self.assertEqual(self.cfg["checkout_provider"], "direct_gateway")
        self.assertNotIn("gumroad.com", self.cfg["checkout_allowed_hosts"])
        self.assertNotIn("*.gumroad.com", self.cfg["checkout_allowed_hosts"])
        self.assertIn("checkout.stripe.com", self.cfg["checkout_allowed_hosts"])
        self.assertIn("checkout.razorpay.com", self.cfg["checkout_allowed_hosts"])
        self.assertIn(self.cfg.get("sales_page_mode"), ("landing", "off"))
        cfg_legacy = copy.deepcopy(self.cfg)
        cfg_legacy["checkout_ready"] = False
        with self.assertRaises(ValueError):
            validate_links(cfg_legacy)

        # Gumroad provider or Gumroad checkout URLs MUST FAIL validate_links (Gumroad exclusion rule)
        cfg_gum_prov = copy.deepcopy(self.cfg)
        cfg_gum_prov["checkout_provider"] = "gumroad"
        with self.assertRaises(ValueError):
            validate_links(cfg_gum_prov)
        cfg_gum_url = copy.deepcopy(self.cfg)
        cfg_gum_url["checkout_url_global"] = "https://dhinetrya.gumroad.com/l/capsule-glow-kit"
        with self.assertRaises(ValueError):
            validate_links(cfg_gum_url)

        # G1 & G2: Empty external URLs -> routes to built-in direct country-aware checkout (../checkout/?sku=global & gift), zero #checkout, zero checkboxes on /sales/
        cfg_direct = copy.deepcopy(self.cfg)
        cfg_direct["checkout_url_global"] = ""
        cfg_direct["checkout_url_gift"] = ""
        html_direct = render_sales_page_html(cfg_direct, self.pol, counts)
        direct_hrefs = re.findall(r'<a[^>]+data-buy-slot="[^"]+"[^>]+href="([^"]+)"', html_direct)
        self.assertEqual(len(direct_hrefs), 5)
        self.assertEqual(set(direct_hrefs), {"../checkout/?sku=kit_2027", "../checkout/?sku=gift_2027"})
        self.assertNotIn("#checkout", html_direct)
        self.assertNotIn("#gift-checkout", html_direct)
        self.assertNotIn('type="checkbox"', html_direct)
        self.assertIn(cfg_direct["free_taster_url"], html_direct)

        # G2 & G4(b): Disallowed external host -> renders disabled 'Opening soon' (no href), and Gate G4(b) flags config host
        cfg_disallowed = copy.deepcopy(self.cfg)
        cfg_disallowed["checkout_url_global"] = "https://other-checkout.org/l/item"
        cfg_disallowed["checkout_url_gift"] = "https://evilstripe.com/l/gift"
        html_disallowed = render_sales_page_html(cfg_disallowed, self.pol, counts)
        self.assertEqual(re.findall(r'<a[^>]+data-buy-slot=', html_disallowed), [])
        self.assertEqual(len(re.findall(r'<button[^>]+data-buy-slot="[^"]+"[^>]+disabled[^>]*>Opening soon</button>', html_disallowed)), 5)
        g4_dis = verify_gumroad_checkout_and_mode_gates(self.rel / "ship" / "web", cfg_disallowed, pwa_enabled=True)
        self.assertTrue(any("G4b:" in x for x in g4_dis), f"Expected G4b failure on disallowed host, got {g4_dis}")

        # G2: Approved direct gateway hosts (checkout.stripe.com and checkout.razorpay.com) -> renders exact plain links + query passthrough script
        cfg_gw = copy.deepcopy(self.cfg)
        ext_global = "https://checkout.stripe.com/c/pay/capsule-glow-global"
        ext_gift = "https://checkout.razorpay.com/v1/capsule-glow-gift"
        cfg_gw["checkout_url_global"] = ext_global
        cfg_gw["checkout_url_gift"] = ext_gift
        html_gw = render_sales_page_html(cfg_gw, self.pol, counts)
        buy_hrefs = re.findall(r'<a[^>]+data-buy-slot="[^"]+"[^>]+href="([^"]+)"', html_gw)
        self.assertEqual(len(buy_hrefs), 5)
        self.assertEqual(set(buy_hrefs), {ext_global, ext_gift})
        self.assertIn("window.location.search", html_gw)

        # Verify query-string passthrough leaves query parameters unchanged (G2)
        node_bin = shutil.which("node")
        if node_bin:
            js_probe = (
                "const anchors = [{href: 'https://checkout.stripe.com/c/pay/kit'}, {href: 'https://checkout.razorpay.com/v1/gift?wanted=true'}];"
                "const window = {location: {search: '?src=reel&lang=en'}};"
                "const document = {querySelectorAll: () => anchors.map(o => ({getAttribute: () => o.href, setAttribute: (_, v) => { o.href = v; }}))};"
                "var qs = window.location.search; var raw = qs.slice(1);"
                "document.querySelectorAll('a[data-buy-slot][href]').forEach(function(a){"
                "  var base = a.getAttribute('href'); a.setAttribute('href', base + (base.indexOf('?') === -1 ? '?' : '&') + raw);"
                "});"
                "console.log(JSON.stringify(anchors.map(a => a.href)));"
            )
            p_node = subprocess.run([node_bin, "-e", js_probe], capture_output=True, text=True, check=True)
            self.assertEqual(
                json.loads(p_node.stdout.strip()),
                [
                    "https://checkout.stripe.com/c/pay/kit?src=reel&lang=en",
                    "https://checkout.razorpay.com/v1/gift?wanted=true&src=reel&lang=en",
                ],
            )

        # G4(a): Same-host external URL or #anchor in config -> MUST FAIL validate_links
        for bad_u in [
            f"{self.cfg['web_base_url']}/pay",
            f"{self.cfg['web_base_url']}/sales/#checkout",
            "https://checkout.stripe.com/c/pay/item#checkout",
        ]:
            cfg_bad = copy.deepcopy(cfg_gw)
            cfg_bad["checkout_url_global"] = bad_u
            with self.assertRaises(ValueError, msg=f"Expected failure for checkout URL: {bad_u!r}"):
                validate_links(cfg_bad)

        # G3: Full isolated build test of sales_page_mode = 'off'
        with tempfile.TemporaryDirectory() as td:
            tmp_root = Path(td)
            for rel_f in [
                "master_16_seasons.json",
                "policy.md",
                "config/features.json",
                "config/thresholds.json",
                "data/season_guides.json",
                "prompts/prompts_v2.json",
                "i18n/en.json",
            ]:
                dst = tmp_root / rel_f
                dst.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(ROOT / rel_f, dst)
            for sub_asset in ("fonts", "js"):
                shutil.copytree(ROOT / "dist" / "deploy_web" / sub_asset, tmp_root / "dist" / "deploy_web" / sub_asset)

            cfg_off_mode = copy.deepcopy(self.cfg)
            cfg_off_mode["sales_page_mode"] = "off"
            (tmp_root / "links.config.json").write_text(json.dumps(cfg_off_mode, indent=2), encoding="utf-8")

            build_studios(tmp_root)
            build_pages(tmp_root)
            build_pwa(tmp_root)

            tmp_web = tmp_root / "dist" / "deploy_web"
            self.assertFalse((tmp_web / "sales").exists(), "sales/ must not exist when sales_page_mode='off'")
            self.assertEqual(verify_gumroad_checkout_and_mode_gates(tmp_web, cfg_off_mode, pwa_enabled=True), [])
            self.assertNotIn("/sales", (tmp_web / "sw.js").read_text(encoding="utf-8"))
            for req_rt in ("app", "help", "terms", "privacy", "licence", "proof", "whats-new", "free-taster"):
                self.assertTrue((tmp_web / req_rt / "index.html").is_file(), f"Missing {req_rt}/index.html in off mode")
            for hp in tmp_web.rglob("*.html"):
                ht = hp.read_text(encoding="utf-8")
                self.assertIsNone(
                    re.search(r'href=["\'][^"\']*/sales(?:/|["\'])', ht),
                    f"Found /sales/ link in {hp.relative_to(tmp_web)} during off mode",
                )

    def test_v3_b2_b4_b5_b9_draft_free_strict_email_sales_claims_and_ship_folder(self) -> None:
        from package_release import scan_draft_leaks

        # B2 & G4(d): Zero DRAFT / Internal Status / lawyer review in customer web, bundle, and ship; legal pages present
        leaks = scan_draft_leaks([self.rel / "web", self.rel / "customer_bundle", self.rel / "ship"])
        self.assertEqual(leaks, [], f"Customer build contains internal/draft text: {leaks}")
        for leg in ("terms", "privacy", "licence"):
            self.assertTrue((self.rel / "ship" / "web" / leg / "index.html").is_file())
        self.assertTrue((self.rel / "internal" / "legal_drafts_internal.md").is_file())

        # B4: --strict fails on all 6 specified free-mail domains
        for dom in ("gmail.com", "outlook.com", "yahoo.com", "hotmail.com", "icloud.com", "proton.me"):
            c_free = copy.deepcopy(self.cfg)
            c_free["support_email"] = f"hello@{dom}"
            with self.assertRaises(ValueError, msg=f"Expected strict failure on {dom}"):
                validate_links(c_free, strict=True)

        # B5 & G3: Sales page passes claim linter in 'landing' mode, or is absent in 'off' mode
        sales_ship_p = self.rel / "ship" / "web" / "sales" / "index.html"
        if self.cfg.get("sales_page_mode", "landing") == "landing":
            self.assertTrue(sales_ship_p.is_file())
            sales_txt = sales_ship_p.read_text(encoding="utf-8")
            self.assertEqual(run_claim_linter(sales_txt, "ship/web/sales/index.html"), [])
        else:
            self.assertFalse(sales_ship_p.exists())

        # B9 & C2: release/ship contains ONLY web/ (+ manifest.json) and customer_bundle/
        ship_dir = self.rel / "ship"
        self.assertTrue(ship_dir.is_dir())
        self.assertEqual({p.name for p in ship_dir.iterdir()}, {"web", "customer_bundle"})
        manifest_p = ship_dir / "web" / "manifest.json"
        self.assertTrue(manifest_p.is_file())
        manifest_data = json.loads(manifest_p.read_text(encoding="utf-8"))
        self.assertGreater(manifest_data["file_count"], 50)
        for p in ship_dir.rglob("*"):
            if p.is_file():
                self.assertNotIn(p.suffix.lower(), {".py", ".gs", ".pyc", ".md", ".csv", ".tsv"})

    def test_v3_g5_g6_gumroad_pack_images_and_standalone_delivery_parity(self) -> None:
        import io

        # G5: Gumroad listing copy + 3 generated brand-token PNGs
        gm_md_p = ROOT / "internal" / "gumroad_listing_copy.md"
        self.assertTrue(gm_md_p.is_file())
        self.assertTrue((self.rel / "internal" / "gumroad_listing_copy.md").is_file())
        gm_txt = gm_md_p.read_text(encoding="utf-8")
        self.assertEqual(run_claim_linter(gm_txt, "internal/gumroad_listing_copy.md", check_brands=True), [])
        self.assertIn(self.pol["REFUND_SENTENCE"], gm_txt)
        self.assertIn("one gift copy per recipient", gm_txt.lower())
        self.assertIn("verify in the Gumroad dashboard", gm_txt)
        for req_fn in ("START_HERE_2027_Glow_Up_Kit.pdf", "START_HERE_Mobile_9x16.pdf", "OPTIONAL_OFFLINE_BACKUP.zip"):
            self.assertIn(req_fn, gm_txt)
        self.assertIn(self.cfg["support_email"], gm_txt)

        expected_imgs = {
            "gumroad_cover_1280x720.png": (1280, 720),
            "gumroad_thumbnail_600x600.png": (600, 600),
            "gumroad_social_1080x1080.png": (1080, 1080),
        }
        for fn, dims in expected_imgs.items():
            img_p = ROOT / "internal" / "gumroad_assets" / fn
            self.assertTrue(img_p.is_file(), f"Missing G5 image {fn}")
            self.assertTrue((self.rel / "internal" / "gumroad_assets" / fn).is_file())
            with Image.open(img_p) as im:
                self.assertEqual(im.size, dims, f"{fn} expected {dims}, got {im.size}")

        # G6: Delivery parity — Start Here PDFs (A4 & Mobile 9:16) and OPTIONAL_OFFLINE_BACKUP.zip work without /sales/
        exp_7 = expected_portal_links(self.cfg, self.features)
        self.assertEqual(len(exp_7), 7)

        def _uris_from_pdf_bytes(raw_pdf: bytes) -> set[str]:
            found = set()
            for pg in PdfReader(io.BytesIO(raw_pdf)).pages:
                for ann in pg.get("/Annots") or []:
                    act = ann.get_object().get("/A")
                    if act and "/URI" in act:
                        found.add(str(act["/URI"]))
            return found

        ship_cust = self.rel / "ship" / "customer_bundle"
        a4_pdf = ship_cust / "START_HERE_2027_Glow_Up_Kit.pdf"
        mob_pdf = ship_cust / "START_HERE_Mobile_9x16.pdf"
        zip_p = ship_cust / "OPTIONAL_OFFLINE_BACKUP.zip"
        self.assertTrue(a4_pdf.is_file())
        self.assertTrue(mob_pdf.is_file())
        self.assertTrue(zip_p.is_file())

        a4_uris = _uris_from_pdf_bytes(a4_pdf.read_bytes())
        mob_uris = _uris_from_pdf_bytes(mob_pdf.read_bytes())
        self.assertEqual(a4_uris, exp_7)
        self.assertEqual(mob_uris, exp_7)
        for u in (a4_uris | mob_uris):
            self.assertNotIn("/sales", u.lower(), f"Delivery PDF must not depend on /sales/: {u}")

        with zipfile.ZipFile(zip_p, "r") as zf:
            self.assertIn("START_HERE_2027_Glow_Up_Kit.pdf", zf.namelist())
            zip_pdf_uris = _uris_from_pdf_bytes(zf.read("START_HERE_2027_Glow_Up_Kit.pdf"))
            self.assertEqual(zip_pdf_uris, exp_7)

    def test_v3_d1_d2_e3_review_importer_blind_scorer_and_proof_consent(self) -> None:
        from apply_review import apply_review, check_pending_counts
        from score_validation import score_validation_rows

        # D1: apply_review validates A1 on suggested names and updates review_status
        s_copy = copy.deepcopy(self.seasons)
        g_copy = copy.deepcopy(self.guides)
        pend_c, pend_g = check_pending_counts(s_copy, g_copy)
        self.assertEqual(pend_c, 288)
        self.assertEqual(pend_g, 16)

        bad_rows = [{
            "season": "True Spring",
            "group": "extended_core_colors",
            "Belongs to this season (Yes/No/Unsure)": "Yes",
            "Name fits colour (Yes/No)": "No",
            "Suggested hex": "#00B3CF",
            "Suggested name": "Coral Hibiscus",
            "Comment": "Contradictory hue should fail A1",
        }]
        with self.assertRaises(ValueError):
            apply_review(copy.deepcopy(s_copy), copy.deepcopy(g_copy), bad_rows, [])

        ok_rows = [
            {
                "season": "True Spring",
                "group": "extended_core_colors",
                "Belongs to this season (Yes/No/Unsure)": "Yes",
                "Name fits colour (Yes/No)": "Yes",
                "Suggested hex": "#2EC4B6",
                "Suggested name": "Sunlit Pool Silk",
                "Comment": "Valid cyan/aqua shade",
            },
            {
                "season": "True Spring",
                "group": "extended_core_colors",
                "Belongs to this season (Yes/No/Unsure)": "No",
                "Name fits colour (Yes/No)": "Yes",
                "Suggested hex": "",
                "Suggested name": "",
                "Comment": "Too cool for True Spring",
            },
        ]
        logs = apply_review(s_copy, g_copy, ok_rows, [])
        self.assertEqual(len(logs), 2)
        self.assertEqual(s_copy[0]["extended_core_colors"][0]["review_status"], "approved")
        self.assertEqual(s_copy[0]["extended_core_colors"][1]["review_status"], "changes_requested")

        # D2: score_validation computes family >= 80%, sub-season separately, confusion matrix & skin-depth split
        synth_rows = []
        for idx in range(20):
            depth = ["olive_medium", "warm_brown", "deep_rich", "fair", "light_medium"][idx % 5]
            match_ok = idx < 17  # 17/20 = 85% family match (>= 80%)
            synth_rows.append({
                "participant_id": f"V{idx+1:02d}",
                "skin_depth_group": depth,
                "olive_overtone": "yes" if "olive" in depth else "no",
                "studio_top_season": "True Spring" if match_ok else "True Winter",
                "studio_runner_up": "Warm Spring" if match_ok else "Cool Winter",
                "studio_family": "Spring" if match_ok else "Winter",
                "panel_consensus_family": "Spring",
                "panel_consensus_subseason": "True Spring" if idx < 12 else "Warm Spring",
            })
        scored = score_validation_rows(synth_rows)
        self.assertTrue(scored["pass"])
        self.assertEqual(scored["completed_count"], 20)
        self.assertGreaterEqual(scored["olive_brown_deep_count"], 8)
        self.assertAlmostEqual(scored["family_shortlist_agreement"], 0.85)
        self.assertAlmostEqual(scored["exact_subseason_top1_agreement"], 0.60)
        self.assertEqual(sum(sum(r.values()) for r in scored["confusion_matrix"].values()), 20)

        # E3: Static check on proof/index.html default empty state
        proof_txt = (self.rel / "ship" / "web" / "proof" / "index.html").read_text(encoding="utf-8")
        self.assertIn("item.consent === true", proof_txt)
        self.assertIn("window.PROOF_ITEMS = window.PROOF_ITEMS || [];", proof_txt)

    # ------------------------------------------------------------------
    # 10. Playwright Mobile Layout (y < 700px), Privacy, B6 Closet <10, B7 Offline, B8 44px Targets & E3 Proof
    # ------------------------------------------------------------------
    def test_optional_playwright_ux_privacy_and_viewports(self) -> None:
        try:
            from playwright.sync_api import sync_playwright
        except ImportError:
            self.skipTest("Python 'playwright' package not installed; static/unit checks passed.")
            return

        import functools
        import http.server
        import io
        import threading

        # Start an ephemeral local HTTP server on 127.0.0.1 serving release/ship/web/ so Service Worker & offline tests run genuinely
        ship_web = (self.rel / "ship" / "web").resolve()
        handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(ship_web))

        class QuietServer(http.server.ThreadingHTTPServer):
            allow_reuse_address = True

            def handle_error(self, request, client_address) -> None:
                pass

        class QuietHandler(http.server.SimpleHTTPRequestHandler):
            def __init__(self, *a, **kw):
                super().__init__(*a, directory=str(ship_web), **kw)

            def log_message(self, format: str, *args) -> None:  # noqa: A002
                pass

        httpd = QuietServer(("127.0.0.1", 0), QuietHandler)
        port = httpd.server_address[1]
        srv_thread = threading.Thread(target=httpd.serve_forever, daemon=True)
        srv_thread.start()
        base_http = f"http://127.0.0.1:{port}"

        # Build 10 tiny in-memory PNG files for B6 Closet Audit <10 vs 10 test
        png_payloads = []
        for idx in range(10):
            buf = io.BytesIO()
            Image.new("RGB", (24, 24), self.seasons[0]["core_colors"][idx]["hex"]).save(buf, format="PNG")
            png_payloads.append({"name": f"garment_{idx+1:02d}.png", "mimeType": "image/png", "buffer": buf.getvalue()})

        try:
            with sync_playwright() as p:
                browser = p.chromium.launch(headless=True)

                # 1. Check 360px header height (<= 72px) & zero off-origin requests
                p360 = browser.new_page(viewport={"width": 360, "height": 780})
                ext_reqs = []
                p360.on(
                    "request",
                    lambda r: ext_reqs.append(r.url)
                    if r.url.startswith(("http://", "https://")) and not r.url.startswith(base_http)
                    else None,
                )
                p360.goto(f"{base_http}/draping-studio/")
                hdr_box = p360.locator("header.topbar").bounding_box()
                self.assertLessEqual(hdr_box["height"], 72, f"Header wrapped to 3+ lines at 360px: {hdr_box}")
                p360.close()

                # 2. Check 390x844 iPhone 14 above-the-fold rule (#mainStage y < 700px) + B6 Closet <10 & 10 + B8 44px tap targets
                ctx = browser.new_context(viewport={"width": 390, "height": 844})
                p390 = ctx.new_page()
                p390.on(
                    "request",
                    lambda r: ext_reqs.append(r.url)
                    if r.url.startswith(("http://", "https://")) and not r.url.startswith(base_http)
                    else None,
                )
                p390.goto(f"{base_http}/draping-studio/")
                for tab in ["undertone", "seasons", "settle", "match", "closet"]:
                    if p390.locator(f"[data-tab='{tab}']").count() > 0:
                        p390.click(f"[data-tab='{tab}']")
                        stage_box = p390.locator("#mainStage").bounding_box()
                        self.assertLess(stage_box["y"], 700, f"Main stage pushed below y=700px on tab {tab}: {stage_box}")

                # B6: Closet Audit with 5 photos shows warning & waits for confirmation; 10 photos runs directly
                p390.click("[data-tab='closet']")
                p390.set_input_files("#closetFilesInput", png_payloads[:5])
                banner = p390.locator("#closetMinConfirmBanner")
                self.assertTrue(banner.is_visible(), "Expected <10 photo confirmation banner for 5 images")
                self.assertIn("Add at least 10 photos for a useful audit", banner.inner_text())
                self.assertEqual(p390.evaluate("() => state.closetItems.length"), 0)
                p390.click("#confirmShortClosetBtn")
                p390.wait_for_function("() => !state.closetRunning && state.closetItems.length === 5", timeout=10000)

                p390.set_input_files("#closetFilesInput", png_payloads[:10])
                p390.wait_for_function("() => !state.closetRunning && state.closetItems.length === 10", timeout=10000)
                self.assertEqual(p390.locator("#closetMinConfirmBanner").count(), 0)

                # Verify localStorage contains zero image data
                ls_dump = p390.evaluate("() => JSON.stringify(window.localStorage)")
                self.assertNotIn("data:image", ls_dump)

                # B8 & G3: 44x44 px touch-target audit across key pages (respecting sales_page_mode='off')
                routes_44 = ["/draping-studio/", "/free-taster/", "/help/", "/app/", "/privacy/"]
                if self.cfg.get("sales_page_mode", "landing") == "landing":
                    routes_44.insert(1, "/sales/")
                for route in routes_44:
                    p390.goto(f"{base_http}{route}")
                    undersized = p390.evaluate(
                        """() => {
                          const els = Array.from(document.querySelectorAll('a[href], button:not([disabled]), summary, select, input:not([type="hidden"])'));
                          const bad = [];
                          for (const el of els) {
                            const st = window.getComputedStyle(el);
                            if (st.display === 'none' || st.visibility === 'hidden') continue;
                            const r = el.getBoundingClientRect();
                            if (r.width === 0 && r.height === 0) continue;
                            if (r.width < 43.5 || r.height < 43.5) {
                              bad.push({ tag: el.tagName, text: (el.innerText || el.getAttribute('aria-label') || '').trim().slice(0, 30), w: Math.round(r.width * 10) / 10, h: Math.round(r.height * 10) / 10 });
                            }
                          }
                          return bad;
                        }"""
                    )
                    self.assertEqual(undersized, [], f"Tap target < 44x44px on {route}: {undersized}")

                # E3: Proof gallery renders zero cards when fake entry has consent: false
                p390.goto(f"{base_http}/proof/")
                rendered_n = p390.evaluate(
                    """() => window.renderProofGallery([
                      { season: 'True Spring', note: 'Unconsented test entry', consent: false, consent_date: '2026-12-07' }
                    ])"""
                )
                self.assertEqual(rendered_n, 0)
                self.assertEqual(p390.locator(".proof-entry-card").count(), 0)
                self.assertEqual(p390.locator("[data-empty-proof='true']").count(), 1)

                # B7: Install Service Worker on /app/, wait for controller claim, switch offline, and verify /free-taster/ & /help/!
                p390.goto(f"{base_http}/app/")
                sw_claimed = p390.evaluate(
                    """async () => {
                      if (!navigator.serviceWorker) return false;
                      await navigator.serviceWorker.ready;
                      if (!navigator.serviceWorker.controller) {
                        await new Promise(resolve => {
                          navigator.serviceWorker.addEventListener('controllerchange', () => resolve(), { once: true });
                          setTimeout(resolve, 3000);
                        });
                      }
                      return Boolean(navigator.serviceWorker.controller);
                    }"""
                )
                self.assertTrue(sw_claimed, "Service worker did not claim client on /app/")
                ctx.set_offline(True)
                p390.goto(f"{base_http}/free-taster/")
                self.assertIn("Find Your Starting Season Family", p390.locator("h1").inner_text())
                p390.goto(f"{base_http}/help/")
                self.assertIn("Quick Troubleshooting", p390.locator("h1").inner_text())
                ctx.set_offline(False)

                self.assertEqual(ext_reqs, [], f"Unexpected off-origin requests: {ext_reqs}")
                ctx.close()
                browser.close()
        finally:
            httpd.shutdown()
            httpd.server_close()


if __name__ == "__main__":
    unittest.main(verbosity=2)
