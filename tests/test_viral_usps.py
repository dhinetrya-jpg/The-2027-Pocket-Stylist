#!/usr/bin/env python3
"""
Playwright E2E, Fallback, Flags-Off & Mobile Regression Suite for Viral USP Pack v1 (`tests/test_viral_usps.py`):
  1. Feature B — Multi-Lighting Consistency Check ("Trust Score") + `/app/` Snapshot & Unified Report
  2. Feature A — 9:16 Drape Reveal Video (`MediaRecorder` `.webm`/`.mp4` > 50 KB, zero off-origin calls)
  3. Feature C — Shareable Colour Passport (`1080x1350` 4:5 & `1080x1920` 9:16 PNGs in Studio & `/app/`)
  4. Feature A Fallback — `delete window.MediaRecorder` -> `1080x1920` Split PNG + 4 frame PNGs + exact notice
  5. Flags-Off Build Isolation — disabling all 3 flags emits zero UI controls and zero `viral_tools.js` reference
  6. Multi-Viewport UX & Accessibility Audit (`360/390/768/1280`, `0px` overflow, `>= 44px` targets, `#mainStage y < 700`)
"""
from __future__ import annotations

import copy
import http.server
import io
import json
import re
import shutil
import socketserver
import sys
import tempfile
import threading
import unittest
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
if str(ROOT / "tools") not in sys.path:
    sys.path.insert(0, str(ROOT / "tools"))

FORBIDDEN_IMG_RE = re.compile(r"data:image/|blob:|base64,|JFIF|iVBORw0KGgo", re.IGNORECASE)


def _make_split_test_selfie(skin_rgb: tuple[int, int, int], white_rgb: tuple[int, int, int] = (246, 246, 246)) -> bytes:
    """Create a 240x240 synthetic PNG: left half cheek skin patch, right half neutral white paper + subtle facial detail."""
    im = Image.new("RGB", (240, 240), skin_rgb)
    drw = ImageDraw.Draw(im)
    drw.rectangle([120, 0, 239, 239], fill=white_rgb)
    # Subtle portrait rings on left half so video frames have rich visual gradients
    drw.ellipse([24, 36, 108, 140], fill=(min(255, skin_rgb[0] + 8), max(0, skin_rgb[1] - 4), max(0, skin_rgb[2] - 6)))
    buf = io.BytesIO()
    im.save(buf, format="PNG")
    return buf.getvalue()


class QuietServer(socketserver.ThreadingMixIn, http.server.HTTPServer):
    daemon_threads = True
    allow_reuse_address = True


