import { useState, useEffect, useRef, useMemo } from 'react';
import { useQuery } from '@tanstack/react-query';
import { 
  Brain, Eye, Cpu, Link2, Database, GitBranch, Binary
} from 'lucide-react';

interface Mnem0SpectreProps {
  entropy: number;
  resonance: any;
  processCount: number;
  memoryData?: any[];
  onProcessSelect?: (id: number) => void;
}

type SpectreMode = 'neural' | 'entangle' | 'memory' | 'process' | 'flow' | 'bibase';

const MODE_STYLES: Record<SpectreMode, { active: string; inactive: string }> = {
  neural: { 
    active: 'bg-emerald-900/40 text-emerald-300 border-b-2 border-emerald-400', 
    inactive: 'text-gray-500 hover:text-emerald-300 hover:bg-emerald-800/30' 
  },
  entangle: { 
    active: 'bg-cyan-900/40 text-cyan-300 border-b-2 border-cyan-400', 
    inactive: 'text-gray-500 hover:text-cyan-300 hover:bg-cyan-800/30' 
  },
  memory: { 
    active: 'bg-purple-900/40 text-purple-300 border-b-2 border-purple-400', 
    inactive: 'text-gray-500 hover:text-purple-300 hover:bg-purple-800/30' 
  },
  process: { 
    active: 'bg-amber-900/40 text-amber-300 border-b-2 border-amber-400', 
    inactive: 'text-gray-500 hover:text-amber-300 hover:bg-amber-800/30' 
  },
  flow: { 
    active: 'bg-pink-900/40 text-pink-300 border-b-2 border-pink-400', 
    inactive: 'text-gray-500 hover:text-pink-300 hover:bg-pink-800/30' 
  },
  bibase: {
    active: 'bg-gradient-to-r from-blue-900/40 to-purple-900/40 text-blue-300 border-b-2 border-blue-400',
    inactive: 'text-gray-500 hover:text-blue-300 hover:bg-blue-800/30'
  },
};

const SPECTRE_MODES: { id: SpectreMode; label: string; icon: React.ReactNode }[] = [
  { id: 'bibase', label: 'BIBASE', icon: <Binary size={12} /> },
  { id: 'neural', label: 'NEURAL', icon: <Brain size={12} /> },
  { id: 'entangle', label: 'ENTANGLE', icon: <Link2 size={12} /> },
  { id: 'memory', label: 'MEMORY', icon: <Database size={12} /> },
  { id: 'process', label: 'PROCESS', icon: <Cpu size={12} /> },
  { id: 'flow', label: 'FLOW', icon: <GitBranch size={12} /> },
];

interface NeuralNode {
  id: number;
  x: number;
  y: number;
  activation: number;
  layer: number;
  type: 'input' | 'hidden' | 'output';
}

interface EntangledPair {
  id: string;
  nodeA: { x: number; y: number; state: number };
  nodeB: { x: number; y: number; state: number };
  strength: number;
  type: 'quantum' | 'economic' | 'neural' | 'temporal';
}

interface MemoryBlock {
  address: number;
  value: number;
  isActive: boolean;
  lastAccess: number;
}

interface ProcessNode {
  pid: number;
  name: string;
  state: 'running' | 'sleeping' | 'waiting';
  cpu: number;
  memory: number;
  connections: number[];
}

