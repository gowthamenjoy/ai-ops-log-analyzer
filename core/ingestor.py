# core/ingestor.py
from typing import Optional, Dict, Any
from core.parsing import parse_log, extract_meta, normalize_template, template_hash
from core.storage import insert_event

def process_line(line: str) -> Optional[Dict[str, Any]]:
    """
    Full pipeline for one log line:
    - parse → extract meta → normalize → hash → return event dict
    """
    parsed = parse_log(line.strip())
    if not parsed:
        return None

    meta = extract_meta(parsed["message"])
    tmpl = normalize_template(parsed["message"])
    thash = template_hash(tmpl)

    event = {
        "timestamp": parsed.get("timestamp"),
        "app": parsed.get("app"),
        "level": parsed.get("level"),
        "message": parsed.get("message"),
        "raw": parsed.get("raw"),
        "meta": meta,
        "template_hash": thash,
    }
    return event

def read_logs(filepath: str):
    print(f"\nReading & parsing logs from: {filepath}\n")
    with open(filepath, "r", encoding="utf-8") as f:
        for line in f:
            evt = process_line(line)
            if evt:
                insert_event(evt)
                print("INSERTED:", evt["app"], evt["level"], evt["template_hash"][:8], evt["message"])
            else:
                print("SKIPPED:", line.strip())
