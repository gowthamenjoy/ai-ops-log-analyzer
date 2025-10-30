# core/storage.py
import sqlite3
import os
import json
from pathlib import Path
from typing import Dict, Any, Optional
from datetime import datetime

DB_FILE = Path("data/events.db")


def init_db():
    """
    Ensure DB and schema exist. If prior versions exist, we also add any missing columns/tables.
    Creates:
      - events table     (parsed logs + raw + meta_json + template_hash)
      - indexes          (time, app, level, template_hash)
      - rca_cache table  (cache RCA JSON per template_hash)
    """
    DB_FILE.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()

    # Base events table (minimal) then migrate columns if missing
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS events (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        timestamp TEXT,
        app TEXT,
        level TEXT,
        message TEXT
    )
    """)

    # Ensure richer columns exist (idempotent migration-by-introspection)
    cursor.execute("PRAGMA table_info(events)")
    cols = {row[1] for row in cursor.fetchall()}

    if "raw" not in cols:
        cursor.execute("ALTER TABLE events ADD COLUMN raw TEXT")
    if "meta_json" not in cols:
        cursor.execute("ALTER TABLE events ADD COLUMN meta_json TEXT")
    if "template_hash" not in cols:
        cursor.execute("ALTER TABLE events ADD COLUMN template_hash TEXT")

    # Helpful indexes (safe to re-run)
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_events_time ON events(timestamp)")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_events_app ON events(app)")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_events_level ON events(level)")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_events_tpl ON events(template_hash)")

    # RCA cache: one row per template_hash
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS rca_cache (
        template_hash TEXT PRIMARY KEY,
        rca_json TEXT,
        last_updated TEXT
    )
    """)

    conn.commit()
    conn.close()
    print("✅ Database initialized:", DB_FILE)


def insert_event(event: Dict[str, Any]):
    """
    Insert one structured log event.
    Expected keys: timestamp, app, level, message, raw, meta (dict), template_hash
    """
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()

    cursor.execute("""
    INSERT INTO events (timestamp, app, level, message, raw, meta_json, template_hash)
    VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (
        event.get("timestamp"),
        event.get("app"),
        event.get("level"),
        event.get("message"),
        event.get("raw"),
        json.dumps(event.get("meta") or {}, ensure_ascii=False),
        event.get("template_hash"),
    ))

    conn.commit()
    conn.close()


def get_rca_cache(thash: str) -> Optional[str]:
    """
    Return cached RCA JSON string for this template_hash, or None if not cached.
    """
    conn = sqlite3.connect(DB_FILE)
    cur = conn.cursor()
    cur.execute("SELECT rca_json FROM rca_cache WHERE template_hash = ?", (thash,))
    row = cur.fetchone()
    conn.close()
    return row[0] if row else None


def set_rca_cache(thash: str, rca_json: str):
    """
    Upsert cached RCA JSON for this template_hash.
    """
    conn = sqlite3.connect(DB_FILE)
    cur = conn.cursor()
    cur.execute("""
    INSERT OR REPLACE INTO rca_cache (template_hash, rca_json, last_updated)
    VALUES (?, ?, ?)
    """, (thash, rca_json, datetime.utcnow().isoformat()))
    conn.commit()
    conn.close()
