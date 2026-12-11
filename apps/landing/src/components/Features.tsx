import React, { useState, useEffect, useRef } from 'react';
import { ArrowUpRight, Search, Shield, Zap, Layers, Terminal } from 'lucide-react';
import { motion, AnimatePresence } from 'motion/react';

const CONSOLE_URL = import.meta.env.VITE_CONSOLE_URL || 'http://localhost:3002';

const features = [
  {
    id: 'unified',
    title: 'Discover & CBOM',
    badge: 'PILLAR 1',
    description: 'Every cryptographic asset mapped into a single CycloneDX 1.6 CBOM: live TLS endpoints, X25519MLKEM768 probes, source code, dependencies, SSH, and hardcoded secrets.',
    linkText: 'Open CBOM Explorer',
    icon: <Layers className="w-5 h-5 text-blue-400" />,
  },
  {
    id: 'agnostic',
    title: 'Agentic Pentest',
    description: 'KAVACH runs a deterministic Recon → Planner → Executor → Validator → Chainer graph. LLMs propose hypotheses; ScopeGuard and policy-gated executors validate exploitability.',
    points: [
      'Zero shell access — strict tool allowlist only',
      'Secret & PII redaction before any LLM call',
      'Automated attack-chain graphs over risk nodes'
    ],
    linkText: 'View Agent Console',
    icon: <Shield className="w-5 h-5 text-blue-400" />,
  },
  {
    id: 'integration',
    title: 'Instant PQ Remediation',
    description: 'Move from classical RSA/ECDH to hybrid Post-Quantum TLS in minutes with generated nginx, Caddy, Envoy, HAProxy configs, Python codemods, and our Rust pq-gateway.',
    points: [
      'Drop-in X25519MLKEM768 reverse-proxy configs',
      'Crypto-agility SDKs for Python, TypeScript, and Go',
      'Automated GitHub/GitLab PR drafts',
      'Zero custom cryptographic primitives'
    ],
    linkText: 'Generate PQ Config',
    icon: <Zap className="w-5 h-5 text-blue-400" />,
  },
  {
    id: 'discovery',
    title: 'Explainable Scoring',
    description: 'A transparent 0–100 Quantum Readiness Score modeling Harvest-Now-Decrypt-Later (HNDL) data secrecy lifetime alongside CVSS v4 and EPSS vulnerability risk.',
    points: [
      'Per-asset weight breakdown ("why this score")',
      'NIST IR 8547, CERT-In, RBI, DPDP & OWASP ASVS',
      'SARIF 2.1.0, HTML, Markdown & CSV exports',
      'Append-only hash-chained audit logs'
    ],
    linkText: 'Inspect Live Score',
    icon: <Search className="w-5 h-5 text-blue-400" />,
  }
];

