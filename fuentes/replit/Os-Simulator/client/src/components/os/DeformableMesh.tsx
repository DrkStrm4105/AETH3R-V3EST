import { useState, useEffect, useMemo, useRef } from 'react';
import { motion } from 'framer-motion';
import { useEntropyTheme } from '@/contexts/EntropyThemeContext';

interface MeshNode {
  x: number;
  y: number;
  baseX: number;
  baseY: number;
  displacement: number;
}

interface DeformableMeshProps {
  width?: number;
  height?: number;
  gridSize?: number;
  className?: string;
  showPulse?: boolean;
}

const PHI = 1.618033988749895;

export function DeformableMesh({ 
  width = 400, 
  height = 300, 
  gridSize = 12,
  className = '',
  showPulse = true
}: DeformableMeshProps) {
  const { theme } = useEntropyTheme();
  const [time, setTime] = useState(0);
  const [pulsePhase, setPulsePhase] = useState(0);
  const canvasRef = useRef<HTMLCanvasElement>(null);
  
  const entropy = theme.entropy / 100;
  const ternaryState = entropy > 0.66 ? 1 : entropy < 0.33 ? -1 : 0;
  const isEquilibrium = ternaryState === 0;
  const [pulsePolarity, setPulsePolarity] = useState<1 | -1>(1);

  useEffect(() => {
    const interval = setInterval(() => {
      setTime(t => t + 0.03);
      if (isEquilibrium && showPulse) {
        setPulsePhase(p => (p + 0.05) % (Math.PI * 2));
        if (Math.sin(pulsePhase) > 0.9) {
          setPulsePolarity(prev => prev === 1 ? -1 : 1);
        }
      }
    }, 33);
    return () => clearInterval(interval);
  }, [isEquilibrium, showPulse, pulsePhase]);

  const nodes = useMemo(() => {
    const result: MeshNode[][] = [];
    const cellW = width / (gridSize - 1);
    const cellH = height / (gridSize - 1);
    const centerX = width / 2;
    const centerY = height / 2;
    
    for (let y = 0; y < gridSize; y++) {
      const row: MeshNode[] = [];
      for (let x = 0; x < gridSize; x++) {
        const baseX = x * cellW;
        const baseY = y * cellH;
        
        const dx = baseX - centerX;
        const dy = baseY - centerY;
        const dist = Math.sqrt(dx * dx + dy * dy);
        const maxDist = Math.sqrt(centerX * centerX + centerY * centerY);
        const normalizedDist = dist / maxDist;
        
        const wavePhase = dist * 0.02 + time;
        const entropyWarp = Math.sin(wavePhase) * entropy * 25;
        const chaosNoise = entropy > 0.5 ? (Math.random() - 0.5) * entropy * 10 : 0;
        
        const pulse = (showPulse && isEquilibrium) ? Math.sin(pulsePhase - normalizedDist * 2) * pulsePolarity * 8 : 0;
        
        const gravityWarp = entropy * Math.pow(1 - normalizedDist, 2) * 20 * Math.sign(dx || 1);
        
        const totalDisplacement = entropyWarp + chaosNoise + pulse + gravityWarp;
        
        const angle = Math.atan2(dy, dx);
        const displaceX = baseX + Math.cos(angle) * totalDisplacement * 0.5;
        const displaceY = baseY + Math.sin(angle) * totalDisplacement;
        
        row.push({
          x: displaceX,
          y: displaceY,
          baseX,
          baseY,
          displacement: Math.abs(totalDisplacement)
        });
      }
      result.push(row);
    }
    return result;
  }, [time, entropy, pulsePhase, pulsePolarity, isEquilibrium, width, height, gridSize, showPulse]);

  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas) return;
    
    const ctx = canvas.getContext('2d');
    if (!ctx) return;
    
    ctx.clearRect(0, 0, width, height);
    
    const baseHue = ternaryState === 1 ? 120 : ternaryState === -1 ? 0 : 180;
    const glowIntensity = 0.3 + Math.sin(pulsePhase) * 0.2 * (1 - entropy);
    
    ctx.strokeStyle = `hsla(${baseHue}, 80%, 50%, ${0.15 + entropy * 0.2})`;
    ctx.lineWidth = 1;
    
    for (let y = 0; y < gridSize; y++) {
      ctx.beginPath();
      for (let x = 0; x < gridSize; x++) {
        const node = nodes[y][x];
        if (x === 0) {
          ctx.moveTo(node.x, node.y);
        } else {
          ctx.lineTo(node.x, node.y);
        }
      }
      ctx.stroke();
    }
    
    for (let x = 0; x < gridSize; x++) {
      ctx.beginPath();
      for (let y = 0; y < gridSize; y++) {
        const node = nodes[y][x];
        if (y === 0) {
          ctx.moveTo(node.x, node.y);
        } else {
          ctx.lineTo(node.x, node.y);
        }
      }
      ctx.stroke();
    }
    
    for (let y = 0; y < gridSize; y++) {
      for (let x = 0; x < gridSize; x++) {
        const node = nodes[y][x];
        const intensity = node.displacement / 30;
        const nodeHue = baseHue + intensity * 60;
        
        ctx.beginPath();
        ctx.arc(node.x, node.y, 1.5 + intensity * 2, 0, Math.PI * 2);
        ctx.fillStyle = `hsla(${nodeHue}, 90%, ${50 + intensity * 30}%, ${0.5 + intensity * 0.5})`;
        ctx.fill();
        
        if (intensity > 0.5) {
          ctx.beginPath();
          ctx.arc(node.x, node.y, 4 + intensity * 4, 0, Math.PI * 2);
          ctx.fillStyle = `hsla(${nodeHue}, 100%, 70%, ${intensity * 0.3})`;
          ctx.fill();
        }
      }
    }
    
    if (showPulse && entropy < 0.5) {
      const pulseRadius = 50 + Math.sin(pulsePhase) * 30;
      const gradient = ctx.createRadialGradient(
        width / 2, height / 2, 0,
        width / 2, height / 2, pulseRadius
      );
      gradient.addColorStop(0, `hsla(${baseHue}, 100%, 60%, ${glowIntensity})`);
      gradient.addColorStop(1, 'transparent');
      ctx.fillStyle = gradient;
      ctx.fillRect(0, 0, width, height);
    }
    
  }, [nodes, width, height, gridSize, entropy, pulsePhase, ternaryState, showPulse]);

  const pulseLabel = isEquilibrium && showPulse ? ` [${pulsePolarity > 0 ? '+1' : '-1'}]` : '';
  const stateLabel = ternaryState === 1 ? 'ORDEN (+1)' : ternaryState === -1 ? 'CAOS (-1)' : `VECTOR (0)${pulseLabel}`;
  const stateColor = ternaryState === 1 ? 'text-green-400' : ternaryState === -1 ? 'text-red-400' : 'text-cyan-400';

  return (
    <motion.div 
      className={`relative rounded-lg overflow-hidden ${className}`}
      initial={{ opacity: 0 }}
      animate={{ opacity: 1 }}
      data-testid="deformable-mesh"
    >
      <div className="absolute inset-0 bg-black/80 backdrop-blur-sm" />
      
      <canvas
        ref={canvasRef}
        width={width}
        height={height}
        className="relative z-10"
        style={{ imageRendering: 'auto' }}
      />
      
      <div className="absolute bottom-2 left-2 z-20 text-[10px] font-mono opacity-70">
        <div className={stateColor}>{stateLabel}</div>
        <div className="text-gray-400">Entropía: {Math.round(theme.entropy)}%</div>
      </div>
      
      <motion.div
        className="absolute top-2 right-2 z-20"
        animate={{ 
          scale: showPulse ? [1, 1.1, 1] : 1,
          opacity: [0.5, 1, 0.5]
        }}
        transition={{ 
          duration: 2 / PHI,
          repeat: Infinity,
          ease: "easeInOut"
        }}
      >
        <div className={`w-2 h-2 rounded-full ${
          ternaryState === 1 ? 'bg-green-500' :
          ternaryState === -1 ? 'bg-red-500' :
          'bg-cyan-500'
        }`} />
      </motion.div>
    </motion.div>
  );
}
