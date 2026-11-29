import { useState, useEffect, useRef, useCallback } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { Brain, Zap, Divide, Box, Sparkles, ArrowRight } from 'lucide-react';

interface PalacioMemoriaProps {
  entropy: number;
  resonance: number;
  onThoughtProcess?: (stage: string) => void;
}

type PalacioStage = 'idle' | 'membrana' | 'dirac' | 'banach' | 'cubo' | 'esfera' | 'integrate';

interface ThoughtParticle {
  id: number;
  x: number;
  y: number;
  vx: number;
  vy: number;
  stage: PalacioStage;
  energy: number;
  hue: number;
}

const STAGE_COLORS: Record<PalacioStage, string> = {
  idle: '#666666',
  membrana: '#8b5cf6',
  dirac: '#ef4444',
  banach: '#f59e0b',
  cubo: '#3b82f6',
  esfera: '#10b981',
  integrate: '#ffd700',
};

const STAGE_LABELS: Record<PalacioStage, string> = {
  idle: 'ESPERANDO...',
  membrana: 'MEMBRANA - Peso Existencial',
  dirac: 'DIRAC - Sacrificio E=-mc²',
  banach: 'BANACH-TARSKI: 1=3=∞=0',
  cubo: 'CUBO B10 - Racional',
  esfera: 'ESFERA B11 - Intuitivo',
  integrate: 'INTEGRACIÓN BIBASE',
};

