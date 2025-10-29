import re

# Patterns to redact — we will expand this over time
SECRETS = [
    r"(?i)password=[^\s]+",
    r"(?i)token=[^\s]+",
    r"(?i)apikey=[^\s]+",
    r"(?i)secret=[^\s]+",
]

def redact(text: str) -> str:
    """
    Replace sensitive patterns with <REDACTED>.
    Why: Prevent accidental leakage to the LLM.
    """
    cleaned = text
    for pat in SECRETS:
        cleaned = re.sub(pat, "<REDACTED>", cleaned)
    return cleaned
