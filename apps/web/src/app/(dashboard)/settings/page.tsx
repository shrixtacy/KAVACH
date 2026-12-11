export default function SettingsPage() {
  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-3xl font-bold text-white">ScopeGuard &amp; Settings</h1>
        <p className="text-sm text-gray-400 mt-1">
          Centralized security policy, SSRF protection, and control-plane endpoints.
        </p>
      </div>

      <div className="rounded-xl border border-white/10 bg-[#0d1117] p-6 space-y-3 text-sm">
        <div className="flex justify-between border-b border-white/10 pb-3">
          <span className="text-gray-400">Control Plane API</span>
          <span className="font-mono text-blue-400">http://127.0.0.1:8000</span>
        </div>
        <div className="flex justify-between border-b border-white/10 pb-3">
          <span className="text-gray-400">SSRF / Private IP Blocking</span>
          <span className="font-mono text-green-400">Enforced (RFC1918 + 169.254.0.0/16)</span>
        </div>
        <div className="flex justify-between">
          <span className="text-gray-400">Active Scan Verification</span>
          <span className="font-mono text-green-400">Required (DNS TXT / .well-known)</span>
        </div>
      </div>
    </div>
  );
}
