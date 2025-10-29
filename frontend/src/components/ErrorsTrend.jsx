import React, { useEffect, useState } from "react";
import { fetchAnomalies } from "../api";
import {
  LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, ReferenceLine
} from "recharts";

function fmtTime(minuteStr) {
  // minuteStr like "2025-10-29 13:42" → short "13:42"
  const m = minuteStr?.split(" ")[1] || "";
  return m;
}

export default function ErrorsTrend({ windowMinutes = 60, app = "", pollMs = 5000 }) {
  const [series, setSeries] = useState([]);
  const [threshold, setThreshold] = useState(0);
  const [isSpike, setIsSpike] = useState(false);
  const [err, setErr] = useState("");

  useEffect(() => {
    let stop = false;

    async function load() {
      try {
        setErr("");
        const res = await fetchAnomalies({ windowMinutes, app, z: 3.0 });
        const s = (res.series || []).map(pt => ({
          minute: pt.minute,
          count: Number(pt.count || 0)
        }));
        if (!stop) {
          setSeries(s);
          setThreshold(res.result?.threshold ?? 0);
          setIsSpike(!!res.result?.is_spike);
        }
      } catch (e) {
        if (!stop) setErr(String(e.message || e));
      }
    }

    load();
    const id = setInterval(load, pollMs);
    return () => { stop = true; clearInterval(id); };
  }, [windowMinutes, app, pollMs]);

  return (
    <div className="p-4 border rounded mb-6">
      <div className="flex items-center justify-between mb-2">
        <div className="text-lg font-semibold">Error Rate (last {windowMinutes} mins)</div>
        <div className={isSpike ? "text-red-600 font-semibold" : "opacity-70"}>
          {isSpike ? "Spike detected (μ+3σ)" : "Normal"}
        </div>
      </div>

      {err && <div className="text-sm text-red-600 mb-2">Error: {err}</div>}

      <div style={{ width: "100%", height: 260 }}>
        <ResponsiveContainer>
          <LineChart data={series} margin={{ top: 10, right: 20, left: 0, bottom: 0 }}>
            <CartesianGrid strokeDasharray="3 3" />
            <XAxis dataKey="minute" tickFormatter={fmtTime} minTickGap={20} />
            <YAxis allowDecimals={false} />
            <Tooltip formatter={(v) => [v, "Errors"]} labelFormatter={(l) => `Minute: ${l}`} />
            {threshold > 0 && <ReferenceLine y={threshold} stroke="#ef4444" strokeDasharray="5 5" label="μ+3σ" />}
            <Line type="monotone" dataKey="count" stroke="#111827" dot={false} strokeWidth={2} />
          </LineChart>
        </ResponsiveContainer>
      </div>
    </div>
  );
}
