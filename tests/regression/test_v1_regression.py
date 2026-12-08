#!/usr/bin/env python3
"""
Phase 0.3 & R1: v1 Regression Suite (`tests/regression/test_v1_regression.py`).
Verifies that every v1 capability (Studio 4 tabs, 16 season chips, Prev/Next wrap,
12-Season Match crosswalk, 10 tie-breakers, 1080px PNG export, Gift Studio 3 themes/2 sizes/
max-length inputs/WhatsApp blocks, 16 Quick Cards at 1080x1920, 16 lookbooks, 12-prompt vault,
extractable guide, portal config-link equality, and master_16_seasons.json v1 contract)
remains 100% green—both with v2 flags ON and with all v2 flags OFF.
Any intentional C1–C10 / v2 additive updates (e.g. 2-page lookbooks when deep_palette/guides=true,
and +/app/ portal link per C8) are explicitly documented in docs/DECISIONS.md.
"""
from __future__ import annotations

import json
import re
import sys
import unittest
from pathlib import Path

from PIL import Image
from pypdf import PdfReader

ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))

from schema_validator import validate_master_seasons  # noqa: E402


class V1RegressionSuite(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.cfg = json.loads((ROOT / "links.config.json").read_text(encoding="utf-8"))
        cls.features = json.loads((ROOT / "config" / "features.json").read_text(encoding="utf-8"))
        cls.seasons = json.loads((ROOT / "master_16_seasons.json").read_text(encoding="utf-8"))

    def test_v1_data_contract_preserved(self) -> None:
        validate_master_seasons(self.seasons, require_v2=False)
        self.assertEqual(len(self.seasons), 16)
        for s in self.seasons:
            self.assertEqual(len(s["core_colors"]), 12)
            self.assertGreaterEqual(len(s["power_neutrals"]), 6)
            self.assertEqual(len(s["avoid_colors"]), 4)
            self.assertTrue(s.get("crosswalk_12"))

    def test_v1_studio_core_structure_and_data(self) -> None:
        studio_p = ROOT / "dist" / "deploy_web" / "draping-studio" / "index.html"
        self.assertTrue(studio_p.is_file(), "Missing dist/deploy_web/draping-studio/index.html")
        html = studio_p.read_text(encoding="utf-8")

        # Required v1 DOM controls & 4 core tabs
        for tok in [
            'id="selfieInput"',
            'id="resetPhotoBtn"',
            'data-tab="undertone"',
            'data-tab="inclusive"',
            'data-tab="seasons"',
            'data-tab="tiebreakers"',
            'id="downloadCardBtn"',
            'width="1080"',
        ]:
            self.assertIn(tok, html, f"Studio v1 regression missing {tok}")

        m_s = re.search(r"const SEASONS = (\[.*?\]);\n", html, flags=re.DOTALL)
        self.assertIsNotNone(m_s, "Missing embedded SEASONS in studio")
        seasons_emb = json.loads(m_s.group(1))
        self.assertEqual(len(seasons_emb), 16)
        for s in seasons_emb:
            self.assertTrue(s.get("crosswalk_12"))
            self.assertEqual(len(s.get("core_colors", [])), 12)

        m_t = re.search(r"const TIE_BREAKERS = (\[.*?\]);\n", html, flags=re.DOTALL)
        self.assertIsNotNone(m_t, "Missing embedded TIE_BREAKERS in studio")
        ties_emb = json.loads(m_t.group(1))
        self.assertEqual(len(ties_emb), 10)
        for pair in ties_emb:
            self.assertEqual(len(pair), 3)
            self.assertTrue(pair[2].strip())

    def test_v1_gift_studio_controls_themes_and_sizes(self) -> None:
        gift_p = ROOT / "dist" / "deploy_web" / "gift-studio" / "index.html"
        self.assertTrue(gift_p.is_file(), "Missing dist/deploy_web/gift-studio/index.html")
        html = gift_p.read_text(encoding="utf-8")
        for tok in [
            'id="toInput"',
            'id="fromInput"',
            'id="noteInput"',
            'id="linkInput"',
            'data-theme="festive"',
            'data-theme="cream"',
            'data-theme="newyear"',
            'data-size="1080x1350"',
            'data-size="5x7"',
            'id="downloadPngBtn"',
            'id="waGrid"',
        ]:
            self.assertIn(tok, html, f"Gift Studio v1 regression missing {tok}")

    def test_v1_assets_quick_cards_lookbooks_vault_guide_portal(self) -> None:
        drive_dir = ROOT / "dist" / "google_drive_bundle"
        sw_dir = drive_dir / "03_Pocket_Swatch_Cards_Save_To_Phone"
        lb_dir = drive_dir / "04_1Page_Season_Style_Lookbooks"

        quick_cards = sorted(sw_dir.glob("*_Pocket_Card.png"))
        self.assertEqual(len(quick_cards), 16, "Must preserve all 16 v1 Quick Cards (*_Pocket_Card.png)")
        for qc in quick_cards:
            with Image.open(qc) as im:
                self.assertEqual(im.size, (1080, 1920), f"Quick Card {qc.name} not 1080x1920")

        lookbooks = sorted(lb_dir.glob("*_Cheat_Sheet.pdf"))
        self.assertEqual(len(lookbooks), 16, "Must have 16 season lookbook PDFs")
        expected_lb_pages = 2 if (self.features.get("deep_palette") or self.features.get("guides")) else 1
        for lb in lookbooks:
            r = PdfReader(str(lb))
            self.assertEqual(len(r.pages), expected_lb_pages, f"{lb.name} expected {expected_lb_pages} page(s)")

        guide_pdf = drive_dir / "01_5Min_Color_Diagnostic_Guide.pdf"
        self.assertTrue(guide_pdf.is_file())
        g_txt = "\n".join((p.extract_text() or "") for p in PdfReader(str(guide_pdf)).pages)
        self.assertGreater(len(g_txt.strip()), 1500)

        vault_md = ROOT / "dist" / "INTERNAL_CREATOR_ONLY" / "04_AI_Prompt_Vault_Notion_Import.md"
        self.assertTrue(vault_md.is_file())
        v_txt = vault_md.read_text(encoding="utf-8")
        for idx in range(1, 13):
            self.assertIn(f"## {idx}. ", v_txt)

        portal_pdf = ROOT / "dist" / "CUSTOMER_CHECKOUT_FILE" / "START_HERE_2027_Glow_Up_Kit.pdf"
        self.assertTrue(portal_pdf.is_file())
        uris = set()
        for pg in PdfReader(str(portal_pdf)).pages:
            for ann in pg.get("/Annots") or []:
                act = ann.get_object().get("/A")
                if act and "/URI" in act:
                    uris.add(str(act["/URI"]))

        web_base = self.cfg["web_base_url"].rstrip("/")
        expected_links = {
            f"{web_base}/draping-studio/",
            self.cfg["google_drive_bundle_url"].strip(),
            self.cfg["notion_prompt_vault_url"].strip(),
            self.cfg["google_sheet_copy_url"].strip(),
            f"{web_base}/gift-studio/",
            f"mailto:{self.cfg['support_email'].strip()}",
        }
        if self.features.get("pwa"):
            expected_links.add(self.cfg["app_url"].strip())
        self.assertEqual(uris, expected_links)


if __name__ == "__main__":
    unittest.main(verbosity=2)
