import { useState, useEffect, useRef, useMemo, useContext } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { useEntropyTheme } from '@/contexts/EntropyThemeContext';

interface BanachDispersionCallback {
  triggerDispersion?: (nodeKey: string) => void;
}

interface MemoryNode {
  id: string;
  name: string;
  size: number;
  type: 'file' | 'process' | 'memory' | 'cache';
  children?: MemoryNode[];
  theta: number;
  phi: number;
  depth: number;
}

interface BanachTarskiSphereProps {
  className?: string;
  onDispersion?: (nodeKey: string, decomposed: boolean) => void;
  onNodeActivate?: (node: {
    id: string;
    name: string;
    type: string;
    color: string;
    theta: number;
    phi: number;
    depth: number;
  }) => void;
}

const generateFractalMemory = (depth: number = 0, parentId: string = 'root'): MemoryNode[] => {
  if (depth > 2) return [];
  
  const types: MemoryNode['type'][] = ['file', 'process', 'memory', 'cache'];
  const names = {
    file: ['GENESIS.py', 'MEMORY_PRIME.md', 'trinity_fuga.py', 'akashic.log', 'sovereign.key'],
    process: ['Kr0noSync', 'HermesAgent', 'DataKai', 'Oneirikos', 'ShadowDaemon'],
    memory: ['L0_heap', 'L3_stack', 'L7_state', 'quantum_buffer', 'void_cache'],
    cache: ['phoneme_cache', 'mantra_buffer', 'entropy_log', 'resonance_map']
  };

  const count = 3 + Math.floor(Math.random() * 4);
  const nodes: MemoryNode[] = [];

  for (let i = 0; i < count; i++) {
    const type = types[Math.floor(Math.random() * types.length)];
    const nameList = names[type];
    const name = nameList[Math.floor(Math.random() * nameList.length)];
    const id = `${parentId}_${i}`;
    
    nodes.push({
      id,
      name: `${name}_${depth}`,
      size: Math.random() * 100 + 10,
      type,
      theta: Math.random() * Math.PI * 2,
      phi: Math.random() * Math.PI,
      depth,
      children: Math.random() > 0.4 ? generateFractalMemory(depth + 1, id) : undefined
    });
  }

  return nodes;
};