function MockUI({ activeFeature }: { activeFeature: string }) {
  return (
    <div className="w-full h-[400px] lg:h-[500px] bg-[#0d1117] rounded-xl border border-white/10 overflow-hidden shadow-2xl relative flex flex-col">
      <div className="h-10 bg-[#161b22] border-b border-white/10 flex items-center px-4 gap-2 shrink-0">
        <div className="w-2.5 h-2.5 rounded-full bg-red-500/80"></div>
        <div className="w-2.5 h-2.5 rounded-full bg-yellow-500/80"></div>
        <div className="w-2.5 h-2.5 rounded-full bg-green-500/80"></div>
        <div className="ml-4 text-xs text-gray-500 font-mono flex-1 text-center pr-12 flex justify-center items-center gap-2">
          {activeFeature === 'unified' && <><Layers className="w-3 h-3"/> kavach-cbom.json</>}
          {activeFeature === 'agnostic' && <><Terminal className="w-3 h-3"/> pentest_graph.py</>}
          {activeFeature === 'integration' && <><Terminal className="w-3 h-3"/> kavach-cli</>}
          {activeFeature === 'discovery' && <><Search className="w-3 h-3"/> readiness-score</>}
        </div>
      </div>

      <div className="flex-1 relative overflow-hidden bg-[#0d1117]">
        <AnimatePresence mode="wait">
          {activeFeature === 'unified' && (
            <motion.div key="unified" initial={{opacity: 0, scale: 0.98}} animate={{opacity: 1, scale: 1}} exit={{opacity: 0, scale: 0.98}} className="absolute inset-0 p-4 flex gap-4">
              <div className="w-1/3 bg-[#161b22] rounded-lg border border-white/5 p-3 flex flex-col gap-2">
                <div className="text-[10px] text-gray-500 font-mono uppercase tracking-widest mb-2">Scanners</div>
                {['kavach-tls', 'kavach-repo', 'kavach-deps'].map((label, i) => (
                  <motion.div key={label} initial={{x: -20, opacity: 0}} animate={{x: 0, opacity: 1}} transition={{delay: i * 0.1}} className="h-8 bg-blue-500/10 border border-blue-500/20 rounded flex items-center px-2 gap-2 text-[11px] font-mono text-blue-300">
                    <div className="w-1.5 h-1.5 rounded-full bg-blue-400"></div>
                    <span>{label}</span>
                  </motion.div>
                ))}
                <div className="text-[10px] text-gray-500 font-mono uppercase tracking-widest mt-4 mb-2">CBOM Spec</div>
                <motion.div initial={{x: -20, opacity: 0}} animate={{x: 0, opacity: 1}} transition={{delay: 0.4}} className="h-8 bg-purple-500/10 border border-purple-500/20 rounded flex items-center px-2 gap-2 text-[11px] font-mono text-purple-300">
                  <div className="w-1.5 h-1.5 rounded-full bg-purple-400"></div>
                  <span>CycloneDX 1.6</span>
                </motion.div>
              </div>
              <div className="flex-1 flex flex-col gap-4">
                <motion.div initial={{y: 20, opacity: 0}} animate={{y: 0, opacity: 1}} transition={{delay: 0.2}} className="flex-1 bg-[#161b22] rounded-lg border border-white/5 p-4 relative overflow-hidden flex flex-col">
                  <div className="text-xs text-gray-400 font-mono mb-4 z-20">Crypto Discovery Pipeline</div>
                  <div className="flex-1 relative flex items-center justify-center">
                    <div className="absolute top-4 left-4 bg-blue-500/10 border border-blue-500/20 px-2 py-1 rounded text-[10px] text-blue-400 font-mono z-20">TLS 1.3</div>
                    <div className="absolute bottom-4 left-4 bg-purple-500/10 border border-purple-500/20 px-2 py-1 rounded text-[10px] text-purple-400 font-mono z-20">X25519MLKEM768</div>
                    <div className="absolute top-4 right-4 bg-green-500/10 border border-green-500/20 px-2 py-1 rounded text-[10px] text-green-400 font-mono z-20">Semgrep</div>
                    <div className="absolute bottom-4 right-4 bg-yellow-500/10 border border-yellow-500/20 px-2 py-1 rounded text-[10px] text-yellow-400 font-mono z-20">RSA-2048</div>

                    <div className="w-16 h-16 bg-blue-600/20 rounded-2xl border border-blue-500/30 z-10 flex items-center justify-center relative shadow-[0_0_30px_rgba(59,130,246,0.3)]">
                      <div className="w-6 h-6 bg-blue-500 rounded-full animate-pulse blur-[2px]"></div>
                      <div className="absolute inset-0 border border-blue-400/50 rounded-2xl animate-[spin_4s_linear_infinite]"></div>
                    </div>
                    <svg className="absolute inset-0 w-full h-full" style={{zIndex: 0}}>
                      <motion.path d="M40,40 Q100,50 150,100" stroke="rgba(59,130,246,0.4)" strokeWidth="2" strokeDasharray="4 4" fill="none" initial={{strokeDashoffset: 100}} animate={{strokeDashoffset: 0}} transition={{duration: 2, repeat: Infinity, ease: "linear"}} />
                      <motion.path d="M40,160 Q100,150 150,100" stroke="rgba(168,85,247,0.4)" strokeWidth="2" strokeDasharray="4 4" fill="none" initial={{strokeDashoffset: -100}} animate={{strokeDashoffset: 0}} transition={{duration: 2, repeat: Infinity, ease: "linear"}} />
                      <motion.path d="M260,40 Q200,50 150,100" stroke="rgba(34,197,94,0.4)" strokeWidth="2" strokeDasharray="4 4" fill="none" initial={{strokeDashoffset: 100}} animate={{strokeDashoffset: 0}} transition={{duration: 2, repeat: Infinity, ease: "linear"}} />
                      <motion.path d="M260,160 Q200,150 150,100" stroke="rgba(234,179,8,0.4)" strokeWidth="2" strokeDasharray="4 4" fill="none" initial={{strokeDashoffset: -100}} animate={{strokeDashoffset: 0}} transition={{duration: 2, repeat: Infinity, ease: "linear"}} />
                    </svg>
                  </div>
                </motion.div>
                <motion.div initial={{y: 20, opacity: 0}} animate={{y: 0, opacity: 1}} transition={{delay: 0.3}} className="h-24 bg-[#161b22] rounded-lg border border-white/5 p-4 flex flex-col gap-2 justify-center">
                  <div className="flex items-center justify-between mb-1">
                    <div className="text-[11px] font-mono text-blue-300">ScopeGuard Active</div>
                    <div className="text-[10px] text-green-400 font-mono">0 SSRF / 0 Leaks</div>
                  </div>
                  <div className="h-1.5 w-full bg-white/5 rounded overflow-hidden">
                     <motion.div className="h-full bg-blue-500" initial={{width: "0%"}} animate={{width: "100%"}} transition={{duration: 2, repeat: Infinity}}></motion.div>
                  </div>
                </motion.div>
              </div>
            </motion.div>
          )}

          {activeFeature === 'agnostic' && (
            <motion.div key="agnostic" initial={{opacity: 0, y: 10}} animate={{opacity: 1, y: 0}} exit={{opacity: 0, y: -10}} className="absolute inset-0 p-4 text-sm font-mono flex flex-col">
              <div className="flex gap-4 mb-4 border-b border-white/10 pb-2 text-xs">
                <span className="text-blue-400 border-b border-blue-400 pb-2 -mb-[9px]">pentest_graph.py</span>
                <span className="text-gray-500">scope_guard.py</span>
                <span className="text-gray-500">redaction.py</span>
              </div>
              <div className="text-gray-400 flex flex-col gap-2 leading-relaxed">
                <motion.div initial={{opacity: 0}} animate={{opacity: 1}} transition={{delay: 0.1}}><span className="text-pink-400">from</span> kavach_agents <span className="text-pink-400">import</span> PentestOrchestrator</motion.div>
                <motion.div initial={{opacity: 0}} animate={{opacity: 1}} transition={{delay: 0.2}}><span className="text-pink-400">from</span> kavach_policy <span className="text-pink-400">import</span> ScopeGuard, ScopePolicy</motion.div>
                <br/>
                <motion.div initial={{opacity: 0}} animate={{opacity: 1}} transition={{delay: 0.3}}>guard = ScopeGuard(ScopePolicy(allowed_hosts={'{'}target{'}'}))</motion.div>
                <motion.div initial={{opacity: 0}} animate={{opacity: 1}} transition={{delay: 0.4}}>orch = PentestOrchestrator(PolicyGatedExecutor(guard))</motion.div>
                <motion.div initial={{opacity: 0}} animate={{opacity: 1}} transition={{delay: 0.5}}>state = <span className="text-pink-400">await</span> orch.run(PentestState(target_host=target))</motion.div>
                <br/>
                <motion.div initial={{opacity: 0}} animate={{opacity: 1}} transition={{delay: 0.6}} className="text-green-400"># Validated findings + attack chains · 0 safety violations</motion.div>
              </div>
            </motion.div>
          )}

          {activeFeature === 'integration' && (
            <motion.div key="integration" initial={{opacity: 0}} animate={{opacity: 1}} exit={{opacity: 0}} className="absolute inset-0 p-6 text-sm font-mono text-gray-300 flex flex-col gap-3">
               <motion.div initial={{opacity: 0}} animate={{opacity: 1}} transition={{delay: 0.1}}>
                 <span className="text-green-400">user@kavach</span>:<span className="text-blue-400">~</span>$ kavach gateway config --server nginx --domain app.example.com
               </motion.div>
               <motion.div initial={{opacity: 0}} animate={{opacity: 1}} transition={{delay: 0.5}} className="text-gray-400">
                 ssl_protocols TLSv1.3;
               </motion.div>
               <motion.div initial={{opacity: 0}} animate={{opacity: 1}} transition={{delay: 0.9}} className="text-blue-300">
                 ssl_ecdh_curve X25519MLKEM768:X25519:secp256r1;
               </motion.div>
               <motion.div initial={{opacity: 0, x: -10}} animate={{opacity: 1, x: 0}} transition={{delay: 1.4}} className="text-green-400 mt-2">
                 ✓ Hybrid-PQC TLS config generated (FIPS 203 ML-KEM-768)
               </motion.div>
            </motion.div>
          )}

          {activeFeature === 'discovery' && (
            <motion.div key="discovery" initial={{opacity: 0, scale: 1.05}} animate={{opacity: 1, scale: 1}} exit={{opacity: 0, scale: 1.05}} className="absolute inset-0 p-6 flex flex-col justify-between">
              <div className="bg-[#161b22] border border-white/10 rounded-lg p-5">
                <div className="text-xs font-mono text-gray-400 uppercase mb-2">Quantum Readiness Score</div>
                <div className="text-4xl font-display font-bold text-blue-400">93.47 / 100 <span className="text-sm text-gray-400 font-mono">(Grade A)</span></div>
              </div>
              <div className="grid grid-cols-2 gap-4">
                <div className="bg-[#161b22] border border-white/5 rounded-lg p-4">
                  <div className="text-xs font-mono text-gray-400">HNDL Exposure</div>
                  <div className="text-lg font-semibold text-white mt-1">RSA-2048 / ECDH</div>
                </div>
                <div className="bg-[#161b22] border border-white/5 rounded-lg p-4">
                  <div className="text-xs font-mono text-gray-400">Compliance</div>
                  <div className="text-lg font-semibold text-green-400 mt-1">NIST IR 8547</div>
                </div>
              </div>
            </motion.div>
          )}
        </AnimatePresence>
      </div>
    </div>
  );
}

