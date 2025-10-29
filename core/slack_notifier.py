# core/slack_notifier.py
import os
import json
import requests
from dotenv import load_dotenv

from core.queries import get_recent_clusters
from core.rca import rca_for_cluster

load_dotenv()
SLACK_WEBHOOK = os.getenv("SLACK_WEBHOOK")  # put this in your .env

def send_slack_message(text: str) -> None:
    """
    Post a simple text message to Slack via Incoming Webhook.
    """
    if not SLACK_WEBHOOK:
        print("❌ SLACK_WEBHOOK not set in .env")
        return
    resp = requests.post(
        SLACK_WEBHOOK,
        headers={"Content-Type": "application/json"},
        data=json.dumps({"text": text})
    )
    if resp.status_code != 200:
        print(f"❌ Slack error {resp.status_code}: {resp.text}")
    else:
        print("✅ Sent Slack alert.")

def fetch_anomalies(window_minutes: int = 60) -> dict:
    """
    Call your FastAPI anomalies endpoint locally.
    """
    url = f"http://127.0.0.1:8000/anomalies/errors?window_minutes={window_minutes}"
    resp = requests.get(url, timeout=5)
    resp.raise_for_status()
    return resp.json()

def check_and_alert(window_minutes: int = 60) -> None:
    """
    If a spike is detected:
      1) pick the top recent cluster
      2) run RCA
      3) post a concise Slack message
    """
    try:
        anomalies = fetch_anomalies(window_minutes)
    except Exception as e:
        print(f"⚠️ Could not fetch anomalies: {e}")
        return

    result = anomalies.get("result") or {}
    if not result.get("is_spike"):
        print("✅ No spike detected — normal.")
        return

    print("🚨 Spike detected — preparing RCA alert...")
    clusters = get_recent_clusters(window_minutes=window_minutes, limit=1)
    if not clusters:
        send_slack_message("🚨 Spike detected, but no clusters found in the window.")
        return

    thash = clusters[0]["template_hash"]
    rca = rca_for_cluster(thash=thash, window_minutes=window_minutes, sample_limit=20)

    app = (rca.get("_ctx") or {}).get("app", "?")
    summary = rca.get("summary", "")
    root = rca.get("root_cause", "")
    remed = (rca.get("remediation_steps") or ["n/a"])[0]
    conf = rca.get("confidence", 0.0)

    text = (
        f"🚨 *Spike detected* (last {window_minutes}m)\n"
        f"*App:* {app}\n"
        f"*Summary:* {summary}\n"
        f"*Root Cause:* {root}\n"
        f"*Suggested Fix:* {remed}\n"
        f"*Confidence:* {conf:.2f}"
    )
    send_slack_message(text)

if __name__ == "__main__":
    check_and_alert(window_minutes=60)
