import React, { useEffect, useMemo, useState } from "react";
import { fetchRecentEvents } from "../api";

const uniq = (xs) => Array.from(new Set(xs));

export default function Logs() {
  const [items, setItems] = useState([]);
  const [pollMs, setPollMs] = useState(5000);
  const [limit, setLimit] = useState(200);
  const [error, setError] = useState("");

  const [appFilter, setAppFilter] = useState("");
  const [levelFilter, setLevelFilter] = useState("");

  useEffect(() => {
    let stop = false;
    const load = async () => {
      try {
        setError("");
        const res = await fetchRecentEvents(limit);
        if (!stop) setItems(res.items || []);
      } catch (e) {
        if (!stop) setError(String(e.message || e));
      }
    };
    load();
    const id = setInterval(load, pollMs);
    return () => { stop = true; clearInterval(id); };
  }, [pollMs, limit]);

  const apps = useMemo(() => uniq(items.map(i => i.app).filter(Boolean)), [items]);
  const levels = useMemo(() => uniq(items.map(i => i.level).filter(Boolean)), [items]);

  const filtered = useMemo(() => {
    return items.filter(i =>
      (!appFilter || i.app === appFilter) &&
      (!levelFilter || i.level === levelFilter)
    );
  }, [items, appFilter, levelFilter]);

  return (
    <div className="p-6">
      <h1 className="text-2xl font-bold mb-3">Recent Logs</h1>

      <div className="flex flex-wrap gap-3 items-center mb-3">
        <label className="text-sm">Poll:</label>
        <select className="border rounded px-2 py-1" value={pollMs} onChange={e => setPollMs(Number(e.target.value))}>
          <option value={3000}>3s</option>
          <option value={5000}>5s</option>
          <option value={10000}>10s</option>
          <option value={30000}>30s</option>
        </select>

        <label className="text-sm">Limit:</label>
        <select className="border rounded px-2 py-1" value={limit} onChange={e => setLimit(Number(e.target.value))}>
          <option value={100}>100</option>
          <option value={200}>200</option>
          <option value={500}>500</option>
        </select>

        <label className="text-sm">App:</label>
        <select className="border rounded px-2 py-1" value={appFilter} onChange={e => setAppFilter(e.target.value)}>
          <option value="">All</option>
          {apps.map(a => <option key={a} value={a}>{a}</option>)}
        </select>

        <label className="text-sm">Level:</label>
        <select className="border rounded px-2 py-1" value={levelFilter} onChange={e => setLevelFilter(e.target.value)}>
          <option value="">All</option>
          {levels.map(l => <option key={l} value={l}>{l}</option>)}
        </select>

        {error && <div className="text-red-600 text-sm">Error: {error}</div>}
      </div>

      <div className="overflow-x-auto">
        <table className="min-w-full border border-gray-200 rounded">
          <thead className="bg-gray-50">
            <tr>
              <th className="text-left p-2 border-b">Time</th>
              <th className="text-left p-2 border-b">App</th>
              <th className="text-left p-2 border-b">Level</th>
              <th className="text-left p-2 border-b">Message</th>
            </tr>
          </thead>
          <tbody>
            {filtered.map(ev => (
              <tr key={ev.id} className="hover:bg-gray-50">
                <td className="p-2 whitespace-nowrap">{(ev.timestamp || "").replace("T"," ")}</td>
                <td className="p-2">{ev.app}</td>
                <td className={`p-2 ${ev.level === "ERROR" ? "text-red-600 font-semibold" : "opacity-70"}`}>{ev.level}</td>
                <td className="p-2 font-mono text-xs">{ev.message}</td>
              </tr>
            ))}
            {filtered.length === 0 && (
              <tr><td className="p-4 opacity-70" colSpan="4">No logs found.</td></tr>
            )}
          </tbody>
        </table>
      </div>
    </div>
  );
}
