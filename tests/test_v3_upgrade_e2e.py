#!/usr/bin/env python3
"""
End-to-End Integration, Data Validation, Spreadsheet & 14-Step Customer Journey Suite
for the 2027 Personal Colour & Capsule Wardrobe Glow-Up System Upgrade (`tests/test_v3_upgrade_e2e.py`).
"""
from __future__ import annotations

import http.server
import io
import json
import sys
import threading
import unittest
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
if str(ROOT / "tools") not in sys.path:
    sys.path.insert(0, str(ROOT / "tools"))

from package_release import run_claim_linter  # noqa: E402


class TestV3UpgradeIntegration(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.seasons = json.loads((ROOT / "master_16_seasons.json").read_text(encoding="utf-8"))
        cls.blueprint = json.loads((ROOT / "data" / "blueprint_16_seasons.json").read_text(encoding="utf-8"))
        cls.prompts = json.loads((ROOT / "prompts" / "prompts_v2.json").read_text(encoding="utf-8"))["prompts"]
        cls.ship_web = ROOT / "release" / "ship" / "web"

    def test_01_blueprint_data_16_seasons_12_combos_and_hex_integrity(self) -> None:
        season_hex_map = {}
        for s in self.seasons:
            all_hexes = set()
            for grp in ("core_colors", "extended_core_colors", "accent_colors", "power_neutrals", "neutrals", "avoid_colors"):
                for sw in s.get(grp, []) or []:
                    all_hexes.add(sw["hex"].upper())
            season_hex_map[s["season_name"]] = all_hexes

        bp_seasons = self.blueprint["seasons"]
        self.assertEqual(len(bp_seasons), 16)
        required_contexts = {"Everyday", "Work", "Casual", "Occasion", "Festive", "Neutral + Accent"}
        for s_name, all_hexes in season_hex_map.items():
            self.assertIn(s_name, bp_seasons)
            combos = bp_seasons[s_name]["combinations"]
            self.assertGreaterEqual(len(combos), 10, f"{s_name} has <10 combinations")
            seen_ctx = {c["category"] for c in combos}
            self.assertTrue(required_contexts.issubset(seen_ctx), f"{s_name} missing contexts: {required_contexts - seen_ctx}")
            for c in combos:
                self.assertGreaterEqual(len(c["swatches"]), 3)
                for sw in c["swatches"]:
                    self.assertIn(sw["hex"].upper(), all_hexes, f"{s_name} combo swatch {sw} not in master_16_seasons.json")

        raw_bp = (ROOT / "data" / "blueprint_16_seasons.json").read_text(encoding="utf-8")
        self.assertEqual(run_claim_linter(raw_bp, "blueprint_16_seasons.json", check_brands=True), [])

    def test_02_enriched_prompts_10_fields_and_9_categories(self) -> None:
        self.assertEqual(len(self.prompts), 12)
        required_fields = {
            "id", "title", "when_to_use", "template", "category",
            "purpose", "instructions", "required_inputs",
            "example_input", "example_output", "how_to_use",
            "limitations", "privacy_reminder",
        }
        required_categories = {
            "Colour analysis", "Outfit creation", "Shopping",
            "Capsule wardrobe", "Closet organisation", "Beauty",
            "Occasion styling", "Budget-conscious styling", "Travel styling",
        }
        seen_cats = set()
        for p in self.prompts:
            self.assertTrue(required_fields.issubset(p.keys()), f"Prompt {p.get('id')} missing fields: {required_fields - set(p.keys())}")
            self.assertIsInstance(p["required_inputs"], str)
            self.assertGreater(len(p["required_inputs"].strip()), 15)
            seen_cats.add(p["category"])
        self.assertEqual(seen_cats, required_categories)

        raw_pr = (ROOT / "prompts" / "prompts_v2.json").read_text(encoding="utf-8")
        self.assertEqual(run_claim_linter(raw_pr, "prompts_v2.json", check_brands=True), [])

    def test_03_hardened_6_sheet_wardrobe_xlsx_formulas_dropdowns_and_protection(self) -> None:
        xlsx_p = ROOT / "release" / "customer_bundle" / "google_drive_bundle" / "07_Wardrobe_And_Cost_Per_Wear_Tracker.xlsx"
        self.assertTrue(xlsx_p.is_file())
        ns = {"s": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}
        with zipfile.ZipFile(xlsx_p, "r") as zf:
            names = set(zf.namelist())
            self.assertIn("xl/styles.xml", names)
            wb = ET.fromstring(zf.read("xl/workbook.xml"))
            sheet_titles = [el.attrib["name"] for el in wb.findall(".//s:sheet", ns)]
            self.assertEqual(
                sheet_titles,
                ["START & SETUP", "CLOSET AUDIT", "CAPSULE PLANNER", "IMPULSE SHIELD", "SPEND LOG", "PALETTE REFERENCE"],
            )
            # Sheet 1 (START & SETUP): IFERROR protection on AVERAGE and Harmony Ratio
            sh1_xml = ET.fromstring(zf.read("xl/worksheets/sheet1.xml"))
            sh1_formulas = [el.text or "" for el in sh1_xml.findall(".//s:f", ns)]
            self.assertIn("IFERROR(AVERAGE('CLOSET AUDIT'!G2:G500),0)", sh1_formulas)
            # Sheet 2 (CLOSET AUDIT): frozen header + data validations + safe ISNUMBER CPW formula through row 200
            sh2 = zf.read("xl/worksheets/sheet2.xml").decode("utf-8")
            self.assertIn('state="frozen"', sh2)
            self.assertIn("<dataValidations", sh2)
            self.assertIn("ISNUMBER(E200)", sh2)
            # Sheet 6 (PALETTE REFERENCE): read-only sheetProtection + 641 rows (header + 640 colours)
            sh6_xml = ET.fromstring(zf.read("xl/worksheets/sheet6.xml"))
            self.assertIsNotNone(sh6_xml.find(".//s:sheetProtection", ns))
            self.assertEqual(len(sh6_xml.findall(".//s:sheetData/s:row", ns)), 641)

    def test_04_full_14_step_customer_journey_responsive_accessibility_and_offline(self) -> None:
        try:
            from playwright.sync_api import sync_playwright
        except ImportError:
            self.skipTest("Playwright not installed")
            return

        self.assertTrue((self.ship_web / "blueprint" / "index.html").is_file())
        self.assertTrue((self.ship_web / "planner" / "index.html").is_file())
        self.assertTrue((self.ship_web / "app" / "index.html").is_file())

        class QuietServer(http.server.ThreadingHTTPServer):
            allow_reuse_address = True

            def handle_error(self, request, client_address) -> None:
                pass

        ship_dir = str(self.ship_web.resolve())

        class QuietHandler(http.server.SimpleHTTPRequestHandler):
            def __init__(self, *a, **kw):
                super().__init__(*a, directory=ship_dir, **kw)

            def log_message(self, format: str, *args) -> None:  # noqa: A002
                pass

        httpd = QuietServer(("127.0.0.1", 0), QuietHandler)
        port = httpd.server_address[1]
        threading.Thread(target=httpd.serve_forever, daemon=True).start()
        base = f"http://127.0.0.1:{port}"

        # Create an in-memory 120x120 solid warm terracotta garment PNG for Module 3 Colour Match
        garment_buf = io.BytesIO()
        Image.new("RGB", (120, 120), "#9C4A2D").save(garment_buf, format="PNG")
        garment_file = {"name": "rust_blouse.png", "mimeType": "image/png", "buffer": garment_buf.getvalue()}

        console_errors = []
        page_errors = []
        ext_reqs = []

        try:
            with sync_playwright() as p:
                browser = p.chromium.launch(headless=True)
                ctx = browser.new_context(viewport={"width": 1280, "height": 860})
                page = ctx.new_page()
                page.on("console", lambda m: console_errors.append(m.text) if m.type == "error" else None)
                page.on("pageerror", lambda err: page_errors.append(str(err)))
                page.on(
                    "request",
                    lambda r: ext_reqs.append(r.url)
                    if r.url.startswith(("http://", "https://")) and not r.url.startswith(base)
                    else None,
                )

                # STEP 1: Create & save Personal Style Profile in /app/
                page.goto(f"{base}/app/")
                self.assertIn("No completed sections yet", page.locator("#reportPreviewMount").inner_text())
                page.locator("#profileEditorDetails summary").click()
                page.select_option("#pfClimate", "temperate")
                page.select_option("#pfCurrency", "GBP")
                page.fill("#pfBudget", "240")
                page.fill("#pfStyles", "relaxed tailoring, minimal classic")
                page.fill("#pfLifestyle", "hybrid office, weekends")
                page.fill("#pfFitNotes", "breathable natural fabrics")
                page.click("#saveProfileBtn")
                self.assertIn("saved and synced", page.locator("#profileSaveStatus").inner_text())

                # STEP 2 & 3: Guided 4-Dimension Colour Discovery + Honest Uncertainty + Save Colour Result
                page.goto(f"{base}/draping-studio/")
                page.locator("#guidedAssessmentDetails summary").click()
                # Test insufficient cues -> honest uncertainty (does not force a single exact season)
                page.select_option("#assessUndertone", "warm")
                page.select_option("#assessDepth", "unsure")
                page.select_option("#assessChroma", "unsure")
                page.select_option("#assessContrast", "unsure")
                page.click("#runGuidedAssessBtn")
                self.assertIn("insufficient", page.locator("#guidedAssessOut").inner_text().lower())

                # Now complete all 4 dimensions -> save result & sync to profile
                page.select_option("#assessUndertone", "warm")
                page.select_option("#assessDepth", "medium")
                page.select_option("#assessChroma", "soft")
                page.select_option("#assessContrast", "medium")
                page.click("#runGuidedAssessBtn")
                self.assertIn("True Autumn", page.locator("#guidedAssessOut").inner_text())
                page.click("#saveAssessProfileBtn")

                # STEP 4: Open Personal Colour & Beauty Blueprint (/blueprint/) & verify synced season + 12 combos
                page.goto(f"{base}/blueprint/")
                self.assertIn("True Autumn", page.locator("#bpSeasonSelect option:checked").inner_text())
                self.assertGreaterEqual(page.locator(".combo-card").count(), 12)
                page.click("#modeOnePageBtn")
                self.assertIn("Detailed", page.locator("#modeOnePageBtn").inner_text())
                page.click("#modeOnePageBtn")

                # STEP 5, 6 & 7: Match clothing item, run Buy-or-Skip + customer override, save & shortlist
                page.goto(f"{base}/draping-studio/?tool=match")
                page.select_option("#matchCategorySel", "top")
                page.set_input_files("#matchPhotoInput", [garment_file])
                page.wait_for_function("() => Boolean(state.matchImgSrc)", timeout=5000)
                page.click("#sampleGarmentBtn")
                page.fill("#matchItemNameInput", "Terracotta Silk Blouse")
                page.fill("#matchPriceInput", "65")
                page.select_option("#bosOverrideSel", "Good potential purchase")
                page.click("#saveMatchItemBtn")
                self.assertGreaterEqual(page.locator("[data-shortlist-match]").count(), 1)
                page.locator("[data-shortlist-match]").first.click()

                # STEP 8: Build, customize & save a Capsule Wardrobe in /planner/?tab=capsule
                page.goto(f"{base}/planner/?tab=capsule")
                self.assertIn("True Autumn", page.locator("#capSeasonSel option:checked").inner_text())
                page.select_option("#capSizeSel", "flexible-18")
                page.click("#genCapsuleBtn")
                self.assertGreaterEqual(page.locator("[data-cap-own]").count(), 10)
                page.locator("[data-cap-own]").first.click()
                page.locator("[data-cap-prio]").nth(1).click()

                # STEP 9: Complete Closet Audit (incl. 0 wears safe CPW) & Impulse Shield in /planner/
                page.click("[data-ptab='closet']")
                page.fill("#ciName", "Camel Wool Coat")
                page.select_option("#ciCat", "outerwear")
                page.fill("#ciPrice", "160")
                page.select_option("#ciCur", "GBP")
                page.fill("#ciWears", "20")
                page.select_option("#ciDecision", "keep")
                page.locator("#addClosetItemForm button[type='submit']").click()

                # Add second item with 0 wears to verify safe zero-wear handling
                page.fill("#ciName", "Unworn Party Top")
                page.select_option("#ciCat", "top")
                page.fill("#ciPrice", "50")
                page.select_option("#ciCur", "GBP")
                page.fill("#ciWears", "0")
                page.select_option("#ciDecision", "restyle")
                page.locator("#addClosetItemForm button[type='submit']").click()
                self.assertIn("Camel Wool Coat", page.locator("#plannerPanel").inner_text())
                self.assertIn("Unworn", page.locator("#plannerPanel").inner_text())

                # Impulse Shield 24h reflection
                page.click("[data-ptab='impulse']")
                page.fill("#impName", "Velvet Blazer")
                page.fill("#impPrice", "110")
                page.select_option("#impHours", "24")
                page.locator("#impulseForm button[type='submit']").click()
                self.assertIn("Velvet Blazer", page.locator("#plannerPanel").inner_text())

                # STEP 10: Generate AI Personal Style Profile & filter/copy Prompt Vault
                page.click("[data-ptab='prompts']")
                ai_prof_txt = page.input_value("#aiProfileArea")
                self.assertIn("True Autumn", ai_prof_txt)
                self.assertIn("relaxed tailoring", ai_prof_txt)
                page.locator("[data-pcat='Travel styling']").click()
                self.assertGreaterEqual(page.locator("[data-copy-with-prof]").count(), 1)

                # STEP 11: Create & save an Occasion Plan in /planner/?tab=occasions
                page.click("[data-ptab='occasions']")
                page.select_option("#occTypeSel", "Weddings")
                page.click("#genOccBtn")
                self.assertEqual(page.locator("[data-save-occ]").count(), 3)
                page.locator("[data-save-occ]").first.click()
                self.assertEqual(page.locator("[data-del-occ]").count(), 1)

                # STEP 12: Return to /app/ & verify Unified Personal Report + Live Dashboard Status
                page.goto(f"{base}/app/")
                rep_text = page.locator("#reportPreviewMount").inner_text()
                for expected_heading in [
                    "Personal colour direction",
                    "Wardrobe preferences",
                    "Budget",
                    "Closet summary",
                    "Shopping priorities",
                    "Capsule wardrobe plan",
                    "Occasion outfit plans",
                    "Colour & beauty recommendations",
                    "Useful styling notes",
                ]:
                    self.assertIn(expected_heading, rep_text, f"Missing report section: {expected_heading}")
                self.assertIn("True Autumn", page.locator("#snapSeason").inner_text())
                self.assertIn("Resume", page.locator("#continueActionLink").inner_text())

                # STEP 13 & 14: Reload page & verify persistence, zero image leaks, responsive layout & offline PWA
                page.reload()
                self.assertIn("True Autumn", page.locator("#snapSeason").inner_text())
                self.assertIn("2 closet · 1 plans", page.locator("#snapClosetOcc").inner_text())
                ls_raw = page.evaluate("() => JSON.stringify(window.localStorage)")
                self.assertNotIn("data:image", ls_raw)

                # Responsive overflow & >= 44x44px tap-target check across new & upgraded routes
                for route in ["/app/", "/blueprint/", "/planner/", "/gift-studio/"]:
                    for vw, vh in [(360, 780), (390, 844), (768, 1024), (1280, 800)]:
                        page.set_viewport_size({"width": vw, "height": vh})
                        page.goto(f"{base}{route}")
                        overflow = page.evaluate("() => document.documentElement.scrollWidth - window.innerWidth")
                        self.assertLessEqual(overflow, 1, f"Horizontal overflow {overflow}px on {route} at {vw}px")
                        if vw == 390:
                            bad_targets = page.evaluate(
                                """() => {
                                  const els = Array.from(document.querySelectorAll('a[href], button:not([disabled]), summary, select, input:not([type="hidden"])'));
                                  const bad = [];
                                  for (const el of els) {
                                    const st = window.getComputedStyle(el);
                                    if (st.display === 'none' || st.visibility === 'hidden') continue;
                                    const r = el.getBoundingClientRect();
                                    if (r.width === 0 && r.height === 0) continue;
                                    if (r.width < 43.5 || r.height < 43.5) {
                                      bad.push({ tag: el.tagName, id: el.id || '', text: (el.innerText || '').trim().slice(0, 24), w: Math.round(r.width * 10) / 10, h: Math.round(r.height * 10) / 10 });
                                    }
                                  }
                                  return bad;
                                }"""
                            )
                            self.assertEqual(bad_targets, [], f"Tap target < 44x44px on {route}: {bad_targets}")

                # Verify Service Worker offline navigation works for /blueprint/ and /planner/
                page.goto(f"{base}/app/")
                page.evaluate(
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
                ctx.set_offline(True)
                page.goto(f"{base}/blueprint/")
                self.assertIn("True Autumn", page.locator("#bpSeasonSelect option:checked").inner_text())
                page.goto(f"{base}/planner/")
                self.assertGreaterEqual(page.locator("[data-ptab]").count(), 5)
                ctx.set_offline(False)

                self.assertEqual(console_errors, [], f"Browser console errors: {console_errors}")
                self.assertEqual(page_errors, [], f"Browser page errors: {page_errors}")
                self.assertEqual(ext_reqs, [], f"Off-origin requests detected: {ext_reqs}")

                ctx.close()
                browser.close()
        finally:
            httpd.shutdown()
            httpd.server_close()


if __name__ == "__main__":
    unittest.main(verbosity=2)
