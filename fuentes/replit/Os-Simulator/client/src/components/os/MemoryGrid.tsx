import { useState, useEffect, useRef, useCallback } from 'react';
import { motion, AnimatePresence } from 'framer-motion';

interface MemoryCell {
  id: number;
  text: string;
  state: number;
  state_name: string;
  keywords: string[];
  weight: number;
  connections: number[];
  created_at: number;
}

interface Connection {
  from: number;
  to: number;
}

interface MemoryGridData {
  cells: MemoryCell[];
  connections: Connection[];
  dimension: number;
  hitos: { id: number; dimension: number; timestamp: number; trigger_text: string }[];
  saturation: number;
  total: number;
}

interface MemoryGridProps {
  onNewMemory?: (memory: MemoryCell) => void;
  isThinking?: boolean;
  activeMemoryIds?: number[];
}

type ViewMode = 'topology' | 'grid' | 'sphere';

export function MemoryGrid({ onNewMemory, isThinking = false, activeMemoryIds = [] }: MemoryGridProps) {
  const [gridData, setGridData] = useState<MemoryGridData | null>(null);
  const [selectedCell, setSelectedCell] = useState<MemoryCell | null>(null);
  const [highlightedConnections, setHighlightedConnections] = useState<number[]>([]);
  const [viewMode, setViewMode] = useState<ViewMode>('topology');
  const [thinkingPhase, setThinkingPhase] = useState(0);
  const containerRef = useRef<HTMLDivElement>(null);
  
  const fetchMemories = useCallback(async () => {
    try {
      const res = await fetch('/api/memories');
      if (res.ok) {
        const data = await res.json();
        if (data.success) {
          setGridData(data);
        }
      }
    } catch (e) {
      console.error('Error fetching memories:', e);
    }
  }, []);
  
  useEffect(() => {
    fetchMemories();
    const interval = setInterval(fetchMemories, 2000);
    return () => clearInterval(interval);
  }, [fetchMemories]);

  useEffect(() => {
    if (isThinking) {
      const interval = setInterval(() => {
        setThinkingPhase(p => (p + 1) % 4);
      }, 300);
      return () => clearInterval(interval);
    }
  }, [isThinking]);
  
  const getStateColor = (state: number): { bg: string; border: string; glow: string; text: string } => {
    switch (state) {
      case -1: return { 
        bg: 'bg-white/90', 
        border: 'border-white/70', 
        glow: 'rgba(255,255,255,0.6)',
        text: 'text-black'
      };
      case 1: return { 
        bg: 'bg-red-500/80', 
        border: 'border-red-400/70', 
        glow: 'rgba(239,68,68,0.6)',
        text: 'text-white'
      };
      case 0: 
      default: return { 
        bg: 'bg-zinc-800/60', 
        border: 'border-zinc-600/50', 
        glow: 'rgba(100,100,100,0.3)',
        text: 'text-zinc-400'
      };
    }
  };
  
  const getStateSymbol = (state: number): string => {
    switch (state) {
      case -1: return '◈';
      case 1: return '↗';
      default: return 'Ø';
    }
  };

  const handleCellClick = (cell: MemoryCell) => {
    setSelectedCell(cell);
    setHighlightedConnections(cell.connections);
  };

  const renderGenesisSphere = () => {
    const pulseIntensity = isThinking ? 1 : 0.3;
    const sphereSize = 120;
    
    return (
      <motion.div
        className="relative flex items-center justify-center"
        style={{ width: sphereSize, height: sphereSize }}
      >
        <motion.div
          className="absolute inset-0 rounded-full"
          style={{
            background: 'radial-gradient(circle at 30% 30%, rgba(139,92,246,0.8) 0%, rgba(59,130,246,0.4) 50%, rgba(6,182,212,0.2) 100%)',
            boxShadow: `0 0 ${20 + pulseIntensity * 40}px rgba(139,92,246,${0.3 + pulseIntensity * 0.5}),
                        inset 0 0 30px rgba(255,255,255,0.1)`
          }}
          animate={{
            scale: isThinking ? [1, 1.08, 1] : [1, 1.02, 1],
            opacity: isThinking ? [0.9, 1, 0.9] : 1
          }}
          transition={{
            duration: isThinking ? 0.6 : 2,
            repeat: Infinity,
            ease: 'easeInOut'
          }}
        />
        
        <motion.div
          className="absolute rounded-full border-2 border-cyan-400/30"
          style={{ width: sphereSize + 20, height: sphereSize + 20 }}
          animate={{ rotate: 360 }}
          transition={{ duration: 20, repeat: Infinity, ease: 'linear' }}
        >
          {[0, 60, 120, 180, 240, 300].map(angle => (
            <motion.div
              key={angle}
              className="absolute w-2 h-2 rounded-full bg-cyan-400"
              style={{
                top: '50%',
                left: '50%',
                transform: `rotate(${angle}deg) translateX(${sphereSize/2 + 10}px) translateY(-50%)`
              }}
              animate={{ opacity: [0.3, 1, 0.3] }}
              transition={{ duration: 2, delay: angle / 360, repeat: Infinity }}
            />
          ))}
        </motion.div>

        <motion.div
          className="absolute rounded-full border border-purple-400/20"
          style={{ width: sphereSize + 40, height: sphereSize + 40 }}
          animate={{ rotate: -360 }}
          transition={{ duration: 30, repeat: Infinity, ease: 'linear' }}
        />
        
        <div className="relative z-10 text-center">
          <motion.div 
            className="text-3xl"
            animate={{ 
              textShadow: isThinking 
                ? ['0 0 10px #fff', '0 0 30px #a855f7', '0 0 10px #fff']
                : '0 0 10px rgba(255,255,255,0.5)'
            }}
            transition={{ duration: 0.5, repeat: isThinking ? Infinity : 0 }}
          >
            Æ
          </motion.div>
          <div className="text-[10px] text-cyan-300/80 font-mono mt-1">GENESIS</div>
          {isThinking && (
            <motion.div 
              className="text-[8px] text-purple-300 font-mono"
              animate={{ opacity: [0.5, 1, 0.5] }}
              transition={{ duration: 0.5, repeat: Infinity }}
            >
              PENSANDO...
            </motion.div>
          )}
        </div>
      </motion.div>
    );
  };

  const renderThinkingRays = () => {
    if (!isThinking || !gridData || gridData.cells.length === 0) return null;
    
    const targetCells = activeMemoryIds.length > 0 
      ? gridData.cells.filter(c => activeMemoryIds.includes(c.id))
      : gridData.cells.slice(0, Math.min(5, gridData.cells.length));
    
    const centerX = 150;
    const centerY = 80;
    
    return (
      <svg className="absolute inset-0 pointer-events-none z-20" style={{ overflow: 'visible' }}>
        <defs>
          <linearGradient id="rayGradient" x1="0%" y1="0%" x2="100%" y2="0%">
            <stop offset="0%" stopColor="rgba(139,92,246,0.8)" />
            <stop offset="50%" stopColor="rgba(34,211,238,0.6)" />
            <stop offset="100%" stopColor="rgba(139,92,246,0.2)" />
          </linearGradient>
          <filter id="rayGlow">
            <feGaussianBlur stdDeviation="2" result="blur" />
            <feMerge>
              <feMergeNode in="blur" />
              <feMergeNode in="SourceGraphic" />
            </feMerge>
          </filter>
        </defs>
        
        {targetCells.map((cell, idx) => {
          const gridCols = Math.ceil(Math.sqrt(gridData.cells.length));
          const cellIdx = gridData.cells.findIndex(c => c.id === cell.id);
          const col = cellIdx % gridCols;
          const row = Math.floor(cellIdx / gridCols);
          const targetX = 320 + col * 50 + 20;
          const targetY = 60 + row * 50 + 20;
          
          const isActive = (thinkingPhase + idx) % targetCells.length === 0;
          
          return (
            <motion.g key={cell.id}>
              <motion.line
                x1={centerX}
                y1={centerY}
                x2={targetX}
                y2={targetY}
                stroke="url(#rayGradient)"
                strokeWidth={isActive ? 3 : 1}
                filter="url(#rayGlow)"
                initial={{ pathLength: 0, opacity: 0 }}
                animate={{ 
                  pathLength: 1, 
                  opacity: isActive ? 1 : 0.3,
                  strokeWidth: isActive ? 3 : 1
                }}
                transition={{ 
                  duration: 0.3,
                  ease: 'easeOut'
                }}
              />
              {isActive && (
                <motion.circle
                  cx={targetX}
                  cy={targetY}
                  r={8}
                  fill="none"
                  stroke="rgba(34,211,238,0.8)"
                  strokeWidth={2}
                  initial={{ scale: 0.5, opacity: 0 }}
                  animate={{ scale: [1, 1.5, 1], opacity: [1, 0.5, 1] }}
                  transition={{ duration: 0.5, repeat: Infinity }}
                />
              )}
            </motion.g>
          );
        })}
      </svg>
    );
  };

  const renderMemoryShelf = () => {
    if (!gridData) return null;
    
    const cols = Math.ceil(Math.sqrt(gridData.cells.length + 4));
    
    return (
      <div className="relative">
        <div className="absolute -top-6 left-0 text-[10px] font-mono text-cyan-400/60 flex items-center gap-2">
          <span className="text-lg">📚</span>
          <span>BASE-10 ESTANTERÍA</span>
        </div>
        
        <div 
          className="grid gap-1 p-3 bg-black/30 rounded-lg border border-cyan-500/20"
          style={{ 
            gridTemplateColumns: `repeat(${cols}, minmax(40px, 1fr))`,
            perspective: '500px'
          }}
        >
          <AnimatePresence mode="popLayout">
            {gridData.cells.map((cell, index) => {
              const colors = getStateColor(cell.state);
              const isSelected = selectedCell?.id === cell.id;
              const isConnected = highlightedConnections.includes(cell.id);
              const isBeingAccessed = activeMemoryIds.includes(cell.id) && isThinking;
              const size = 36 + cell.weight * 8;
              
              return (
                <motion.div
                  key={cell.id}
                  layout
                  initial={{ scale: 0, rotateY: -90 }}
                  animate={{ 
                    scale: 1, 
                    rotateY: 0,
                    boxShadow: isBeingAccessed 
                      ? `0 0 20px ${colors.glow}, 0 0 40px rgba(139,92,246,0.5)` 
                      : `0 0 ${4 + cell.weight * 8}px ${colors.glow}`,
                    z: isBeingAccessed ? 20 : 0
                  }}
                  exit={{ scale: 0, rotateY: 90 }}
                  transition={{ 
                    type: 'spring', 
                    stiffness: 300, 
                    damping: 25,
                    delay: index * 0.02 
                  }}
                  onClick={() => handleCellClick(cell)}
                  className={`
                    relative cursor-pointer
                    flex items-center justify-center
                    border rounded
                    ${colors.bg} ${colors.border}
                    ${isSelected ? 'ring-2 ring-cyan-400 z-20' : ''}
                    ${isConnected ? 'ring-1 ring-cyan-400/50' : ''}
                    ${isBeingAccessed ? 'ring-2 ring-purple-400 animate-pulse' : ''}
                    hover:scale-110 hover:z-30
                    transition-transform
                  `}
                  style={{ 
                    width: size, 
                    height: size,
                    transformStyle: 'preserve-3d'
                  }}
                  title={cell.text}
                  data-testid={`memory-cell-${cell.id}`}
                >
                  <div 
                    className="absolute inset-0 rounded opacity-30"
                    style={{
                      background: 'linear-gradient(135deg, rgba(255,255,255,0.2) 0%, transparent 50%)',
                      transform: 'translateZ(2px)'
                    }}
                  />
                  
                  <span className={`font-bold ${colors.text} text-sm relative z-10`}>
                    {getStateSymbol(cell.state)}
                  </span>
                  
                  {cell.weight > 0.7 && (
                    <motion.div
                      className="absolute -top-1 -right-1 w-2 h-2 rounded-full bg-yellow-400"
                      animate={{ scale: [1, 1.3, 1], opacity: [1, 0.7, 1] }}
                      transition={{ duration: 1.5, repeat: Infinity }}
                    />
                  )}
                </motion.div>
              );
            })}
          </AnimatePresence>
          
          {gridData.cells.length === 0 && (
            <div className="col-span-full text-center py-8 text-zinc-600 font-mono text-sm">
              <div className="text-2xl mb-2">Ø</div>
              <div>Estantería vacía</div>
            </div>
          )}
        </div>
      </div>
    );
  };

  const renderTopologyView = () => {
    return (
      <div className="relative flex items-start gap-4 p-4 h-full">
        <div className="flex flex-col items-center gap-2 pt-4">
          <div className="text-[9px] font-mono text-purple-400/80 mb-2">BASE-3</div>
          {renderGenesisSphere()}
          <div className="text-[8px] font-mono text-zinc-500 mt-2 text-center max-w-[100px]">
            Bibliotecario Cuántico
          </div>
        </div>
        
        <div className="flex-1 relative pt-8">
          {renderThinkingRays()}
          {renderMemoryShelf()}
        </div>
      </div>
    );
  };
  
  if (!gridData) {
    return (
      <div className="h-full flex items-center justify-center text-cyan-400/50 font-mono text-sm">
        <motion.div
          animate={{ opacity: [0.5, 1, 0.5] }}
          transition={{ duration: 1.5, repeat: Infinity }}
        >
          Cargando Biblioteca Topológica...
        </motion.div>
      </div>
    );
  }
  
  return (
    <div className="h-full flex flex-col bg-gradient-to-br from-black/60 via-purple-900/10 to-black/60 overflow-hidden">
      <div className="flex justify-between items-center px-3 py-2 border-b border-cyan-500/20 bg-black/40">
        <div className="flex items-center gap-3">
          <span className="text-cyan-400 font-mono text-xs">
            BIBLIOTECA TOPOLÓGICA
          </span>
          <span className="text-purple-400/70 font-mono text-[10px]">
            DIM-{gridData.dimension}
          </span>
          <span className="text-zinc-500 font-mono text-[10px]">
            {gridData.total} cristales
          </span>
        </div>
        
        <div className="flex items-center gap-3">
          <div className="flex items-center gap-2 text-[10px]">
            <div className="flex items-center gap-1">
              <div className="w-2 h-2 rounded-full bg-white border border-white/50" />
              <span className="text-zinc-500">ORDEN</span>
            </div>
            <div className="flex items-center gap-1">
              <div className="w-2 h-2 rounded-full bg-red-500" />
              <span className="text-zinc-500">VECTOR</span>
            </div>
            <div className="flex items-center gap-1">
              <div className="w-2 h-2 rounded bg-zinc-700" />
              <span className="text-zinc-500">CAOS</span>
            </div>
          </div>
          
          <div className="flex gap-1 ml-2">
            {(['topology', 'grid', 'sphere'] as ViewMode[]).map(mode => (
              <button
                key={mode}
                onClick={() => setViewMode(mode)}
                className={`px-2 py-0.5 text-[10px] font-mono rounded transition-all ${
                  viewMode === mode 
                    ? 'bg-cyan-500/30 text-cyan-300' 
                    : 'text-zinc-500 hover:text-cyan-400'
                }`}
                data-testid={`view-mode-${mode}`}
              >
                {mode === 'topology' ? '3D' : mode === 'grid' ? '2D' : '◐'}
              </button>
            ))}
          </div>
        </div>
        
        <div className="text-orange-400/80 font-mono text-xs">
          SAT: {(gridData.saturation * 100).toFixed(0)}%
        </div>
      </div>
      
      <div 
        ref={containerRef}
        className="flex-1 relative overflow-auto"
        style={{ minHeight: '200px' }}
      >
        {viewMode === 'topology' && renderTopologyView()}
        {viewMode === 'grid' && (
          <div className="p-4">
            {renderMemoryShelf()}
          </div>
        )}
        {viewMode === 'sphere' && (
          <div className="flex items-center justify-center h-full">
            {renderGenesisSphere()}
          </div>
        )}
      </div>
      
      <AnimatePresence>
        {selectedCell && (
          <motion.div
            initial={{ height: 0, opacity: 0 }}
            animate={{ height: 'auto', opacity: 1 }}
            exit={{ height: 0, opacity: 0 }}
            className="border-t border-cyan-500/20 bg-black/60 overflow-hidden"
          >
            <div className="p-3">
              <div className="flex justify-between items-start mb-2">
                <div className="flex items-center gap-2">
                  <span className={`text-lg ${getStateColor(selectedCell.state).text === 'text-black' ? 'text-white' : getStateColor(selectedCell.state).text}`}>
                    {getStateSymbol(selectedCell.state)}
                  </span>
                  <span className="text-cyan-400 font-mono text-xs">
                    {selectedCell.state_name}
                  </span>
                  <span className="text-zinc-600 font-mono text-xs">
                    CRISTAL:{selectedCell.id}
                  </span>
                </div>
                <button
                  onClick={() => { setSelectedCell(null); setHighlightedConnections([]); }}
                  className="text-zinc-500 hover:text-white transition-colors text-xl"
                  data-testid="close-cell-detail"
                >
                  ×
                </button>
              </div>
              
              <p className="text-zinc-300 text-sm mb-2 line-clamp-2">
                {selectedCell.text}
              </p>
              
              <div className="flex flex-wrap gap-1 mb-2">
                {selectedCell.keywords.map((kw, i) => (
                  <span 
                    key={i}
                    className="px-1.5 py-0.5 bg-purple-500/20 text-purple-300 text-[10px] rounded font-mono"
                  >
                    {kw}
                  </span>
                ))}
              </div>
              
              <div className="flex justify-between text-[10px] font-mono text-zinc-600">
                <span>Peso Cuántico: {(selectedCell.weight * 100).toFixed(0)}%</span>
                <span>Enlaces: {selectedCell.connections.length}</span>
              </div>
            </div>
          </motion.div>
        )}
      </AnimatePresence>
      
      {gridData.hitos.length > 0 && (
        <div className="border-t border-purple-500/20 bg-purple-900/10 px-3 py-1">
          <div className="flex items-center gap-2 text-[10px] font-mono">
            <span className="text-purple-400">SALTOS DIMENSIONALES:</span>
            {gridData.hitos.slice(-3).map(hito => (
              <motion.span 
                key={hito.id} 
                className="text-purple-300/70 px-1 bg-purple-500/10 rounded"
                whileHover={{ scale: 1.1 }}
              >
                D{hito.dimension}
              </motion.span>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}
