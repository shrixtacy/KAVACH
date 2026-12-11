"use client";

import { useEffect, useState } from "react";
import { CheckCircle2, Loader2, Play, ShieldAlert, Sparkles } from "lucide-react";
import {
  apiFetch,
  type Finding,
  type ScanRecord,
  type ScoreReport,
  type Target,
} from "@/lib/api-client";

const PIPELINE_STEPS = [
  "Register target & apply ScopeGuard",
  "Execute TLS PQ probe / Repo crypto scanners",
  "Normalize findings & generate CycloneDX 1.6 CBOM",
  "Compute Quantum Readiness Score",
];

export default function OverviewPage() {
  const [targetInput, setTargetInput] = useState("github.com");
  const [targetType, setTargetType] = useState<"domain" | "url" | "git_repo">("domain");
  const [scanKind, setScanKind] = useState<"crypto" | "full">("crypto");
  const [running, setRunning] = useState(false);
  const [activeStep, setActiveStep] = useState<number>(-1);
  const [error, setError] = useState<string | null>(null);

  const [targets, setTargets] = useState<Target[]>([]);
  const [findings, setFindings] = useState<Finding[]>([]);
  const [scans, setScans] = useState<ScanRecord[]>([]);
  const [latestScore, setLatestScore] = useState<ScoreReport | null>(null);

  const loadDashboard = async () => {
    try {
      const [tList, fList, sList] = await Promise.all([
        apiFetch<Target[]>("/api/v1/targets"),
        apiFetch<Finding[]>("/api/v1/findings"),
        apiFetch<ScanRecord[]>("/api/v1/scans"),
      ]);
      setTargets(tList);
      setFindings(fList);
      setScans(sList);
      if (tList.length > 0 && !latestScore) {
        const sc = await apiFetch<ScoreReport>(`/api/v1/score/${tList[tList.length - 1].id}`);
        setLatestScore(sc);
      }
    } catch (err) {
      console.error(err);
    }
  };

  useEffect(() => {
    loadDashboard();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  const handleRunLiveScan = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!targetInput.trim()) return;
    setRunning(true);
    setError(null);
    setActiveStep(0);

    try {
      // Step 1: Register target
      const target = await apiFetch<Target>("/api/v1/targets", {
        method: "POST",
        body: JSON.stringify({ type: targetType, value: targetInput.trim() }),
      });

      setActiveStep(1);
      // Step 2: Run passive scan
      await apiFetch<ScanRecord>("/api/v1/scans", {
        method: "POST",
        body: JSON.stringify({
          target_id: target.id,
          kind: scanKind,
          mode: "passive",
          ports: [443],
        }),
      });

      setActiveStep(2);
      // Step 3: Fetch score & CBOM
      const score = await apiFetch<ScoreReport>(`/api/v1/score/${target.id}`);
      setLatestScore(score);

      setActiveStep(3);
      await loadDashboard();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Scan failed");
    } finally {
      setRunning(false);
    }
  };

  return (
    <div className="space-y-8">
      <div className="flex flex-col md:flex-row md:items-end justify-between gap-4">
        <div>
          <h1 className="text-3xl font-bold text-white tracking-tight">Live Scan &amp; Overview</h1>
          <p className="text-sm text-gray-400 mt-1">
            Execute real-time Quantum-Readiness &amp; CBOM scans against any domain or local repository.
          </p>
        </div>
      </div>

      {/* Live Scan Executor Card */}
      <div className="rounded-2xl border border-white/15 bg-[#0d1117] p-6 shadow-2xl">
        <div className="flex items-center gap-2 text-xs font-mono uppercase tracking-wider text-blue-400 mb-4">
          <Sparkles className="w-4 h-4" />
          Execute Live Task
        </div>

        <form onSubmit={handleRunLiveScan} className="grid grid-cols-1 md:grid-cols-12 gap-3">
          <select
            value={targetType}
            onChange={(e) => setTargetType(e.target.value as "domain" | "url" | "git_repo")}
            className="md:col-span-2 rounded-lg border border-white/15 bg-[#161b22] px-3 py-2.5 text-sm text-white focus:outline-none focus:border-blue-500"
          >
            <option value="domain">Domain</option>
            <option value="url">URL</option>
            <option value="git_repo">Local Repo</option>
          </select>

          <input
            type="text"
            value={targetInput}
            onChange={(e) => setTargetInput(e.target.value)}
            placeholder="e.g. github.com, goodpup-crm-ten.vercel.app, or labs/legacy-rsa-app"
            className="md:col-span-6 rounded-lg border border-white/15 bg-[#02040a] px-4 py-2.5 text-sm text-white font-mono focus:outline-none focus:border-blue-500"
          />

          <select
            value={scanKind}
            onChange={(e) => setScanKind(e.target.value as "crypto" | "full")}
            className="md:col-span-2 rounded-lg border border-white/15 bg-[#161b22] px-3 py-2.5 text-sm text-white focus:outline-none focus:border-blue-500"
          >
            <option value="crypto">Crypto + PQ</option>
            <option value="full">Full Passive</option>
          </select>

          <button
            type="submit"
            disabled={running}
            className="md:col-span-2 flex items-center justify-center gap-2 rounded-lg bg-blue-600 hover:bg-blue-500 disabled:opacity-50 px-4 py-2.5 text-sm font-semibold text-white transition-colors shadow-[0_0_20px_rgba(37,99,235,0.4)] cursor-pointer"
          >
            {running ? <Loader2 className="w-4 h-4 animate-spin" /> : <Play className="w-4 h-4" />}
            {running ? "Scanning..." : "Run Scan"}
          </button>
        </form>

        {/* Live Progress Tracker */}
        {activeStep >= 0 && (
          <div className="mt-6 grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-3 pt-5 border-t border-white/10">
            {PIPELINE_STEPS.map((label, idx) => {
              const done = !running ? activeStep >= idx : activeStep > idx;
              const current = running && activeStep === idx;
              return (
                <div
                  key={label}
                  className={`rounded-lg border p-3 text-xs flex items-center gap-2.5 ${
                    done
                      ? "bg-green-500/10 border-green-500/30 text-green-300"
                      : current
                      ? "bg-blue-500/15 border-blue-500/40 text-blue-300"
                      : "bg-[#161b22] border-white/5 text-gray-500"
                  }`}
                >
                  {done ? (
                    <CheckCircle2 className="w-4 h-4 shrink-0 text-green-400" />
                  ) : current ? (
                    <Loader2 className="w-4 h-4 shrink-0 animate-spin text-blue-400" />
                  ) : (
                    <div className="w-4 h-4 rounded-full border border-gray-600 shrink-0" />
                  )}
                  <span className="font-mono">{label}</span>
                </div>
              );
            })}
          </div>
        )}

        {error && (
          <div className="mt-4 rounded-lg border border-rose-500/30 bg-rose-500/10 p-3 text-xs text-rose-300 font-mono">
            {error}
          </div>
        )}
      </div>

      {/* Metrics Row */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        <div className="rounded-xl border border-white/10 bg-[#0d1117] p-5">
          <p className="text-xs font-mono uppercase text-gray-400">Latest Quantum Score</p>
          <p className="mt-2 text-4xl font-bold text-blue-400">
            {latestScore ? `${latestScore.score} / 100` : "—"}
          </p>
          <p className="mt-1 text-xs text-gray-400">
            {latestScore ? `Grade ${latestScore.grade} · ${latestScore.total_assets} crypto assets` : "Run a scan to compute"}
          </p>
        </div>

        <div className="rounded-xl border border-white/10 bg-[#0d1117] p-5">
          <p className="text-xs font-mono uppercase text-gray-400">Registered Targets</p>
          <p className="mt-2 text-4xl font-bold text-white">{targets.length}</p>
          <p className="mt-1 text-xs text-gray-400">{scans.length} total scans executed</p>
        </div>

        <div className="rounded-xl border border-white/10 bg-[#0d1117] p-5">
          <p className="text-xs font-mono uppercase text-gray-400">Discovered Findings</p>
          <p className="mt-2 text-4xl font-bold text-rose-400">{findings.length}</p>
          <p className="mt-1 text-xs text-gray-400">Deduplicated across all scans</p>
        </div>
      </div>

      {/* Recent Findings Preview */}
      <div className="rounded-2xl border border-white/10 bg-[#0d1117] overflow-hidden">
        <div className="px-6 py-4 bg-[#161b22] border-b border-white/10 flex items-center justify-between">
          <div className="flex items-center gap-2 text-sm font-semibold text-white">
            <ShieldAlert className="w-4 h-4 text-blue-400" />
            Recent Findings
          </div>
          <span className="text-xs font-mono text-gray-400">{findings.length} total</span>
        </div>
        {findings.length === 0 ? (
          <div className="p-8 text-center text-sm text-gray-500">
            No findings yet. Enter a domain or local repo above (e.g. <code>labs/legacy-rsa-app</code>) and click <strong>Run Scan</strong>.
          </div>
        ) : (
          <div className="divide-y divide-white/10">
            {findings.slice(0, 8).map((f) => (
              <div key={f.id} className="px-6 py-4 flex items-center justify-between gap-4 hover:bg-white/[0.02]">
                <div>
                  <div className="flex items-center gap-2.5">
                    <span
                      className={`text-[10px] font-mono uppercase px-2 py-0.5 rounded border ${
                        f.severity === "high" || f.severity === "critical"
                          ? "bg-rose-500/10 text-rose-400 border-rose-500/30"
                          : "bg-amber-500/10 text-amber-400 border-amber-500/30"
                      }`}
                    >
                      {f.severity}
                    </span>
                    <span className="text-sm font-medium text-white">{f.title}</span>
                  </div>
                  <p className="text-xs text-gray-400 mt-1 font-mono">
                    {f.data?.source_tool || "kavach"} · {f.data?.location?.host || f.data?.location?.file_path || f.data?.location?.url || "target"}
                  </p>
                </div>
                <span className="text-xs font-mono text-gray-400 uppercase">{f.status}</span>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
