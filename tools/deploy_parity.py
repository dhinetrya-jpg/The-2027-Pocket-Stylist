#!/usr/bin/env python3
"""
Stage C (C2): Live Deployment Parity Verifier (`tools/deploy_parity.py`).
Given a live `--base-url` (defaults to `web_base_url` in `links.config.json`) and
`release/ship/web/manifest.json` (`path`, `size`, `sha256`), fetches every listed file
from the live origin and compares byte size and SHA-256 digest. Also checks remote
`manifest.json` (if deployed) to report any extra files on the remote deploy.
Exits with code 1 on any missing, different, or extra file.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
import urllib.error
import urllib.request
from pathlib import Path
from typing import Dict, List

ROOT = Path(__file__).resolve().parent.parent
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/125.0.0.0 Safari/537.36"


def fetch_bytes(url: str, timeout_s: int = 15) -> bytes | None:
    req = urllib.request.Request(url, method="GET", headers={"User-Agent": UA, "Accept-Encoding": "identity"})
    try:
        with urllib.request.urlopen(req, timeout=timeout_s) as resp:
            if resp.status != 200:
                return None
            return resp.read()
    except Exception:
        return None


def compare_deployment(base_url: str, manifest_path: Path, timeout_s: int = 15) -> Dict[str, List[str]]:
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    local_files = {entry["path"]: entry for entry in manifest.get("files", [])}
    base = base_url.rstrip("/")

    missing: List[str] = []
    different: List[str] = []
    extra: List[str] = []

    for rel_path, spec in sorted(local_files.items()):
        live_url = f"{base}/{rel_path.lstrip('/')}"
        body = fetch_bytes(live_url, timeout_s=timeout_s)
        if body is None:
            missing.append(rel_path)
            continue
        live_sha = hashlib.sha256(body).hexdigest()
        live_sz = len(body)
        if live_sha != spec["sha256"] or live_sz != spec["size"]:
            different.append(
                f"{rel_path} (local {spec['size']}B {spec['sha256'][:10]} != live {live_sz}B {live_sha[:10]})"
            )

    remote_manifest_raw = fetch_bytes(f"{base}/manifest.json", timeout_s=timeout_s)
    if remote_manifest_raw is not None:
        try:
            remote_manifest = json.loads(remote_manifest_raw.decode("utf-8"))
            remote_paths = {e["path"] for e in remote_manifest.get("files", []) if "path" in e}
            for rp in sorted(remote_paths - set(local_files.keys())):
                extra.append(rp)
        except Exception:
            different.append("manifest.json (remote JSON unparseable)")

    return {"missing": missing, "different": different, "extra": extra}


def main() -> None:
    cfg_path = ROOT / "links.config.json"
    default_base = json.loads(cfg_path.read_text(encoding="utf-8"))["web_base_url"] if cfg_path.exists() else ""

    parser = argparse.ArgumentParser(description="Verify deployed files match release/ship/web/manifest.json byte-for-byte (C2).")
    parser.add_argument("--base-url", default=default_base, help="Live web base URL")
    parser.add_argument("--manifest", default=str(ROOT / "release" / "ship" / "web" / "manifest.json"), help="Build manifest path")
    parser.add_argument("--timeout", type=int, default=15, help="Per-file HTTP timeout in seconds")
    args = parser.parse_args()

    manifest_p = Path(args.manifest)
    if not manifest_p.is_file():
        print(f"ERROR: Build manifest not found at {manifest_p}. Run python package_release.py first.", file=sys.stderr)
        sys.exit(1)

    diff = compare_deployment(args.base_url, manifest_p, timeout_s=args.timeout)
    print(f"=== DEPLOY PARITY REPORT ({args.base_url}) ===")
    print(f"Missing files  : {len(diff['missing'])}")
    for m in diff["missing"]:
        print(f"  - MISSING  : {m}")
    print(f"Different files: {len(diff['different'])}")
    for d in diff["different"]:
        print(f"  - DIFFERENT: {d}")
    print(f"Extra files    : {len(diff['extra'])}")
    for x in diff["extra"]:
        print(f"  - EXTRA    : {x}")

    if diff["missing"] or diff["different"] or diff["extra"]:
        print("RESULT: FAIL — Live deployment does NOT match release/ship/web/manifest.json.")
        sys.exit(1)

    print("RESULT: PASS — Every file on live origin matches release/ship/web/manifest.json.")
    sys.exit(0)


if __name__ == "__main__":
    main()
