import React, { useState } from 'react';
import { ArrowUpRight, Shield, Menu, X, Sun, Moon } from 'lucide-react';

const CONSOLE_URL = import.meta.env.VITE_CONSOLE_URL || 'http://localhost:3003';
const API_DOCS_URL = import.meta.env.VITE_API_URL ? `${import.meta.env.VITE_API_URL}/docs` : 'http://127.0.0.1:8000/docs';

export function TopBanner() {
  return (
    <a
      href={CONSOLE_URL}
      className="bg-[#2563eb] text-white text-xs sm:text-sm py-2 px-4 flex justify-center items-center gap-2 group cursor-pointer hover:bg-blue-700 transition-colors"
    >
      <span>KAVACH v0.1 — Scan any domain or repo for Quantum Readiness &amp; CycloneDX 1.6 CBOM</span>
      <span className="font-semibold flex items-center">
        Open Live Console
        <ArrowUpRight className="w-3 h-3 ml-1 transition-transform group-hover:-translate-y-0.5 group-hover:translate-x-0.5" />
      </span>
    </a>
  );
}

interface NavbarProps {
  theme?: 'dark' | 'light';
  toggleTheme?: () => void;
}

export function Navbar({ theme, toggleTheme }: NavbarProps) {
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false);

  return (
    <nav className="sticky top-0 z-50 bg-[#02040a]/80 backdrop-blur-md border-b border-white/20">
      <div className="max-w-7xl mx-auto px-8 sm:px-12 lg:px-16 h-16 flex items-center justify-between">
        {/* Logo */}
        <a href="#" className="flex items-center gap-2 cursor-pointer group">
          <div className="w-8 h-8 rounded-lg bg-gradient-to-br from-blue-500 to-blue-700 flex items-center justify-center text-white shadow-[0_0_15px_rgba(37,99,235,0.5)] group-hover:shadow-[0_0_25px_rgba(37,99,235,0.7)] transition-shadow">
            <Shield className="w-5 h-5" />
          </div>
          <span className="font-display font-bold text-xl tracking-tight text-white">KAVACH</span>
        </a>

        {/* Links */}
        <div className="hidden md:flex items-center gap-8 text-sm font-medium text-gray-300">
          <a href="#features" className="hover:text-white transition-colors">Platform</a>
          <a href="#architecture" className="hover:text-white transition-colors">Architecture</a>
          <a href="#cli" className="hover:text-white transition-colors">CLI &amp; SDKs</a>
          <a href={API_DOCS_URL} target="_blank" rel="noreferrer" className="hover:text-white transition-colors">API Docs</a>
        </div>

        {/* Actions */}
        <div className="flex items-center gap-4">
          <a
            href="https://github.com/shrixtacy/KAVACH"
            target="_blank"
            rel="noreferrer"
            className="hidden sm:block text-sm font-medium text-gray-300 hover:text-white transition-colors"
          >
            GitHub
          </a>
          <a
            href={CONSOLE_URL}
            className="hidden sm:block text-sm font-medium text-black bg-white hover:bg-gray-100 px-4 py-2 rounded-md transition-colors shadow-[0_0_15px_rgba(255,255,255,0.2)]"
          >
            Launch Console
          </a>

          {/* Theme Toggle Button */}
          {toggleTheme && (
            <button
              onClick={toggleTheme}
              className="p-2 rounded-lg bg-white/5 hover:bg-white/10 text-gray-300 hover:text-white transition-colors border border-white/10"
              aria-label="Toggle Theme"
              id="theme-toggle-nav"
            >
              {theme === 'light' ? <Moon className="w-4 h-4" /> : <Sun className="w-4 h-4" />}
            </button>
          )}

          <button
            className="md:hidden text-gray-300 hover:text-white"
            onClick={() => setMobileMenuOpen(!mobileMenuOpen)}
          >
            {mobileMenuOpen ? <X className="w-6 h-6" /> : <Menu className="w-6 h-6" />}
          </button>
        </div>
      </div>

      {/* Mobile Menu */}
      {mobileMenuOpen && (
        <div className="md:hidden border-t border-white/10 bg-[#02040a]/95 backdrop-blur-md absolute w-full left-0 top-16 shadow-2xl">
          <div className="flex flex-col p-4 space-y-4">
            <a href="#features" className="text-gray-300 hover:text-white transition-colors font-medium text-lg">Platform</a>
            <a href="#architecture" className="text-gray-300 hover:text-white transition-colors font-medium text-lg">Architecture</a>
            <a href="#cli" className="text-gray-300 hover:text-white transition-colors font-medium text-lg">CLI &amp; SDKs</a>
            <a href={API_DOCS_URL} target="_blank" rel="noreferrer" className="text-gray-300 hover:text-white transition-colors font-medium text-lg">API Docs</a>
            <div className="h-px bg-white/10 my-2"></div>

            <div className="flex items-center justify-between">
              <a href="https://github.com/shrixtacy/KAVACH" target="_blank" rel="noreferrer" className="text-left text-gray-300 hover:text-white transition-colors font-medium text-lg">GitHub</a>
              {toggleTheme && (
                <button
                  onClick={toggleTheme}
                  className="flex items-center gap-2 p-2 rounded-lg bg-white/5 hover:bg-white/10 text-gray-300 hover:text-white transition-colors border border-white/10"
                  aria-label="Toggle Theme"
                >
                  {theme === 'light' ? (
                    <>
                      <Moon className="w-4 h-4" />
                      <span className="text-sm">Dark Mode</span>
                    </>
                  ) : (
                    <>
                      <Sun className="w-4 h-4" />
                      <span className="text-sm">Light Mode</span>
                    </>
                  )}
                </button>
              )}
            </div>

            <a
              href={CONSOLE_URL}
              className="text-black bg-white hover:bg-gray-100 px-4 py-3 rounded-md transition-colors shadow-lg font-medium text-center"
            >
              Launch Console
            </a>
          </div>
        </div>
      )}
    </nav>
  );
}
