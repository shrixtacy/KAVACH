import React from 'react';
import { ArrowUpRight } from 'lucide-react';
import { ScrollReveal } from './ScrollReveal';

const CONSOLE_URL = import.meta.env.VITE_CONSOLE_URL || 'http://localhost:3001';

export function Frameworks() {
  const stacks = [
    {
      title: "Discover & CycloneDX 1.6 CBOM",
      description: "Inspect live TLS handshakes (including X25519MLKEM768 PQ probes), source code, dependencies, SSH, and secrets into one Cryptographic Bill of Materials.",
      color: "bg-[#02040a]",
      textColor: "text-white"
    },
    {
      title: "Agentic Pentest & ScopeGuard",
      description: "A policy-gated Recon → Planner → Executor → Validator → Chainer graph proves exploitability with zero safety violations and full SSRF protection.",
      color: "bg-[#0a0f1c]",
      textColor: "text-gray-100"
    },
    {
      title: "Hybrid-PQC Gateway & Codemods",
      description: "Deploy X25519MLKEM768 in 10 minutes via nginx/Caddy/Envoy configs, Python/TS/Go crypto-agility SDKs, or our Rust pq-gateway sidecar.",
      color: "bg-[#111827]",
      textColor: "text-gray-200"
    }
  ];

  return (
    <div className="relative pb-20">
      {stacks.map((stack, i) => (
        <div key={i} className={`sticky top-16 min-h-[70vh] flex items-center ${stack.color} border-t border-white/20 py-24 shadow-[0_-20px_40px_rgba(0,0,0,0.5)]`} style={{ zIndex: i + 10 }}>
           <div className="max-w-7xl mx-auto px-8 sm:px-12 lg:px-16 w-full flex flex-col md:flex-row items-center justify-between gap-12">
              <div className="max-w-2xl">
                <h2 className={`text-4xl md:text-6xl font-display font-medium mb-6 ${stack.textColor}`}>
                  {stack.title}
                </h2>
                <p className="text-lg md:text-xl text-gray-400 mb-8">
                  {stack.description}
                </p>
                <a
                  href={CONSOLE_URL}
                  className="inline-flex items-center gap-2 text-sm font-medium text-white bg-white/5 hover:bg-white/10 border border-white/10 px-4 py-2 rounded-md transition-colors"
                >
                  Open in Console <ArrowUpRight className="w-4 h-4" />
                </a>
              </div>
              <div className="hidden md:flex flex-1 justify-end">
                <div className="w-64 h-64 bg-gradient-to-br from-blue-500/10 to-transparent rounded-2xl border border-blue-500/20 relative shadow-[0_0_50px_rgba(37,99,235,0.1)]">
                   <div className="absolute inset-4 border border-white/10 rounded-xl overflow-hidden backdrop-blur-sm bg-black/20 flex flex-col items-center justify-center gap-4">
                      {i === 0 && (
                        <>
                          <div className="w-full h-[1px] bg-blue-500/50 relative"><div className="absolute left-1/2 w-2 h-2 rounded-full bg-blue-400 -top-1 blur-[2px]"></div></div>
                          <div className="w-full h-[1px] bg-green-500/50 relative"><div className="absolute left-1/3 w-2 h-2 rounded-full bg-green-400 -top-1 blur-[2px]"></div></div>
                          <div className="w-full h-[1px] bg-purple-500/50 relative"><div className="absolute left-2/3 w-2 h-2 rounded-full bg-purple-400 -top-1 blur-[2px]"></div></div>
                        </>
                      )}
                      {i === 1 && (
                        <div className="grid grid-cols-4 gap-2 w-full px-6">
                           {[...Array(12)].map((_, j) => (
                             <div key={j} className="h-4 bg-white/10 rounded-sm"></div>
                           ))}
                        </div>
                      )}
                      {i === 2 && (
                         <div className="w-3/4 h-3/4 border border-white/10 rounded p-2 flex flex-col gap-2">
                            <div className="h-2 w-1/3 bg-white/20 rounded"></div>
                            <div className="h-2 w-2/3 bg-white/10 rounded"></div>
                            <div className="h-2 w-1/2 bg-blue-500/40 rounded"></div>
                         </div>
                      )}
                   </div>
                </div>
              </div>
           </div>
        </div>
      ))}
    </div>
  );
}

export function Stats() {
  return (
    <div className="bg-[#02040a] text-white py-32 relative z-50 shadow-[0_-20px_40px_rgba(0,0,0,0.8)] border-t border-white/20">
      <div className="max-w-7xl mx-auto px-8 sm:px-12 lg:px-16">
        <ScrollReveal delay={0} duration={800} distance={20}>
          <div className="text-center mb-20">
            <h2 className="text-4xl md:text-5xl font-display font-medium max-w-2xl mx-auto leading-tight">
              Deterministic security. Zero custom crypto.
            </h2>
            <p className="text-gray-400 mt-6 text-lg">
              Self-host first. Every scan is ScopeGuard-enforced, explainable, and audit-logged.
            </p>
          </div>
        </ScrollReveal>

        <div className="grid grid-cols-1 md:grid-cols-3 gap-12 border-t border-white/20 pt-16">
          <ScrollReveal delay={100} duration={850} distance={24}>
            <div className="text-center">
              <div className="text-6xl md:text-7xl font-display font-medium mb-4 text-white">6</div>
              <div className="text-sm font-mono text-gray-500 uppercase tracking-wider">Built-in Scanners</div>
            </div>
          </ScrollReveal>

          <ScrollReveal delay={220} duration={850} distance={24}>
            <div className="text-center">
              <div className="text-6xl md:text-7xl font-display font-medium mb-4 text-white">1.6</div>
              <div className="text-sm font-mono text-gray-500 uppercase tracking-wider">CycloneDX CBOM Spec</div>
            </div>
          </ScrollReveal>

          <ScrollReveal delay={340} duration={850} distance={24}>
            <div className="text-center">
              <div className="text-6xl md:text-7xl font-display font-medium mb-4 text-white">0</div>
              <div className="text-sm font-mono text-gray-500 uppercase tracking-wider">Safety Violations Allowed</div>
            </div>
          </ScrollReveal>
        </div>
      </div>
    </div>
  );
}
