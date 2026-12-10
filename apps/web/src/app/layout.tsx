import type { Metadata } from "next";
import "../styles/globals.css";

export const metadata: Metadata = {
  title: "KAVACH — Quantum-Readiness & Agentic Pentest Platform",
  description: "CBOM discovery, Quantum Readiness Score, and agent-validated remediation",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body className="min-h-screen antialiased">{children}</body>
    </html>
  );
}
