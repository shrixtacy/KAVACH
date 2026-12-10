export default function OverviewPage() {
  return (
    <div className="space-y-6">
      <h1 className="text-2xl font-bold">Quantum-Readiness Overview</h1>
      <div className="grid grid-cols-1 gap-4 md:grid-cols-3">
        <div className="rounded-xl border border-slate-800 bg-slate-900 p-5">
          <p className="text-xs uppercase text-slate-400">Quantum Readiness Score</p>
          <p className="mt-2 text-4xl font-bold text-cyan-400">84 / 100</p>
          <p className="mt-1 text-xs text-slate-400">Grade B · Hybrid-PQC recommended</p>
        </div>
        <div className="rounded-xl border border-slate-800 bg-slate-900 p-5">
          <p className="text-xs uppercase text-slate-400">CBOM Crypto Assets</p>
          <p className="mt-2 text-4xl font-bold text-amber-400">12</p>
          <p className="mt-1 text-xs text-slate-400">CycloneDX 1.6 tracked components</p>
        </div>
        <div className="rounded-xl border border-slate-800 bg-slate-900 p-5">
          <p className="text-xs uppercase text-slate-400">Validated Findings</p>
          <p className="mt-2 text-4xl font-bold text-rose-400">3</p>
          <p className="mt-1 text-xs text-slate-400">0 safety violations · ScopeGuard active</p>
        </div>
      </div>
    </div>
  );
}
