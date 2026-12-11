import React from 'react';
import TechText from './TechText';
import GhostFibers from './GhostFibers';

const CONSOLE_URL = import.meta.env.VITE_CONSOLE_URL || 'http://localhost:3003';

export function Hero({ theme = 'dark' }: { theme?: 'dark' | 'light' }) {
  const isLight = theme === 'light';
  const textColor = isLight ? '#02040a' : '#ffffff';

  return (
    <div className="relative pt-20 sm:pt-24 pb-24 sm:pb-32 flex flex-col items-center justify-center overflow-hidden">
      {/* Optimized WebGL2 GhostFibers Background */}
      <div
        className={`absolute inset-0 z-0 pointer-events-none transition-opacity duration-500 ${
          isLight ? 'opacity-55' : 'opacity-95'
        }`}
      >
        <GhostFibers
          glowColor="#013dd1"
          secondaryColor="#090cd4"
          layers={3}
          twist={1.2}
          threads={72}
          density={0.9}
          particles={0.4}
          fiberStyle="dots"
          depthOfField={0.35}
          hoverEffect="focus"
          intro={true}
          mouseInteraction={true}
          lightMode={isLight}
          vignette={0.3}
        />
        <div
          className={`absolute inset-0 ${
            isLight
              ? 'bg-[radial-gradient(ellipse_at_center,rgba(235,237,240,0.45)_0%,transparent_70%)]'
              : 'bg-[radial-gradient(ellipse_at_center,rgba(2,4,10,0.35)_0%,transparent_70%)]'
          }`}
        />
      </div>

      <div className="text-center z-10 max-w-4xl px-4 w-full">
        {/* Interactive TechText Wordmark */}
        <div className="w-full max-w-3xl h-28 sm:h-36 md:h-44 mx-auto relative mb-6">
          <TechText
            text="KAVACH"
            fontFamily="Cabinet Grotesk"
            fontWeight={800}
            fontSize={140}
            letterSpacing={-0.04}
            color={textColor}
            accentColor="#2563eb"
            reveal="letter"
            dashLength={4}
            dashGap={2}
            specks={16}
            selection={true}
            labels={true}
            draggable={true}
            sweep={true}
            speed={1}
          />
        </div>

        <h1 className="text-3xl sm:text-5xl md:text-5xl font-display font-medium tracking-tight leading-[1.15] mb-6">
          Kryptographic Agility &amp; Vulnerability <br />
          <span className="text-gradient">Assessment for Cyber Hardening</span>
        </h1>

        <p className="text-gray-400 text-base sm:text-lg md:text-xl max-w-2xl mx-auto mb-10">
          Quantum-safe authentication (KAVACH Shield) + continuous scanning &amp; agentic pentesting (KAVACH Scan) — hybrid ML-DSA/ML-KEM tokens, DPoP sessions, adaptive risk, and CycloneDX 1.6 CBOMs.
        </p>

        <div className="flex flex-wrap items-center justify-center gap-4">
          <a
            href={CONSOLE_URL}
            className="text-sm font-medium text-black bg-white hover:bg-gray-100 px-6 py-3 rounded-md transition-colors shadow-[0_0_20px_rgba(255,255,255,0.2)]"
          >
            Run Live Scan
          </a>
          <a
            href="#cli"
            className="text-sm font-medium text-white bg-white/5 hover:bg-white/10 border border-white/10 px-6 py-3 rounded-md transition-colors"
          >
            CLI Quickstart
          </a>
        </div>
      </div>
    </div>
  );
}

export function LogoCloud() {
  const logos = [
    "ML-KEM (FIPS 203)", "ML-DSA (FIPS 204)", "SLH-DSA (FIPS 205)", "X25519MLKEM768", "CycloneDX 1.6", "NIST IR 8547", "OWASP ASVS", "SARIF 2.1.0", "CERT-In / DPDP"
  ];

  return (
    <div className="max-w-7xl mx-auto px-8 sm:px-12 lg:px-16 py-20 overflow-hidden">
      <div className="max-w-3xl mb-16">
        <h2 className="text-3xl md:text-4xl font-display font-medium text-gray-400">
          <span className="text-white">Built on NIST PQC &amp; Industry Standards</span>
        </h2>
      </div>

      <div className="relative flex w-full overflow-hidden opacity-70 grayscale">
        <div className="animate-marquee flex items-center whitespace-nowrap">
          {[...logos, ...logos, ...logos, ...logos].map((logo, i) => (
            <div key={i} className="text-2xl font-bold tracking-tighter mx-12 shrink-0">
              {logo}
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