export function FeatureShowcase() {
  const [activeFeature, setActiveFeature] = useState(features[0].id);
  const featureRefs = useRef<(HTMLDivElement | null)[]>([]);

  useEffect(() => {
    const observer = new IntersectionObserver(
      (entries) => {
        entries.forEach((entry) => {
          if (entry.isIntersecting) {
            const id = entry.target.getAttribute('data-id');
            if (id) setActiveFeature(id);
          }
        });
      },
      { rootMargin: '-40% 0px -40% 0px' }
    );

    featureRefs.current.forEach((ref) => {
      if (ref) observer.observe(ref);
    });

    return () => observer.disconnect();
  }, []);

  return (
    <div id="features" className="max-w-7xl mx-auto px-8 sm:px-12 lg:px-16 py-24">
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-12 mb-20">
        <div>
          <h2 className="text-4xl md:text-5xl font-display font-medium leading-tight">
            Five pillars of <br className="hidden md:block" /> Post-Quantum defense
          </h2>
        </div>
        <div className="flex flex-col justify-end">
          <p className="text-lg text-gray-300">
            Discover, Assess, Validate, Remediate, and Report with KAVACH.
          </p>
          <p className="text-gray-400 mt-4">
            Built for security engineers and developers who want real cryptographic visibility, safe agentic validation, and drop-in hybrid-PQC remediation.
          </p>
        </div>
      </div>

      <div className="relative flex flex-col lg:flex-row items-start gap-16">
        <div className="flex-1 w-full lg:w-1/2 relative pb-32">
          {features.map((feature, idx) => (
            <div
              key={feature.id}
              data-id={feature.id}
              ref={(el) => { featureRefs.current[idx] = el; }}
              className={`min-h-[50vh] flex flex-col justify-center py-16 transition-opacity duration-500 ${activeFeature === feature.id ? 'opacity-100' : 'opacity-30 hover:opacity-50'}`}
            >
              <div className="flex items-center gap-3 mb-6">
                <div className="p-2 bg-white/5 rounded-md border border-white/10">
                  {feature.icon}
                </div>
                {feature.badge ? (
                  <span className="text-[10px] font-mono tracking-wider bg-blue-500/10 text-blue-400 px-2 py-1 rounded-sm border border-blue-500/20">
                    {feature.badge}
                  </span>
                ) : (
                  <span className="text-sm font-medium text-gray-300">
                    {feature.title}
                  </span>
                )}
              </div>

              <h3 className="text-3xl font-display font-medium mb-4">{feature.title}</h3>
              <p className="text-gray-400 mb-8 max-w-xl text-lg leading-relaxed">{feature.description}</p>

              {feature.points && (
                <ul className="space-y-3 mb-8 max-w-xl">
                  {feature.points.map((point, i) => (
                    <li key={i} className="flex items-start gap-3 text-gray-300">
                      <div className="w-1.5 h-1.5 rounded-full bg-blue-500 mt-2 shrink-0"></div>
                      <span>{point}</span>
                    </li>
                  ))}
                </ul>
              )}

              <a
                href={CONSOLE_URL}
                className="inline-flex items-center gap-2 text-sm font-medium text-white bg-white/5 hover:bg-white/10 border border-white/10 px-4 py-2 rounded-md transition-colors mb-4 w-fit"
              >
                {feature.linkText} <ArrowUpRight className="w-4 h-4" />
              </a>

              <div className="mt-8 lg:hidden block w-full">
                 <MockUI activeFeature={feature.id} />
              </div>
            </div>
          ))}
        </div>

        <div className="hidden lg:flex w-1/2 sticky top-32 h-[500px] items-center justify-center">
          <MockUI activeFeature={activeFeature} />
        </div>
      </div>
    </div>
  );
}