export function Mnem0Spectre({ 
  entropy, 
  resonance, 
  processCount,
  memoryData,
  onProcessSelect 
}: Mnem0SpectreProps) {
  const [activeMode, setActiveMode] = useState<SpectreMode>('bibase');
  const canvasRef = useRef<HTMLCanvasElement>(null);
  const animationRef = useRef<number>(0);
  const [isLive, setIsLive] = useState(true);
  
  const [neuralNodes, setNeuralNodes] = useState<NeuralNode[]>([]);
  const [entangledPairs, setEntangledPairs] = useState<EntangledPair[]>([]);
  const [memoryBlocks, setMemoryBlocks] = useState<MemoryBlock[]>([]);
  const [processes, setProcesses] = useState<ProcessNode[]>([]);

  const { data: systemStatus } = useQuery({
    queryKey: ['mnem0-spectre-status'],
    queryFn: async () => {
      const [kernel, wallet, qml] = await Promise.all([
        fetch('/api/kernel/status').then(r => r.json()).catch(() => ({})),
        fetch('/api/wallet/status').then(r => r.json()).catch(() => ({})),
        fetch('/api/qml/status').then(r => r.json()).catch(() => ({})),
      ]);
      return { kernel, wallet, qml };
    },
    refetchInterval: isLive ? 1500 : false,
  });

  useEffect(() => {
    const layers = [3, 5, 7, 5, 3];
    const nodes: NeuralNode[] = [];
    let id = 0;
    layers.forEach((count, layerIdx) => {
      for (let i = 0; i < count; i++) {
        nodes.push({
          id: id++,
          x: 40 + (layerIdx / (layers.length - 1)) * 220,
          y: 25 + (i / Math.max(count - 1, 1)) * 150,
          activation: Math.random(),
          layer: layerIdx,
          type: layerIdx === 0 ? 'input' : layerIdx === layers.length - 1 ? 'output' : 'hidden',
        });
      }
    });
    setNeuralNodes(nodes);
  }, []);

  useEffect(() => {
    const types: Array<'quantum' | 'economic' | 'neural' | 'temporal'> = ['quantum', 'economic', 'neural', 'temporal'];
    const pairs: EntangledPair[] = [];
    for (let i = 0; i < 12; i++) {
      pairs.push({
        id: `ep-${i}`,
        nodeA: { x: 30 + Math.random() * 100, y: 20 + Math.random() * 160, state: Math.random() },
        nodeB: { x: 170 + Math.random() * 100, y: 20 + Math.random() * 160, state: Math.random() },
        strength: 0.3 + Math.random() * 0.7,
        type: types[i % types.length],
      });
    }
    setEntangledPairs(pairs);
  }, []);

  useEffect(() => {
    const blocks: MemoryBlock[] = [];
    for (let i = 0; i < 64; i++) {
      blocks.push({
        address: i,
        value: Math.floor(Math.random() * 256),
        isActive: Math.random() > 0.7,
        lastAccess: Date.now() - Math.random() * 10000,
      });
    }
    setMemoryBlocks(blocks);
  }, []);

  useEffect(() => {
    const procs: ProcessNode[] = [];
    const names = ['kernel', 'genesis', 'qml', 'kronos', 'datakai', 'hermes', 'omega', 'lazarus'];
    for (let i = 0; i < 8; i++) {
      procs.push({
        pid: 1000 + i,
        name: names[i],
        state: Math.random() > 0.3 ? 'running' : Math.random() > 0.5 ? 'sleeping' : 'waiting',
        cpu: Math.random() * 100,
        memory: Math.random() * 256,
        connections: [i > 0 ? i - 1 : 7, (i + 1) % 8].map(c => 1000 + c),
      });
    }
    setProcesses(procs);
  }, []);

  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas || !isLive) return;
    
    const ctx = canvas.getContext('2d');
    if (!ctx) return;
    
    const width = canvas.width = 300;
    const height = canvas.height = 200;
    let phase = 0;

    const typeColors: Record<string, {r: number; g: number; b: number}> = {
      quantum: { r: 0, g: 255, b: 255 },
      economic: { r: 255, g: 215, b: 0 },
      neural: { r: 16, g: 185, b: 129 },
      temporal: { r: 180, g: 0, b: 255 },
    };

    const animate = () => {
      ctx.fillStyle = 'rgba(0, 0, 0, 0.15)';
      ctx.fillRect(0, 0, width, height);
      phase += 0.02;

      if (activeMode === 'neural') {
        neuralNodes.forEach((node, idx) => {
          node.activation = 0.3 + Math.sin(phase + idx * 0.4) * 0.4 + (entropy ?? 0) * 0.2;
        });

        neuralNodes.forEach(node => {
          const nextLayer = neuralNodes.filter(n => n.layer === node.layer + 1);
          nextLayer.forEach(target => {
            const strength = (node.activation + target.activation) / 2;
            ctx.beginPath();
            ctx.moveTo(node.x, node.y);
            ctx.lineTo(target.x, target.y);
            ctx.strokeStyle = `rgba(16, 185, 129, ${strength * 0.4})`;
            ctx.lineWidth = strength * 1.5;
            ctx.stroke();
          });
        });

        neuralNodes.forEach(node => {
          const radius = 4 + node.activation * 4;
          const gradient = ctx.createRadialGradient(node.x, node.y, 0, node.x, node.y, radius * 2);
          const baseColor = node.type === 'input' ? '0, 255, 255' : node.type === 'output' ? '255, 215, 0' : '16, 185, 129';
          gradient.addColorStop(0, `rgba(${baseColor}, ${node.activation})`);
          gradient.addColorStop(1, `rgba(${baseColor}, 0)`);
          ctx.beginPath();
          ctx.arc(node.x, node.y, radius, 0, Math.PI * 2);
          ctx.fillStyle = gradient;
          ctx.fill();
        });
      } else if (activeMode === 'entangle') {
        entangledPairs.forEach((pair, idx) => {
          const osc = Math.sin(phase * 2 + idx) * 0.3;
          pair.nodeA.state = 0.5 + osc;
          pair.nodeB.state = 0.5 - osc;
          
          const color = typeColors[pair.type];
          const alpha = pair.strength * 0.7;
          
          ctx.beginPath();
          const midX = (pair.nodeA.x + pair.nodeB.x) / 2;
          const midY = (pair.nodeA.y + pair.nodeB.y) / 2 + Math.sin(phase * 3 + idx) * 15;
          ctx.moveTo(pair.nodeA.x, pair.nodeA.y);
          ctx.quadraticCurveTo(midX, midY, pair.nodeB.x, pair.nodeB.y);
          ctx.strokeStyle = `rgba(${color.r}, ${color.g}, ${color.b}, ${alpha})`;
          ctx.lineWidth = 1 + pair.strength * 2;
          ctx.stroke();

          [pair.nodeA, pair.nodeB].forEach(n => {
            ctx.beginPath();
            ctx.arc(n.x, n.y, 4 + n.state * 4, 0, Math.PI * 2);
            ctx.fillStyle = `rgba(${color.r}, ${color.g}, ${color.b}, ${0.3 + n.state * 0.5})`;
            ctx.fill();
          });
        });
      } else if (activeMode === 'memory') {
        const cols = 8;
        const cellW = width / cols;
        const cellH = height / (memoryBlocks.length / cols);
        
        memoryBlocks.forEach((block, idx) => {
          const x = (idx % cols) * cellW;
          const y = Math.floor(idx / cols) * cellH;
          const pulse = Math.sin(phase + block.address * 0.2) * 0.3 + 0.5;
          
          const hue = block.isActive ? 280 : 180;
          const lightness = 20 + (block.value / 255) * 40;
          ctx.fillStyle = `hsla(${hue}, 70%, ${lightness}%, ${block.isActive ? pulse : 0.3})`;
          ctx.fillRect(x + 1, y + 1, cellW - 2, cellH - 2);
          
          if (block.isActive) {
            ctx.strokeStyle = `rgba(168, 85, 247, ${pulse})`;
            ctx.strokeRect(x, y, cellW, cellH);
          }
        });
      } else if (activeMode === 'process') {
        const centerX = width / 2;
        const centerY = height / 2;
        const radius = 70;

        processes.forEach((proc, idx) => {
          const angle = (idx / processes.length) * Math.PI * 2 - Math.PI / 2;
          const x = centerX + Math.cos(angle) * radius;
          const y = centerY + Math.sin(angle) * radius;
          
          proc.connections.forEach(connPid => {
            const connIdx = processes.findIndex(p => p.pid === connPid);
            if (connIdx >= 0) {
              const connAngle = (connIdx / processes.length) * Math.PI * 2 - Math.PI / 2;
              const tx = centerX + Math.cos(connAngle) * radius;
              const ty = centerY + Math.sin(connAngle) * radius;
              
              ctx.beginPath();
              ctx.moveTo(x, y);
              ctx.lineTo(tx, ty);
              const alpha = 0.2 + Math.sin(phase + idx) * 0.15;
              ctx.strokeStyle = `rgba(255, 191, 0, ${alpha})`;
              ctx.lineWidth = 1;
              ctx.stroke();
            }
          });
        });

        processes.forEach((proc, idx) => {
          const angle = (idx / processes.length) * Math.PI * 2 - Math.PI / 2;
          const x = centerX + Math.cos(angle) * radius;
          const y = centerY + Math.sin(angle) * radius;
          
          const nodeRadius = 8 + (proc.cpu / 100) * 8;
          const stateColor = proc.state === 'running' ? '16, 185, 129' : proc.state === 'sleeping' ? '100, 100, 150' : '255, 191, 0';
          
          ctx.beginPath();
          ctx.arc(x, y, nodeRadius, 0, Math.PI * 2);
          const pulse = proc.state === 'running' ? 0.5 + Math.sin(phase * 3 + idx) * 0.3 : 0.4;
          ctx.fillStyle = `rgba(${stateColor}, ${pulse})`;
          ctx.fill();

          ctx.fillStyle = 'rgba(255, 255, 255, 0.8)';
          ctx.font = '8px monospace';
          ctx.textAlign = 'center';
          ctx.fillText(proc.name.slice(0, 4).toUpperCase(), x, y + 3);
        });

        ctx.beginPath();
        ctx.arc(centerX, centerY, 15, 0, Math.PI * 2);
        ctx.fillStyle = `rgba(16, 185, 129, ${0.3 + Math.sin(phase) * 0.2})`;
        ctx.fill();
        ctx.fillStyle = '#10b981';
        ctx.font = '10px monospace';
        ctx.textAlign = 'center';
        ctx.fillText('K', centerX, centerY + 4);
      } else if (activeMode === 'flow') {
        const flowPoints: {x: number; y: number; t: number}[] = [];
        for (let i = 0; i < 30; i++) {
          flowPoints.push({
            x: (i / 30) * width,
            y: height / 2 + Math.sin(phase * 2 + i * 0.3) * 50 * Math.sin(i * 0.1 + phase),
            t: i,
          });
        }
        
        ctx.beginPath();
        ctx.moveTo(flowPoints[0].x, flowPoints[0].y);
        for (let i = 1; i < flowPoints.length; i++) {
          ctx.lineTo(flowPoints[i].x, flowPoints[i].y);
        }
        ctx.strokeStyle = 'rgba(236, 72, 153, 0.6)';
        ctx.lineWidth = 2;
        ctx.stroke();

        flowPoints.forEach((p, i) => {
          if (i % 3 === 0) {
            ctx.beginPath();
            ctx.arc(p.x, p.y, 3 + Math.sin(phase + i) * 2, 0, Math.PI * 2);
            ctx.fillStyle = `rgba(236, 72, 153, ${0.4 + Math.sin(phase + i) * 0.3})`;
            ctx.fill();
          }
        });
      } else if (activeMode === 'bibase') {
        const binaryLayer = { x: 60, nodes: 8, color: { r: 59, g: 130, b: 246 } };
        const ternaryLayer = { x: 150, nodes: 9, color: { r: 168, g: 85, b: 247 } };
        const quantumBridge = { x: 105, nodes: 3, color: { r: 0, g: 255, b: 255 } };
        const outputLayer = { x: 240, nodes: 5, color: { r: 16, g: 185, b: 129 } };

        const layers = [binaryLayer, quantumBridge, ternaryLayer, outputLayer];
        const nodePositions: {x: number; y: number; layer: number; value: number}[][] = [];

        layers.forEach((layer, li) => {
          const positions: {x: number; y: number; layer: number; value: number}[] = [];
          for (let i = 0; i < layer.nodes; i++) {
            const y = 20 + (i / Math.max(layer.nodes - 1, 1)) * 160;
            let value: number;
            if (li === 0) value = Math.round(Math.sin(phase * 2 + i) * 0.5 + 0.5);
            else if (li === 1) value = Math.sin(phase * 3 + i) * 0.5;
            else if (li === 2) value = Math.round(Math.sin(phase + i) * 1.5) / 1.5;
            else value = (Math.sin(phase * 1.5 + i * 0.7) + 1) / 2;
            positions.push({ x: layer.x, y, layer: li, value });
          }
          nodePositions.push(positions);
        });

        for (let li = 0; li < layers.length - 1; li++) {
          const fromNodes = nodePositions[li];
          const toNodes = nodePositions[li + 1];
          fromNodes.forEach((from, fi) => {
            toNodes.forEach((to, ti) => {
              if ((fi + ti + Math.floor(phase)) % 3 === 0) {
                const strength = Math.abs(from.value) * Math.abs(to.value) * 0.8;
                ctx.beginPath();
                ctx.moveTo(from.x, from.y);
                const midX = (from.x + to.x) / 2;
                const midY = (from.y + to.y) / 2 + Math.sin(phase * 2 + fi + ti) * 8;
                ctx.quadraticCurveTo(midX, midY, to.x, to.y);
                const color = li === 1 ? quantumBridge.color : layers[li].color;
                ctx.strokeStyle = `rgba(${color.r}, ${color.g}, ${color.b}, ${0.1 + strength * 0.4})`;
                ctx.lineWidth = 0.5 + strength * 1.5;
                ctx.stroke();
              }
            });
          });
        }

        layers.forEach((layer, li) => {
          nodePositions[li].forEach((node, ni) => {
            const radius = 4 + Math.abs(node.value) * 4;
            const gradient = ctx.createRadialGradient(node.x, node.y, 0, node.x, node.y, radius * 2);
            gradient.addColorStop(0, `rgba(${layer.color.r}, ${layer.color.g}, ${layer.color.b}, ${0.6 + Math.abs(node.value) * 0.4})`);
            gradient.addColorStop(1, `rgba(${layer.color.r}, ${layer.color.g}, ${layer.color.b}, 0)`);
            ctx.beginPath();
            ctx.arc(node.x, node.y, radius, 0, Math.PI * 2);
            ctx.fillStyle = gradient;
            ctx.fill();

            ctx.font = '8px monospace';
            ctx.fillStyle = `rgba(${layer.color.r}, ${layer.color.g}, ${layer.color.b}, 0.8)`;
            ctx.textAlign = 'center';
            if (li === 0) ctx.fillText(Math.round(node.value).toString(), node.x, node.y + 3);
            else if (li === 2) {
              const tVal = node.value < -0.3 ? '-1' : node.value > 0.3 ? '+1' : '0';
              ctx.fillText(tVal, node.x, node.y + 3);
            }
          });
        });

        ctx.font = '9px monospace';
        ctx.fillStyle = 'rgba(59, 130, 246, 0.7)';
        ctx.fillText('BINARY (0,1)', 60, 190);
        ctx.fillStyle = 'rgba(0, 255, 255, 0.7)';
        ctx.fillText('Q-BRIDGE', 105, 190);
        ctx.fillStyle = 'rgba(168, 85, 247, 0.7)';
        ctx.fillText('TERNARY (-1,0,+1)', 150, 190);
        ctx.fillStyle = 'rgba(16, 185, 129, 0.7)';
        ctx.fillText('OUTPUT', 240, 190);
      }

      animationRef.current = requestAnimationFrame(animate);
    };

    animate();
    return () => cancelAnimationFrame(animationRef.current);
  }, [activeMode, neuralNodes, entangledPairs, memoryBlocks, processes, entropy, isLive]);

  const stats = useMemo(() => ({
    neural: neuralNodes.length,
    entangle: entangledPairs.length,
    memory: memoryBlocks.filter(m => m.isActive).length,
    process: processes.filter(p => p.state === 'running').length,
    entropy: ((entropy ?? 0) * 100).toFixed(1),
  }), [neuralNodes, entangledPairs, memoryBlocks, processes, entropy]);

  return (
    <div className="h-full flex flex-col bg-black/95 text-emerald-400 font-mono text-xs overflow-hidden">
      <div className="flex items-center justify-between px-2 py-1 border-b border-emerald-900/50 bg-emerald-900/20">
        <div className="flex items-center gap-2">
          <Eye size={14} className="text-emerald-400" />
          <span className="text-emerald-300 font-bold text-[11px]">MN3M0·SPECTRE</span>
        </div>
        <div className="flex items-center gap-2">
          <button
            onClick={() => setIsLive(!isLive)}
            className={`px-2 py-0.5 rounded text-[9px] ${isLive ? 'bg-emerald-500/30 text-emerald-300' : 'bg-gray-700/50 text-gray-400'}`}
          >
            {isLive ? '◉ LIVE' : '○ PAUSED'}
          </button>
        </div>
      </div>

      <div className="flex border-b border-emerald-900/30">
        {SPECTRE_MODES.map(mode => (
          <button
            key={mode.id}
            onClick={() => setActiveMode(mode.id)}
            className={`flex items-center gap-1 px-2 py-1.5 text-[10px] transition-all ${
              activeMode === mode.id ? MODE_STYLES[mode.id].active : MODE_STYLES[mode.id].inactive
            }`}
          >
            {mode.icon}
            <span className="hidden sm:inline">{mode.label}</span>
          </button>
        ))}
      </div>

      <div className="flex-1 relative">
        <canvas ref={canvasRef} className="w-full h-full" />
        
        <div className="absolute bottom-2 right-2 bg-black/70 rounded px-2 py-1 text-[9px] border border-emerald-900/50">
          <div className="flex items-center gap-2">
            <span className="text-cyan-400">Q:{stats.entangle}</span>
            <span className="text-emerald-400">N:{stats.neural}</span>
            <span className="text-purple-400">M:{stats.memory}</span>
            <span className="text-amber-400">P:{stats.process}</span>
          </div>
        </div>

        <div className="absolute top-2 left-2 text-[8px] text-emerald-600">
          {activeMode === 'neural' && 'Red neuronal adaptativa en tiempo real'}
          {activeMode === 'entangle' && 'Pares cuánticos entrelazados entre subsistemas'}
          {activeMode === 'memory' && 'Mapa de memoria holográfica activa'}
          {activeMode === 'process' && 'Procesos del kernel y sus conexiones'}
          {activeMode === 'flow' && 'Flujo de información entre capas ontológicas'}
        </div>
      </div>

      <div className="border-t border-emerald-900/50 p-2 bg-black/50">
        <div className="flex justify-between items-center">
          <div className="flex gap-3 text-[9px]">
            <span className="text-emerald-600">ENTROPY: <span className="text-emerald-400">{stats.entropy}%</span></span>
            <span className="text-cyan-600">LINKS: <span className="text-cyan-400">{stats.entangle}</span></span>
            <span className="text-purple-600">ACTIVE: <span className="text-purple-400">{stats.memory}</span></span>
          </div>
          <div className="text-[8px] text-gray-500">
            Real-time dependencies
          </div>
        </div>
      </div>
    </div>
  );
}
