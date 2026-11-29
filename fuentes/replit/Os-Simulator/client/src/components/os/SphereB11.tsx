import { useState, useEffect, useRef } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { useEntropyTheme } from '@/contexts/EntropyThemeContext';
import { useBiblioteca, MemoriaBlock } from './BibliotecaMultidimensional';

interface SphereB11Props {
  className?: string;
}

export function SphereB11({ className = '' }: SphereB11Props) {
  const { theme } = useEntropyTheme();
  const { memorias, selectedMemoria, selectMemoria, projectToFace, activeBanachNode, dispersion, kr0noSync } = useBiblioteca();
  const canvasRef = useRef<HTMLCanvasElement>(null);
  const [rotation, setRotation] = useState({ x: 0.2, y: 0 });
  const [time, setTime] = useState(0);

  const entropy = theme.entropy / 100;

  const b11Memorias = memorias.filter(m => m.base === 11);
  const b10InSphere = memorias.filter(m => m.base === 10).slice(0, 20);

  useEffect(() => {
    const interval = setInterval(() => {
      setTime(t => t + 0.01);
      setRotation(r => ({
        x: r.x + 0.003,
        y: r.y + 0.005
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
    const cx = width / 2;
    const cy = height / 2;
    const baseRadius = Math.min(width, height) * 0.35;

    ctx.clearRect(0, 0, width, height);

    const bgGradient = ctx.createRadialGradient(cx, cy, 0, cx, cy, baseRadius * 1.5);
    bgGradient.addColorStop(0, 'rgba(30, 0, 50, 0.3)');
    bgGradient.addColorStop(1, 'rgba(0, 0, 0, 0)');
    ctx.fillStyle = bgGradient;
    ctx.fillRect(0, 0, width, height);

    const wireframeCount = 12;
    ctx.strokeStyle = 'rgba(191, 95, 255, 0.15)';
    ctx.lineWidth = 0.5;
    
    for (let i = 0; i < wireframeCount; i++) {
      const angle = (i / wireframeCount) * Math.PI + rotation.y;
      ctx.beginPath();
      ctx.ellipse(cx, cy, baseRadius * Math.abs(Math.cos(angle)), baseRadius, 0, 0, Math.PI * 2);
      ctx.stroke();
    }

    for (let i = 1; i < wireframeCount; i++) {
      const phi = (i / wireframeCount) * Math.PI;
      const r = baseRadius * Math.sin(phi);
      const y = cy + baseRadius * Math.cos(phi) * Math.cos(rotation.x);
      ctx.beginPath();
      ctx.ellipse(cx, y, r, r * Math.abs(Math.sin(rotation.x + 0.3)), 0, 0, Math.PI * 2);
      ctx.stroke();
    }

    const typeColors: Record<MemoriaBlock['type'], string> = {
      documento: '#00ff9d',
      proceso: '#ff6b6b',
      memoria: '#4ecdc4',
      cache: '#ffe66d',
      axioma: '#bf5fff',
    };

    const project = (theta: number, phi: number, r: number) => {
      const x3d = r * Math.sin(phi) * Math.cos(theta + rotation.y);
      const y3d = r * Math.sin(phi) * Math.sin(theta + rotation.y);
      const z3d = r * Math.cos(phi);

      const cosX = Math.cos(rotation.x);
      const sinX = Math.sin(rotation.x);
      const y2d = y3d * cosX - z3d * sinX;
      const z2d = y3d * sinX + z3d * cosX;

      const scale = 1 + z2d / (baseRadius * 2);
      return {
        x: cx + x3d * scale,
        y: cy + y2d * scale,
        z: z2d,
        scale
      };
    };

    ctx.beginPath();
    ctx.arc(cx, cy, 8, 0, Math.PI * 2);
    const tetraGradient = ctx.createRadialGradient(cx, cy, 0, cx, cy, 8);
    tetraGradient.addColorStop(0, 'rgba(255, 255, 255, 0.9)');
    tetraGradient.addColorStop(0.5, 'rgba(191, 95, 255, 0.7)');
    tetraGradient.addColorStop(1, 'rgba(0, 0, 0, 0.5)');
    ctx.fillStyle = tetraGradient;
    ctx.fill();
    
    ctx.strokeStyle = 'rgba(191, 95, 255, 0.8)';
    ctx.lineWidth = 1;
    ctx.beginPath();
    for (let i = 0; i < 4; i++) {
      const angle = (i / 4) * Math.PI * 2 + time;
      const px = cx + Math.cos(angle) * 12;
      const py = cy + Math.sin(angle) * 12;
      ctx.moveTo(cx, cy);
      ctx.lineTo(px, py);
    }
    ctx.stroke();

    const layer1Count = 330;
    const layer1Radius = baseRadius * 0.7;
    ctx.fillStyle = 'rgba(191, 95, 255, 0.1)';
    for (let i = 0; i < layer1Count / 10; i++) {
      const theta = (i / (layer1Count / 10)) * Math.PI * 2;
      const phi = Math.PI / 2 + Math.sin(time + i * 0.5) * 0.3;
      const p = project(theta, phi, layer1Radius);
      if (p.z > -baseRadius * 0.5) {
        ctx.beginPath();
        ctx.arc(p.x, p.y, 1.5 * p.scale, 0, Math.PI * 2);
        ctx.fill();
      }
    }

    const allMemorias = [...b11Memorias, ...b10InSphere];
    const sortedMemorias = allMemorias.sort((a, b) => {
      const pA = project(a.coords.b11.theta, a.coords.b11.phi, baseRadius * a.coords.b11.r);
      const pB = project(b.coords.b11.theta, b.coords.b11.phi, baseRadius * b.coords.b11.r);
      return pA.z - pB.z;
    });

    sortedMemorias.forEach((memoria, idx) => {
      const r = baseRadius * memoria.coords.b11.r;
      const p = project(memoria.coords.b11.theta, memoria.coords.b11.phi, r);
      
      const size = (3 + memoria.entropy * 3) * p.scale;
      const alpha = 0.3 + (p.z / baseRadius + 1) * 0.35;
      const isSelected = selectedMemoria?.id === memoria.id;
      const color = typeColors[memoria.type];

      if (isSelected) {
        ctx.shadowColor = '#ffffff';
        ctx.shadowBlur = 15;
      }

      if (memoria.base === 11) {
        ctx.beginPath();
        for (let i = 0; i < 6; i++) {
          const angle = (i / 6) * Math.PI * 2 + time * 0.5;
          const hx = p.x + Math.cos(angle) * size;
          const hy = p.y + Math.sin(angle) * size;
          if (i === 0) ctx.moveTo(hx, hy);
          else ctx.lineTo(hx, hy);
        }
        ctx.closePath();
      } else {
        ctx.beginPath();
        ctx.arc(p.x, p.y, size, 0, Math.PI * 2);
      }

      ctx.fillStyle = `${color}${Math.floor(alpha * 255).toString(16).padStart(2, '0')}`;
      ctx.fill();

      if (isSelected) {
        ctx.strokeStyle = '#ffffff';
        ctx.lineWidth = 2;
        ctx.stroke();
        ctx.shadowBlur = 0;
      }
    });

    ctx.fillStyle = 'rgba(191, 95, 255, 0.5)';
    ctx.font = '8px monospace';
    ctx.textAlign = 'center';
    ctx.fillText('1000 + 330 + 1', cx, height - 10);

    if (activeBanachNode && dispersion > 0) {
      const divPhase = (time * 3) % (Math.PI * 2);
      const banachR = baseRadius * 0.7;
      
      const project = (theta: number, phi: number, r: number) => {
        const x3d = r * Math.sin(phi) * Math.cos(theta + rotation.y);
        const y3d = r * Math.sin(phi) * Math.sin(theta + rotation.y);
        const z3d = r * Math.cos(phi);
        const cosX = Math.cos(rotation.x);
        const sinX = Math.sin(rotation.x);
        const y2d = y3d * cosX - z3d * sinX;
        const z2d = y3d * sinX + z3d * cosX;
        const scale = 1 + z2d / (baseRadius * 2);
        return { x: cx + x3d * scale, y: cy + y2d * scale, scale };
      };
      
      const divisions = [
        { offset: 0, label: '1' },
        { offset: (Math.PI * 2) / 3, label: '3' },
        { offset: (Math.PI * 4) / 3, label: '∞' },
      ];
      
      divisions.forEach((div, i) => {
        const spread = dispersion * 0.3;
        const theta = activeBanachNode.theta + Math.cos(divPhase + div.offset) * spread;
        const phi = activeBanachNode.phi + Math.sin(divPhase + div.offset) * spread * 0.5;
        
        const projected = project(theta, phi, banachR);
        const nodeSize = 10 * projected.scale * (1 + Math.sin(time * 5 + i) * 0.2);
        
        ctx.shadowColor = activeBanachNode.color;
        ctx.shadowBlur = 20;
        ctx.beginPath();
        ctx.arc(projected.x, projected.y, nodeSize, 0, Math.PI * 2);
        ctx.fillStyle = activeBanachNode.color;
        ctx.fill();
        ctx.shadowBlur = 0;
        
        ctx.fillStyle = '#000000';
        ctx.font = 'bold 10px monospace';
        ctx.textAlign = 'center';
        ctx.textBaseline = 'middle';
        ctx.fillText(div.label, projected.x, projected.y);
        
        if (i > 0) {
          const prevOffset = divisions[i - 1].offset;
          const prevTheta = activeBanachNode.theta + Math.cos(divPhase + prevOffset) * spread;
          const prevPhi = activeBanachNode.phi + Math.sin(divPhase + prevOffset) * spread * 0.5;
          const prevProj = project(prevTheta, prevPhi, banachR);
          
          ctx.strokeStyle = `${activeBanachNode.color}80`;
          ctx.lineWidth = 2;
          ctx.beginPath();
          ctx.moveTo(prevProj.x, prevProj.y);
          ctx.lineTo(projected.x, projected.y);
          ctx.stroke();
        }
      });
      
      const lastDiv = divisions[divisions.length - 1];
      const lastTheta = activeBanachNode.theta + Math.cos(divPhase + lastDiv.offset) * dispersion * 0.3;
      const lastPhi = activeBanachNode.phi + Math.sin(divPhase + lastDiv.offset) * dispersion * 0.3 * 0.5;
      const lastProj = project(lastTheta, lastPhi, banachR);
      const firstTheta = activeBanachNode.theta + Math.cos(divPhase) * dispersion * 0.3;
      const firstPhi = activeBanachNode.phi + Math.sin(divPhase) * dispersion * 0.3 * 0.5;
      const firstProj = project(firstTheta, firstPhi, banachR);
      
      ctx.strokeStyle = `${activeBanachNode.color}80`;
      ctx.lineWidth = 2;
      ctx.beginPath();
      ctx.moveTo(lastProj.x, lastProj.y);
      ctx.lineTo(firstProj.x, firstProj.y);
      ctx.stroke();
      
      const centerProj = project(activeBanachNode.theta, activeBanachNode.phi, banachR * 0.5);
      ctx.shadowColor = activeBanachNode.color;
      ctx.shadowBlur = 10;
      ctx.fillStyle = activeBanachNode.color;
      ctx.font = 'bold 12px monospace';
      ctx.textAlign = 'center';
      ctx.fillText('0', centerProj.x, centerProj.y);
      ctx.shadowBlur = 0;
    }

  }, [b11Memorias, b10InSphere, rotation, selectedMemoria, time, entropy, activeBanachNode, dispersion]);

  const handleClick = (e: React.MouseEvent<HTMLCanvasElement>) => {
    const canvas = canvasRef.current;
    if (!canvas) return;
    
    const rect = canvas.getBoundingClientRect();
    const scaleX = canvas.width / rect.width;
    const scaleY = canvas.height / rect.height;
    const clickX = (e.clientX - rect.left) * scaleX;
    const clickY = (e.clientY - rect.top) * scaleY;

    const cx = canvas.width / 2;
    const cy = canvas.height / 2;
    const baseRadius = Math.min(canvas.width, canvas.height) * 0.35;

    const project = (theta: number, phi: number, r: number) => {
      const x3d = r * Math.sin(phi) * Math.cos(theta + rotation.y);
      const y3d = r * Math.sin(phi) * Math.sin(theta + rotation.y);
      const z3d = r * Math.cos(phi);
      const cosX = Math.cos(rotation.x);
      const sinX = Math.sin(rotation.x);
      const y2d = y3d * cosX - z3d * sinX;
      const z2d = y3d * sinX + z3d * cosX;
      const scale = 1 + z2d / (baseRadius * 2);
      return { x: cx + x3d * scale, y: cy + y2d * scale, scale };
    };

    let closestMemoria: MemoriaBlock | null = null;
    let closestDist = Infinity;

    [...b11Memorias, ...b10InSphere].forEach(memoria => {
      const r = baseRadius * memoria.coords.b11.r;
      const p = project(memoria.coords.b11.theta, memoria.coords.b11.phi, r);
      const dist = Math.sqrt((clickX - p.x) ** 2 + (clickY - p.y) ** 2);
      const size = (3 + memoria.entropy * 3) * p.scale;

      if (dist < size * 2 && dist < closestDist) {
        closestDist = dist;
        closestMemoria = memoria;
      }
    });

    if (closestMemoria) {
      selectMemoria(closestMemoria);
      const mem = closestMemoria as MemoriaBlock;
      const faces: Array<'front' | 'back' | 'left' | 'right' | 'top' | 'bottom'> = ['front', 'back', 'left', 'right', 'top', 'bottom'];
      const faceIdx = Math.floor(mem.coords.b11.theta / (Math.PI * 2) * 6) % 6;
      projectToFace(closestMemoria, faces[faceIdx]);
    }
  };

  return (
    <motion.div 
      className={`relative rounded-lg overflow-hidden bg-black/80 border border-purple-500/30 ${className}`}
      initial={{ opacity: 0 }}
      animate={{ opacity: 1 }}
    >
      <div className="absolute top-2 left-2 z-10">
        <div className="text-xs text-purple-400 font-mono">ESFERA B11</div>
        <div className="text-[10px] text-gray-500">11³ = 1331 bloques</div>
      </div>

      <div className="absolute top-2 right-2 z-10 text-[9px] text-purple-300 text-right">
        <div>⬡ B11: {b11Memorias.length}</div>
        <div>● B10: {b10InSphere.length}</div>
        <div className="text-gray-500">△ Tetraedro central</div>
        {activeBanachNode && (
          <div className="mt-1 px-2 py-1 rounded font-mono animate-pulse" 
               style={{ backgroundColor: `${activeBanachNode.color}30`, borderColor: activeBanachNode.color, borderWidth: 1 }}>
            ⟐ θ:{activeBanachNode.theta.toFixed(1)} φ:{activeBanachNode.phi.toFixed(1)}
          </div>
        )}
        {dispersion > 0 && (
          <div className={`mt-1 text-[8px] ${
            kr0noSync.phase === 'CAOS' ? 'text-red-400' :
            kr0noSync.phase === 'TRANSICION' ? 'text-yellow-400' : 'text-green-400'
          }`}>
            ◈ {kr0noSync.phase} | D{(dispersion * 100).toFixed(0)}%
          </div>
        )}
      </div>

      <canvas 
        ref={canvasRef}
        width={300}
        height={300}
        className="w-full h-auto cursor-pointer"
        onClick={handleClick}
        data-testid="sphere-b11-canvas"
      />

      <AnimatePresence>
        {selectedMemoria && selectedMemoria.base === 11 && (
          <motion.div
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            className="absolute bottom-2 left-2 right-2 bg-purple-900/50 border border-purple-500/50 rounded p-2"
          >
            <div className="text-[10px] text-purple-300 font-mono truncate">{selectedMemoria.name}</div>
            <div className="text-[9px] text-gray-400">
              θ:{selectedMemoria.coords.b11.theta.toFixed(2)} φ:{selectedMemoria.coords.b11.phi.toFixed(2)}
            </div>
          </motion.div>
        )}
      </AnimatePresence>
    </motion.div>
  );
}
