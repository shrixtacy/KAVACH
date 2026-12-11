"use client";

import { useEffect, useState } from "react";
import { apiFetch, type ScoreReport, type Target } from "@/lib/api-client";

export default function CbomPage() {
  const [targets, setTargets] = useState<Target[]>([]);
  const [selectedId, setSelectedId] = useState<string>("");
  const [cbom, setCbom] = useState<Record<string, unknown> | null>(null);
  const [score, setScore] = useState<ScoreReport | null>(null);

  useEffect(() => {
    apiFetch<Target[]>("/api/v1/targets").then((list) => {
      setTargets(list);
      if (list.length > 0) setSelectedId(list[0].id);
    });
  }, []);

  useEffect(() => {
    if (!selectedId) return;
    Promise.all([
      apiFetch<Record<string, unknown>>(`/api/v1/cbom/${selectedId}`),
      apiFetch<ScoreReport>(`/api/v1/score/${selectedId}`),
    ]).then(([c, s]) => {
      setCbom(c);
      setScore(s);
    });
  }, [selectedId]);

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="text-3xl font-bold text-white">CycloneDX 1.6 CBOM</h1>
          <p className="text-sm text-gray-400 mt-1">
            Cryptographic Bill of Materials &amp; Quantum Readiness explainability.
          </p>
        </div>

        <select
          value={selectedId}
          onChange={(e) => setSelectedId(e.target.value)}
          className="rounded-lg border border-white/15 bg-[#161b22] px-3 py-2 text-sm text-white font-mono"
        >
          {targets.map((t) => (
            <option key={t.id} value={t.id}>
              {t.value} ({t.type})
            </option>
          ))}
        </select>
      </div>

      {score && (
        <div className="rounded-xl border border-white/10 bg-[#0d1117] p-5 flex items-center justify-between">
          <div>
            <div className="text-xs font-mono text-gray-400 uppercase">Quantum Readiness Score</div>
            <div className="text-3xl font-bold text-blue-400 mt-1">
              {score.score} / 100 (Grade {score.grade})
            </div>
          </div>
          <div className="text-right text-xs font-mono text-gray-400">
            <div>Total Assets: {score.total_assets}</div>
            <div>Vulnerable: {score.vulnerable_assets} · Safe: {score.safe_assets}</div>
          </div>
        </div>
      )}

      <div className="rounded-xl border border-white/10 bg-[#0d1117] overflow-hidden">
        <div className="px-4 py-3 bg-[#161b22] border-b border-white/10 text-xs font-mono text-gray-400">
          CycloneDX 1.6 JSON
        </div>
        <pre className="p-4 text-xs font-mono text-blue-200 overflow-x-auto max-h-[500px]">
          {cbom ? JSON.stringify(cbom, null, 2) : "Select or scan a target to inspect its CBOM."}
        </pre>
      </div>
    </div>
  );
}
