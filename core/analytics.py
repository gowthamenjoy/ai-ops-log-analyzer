# core/analytics.py
from typing import List, Dict, Any, Tuple
import sqlite3
from pathlib import Path
import math
from datetime import datetime

DB_FILE = Path("data/events.db")

def _connect():
    return sqlite3.connect(DB_FILE)

def count_errors_by_minute(window_minutes: int = 60, app: str | None = None) -> List[Dict[str, Any]]:
    """
    Aggregate ERROR logs per minute over the recent window.
    WHY: anomaly detection starts with a time series of counts.
    RETURNS: [{minute: '2025-01-07 10:22', count: 3}, ...]
    """
    conn = _connect()
    conn.row_factory = sqlite3.Row
    cur = conn.cursor()

    if app:
        cur.execute("""
            SELECT strftime('%Y-%m-%d %H:%M', timestamp) AS minute, COUNT(*) AS count
            FROM events
            WHERE level = 'ERROR'
              AND timestamp >= datetime('now', ?)
              AND app = ?
            GROUP BY minute
            ORDER BY minute
        """, (f'-{window_minutes} minutes', app))
    else:
        cur.execute("""
            SELECT strftime('%Y-%m-%d %H:%M', timestamp) AS minute, COUNT(*) AS count
            FROM events
            WHERE level = 'ERROR'
              AND timestamp >= datetime('now', ?)
            GROUP BY minute
            ORDER BY minute
        """, (f'-{window_minutes} minutes',))

    rows = [dict(r) for r in cur.fetchall()]
    conn.close()
    return rows

def mean_std(values: List[int]) -> Tuple[float, float]:
    """
    Compute mean and population std deviation.
    WHY: baseline for spike threshold.
    """
    if not values:
        return 0.0, 0.0
    m = sum(values) / len(values)
    var = sum((v - m) ** 2 for v in values) / len(values)
    return m, math.sqrt(var)

def detect_spikes(counts: List[Dict[str, Any]], z: float = 3.0) -> Dict[str, Any]:
    """
    Given [{minute, count}], flag any recent point above μ + zσ.
    WHY: simple, interpretable anomaly detection.
    RETURNS: {mean, std, threshold, last_point, is_spike}
    """
    series = [c["count"] for c in counts]
    m, s = mean_std(series)
    threshold = m + z * s

    last_point = counts[-1] if counts else {"minute": None, "count": 0}
    is_spike = last_point["count"] > threshold if counts else False

    return {
        "mean": m,
        "std": s,
        "threshold": threshold,
        "last_point": last_point,
        "is_spike": is_spike,
        "window_len": len(series),
    }
