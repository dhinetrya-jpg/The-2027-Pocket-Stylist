"""
Application Security Controls (`src/server/security.py`).
Section 17 requirements:
  - Constant-time admin authentication & RBAC ('compliance_admin' vs 'support_agent')
  - CSRF token issuance & verification on state-changing admin endpoints
  - Sliding-window per-client rate limiting
  - Strict email / input validation
  - Cryptographic SHA-256 hashing of server-issued delivery tokens
  - Hardened HTTP security headers
"""
from __future__ import annotations

import hashlib
import hmac
import re
import secrets
import time
from typing import Dict, List, Optional, Tuple

EMAIL_RE = re.compile(r"^[A-Za-z0-9._%+-]{1,64}@[A-Za-z0-9.-]{1,190}\.[A-Za-z]{2,24}$")

SECURITY_HEADERS: Dict[str, str] = {
    "X-Content-Type-Options": "nosniff",
    "X-Frame-Options": "DENY",
    "Referrer-Policy": "strict-origin-when-cross-origin",
    "Permissions-Policy": "camera=(), microphone=(), geolocation=()",
    "Content-Security-Policy": (
        "default-src 'self'; img-src 'self' data: blob:; style-src 'self' 'unsafe-inline'; "
        "script-src 'self' 'unsafe-inline'; font-src 'self'; worker-src 'self'; "
        "connect-src 'self'; frame-ancestors 'none'; base-uri 'self'; form-action 'self'"
    ),
}


def is_valid_email(raw: Optional[str]) -> bool:
    if not raw or not isinstance(raw, str) or len(raw) > 254:
        return False
    return bool(EMAIL_RE.match(raw.strip()))


def hash_token(raw_token: str) -> str:
    return hashlib.sha256(raw_token.encode("utf-8")).hexdigest()


def generate_delivery_token() -> Tuple[str, str]:
    raw = "dlv_" + secrets.token_urlsafe(28)
    return raw, hash_token(raw)


class SlidingWindowRateLimiter:
    def __init__(self, max_requests: int = 90, window_seconds: int = 60) -> None:
        self.max_requests = max_requests
        self.window_seconds = window_seconds
        self._hits: Dict[str, List[float]] = {}

    def allow(self, client_key: str) -> bool:
        now = time.monotonic()
        cutoff = now - self.window_seconds
        arr = [t for t in self._hits.get(client_key, []) if t >= cutoff]
        if len(arr) >= self.max_requests:
            self._hits[client_key] = arr
            return False
        arr.append(now)
        self._hits[client_key] = arr
        return True


class AdminSessionStore:
    """In-memory signed session + CSRF token registry for /admin/ & /api/v1/admin/*."""

    def __init__(self, admin_secret: str, support_secret: str | None = None) -> None:
        self._admin_secret = admin_secret
        self._support_secret = support_secret
        self._sessions: Dict[str, Dict[str, str | float]] = {}

    def login(self, submitted_token: str) -> Optional[Dict[str, str]]:
        if not submitted_token or not self._admin_secret:
            return None
        role = None
        if hmac.compare_digest(submitted_token.encode("utf-8"), self._admin_secret.encode("utf-8")):
            role = "compliance_admin"
        elif self._support_secret and hmac.compare_digest(submitted_token.encode("utf-8"), self._support_secret.encode("utf-8")):
            role = "support_agent"
        if not role:
            return None
        sid = secrets.token_urlsafe(32)
        csrf = secrets.token_urlsafe(24)
        self._sessions[sid] = {"role": role, "csrf": csrf, "exp": time.time() + 14400}
        return {"session_id": sid, "csrf_token": csrf, "role": role}

    def verify(self, session_id: Optional[str], csrf_token: Optional[str] = None, require_csrf: bool = False) -> Optional[str]:
        if not session_id or session_id not in self._sessions:
            return None
        sess = self._sessions[session_id]
        if float(sess["exp"]) < time.time():
            self._sessions.pop(session_id, None)
            return None
        if require_csrf:
            if not csrf_token or not hmac.compare_digest(str(csrf_token), str(sess["csrf"])):
                return None
        return str(sess["role"])
