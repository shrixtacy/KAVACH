export default function SettingsPage() {
  return (
    <div className="space-y-4">
      <h1 className="text-2xl font-bold">Settings &amp; ScopeGuard Policy</h1>
      <p className="text-sm text-slate-400">
        Manage API keys, LLM provider (LiteLLM / local Ollama), and ScopeGuard allowlists.
      </p>
    </div>
  );
}
