"use client";

import { useEffect, useState } from "react";
import { API_URL, apiFetch, type ScanRecord } from "@/lib/api-client";

export default function ReportsPage() {
  const [scans, setScans] = useState<ScanRecord[]>([]);
  const [selectedScan, setSelectedScan] = useState<string>("");
  const [format, setFormat] = useState<"markdown" | "sarif" | "html" | "csv">("markdown");
  const [preview, setPreview] = useState<string>("");

  useEffect(() => {
    apiFetch<ScanRecord[]>("/api/v1/scans").then((list) => {
      setScans(list);
      if (list.length > 0) setSelectedScan(list[0].id);
    });
  }, []);

  useEffect(() => {
    if (!selectedScan) return;
    fetch(`${API_URL}/api/v1/reports/${selectedScan}?format=${format}`)
      .then((r) => r.text())
      .then(setPreview)
      .catch(console.error);
  }, [selectedScan, format]);

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="text-3xl font-bold text-white">Compliance &amp; Executive Reports</h1>
          <p className="text-sm text-gray-400 mt-1">
            Export Markdown, HTML, SARIF 2.1.0, and CSV mapped to NIST IR 8547, CERT-In, RBI, DPDP, and OWASP ASVS.
          </p>
        </div>

        <div className="flex gap-2">
          <select
            value={selectedScan}
            onChange={(e) => setSelectedScan(e.target.value)}
            className="rounded-lg border border-white/15 bg-[#161b22] px-3 py-2 text-sm text-white font-mono"
          >
            {scans.map((s) => (
              <option key={s.id} value={s.id}>
                {s.kind} · {s.id.slice(0, 8)}
              </option>
            ))}
          </select>

          <select
            value={format}
            onChange={(e) => setFormat(e.target.value as "markdown" | "sarif" | "html" | "csv")}
            className="rounded-lg border border-white/15 bg-[#161b22] px-3 py-2 text-sm text-white font-mono"
          >
            <option value="markdown">Markdown</option>
            <option value="sarif">SARIF 2.1.0</option>
            <option value="html">HTML</option>
            <option value="csv">CSV</option>
          </select>
        </div>
      </div>

      <div className="rounded-xl border border-white/10 bg-[#0d1117] overflow-hidden">
        <div className="px-4 py-3 bg-[#161b22] border-b border-white/10 text-xs font-mono text-gray-400">
          Report Preview ({format.toUpperCase()})
        </div>
        <pre className="p-4 text-xs font-mono text-gray-200 overflow-x-auto max-h-[500px] whitespace-pre-wrap">
          {preview || "Run a scan on Overview to generate reports."}
        </pre>
      </div>
    </div>
  );
}
