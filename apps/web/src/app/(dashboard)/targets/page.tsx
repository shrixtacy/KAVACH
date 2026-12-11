"use client";

import { useEffect, useState } from "react";
import { CheckCircle, Play, Plus, ShieldCheck } from "lucide-react";
import { apiFetch, type Target } from "@/lib/api-client";

interface VerifyResult {
  target_id: string;
  method: string;
  token: string;
  expected_record: string;
  status: string;
}

export default function TargetsPage() {
  const [targets, setTargets] = useState<Target[]>([]);
  const [value, setValue] = useState("");
  const [type, setType] = useState<"domain" | "url" | "git_repo">("domain");
  const [verifyInfo, setVerifyInfo] = useState<VerifyResult | null>(null);
  const [statusMsg, setStatusMsg] = useState<string | null>(null);

  const load = async () => {
    try {
      setTargets(await apiFetch<Target[]>("/api/v1/targets"));
    } catch (err) {
      console.error(err);
    }
  };

  useEffect(() => {
    load();
  }, []);

  const addTarget = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!value.trim()) return;
    await apiFetch<Target>("/api/v1/targets", {
      method: "POST",
      body: JSON.stringify({ type, value: value.trim() }),
    });
    setValue("");
    await load();
  };

  const requestVerify = async (id: string, method: "dns_txt" | "well_known_file" | "passive_only") => {
    const res = await apiFetch<VerifyResult>(`/api/v1/targets/${id}/verify`, {
      method: "POST",
      body: JSON.stringify({ method }),
    });
    setVerifyInfo(res);
    await load();
  };

  const runScan = async (id: string) => {
    setStatusMsg("Running passive scan...");
    await apiFetch("/api/v1/scans", {
      method: "POST",
      body: JSON.stringify({ target_id: id, kind: "crypto", mode: "passive", ports: [443] }),
    });
    setStatusMsg("Scan completed! Check Overview or Findings.");
  };

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-3xl font-bold text-white">Targets &amp; Ownership Verification</h1>
        <p className="text-sm text-gray-400 mt-1">
          Register domains, URLs, or repositories. Active scans require DNS TXT or <code>.well-known</code> verification.
        </p>
      </div>

      <form onSubmit={addTarget} className="rounded-xl border border-white/10 bg-[#0d1117] p-4 flex flex-wrap gap-3">
        <select
          value={type}
          onChange={(e) => setType(e.target.value as "domain" | "url" | "git_repo")}
          className="rounded-lg border border-white/15 bg-[#161b22] px-3 py-2 text-sm text-white"
        >
          <option value="domain">Domain</option>
          <option value="url">URL</option>
          <option value="git_repo">Local Repo</option>
        </select>
        <input
          type="text"
          value={value}
          onChange={(e) => setValue(e.target.value)}
          placeholder="example.com or labs/legacy-rsa-app"
          className="flex-1 min-w-[220px] rounded-lg border border-white/15 bg-[#02040a] px-3 py-2 text-sm text-white font-mono"
        />
        <button
          type="submit"
          className="flex items-center gap-1.5 rounded-lg bg-blue-600 hover:bg-blue-500 px-4 py-2 text-sm font-semibold text-white cursor-pointer"
        >
          <Plus className="w-4 h-4" /> Add Target
        </button>
      </form>

      {statusMsg && (
        <div className="rounded-lg border border-blue-500/30 bg-blue-500/10 p-3 text-xs font-mono text-blue-300">
          {statusMsg}
        </div>
      )}

      {verifyInfo && (
        <div className="rounded-xl border border-green-500/30 bg-green-500/10 p-4 text-xs font-mono text-green-300 space-y-1">
          <div className="font-bold">Verification Challenge ({verifyInfo.method}) — Status: {verifyInfo.status}</div>
          <div>Expected Record: {verifyInfo.expected_record}</div>
        </div>
      )}

      <div className="rounded-xl border border-white/10 bg-[#0d1117] divide-y divide-white/10">
        {targets.length === 0 ? (
          <div className="p-6 text-sm text-gray-500">No targets registered yet.</div>
        ) : (
          targets.map((t) => (
            <div key={t.id} className="p-4 flex flex-wrap items-center justify-between gap-4">
              <div>
                <div className="flex items-center gap-2">
                  <span className="text-xs font-mono uppercase px-2 py-0.5 rounded bg-white/5 text-gray-300">
                    {t.type}
                  </span>
                  <span className="font-mono text-sm text-white">{t.value}</span>
                </div>
                <div className="text-xs text-gray-400 mt-1 flex items-center gap-1.5">
                  <CheckCircle className="w-3.5 h-3.5 text-blue-400" />
                  Status: <span className="font-mono text-gray-200">{t.verification_status}</span>
                </div>
              </div>
              <div className="flex items-center gap-2">
                <button
                  onClick={() => requestVerify(t.id, "dns_txt")}
                  className="flex items-center gap-1.5 rounded-md border border-white/15 bg-white/5 hover:bg-white/10 px-3 py-1.5 text-xs text-gray-200 cursor-pointer"
                >
                  <ShieldCheck className="w-3.5 h-3.5" /> DNS Verify
                </button>
                <button
                  onClick={() => runScan(t.id)}
                  className="flex items-center gap-1.5 rounded-md bg-blue-600 hover:bg-blue-500 px-3 py-1.5 text-xs font-semibold text-white cursor-pointer"
                >
                  <Play className="w-3.5 h-3.5" /> Scan
                </button>
              </div>
            </div>
          ))
        )}
      </div>
    </div>
  );
}
