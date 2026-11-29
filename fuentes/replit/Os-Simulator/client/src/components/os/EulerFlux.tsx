import { motion, AnimatePresence } from "framer-motion";
import { useState, useEffect } from "react";
import type { BaseMode } from "@/lib/os/types";

interface EulerFluxProps {
  value: number;
  event?: string;
  intensity?: number;
  systemRadius?: number;
  scaleLevel?: string;
  baseMode?: BaseMode;
  baseN?: number;
  eulerTide?: number;
  onBaseChange?: (mode: BaseMode) => void;
}

export function EulerFlux({ 
  value, 
  event, 
  intensity = 0, 
  systemRadius = 1, 
  scaleLevel = 'CUÁNTICO',
  baseMode = 'DECIMAL',
  baseN = 10,
  eulerTide = 0,
  onBaseChange
}: EulerFluxProps) {
  const [isRecalculating, setIsRecalculating] = useState(false);
  const [prevBaseMode, setPrevBaseMode] = useState(baseMode);
  
  useEffect(() => {
    if (prevBaseMode !== baseMode) {
      setIsRecalculating(true);
      const timer = setTimeout(() => setIsRecalculating(false), 1500);
      setPrevBaseMode(baseMode);
      return () => clearTimeout(timer);
    }
  }, [baseMode, prevBaseMode]);
  
  const percentage = value * 100;
  
  const getScaleColor = () => {
    if (systemRadius >= 100) return 'text-purple-400';
    if (systemRadius >= 10) return 'text-orange-400';
    return 'text-cyan-400';
  };
  
  const getBaseColor = () => {
    if (baseMode === 'BINARY') return 'text-emerald-400';
    if (baseMode === 'TERNARY') return 'text-purple-400';
    if (baseMode === 'SECRET') return 'text-red-400';
    return 'text-amber-400'; // DECIMAL
  };
  
  const getEventColor = () => {
    switch (event) {
      case 'SPARK': return 'text-cyan-400 bg-cyan-500/20';
      case 'DECAY': return 'text-magenta-400 bg-pink-500/20';
      case 'RESONANCE': return 'text-white bg-white/20';
      default: return 'text-muted-foreground';
    }
  };
  
  const getEventIcon = () => {
    switch (event) {
      case 'SPARK': return '⚡';
      case 'DECAY': return '💀';
      case 'RESONANCE': return '∞';
      default: return null;
    }
  };
  
  const generateWavePoints = () => {
    const points: string[] = [];
    const width = 100;
    const height = 30;
    const midY = height / 2;
    
    const amplitude = baseMode === 'BINARY' ? 0.4 : baseMode === 'TERNARY' ? 0.7 : baseMode === 'SECRET' ? 1.2 : 1.0;
    const frequency = baseMode === 'BINARY' ? 2 : baseMode === 'TERNARY' ? 3 : baseMode === 'SECRET' ? 5 : 4;
    
    for (let x = 0; x <= width; x += 2) {
      const normalizedX = x / width;
      const y = midY + Math.sin(normalizedX * Math.PI * frequency + value * Math.PI * 2) * (midY - 2) * amplitude;
      points.push(`${x},${y}`);
    }
    
    return `M ${points.join(' L ')}`;
  };
  
  const toggleBase = () => {
    if (onBaseChange) {
      // Cycle: DECIMAL → BINARY → TERNARY → DECIMAL (SECRET is hidden, terminal only)
      if (baseMode === 'DECIMAL') {
        onBaseChange('BINARY');
      } else if (baseMode === 'BINARY') {
        onBaseChange('TERNARY');
      } else {
        onBaseChange('DECIMAL');
      }
    }
  };

  return (
    <div className="bg-card border border-border rounded-lg p-3 font-mono relative overflow-hidden">
      <AnimatePresence>
        {isRecalculating && (
          <motion.div
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            className="absolute inset-0 bg-gradient-to-r from-transparent via-white/20 to-transparent z-10 pointer-events-none"
          >
            <motion.div
              animate={{ x: ['-100%', '200%'] }}
              transition={{ duration: 1.5, ease: 'easeInOut' }}
              className="absolute inset-0 bg-gradient-to-r from-transparent via-white/40 to-transparent"
            />
            <div className="absolute inset-0 flex items-center justify-center">
              <motion.span
                animate={{ opacity: [0.5, 1, 0.5] }}
                transition={{ duration: 0.5, repeat: 3 }}
                className="text-xs font-bold text-white bg-black/50 px-3 py-1 rounded"
              >
                RECALCULANDO REALIDAD...
              </motion.span>
            </div>
          </motion.div>
        )}
      </AnimatePresence>
      
      <div className="flex items-center justify-between mb-2">
        <div className="flex items-center gap-2">
          <span className="text-[10px] uppercase tracking-wider text-muted-foreground">
            Euler Flux
          </span>
          <span className={`text-[10px] font-bold ${getScaleColor()}`}>
            R={systemRadius}
          </span>
          <button
            onClick={toggleBase}
            className={`text-[10px] font-bold px-1.5 py-0.5 rounded border transition-all ${
              baseMode === 'BINARY' 
                ? 'bg-emerald-500/20 border-emerald-500/50 text-emerald-400 hover:bg-emerald-500/30'
                : baseMode === 'TERNARY'
                ? 'bg-purple-500/20 border-purple-500/50 text-purple-400 hover:bg-purple-500/30'
                : baseMode === 'SECRET'
                ? 'bg-red-500/20 border-red-500/50 text-red-400 hover:bg-red-500/30 animate-pulse'
                : 'bg-amber-500/20 border-amber-500/50 text-amber-400 hover:bg-amber-500/30'
            }`}
            title={`Base ${baseN}: ${baseMode === 'BINARY' ? 'Sutil' : baseMode === 'TERNARY' ? 'Dimensional' : baseMode === 'SECRET' ? 'NULL RULE' : 'Denso'}`}
            data-testid="button-basis-key"
          >
            🔑 n={baseN}
          </button>
        </div>
        <div className="flex items-center gap-2">
          {event && (
            <motion.span
              initial={{ scale: 0 }}
              animate={{ scale: 1 }}
              className={`text-xs px-2 py-0.5 rounded ${getEventColor()}`}
            >
              {getEventIcon()} {event}
            </motion.span>
          )}
          <span className="text-sm text-primary font-bold">
            {intensity >= 0 ? '+' : ''}{intensity.toFixed(2)}
          </span>
        </div>
      </div>
      
      <div className="relative h-8 bg-black/30 rounded overflow-hidden">
        <svg 
          viewBox="0 0 100 30" 
          className="w-full h-full"
          preserveAspectRatio="none"
        >
          <defs>
            <linearGradient id="waveGradient" x1="0%" y1="0%" x2="100%" y2="0%">
              <stop offset="0%" stopColor={baseMode === 'BINARY' ? '#10b981' : '#f59e0b'} stopOpacity="0.5" />
              <stop offset="50%" stopColor="#ffffff" stopOpacity="0.8" />
              <stop offset="100%" stopColor={baseMode === 'BINARY' ? '#10b981' : '#f59e0b'} stopOpacity="0.5" />
            </linearGradient>
          </defs>
          
          <motion.path
            key={baseMode}
            d={generateWavePoints()}
            fill="none"
            stroke="url(#waveGradient)"
            strokeWidth={baseMode === 'BINARY' ? '1.5' : '2.5'}
            initial={{ pathLength: 0, opacity: 0 }}
            animate={{ pathLength: 1, opacity: 1 }}
            transition={{ duration: 0.5 }}
          />
          
          <line 
            x1="0" y1="3" x2="100" y2="3" 
            stroke={baseMode === 'BINARY' ? '#10b981' : '#f59e0b'} strokeOpacity="0.3" strokeDasharray="2,2"
          />
          <text x="2" y="6" fontSize="4" fill={baseMode === 'BINARY' ? '#10b981' : '#f59e0b'} opacity="0.5">
            +{baseN}
          </text>
          
          <line 
            x1="0" y1="15" x2="100" y2="15" 
            stroke="#ffffff" strokeOpacity="0.3" strokeDasharray="2,2"
          />
          <text x="2" y="18" fontSize="4" fill="#ffffff" opacity="0.5">0</text>
          
          <line 
            x1="0" y1="27" x2="100" y2="27" 
            stroke={baseMode === 'BINARY' ? '#10b981' : '#f59e0b'} strokeOpacity="0.3" strokeDasharray="2,2"
          />
          <text x="2" y="30" fontSize="4" fill={baseMode === 'BINARY' ? '#10b981' : '#f59e0b'} opacity="0.5">
            -{baseN}
          </text>
          
          <motion.circle
            cx={percentage}
            cy={15 - (eulerTide / baseN) * 12}
            r={baseMode === 'BINARY' ? '2' : '3'}
            fill={event === 'SPARK' ? '#06b6d4' : event === 'DECAY' ? '#ec4899' : event === 'RESONANCE' ? '#ffffff' : baseMode === 'BINARY' ? '#10b981' : '#f59e0b'}
            animate={{
              scale: event ? [1, 1.5, 1] : 1,
              opacity: [0.8, 1, 0.8]
            }}
            transition={{ duration: 0.5, repeat: event ? 2 : 0 }}
          />
        </svg>
      </div>
      
      <div className="flex justify-between mt-1 text-[8px]">
        <span className={getBaseColor()}>
          {baseMode === 'BINARY' ? '🌊 SUTIL' : baseMode === 'TERNARY' ? '🌐 DIMENSIONAL' : baseMode === 'SECRET' ? '⚫ NULL' : '🌊 VIOLENTO'}
        </span>
        <span className="text-muted-foreground">
          e^(iπ) + 1 - ({baseN}x) = 0
        </span>
        <span className={getBaseColor()}>
          MAREA: {eulerTide >= 0 ? '+' : ''}{eulerTide.toFixed(2)}
        </span>
      </div>
    </div>
  );
}
