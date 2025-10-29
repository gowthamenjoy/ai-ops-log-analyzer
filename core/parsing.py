# core/parsing.py
import re
import hashlib
from datetime import datetime
from typing import Optional, Dict, Any

# 1) Regex for the main fields: timestamp, app, level, message
LOG_PATTERN = re.compile(
    r'^(?P<timestamp>[\d\-: ]+)\s+\[app=(?P<app>\w+)\]\s+(?P<level>\w+):\s+(?P<message>.*)$'
)

# 2) Regex for key=value metadata inside the message
META_KV = re.compile(r'(\b[a-zA-Z_][a-zA-Z0-9_]*\b)=([^\s]+)')

# 3) Normalization patterns for template hashing
IPV4 = re.compile(r'\b(?:\d{1,3}\.){3}\d{1,3}\b')
NUMBER = re.compile(r'\b\d+\b')
UUID = re.compile(r'\b[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[1-5][0-9a-fA-F]{3}-[89abAB][0-9a-fA-F]{3}-[0-9a-fA-F]{12}\b')
PATH = re.compile(r'(/[A-Za-z0-9._\-]+)+')

def parse_log(line: str) -> Optional[Dict[str, Any]]:
    """
    Parse a single log line into structured fields.
    Returns a dict (timestamp/app/level/message/raw) or None if no match.
    """
    m = LOG_PATTERN.match(line)
    if not m:
        return None

    g = m.groupdict()
    # Normalize timestamp → ISO 8601
    try:
        g["timestamp"] = datetime.strptime(g["timestamp"], "%Y-%m-%d %H:%M:%S").isoformat()
    except ValueError:
        pass

    g["raw"] = line  # keep original for audit
    return g

def extract_meta(message: str) -> Dict[str, str]:
    """
    Extract key=value pairs from the message into a dict.
    Example: "Failed ... host=10.20.30.40 port=3306" → {"host":"10.20.30.40","port":"3306"}
    """
    meta = {}
    for k, v in META_KV.findall(message):
        meta[k] = v
    return meta

def normalize_template(message: str) -> str:
    """
    Replace dynamic parts with tokens so similar errors map to same template.
    Order matters: normalize UUID, IP, PATH, Numbers.
    """
    msg = message
    msg = UUID.sub("<UUID>", msg)
    msg = IPV4.sub("<IP>", msg)
    msg = PATH.sub("<PATH>", msg)
    msg = NUMBER.sub("<NUM>", msg)
    msg = re.sub(r'\s+', ' ', msg).strip()
    return msg

def template_hash(template_message: str) -> str:
    """
    SHA1 hash of the normalized message; stable ID for clustering.
    """
    return hashlib.sha1(template_message.encode("utf-8")).hexdigest()
