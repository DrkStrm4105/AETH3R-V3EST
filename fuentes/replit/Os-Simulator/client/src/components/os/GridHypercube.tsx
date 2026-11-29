import { useState, useEffect, useRef, useMemo } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { useEntropyTheme } from '@/contexts/EntropyThemeContext';
import { useBiblioteca, MemoriaBlock } from './BibliotecaMultidimensional';

interface GridHypercubeProps {
  className?: string;
  gridSize?: number;
}

export function GridHypercube({ className = '', gridSize = 8 }: GridHypercubeProps) {
  const { theme } = useEntropyTheme();
  const { memorias, selectedMemoria, projectedMemoria, projectionFace, selectMemoria, projectToFace } = useBiblioteca();
  const canvasRef = useRef<HTMLCanvasElement>(null);
  const [time, setTime] = useState(0);
  const [hoveredCell, setHoveredCell] = useState<{ col: number; row: number } | null>(null);

  const entropy = theme.entropy / 100;

  const gridMemorias = useMemo(() => {
    const grid: (MemoriaBlock | null)[][] = Array(gridSize).fill(null).map(() => Array(gridSize).fill(null));
    memorias.forEach(m => {
      const col = m.coords.grid.col % gridSize;
      const row = m.coords.grid.row % gridSize;
      if (!grid[row][col]) {
        grid[row][col] = m;
      }
    });
    return grid;
  }, [memorias, gridSize]);

  useEffect(() => {
    const interval = setInterval(() => {
      setTime(t => t + 0.02);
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
    const cellW = width / gridSize;
    const cellH = height / gridSize;

    ctx.clearRect(0, 0, width, height);

    ctx.strokeStyle = 'rgba(0, 255, 157, 0.1)';
    ctx.lineWidth = 0.5;
    for (let i = 0; i <= gridSize; i++) {
      ctx.beginPath();
      ctx.moveTo(i * cellW, 0);
      ctx.lineTo(i * cellW, height);
      ctx.stroke();
      ctx.beginPath();
      ctx.moveTo(0, i * cellH);
      ctx.lineTo(width, i * cellH);
      ctx.stroke();
    }

    const typeColors: Record<MemoriaBlock['type'], string> = {
      documento: '#00ff9d',
      proceso: '#ff6b6b',
      memoria: '#4ecdc4',
      cache: '#ffe66d',
      axioma: '#bf5fff',
    };

    gridMemorias.forEach((row, rowIdx) => {
      row.forEach((memoria, colIdx) => {
        if (!memoria) return;

        const cx = colIdx * cellW + cellW / 2;
        const cy = rowIdx * cellH + cellH / 2;
        const baseSize = Math.min(cellW, cellH) * 0.3;
        
        const pulse = Math.sin(time * 2 + memoria.entropy * 10) * 0.2 + 1;
        const size = baseSize * pulse;

        const isSelected = selectedMemoria?.id === memoria.id;
        const isProjected = projectedMemoria?.id === memoria.id;
        const isHovered = hoveredCell?.col === colIdx && hoveredCell?.row === rowIdx;

        ctx.save();
        ctx.translate(cx, cy);

        if (memoria.base === 11) {
          ctx.rotate(time * 0.5);
        }

        const color = typeColors[memoria.type];
        const alpha = 0.3 + memoria.entropy * 0.5;

        if (isProjected) {
          ctx.shadowColor = '#bf5fff';
          ctx.shadowBlur = 20;
        } else if (isSelected) {
          ctx.shadowColor = color;
          ctx.shadowBlur = 15;
        }

        if (memoria.base === 11) {
          ctx.beginPath();
          for (let i = 0; i < 6; i++) {
            const angle = (i / 6) * Math.PI * 2 - Math.PI / 2;
            const x = Math.cos(angle) * size;
            const y = Math.sin(angle) * size;
            if (i === 0) ctx.moveTo(x, y);
            else ctx.lineTo(x, y);
          }
          ctx.closePath();
        } else {
          ctx.beginPath();
          ctx.rect(-size / 2, -size / 2, size, size);
        }

        ctx.fillStyle = `${color}${Math.floor(alpha * 255).toString(16).padStart(2, '0')}`;
        ctx.fill();
        ctx.strokeStyle = isHovered || isSelected ? '#ffffff' : color;
        ctx.lineWidth = isSelected ? 2 : 1;
        ctx.stroke();

        if (isProjected && projectionFace) {
          ctx.strokeStyle = '#bf5fff';
          ctx.lineWidth = 2;
          ctx.setLineDash([3, 3]);
          ctx.beginPath();
          ctx.arc(0, 0, size * 1.5, 0, Math.PI * 2);
          ctx.stroke();
          ctx.setLineDash([]);
        }

        ctx.restore();

        memoria.linkedIds.forEach(linkedId => {
          const linkedMem = memorias.find(m => m.id === linkedId);
          if (linkedMem) {
            const lCol = linkedMem.coords.grid.col % gridSize;
            const lRow = linkedMem.coords.grid.row % gridSize;
            const lx = lCol * cellW + cellW / 2;
            const ly = lRow * cellH + cellH / 2;
            
            ctx.beginPath();
            ctx.moveTo(cx, cy);
            ctx.lineTo(lx, ly);
            ctx.strokeStyle = `rgba(0, 255, 157, ${0.1 + entropy * 0.2})`;
            ctx.lineWidth = 0.5;
            ctx.stroke();
          }
        });
      });
    });

  }, [gridMemorias, time, entropy, selectedMemoria, projectedMemoria, projectionFace, hoveredCell, memorias, gridSize]);

  const handleCanvasClick = (e: React.MouseEvent<HTMLCanvasElement>) => {
    const canvas = canvasRef.current;
    if (!canvas) return;
    
    const rect = canvas.getBoundingClientRect();
    const scaleX = canvas.width / rect.width;
    const scaleY = canvas.height / rect.height;
    const x = (e.clientX - rect.left) * scaleX;
    const y = (e.clientY - rect.top) * scaleY;
    
    const cellW = canvas.width / gridSize;
    const cellH = canvas.height / gridSize;
    const col = Math.floor(x / cellW);
    const row = Math.floor(y / cellH);
    
    const memoria = gridMemorias[row]?.[col];
    if (memoria) {
      selectMemoria(memoria);
      const faces: Array<'front' | 'back' | 'left' | 'right' | 'top' | 'bottom'> = ['front', 'back', 'left', 'right', 'top', 'bottom'];
      const face = faces[Math.floor((col + row) % faces.length)];
      projectToFace(memoria, face);
    }
  };

  const handleMouseMove = (e: React.MouseEvent<HTMLCanvasElement>) => {
    const canvas = canvasRef.current;
    if (!canvas) return;
    
    const rect = canvas.getBoundingClientRect();
    const scaleX = canvas.width / rect.width;
    const scaleY = canvas.height / rect.height;
    const x = (e.clientX - rect.left) * scaleX;
    const y = (e.clientY - rect.top) * scaleY;
    
    const cellW = canvas.width / gridSize;
    const cellH = canvas.height / gridSize;
    const col = Math.floor(x / cellW);
    const row = Math.floor(y / cellH);
    
    setHoveredCell({ col, row });
  };

  return (
    <motion.div 
      className={`relative rounded-lg overflow-hidden bg-black/80 border border-cyan-500/30 ${className}`}
      initial={{ opacity: 0 }}
      animate={{ opacity: 1 }}
    >
      <div className="absolute top-2 left-2 z-10">
        <div className="text-xs text-cyan-400 font-mono">GRID-HYPERCUBO 2D</div>
        <div className="text-[10px] text-gray-500">Proyección B10/B11 → 2D</div>
      </div>

      <div className="absolute top-2 right-2 z-10 flex gap-1">
        <span className="px-1 py-0.5 text-[9px] bg-green-500/20 text-green-400 rounded">■ B10</span>
        <span className="px-1 py-0.5 text-[9px] bg-purple-500/20 text-purple-400 rounded">⬡ B11</span>
      </div>

      <canvas 
        ref={canvasRef}
        width={320}
        height={320}
        className="w-full h-auto cursor-pointer mt-8"
        onClick={handleCanvasClick}
        onMouseMove={handleMouseMove}
        onMouseLeave={() => setHoveredCell(null)}
        data-testid="grid-hypercube-canvas"
      />

      <AnimatePresence>
        {selectedMemoria && (
          <motion.div
            initial={{ opacity: 0, y: 5 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, y: 5 }}
            className="absolute bottom-2 left-2 right-2 bg-black/90 border border-cyan-500/30 rounded p-2"
          >
            <div className="text-[10px] text-cyan-400 font-mono truncate">{selectedMemoria.name}</div>
            <div className="text-[9px] text-gray-500">
              Grid[{selectedMemoria.coords.grid.col},{selectedMemoria.coords.grid.row}] | L{selectedMemoria.layer}
            </div>
          </motion.div>
        )}
      </AnimatePresence>
    </motion.div>
  );
}
