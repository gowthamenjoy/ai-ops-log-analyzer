from core.queries import get_recent_clusters
from core.rca import rca_for_cluster
from core.slack_notifier import send_slack_message

if __name__ == "__main__":
    clusters = get_recent_clusters(window_minutes=60, limit=1)
    if not clusters:
        print("No clusters found.")
        raise SystemExit(0)
    thash = clusters[0]["template_hash"]
    rca = rca_for_cluster(thash, window_minutes=60, sample_limit=20)
    app = (rca.get("_ctx") or {}).get("app", "?")
    text = (
        f"🧠 *RCA on-demand*\n"
        f"*App:* {app}\n"
        f"*Summary:* {rca.get('summary','')}\n"
        f"*Root Cause:* {rca.get('root_cause','')}\n"
        f"*Suggested Fix:* {(rca.get('remediation_steps') or ['n/a'])[0]}\n"
        f"*Confidence:* {rca.get('confidence',0.0):.2f}"
    )
    send_slack_message(text)
    print("Sent on-demand RCA to Slack.")
