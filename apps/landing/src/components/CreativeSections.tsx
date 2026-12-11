import React, { useState } from 'react';
import { Terminal, Database, Globe, Shield, Zap, Search, Key, Box, Layers, Code, Command } from 'lucide-react';
import { motion, AnimatePresence } from 'motion/react';
import { ScrollReveal } from './ScrollReveal';

export function EcosystemBento() {
  return (
    <div className="py-32 relative bg-[#02040a] overflow-hidden">
      <div className="max-w-7xl mx-auto px-8 sm:px-12 lg:px-16 relative z-10">
        <ScrollReveal delay={0} duration={800} distance={20}>
          <div className="text-center mb-16">
            <h2 className="text-4xl md:text-5xl font-display font-medium leading-tight mb-4 text-white">
              Everything your security stack needs
            </h2>
            <p className="text-gray-400 text-lg max-w-2xl mx-auto">
              From live X25519MLKEM768 TLS probes to Rust reverse proxies and CycloneDX 1.6 CBOMs, KAVACH covers discovery through remediation.
            </p>
          </div>
        </ScrollReveal>

        <div className="grid grid-cols-1 md:grid-cols-3 gap-4 auto-rows-[250px]">
          <ScrollReveal className="md:col-span-2 h-full" delay={80} duration={850} distance={24}>
            <div className="h-full bg-[#0d1117] rounded-2xl border border-white/10 p-6 flex flex-col justify-between overflow-hidden relative group">
              <div className="absolute top-0 right-0 w-64 h-64 bg-blue-500/10 rounded-full blur-3xl -mr-20 -mt-20 group-hover:bg-blue-500/20 transition-colors duration-700"></div>
              <div className="relative z-10">
                <Globe className="w-6 h-6 text-blue-400 mb-4" />
                <h3 className="text-2xl font-display font-medium text-white mb-2">TLS &amp; Post-Quantum Probes</h3>
                <p className="text-gray-400 text-sm max-w-sm">Inspect certificate chains, TLS 1.3 cipher suites, and hybrid X25519MLKEM768 negotiation across domains.</p>
              </div>

              <div className="absolute bottom-0 right-0 w-2/3 h-1/2 bg-[#161b22] border-t border-l border-white/10 rounded-tl-2xl flex flex-col shadow-2xl translate-y-4 group-hover:translate-y-2 transition-transform duration-500">
                 <div className="h-6 border-b border-white/10 flex items-center px-3 gap-1 shrink-0">
                    <div className="w-1.5 h-1.5 rounded-full bg-red-500/80"></div>
                    <div className="w-1.5 h-1.5 rounded-full bg-yellow-500/80"></div>
                    <div className="w-1.5 h-1.5 rounded-full bg-green-500/80"></div>
                    <div className="ml-2 text-[10px] font-mono text-gray-400">tls://example.com:443</div>
                 </div>
                 <div className="flex-1 p-4 flex flex-col gap-2 font-mono text-[11px] text-gray-300">
                    <div>Protocol: <span className="text-blue-400">TLSv1.3</span></div>
                    <div>PQ Group: <span className="text-green-400">X25519MLKEM768</span></div>
                    <div>Readiness: <span className="text-cyan-400">97.78 / 100 (Grade A)</span></div>
                 </div>
              </div>
            </div>
          </ScrollReveal>

          <ScrollReveal className="h-full" delay={160} duration={850} distance={24}>
            <div className="h-full bg-[#0d1117] rounded-2xl border border-white/10 p-6 flex flex-col justify-between overflow-hidden relative group">
              <div className="absolute top-0 right-0 w-64 h-64 bg-purple-500/10 rounded-full blur-3xl -mr-20 -mt-20 group-hover:bg-purple-500/20 transition-colors duration-700"></div>
              <div className="relative z-10">
                <Database className="w-6 h-6 text-purple-400 mb-4" />
                <h3 className="text-xl font-display font-medium text-white mb-2">CycloneDX 1.6 CBOM</h3>
                <p className="text-gray-400 text-sm">Complete cryptographic asset inventory with NIST quantum security levels.</p>
              </div>

              <div className="absolute -bottom-10 -right-10 w-48 h-48 opacity-50 group-hover:opacity-80 transition-opacity duration-500">
                 <div className="grid grid-cols-4 gap-2">
                   {[...Array(16)].map((_, i) => (
                     <div key={i} className="w-6 h-6 bg-white/5 rounded-sm border border-white/10 shadow-[0_0_10px_rgba(255,255,255,0.02)] transition-transform duration-300 hover:scale-110 hover:bg-purple-500/20"></div>
                   ))}
                 </div>
              </div>
            </div>
          </ScrollReveal>

          <ScrollReveal className="h-full" delay={240} duration={850} distance={24}>
            <div className="h-full bg-[#0d1117] rounded-2xl border border-white/10 p-6 flex flex-col justify-between overflow-hidden relative group">
              <div className="absolute top-0 right-0 w-64 h-64 bg-green-500/10 rounded-full blur-3xl -mr-20 -mt-20 group-hover:bg-green-500/20 transition-colors duration-700"></div>
              <div className="relative z-10">
                <Shield className="w-6 h-6 text-green-400 mb-4" />
                <h3 className="text-xl font-display font-medium text-white mb-2">ScopeGuard</h3>
                <p className="text-gray-400 text-sm">Ownership verification, SSRF blocking, and hash-chained audit logs.</p>
              </div>
              <div className="absolute bottom-4 right-4 text-green-400/20 group-hover:text-green-400/40 transition-colors duration-500">
                <Key className="w-24 h-24" />
              </div>
            </div>
          </ScrollReveal>

          <ScrollReveal className="h-full" delay={320} duration={850} distance={24}>
            <div className="h-full bg-[#0d1117] rounded-2xl border border-white/10 p-6 flex flex-col justify-between overflow-hidden relative group">
              <div className="absolute top-0 right-0 w-64 h-64 bg-yellow-500/10 rounded-full blur-3xl -mr-20 -mt-20 group-hover:bg-yellow-500/20 transition-colors duration-700"></div>
              <div className="relative z-10">
                <Code className="w-6 h-6 text-yellow-400 mb-4" />
                <h3 className="text-xl font-display font-medium text-white mb-2">Crypto-Agility SDKs</h3>
                <p className="text-gray-400 text-sm">Python, TypeScript, and Go wrappers driven by policy YAML.</p>
              </div>
              <div className="absolute bottom-0 right-0 w-40 h-24 bg-[#161b22] border-t border-l border-white/10 rounded-tl-xl p-3 flex flex-col gap-1.5 translate-y-2 group-hover:translate-y-0 transition-transform duration-500">
                 <div className="text-[9px] text-yellow-400 font-mono">Crypto.from_config()</div>
                 <div className="text-[8px] text-white/50 font-mono">ml-kem-768 + x25519</div>
                 <div className="text-[8px] text-white/50 font-mono">ml-dsa-65</div>
              </div>
            </div>
          </ScrollReveal>

          <ScrollReveal className="md:col-span-1 h-full" delay={400} duration={850} distance={24}>
            <div className="h-full bg-[#0d1117] rounded-2xl border border-white/10 p-6 flex flex-col justify-between overflow-hidden relative group">
               <div className="absolute top-0 right-0 w-64 h-64 bg-cyan-500/10 rounded-full blur-3xl -mr-20 -mt-20 group-hover:bg-cyan-500/20 transition-colors duration-700"></div>
               <div className="relative z-10">
                <Zap className="w-6 h-6 text-cyan-400 mb-4" />
                <h3 className="text-xl font-display font-medium text-white mb-2">Rust PQ Gateway</h3>
                <p className="text-gray-400 text-sm">Drop-in hybrid-PQC TLS sidecar in front of legacy services.</p>
              </div>
              <div className="absolute bottom-4 right-4 flex items-center gap-2 opacity-50 group-hover:opacity-100 transition-opacity duration-500">
                 <div className="w-8 h-8 rounded-full bg-white/5 border border-white/10 flex items-center justify-center"><Box className="w-4 h-4 text-white" /></div>
                 <div className="w-4 h-[1px] bg-white/20"></div>
                 <div className="w-8 h-8 rounded-full bg-white/5 border border-white/10 flex items-center justify-center"><Layers className="w-4 h-4 text-white" /></div>
              </div>
            </div>
          </ScrollReveal>
        </div>
      </div>
    </div>
  );
}

