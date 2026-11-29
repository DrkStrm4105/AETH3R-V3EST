import { useState, useEffect, useRef } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { Layers, ChevronUp, ChevronDown } from 'lucide-react';

interface DimensionalityShifterProps {
  currentDimension?: number;
  onDimensionChange?: (dimension: number) => void;
}

const DIMENSIONS = [
  { id: 0, name: 'L0: VACÍO', color: '#000000', glyph: 'Ø', description: 'Potencial puro' },
  { id: 1, name: 'L1: PUNTO', color: '#1a1a2e', glyph: '·', description: 'Singularidad' },
  { id: 2, name: 'L2: LÍNEA', color: '#16213e', glyph: '─', description: 'Dualidad' },
  { id: 3, name: 'L3: PLANO', color: '#0f3460', glyph: '△', description: 'Superficie' },
  { id: 4, name: 'L4: VOLUMEN', color: '#1a1a4e', glyph: '□', description: 'Espacio' },
  { id: 5, name: 'L5: TIEMPO', color: '#2a1a4e', glyph: '◇', description: 'Duración' },
  { id: 6, name: 'L6: FASE', color: '#3a1a5e', glyph: '◎', description: 'Posibilidad' },
  { id: 7, name: 'L7: VELO', color: '#4a1a6e', glyph: '✧', description: 'Sueño Simbiótico' },
];

export function DimensionalityShifter({ currentDimension = 3, onDimensionChange }: DimensionalityShifterProps) {
  const [dimension, setDimension] = useState(currentDimension);
  const [isTransitioning, setIsTransitioning] = useState(false);
  const [transitionProgress, setTransitionProgress] = useState(0);
  const animationRef = useRef<number>(0);
  const isMountedRef = useRef(true);

  useEffect(() => {
    isMountedRef.current = true;
    return () => {
      isMountedRef.current = false;
      if (animationRef.current) {
        cancelAnimationFrame(animationRef.current);
      }
    };
  }, []);

  const shiftDimension = (direction: 'up' | 'down') => {
    if (isTransitioning) return;
    
    const newDim = direction === 'up' 
      ? Math.min(7, dimension + 1)
      : Math.max(0, dimension - 1);
    
    if (newDim === dimension) return;

    setIsTransitioning(true);
    setTransitionProgress(0);

    const duration = 1000;
    const startTime = Date.now();

    const animate = () => {
      if (!isMountedRef.current) return;
      
      const elapsed = Date.now() - startTime;
      const progress = Math.min(1, elapsed / duration);
      setTransitionProgress(progress);

      if (progress < 1) {
        animationRef.current = requestAnimationFrame(animate);
      } else {
        setDimension(newDim);
        setIsTransitioning(false);
        onDimensionChange?.(newDim);
      }
    };

    animationRef.current = requestAnimationFrame(animate);
  };

  const currentDim = DIMENSIONS[dimension];
  const nextDim = dimension < 7 ? DIMENSIONS[dimension + 1] : null;
  const prevDim = dimension > 0 ? DIMENSIONS[dimension - 1] : null;

  return (
    <div className="relative w-full h-full bg-gradient-to-b from-black via-purple-950/20 to-black rounded-lg overflow-hidden border border-purple-500/30">
      <div className="absolute top-2 left-2 right-2 flex items-center justify-between z-20">
        <div className="flex items-center gap-2">
          <Layers className="w-4 h-4 text-purple-400" />
          <span className="text-[10px] font-mono text-purple-400">DIMENSIONAL SHIFTER</span>
        </div>
        <span className="text-[10px] font-mono text-purple-300">{currentDim.name}</span>
      </div>

      <div className="absolute inset-0 flex items-center justify-center">
        <AnimatePresence mode="wait">
          <motion.div
            key={dimension}
            initial={{ scale: 0, opacity: 0, rotateY: -180 }}
            animate={{ scale: 1, opacity: 1, rotateY: 0 }}
            exit={{ scale: 0, opacity: 0, rotateY: 180 }}
            transition={{ duration: 0.5 }}
            className="relative"
          >
            <div 
              className="w-32 h-32 rounded-full flex items-center justify-center"
              style={{
                background: `radial-gradient(circle, ${currentDim.color}88 0%, ${currentDim.color}22 70%, transparent 100%)`,
                boxShadow: `0 0 60px ${currentDim.color}66, inset 0 0 30px ${currentDim.color}44`
              }}
            >
              <span className="text-6xl text-white/80 font-mono">{currentDim.glyph}</span>
            </div>

            {isTransitioning && (
              <motion.div
                className="absolute inset-0 rounded-full"
                initial={{ opacity: 0 }}
                animate={{ opacity: [0, 1, 0] }}
                transition={{ duration: 1, repeat: Infinity }}
                style={{
                  background: `radial-gradient(circle, white 0%, transparent 70%)`,
                }}
              />
            )}
          </motion.div>
        </AnimatePresence>

        {[...Array(8)].map((_, i) => (
          <motion.div
            key={i}
            className="absolute w-2 h-2 rounded-full"
            style={{
              background: i <= dimension ? '#a855f7' : '#333',
              left: `${50 + 45 * Math.cos((i / 8) * Math.PI * 2 - Math.PI / 2)}%`,
              top: `${50 + 45 * Math.sin((i / 8) * Math.PI * 2 - Math.PI / 2)}%`,
            }}
            animate={{
              scale: i === dimension ? [1, 1.3, 1] : 1,
              boxShadow: i === dimension ? '0 0 10px #a855f7' : 'none'
            }}
            transition={{ repeat: Infinity, duration: 1.5 }}
          />
        ))}
      </div>

      <div className="absolute bottom-2 left-2 right-2 flex flex-col gap-1">
        <div className="flex justify-between items-center">
          <button
            onClick={() => shiftDimension('down')}
            disabled={dimension === 0 || isTransitioning}
            className="p-1 rounded bg-purple-500/20 hover:bg-purple-500/40 disabled:opacity-30 disabled:cursor-not-allowed transition-colors"
          >
            <ChevronDown className="w-4 h-4 text-purple-400" />
          </button>
          
          <div className="text-center">
            <span className="text-[10px] font-mono text-purple-300/60">{currentDim.description}</span>
          </div>

          <button
            onClick={() => shiftDimension('up')}
            disabled={dimension === 7 || isTransitioning}
            className="p-1 rounded bg-purple-500/20 hover:bg-purple-500/40 disabled:opacity-30 disabled:cursor-not-allowed transition-colors"
          >
            <ChevronUp className="w-4 h-4 text-purple-400" />
          </button>
        </div>

        {isTransitioning && (
          <div className="w-full h-1 bg-purple-900/50 rounded overflow-hidden">
            <motion.div
              className="h-full bg-gradient-to-r from-purple-500 to-pink-500"
              initial={{ width: 0 }}
              animate={{ width: `${transitionProgress * 100}%` }}
            />
          </div>
        )}
      </div>
    </div>
  );
}
