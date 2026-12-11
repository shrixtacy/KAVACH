import React, { useState } from 'react';
import { motion } from 'motion/react';
import { Shield, Database, Globe, Search, Code, Cpu, Terminal, Zap, Layers } from 'lucide-react';

const nodes = [
  { id: 'hub', label: 'ScopeGuard', icon: <Shield size={32} />, x: 50, y: 50, type: 'hub', color: 'bg-blue-600' },

  // Agents & Engines
  { id: 'agent1', label: 'Pentest Agent', icon: <Cpu size={20} />, x: 15, y: 25, type: 'agent', color: 'bg-purple-600' },
  { id: 'agent2', label: 'CBOM Engine', icon: <Cpu size={20} />, x: 85, y: 25, type: 'agent', color: 'bg-purple-600' },
  { id: 'agent3', label: 'Risk Scorer', icon: <Cpu size={20} />, x: 15, y: 75, type: 'agent', color: 'bg-purple-600' },
  { id: 'agent4', label: 'Remediation Bot', icon: <Cpu size={20} />, x: 85, y: 75, type: 'agent', color: 'bg-purple-600' },

  // Scanners & Outputs
  { id: 'tool1', label: 'TLS PQ Probe', icon: <Globe size={18} />, x: 35, y: 35, type: 'tool', color: 'bg-[#161b22]' },
  { id: 'tool2', label: 'Repo SAST', icon: <Code size={18} />, x: 65, y: 35, type: 'tool', color: 'bg-[#161b22]' },
  { id: 'tool3', label: 'Web Scanner', icon: <Search size={18} />, x: 35, y: 65, type: 'tool', color: 'bg-[#161b22]' },
  { id: 'tool4', label: 'PQ Gateway', icon: <Zap size={18} />, x: 65, y: 65, type: 'tool', color: 'bg-[#161b22]' },
  { id: 'tool5', label: 'CycloneDX 1.6', icon: <Layers size={18} />, x: 50, y: 20, type: 'tool', color: 'bg-[#161b22]' },
  { id: 'tool6', label: 'SARIF / PDF', icon: <Terminal size={18} />, x: 50, y: 80, type: 'tool', color: 'bg-[#161b22]' },
  { id: 'tool7', label: 'Deps / SBOM', icon: <Database size={18} />, x: 20, y: 50, type: 'tool', color: 'bg-[#161b22]' },
  { id: 'tool8', label: 'Audit Log', icon: <Database size={18} />, x: 80, y: 50, type: 'tool', color: 'bg-[#161b22]' },
];

const edges = [
  { source: 'hub', target: 'tool1' },
  { source: 'hub', target: 'tool2' },
  { source: 'hub', target: 'tool3' },
  { source: 'hub', target: 'tool4' },
  { source: 'hub', target: 'tool5' },
  { source: 'hub', target: 'tool6' },
  { source: 'hub', target: 'tool7' },
  { source: 'hub', target: 'tool8' },

  { source: 'agent1', target: 'hub', dashed: true },
  { source: 'agent2', target: 'hub', dashed: true },
  { source: 'agent3', target: 'hub', dashed: true },
  { source: 'agent4', target: 'hub', dashed: true },

  { source: 'agent1', target: 'tool3', flow: true },
  { source: 'agent1', target: 'tool1', flow: true },
  { source: 'agent2', target: 'tool5', flow: true },
  { source: 'agent2', target: 'tool8', flow: true },
  { source: 'agent3', target: 'tool7', flow: true },
  { source: 'agent4', target: 'tool4', flow: true },
  { source: 'agent4', target: 'tool6', flow: true },
];

