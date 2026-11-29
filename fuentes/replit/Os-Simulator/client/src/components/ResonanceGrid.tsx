import { useState, useEffect, useCallback, useMemo } from 'react';
import { motion, AnimatePresence } from 'framer-motion';

interface GridCell {
  r: number;
  e: number;
  karma: number;
  symbol: string;
  active: boolean;
}

type LayerType = 'resonance' | 'entropy' | 'karma' | 'symbols';

const GRID_SIZE = 40;
const PHI = 1.618033988749895;
const TAU = Math.PI * 2;

function generateSacredPattern(x: number, y: number, time: number): GridCell {
  const cx = GRID_SIZE / 2;
  const cy = GRID_SIZE / 2;
  const dx = x - cx;
  const dy = y - cy;
  const dist = Math.sqrt(dx * dx + dy * dy);
  const angle = Math.atan2(dy, dx);
  
  const flowerWave = Math.sin(dist / PHI + time) * Math.cos(angle * 6 + time * 0.5);
  const metatronPulse = Math.sin(dist * PHI * 0.1 + time * 0.7) * 0.5 + 0.5;
  const vesicaField = Math.cos(angle * 2 + dist * 0.1 - time * 0.3);
  
  const r = (flowerWave + 1) / 2;
  const e = Math.abs(Math.sin(dist * 0.15 + time * 0.2));
  const karma = (metatronPulse + vesicaField + 1) / 3;
  
  const symbolIndex = Math.floor((r * 7 + e * 5 + karma * 3) % 7);
  const symbols = ['·', ':', '∴', '◊', '○', '◈', '✧'];
  
  return {
    r: Math.max(0, Math.min(1, r)),
    e: Math.max(0, Math.min(1, e)),
    karma: Math.max(0, Math.min(1, karma)),
    symbol: symbols[symbolIndex],
    active: dist < 15 + Math.sin(time) * 5
  };
}

function getLayerColor(cell: GridCell, layer: LayerType): string {
  switch (layer) {
    case 'resonance':
      const rHue = 280 - cell.r * 60;
      return `hsla(${rHue}, 80%, ${40 + cell.r * 30}%, ${0.3 + cell.r * 0.7})`;
    case 'entropy':
      return `hsla(${120 - cell.e * 120}, 70%, ${30 + cell.e * 40}%, ${0.2 + cell.e * 0.6})`;
    case 'karma':
      const kHue = cell.karma > 0.5 ? 45 : 200;
      return `hsla(${kHue}, 75%, ${35 + cell.karma * 35}%, ${0.3 + cell.karma * 0.5})`;
    case 'symbols':
      return cell.active ? 'rgba(0, 255, 128, 0.8)' : 'rgba(100, 100, 100, 0.3)';
    default:
      return 'transparent';
  }
}

