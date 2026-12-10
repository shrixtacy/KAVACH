import Link from "next/link";

const NAV_ITEMS = [
  { href: "/overview", label: "Overview" },
  { href: "/targets", label: "Targets" },
  { href: "/findings", label: "Findings" },
  { href: "/cbom", label: "CBOM" },
  { href: "/migration-plan", label: "Migration Plan" },
  { href: "/reports", label: "Reports" },
  { href: "/settings", label: "Settings" },
];

export default function DashboardLayout({ children }: { children: React.ReactNode }) {
  return (
    <div className="flex min-h-screen">
      <aside className="w-60 border-r border-slate-800 bg-slate-950 p-5">
        <div className="text-xl font-bold tracking-wider text-cyan-400">KAVACH</div>
        <p className="mt-1 text-xs text-slate-400">Quantum &amp; Pentest Armor</p>
        <nav className="mt-8 space-y-2">
          {NAV_ITEMS.map((item) => (
            <Link
              key={item.href}
              href={item.href}
              className="block rounded-lg px-3 py-2 text-sm text-slate-300 hover:bg-slate-800 hover:text-white"
            >
              {item.label}
            </Link>
          ))}
        </nav>
      </aside>
      <main className="flex-1 p-8">{children}</main>
    </div>
  );
}
