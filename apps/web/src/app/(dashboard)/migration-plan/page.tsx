"use client";

import { useState } from "react";
import { Copy, Zap } from "lucide-react";
import { apiFetch } from "@/lib/api-client";

export default function MigrationPlanPage() {
  const [kind, setKind] = useState("nginx");
  const [domain, setDomain] = useState("app.example.com");
  const [upstream, setUpstream] = useState("http://127.0.0.1:8080");
  const [config, setConfig] = useState<string>("");
  const [copied, setCopied] = useState(false);

  const generate = async (e: React.FormEvent) => {
    e.preventDefault();
    const res = await apiFetch<{ config: string }>("/api/v1/remediations", {
      method: "POST",
      body: JSON.stringify({ kind, domain, upstream }),
    });
    setConfig(res.config);
    setCopied(false);
  };

  const copyConfig = () => {
    navigator.clipboard.writeText(config);
    setCopied(true);
  };

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-3xl font-bold text-white">PQ Config Generator &amp; Migration Plan</h1>
        <p className="text-sm text-gray-400 mt-1">
          Generate hybrid-PQC (<code>X25519MLKEM768</code>) reverse-proxy configurations in one click.
        </p>
      </div>

      <form onSubmit={generate} className="rounded-xl border border-white/10 bg-[#0d1117] p-5 grid grid-cols-1 md:grid-cols-4 gap-3">
        <select
          value={kind}
          onChange={(e) => setKind(e.target.value)}
          className="rounded-lg border border-white/15 bg-[#161b22] px-3 py-2 text-sm text-white"
        >
          <option value="nginx">nginx (OpenSSL 3.5+)</option>
          <option value="caddy">Caddy</option>
          <option value="envoy">Envoy</option>
          <option value="haproxy">HAProxy</option>
          <option value="apache">Apache httpd</option>
        </select>

        <input
          type="text"
          value={domain}
          onChange={(e) => setDomain(e.target.value)}
          placeholder="app.example.com"
          className="rounded-lg border border-white/15 bg-[#02040a] px-3 py-2 text-sm text-white font-mono"
        />

        <input
          type="text"
          value={upstream}
          onChange={(e) => setUpstream(e.target.value)}
          placeholder="http://127.0.0.1:8080"
          className="rounded-lg border border-white/15 bg-[#02040a] px-3 py-2 text-sm text-white font-mono"
        />

        <button
          type="submit"
          className="flex items-center justify-center gap-2 rounded-lg bg-blue-600 hover:bg-blue-500 px-4 py-2 text-sm font-semibold text-white cursor-pointer"
        >
          <Zap className="w-4 h-4" /> Generate Config
        </button>
      </form>

      {config && (
        <div className="rounded-xl border border-white/10 bg-[#0d1117] overflow-hidden">
          <div className="px-4 py-3 bg-[#161b22] border-b border-white/10 flex items-center justify-between">
            <span className="text-xs font-mono text-gray-300">{kind} — X25519MLKEM768</span>
            <button
              onClick={copyConfig}
              className="flex items-center gap-1.5 text-xs text-blue-400 hover:text-blue-300 cursor-pointer"
            >
              <Copy className="w-3.5 h-3.5" /> {copied ? "Copied!" : "Copy"}
            </button>
          </div>
          <pre className="p-4 text-xs font-mono text-green-300 overflow-x-auto">{config}</pre>
        </div>
      )}
    </div>
  );
}
