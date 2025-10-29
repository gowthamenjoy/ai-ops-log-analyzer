import React, { useEffect, useState, useMemo } from "react";
import { fetchRecentClusters, fetchRca } from "../api";
import RcaModal from "./RcaModal";
import ErrorsTrend from "./ErrorsTrend";

function cls(...xs) { return xs.filter(Boolean).join(" "); }

export default function Clusters() {
  const [items, setItems] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [pollMs, setPollMs] = useState(5000);

  const [rcaOpen, setRcaOpen] = useState(false);
  const [rcaData, setRcaData] = useState(null);

  useEffect(() => {
    let cancelled = false;

    async function load() {
      try {
        setError("");
        const { items } = await fetchRecentClusters({ windowMinutes: 60, limit: 50 });
        if (!cancelled) setItems(items);
      } catch (e) {
        if (!cancelled) setError(String(e.message || e));
      } finally {
        if (!cancelled) setLoading(false);
      }
    }

    load();
    const id = setInterval(load, pollMs);
    return () => { cancelled = true; clearInterval(id); };
  }, [pollMs]);

  async function handleAnalyze(thash) {
    setRcaOpen(true);
    setRcaData(null);
    try {
      const data = await fetchRca(thash, 60, 20);
      setRcaData(data);
    } catch (e) {
      setRcaData({ error: String(e.message || e) });
    }
  }

  const totalCount = useMemo(() => items.reduce((a, c) => a + (c.event_count || 0), 0), [items]);

  return (
    <div className="p-6">
      <div className="mb-4 flex items-center justify-between">
        <h1 className="text-2xl font-bold">Clusters (last 60 mins)</h1>
        <ErrorsTrend windowMinutes={60} />
        <div className="text-sm opacity-70">Polling every
          <select className="ml-2 border rounded px-2 py-1" value={pollMs} onChange={e => setPollMs(Number(e.target.value))}>
            <option value={3000}>3s</option>
            <option value={5000}>5s</option>
            <option value={10000}>10s</option>
            <option value={30000}>30s</option>
          </select>
        </div>
      </div>

      {loading && <div>Loading…</div>}
      {error && <div className="text-red-600 mb-3">Error: {error}</div>}

      <div className="mb-3 text-sm opacity-70">
        Patterns: {items.length} · Events (in window): {totalCount}
      </div>

      <div className="overflow-x-auto">
        <table className="min-w-full border border-gray-200 rounded">
          <thead className="bg-gray-50">
            <tr>
              <th className="text-left p-2 border-b">Pattern</th>
              <th className="text-left p-2 border-b">App</th>
              <th className="text-left p-2 border-b">Level</th>
              <th className="text-left p-2 border-b">Count</th>
              <th className="text-left p-2 border-b">Last Seen</th>
              <th className="text-left p-2 border-b">Action</th>
            </tr>
          </thead>
          <tbody>
            {items.map((c) => (
              <tr key={c.template_hash} className="hover:bg-gray-50">
                <td className="p-2 font-mono text-xs">{c.sample_message}</td>
                <td className="p-2">{c.app}</td>
                <td className={cls("p-2", c.level === "ERROR" ? "text-red-600 font-semibold" : "opacity-70")}>{c.level}</td>
                <td className="p-2">{c.event_count}</td>
                <td className="p-2">{c.last_seen?.replace("T"," ")}</td>
                <td className="p-2">
                  <button
                    className="px-3 py-1 rounded bg-black text-white hover:bg-gray-800"
                    onClick={() => handleAnalyze(c.template_hash)}
                  >
                    Analyze (AI)
                  </button>
                </td>
              </tr>
            ))}
            {items.length === 0 && !loading && (
              <tr><td className="p-4 opacity-70" colSpan="6">No clusters in this window.</td></tr>
            )}
          </tbody>
        </table>
      </div>

      <RcaModal open={rcaOpen} onClose={() => setRcaOpen(false)} rca={rcaData} />
    </div>
  );
}
