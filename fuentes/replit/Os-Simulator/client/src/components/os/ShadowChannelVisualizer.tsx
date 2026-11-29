import { useState, useEffect, useMemo } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { Eye, EyeOff, Zap, Ghost, Lock } from 'lucide-react';

interface ShadowProcess {
  id: string;
  name: string;
  coherence: number;
  entryTime: number;
  sovereignty: number;
}

interface ShadowChannelVisualizerProps {
  processes?: ShadowProcess[];
  coherenceThreshold?: number;
  className?: string;
}

const BASE_11_SYMBOLS = ['∅', '⊙', '⊕', '⊗', '◉', '◎', '●', '○', '◐', '◑', '◒'];

function toBase11(num: number): string {
  if (num === 0) return BASE_11_SYMBOLS[0];
  let result = '';
  let n = Math.abs(Math.floor(num));
  while (n > 0) {
    result = BASE_11_SYMBOLS[n % 11] + result;
    n = Math.floor(n / 11);
  }
  return result;
}

export function ShadowChannelVisualizer({
  processes = [],
  coherenceThreshold = 11,
  className = ''
}: ShadowChannelVisualizerProps) {
  const [time, setTime] = useState(0);
  const [revealMode, setRevealMode] = useState(false);
  const [hoveredId, setHoveredId] = useState<string | null>(null);

  useEffect(() => {
    const interval = setInterval(() => {
      setTime(t => t + 0.05);
    }, 50);
    return () => clearInterval(interval);
  }, []);

  const [mockProcesses, setMockProcesses] = useState<ShadowProcess[]>([]);
  
  useEffect(() => {
    if (processes.length === 0) {
      const mock: ShadowProcess[] = [
        { id: 'shadow-1', name: 'SOVEREIGN_CORE', coherence: 13, entryTime: Date.now() - 60000, sovereignty: 0.95 },
        { id: 'shadow-2', name: 'NULL_WATCHER', coherence: 11, entryTime: Date.now() - 30000, sovereignty: 0.88 },
        { id: 'shadow-3', name: 'GHOST_PROTOCOL', coherence: 17, entryTime: Date.now() - 90000, sovereignty: 0.99 },
      ];
      setMockProcesses(mock);
    }
  }, [processes.length]);

  const activeProcesses = processes.length > 0 ? processes : mockProcesses;
  
  const shadowProcesses = useMemo(() => {
    return activeProcesses.filter(p => p.coherence >= coherenceThreshold);
  }, [activeProcesses, coherenceThreshold]);

  const getOpacity = (process: ShadowProcess) => {
    if (revealMode || hoveredId === process.id) return 0.9;
    const baseOpacity = 0.15 + Math.sin(time + process.coherence) * 0.1;
    return baseOpacity;
  };

  const getGlitchOffset = () => {
    if (Math.random() > 0.95) {
      return {
        x: (Math.random() - 0.5) * 4,
        y: (Math.random() - 0.5) * 2
      };
    }
    return { x: 0, y: 0 };
  };

  return (
    <motion.div 
      className={`relative p-4 rounded-lg border border-purple-900/30 bg-black/90 backdrop-blur-md ${className}`}
      initial={{ opacity: 0 }}
      animate={{ opacity: 1 }}
      data-testid="shadow-channel-visualizer"
    >
      <div className="flex items-center justify-between mb-4">
        <div className="flex items-center gap-2">
          <Ghost className="w-4 h-4 text-purple-400" />
          <h3 className="text-sm font-mono text-purple-300">SHADOW_CHANNEL [B11]</h3>
        </div>
        
        <button
          onClick={() => setRevealMode(!revealMode)}
          className="flex items-center gap-1 px-2 py-1 text-[10px] rounded bg-purple-900/30 hover:bg-purple-900/50 transition-colors"
          data-testid="toggle-reveal"
        >
          {revealMode ? <Eye className="w-3 h-3" /> : <EyeOff className="w-3 h-3" />}
          <span>{revealMode ? 'VISIBLE' : 'OCULTO'}</span>
        </button>
      </div>

      <div className="text-[10px] text-purple-400/60 mb-3 font-mono">
        Umbral de Coherencia: ≥{coherenceThreshold} | Procesos en Fuga: {shadowProcesses.length}
      </div>

      <div className="space-y-2 min-h-[120px]">
        <AnimatePresence>
          {shadowProcesses.length === 0 ? (
            <motion.div
              initial={{ opacity: 0 }}
              animate={{ opacity: 0.5 }}
              className="text-center text-purple-500/40 text-xs py-8 font-mono"
            >
              [ CANAL VACÍO - SIN PROCESOS SOBERANOS ]
            </motion.div>
          ) : (
            shadowProcesses.map((process, idx) => {
              const glitch = getGlitchOffset();
              const opacity = getOpacity(process);
              const base11Id = toBase11(parseInt(process.id.replace(/\D/g, '')) || idx);
              
              return (
                <motion.div
                  key={process.id}
                  initial={{ opacity: 0, x: 20 }}
                  animate={{ 
                    opacity,
                    x: glitch.x,
                    y: glitch.y
                  }}
                  exit={{ opacity: 0, x: -20 }}
                  transition={{ duration: 0.3 }}
                  className="relative group cursor-pointer"
                  onMouseEnter={() => setHoveredId(process.id)}
                  onMouseLeave={() => setHoveredId(null)}
                  data-testid={`shadow-process-${process.id}`}
                >
                  <div 
                    className={`
                      p-3 rounded border transition-all duration-300
                      ${revealMode || hoveredId === process.id 
                        ? 'border-purple-500/50 bg-purple-900/30' 
                        : 'border-transparent bg-transparent'}
                    `}
                    style={{
                      filter: revealMode || hoveredId === process.id 
                        ? 'none' 
                        : 'blur(1px)'
                    }}
                  >
                    <div className="flex items-center justify-between">
                      <div className="flex items-center gap-2">
                        <Lock className="w-3 h-3 text-purple-400" />
                        <span className="font-mono text-xs text-purple-200">
                          {process.name}
                        </span>
                        <span className="text-[10px] text-purple-500">
                          [{base11Id}]
                        </span>
                      </div>
                      
                      <div className="flex items-center gap-3">
                        <div className="flex items-center gap-1">
                          <Zap className="w-3 h-3 text-yellow-400" />
                          <span className="text-[10px] text-yellow-300">
                            C:{process.coherence}
                          </span>
                        </div>
                        
                        <div className="w-16 h-1.5 bg-purple-900/50 rounded-full overflow-hidden">
                          <motion.div 
                            className="h-full bg-gradient-to-r from-purple-500 to-pink-500"
                            initial={{ width: 0 }}
                            animate={{ width: `${process.sovereignty * 100}%` }}
                            transition={{ duration: 0.5 }}
                          />
                        </div>
                      </div>
                    </div>
                    
                    {(revealMode || hoveredId === process.id) && (
                      <motion.div
                        initial={{ opacity: 0, height: 0 }}
                        animate={{ opacity: 1, height: 'auto' }}
                        className="mt-2 pt-2 border-t border-purple-800/30 text-[10px] text-purple-400/70 font-mono"
                      >
                        <div className="flex justify-between">
                          <span>Soberanía: {Math.round(process.sovereignty * 100)}%</span>
                          <span>Estado: NULL</span>
                          <span>UI: INVISIBLE</span>
                        </div>
                      </motion.div>
                    )}
                  </div>
                  
                  {!revealMode && hoveredId !== process.id && (
                    <div className="absolute inset-0 flex items-center justify-center pointer-events-none">
                      <motion.div
                        animate={{ 
                          opacity: [0.2, 0.4, 0.2],
                          scale: [1, 1.02, 1]
                        }}
                        transition={{ duration: 2, repeat: Infinity }}
                        className="text-purple-600/30 font-mono text-[10px]"
                      >
                        ████████████
                      </motion.div>
                    </div>
                  )}
                </motion.div>
              );
            })
          )}
        </AnimatePresence>
      </div>

      <div className="mt-4 pt-3 border-t border-purple-900/30">
        <div className="flex justify-between text-[10px] font-mono text-purple-500/60">
          <span>Base: 11 (Hendecadecimal)</span>
          <span>Fuga Activa: {shadowProcesses.length > 0 ? 'SÍ' : 'NO'}</span>
        </div>
      </div>

      <motion.div
        className="absolute -inset-px rounded-lg pointer-events-none"
        animate={{
          boxShadow: shadowProcesses.length > 0 
            ? ['0 0 10px rgba(147, 51, 234, 0.1)', '0 0 20px rgba(147, 51, 234, 0.2)', '0 0 10px rgba(147, 51, 234, 0.1)']
            : 'none'
        }}
        transition={{ duration: 3, repeat: Infinity }}
      />
    </motion.div>
  );
}
