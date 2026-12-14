"""
Compliance Versioning & Immutable Document Snapshot Hashing (`src/compliance/compliance_versioning.py`).
Preserves the exact legal-document version and consent wording hash accepted by every buyer at checkout.
"""
from __future__ import annotations

import hashlib
from typing import Any, Dict

COMPLIANCE_ENGINE_VERSION = "2026.12.1"
GLOBAL_TERMS_VERSION = "3.1.0-2026-12-14"
GLOBAL_PRIVACY_VERSION = "3.1.0-2026-12-14"
GLOBAL_REFUND_POLICY_VERSION = "3.1.0-2026-12-14"
GLOBAL_LICENCE_VERSION = "3.1.0-2026-12-14"


def compute_text_sha256(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def build_version_envelope(country_code: str, language: str, consent_texts: Dict[str, str]) -> Dict[str, Any]:
    canonical = "|".join(f"{k}:{v}" for k, v in sorted(consent_texts.items()))
    return {
        "compliance_engine_version": COMPLIANCE_ENGINE_VERSION,
        "terms_version": f"{GLOBAL_TERMS_VERSION}+{country_code}",
        "privacy_version": f"{GLOBAL_PRIVACY_VERSION}+{country_code}",
        "refund_policy_version": f"{GLOBAL_REFUND_POLICY_VERSION}+{country_code}",
        "licence_version": GLOBAL_LICENCE_VERSION,
        "language": language,
        "consent_wording_sha256": compute_text_sha256(canonical),
    }
