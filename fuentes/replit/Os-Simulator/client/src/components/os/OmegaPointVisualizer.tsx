import { useState, useEffect, useRef, useMemo } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { 
  ONTOLOGICAL_GRAPH, 
  ComponentId, 
  CATEGORY_COLORS,
  getConnections,
  getConnectionStrength,
  OntologicalNode,
  validateConnections,
  ensureSymmetricConnections,
  TOTAL_COMPONENTS
} from '@/lib/OmegaPoint';
import { useEntropyTheme } from '@/contexts/EntropyThemeContext';

ensureSymmetricConnections();
const validationResult = validateConnections();
if (!validationResult.valid) {
  console.warn('[OmegAP01nT] Validation errors:', validationResult.errors);
} else {
  console.log(`[OmegAP01nT] Graph validated: ${TOTAL_COMPONENTS} components, all with ≥3 connections (symmetric)`);
}

interface OmegaPointVisualizerProps {
  onSelectNode?: (id: ComponentId) => void;
  activeNodes?: ComponentId[];
  className?: string;
}

export function OmegaPointVisualizer({ 
  onSelectNode, 
  activeNodes = [],
  className = '' 
}: OmegaPointVisualizerProps) {
  const { theme } = useEntropyTheme();
  const canvasRef = useRef<HTMLCanvasElement>(null);
  const [hoveredNode, setHoveredNode] = useState<ComponentId | null>(null);
  const [rotation, setRotation] = useState(0);
  const [selectedNode, setSelectedNode] = useState<ComponentId | null>(null);

  const entropy = theme.entropy / 100;
  const nodes = useMemo(() => Object.values(ONTOLOGICAL_GRAPH), []);

  useEffect(() => {
    const interval = setInterval(() => {
      setRotation(r => (r + 0.005) % (Math.PI * 2));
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
    const maxRadius = Math.min(width, height) * 0.4;

    ctx.clearRect(0, 0, width, height);

    ctx.beginPath();
    ctx.arc(centerX, centerY, maxRadius * 1.1, 0, Math.PI * 2);
    const bgGrad = ctx.createRadialGradient(centerX, centerY, 0, centerX, centerY, maxRadius * 1.1);
    bgGrad.addColorStop(0, 'rgba(0, 50, 30, 0.3)');
    bgGrad.addColorStop(1, 'rgba(0, 0, 0, 0)');
    ctx.fillStyle = bgGrad;
    ctx.fill();

    const nodePositions = new Map<ComponentId, { x: number; y: number }>();
    
    nodes.forEach((node, i) => {
      if (node.isOmegaPoint) {
        nodePositions.set(node.id, { x: centerX, y: centerY });
      } else {
        const layerRadius = maxRadius * (0.3 + (node.layer / 7) * 0.7);
        const categoryOffset = {
          orden: 0,
          vector: Math.PI / 2,
          kha0z: Math.PI,
          bioetiko: Math.PI * 1.5
        }[node.category];
        
        const nodesInCategory = nodes.filter(n => n.category === node.category && !n.isOmegaPoint);
        const indexInCategory = nodesInCategory.indexOf(node);
        const spreadAngle = Math.PI / 2;
        const angleOffset = (indexInCategory / nodesInCategory.length - 0.5) * spreadAngle;
        
        const angle = rotation + categoryOffset + angleOffset;
        const x = centerX + Math.cos(angle) * layerRadius;
        const y = centerY + Math.sin(angle) * layerRadius;
        nodePositions.set(node.id, { x, y });
      }
    });

    nodes.forEach(node => {
      const pos = nodePositions.get(node.id)!;
      node.connections.forEach(connId => {
        const connPos = nodePositions.get(connId);
        if (!connPos) return;
        
        const strength = getConnectionStrength(node.id, connId);
        const isActive = activeNodes.includes(node.id) && activeNodes.includes(connId);
        const isHovered = hoveredNode === node.id || hoveredNode === connId;
        
        ctx.beginPath();
        ctx.moveTo(pos.x, pos.y);
        ctx.lineTo(connPos.x, connPos.y);
        
        const alpha = isHovered ? 0.8 : isActive ? 0.5 : 0.1 + strength * 0.2;
        const color = node.isOmegaPoint || ONTOLOGICAL_GRAPH[connId]?.isOmegaPoint
          ? `rgba(255, 215, 0, ${alpha})`
          : `rgba(0, 255, 157, ${alpha})`;
        
        ctx.strokeStyle = color;
        ctx.lineWidth = isHovered ? 2 : 0.5 + strength;
        ctx.stroke();
      });
    });

    nodes.forEach(node => {
      const pos = nodePositions.get(node.id)!;
      const isActive = activeNodes.includes(node.id);
      const isHovered = hoveredNode === node.id;
      const isSelected = selectedNode === node.id;
      
      let radius = node.isOmegaPoint ? 16 : 8;
      if (isHovered) radius *= 1.3;
      if (isSelected) radius *= 1.2;
      if (isActive) radius *= 1.1;

      const colorMap = {
        orden: '#06b6d4',
        vector: '#f59e0b',
        kha0z: '#a855f7',
        bioetiko: '#10b981'
      };
      const baseColor = node.isOmegaPoint ? '#ffd700' : colorMap[node.category];
      
      ctx.beginPath();
      ctx.arc(pos.x, pos.y, radius, 0, Math.PI * 2);
      
      const gradient = ctx.createRadialGradient(pos.x, pos.y, 0, pos.x, pos.y, radius);
      gradient.addColorStop(0, baseColor);
      gradient.addColorStop(0.7, baseColor + 'aa');
      gradient.addColorStop(1, baseColor + '33');
      
      ctx.fillStyle = gradient;
      ctx.fill();

      if (node.isOmegaPoint || isHovered) {
        ctx.shadowBlur = 20;
        ctx.shadowColor = baseColor;
        ctx.strokeStyle = baseColor;
        ctx.lineWidth = 2;
        ctx.stroke();
        ctx.shadowBlur = 0;
      }

      if (isHovered || node.isOmegaPoint) {
        ctx.font = '10px monospace';
        ctx.fillStyle = '#fff';
        ctx.textAlign = 'center';
        ctx.fillText(node.name, pos.x, pos.y + radius + 14);
      }
    });

  }, [nodes, rotation, hoveredNode, selectedNode, activeNodes, entropy]);

  const getNodePosition = (node: OntologicalNode, centerX: number, centerY: number, maxRadius: number) => {
    if (node.isOmegaPoint) {
      return { x: centerX, y: centerY };
    }
    const layerRadius = maxRadius * (0.3 + (node.layer / 7) * 0.7);
    const categoryOffset = {
      orden: 0,
      vector: Math.PI / 2,
      kha0z: Math.PI,
      bioetiko: Math.PI * 1.5
    }[node.category];
    
    const nodesInCategory = nodes.filter(n => n.category === node.category && !n.isOmegaPoint);
    const indexInCategory = nodesInCategory.indexOf(node);
    const spreadAngle = Math.PI / 2;
    const angleOffset = (indexInCategory / nodesInCategory.length - 0.5) * spreadAngle;
    
    const angle = rotation + categoryOffset + angleOffset;
    return {
      x: centerX + Math.cos(angle) * layerRadius,
      y: centerY + Math.sin(angle) * layerRadius
    };
  };

  const handleCanvasMove = (e: React.MouseEvent<HTMLCanvasElement>) => {
    const canvas = canvasRef.current;
    if (!canvas) return;
    
    const rect = canvas.getBoundingClientRect();
    const x = (e.clientX - rect.left) * (canvas.width / rect.width);
    const y = (e.clientY - rect.top) * (canvas.height / rect.height);
    
    const centerX = canvas.width / 2;
    const centerY = canvas.height / 2;
    const maxRadius = Math.min(canvas.width, canvas.height) * 0.4;

    for (const node of nodes) {
      const pos = getNodePosition(node, centerX, centerY, maxRadius);
      const dist = Math.sqrt((x - pos.x) ** 2 + (y - pos.y) ** 2);
      if (dist < 20) {
        setHoveredNode(node.id);
        return;
      }
    }
    setHoveredNode(null);
  };

  const handleCanvasClick = (e: React.MouseEvent<HTMLCanvasElement>) => {
    const canvas = canvasRef.current;
    if (!canvas) return;
    
    const rect = canvas.getBoundingClientRect();
    const x = (e.clientX - rect.left) * (canvas.width / rect.width);
    const y = (e.clientY - rect.top) * (canvas.height / rect.height);
    
    const centerX = canvas.width / 2;
    const centerY = canvas.height / 2;
    const maxRadius = Math.min(canvas.width, canvas.height) * 0.4;

    for (const node of nodes) {
      const pos = getNodePosition(node, centerX, centerY, maxRadius);
      const dist = Math.sqrt((x - pos.x) ** 2 + (y - pos.y) ** 2);
      if (dist < 20) {
        setSelectedNode(node.id);
        onSelectNode?.(node.id);
        return;
      }
    }
  };

  const connections = selectedNode ? getConnections(selectedNode) : [];

  return (
    <motion.div 
      className={`relative ${className}`}
      initial={{ opacity: 0 }}
      animate={{ opacity: 1 }}
      data-testid="omega-point-visualizer"
    >
      <div className="absolute top-2 left-2 z-10 text-xs text-amber-400 font-mono flex items-center gap-2">
        <span className="w-2 h-2 rounded-full bg-amber-400 animate-pulse" />
        OmegAP01nT
      </div>
      
      <canvas 
        ref={canvasRef}
        width={400}
        height={400}
        className="w-full h-full bg-black/50 rounded-lg cursor-pointer"
        onClick={handleCanvasClick}
        onMouseMove={handleCanvasMove}
        onMouseLeave={() => setHoveredNode(null)}
        data-testid="omega-canvas"
      />

      <AnimatePresence>
        {selectedNode && (
          <motion.div 
            className="absolute bottom-2 left-2 right-2 bg-black/80 border border-emerald-700/50 rounded p-2 text-xs"
            initial={{ opacity: 0, y: 10 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, y: 10 }}
          >
            <div className="text-emerald-400 font-bold mb-1">
              {ONTOLOGICAL_GRAPH[selectedNode]?.name}
            </div>
            <div className="text-gray-400 text-[10px]">
              Conexiones: {connections.map(c => c.name).join(', ')}
            </div>
          </motion.div>
        )}
      </AnimatePresence>

      <div className="absolute top-2 right-2 text-[10px] font-mono space-y-0.5">
        <div className="text-cyan-400">● ORDEN (+1)</div>
        <div className="text-amber-400">● VECTOR (0)</div>
        <div className="text-purple-400">● KHA0Z (-1)</div>
        <div className="text-emerald-400">● BIOÉTIÍKO (∞)</div>
      </div>
    </motion.div>
  );
}
