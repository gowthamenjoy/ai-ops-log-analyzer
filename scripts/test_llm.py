from core.queries import get_cluster_by_hash, get_recent_clusters
from core.llm import summarize_events
import json

if __name__ == "__main__":
    # pick the most frequent recent cluster
    clusters = get_recent_clusters(window_minutes=1440, limit=1)
    if not clusters:
        print("No clusters found. Insert logs and try again.")
        raise SystemExit(0)

    thash = clusters[0]["template_hash"]
    events = get_cluster_by_hash(thash, limit=5)

    result_json = summarize_events(events)
    print("RAW:", result_json)
    try:
        print("\nPARSED:", json.loads(result_json))
    except Exception as e:
        print("JSON parse error:", e)