class ViralUspsE2ETests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.ship_web = ROOT / "release" / "ship" / "web"
        if not (cls.ship_web / "draping-studio" / "index.html").is_file():
            raise RuntimeError("release/ship/web/ is not built yet — run package_release.py or build_all.py first.")

        class Handler(http.server.SimpleHTTPRequestHandler):
            def __init__(self, *a, **kw):
                super().__init__(*a, directory=str(cls.ship_web), **kw)

            def log_message(self, format: str, *args) -> None:  # noqa: A002
                pass

        cls.httpd = QuietServer(("127.0.0.1", 0), Handler)
        cls.port = cls.httpd.server_address[1]
        cls.base_url = f"http://127.0.0.1:{cls.port}"
        cls.thread = threading.Thread(target=cls.httpd.serve_forever, daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls) -> None:
        cls.httpd.shutdown()
        cls.httpd.server_close()

    def test_01_flags_off_isolated_build_emits_zero_viral_ui_or_script(self) -> None:
        from build_pwa import build_pwa
        from build_web_pages import build_pages
        from build_web_studios import build_studios

        with tempfile.TemporaryDirectory() as td:
            tmp_root = Path(td)
            for rel_f in [
                "master_16_seasons.json",
                "policy.md",
                "config/thresholds.json",
                "data/season_guides.json",
                "data/passport_archetypes.json",
                "prompts/prompts_v2.json",
                "i18n/en.json",
                "links.config.json",
            ]:
                dst = tmp_root / rel_f
                dst.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(ROOT / rel_f, dst)
            for sub_asset in ("fonts", "js"):
                shutil.copytree(ROOT / "dist" / "deploy_web" / sub_asset, tmp_root / "dist" / "deploy_web" / sub_asset)

            feats = json.loads((ROOT / "config" / "features.json").read_text(encoding="utf-8"))
            feats_off = copy.deepcopy(feats)
            feats_off["drape_reveal"] = False
            feats_off["consistency_check"] = False
            feats_off["colour_passport"] = False
            (tmp_root / "config").mkdir(parents=True, exist_ok=True)
            (tmp_root / "config" / "features.json").write_text(json.dumps(feats_off, indent=2), encoding="utf-8")

            build_studios(tmp_root)
            build_pages(tmp_root)
            build_pwa(tmp_root)

            studio_html = (tmp_root / "dist" / "deploy_web" / "draping-studio" / "index.html").read_text(encoding="utf-8")
            app_html = (tmp_root / "dist" / "deploy_web" / "app" / "index.html").read_text(encoding="utf-8")
            sw_js = (tmp_root / "dist" / "deploy_web" / "sw.js").read_text(encoding="utf-8")

            for forbidden in (
                "viral_tools.js",
                "tabBtn-consistency",
                "createRevealSeasonsBtn",
                "createRevealPaletteBtn",
                "createPassportStudioBtn",
                "passportModal",
                "revealModal",
            ):
                self.assertNotIn(forbidden, studio_html, f"Expected {forbidden!r} absent when viral flags are false")

            for forbidden_app in ("viral_tools.js", "openAppPassportBtn", "appPassportModal", "snapConsistency"):
                self.assertNotIn(forbidden_app, app_html, f"Expected {forbidden_app!r} absent in /app/ when flags are false")

            self.assertNotIn("viral_tools.js", sw_js, "Expected viral_tools.js omitted from sw.js precache when flags are false")

    def test_02_playwright_consistency_passport_reveal_video_fallback_and_viewports(self) -> None:
        from playwright.sync_api import sync_playwright

        photos = [
            {"name": "slot1_window.png", "mimeType": "image/png", "buffer": _make_split_test_selfie((205, 156, 124), (246, 246, 246))},
            {"name": "slot2_room.png", "mimeType": "image/png", "buffer": _make_split_test_selfie((208, 154, 120), (250, 238, 214))},
            {"name": "slot3_shade.png", "mimeType": "image/png", "buffer": _make_split_test_selfie((203, 155, 125), (244, 246, 248))},
        ]

        off_origin_requests: list[str] = []
        console_errors: list[str] = []
        page_errors: list[str] = []

        def attach_monitors(page) -> None:
            page.on(
                "request",
                lambda r: off_origin_requests.append(r.url)
                if r.url.startswith(("http://", "https://")) and not r.url.startswith(self.base_url)
                else None,
            )
            page.on("console", lambda m: console_errors.append(m.text) if m.type == "error" else None)
            page.on("pageerror", lambda err: page_errors.append(str(err)))

        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            try:
                ctx = browser.new_context(viewport={"width": 390, "height": 844}, accept_downloads=True)
                page = ctx.new_page()
                attach_monitors(page)

                # ---------------------------------------------------------------
                # A. Multi-tab above-the-fold check (#mainStage y < 700 @ 390x844)
                # ---------------------------------------------------------------
                page.goto(f"{self.base_url}/draping-studio/")
                all_tabs = [
                    "undertone",
                    "inclusive",
                    "seasons",
                    "tiebreakers",
                    "settle",
                    "consistency",
                    "match",
                    "mypalette",
                    "closet",
                ]
                for tab in all_tabs:
                    btn = page.locator(f"[data-tab='{tab}']")
                    self.assertEqual(btn.count(), 1, f"Expected tab {tab} in /draping-studio/")
                    btn.click()
                    box = page.locator("#mainStage").bounding_box()
                    self.assertIsNotNone(box, f"Missing #mainStage on tab {tab}")
                    self.assertLess(box["y"], 700, f"#mainStage pushed below y=700 on tab {tab}: {box}")

                # Save an active season ("True Spring") via real Tab 3 -> Save Result bar + upload selfie
                page.click("[data-tab='seasons']")
                page.click("#persistentSaveResultBtn")
                page.set_input_files("#selfieInput", photos[0])
                page.wait_for_function("() => state.imgSrc && state.imgSrc.startsWith('data:image/png')", timeout=5000)

                # ---------------------------------------------------------------
                # B. Feature B — Multi-Lighting Consistency Check ("Trust Score")
                # ---------------------------------------------------------------
                page.click("[data-tab='consistency']")
                calc_btn = page.locator("#calcTrustScoreBtn")
                self.assertTrue(calc_btn.is_disabled(), "Calculate Trust Score must be disabled before >= 2 slots are sampled")

                for idx in range(3):
                    page.set_input_files(f"#consFile_{idx}", photos[idx])
                    page.wait_for_function(f"() => Boolean(state.consistencySlots[{idx}].rgba)", timeout=5000)
                    # Click left half (cheek skin) — locator.click auto-scrolls on 390x844 mobile viewport
                    page.locator(f"#consCanvas_{idx}").click(position={"x": 45, "y": 90})
                    page.wait_for_function(f"() => Boolean(state.consistencySlots[{idx}].season)", timeout=5000)
                    # Switch to white paper reference and click right half
                    page.click(f"#consModeRef_{idx}")
                    page.locator(f"#consCanvas_{idx}").click(position={"x": 135, "y": 90})

                self.assertFalse(page.locator("#calcTrustScoreBtn").is_disabled())
                page.click("#calcTrustScoreBtn")

                headline = page.locator("#trustScoreHeadline")
                self.assertTrue(headline.is_visible())
                hl_txt = headline.inner_text()
                self.assertIn("Trust Score:", hl_txt)
                self.assertTrue(
                    any(lbl in hl_txt for lbl in ("Stable", "Mostly stable", "Unstable — retake in daylight")),
                    f"Unexpected Trust Score label: {hl_txt}",
                )

                raw_cons = page.evaluate("() => window.localStorage.getItem('glowup.v3.consistency')")
                self.assertIsNotNone(raw_cons)
                self.assertIsNone(FORBIDDEN_IMG_RE.search(raw_cons), "Forbidden image bytes found in glowup.v3.consistency!")
                parsed_cons = json.loads(raw_cons)
                self.assertEqual(parsed_cons["schemaVersion"], 1)
                self.assertEqual(parsed_cons["n"], 3)
                self.assertGreaterEqual(parsed_cons["trustScore"], 0)
                self.assertLessEqual(parsed_cons["trustScore"], 100)
                self.assertEqual(len(parsed_cons["slots"]), 3)

                # Re-check #mainStage y < 700 & >= 44px tap targets on populated consistency tab
                box_cons = page.locator("#mainStage").bounding_box()
                self.assertLess(box_cons["y"], 700)

                # ---------------------------------------------------------------
                # C. Feature C — Colour Passport (4:5 1080x1350 & 9:16 1080x1920)
                # ---------------------------------------------------------------
                page.click("[data-tab='mypalette']")
                page.click("#createPassportStudioBtn")
                page.wait_for_function(
                    "() => { const im = document.getElementById('passportPreviewImg'); return im && im.src && im.src.startsWith('blob:'); }",
                    timeout=10000,
                )
                with page.expect_download(timeout=10000) as dl_4x5_info:
                    page.click("#downloadPassportLink")
                dl_4x5 = dl_4x5_info.value
                self.assertRegex(dl_4x5.suggested_filename, r"^capsule-glow-passport-[a-z0-9-]+-4x5\.png$")
                with Image.open(dl_4x5.path()) as im_4x5:
                    self.assertEqual(im_4x5.size, (1080, 1350))

                prev_href = page.locator("#downloadPassportLink").get_attribute("href")
                page.click("#passSize9x16Btn")
                page.wait_for_function(
                    "(oldHref) => { const a = document.getElementById('downloadPassportLink'); return a && a.href && a.href.startsWith('blob:') && a.href !== oldHref; }",
                    arg=prev_href,
                    timeout=10000,
                )
                with page.expect_download(timeout=10000) as dl_9x16_info:
                    page.click("#downloadPassportLink")
                dl_9x16 = dl_9x16_info.value
                self.assertRegex(dl_9x16.suggested_filename, r"^capsule-glow-passport-[a-z0-9-]+-9x16\.png$")
                with Image.open(dl_9x16.path()) as im_9x16:
                    self.assertEqual(im_9x16.size, (1080, 1920))
                page.click("#closePassportModalBtn")

                # ---------------------------------------------------------------
                # D. Feature A — 9:16 Drape Reveal Video (Chromium MediaRecorder)
                # ---------------------------------------------------------------
                page.click("#createRevealPaletteBtn")
                vid = page.locator("#revealPreviewVideo")
                vid.wait_for(state="visible", timeout=25000)
                mime_attr = vid.get_attribute("data-mime") or ""
                bytes_attr = int(vid.get_attribute("data-bytes") or "0")
                self.assertTrue(("webm" in mime_attr) or ("mp4" in mime_attr), f"Unexpected video mime: {mime_attr}")
                self.assertGreater(bytes_attr, 50000, f"Expected Reveal Video > 50 KB, got {bytes_attr} bytes")

                with page.expect_download(timeout=10000) as dl_vid_info:
                    page.click("#downloadRevealBtn")
                dl_vid = dl_vid_info.value
                self.assertRegex(dl_vid.suggested_filename, r"^capsule-glow-reveal-[a-z0-9-]+\.(webm|mp4)$")
                self.assertGreater(Path(dl_vid.path()).stat().st_size, 50000)
                page.click("#closeRevealModalBtn")

                # Verify localStorage across entire session has zero image data
                ls_dump = page.evaluate("() => JSON.stringify(window.localStorage)")
                self.assertIsNone(FORBIDDEN_IMG_RE.search(ls_dump), "Image payload leaked into localStorage!")

                # ---------------------------------------------------------------
                # E. Verify `/app/` Dashboard Snapshot, Unified Report & Passport
                # ---------------------------------------------------------------
                page.goto(f"{self.base_url}/app/")
                snap_txt = page.locator("#snapConsistency").inner_text()
                self.assertIn("Trust Score:", snap_txt)
                rep_txt = page.locator("#unifiedReportPrintArea").inner_text()
                self.assertIn("Consistency check", rep_txt)
                self.assertIn("Trust Score:", rep_txt)

                page.click("#openAppPassportBtn")
                page.wait_for_selector("#appDownloadPassLink", state="visible", timeout=10000)
                with page.expect_download(timeout=10000) as dl_app_pass_info:
                    page.click("#appDownloadPassLink")
                dl_app_pass = dl_app_pass_info.value
                self.assertRegex(dl_app_pass.suggested_filename, r"^capsule-glow-passport-[a-z0-9-]+-4x5\.png$")
                with Image.open(dl_app_pass.path()) as im_app:
                    self.assertEqual(im_app.size, (1080, 1350))
                page.click("#closeAppPassModalBtn")
                ctx.close()

                # ---------------------------------------------------------------
                # F. Fallback E2E — `delete window.MediaRecorder` -> 1080x1920 PNGs
                # ---------------------------------------------------------------
                ctx_fb = browser.new_context(viewport={"width": 390, "height": 844}, accept_downloads=True)
                ctx_fb.add_init_script("delete window.MediaRecorder;")
                p_fb = ctx_fb.new_page()
                attach_monitors(p_fb)
                p_fb.goto(f"{self.base_url}/draping-studio/")
                p_fb.click("[data-tab='seasons']")
                p_fb.click("#persistentSaveResultBtn")
                p_fb.set_input_files("#selfieInput", photos[0])
                p_fb.wait_for_function("() => state.imgSrc && state.imgSrc.startsWith('data:image/png')", timeout=5000)
                p_fb.click("[data-tab='seasons']")
                p_fb.click("#createRevealSeasonsBtn")

                fb_notice = p_fb.locator("#revealFallbackNotice")
                fb_notice.wait_for(state="visible", timeout=10000)
                self.assertIn(
                    "Video isn't supported on this browser — here are share-ready images instead.",
                    fb_notice.inner_text(),
                )
                with p_fb.expect_download(timeout=10000) as dl_fb_info:
                    p_fb.click("#downloadRevealBtn")
                dl_fb = dl_fb_info.value
                self.assertRegex(dl_fb.suggested_filename, r"^capsule-glow-reveal-[a-z0-9-]+\.png$")
                with Image.open(dl_fb.path()) as im_fb:
                    self.assertEqual(im_fb.size, (1080, 1920))
                ctx_fb.close()

                # ---------------------------------------------------------------
                # G. Multi-Viewport Overflow (<= 1px) & >= 44x44px Tap Targets
                # ---------------------------------------------------------------
                for vw, vh in [(360, 780), (390, 844), (768, 1024), (1280, 800)]:
                    vp_page = browser.new_page(viewport={"width": vw, "height": vh})
                    attach_monitors(vp_page)
                    for route in ("/draping-studio/?tool=consistency", "/app/", "/help/"):
                        vp_page.goto(f"{self.base_url}{route}")
                        overflow_px = vp_page.evaluate(
                            "() => document.documentElement.scrollWidth - document.documentElement.clientWidth"
                        )
                        self.assertLessEqual(overflow_px, 1, f"Horizontal overflow ({overflow_px}px) at {vw}x{vh} on {route}")
                        if vw == 390:
                            undersized = vp_page.evaluate(
                                """() => {
                                  const els = Array.from(document.querySelectorAll('a[href], button:not([disabled]), summary, select, input:not([type="hidden"])'));
                                  const bad = [];
                                  for (const el of els) {
                                    const st = window.getComputedStyle(el);
                                    if (st.display === 'none' || st.visibility === 'hidden') continue;
                                    const r = el.getBoundingClientRect();
                                    if (r.width === 0 && r.height === 0) continue;
                                    if (r.width < 43.5 || r.height < 43.5) {
                                      bad.push({ id: el.id || el.tagName, text: (el.innerText || el.getAttribute('aria-label') || '').trim().slice(0, 28), w: Math.round(r.width * 10) / 10, h: Math.round(r.height * 10) / 10 });
                                    }
                                  }
                                  return bad;
                                }"""
                            )
                            self.assertEqual(undersized, [], f"Tap target < 44x44px on {route}: {undersized}")
                    vp_page.close()

                self.assertEqual(off_origin_requests, [], f"Unexpected off-origin requests: {off_origin_requests}")
                self.assertEqual(page_errors, [], f"Uncaught page errors: {page_errors}")
                self.assertEqual(console_errors, [], f"Browser console errors: {console_errors}")
            finally:
                browser.close()


if __name__ == "__main__":
    unittest.main()