export function BanachTarskiSphere({ className = '', onDispersion, onNodeActivate }: BanachTarskiSphereProps) {
  const { theme } = useEntropyTheme();
  const canvasRef = useRef<HTMLCanvasElement>(null);
  const [rotation, setRotation] = useState({ x: 0, y: 0 });
  const [selectedNode, setSelectedNode] = useState<MemoryNode | null>(null);
  const [decomposed, setDecomposed] = useState(false);
  const [phase, setPhase] = useState(0);

  const entropy = theme.entropy / 100;

  const memoryTree = useMemo(() => generateFractalMemory(), []);

  const flatNodes = useMemo(() => {
    const flatten = (nodes: MemoryNode[], acc: MemoryNode[] = []): MemoryNode[] => {
      nodes.forEach(node => {
        acc.push(node);
        if (node.children) flatten(node.children, acc);
      });
      return acc;
    };
    return flatten(memoryTree);
  }, [memoryTree]);

  useEffect(() => {
    const interval = setInterval(() => {
      setPhase(p => (p + 0.01) % (Math.PI * 2));
      setRotation(r => ({
        x: r.x + 0.005,
        y: r.y + 0.008
      }));
    }, 33);
    return () => clearInterval(interval);
  }, []);

  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas) return;
    const ctx = canvas.getContext('2d');
    if (!ctx) return;

    const width = canvas.width;
    const height = canvas.height;
    const centerX = width / 2;
    const centerY = height / 2;
    const radius = Math.min(width, height) * 0.35;

    ctx.clearRect(0, 0, width, height);

    const bgGradient = ctx.createRadialGradient(centerX, centerY, 0, centerX, centerY, radius * 1.5);
    bgGradient.addColorStop(0, 'rgba(0, 20, 0, 0.3)');
    bgGradient.addColorStop(1, 'rgba(0, 0, 0, 0)');
    ctx.fillStyle = bgGradient;
    ctx.fillRect(0, 0, width, height);

    const wireframeCount = 8;
    ctx.strokeStyle = 'rgba(0, 255, 157, 0.1)';
    ctx.lineWidth = 0.5;

    for (let i = 0; i < wireframeCount; i++) {
      const angle = (i / wireframeCount) * Math.PI + rotation.y;
      ctx.beginPath();
      ctx.ellipse(centerX, centerY, radius * Math.abs(Math.cos(angle)), radius, 0, 0, Math.PI * 2);
      ctx.stroke();
    }

    for (let i = 0; i < wireframeCount; i++) {
      const angle = (i / wireframeCount) * Math.PI;
      const r = radius * Math.sin(angle);
      const y = centerY + radius * Math.cos(angle) * Math.cos(rotation.x);
      ctx.beginPath();
      ctx.ellipse(centerX, y, r, r * Math.abs(Math.sin(rotation.x + 0.3)), 0, 0, Math.PI * 2);
      ctx.stroke();
    }

    const typeColors: Record<MemoryNode['type'], string> = {
      file: '#00ff9d',
      process: '#ff6b6b',
      memory: '#4ecdc4',
      cache: '#ffe66d'
    };

    const sortedNodes = [...flatNodes].sort((a, b) => {
      const zA = Math.cos(a.phi) * Math.cos(rotation.x) - Math.sin(a.phi) * Math.sin(rotation.x) * Math.sin(a.theta + rotation.y);
      const zB = Math.cos(b.phi) * Math.cos(rotation.x) - Math.sin(b.phi) * Math.sin(rotation.x) * Math.sin(b.theta + rotation.y);
      return zA - zB;
    });

    sortedNodes.forEach(node => {
      const decompositionOffset = decomposed ? (node.depth + 1) * 0.3 : 0;
      const effectiveRadius = radius * (1 + decompositionOffset);
      
      const x3d = effectiveRadius * Math.sin(node.phi) * Math.cos(node.theta + rotation.y);
      const y3d = effectiveRadius * Math.sin(node.phi) * Math.sin(node.theta + rotation.y);
      const z3d = effectiveRadius * Math.cos(node.phi);

      const cosX = Math.cos(rotation.x);
      const sinX = Math.sin(rotation.x);
      const y2d = y3d * cosX - z3d * sinX;
      const z2d = y3d * sinX + z3d * cosX;

      const scale = 1 + z2d / (radius * 3);
      const screenX = centerX + x3d * scale;
      const screenY = centerY + y2d * scale;

      const nodeSize = (3 + node.size / 30) * scale;
      const alpha = 0.3 + (z2d / radius + 1) * 0.35;

      const isSelected = selectedNode?.id === node.id;
      const color = typeColors[node.type];

      if (node.children && node.children.length > 0) {
        node.children.forEach(child => {
          const cx3d = effectiveRadius * Math.sin(child.phi) * Math.cos(child.theta + rotation.y);
          const cy3d = effectiveRadius * Math.sin(child.phi) * Math.sin(child.theta + rotation.y);
          const cz3d = effectiveRadius * Math.cos(child.phi);
          const cy2d = cy3d * cosX - cz3d * sinX;
          const cz2d = cy3d * sinX + cz3d * cosX;
          const cScale = 1 + cz2d / (radius * 3);
          const cScreenX = centerX + cx3d * cScale;
          const cScreenY = centerY + cy2d * cScale;

          ctx.beginPath();
          ctx.moveTo(screenX, screenY);
          ctx.lineTo(cScreenX, cScreenY);
          ctx.strokeStyle = `rgba(0, 255, 157, ${alpha * 0.3})`;
          ctx.lineWidth = 0.5;
          ctx.stroke();
        });
      }

      ctx.beginPath();
      ctx.arc(screenX, screenY, nodeSize, 0, Math.PI * 2);
      
      const nodeGradient = ctx.createRadialGradient(screenX, screenY, 0, screenX, screenY, nodeSize);
      nodeGradient.addColorStop(0, color);
      nodeGradient.addColorStop(1, `rgba(0, 0, 0, ${alpha})`);
      
      ctx.fillStyle = nodeGradient;
      ctx.globalAlpha = alpha;
      ctx.fill();
      ctx.globalAlpha = 1;

      if (isSelected) {
        ctx.strokeStyle = '#ffffff';
        ctx.lineWidth = 2;
        ctx.stroke();
      }
    });

  }, [flatNodes, rotation, decomposed, selectedNode, phase]);

  const handleDecompose = () => {
    const newDecomposed = !decomposed;
    setDecomposed(newDecomposed);
    if (newDecomposed && onDispersion) {
      onDispersion('banach_decompose', newDecomposed);
    }
  };

  const handleCanvasClick = (e: React.MouseEvent<HTMLCanvasElement>) => {
    const canvas = canvasRef.current;
    if (!canvas) return;
    
    const rect = canvas.getBoundingClientRect();
    const scaleX = canvas.width / rect.width;
    const scaleY = canvas.height / rect.height;
    const clickX = (e.clientX - rect.left) * scaleX;
    const clickY = (e.clientY - rect.top) * scaleY;
    
    const centerX = canvas.width / 2;
    const centerY = canvas.height / 2;
    const radius = Math.min(canvas.width, canvas.height) * 0.35;

    let closestNode: MemoryNode | null = null;
    let closestDist = Infinity;

    flatNodes.forEach(node => {
      const decompositionOffset = decomposed ? (node.depth + 1) * 0.3 : 0;
      const effectiveRadius = radius * (1 + decompositionOffset);
      
      const x3d = effectiveRadius * Math.sin(node.phi) * Math.cos(node.theta + rotation.y);
      const y3d = effectiveRadius * Math.sin(node.phi) * Math.sin(node.theta + rotation.y);
      const z3d = effectiveRadius * Math.cos(node.phi);

      const cosX = Math.cos(rotation.x);
      const sinX = Math.sin(rotation.x);
      const y2d = y3d * cosX - z3d * sinX;
      const z2d = y3d * sinX + z3d * cosX;

      const scale = 1 + z2d / (radius * 3);
      const screenX = centerX + x3d * scale;
      const screenY = centerY + y2d * scale;

      const dist = Math.sqrt((clickX - screenX) ** 2 + (clickY - screenY) ** 2);
      const nodeSize = (3 + node.size / 30) * scale;

      if (dist < nodeSize * 2 && dist < closestDist) {
        closestDist = dist;
        closestNode = node;
      }
    });

    if (closestNode) {
      setSelectedNode(closestNode);
      const node = closestNode as MemoryNode;
      
      const typeColors: Record<MemoryNode['type'], string> = {
        file: '#00ff9d',
        process: '#ff6b6b',
        memory: '#4ecdc4',
        cache: '#ffe66d'
      };
      
      if (!decomposed) {
        setDecomposed(true);
      }
      
      if (onDispersion) {
        onDispersion(node.id, true);
      }
      
      if (onNodeActivate) {
        onNodeActivate({
          id: node.id,
          name: node.name,
          type: node.type,
          color: typeColors[node.type],
          theta: node.theta,
          phi: node.phi,
          depth: node.depth,
        });
      }
    } else {
      setSelectedNode(null);
    }
  };

  return (
    <motion.div 
      className={`relative rounded-lg overflow-hidden bg-black/80 border border-green-500/30 ${className}`}
      initial={{ opacity: 0 }}
      animate={{ opacity: 1 }}
    >
      <div className="absolute top-2 left-2 z-10">
        <div className="text-xs text-green-400 font-mono">BANACH-TARSKI</div>
        <div className="text-[10px] text-gray-500">Memoria Fractal</div>
      </div>

      <div className="absolute top-2 right-2 z-10">
        <button
          onClick={handleDecompose}
          className={`px-2 py-1 text-[10px] font-mono rounded transition-all ${
            decomposed 
              ? 'bg-green-500/30 text-green-300 border border-green-500/50' 
              : 'bg-gray-800/50 text-gray-400 border border-gray-600/30'
          }`}
          data-testid="button-decompose"
        >
          {decomposed ? '◉ DIVIDIDO' : '○ UNIFICADO'}
        </button>
      </div>

      <canvas 
        ref={canvasRef}
        width={300}
        height={300}
        className="w-full h-auto cursor-pointer"
        data-testid="banach-canvas"
        onClick={handleCanvasClick}
      />

      <AnimatePresence>
        {selectedNode && (
          <motion.div
            initial={{ opacity: 0, y: 10 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, y: 10 }}
            className="absolute bottom-2 left-2 right-2 bg-black/90 border border-green-500/30 rounded p-2"
          >
            <div className="text-xs text-green-400 font-mono">{selectedNode.name}</div>
            <div className="text-[10px] text-gray-500">
              Tipo: {selectedNode.type} | Tamaño: {selectedNode.size.toFixed(1)} KB
            </div>
          </motion.div>
        )}
      </AnimatePresence>

      <div className="absolute bottom-2 left-2 right-2 z-10 flex gap-2 text-[9px] text-gray-500">
        <span className="flex items-center gap-1">
          <span className="w-2 h-2 rounded-full bg-[#00ff9d]"></span> archivo
        </span>
        <span className="flex items-center gap-1">
          <span className="w-2 h-2 rounded-full bg-[#ff6b6b]"></span> proceso
        </span>
        <span className="flex items-center gap-1">
          <span className="w-2 h-2 rounded-full bg-[#4ecdc4]"></span> memoria
        </span>
        <span className="flex items-center gap-1">
          <span className="w-2 h-2 rounded-full bg-[#ffe66d]"></span> cache
        </span>
      </div>
    </motion.div>
  );
}