export default function ResonanceGrid() {
  const [time, setTime] = useState(0);
  const [activeLayer, setActiveLayer] = useState<LayerType>('resonance');
  const [isPaused, setIsPaused] = useState(false);

  useEffect(() => {
    if (isPaused) return;
    const interval = setInterval(() => {
      setTime(t => t + 0.05);
    }, 50);
    return () => clearInterval(interval);
  }, [isPaused]);

  const { grid, stats } = useMemo(() => {
    const cells: GridCell[][] = [];
    let totalR = 0, totalE = 0, totalK = 0, active = 0;
    
    for (let y = 0; y < GRID_SIZE; y++) {
      const row: GridCell[] = [];
      for (let x = 0; x < GRID_SIZE; x++) {
        const cell = generateSacredPattern(x, y, time);
        row.push(cell);
        totalR += cell.r;
        totalE += cell.e;
        totalK += cell.karma;
        if (cell.active) active++;
      }
      cells.push(row);
    }
    
    const count = GRID_SIZE * GRID_SIZE;
    return {
      grid: cells,
      stats: {
        avgResonance: totalR / count,
        avgEntropy: totalE / count,
        totalKarma: totalK,
        activeNodes: active
      }
    };
  }, [time]);

  const layers: { id: LayerType; label: string; color: string }[] = [
    { id: 'resonance', label: 'R', color: '#a855f7' },
    { id: 'entropy', label: 'E', color: '#22c55e' },
    { id: 'karma', label: 'K', color: '#eab308' },
    { id: 'symbols', label: '∴', color: '#06b6d4' }
  ];

  return (
    <div className="bg-black/90 border border-purple-500/30 rounded-lg p-4" data-testid="resonance-grid-container">
      <div className="flex items-center justify-between mb-4">
        <h2 className="text-purple-400 font-mono text-sm flex items-center gap-2">
          <span className="animate-pulse">◈</span>
          REJILLA RESONANTE v6.0
          <span className="text-xs text-purple-500/60">[{GRID_SIZE}x{GRID_SIZE}]</span>
        </h2>
        
        <div className="flex gap-2">
          {layers.map(layer => (
            <button
              key={layer.id}
              onClick={() => setActiveLayer(layer.id)}
              className={`px-2 py-1 text-xs font-mono rounded transition-all ${
                activeLayer === layer.id 
                  ? 'bg-purple-600 text-white' 
                  : 'bg-gray-800 text-gray-400 hover:bg-gray-700'
              }`}
              style={{ borderColor: layer.color, borderWidth: activeLayer === layer.id ? 2 : 0 }}
              data-testid={`layer-btn-${layer.id}`}
            >
              {layer.label}
            </button>
          ))}
          <button
            onClick={() => setIsPaused(!isPaused)}
            className={`px-2 py-1 text-xs font-mono rounded ${
              isPaused ? 'bg-green-600' : 'bg-red-600/50'
            }`}
            data-testid="pause-btn"
          >
            {isPaused ? '▶' : '❚❚'}
          </button>
        </div>
      </div>

      <div 
        className="grid gap-0 mx-auto overflow-hidden rounded"
        style={{ 
          gridTemplateColumns: `repeat(${GRID_SIZE}, 1fr)`,
          width: '100%',
          maxWidth: '400px',
          aspectRatio: '1'
        }}
        data-testid="grid-display"
      >
        {grid.map((row, y) =>
          row.map((cell, x) => (
            <motion.div
              key={`${x}-${y}`}
              className="aspect-square flex items-center justify-center text-[6px]"
              style={{
                backgroundColor: getLayerColor(cell, activeLayer),
              }}
              animate={{
                opacity: cell.active ? 1 : 0.5,
                scale: cell.active && activeLayer === 'symbols' ? [1, 1.2, 1] : 1
              }}
              transition={{ duration: 0.3 }}
            >
              {activeLayer === 'symbols' && cell.active && (
                <span className="text-white/90">{cell.symbol}</span>
              )}
            </motion.div>
          ))
        )}
      </div>

      <div className="mt-4 grid grid-cols-4 gap-2 text-xs font-mono">
        <div className="bg-purple-900/30 p-2 rounded text-center" data-testid="stat-resonance">
          <div className="text-purple-400">R̄</div>
          <div className="text-white">{stats.avgResonance.toFixed(3)}</div>
        </div>
        <div className="bg-green-900/30 p-2 rounded text-center" data-testid="stat-entropy">
          <div className="text-green-400">Ē</div>
          <div className="text-white">{stats.avgEntropy.toFixed(3)}</div>
        </div>
        <div className="bg-yellow-900/30 p-2 rounded text-center" data-testid="stat-karma">
          <div className="text-yellow-400">Σκ</div>
          <div className="text-white">{stats.totalKarma.toFixed(1)}</div>
        </div>
        <div className="bg-cyan-900/30 p-2 rounded text-center" data-testid="stat-active">
          <div className="text-cyan-400">◈</div>
          <div className="text-white">{stats.activeNodes}</div>
        </div>
      </div>

      <div className="mt-3 text-center text-[10px] text-purple-500/50 font-mono">
        T={time.toFixed(2)}s | φ={PHI.toFixed(3)} | τ={TAU.toFixed(3)}
      </div>
    </div>
  );
}
