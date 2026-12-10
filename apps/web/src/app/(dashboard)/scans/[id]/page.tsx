export default async function ScanDetailPage({
  params,
}: {
  params: Promise<{ id: string }>;
}) {
  const { id } = await params;
  return (
    <div className="space-y-4">
      <h1 className="text-2xl font-bold">Scan Execution: {id}</h1>
      <p className="text-sm text-slate-400">Live scanner &amp; agentic pentest progress.</p>
    </div>
  );
}
