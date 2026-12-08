#!/usr/bin/env python3
"""Runs the Node unit tests for the shared data service (tests/js/shared_store.test.js).
Fails (never skips) if Node is missing, so the check cannot be silently dropped."""
from __future__ import annotations

import shutil
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


class SharedStoreNodeTests(unittest.TestCase):
    def test_shared_store_js_unit_tests(self) -> None:
        node = shutil.which("node")
        self.assertIsNotNone(node, "Node.js is required to run shared_store unit tests")
        proc = subprocess.run(
            [node, "--test", str(ROOT / "tests" / "js" / "shared_store.test.js")],
            capture_output=True, text=True, encoding="utf-8", errors="replace", cwd=str(ROOT),
        )
        self.assertEqual(proc.returncode, 0, f"shared_store JS tests failed:\n{proc.stdout}\n{proc.stderr}")


if __name__ == "__main__":
    unittest.main(verbosity=2)
