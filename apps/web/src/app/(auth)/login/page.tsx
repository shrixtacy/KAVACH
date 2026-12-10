export default function LoginPage() {
  return (
    <main className="flex min-h-screen items-center justify-center p-6">
      <div className="w-full max-w-md rounded-xl border border-slate-800 bg-slate-900 p-8 shadow-xl">
        <h1 className="text-2xl font-bold text-cyan-400">KAVACH</h1>
        <p className="mt-2 text-sm text-slate-400">
          Sign in to the Quantum-Readiness &amp; Agentic Pentest Control Plane
        </p>
        <form className="mt-6 space-y-4">
          <input
            type="email"
            placeholder="admin@kavach.local"
            className="w-full rounded-lg border border-slate-700 bg-slate-950 px-3 py-2 text-sm"
          />
          <input
            type="password"
            placeholder="••••••••"
            className="w-full rounded-lg border border-slate-700 bg-slate-950 px-3 py-2 text-sm"
          />
          <a
            href="/overview"
            className="block w-full rounded-lg bg-cyan-500 py-2 text-center text-sm font-semibold text-slate-950 hover:bg-cyan-400"
          >
            Continue to Dashboard
          </a>
        </form>
      </div>
    </main>
  );
}
