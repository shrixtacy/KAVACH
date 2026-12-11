import React from 'react';

const CONSOLE_URL = import.meta.env.VITE_CONSOLE_URL || 'http://localhost:3003';
const API_DOCS_URL = import.meta.env.VITE_API_URL ? `${import.meta.env.VITE_API_URL}/docs` : 'http://127.0.0.1:8000/docs';

export function BottomCTA() {
  return (
    <div className="relative py-32 overflow-hidden border-b border-white/20 bg-[#02040a]">
      <div className="absolute inset-0 pointer-events-none opacity-20">
         <div className="absolute left-[-20%] top-1/2 -translate-y-1/2 w-[60%] h-[200px] border-b border-blue-500/30 rounded-[100%] blur-[2px]"></div>
         <div className="absolute left-[-10%] top-1/2 -translate-y-1/2 w-[60%] h-[150px] border-b border-blue-400/40 rounded-[100%] blur-[1px]"></div>
         <div className="absolute left-[0%] top-1/2 -translate-y-1/2 w-[60%] h-[100px] border-b border-white/50 rounded-[100%]"></div>
         <div className="absolute left-[30%] top-1/2 -translate-y-1/2 w-[40%] h-[2px] bg-gradient-to-r from-blue-400 to-transparent"></div>
      </div>

      <div className="max-w-7xl mx-auto px-8 sm:px-12 lg:px-16 relative z-10 flex flex-col md:flex-row items-center justify-end">
        <div className="max-w-md w-full ml-auto text-left">
          <h2 className="text-4xl md:text-5xl font-display font-medium leading-tight mb-8">
            Get started with <br/>
            KAVACH
          </h2>

          <div className="flex items-center gap-4 mb-8">
            <a
              href={CONSOLE_URL}
              className="text-sm font-medium text-black bg-white hover:bg-gray-100 px-6 py-3 rounded-md transition-colors"
            >
              Launch Console
            </a>
            <a
              href={API_DOCS_URL}
              target="_blank"
              rel="noreferrer"
              className="text-sm font-medium text-white bg-transparent hover:bg-white/5 border border-white/10 px-6 py-3 rounded-md transition-colors"
            >
              API Docs
            </a>
          </div>

          <p className="text-sm text-gray-400">
            Only scan targets you own or have written permission to test. <br/>
            Enforced by ScopeGuard &amp; ownership verification.
          </p>
        </div>
      </div>
    </div>
  );
}

interface FooterProps {
  theme?: 'dark' | 'light';
  toggleTheme?: () => void;
}

export function Footer({ theme, toggleTheme }: FooterProps) {
  return (
    <footer className="pt-20 pb-10 border-t border-white/10 relative overflow-hidden bg-[#02040a]">
      <div className="max-w-7xl mx-auto px-8 sm:px-12 lg:px-16 relative z-10">
        <div className="grid grid-cols-2 md:grid-cols-4 lg:grid-cols-5 gap-8 mb-20">
          <div>
            <h4 className="text-sm font-medium text-gray-300 mb-6">Platform</h4>
            <ul className="space-y-3 text-sm text-gray-500">
              <li><a href={CONSOLE_URL} className="hover:text-white transition-colors">Live Console</a></li>
              <li><a href={`${CONSOLE_URL}/targets`} className="hover:text-white transition-colors">Targets &amp; Verify</a></li>
              <li><a href={`${CONSOLE_URL}/findings`} className="hover:text-white transition-colors">Findings</a></li>
              <li><a href={`${CONSOLE_URL}/cbom`} className="hover:text-white transition-colors">CycloneDX CBOM</a></li>
              <li><a href={`${CONSOLE_URL}/migration-plan`} className="hover:text-white transition-colors">PQ Migration</a></li>
            </ul>
          </div>

          <div>
            <h4 className="text-sm font-medium text-gray-300 mb-6">Standards</h4>
            <ul className="space-y-3 text-sm text-gray-500">
              <li><a href="#features" className="hover:text-white transition-colors">ML-KEM (FIPS 203)</a></li>
              <li><a href="#features" className="hover:text-white transition-colors">ML-DSA (FIPS 204)</a></li>
              <li><a href="#features" className="hover:text-white transition-colors">NIST IR 8547</a></li>
              <li><a href="#features" className="hover:text-white transition-colors">OWASP ASVS</a></li>
              <li><a href="#features" className="hover:text-white transition-colors">CERT-In / DPDP</a></li>
            </ul>
          </div>

          <div>
            <h4 className="text-sm font-medium text-gray-300 mb-6">Resources</h4>
            <ul className="space-y-3 text-sm text-gray-500">
              <li><a href={API_DOCS_URL} target="_blank" rel="noreferrer" className="hover:text-white transition-colors">API Reference</a></li>
              <li><a href="https://github.com/shrixtacy/KAVACH" target="_blank" rel="noreferrer" className="hover:text-white transition-colors">GitHub Repo</a></li>
              <li><a href="https://github.com/shrixtacy/KAVACH/blob/main/SECURITY.md" target="_blank" rel="noreferrer" className="hover:text-white transition-colors">Security Policy</a></li>
              <li><a href="https://github.com/shrixtacy/KAVACH/blob/main/CONTRIBUTING.md" target="_blank" rel="noreferrer" className="hover:text-white transition-colors">Contributing</a></li>
            </ul>
          </div>

          <div className="col-span-2">
            <h4 className="text-sm font-medium text-gray-300 mb-4">KAVACH Control Plane</h4>
            <p className="text-sm text-gray-500 mb-4">
              Open-source Apache-2.0 Quantum-Readiness &amp; Agentic Pentest Platform.
            </p>
            <div className="flex items-center gap-4 mt-6 text-gray-500">
              <a href="https://github.com/shrixtacy/KAVACH" target="_blank" rel="noreferrer" className="hover:text-white transition-colors">GitHub</a>
              <a href={CONSOLE_URL} className="hover:text-white transition-colors">Console</a>
              <a href={API_DOCS_URL} target="_blank" rel="noreferrer" className="hover:text-white transition-colors">Swagger API</a>
            </div>
          </div>
        </div>

        <div className="flex flex-col md:flex-row items-center justify-between pt-8 border-t border-white/20 text-xs text-gray-500">
          <div className="flex items-center gap-2 mb-4 md:mb-0">
            <div className="w-2 h-2 rounded-full bg-green-500"></div>
            ScopeGuard &amp; Control Plane Operational
          </div>
          <div className="flex items-center gap-6">
            {toggleTheme && (
              <button
                onClick={toggleTheme}
                className="flex items-center gap-2 px-3 py-1.5 rounded-md bg-white/5 hover:bg-white/10 text-xs text-gray-400 hover:text-white transition-colors border border-white/10 cursor-pointer"
                id="theme-toggle-footer"
              >
                {theme === 'light' ? 'Switch to Dark' : 'Switch to Light'}
              </button>
            )}
            <span>Apache-2.0 · KAVACH</span>
          </div>
        </div>
      </div>
    </footer>
  );
}
