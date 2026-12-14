"""
Tamper-Evident Hash-Chained Compliance & Security Audit Logger (`src/compliance/compliance_audit.py`).
"""
from __future__ import annotations

import datetime
import hashlib
import json
import sqlite3
from typing import Any, Dict, List


def append_audit_event(
    conn: sqlite3.Connection,
    actor: str,
    event_type: str,
    entity_type: str,
    entity_id: str,
    payload: Dict[str, Any],
) -> Dict[str, Any]:
    now_iso = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    row = conn.execute("SELECT entry_hash FROM security_audit_log ORDER BY id DESC LIMIT 1").fetchone()
    prev_hash = row[0] if row else ("0" * 64)
    payload_json = json.dumps(payload, sort_keys=True, ensure_ascii=False)
    chain_input = f"{prev_hash}|{now_iso}|{actor}|{event_type}|{entity_type}|{entity_id}|{payload_json}"
    entry_hash = hashlib.sha256(chain_input.encode("utf-8")).hexdigest()
    conn.execute(
        """
        INSERT INTO security_audit_log
          (created_at, actor, event_type, entity_type, entity_id, payload_json, prev_hash, entry_hash)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (now_iso, actor, event_type, entity_type, entity_id, payload_json, prev_hash, entry_hash),
    )
    return {
        "created_at": now_iso,
        "actor": actor,
        "event_type": event_type,
        "entity_type": entity_type,
        "entity_id": entity_id,
        "entry_hash": entry_hash,
    }


def list_recent_audit_events(conn: sqlite3.Connection, limit: int = 50) -> List[Dict[str, Any]]:
    cur = conn.execute(
        "SELECT id, created_at, actor, event_type, entity_type, entity_id, payload_json, prev_hash, entry_hash "
        "FROM security_audit_log ORDER BY id DESC LIMIT ?",
        (max(1, min(500, int(limit))),),
    )
    cols = [d[0] for d in cur.description]
    out = []
    for r in cur.fetchall():
        d = dict(zip(cols, r))
        d["payload"] = json.loads(d.pop("payload_json") or "{}")
        out.append(d)
    return out
