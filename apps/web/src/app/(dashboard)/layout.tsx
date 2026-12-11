"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { useEffect, useState } from "react";
import {
  Activity,
  ArrowLeft,
  Crosshair,
  FileText,
  Layers,
  Shield,
  ShieldAlert,
  Sliders,
  Zap,
} from "lucide-react";
import { API_URL, LANDING_URL } from "@/lib/api-client";

const NAV_ITEMS = [
  { href: "/overview", label: "Live Scan & Overview", icon: Activity },
  { href: "/shield", label: "Shield Auth & Risk", icon: Shield },
  { href: "/targets", label: "Targets & Verify", icon: Crosshair },
  { href: "/findings", label: "Findings", icon: ShieldAlert },
  { href: "/cbom", label: "CycloneDX CBOM", icon: Layers },
  { href: "/migration-plan", label: "PQ Config & Migration", icon: Zap },
  { href: "/reports", label: "Reports", icon: FileText },
  { href: "/settings", label: "ScopeGuard & Settings", icon: Sliders },
];

export default function DashboardLayout({ children }: { children: React.ReactNode }) {
  const pathname = usePathname();
  const [apiStatus, setApiStatus] = useState<"checking" | "online" | "offline">("checking");

  useEffect(() => {
    let mounted = true;
    const check = async () => {
      try {
        const res = await fetch(`${API_URL}/health`);
        if (mounted) setApiStatus(res.ok ? "online" : "offline");
      } catch {
        if (mounted) setApiStatus("offline");
      }
    };
    check();
    const timer = setInterval(check, 10000);
    return () => {
      mounted = false;
      clearInterval(timer);
    };
  }, []);

  return (
    <div className="min-h-screen bg-[#02040a] text-[#ededed] flex flex-col">
      {/* Top Bar matching Landing Navbar */}
      <header className="sticky top-0 z-50 h-16 bg-[#02040a]/90 backdrop-blur-md border-b border-white/20 px-6 flex items-center justify-between">
        <div className="flex items-center gap-4">
          <Link href="/overview" className="flex items-center gap-2.5 group">
            <div className="w-8 h-8 rounded-lg bg-gradient-to-br from-blue-500 to-blue-700 flex items-center justify-center text-white shadow-[0_0_15px_rgba(37,99,235,0.5)]">
              <Shield className="w-5 h-5" />
            </div>
            <span className="font-bold text-xl tracking-tight text-white">KAVACH</span>
            <span className="text-[11px] font-mono px-2 py-0.5 rounded bg-blue-500/10 text-blue-400 border border-blue-500/20">
              CONSOLE
            </span>
          </Link>
        </div>

        <div className="flex items-center gap-4">
          <div className="flex items-center gap-2 text-xs font-mono px-3 py-1.5 rounded-md bg-[#0d1117] border border-white/10">
            <span
              className={`w-2 h-2 rounded-full ${
                apiStatus === "online"
                  ? "bg-green-500 shadow-[0_0_8px_#22c55e]"
                  : apiStatus === "checking"
                  ? "bg-yellow-400 animate-pulse"
                  : "bg-rose-500"
              }`}
            />
            <span className="text-gray-300">
              API {apiStatus === "online" ? "Connected" : apiStatus === "checking" ? "Checking..." : "Offline"}
            </span>
          </div>

          <a
            href={LANDING_URL}
            className="flex items-center gap-1.5 text-xs font-medium text-gray-300 hover:text-white bg-white/5 hover:bg-white/10 border border-white/10 px-3 py-1.5 rounded-md transition-colors"
          >
            <ArrowLeft className="w-3.5 h-3.5" /> Landing
          </a>
        </div>
      </header>

      <div className="flex flex-1">
        {/* Sidebar */}
        <aside className="w-64 shrink-0 border-r border-white/20 bg-[#02040a] p-4 flex flex-col justify-between">
          <nav className="space-y-1">
            {NAV_ITEMS.map((item) => {
              const Icon = item.icon;
              const active = pathname === item.href || pathname.startsWith(`${item.href}/`);
              return (
                <Link
                  key={item.href}
                  href={item.href}
                  className={`flex items-center gap-3 rounded-lg px-3 py-2.5 text-sm font-medium transition-colors ${
                    active
                      ? "bg-blue-600/15 text-blue-400 border border-blue-500/30"
                      : "text-gray-400 hover:bg-white/5 hover:text-white border border-transparent"
                  }`}
                >
                  <Icon className="w-4 h-4 shrink-0" />
                  <span>{item.label}</span>
                </Link>
              );
            })}
          </nav>

          <div className="rounded-xl bg-[#0d1117] border border-white/10 p-4 text-xs space-y-1.5">
            <div className="font-mono text-blue-400 uppercase tracking-wider">ScopeGuard Active</div>
            <p className="text-gray-400 leading-relaxed">
              Passive TLS/repo scans run immediately. Active scans require verified ownership.
            </p>
          </div>
        </aside>

        {/* Main Content */}
        <main className="flex-1 p-8 max-w-6xl">{children}</main>
      </div>
    </div>
  );
}
