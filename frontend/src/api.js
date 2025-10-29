const API_BASE = "http://127.0.0.1:8000";

async function getJson(path) {
  const res = await fetch(`${API_BASE}${path}`);
  if (!res.ok) {
    const text = await res.text().catch(() => "");
    throw new Error(`HTTP ${res.status}: ${text}`);
  }
  return res.json();
}

export function fetchRecentClusters({ windowMinutes = 60, limit = 50 } = {}) {
  const qs = new URLSearchParams({ window_minutes: windowMinutes, limit });
  return getJson(`/clusters/recent?${qs.toString()}`);
}

export function fetchClusterDetail(thash, limit = 100) {
  const qs = new URLSearchParams({ limit });
  return getJson(`/clusters/${thash}?${qs.toString()}`);
}

export function fetchRca(thash, windowMinutes = 60, sampleLimit = 20) {
  const qs = new URLSearchParams({ window_minutes: windowMinutes, sample_limit: sampleLimit });
  return getJson(`/rca/cluster/${thash}?${qs.toString()}`);
}

export function fetchRecentEvents(limit = 50) {
  const qs = new URLSearchParams({ limit });
  return getJson(`/events/recent?${qs.toString()}`);
}

export function fetchAnomalies({ windowMinutes = 60, app = "", z = 3.0 } = {}) {
  const qs = new URLSearchParams({ window_minutes: windowMinutes, ...(app ? { app } : {}), z });
  return getJson(`/anomalies/errors?${qs.toString()}`);
}
