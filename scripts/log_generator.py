import time
from datetime import datetime
import random
from pathlib import Path

LOG_DIR = Path("logs")
LOG_FILE = LOG_DIR / "sample.log"

APPS = ["orders", "billing", "inventory"]
ERROR_TEMPLATES = [
    "Failed to connect to DB host=10.20.30.40 port=3306",
    "Timeout waiting for service host=10.20.31.12 port=8080",
    "HTTP 500 from upstream path=/api/orders/<NUM>"
]
INFO_TEMPLATES = [
    "Processing request id=<UUID>",
    "Retrying connection",
    "Background sync completed in <NUM> ms"
]

def now_ts() -> str:
    """Return current timestamp as 'YYYY-MM-DD HH:MM:SS' (matches our parser)."""
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")

def pick_message(level: str) -> str:
    """
    Choose a message template by level and inject a bit of randomness.
    WHY: We want repetition for clustering, + some variation to simulate real logs.
    """
    if level == "ERROR":
        msg = random.choice(ERROR_TEMPLATES)
    else:
        msg = random.choice(INFO_TEMPLATES)

    # small randomization: replace <NUM> and <UUID>-like tokens
    if "<NUM>" in msg:
        msg = msg.replace("<NUM>", str(random.randint(1, 9999)))
    if "<UUID>" in msg:
        # a fake uuid-ish value just for variety
        msg = msg.replace("<UUID>", f"{random.randint(10,99)}-{random.randint(100,999)}-{random.randint(1000,9999)}")

    return msg

def write_line(f):
    """
    Append one log line using our expected format.
    WHY: Matches the regex in core/parsing.py so ingestion works immediately.
    """
    app = random.choice(APPS)
    level = "ERROR" if random.random() < 0.35 else "INFO"  # ~10% errors
    time.sleep(1.0)  # ~35% errors to create occasional spikes
    line = f"{now_ts()} [app={app}] {level}: {pick_message(level)}\n"
    f.write(line)
    f.flush()

def main():
    LOG_DIR.mkdir(parents=True, exist_ok=True)
    print(f"✍️  Writing live logs to: {LOG_FILE} (Ctrl+C to stop)")
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        while True:
            write_line(f)
            time.sleep(1.0)  # one line per second

if __name__ == "__main__":
    main()
