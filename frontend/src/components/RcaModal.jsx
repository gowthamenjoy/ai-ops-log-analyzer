import React from "react";

export default function RcaModal({ open, onClose, rca }) {
  if (!open) return null;

  const field = (label, value) => (
    <div className="mb-3">
      <div className="text-sm font-semibold opacity-70">{label}</div>
      <div className="text-sm whitespace-pre-wrap">{value}</div>
    </div>
  );

  return (
    <div className="fixed inset-0 bg-black/40 flex items-center justify-center z-50">
      <div className="bg-white w-full max-w-3xl rounded-xl shadow-xl p-6">
        <div className="flex items-center justify-between mb-4">
          <h2 className="text-xl font-bold">AI RCA</h2>
          <button className="px-3 py-1 rounded bg-gray-200 hover:bg-gray-300" onClick={onClose}>
            Close
          </button>
        </div>

        {!rca ? (
          <div>Loading...</div>
        ) : rca.error ? (
          <div className="text-red-600">{rca.error}</div>
        ) : (
          <>
            {field("Summary", rca.summary || "")}
            {field("Likely Root Cause", rca.root_cause || "")}

            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
              <div>
                <div className="text-sm font-semibold opacity-70 mb-2">Diagnostic Steps</div>
                <ol className="list-decimal list-inside space-y-1 text-sm">
                  {(rca.diagnostic_steps || []).map((s, i) => <li key={i}>{s}</li>)}
                </ol>
              </div>
              <div>
                <div className="text-sm font-semibold opacity-70 mb-2">Remediation Steps</div>
                <ol className="list-decimal list-inside space-y-1 text-sm">
                  {(rca.remediation_steps || []).map((s, i) => <li key={i}>{s}</li>)}
                </ol>
              </div>
            </div>

            <div className="mt-4 text-sm opacity-70">
              Confidence: {(rca.confidence ?? 0).toFixed(2)} · Pattern: {rca._ctx?.template_hash?.slice(0,8)} · App: {rca._ctx?.app}
            </div>
          </>
        )}
      </div>
    </div>
  );
}
