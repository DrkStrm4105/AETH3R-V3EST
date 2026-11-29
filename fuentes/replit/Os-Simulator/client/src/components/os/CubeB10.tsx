import { useState, useEffect, useRef } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { useEntropyTheme } from '@/contexts/EntropyThemeContext';
import { useBiblioteca, MemoriaBlock } from './BibliotecaMultidimensional';

interface CubeB10Props {
  className?: string;
}

export function CubeB10({ className = '' }: CubeB10Props) {
  const { theme } = useEntropyTheme();
  const { memorias, selectedMemoria, projectedMemoria, projectionFace, selectMemoria, projectToFace, dispersion, kr0noSync, activeBanachNode } = useBiblioteca();
  const canvasRef = useRef<HTMLCanvasElement>(null);
  const [rotation, setRotation] = useState({ x: 0.3, y: 0.5 });
  const [isDragging, setIsDragging] = useState(false);
  const [lastMouse, setLastMouse] = useState({ x: 0, y: 0 });
  const [time, setTime] = useState(0);

  const entropy = theme.entropy / 100;

  const b10Memorias = memorias.filter(m => m.base === 10);

  useEffect(() => {
    if (isDragging) return;
    const interval = setInterval(() => {
      setTime(t => t + 0.01);
      setRotation(r => ({
        x: r.x + 0.002,
        y: r.y + 0.003
      }));
    }, 33);
    return () => clearInterval(interval);
  }, [isDragging]);

  const project3Dto2D = (x: number, y: number, z: number, cx: number, cy: number, scale: number) => {
    const cosX = Math.cos(rotation.x);
    const sinX = Math.sin(rotation.x);
    const cosY = Math.cos(rotation.y);
    const sinY = Math.sin(rotation.y);

    const x1 = x * cosY - z * sinY;
    const z1 = x * sinY + z * cosY;
    const y1 = y * cosX - z1 * sinX;
    const z2 = y * sinX + z1 * cosX;

    const perspective = 1 + z2 * 0.3;
    return {
      x: cx + x1 * scale * perspective,
      y: cy + y1 * scale * perspective,
      z: z2,
      scale: perspective
    };
  };

  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas) return;
    const ctx = canvas.getContext('2d');
    if (!ctx) return;

    const width = canvas.width;
    const height = canvas.height;
    const cx = width / 2;
    const cy = height / 2;
    const scale = Math.min(width, height) * 0.25;

    ctx.clearRect(0, 0, width, height);

    const cubeVertices = [
      [-1, -1, -1], [1, -1, -1], [1, 1, -1], [-1, 1, -1],
      [-1, -1, 1], [1, -1, 1], [1, 1, 1], [-1, 1, 1]
    ];
    const cubeEdges = [
      [0, 1], [1, 2], [2, 3], [3, 0],
      [4, 5], [5, 6], [6, 7], [7, 4],
      [0, 4], [1, 5], [2, 6], [3, 7]
    ];

    ctx.strokeStyle = 'rgba(0, 255, 157, 0.3)';
    ctx.lineWidth = 1;
    cubeEdges.forEach(([i, j]) => {
      const p1 = project3Dto2D(cubeVertices[i][0], cubeVertices[i][1], cubeVertices[i][2], cx, cy, scale);
      const p2 = project3Dto2D(cubeVertices[j][0], cubeVertices[j][1], cubeVertices[j][2], cx, cy, scale);
      ctx.beginPath();
      ctx.moveTo(p1.x, p1.y);
      ctx.lineTo(p2.x, p2.y);
      ctx.stroke();
    });

    const faceLabels: Array<{ face: typeof projectionFace; center: [number, number, number]; normal: [number, number, number] }> = [
      { face: 'front', center: [0, 0, 1], normal: [0, 0, 1] },
      { face: 'back', center: [0, 0, -1], normal: [0, 0, -1] },
      { face: 'left', center: [-1, 0, 0], normal: [-1, 0, 0] },
      { face: 'right', center: [1, 0, 0], normal: [1, 0, 0] },
      { face: 'top', center: [0, -1, 0], normal: [0, -1, 0] },
      { face: 'bottom', center: [0, 1, 0], normal: [0, 1, 0] },
    ];

    if (projectedMemoria && projectionFace) {
      const faceInfo = faceLabels.find(f => f.face === projectionFace);
      if (faceInfo) {
        const projected = project3Dto2D(
          faceInfo.center[0] * 0.8,
          faceInfo.center[1] * 0.8,
          faceInfo.center[2] * 0.8,
          cx, cy, scale
        );
        
        ctx.beginPath();
        ctx.arc(projected.x, projected.y, 30, 0, Math.PI * 2);
        ctx.fillStyle = 'rgba(191, 95, 255, 0.3)';
        ctx.fill();
        ctx.strokeStyle = '#bf5fff';
        ctx.lineWidth = 2;
        ctx.stroke();

        ctx.fillStyle = '#ffffff';
        ctx.font = '8px monospace';
        ctx.textAlign = 'center';
        ctx.fillText(projectedMemoria.name.slice(0, 12), projected.x, projected.y + 3);
      }
    }

    const typeColors: Record<MemoriaBlock['type'], string> = {
      documento: '#00ff9d',
      proceso: '#ff6b6b',
      memoria: '#4ecdc4',
      cache: '#ffe66d',
      axioma: '#bf5fff',
    };

    const dispersedMemorias = b10Memorias.map((m, idx) => {
      if (dispersion <= 0) return m;
      const primeOffset = kr0noSync.sacredPrime;
      const shiftX = Math.sin((idx * primeOffset + kr0noSync.globalTick) * 0.1) * dispersion * 2;
      const shiftY = Math.cos((idx * primeOffset + kr0noSync.globalTick) * 0.13) * dispersion * 2;
      const shiftZ = Math.sin((idx * primeOffset + kr0noSync.dimensionShift) * 0.17) * dispersion * 2;
      return {
        ...m,
        coords: {
          ...m.coords,
          b10: {
            x: m.coords.b10.x + shiftX,
            y: m.coords.b10.y + shiftY,
            z: m.coords.b10.z + shiftZ,
          }
        }
      };
    });

    const sortedMemorias = [...dispersedMemorias].sort((a, b) => {
      const pA = project3Dto2D(
        (a.coords.b10.x / 5 - 1),
        (a.coords.b10.y / 5 - 1),
        (a.coords.b10.z / 5 - 1),
        cx, cy, scale
      );
      const pB = project3Dto2D(
        (b.coords.b10.x / 5 - 1),
        (b.coords.b10.y / 5 - 1),
        (b.coords.b10.z / 5 - 1),
        cx, cy, scale
      );
      return pA.z - pB.z;
    });

    sortedMemorias.forEach(memoria => {
      const x = (memoria.coords.b10.x / 5 - 1) * 0.8;
      const y = (memoria.coords.b10.y / 5 - 1) * 0.8;
      const z = (memoria.coords.b10.z / 5 - 1) * 0.8;
      
      const projected = project3Dto2D(x, y, z, cx, cy, scale);
      const size = 4 * projected.scale;
      const alpha = 0.3 + (projected.z + 1) * 0.35;

      const isSelected = selectedMemoria?.id === memoria.id;
      const color = typeColors[memoria.type];

      if (isSelected) {
        ctx.shadowColor = color;
        ctx.shadowBlur = 10;
      }

      ctx.beginPath();
      ctx.arc(projected.x, projected.y, size, 0, Math.PI * 2);
      ctx.fillStyle = `${color}${Math.floor(alpha * 255).toString(16).padStart(2, '0')}`;
      ctx.fill();

      if (isSelected) {
        ctx.strokeStyle = '#ffffff';
        ctx.lineWidth = 2;
        ctx.stroke();
        ctx.shadowBlur = 0;
      }
    });

    if (activeBanachNode && dispersion > 0) {
      const divPhase = (time * 3) % (Math.PI * 2);
      const baseX = Math.sin(activeBanachNode.phi) * Math.cos(activeBanachNode.theta) * 0.6;
      const baseY = Math.sin(activeBanachNode.phi) * Math.sin(activeBanachNode.theta) * 0.6;
      const baseZ = Math.cos(activeBanachNode.phi) * 0.6;
      
      const divisions = [
        { offset: 0, label: '1' },
        { offset: (Math.PI * 2) / 3, label: '3' },
        { offset: (Math.PI * 4) / 3, label: '∞' },
      ];
      
      divisions.forEach((div, i) => {
        const spread = dispersion * 0.4;
        const dx = Math.cos(divPhase + div.offset) * spread;
        const dy = Math.sin(divPhase + div.offset) * spread;
        
        const x = baseX + dx;
        const y = baseY + dy;
        const z = baseZ + Math.sin(divPhase + div.offset * 2) * spread * 0.5;
        
        const projected = project3Dto2D(x, y, z, cx, cy, scale);
        const nodeSize = 8 * projected.scale * (1 + Math.sin(time * 5 + i) * 0.2);
        
        ctx.shadowColor = activeBanachNode.color;
        ctx.shadowBlur = 15;
        ctx.beginPath();
        ctx.arc(projected.x, projected.y, nodeSize, 0, Math.PI * 2);
        ctx.fillStyle = activeBanachNode.color;
        ctx.fill();
        ctx.shadowBlur = 0;
        
        ctx.fillStyle = '#000000';
        ctx.font = 'bold 8px monospace';
        ctx.textAlign = 'center';
        ctx.textBaseline = 'middle';
        ctx.fillText(div.label, projected.x, projected.y);
        
        if (i > 0) {
          const prevOffset = divisions[i - 1].offset;
          const prevDx = Math.cos(divPhase + prevOffset) * spread;
          const prevDy = Math.sin(divPhase + prevOffset) * spread;
          const prevProj = project3Dto2D(baseX + prevDx, baseY + prevDy, baseZ + Math.sin(divPhase + prevOffset * 2) * spread * 0.5, cx, cy, scale);
          
          ctx.strokeStyle = `${activeBanachNode.color}80`;
          ctx.lineWidth = 1;
          ctx.beginPath();
          ctx.moveTo(prevProj.x, prevProj.y);
          ctx.lineTo(projected.x, projected.y);
          ctx.stroke();
        }
      });
      
      const lastDiv = divisions[divisions.length - 1];
      const lastDx = Math.cos(divPhase + lastDiv.offset) * dispersion * 0.4;
      const lastDy = Math.sin(divPhase + lastDiv.offset) * dispersion * 0.4;
      const lastProj = project3Dto2D(baseX + lastDx, baseY + lastDy, baseZ + Math.sin(divPhase + lastDiv.offset * 2) * dispersion * 0.4 * 0.5, cx, cy, scale);
      const firstDx = Math.cos(divPhase) * dispersion * 0.4;
      const firstDy = Math.sin(divPhase) * dispersion * 0.4;
      const firstProj = project3Dto2D(baseX + firstDx, baseY + firstDy, baseZ + Math.sin(divPhase) * dispersion * 0.4 * 0.5, cx, cy, scale);
      
      ctx.strokeStyle = `${activeBanachNode.color}80`;
      ctx.lineWidth = 1;
      ctx.beginPath();
      ctx.moveTo(lastProj.x, lastProj.y);
      ctx.lineTo(firstProj.x, firstProj.y);
      ctx.stroke();
      
      const centerProj = project3Dto2D(baseX, baseY, baseZ, cx, cy, scale);
      ctx.fillStyle = '#000000';
      ctx.font = 'bold 10px monospace';
      ctx.textAlign = 'center';
      ctx.fillText('0', centerProj.x, centerProj.y - 15);
    }

  }, [b10Memorias, rotation, selectedMemoria, projectedMemoria, projectionFace, time, dispersion, kr0noSync, activeBanachNode]);

  const handleMouseDown = (e: React.MouseEvent) => {
    setIsDragging(true);
    setLastMouse({ x: e.clientX, y: e.clientY });
  };

  const handleMouseMove = (e: React.MouseEvent) => {
    if (!isDragging) return;
    const dx = e.clientX - lastMouse.x;
    const dy = e.clientY - lastMouse.y;
    setRotation(r => ({
      x: r.x + dy * 0.01,
      y: r.y + dx * 0.01
    }));
    setLastMouse({ x: e.clientX, y: e.clientY });
  };

  const handleMouseUp = () => {
    setIsDragging(false);
  };

  const handleClick = (e: React.MouseEvent<HTMLCanvasElement>) => {
    if (isDragging) return;
    
    const canvas = canvasRef.current;
    if (!canvas) return;
    
    const rect = canvas.getBoundingClientRect();
    const scaleX = canvas.width / rect.width;
    const scaleY = canvas.height / rect.height;
    const clickX = (e.clientX - rect.left) * scaleX;
    const clickY = (e.clientY - rect.top) * scaleY;
    
    const cx = canvas.width / 2;
    const cy = canvas.height / 2;
    const scale = Math.min(canvas.width, canvas.height) * 0.25;

    let closestMemoria: MemoriaBlock | null = null;
    let closestDist = Infinity;

    b10Memorias.forEach(memoria => {
      const x = (memoria.coords.b10.x / 5 - 1) * 0.8;
      const y = (memoria.coords.b10.y / 5 - 1) * 0.8;
      const z = (memoria.coords.b10.z / 5 - 1) * 0.8;
      
      const projected = project3Dto2D(x, y, z, cx, cy, scale);
      const dist = Math.sqrt((clickX - projected.x) ** 2 + (clickY - projected.y) ** 2);
      const size = 4 * projected.scale;

      if (dist < size * 3 && dist < closestDist) {
        closestDist = dist;
        closestMemoria = memoria;
      }
    });

    if (closestMemoria) {
      selectMemoria(closestMemoria);
      const mem = closestMemoria as MemoriaBlock;
      const faces: Array<'front' | 'back' | 'left' | 'right' | 'top' | 'bottom'> = ['front', 'back', 'left', 'right', 'top', 'bottom'];
      const faceIdx = (mem.coords.b10.x + mem.coords.b10.y + mem.coords.b10.z) % 6;
      projectToFace(closestMemoria, faces[faceIdx]);
    }
  };

  return (
    <motion.div 
      className={`relative rounded-lg overflow-hidden bg-black/80 border border-green-500/30 ${className}`}
      initial={{ opacity: 0 }}
      animate={{ opacity: 1 }}
    >
      <div className="absolute top-2 left-2 z-10">
        <div className="text-xs text-green-400 font-mono">CUBO B10</div>
        <div className="text-[10px] text-gray-500">10³ = 1000 bloques</div>
      </div>

      <div className="absolute top-2 right-2 z-10 text-right">
        <div className="text-[10px] text-gray-500">
          {b10Memorias.length} memorias
        </div>
        {dispersion > 0 && (
          <div className={`text-[10px] font-mono ${
            kr0noSync.phase === 'CAOS' ? 'text-red-400' :
            kr0noSync.phase === 'TRANSICION' ? 'text-yellow-400' : 'text-green-400'
          }`}>
            ◈ {kr0noSync.phase} | P{kr0noSync.sacredPrime}
          </div>
        )}
        {activeBanachNode && (
          <div className="mt-1 px-2 py-1 rounded text-[9px] font-mono animate-pulse" 
               style={{ backgroundColor: `${activeBanachNode.color}30`, borderColor: activeBanachNode.color, borderWidth: 1 }}>
            ⟐ 1=3=∞=0 | L{activeBanachNode.depth}
          </div>
        )}
      </div>

      <canvas 
        ref={canvasRef}
        width={300}
        height={300}
        className="w-full h-auto cursor-grab active:cursor-grabbing"
        onMouseDown={handleMouseDown}
        onMouseMove={handleMouseMove}
        onMouseUp={handleMouseUp}
        onMouseLeave={handleMouseUp}
        onClick={handleClick}
        data-testid="cube-b10-canvas"
      />

      <AnimatePresence>
        {projectedMemoria && projectionFace && (
          <motion.div
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            className="absolute bottom-2 left-2 right-2 bg-purple-900/50 border border-purple-500/50 rounded p-2"
          >
            <div className="text-[10px] text-purple-300 font-mono">
              Proyección: {projectionFace.toUpperCase()}
            </div>
            <div className="text-[9px] text-gray-400 truncate">
              {projectedMemoria.name}
            </div>
          </motion.div>
        )}
      </AnimatePresence>
    </motion.div>
  );
}
