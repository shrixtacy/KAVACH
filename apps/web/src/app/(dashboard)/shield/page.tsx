"use client";

import { useEffect, useState } from "react";
import { Key, Lock, RefreshCw, Shield, ShieldCheck, Trash2 } from "lucide-react";
import { apiFetch } from "@/lib/api-client";

interface PostureData {
  baseline_score: number;
  verified_score: number;
  shield_active: boolean;
  layers: Array<{ layer: string; protection: string; verified: boolean }>;
}

interface SessionItem {
  id: string;
  user_id: string;
  family_id: string;
  token_format: string;
  dpop_jkt: string | null;
  status: string;
}

interface RiskItem {
  id: string;
  user_id: string;
  score: number;
  decision: string;
  scan_tightened: boolean;
  reasons: string[];
}

export default function ShieldPage() {
  const [posture, setPosture] = useState<PostureData | null>(null);
  const [sessions, setSessions] = useState<SessionItem[]>([]);
  const [risks, setRisks] = useState<RiskItem[]>([]);
  const [apiKeyResult, setApiKeyResult] = useState<string | null>(null);

  const [userId, setUserId] = useState("alice@example.com");
  const [tokenFormat, setTokenFormat] = useState<"hybrid_jwt" | "opaque">("hybrid_jwt");
  const [deviceKnown, setDeviceKnown] = useState(true);
  const [impossibleTravel, setImpossibleTravel] = useState(false);
  const [authResponse, setAuthResponse] = useState<Record<string, unknown> | null>(null);
  const [refreshStatus, setRefreshStatus] = useState<string | null>(null);

  const load = async () => {
    const [p, s, r] = await Promise.all([
      apiFetch<PostureData>("/api/v1/shield/posture"),
      apiFetch<SessionItem[]>("/api/v1/shield/sessions"),
      apiFetch<RiskItem[]>("/api/v1/shield/risk-events"),
    ]);
    setPosture(p);
    setSessions(s);
    setRisks(r);
  };

  useEffect(() => {
    load().catch(console.error);
  }, []);

  const mintApiKey = async () => {
    const res = await apiFetch<{ api_key: string }>("/api/v1/shield/api-keys", {
      method: "POST",
      body: JSON.stringify({ name: "console-demo", policy: "hybrid-preferred" }),
    });
    setApiKeyResult(res.api_key);
    await load();
  };

  const runAuth = async (e: React.FormEvent) => {
    e.preventDefault();
    setRefreshStatus(null);
    const res = await apiFetch<Record<string, unknown>>("/api/v1/shield/authenticate", {
      method: "POST",
      body: JSON.stringify({
        user_id: userId,
        token_format: tokenFormat,
        device_known: deviceKnown,
        impossible_travel: impossibleTravel,
      }),
    });
    setAuthResponse(res);
    await load();
  };

  const testReuseDetection = async () => {
    const rt = authResponse?.refresh_token as string | undefined;
    if (!rt) return;
    // First rotation succeeds
    await apiFetch("/api/v1/shield/token/refresh", {
      method: "POST",
      body: JSON.stringify({ refresh_token: rt, token_format: tokenFormat }),
    });
    // Second use of same refresh token triggers family revocation
    try {
      await apiFetch("/api/v1/shield/token/refresh", {
        method: "POST",
        body: JSON.stringify({ refresh_token: rt, token_format: tokenFormat }),
      });
    } catch (err) {
      setRefreshStatus(err instanceof Error ? err.message : "Reuse detected");
    }
    await load();
  };

  const revokeFamily = async (familyId: string) => {
    await apiFetch("/api/v1/shield/token/revoke", {
      method: "POST",
      body: JSON.stringify({ family_id: familyId }),
    });
    await load();
  };

  return (
    <div className="space-y-8">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="text-3xl font-bold text-white">KAVACH Shield — Active PQ Auth &amp; Risk</h1>
          <p className="text-sm text-gray-400 mt-1">
            ML-DSA-65 + Ed25519 hybrid tokens, Opaque tokens, DPoP device binding, MFA, and scan-tightened adaptive risk.
          </p>
        </div>

        <button
          onClick={mintApiKey}
          className="flex items-center gap-2 rounded-lg bg-blue-600 hover:bg-blue-500 px-4 py-2 text-sm font-semibold text-white cursor-pointer"
        >
          <Key className="w-4 h-4" /> Mint kv_live Key
        </button>
      </div>

      {apiKeyResult && (
        <div className="rounded-xl border border-green-500/30 bg-green-500/10 p-4 text-xs font-mono text-green-300">
          API Key Created: <strong>{apiKeyResult}</strong> — Use with{" "}
          <code>Shield(api_key=&quot;{apiKeyResult}&quot;, policy=&quot;hybrid-preferred&quot;)</code>
        </div>
      )}

      {/* Continuous Posture Score Boost */}
      {posture && (
        <div className="rounded-2xl border border-white/15 bg-[#0d1117] p-6 space-y-4">
          <div className="flex flex-wrap items-center justify-between gap-4">
            <div>
              <div className="text-xs font-mono text-blue-400 uppercase">Continuous Verification</div>
              <div className="text-2xl font-bold text-white mt-1">
                Quantum Readiness Score: <span className="text-gray-400">{posture.baseline_score}</span> →{" "}
                <span className="text-green-400">{posture.verified_score} / 100</span>
              </div>
            </div>
            <span className="text-xs font-mono px-3 py-1 rounded bg-green-500/15 text-green-400 border border-green-500/30">
              {posture.shield_active ? "Shield Active & Verified" : "Mint Key or Authenticate to Activate"}
            </span>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-3 gap-3">
            {posture.layers.map((l) => (
              <div key={l.layer} className="rounded-lg border border-white/10 bg-[#161b22] p-3 text-xs">
                <div className="flex items-center gap-2 font-semibold text-white">
                  <ShieldCheck className="w-3.5 h-3.5 text-blue-400" />
                  {l.layer}
                </div>
                <p className="text-gray-400 mt-1">{l.protection}</p>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Authenticate & Risk Simulator */}
      <div className="rounded-2xl border border-white/15 bg-[#0d1117] p-6 space-y-4">
        <div className="flex items-center gap-2 text-xs font-mono uppercase text-blue-400">
          <Lock className="w-4 h-4" /> Test Shield Authenticate &amp; Adaptive Risk Engine
        </div>

        <form onSubmit={runAuth} className="grid grid-cols-1 md:grid-cols-12 gap-3 items-center">
          <input
            type="text"
            value={userId}
            onChange={(e) => setUserId(e.target.value)}
            className="md:col-span-4 rounded-lg border border-white/15 bg-[#02040a] px-3 py-2 text-sm text-white font-mono"
          />
          <select
            value={tokenFormat}
            onChange={(e) => setTokenFormat(e.target.value as "hybrid_jwt" | "opaque")}
            className="md:col-span-3 rounded-lg border border-white/15 bg-[#161b22] px-3 py-2 text-sm text-white"
          >
            <option value="hybrid_jwt">Hybrid JWT (Ed25519+ML-DSA-65, ~3.3KB)</option>
            <option value="opaque">Opaque Reference Token (Compact)</option>
          </select>
          <label className="md:col-span-2 flex items-center gap-2 text-xs text-gray-300">
            <input type="checkbox" checked={deviceKnown} onChange={(e) => setDeviceKnown(e.target.checked)} />
            Known Device
          </label>
          <label className="md:col-span-2 flex items-center gap-2 text-xs text-gray-300">
            <input type="checkbox" checked={impossibleTravel} onChange={(e) => setImpossibleTravel(e.target.checked)} />
            Impossible Travel
          </label>
          <button
            type="submit"
            className="md:col-span-1 rounded-lg bg-blue-600 hover:bg-blue-500 px-3 py-2 text-sm font-semibold text-white cursor-pointer"
          >
            Auth
          </button>
        </form>

        {authResponse && (
          <div className="space-y-3">
            <div className="flex items-center gap-3">
              {Boolean(authResponse.refresh_token) && (
                <button
                  onClick={testReuseDetection}
                  className="flex items-center gap-1.5 rounded-md border border-amber-500/30 bg-amber-500/10 px-3 py-1.5 text-xs font-mono text-amber-300 cursor-pointer"
                >
                  <RefreshCw className="w-3.5 h-3.5" /> Simulate Refresh Reuse Attack
                </button>
              )}
              {refreshStatus && <span className="text-xs font-mono text-rose-400">{refreshStatus}</span>}
            </div>
            <pre className="p-4 rounded-lg bg-[#02040a] border border-white/10 text-xs font-mono text-blue-200 overflow-x-auto max-h-64">
              {JSON.stringify(authResponse, null, 2)}
            </pre>
          </div>
        )}
      </div>

      {/* Sessions & Risk Events */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="rounded-xl border border-white/10 bg-[#0d1117] overflow-hidden">
          <div className="px-4 py-3 bg-[#161b22] border-b border-white/10 text-xs font-mono text-gray-300 flex items-center gap-2">
            <Shield className="w-3.5 h-3.5 text-blue-400" /> DPoP Sessions ({sessions.length})
          </div>
          <div className="divide-y divide-white/10 max-h-72 overflow-y-auto">
            {sessions.map((s) => (
              <div key={s.id} className="p-3 flex items-center justify-between text-xs">
                <div>
                  <div className="font-mono text-white">{s.user_id} · {s.token_format}</div>
                  <div className="text-gray-500 font-mono">fam: {s.family_id} · {s.status}</div>
                </div>
                {s.status === "active" && (
                  <button
                    onClick={() => revokeFamily(s.family_id)}
                    className="text-rose-400 hover:text-rose-300 flex items-center gap-1 cursor-pointer"
                  >
                    <Trash2 className="w-3.5 h-3.5" /> Revoke
                  </button>
                )}
              </div>
            ))}
          </div>
        </div>

        <div className="rounded-xl border border-white/10 bg-[#0d1117] overflow-hidden">
          <div className="px-4 py-3 bg-[#161b22] border-b border-white/10 text-xs font-mono text-gray-300">
            Adaptive Risk Events ({risks.length})
          </div>
          <div className="divide-y divide-white/10 max-h-72 overflow-y-auto">
            {risks.map((r) => (
              <div key={r.id} className="p-3 text-xs space-y-1">
                <div className="flex justify-between font-mono">
                  <span className="text-white">{r.user_id}</span>
                  <span className={r.decision === "ALLOW" ? "text-green-400" : "text-rose-400"}>
                    {r.decision} (score {r.score})
                  </span>
                </div>
                {r.reasons.length > 0 && <div className="text-gray-400">{r.reasons.join(" · ")}</div>}
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
}
