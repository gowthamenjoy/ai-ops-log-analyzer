import React, { useEffect, useState } from "react";
import { fetchAnomalies } from "../api";

export default function AnomalyBanner({ windowMinutes = 60, app = "" , pollMs = 5000 }) {
  const [data, setData] = useState(null);
  const [err, setErr] = useState("");

  useEffect(() => {
    let stop = false;
    const load = async () => {
      try {
        setErr("");
        const res = await fetchAnomalies({ windowMinutes, app, z: 3.0 });
        if (!stop) setData(res);
      } catch (e) {
        if (!stop) setErr(String(e.message || e));
      }
    };
    load();
    const id = setInterval(load, pollMs);
    return () => { stop = true; clearInterval(id); };
  }, [windowMinutes, app, pollMs]);

  if (err) {
    return <div className="m-3 p-3 rounded bg-yellow-50 text-yellow-900 text-sm">Anomaly check error: {err}</div>;
  }
  if (!data || !data.result) return null;

  const { is_spike, threshold, last_point, mean, std } = data.result;
  if (!last_point?.minute) return null;

  return (
    <div className={`m-3 p-3 rounded ${is_spike ? "bg-red-50 text-red-900 border border-red-200" : "bg-green-50 text-green-900 border border-green-200"}`}>
      <div className="text-sm font-semibold">
        {is_spike ? "Spike detected in ERROR rate" : "No spike detected"}
      </div>
      <div className="text-xs opacity-80">
        Window {windowMinutes}m · Last minute count: <b>{last_point.count}</b> · Threshold μ+3σ ≈ {threshold.toFixed(2)} (μ={mean.toFixed(2)}, σ={std.toFixed(2)})
      </div>
    </div>
  );
}