export function CommandInterface() {
  const [activeCommand, setActiveCommand] = useState(0);

  const commands = [
    { cmd: 'kavach scan labs/legacy-rsa-app --kind repo', desc: 'Scan code & dependencies for quantum-vulnerable crypto' },
    { cmd: 'kavach scan example.com --kind tls --cbom-out cbom.json', desc: 'Probe TLS + X25519MLKEM768 & export CycloneDX 1.6 CBOM' },
    { cmd: 'kavach gateway config --server nginx --domain app.local', desc: 'Generate hybrid-PQC reverse proxy configuration' },
  ];

  return (
    <div id="cli" className="py-32 relative bg-[#02040a] overflow-hidden">
       <div className="absolute top-1/2 left-1/2 -translate-x-1/2 -translate-y-1/2 w-full max-w-[800px] h-[300px] md:h-[400px] bg-blue-600/10 rounded-[100%] blur-[80px] md:blur-[100px] pointer-events-none"></div>

        <div className="max-w-7xl mx-auto px-8 sm:px-12 lg:px-16 relative z-10">
         <div className="grid grid-cols-1 lg:grid-cols-2 gap-16 items-center">
            <ScrollReveal delay={0} duration={850} distance={24}>
              <div>
                <div className="flex items-center gap-2 text-blue-400 mb-6 font-mono text-sm uppercase tracking-widest">
                  <Command className="w-4 h-4" />
                  KAVACH CLI
                </div>
                <h2 className="text-4xl md:text-5xl font-display font-medium leading-tight mb-6 text-white">
                  Built for speed.<br />
                  Designed for security teams.
                </h2>
                <p className="text-gray-400 text-lg mb-8 max-w-lg">
                  Run local scans in seconds or connect to the KAVACH Control Plane API and Live Console.
                </p>

                <div className="flex flex-col gap-4">
                   {commands.map((c, i) => (
                     <div
                       key={i}
                       onMouseEnter={() => setActiveCommand(i)}
                       className={`p-4 rounded-lg border transition-colors cursor-default ${activeCommand === i ? 'bg-white/5 border-white/20' : 'bg-transparent border-transparent hover:bg-white/5'}`}
                     >
                       <div className="font-mono text-sm text-gray-300 mb-1">$ {c.cmd}</div>
                       <div className="text-sm text-gray-500">{c.desc}</div>
                     </div>
                   ))}
                </div>
              </div>
            </ScrollReveal>

            <ScrollReveal delay={150} duration={900} distance={28}>
              <div className="relative">
                 <div className="absolute -inset-1 bg-gradient-to-r from-blue-500 to-purple-500 rounded-xl blur opacity-20"></div>
                 <div className="bg-[#0d1117] rounded-xl border border-white/10 shadow-2xl relative overflow-hidden flex flex-col h-[400px]">
                    <div className="h-10 bg-[#161b22] border-b border-white/10 flex items-center px-4 gap-2 shrink-0">
                      <div className="w-3 h-3 rounded-full bg-red-500/80"></div>
                      <div className="w-3 h-3 rounded-full bg-yellow-500/80"></div>
                      <div className="w-3 h-3 rounded-full bg-green-500/80"></div>
                      <div className="ml-4 text-xs text-gray-500 font-mono">kavach-cli</div>
                    </div>

                    <div className="p-6 font-mono text-sm flex-1 overflow-hidden relative">
                      <AnimatePresence mode="wait">
                        <motion.div
                          key={activeCommand}
                          initial={{ opacity: 0, y: 10 }}
                          animate={{ opacity: 1, y: 0 }}
                          exit={{ opacity: 0, y: -10 }}
                          transition={{ duration: 0.2 }}
                          className="flex flex-col gap-3"
                        >
                           <div className="text-green-400">
                             user@kavach <span className="text-blue-400">~</span> $ <span className="text-white">{commands[activeCommand].cmd}</span>
                           </div>

                           {activeCommand === 0 && (
                           <div className="text-gray-300 mt-2 flex flex-col gap-2">
                             <div className="text-blue-300">Quantum Readiness Score: 93.47/100 (Grade A)</div>
                             <div className="flex justify-between items-center bg-white/5 px-2 py-1 rounded">
                               <span className="text-rose-400">[HIGH] Broken Classical Hash (MD5/SHA-1)</span>
                               <span className="text-xs text-gray-400">kavach-repo</span>
                             </div>
                             <div className="flex justify-between items-center bg-white/5 px-2 py-1 rounded">
                               <span className="text-rose-400">[HIGH] RSA Key Generation</span>
                               <span className="text-xs text-gray-400">kavach-repo</span>
                             </div>
                           </div>
                         )}

                         {activeCommand === 1 && (
                           <div className="text-gray-300 mt-2 flex flex-col gap-2">
                              <div className="text-gray-400">Probing TLSv1.3 &amp; X25519MLKEM768...</div>
                              <div className="text-green-400">✓ CBOM written to cbom.json (CycloneDX 1.6)</div>
                              <div className="text-blue-300">Quantum Readiness Score: 97.78/100 (Grade A)</div>
                           </div>
                         )}

                         {activeCommand === 2 && (
                           <div className="text-gray-300 mt-2 flex flex-col gap-2">
                              <div className="text-blue-400"># KAVACH Hybrid-PQC TLS Config (nginx)</div>
                              <div className="text-gray-300">ssl_protocols TLSv1.3;</div>
                              <div className="text-green-400">ssl_ecdh_curve X25519MLKEM768:X25519:secp256r1;</div>
                           </div>
                         )}
                      </motion.div>
                    </AnimatePresence>
                  </div>
               </div>
            </div>
            </ScrollReveal>
         </div>
       </div>
    </div>
  );
}
