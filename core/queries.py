# core/queries.py
import sqlite3
from pathlib import Path
from typing import List, Dict, Any, Optional

DB_FILE = Path("data/events.db")

def _connect():
    return sqlite3.connect(DB_FILE)

def get_recent_events(limit: int = 50) -> List[Dict[str, Any]]:
    """
    Return the most recent events for quick debugging / UI.
    Why: Handy to see what the system ingested.
    """
    conn = _connect()
    conn.row_factory = sqlite3.Row
    cur = conn.cursor()
    cur.execute("""
        SELECT id, timestamp, app, level, message, template_hash
        FROM events
        ORDER BY id DESC
        LIMIT ?
    """, (limit,))
    rows = [dict(row) for row in cur.fetchall()]
    conn.close()
    return rows

def get_recent_clusters(window_minutes: int = 60, limit: int = 50) -> List[Dict[str, Any]]:
    """
    Group by template_hash to form 'clusters' within a recent time window.
    Why: Summarizes patterns; shows first/last seen and count.
    """
    conn = _connect()
    conn.row_factory = sqlite3.Row
    cur = conn.cursor()
    cur.execute(f"""
        SELECT 
            template_hash,
            app,
            level,
            MIN(timestamp) AS first_seen,
            MAX(timestamp) AS last_seen,
            COUNT(*) AS event_count,
            -- pick a representative sample message for the cluster
            (SELECT message FROM events e2 WHERE e2.template_hash = e.template_hash ORDER BY e2.id DESC LIMIT 1) AS sample_message
        FROM events e
        WHERE timestamp >= datetime('now', ?)
        GROUP BY template_hash, app, level
        ORDER BY event_count DESC, last_seen DESC
        LIMIT ?
    """, (f'-{window_minutes} minutes', limit))
    rows = [dict(row) for row in cur.fetchall()]
    conn.close()
    return rows

def get_cluster_by_hash(thash: str, limit: int = 100) -> List[Dict[str, Any]]:
    """
    Return recent events for a specific cluster (template_hash).
    Why: Drill-down view for debugging & UI details.
    """
    conn = _connect()
    conn.row_factory = sqlite3.Row
    cur = conn.cursor()
    cur.execute("""
        SELECT id, timestamp, app, level, message, template_hash
        FROM events
        WHERE template_hash = ?
        ORDER BY id DESC
        LIMIT ?
    """, (thash, limit))
    rows = [dict(row) for row in cur.fetchall()]
    conn.close()
    return rows