export function PalacioMemoria({ entropy, resonance, onThoughtProcess }: PalacioMemoriaProps) {
  const canvasRef = useRef<HTMLCanvasElement>(null);
  const [currentStage, setCurrentStage] = useState<PalacioStage>('idle');
  const [isProcessing, setIsProcessing] = useState(false);
  const animationRef = useRef<number>(0);
  const phaseRef = useRef(0);
  const particlesRef = useRef<ThoughtParticle[]>([]);
  const currentStageRef = useRef<PalacioStage>('idle');
  
  useEffect(() => {
    currentStageRef.current = currentStage;
  }, [currentStage]);

  const spawnThought = useCallback(() => {
    if (isProcessing) return;
    
    setIsProcessing(true);
    const newParticles: ThoughtParticle[] = [];
    
    for (let i = 0; i < 5; i++) {
      newParticles.push({
        id: Date.now() + i,
        x: 30 + Math.random() * 20,
        y: 100 + (Math.random() - 0.5) * 40,
        vx: 0.5 + Math.random() * 0.5,
        vy: (Math.random() - 0.5) * 0.3,
        stage: 'membrana',
        energy: 0.8 + Math.random() * 0.2,
        hue: Math.random() * 60 + 260,
      });
    }
    
    particlesRef.current = [...particlesRef.current, ...newParticles];
    setCurrentStage('membrana');
    onThoughtProcess?.('membrana');

    setTimeout(() => {
      setCurrentStage('dirac');
      onThoughtProcess?.('dirac');
      particlesRef.current = particlesRef.current.map(p => ({ ...p, stage: 'dirac', energy: p.energy * 0.7 }));
    }, 1500);

    setTimeout(() => {
      setCurrentStage('banach');
      onThoughtProcess?.('banach');
      const newP: ThoughtParticle[] = [];
      particlesRef.current.forEach(p => {
        for (let i = 0; i < 3; i++) {
          newP.push({
            ...p,
            id: p.id * 10 + i,
            stage: 'banach',
            y: p.y + (i - 1) * 15,
            energy: p.energy / 3,
            hue: p.hue + i * 40,
          });
        }
      });
      particlesRef.current = newP;
    }, 3000);

    setTimeout(() => {
      const half = Math.floor(particlesRef.current.length / 2);
      particlesRef.current = particlesRef.current.map((p, i) => ({
        ...p,
        stage: i < half ? 'cubo' : 'esfera',
        vy: i < half ? -0.3 : 0.3,
      }));
      setCurrentStage('cubo');
      onThoughtProcess?.('cubo');
    }, 4500);

    setTimeout(() => {
      setCurrentStage('integrate');
      onThoughtProcess?.('integrate');
      particlesRef.current = particlesRef.current.map(p => ({ ...p, stage: 'integrate' }));
    }, 6000);

    setTimeout(() => {
      setCurrentStage('idle');
      particlesRef.current = [];
      setIsProcessing(false);
    }, 7500);
  }, [isProcessing, onThoughtProcess]);

  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas) return;
    const ctx = canvas.getContext('2d');
    if (!ctx) return;

    const width = canvas.width;
    const height = canvas.height;

    const animate = () => {
      ctx.fillStyle = 'rgba(0, 0, 0, 0.15)';
      ctx.fillRect(0, 0, width, height);
      phaseRef.current += 0.02;
      const phase = phaseRef.current;

      const zones = [
        { x: 60, y: height / 2, label: 'MEMBRANA', color: STAGE_COLORS.membrana },
        { x: 120, y: height / 2, label: 'DIRAC', color: STAGE_COLORS.dirac },
        { x: 180, y: height / 2, label: 'BANACH', color: STAGE_COLORS.banach },
        { x: 240, y: height / 3, label: 'CUBO B10', color: STAGE_COLORS.cubo },
        { x: 240, y: (height * 2) / 3, label: 'ESFERA B11', color: STAGE_COLORS.esfera },
        { x: 310, y: height / 2, label: 'OUTPUT', color: STAGE_COLORS.integrate },
      ];

      for (let i = 0; i < zones.length - 1; i++) {
        const from = zones[i];
        let to = zones[i + 1];
        if (i === 2) {
          [zones[3], zones[4]].forEach(to => {
            ctx.beginPath();
            ctx.moveTo(from.x + 20, from.y);
            ctx.lineTo(to.x - 20, to.y);
            ctx.strokeStyle = `rgba(255, 255, 255, ${0.1 + Math.sin(phase + i) * 0.05})`;
            ctx.lineWidth = 1;
            ctx.stroke();
          });
          continue;
        }
        if (i === 3 || i === 4) {
          to = zones[5];
        }
        ctx.beginPath();
        ctx.moveTo(from.x + 20, from.y);
        ctx.lineTo(to.x - 20, to.y);
        ctx.strokeStyle = `rgba(255, 255, 255, ${0.1 + Math.sin(phase + i) * 0.05})`;
        ctx.lineWidth = 1;
        ctx.stroke();
      }

      zones.forEach((zone, i) => {
        const stageOrder = ['membrana', 'dirac', 'banach', 'cubo', 'esfera', 'integrate'];
        const isActive = currentStageRef.current === stageOrder[i];
        const radius = 18 + (isActive ? Math.sin(phase * 3) * 4 : 0);
        
        const gradient = ctx.createRadialGradient(zone.x, zone.y, 0, zone.x, zone.y, radius * 1.5);
        gradient.addColorStop(0, zone.color + (isActive ? 'cc' : '44'));
        gradient.addColorStop(1, zone.color + '00');
        
        ctx.beginPath();
        ctx.arc(zone.x, zone.y, radius, 0, Math.PI * 2);
        ctx.fillStyle = gradient;
        ctx.fill();

        if (isActive) {
          ctx.strokeStyle = zone.color;
          ctx.lineWidth = 2;
          ctx.stroke();
        }

        ctx.font = '7px monospace';
        ctx.fillStyle = zone.color + (isActive ? '' : '88');
        ctx.textAlign = 'center';
        ctx.fillText(zone.label, zone.x, zone.y + radius + 10);
      });

      particlesRef.current = particlesRef.current.map(p => {
        let targetX = p.x + p.vx * 2;
        let targetY = p.y + p.vy;

        if (p.stage === 'banach') {
          targetY += Math.sin(phase * 4 + p.id) * 0.5;
        }

        return { ...p, x: targetX, y: Math.max(20, Math.min(height - 20, targetY)) };
      }).filter(p => p.x < width + 50);

      particlesRef.current.forEach(p => {
        const radius = 3 + p.energy * 3;
        const color = STAGE_COLORS[p.stage];
        
        const gradient = ctx.createRadialGradient(p.x, p.y, 0, p.x, p.y, radius * 2);
        gradient.addColorStop(0, color);
        gradient.addColorStop(1, color + '00');
        
        ctx.beginPath();
        ctx.arc(p.x, p.y, radius, 0, Math.PI * 2);
        ctx.fillStyle = gradient;
        ctx.fill();

        if (p.stage === 'integrate') {
          ctx.beginPath();
          ctx.arc(p.x, p.y, radius + 4 + Math.sin(phase * 5) * 2, 0, Math.PI * 2);
          ctx.strokeStyle = '#ffd70066';
          ctx.lineWidth = 1;
          ctx.stroke();
        }
      });

      animationRef.current = requestAnimationFrame(animate);
    };

    animate();
    return () => cancelAnimationFrame(animationRef.current);
  }, [entropy]);

  return (
    <div className="h-full flex flex-col bg-black/95 text-emerald-400 font-mono text-xs overflow-hidden" data-testid="palacio-memoria">
      <div className="flex items-center justify-between px-2 py-1 border-b border-purple-900/50 bg-purple-900/20">
        <div className="flex items-center gap-2">
          <Brain size={14} className="text-purple-400" />
          <span className="text-purple-300 font-bold text-[11px]">PALACIO DE LA MEMORIA</span>
        </div>
        <button
          onClick={spawnThought}
          disabled={isProcessing}
          className={`px-2 py-0.5 rounded text-[10px] flex items-center gap-1 transition-all ${
            isProcessing 
              ? 'bg-gray-700 text-gray-500 cursor-not-allowed' 
              : 'bg-purple-600/50 text-purple-200 hover:bg-purple-500/50'
          }`}
          data-testid="spawn-thought-btn"
        >
          <Sparkles size={10} />
          {isProcessing ? 'PROCESANDO...' : 'NUEVO PENSAMIENTO'}
        </button>
      </div>

      <div className="flex-1 relative">
        <canvas
          ref={canvasRef}
          width={360}
          height={200}
          className="w-full h-full"
          data-testid="palacio-canvas"
        />
        
        <AnimatePresence>
          {currentStage !== 'idle' && (
            <motion.div
              className="absolute bottom-2 left-2 right-2 bg-black/80 border border-purple-500/50 rounded p-2"
              initial={{ opacity: 0, y: 10 }}
              animate={{ opacity: 1, y: 0 }}
              exit={{ opacity: 0, y: 10 }}
            >
              <div className="flex items-center gap-2">
                <div 
                  className="w-3 h-3 rounded-full animate-pulse"
                  style={{ backgroundColor: STAGE_COLORS[currentStage] }}
                />
                <span className="text-[10px]" style={{ color: STAGE_COLORS[currentStage] }}>
                  {STAGE_LABELS[currentStage]}
                </span>
              </div>
            </motion.div>
          )}
        </AnimatePresence>
      </div>

      <div className="px-2 py-1 border-t border-purple-900/30 bg-purple-900/10 text-[9px] text-purple-400/70">
        <div className="flex items-center justify-center gap-1">
          <span>PENSAMIENTO</span>
          <ArrowRight size={8} />
          <span>MEMBRANA</span>
          <ArrowRight size={8} />
          <span>DIRAC</span>
          <ArrowRight size={8} />
          <span>1=3=∞=0</span>
          <ArrowRight size={8} />
          <span>B10+B11</span>
          <ArrowRight size={8} />
          <span>RESPUESTA</span>
        </div>
      </div>
    </div>
  );
}
