export default function TargetsPage() {
  return (
    <div className="space-y-4">
      <h1 className="text-2xl font-bold">Targets &amp; Ownership Verification</h1>
      <p className="text-sm text-slate-400">
        Register domains, URLs, or Git repositories and verify ownership via DNS TXT or{" "}
        <code>.well-known/kavach-verification.txt</code> before active scanning.
      </p>
      <div className="rounded-xl border border-slate-800 bg-slate-900 p-5 text-sm text-slate-300">
        Connect to <code>POST /api/v1/targets</code> to add and verify targets.
      </div>
    </div>
  );
}
