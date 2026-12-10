export default function MigrationPlanPage() {
  return (
    <div className="space-y-4">
      <h1 className="text-2xl font-bold">PQC Migration Plan</h1>
      <ol className="list-inside list-decimal space-y-2 text-sm text-slate-300">
        <li>Phase 1 (Quick Wins): Replace MD5/SHA-1 with SHA-256/SHA3-256.</li>
        <li>Phase 2 (Hybrid TLS): Deploy <code>X25519MLKEM768</code> via nginx/Caddy or Rust <code>pq-gateway</code>.</li>
        <li>Phase 3 (Signatures &amp; SDK): Adopt <code>ML-DSA-65</code> via <code>kavach-crypto</code>.</li>
      </ol>
    </div>
  );
}
