#!/usr/bin/env python3
"""Runs the Node unit tests for Viral USP Pack v1 (tests/js/viral_tools.test.js).
Fails (never skips) if Node is missing."""
from __future__ import annotations

import json
import shutil
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from package_release import run_claim_linter  # noqa: E402


class ViralToolsNodeTests(unittest.TestCase):
    def test_viral_tools_js_and_archetypes_claim_linter(self) -> None:
        node = shutil.which("node")
        self.assertIsNotNone(node, "Node.js is required to run viral_tools unit tests")
        proc = subprocess.run(
            [node, "--test", str(ROOT / "tests" / "js" / "viral_tools.test.js")],
            capture_output=True, text=True, encoding="utf-8", errors="replace", cwd=str(ROOT),
        )
        self.assertEqual(proc.returncode, 0, f"viral_tools JS tests failed:\n{proc.stdout}\n{proc.stderr}")

        arch_text = (ROOT / "data" / "passport_archetypes.json").read_text(encoding="utf-8")
        arch_data = json.loads(arch_text)
        self.assertEqual(len(arch_data), 16)
        self.assertEqual(run_claim_linter(arch_text, "data/passport_archetypes.json", check_brands=True), [])


if __name__ == "__main__":
    unittest.main(verbosity=2)
