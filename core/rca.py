# core/rca.py
from typing import Dict, Any, List
import json

from core.queries import get_cluster_by_hash
from core.llm import _client, MODEL
from core.storage import get_rca_cache, set_rca_cache
from core.redaction import redact


def build_cluster_context(thash: str, sample_limit: int = 20) -> Dict[str, Any]:
    """
    Collect concise, redacted evidence for one cluster:
      - recent events (bounded by sample_limit)
      - simple stats (first/last seen, count)
    WHY: Focus the LLM on the signal (pattern) while keeping cost low and data safe.
    """
    events = get_cluster_by_hash(thash, limit=sample_limit)
    if not events:
        return {"error": "No events found for this template_hash", "events": []}

    # get_cluster_by_hash() orders by id DESC (most recent first)
    # first_seen = oldest in this sample; last_seen = newest in this sample
    first_seen = events[-1]["timestamp"] if len(events) > 1 else events[0]["timestamp"]
    last_seen = events[0]["timestamp"]
    count = len(events)
    app = events[0].get("app")
    level = events[0].get("level")

    # Build redacted, compact sample lines for the LLM
    lines: List[str] = []
    for e in events[:sample_limit]:
        line = f"[{e['timestamp']}] {e['app']} {e['level']}: {e['message']}"
        lines.append(redact(line))

    return {
        "template_hash": thash,
        "app": app,
        "level": level,
        "first_seen": first_seen,
        "last_seen": last_seen,
        "event_count": count,
        "samples_text": "\n".join(lines),
    }


def rca_for_cluster(thash: str, window_minutes: int = 60, sample_limit: int = 20) -> Dict[str, Any]:
    """
    RCA orchestration:
      1) Check cache → return if present
      2) Build context (redacted, bounded)
      3) Prompt LLM for structured RCA JSON
      4) Normalize + attach _ctx
      5) Cache result

    Returns dict with keys:
      summary, root_cause, diagnostic_steps[], remediation_steps[], confidence, _ctx{}
    """
    # 1) Cache check
    cached = get_rca_cache(thash)
    if cached:
        try:
            data = json.loads(cached)
            # ensure cache includes minimal context; if not, we can enrich here (optional)
            return data
        except Exception:
            # fall through to recompute if cache is corrupted
            pass

    # 2) Build context
    ctx = build_cluster_context(thash, sample_limit=sample_limit)
    if ctx.get("error"):
        return ctx

    # 3) LLM prompt — structured, JSON-only
    system = "You are a senior SRE. Return strictly valid JSON with the required keys."
    user = f"""
Context:
- App: {ctx['app']}
- Level: {ctx['level']}
- First seen: {ctx['first_seen']}
- Last seen: {ctx['last_seen']}
- Event count (sampled): {ctx['event_count']}
- Template hash: {ctx['template_hash']}

Sample events (chronological-ish, truncated & redacted):
{ctx['samples_text']}

Task:
1) Summarize the failure pattern in 1-2 sentences (clear and specific).
2) State the most likely root cause in 1-2 sentences (be precise).
3) List 3-6 diagnostic steps (ordered, copy/paste friendly commands or queries).
4) List 3-6 remediation steps (ordered, safe; prefer reversible changes; include example commands).
5) Return a confidence score between 0.0 and 1.0.

Output JSON with EXACT keys:
{{
  "summary": "...",
  "root_cause": "...",
  "diagnostic_steps": ["...", "..."],
  "remediation_steps": ["...", "..."],
  "confidence": 0.0
}}
""".strip()

    resp = _client.chat.completions.create(
        model=MODEL,
        messages=[{"role": "system", "content": system},
                  {"role": "user",  "content": user}],
        temperature=0.2,
        response_format={"type": "json_object"},
    )
    raw = resp.choices[0].message.content

    # 4) Normalize output & attach context
    try:
        data = json.loads(raw)
    except Exception:
        data = {"summary": raw, "root_cause": "", "diagnostic_steps": [], "remediation_steps": [], "confidence": 0.0}

    # ensure required keys exist
    data.setdefault("summary", "")
    data.setdefault("root_cause", "")
    data.setdefault("diagnostic_steps", [])
    data.setdefault("remediation_steps", [])
    data.setdefault("confidence", 0.0)

    # attach trusted context for UI/automation
    data["_ctx"] = {
        "template_hash": ctx["template_hash"],
        "first_seen": ctx["first_seen"],
        "last_seen": ctx["last_seen"],
        "event_count": ctx["event_count"],
        "app": ctx["app"],
        "level": ctx["level"],
    }

    # 5) Cache the final JSON (including _ctx) so repeats are instant/$0
    set_rca_cache(thash, json.dumps(data, ensure_ascii=False))

    return data
