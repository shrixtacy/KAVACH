import React, { useState, useEffect } from 'react';
import { Navbar } from './components/Navigation';
import { Hero, LogoCloud } from './components/Hero';
import { FeatureShowcase } from './components/Features';
import { EcosystemBento, CommandInterface } from './components/CreativeSections';
import { Frameworks, Stats } from './components/LightSections';
import { NetworkGraph } from './components/NetworkGraph';
import { BottomCTA, Footer } from './components/Footer';
import { ScrollReveal } from './components/ScrollReveal';

export default function App() {
  const [theme, setTheme] = useState<'dark' | 'light'>(() => {
    if (typeof window !== 'undefined') {
      const saved = localStorage.getItem('theme');
      if (saved === 'light' || saved === 'dark') return saved;
    }
    return 'dark'; // default theme is dark
  });

  useEffect(() => {
    const root = document.documentElement;
    if (theme === 'light') {
      root.setAttribute('data-theme', 'light');
      root.classList.add('light');
      root.classList.remove('dark');
    } else {
      root.setAttribute('data-theme', 'dark');
      root.classList.add('dark');
      root.classList.remove('light');
    }
    localStorage.setItem('theme', theme);
  }, [theme]);

  const toggleTheme = () => setTheme(prev => prev === 'light' ? 'dark' : 'light');

  return (
    <div className="min-h-screen bg-[#02040a] selection:bg-blue-500/30 relative transition-colors duration-300">
      {/* Global Margin Grid Lines */}
      <div className="fixed inset-y-0 left-4 sm:left-6 lg:left-8 w-px bg-white/20 pointer-events-none z-50"></div>
      <div className="fixed inset-y-0 right-4 sm:right-6 lg:right-8 w-px bg-white/20 pointer-events-none z-50"></div>
      <div className="fixed inset-y-0 left-1/2 -translate-x-1/2 w-full max-w-7xl border-x border-white/20 pointer-events-none z-50 hidden xl:block"></div>

      <Navbar theme={theme} toggleTheme={toggleTheme} />
      
      <main>
        <section className="border-b border-white/20">
          <ScrollReveal delay={50} duration={850} distance={24} threshold={0.05}>
            <Hero theme={theme} />
          </ScrollReveal>
        </section>

        <section className="border-b border-white/20">
          <ScrollReveal delay={60} duration={850} distance={28} threshold={0.1}>
            <LogoCloud />
          </ScrollReveal>
        </section>

        <section className="border-b border-white/20">
          <ScrollReveal delay={60} duration={900} distance={32} threshold={0.06}>
            <FeatureShowcase />
          </ScrollReveal>
        </section>

        <section className="border-b border-white/20">
          <ScrollReveal delay={60} duration={900} distance={32} threshold={0.06}>
            <NetworkGraph />
          </ScrollReveal>
        </section>

        <section className="border-b border-white/20">
          <ScrollReveal delay={60} duration={900} distance={32} threshold={0.06}>
            <EcosystemBento />
          </ScrollReveal>
        </section>

        <section className="border-b border-white/20">
          <ScrollReveal delay={60} duration={900} distance={32} threshold={0.06}>
            <Frameworks />
          </ScrollReveal>
        </section>

        <section className="border-b border-white/20">
          <ScrollReveal delay={60} duration={900} distance={32} threshold={0.06}>
            <CommandInterface />
          </ScrollReveal>
        </section>

        <section className="border-b border-white/20">
          <ScrollReveal delay={60} duration={900} distance={32} threshold={0.06}>
            <Stats />
          </ScrollReveal>
        </section>

        <section className="border-b border-white/20">
          <ScrollReveal delay={60} duration={900} distance={32} threshold={0.06}>
            <BottomCTA />
          </ScrollReveal>
        </section>
      </main>

      <ScrollReveal delay={40} duration={800} distance={20} threshold={0.05}>
        <Footer theme={theme} toggleTheme={toggleTheme} />
      </ScrollReveal>
    </div>
  );
}