export function NetworkGraph() {
  const [activeNode, setActiveNode] = useState<string | null>(null);

  return (
    <div id="architecture" className="py-32 bg-[#02040a] relative overflow-hidden">
      <div className="max-w-7xl mx-auto px-8 sm:px-12 lg:px-16 relative z-10">
         <div className="text-center mb-16">
          <h2 className="text-4xl md:text-5xl font-display font-medium leading-tight mb-4 text-white">
            Zero-Trust Architecture
          </h2>
          <p className="text-gray-400 text-lg max-w-2xl mx-auto">
            ScopeGuard is the single choke point. Every scanner, pentest agent, and remediation pipeline passes through DNS-rebinding protection and append-only audit logging.
          </p>
        </div>

        <div className="relative w-full aspect-square md:aspect-[21/9] bg-[#0d1117] rounded-2xl border border-white/10 overflow-hidden shadow-2xl">
          <svg className="absolute inset-0 w-full h-full pointer-events-none" style={{ zIndex: 0 }}>
            {edges.map((edge, i) => {
              const sourceNode = nodes.find(n => n.id === edge.source);
              const targetNode = nodes.find(n => n.id === edge.target);
              if (!sourceNode || !targetNode) return null;

              const isFlow = edge.flow;
              const isDashed = edge.dashed;
              const isActive = activeNode === edge.source || activeNode === edge.target || activeNode === 'hub';
              const opacity = activeNode ? (isActive ? 1 : 0.1) : (isFlow ? 0.3 : 0.6);
              const strokeWidth = isFlow ? 1 : 2;
              const strokeColor = isFlow ? '#a855f7' : (isActive ? '#3b82f6' : '#334155');

              return (
                <g key={i}>
                  <motion.line
                    x1={`${sourceNode.x}%`}
                    y1={`${sourceNode.y}%`}
                    x2={`${targetNode.x}%`}
                    y2={`${targetNode.y}%`}
                    stroke={strokeColor}
                    strokeWidth={strokeWidth}
                    strokeDasharray={isDashed || isFlow ? '4 4' : 'none'}
                    initial={{ opacity: 0 }}
                    animate={{ opacity }}
                    transition={{ duration: 0.3 }}
                  />
                  {isFlow && (
                    <motion.circle
                      r="3"
                      fill="#a855f7"
                      initial={{ cx: `${sourceNode.x}%`, cy: `${sourceNode.y}%`, opacity: 0 }}
                      animate={{
                        cx: [`${sourceNode.x}%`, `${targetNode.x}%`],
                        cy: [`${sourceNode.y}%`, `${targetNode.y}%`],
                        opacity: [0, 1, 0],
                      }}
                      transition={{
                        duration: 2.5,
                        repeat: Infinity,
                        delay: i * 0.2,
                        ease: 'linear',
                      }}
                    />
                  )}
                </g>
              );
            })}
          </svg>

          {nodes.map((node) => {
            const isHub = node.type === 'hub';
            const isAgent = node.type === 'agent';
            const isActive = activeNode === node.id;

            return (
              <motion.div
                key={node.id}
                onMouseEnter={() => setActiveNode(node.id)}
                onMouseLeave={() => setActiveNode(null)}
                style={{ left: `${node.x}%`, top: `${node.y}%` }}
                className="absolute -translate-x-1/2 -translate-y-1/2 z-10 cursor-pointer flex flex-col items-center group"
                whileHover={{ scale: 1.1 }}
              >
                <div
                  className={`flex items-center justify-center rounded-2xl border transition-all duration-300 ${
                    isHub
                      ? 'w-20 h-20 bg-blue-600/20 border-blue-500 text-blue-400 shadow-[0_0_40px_rgba(37,99,235,0.4)]'
                      : isAgent
                      ? 'w-12 h-12 bg-purple-600/20 border-purple-500/50 text-purple-400 shadow-[0_0_20px_rgba(168,85,247,0.2)]'
                      : 'w-11 h-11 bg-[#161b22] border-white/15 text-gray-300 group-hover:border-blue-400/60 group-hover:text-white'
                  } ${isActive ? 'ring-2 ring-blue-500' : ''}`}
                >
                  {node.icon}
                </div>
                <span className="mt-2 text-[11px] font-mono text-gray-400 group-hover:text-white whitespace-nowrap bg-[#02040a]/80 px-2 py-0.5 rounded">
                  {node.label}
                </span>
              </motion.div>
            );
          })}
        </div>
      </div>
    </div>
  );
}
