"use client";

import { useEffect, useState } from "react";
import { apiFetch, type Finding } from "@/lib/api-client";

export default function FindingsPage() {
  const [findings, setFindings] = useState<Finding[]>([]);
  const [severityFilter, setSeverityFilter] = useState<string>("all");

  const load = async () => {
    const query = severityFilter === "all" ? "" : `?severity=${severityFilter}`;
    setFindings(await apiFetch<Finding[]>(`/api/v1/findings${query}`));
  };

  useEffect(() => {
    load();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [severityFilter]);

  const updateStatus = async (id: string, status: string) => {
    await apiFetch(`/api/v1/findings/${id}`, {
      method: "PATCH",
      body: JSON.stringify({ status }),
    });
    await load();
  };

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="text-3xl font-bold text-white">Unified Findings</h1>
          <p className="text-sm text-gray-400 mt-1">
            Deduplicated cryptographic, vulnerability, secret, and dependency findings.
          </p>
        </div>

        <select
          value={severityFilter}
          onChange={(e) => setSeverityFilter(e.target.value)}
          className="rounded-lg border border-white/15 bg-[#161b22] px-3 py-2 text-sm text-white"
        >
          <option value="all">All Severities</option>
          <option value="critical">Critical</option>
          <option value="high">High</option>
          <option value="medium">Medium</option>
          <option value="low">Low</option>
          <option value="info">Info</option>
        </select>
      </div>

      <div className="rounded-xl border border-white/10 bg-[#0d1117] divide-y divide-white/10">
        {findings.length === 0 ? (
          <div className="p-8 text-center text-sm text-gray-500">No findings match the current filter.</div>
        ) : (
          findings.map((f) => (
            <div key={f.id} className="p-5 flex flex-col md:flex-row md:items-center justify-between gap-4">
              <div className="space-y-1">
                <div className="flex items-center gap-2">
                  <span className="text-[10px] font-mono uppercase px-2 py-0.5 rounded bg-rose-500/15 text-rose-300 border border-rose-500/30">
                    {f.severity}
                  </span>
                  <span className="text-sm font-semibold text-white">{f.title}</span>
                </div>
                <p className="text-xs text-gray-400">{f.data?.description}</p>
                {f.data?.remediation?.summary && (
                  <p className="text-xs text-blue-400 font-mono">Fix: {f.data.remediation.summary}</p>
                )}
              </div>

              <select
                value={f.status}
                onChange={(e) => updateStatus(f.id, e.target.value)}
                className="rounded-md border border-white/15 bg-[#161b22] px-2.5 py-1.5 text-xs font-mono text-gray-200"
              >
                <option value="open">open</option>
                <option value="validated">validated</option>
                <option value="false_positive">false_positive</option>
                <option value="fixed">fixed</option>
                <option value="accepted">accepted</option>
              </select>
            </div>
          ))
        )}
      </div>
    </div>
  );
}
