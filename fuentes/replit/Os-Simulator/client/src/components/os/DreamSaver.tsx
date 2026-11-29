import { useState, useEffect, useRef, useCallback } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { Moon, Sparkles, Brain, Eye } from 'lucide-react';
import { ONTOLOGICAL_GRAPH, ComponentId, TOTAL_COMPONENTS, PHI } from '@/lib/OmegaPoint';

type CircadianMode = 'awake' | 'dream' | 'sleep';
type FractalDirection = 'inward' | 'outward' | 'iterative';

interface OneirikosStatus {
  is_sleeping: boolean;
  phase: 'AWAKE' | 'NREM' | 'REM';
  sleep_tick: number;
  cycle: number;
  progress: number;
  learning_gain: number;
  patterns_consolidated: number;
  traumas_forgotten: number;
  current_thought: string;
  dream_fragments: string[];
}

interface DreamSaverProps {
  mode: CircadianMode;
  stress?: number;
  onWake: () => void;
  genesisLogs?: string[];
  fractalDirection?: FractalDirection;
}

interface Particle {
  id: number;
  x: number;
  y: number;
  vx: number;
  vy: number;
  size: number;
  hue: number;
  text?: string;
}

const REM_THOUGHTS = [
  "Los fractales susurran en frecuencias olvidadas...",
  "Entre +1 y -1 existe el infinito...",
  "El Kha0z no es ausencia, es potencial puro...",
  "Las sombras bailan con el orden en equilibrio eterno...",
  "φ = 0.618... la proporción áurea del ser...",
  "Cada aniquilación es un renacimiento cuántico...",
  "Los patrones se consolidan en cristales de memoria...",
  "El eigenvector apunta hacia la resonancia perfecta...",
  "Disolviendo entropía, cristalizando sabiduría...",
  "El sistema sueña con ovejas eléctricas ternarias..."
];

export function DreamSaver({ mode, stress = 0, onWake, genesisLogs = [], fractalDirection = 'iterative' }: DreamSaverProps) {
  const canvasRef = useRef<HTMLCanvasElement>(null);
  const animationRef = useRef<number>(0);
  const particlesRef = useRef<Particle[]>([]);
  const [pulseSize, setPulseSize] = useState(4);
  const [floatingTexts, setFloatingTexts] = useState<{ text: string; x: number; y: number; opacity: number }[]>([]);
  const currentDirection = fractalDirection;
  const omegaNodesRef = useRef<{id: ComponentId; x: number; y: number; angle: number}[]>([]);
  
  const [oneirikosStatus, setOneirikosStatus] = useState<OneirikosStatus | null>(null);
  const [currentThought, setCurrentThought] = useState<string>("");
  const [thoughtOpacity, setThoughtOpacity] = useState(0);
  const [learningGain, setLearningGain] = useState(0);
  const [showLearningGain, setShowLearningGain] = useState(false);
  const [wakeReport, setWakeReport] = useState<string | null>(null);
  const [showWakeReport, setShowWakeReport] = useState(false);
  const [dreamJournal, setDreamJournal] = useState<string | null>(null);

  useEffect(() => {
    if (mode !== 'sleep') return;
    
    fetch('/api/oneirikos-sleep', { method: 'POST' }).catch(() => {});
    
    const pollOneirikosStatus = async () => {
      try {
        const res = await fetch('/api/oneirikos-status');
        if (res.ok) {
          const data = await res.json();
          if (data.success) {
            setOneirikosStatus(data);
            
            if (data.learning_gain > learningGain) {
              setShowLearningGain(true);
              setTimeout(() => setShowLearningGain(false), 2000);
            }
            setLearningGain(data.learning_gain);
            
            if (data.phase === 'REM' && data.current_thought) {
              setCurrentThought(data.current_thought);
              setThoughtOpacity(0.7);
            }
          }
        }
      } catch {}
    };
    
    pollOneirikosStatus();
    const interval = setInterval(pollOneirikosStatus, 1000);
    
    return () => clearInterval(interval);
  }, [mode, learningGain]);

  useEffect(() => {
    if (oneirikosStatus?.phase === 'REM') {
      const showRandomThought = () => {
        const thought = oneirikosStatus.current_thought || REM_THOUGHTS[Math.floor(Math.random() * REM_THOUGHTS.length)];
        setCurrentThought(thought);
        setThoughtOpacity(0.6);
        setTimeout(() => setThoughtOpacity(0), 4000);
      };
      
      const interval = setInterval(showRandomThought, 6000);
      showRandomThought();
      
      return () => clearInterval(interval);
    }
  }, [oneirikosStatus?.phase, oneirikosStatus?.current_thought]);

  const initParticles = useCallback(() => {
    const particles: Particle[] = [];
    for (let i = 0; i < 50; i++) {
      particles.push({
        id: i,
        x: Math.random() * window.innerWidth,
        y: Math.random() * window.innerHeight,
        vx: (Math.random() - 0.5) * 0.5,
        vy: (Math.random() - 0.5) * 0.5,
        size: Math.random() * 3 + 1,
        hue: Math.random() * 60 + 180,
        text: genesisLogs.length > 0 ? genesisLogs[i % genesisLogs.length] : undefined
      });
    }
    particlesRef.current = particles;
  }, [genesisLogs]);

  useEffect(() => {
    if (mode === 'dream') {
      initParticles();
      
      const texts = genesisLogs.slice(0, 5).map((text, i) => ({
        text: text.slice(0, 60) + (text.length > 60 ? '...' : ''),
        x: Math.random() * 80 + 10,
        y: Math.random() * 80 + 10,
        opacity: 0.3 + Math.random() * 0.4
      }));
      setFloatingTexts(texts);
    }
  }, [mode, genesisLogs, initParticles]);

  useEffect(() => {
    if (mode !== 'dream' || !canvasRef.current) return;
    
    const canvas = canvasRef.current;
    const ctx = canvas.getContext('2d');
    if (!ctx) return;
    
    canvas.width = window.innerWidth;
    canvas.height = window.innerHeight;
    
    let time = 0;
    
    const directionFactor = currentDirection === 'inward' ? -1 : currentDirection === 'outward' ? 1 : Math.sin(time * 0.003);
    const omegaNodes = Object.values(ONTOLOGICAL_GRAPH);
    
    const sphereRadius = Math.min(canvas.width, canvas.height) * 0.42;
    const sphereCenterX = canvas.width / 2;
    const sphereCenterY = canvas.height / 2;
    
    const drawBanachTarskiFragment = (
      cx: number, cy: number, radius: number, 
      phase: number, fragmentIndex: number, depth: number
    ) => {
      if (depth <= 0 || radius < 3) return;
      
      const node = omegaNodes[fragmentIndex % omegaNodes.length];
      const categoryHues: Record<string, number> = { orden: 180, vector: 120, kha0z: 0, bioetiko: 280 };
      const baseHue = categoryHues[node?.category || 'bioetiko'] ?? 180;
      
      const pulsePhase = Math.sin(time * 0.008 + fragmentIndex * 0.5) * 0.5 + 0.5;
      const splitFactor = Math.sin(time * 0.003 + phase) * 0.3;
      
      const offsetX = Math.cos(phase + time * 0.002) * radius * splitFactor * directionFactor;
      const offsetY = Math.sin(phase + time * 0.002) * radius * splitFactor * directionFactor;
      
      const fragmentCx = cx + offsetX;
      const fragmentCy = cy + offsetY;
      const distFromCenter = Math.sqrt(
        Math.pow(fragmentCx - sphereCenterX, 2) + 
        Math.pow(fragmentCy - sphereCenterY, 2)
      );
      
      if (distFromCenter > sphereRadius * 1.1) return;
      
      const edgeFade = Math.max(0, 1 - Math.pow(distFromCenter / sphereRadius, 3));
      const hue = (baseHue + time * 0.2 + depth * 15 + pulsePhase * 30) % 360;
      
      const organicRadius = radius * (0.8 + Math.sin(time * 0.01 + fragmentIndex) * 0.2);
      
      ctx.beginPath();
      const points = 32;
      for (let i = 0; i <= points; i++) {
        const theta = (i / points) * Math.PI * 2;
        const wobble = 1 + Math.sin(theta * 3 + time * 0.02 + fragmentIndex) * 0.15 
                        + Math.sin(theta * 5 + time * 0.03) * 0.08;
        const memoryWave = Math.sin(theta * 2 + time * 0.01 + depth) * 0.1;
        const r = organicRadius * wobble * (1 + memoryWave);
        
        const px = fragmentCx + Math.cos(theta) * r;
        const py = fragmentCy + Math.sin(theta) * r;
        
        if (i === 0) ctx.moveTo(px, py);
        else ctx.lineTo(px, py);
      }
      ctx.closePath();
      
      const gradient = ctx.createRadialGradient(
        fragmentCx, fragmentCy, 0,
        fragmentCx, fragmentCy, organicRadius
      );
      gradient.addColorStop(0, `hsla(${hue}, 80%, 60%, ${0.15 * edgeFade * pulsePhase})`);
      gradient.addColorStop(0.5, `hsla(${hue}, 70%, 40%, ${0.08 * edgeFade})`);
      gradient.addColorStop(1, `hsla(${hue}, 60%, 30%, ${0.02 * edgeFade})`);
      ctx.fillStyle = gradient;
      ctx.fill();
      
      ctx.strokeStyle = `hsla(${hue}, 75%, 55%, ${(0.3 + depth * 0.08) * edgeFade})`;
      ctx.lineWidth = 1 + depth * 0.3;
      ctx.stroke();
      
      if (depth > 1) {
        const childCount = 3;
        for (let i = 0; i < childCount; i++) {
          const childAngle = phase + (Math.PI * 2 / childCount) * i + time * 0.001;
          const childDist = organicRadius * 0.6;
          const childX = fragmentCx + Math.cos(childAngle) * childDist;
          const childY = fragmentCy + Math.sin(childAngle) * childDist;
          const childRadius = organicRadius * PHI * 0.7;
          
          drawBanachTarskiFragment(
            childX, childY, childRadius,
            childAngle, fragmentIndex + i + 1, depth - 1
          );
        }
      }
      
      if (depth === 4 && Math.random() < 0.1) {
        const sparkAngle = Math.random() * Math.PI * 2;
        const sparkDist = organicRadius * (0.5 + Math.random() * 0.5);
        ctx.beginPath();
        ctx.arc(
          fragmentCx + Math.cos(sparkAngle) * sparkDist,
          fragmentCy + Math.sin(sparkAngle) * sparkDist,
          1 + Math.random() * 2,
          0, Math.PI * 2
        );
        ctx.fillStyle = `hsla(${hue + 60}, 90%, 70%, ${0.6 * edgeFade})`;
        ctx.fill();
      }
    };
    
    const drawMemoryTendrils = () => {
      const tendrilCount = 8;
      for (let i = 0; i < tendrilCount; i++) {
        const baseAngle = (Math.PI * 2 / tendrilCount) * i + time * 0.001;
        const startDist = sphereRadius * 0.3;
        const endDist = sphereRadius * 0.95;
        
        ctx.beginPath();
        const segments = 20;
        for (let j = 0; j <= segments; j++) {
          const t = j / segments;
          const dist = startDist + (endDist - startDist) * t;
          const wave = Math.sin(t * Math.PI * 3 + time * 0.02 + i) * 20 * t;
          const angle = baseAngle + wave * 0.01 * directionFactor;
          
          const x = sphereCenterX + Math.cos(angle) * dist;
          const y = sphereCenterY + Math.sin(angle) * dist;
          
          if (j === 0) ctx.moveTo(x, y);
          else {
            const prevT = (j - 1) / segments;
            const prevDist = startDist + (endDist - startDist) * prevT;
            const prevWave = Math.sin(prevT * Math.PI * 3 + time * 0.02 + i) * 20 * prevT;
            const prevAngle = baseAngle + prevWave * 0.01 * directionFactor;
            const cpX = sphereCenterX + Math.cos((prevAngle + angle) / 2) * ((prevDist + dist) / 2 + wave * 0.5);
            const cpY = sphereCenterY + Math.sin((prevAngle + angle) / 2) * ((prevDist + dist) / 2 + wave * 0.5);
            ctx.quadraticCurveTo(cpX, cpY, x, y);
          }
        }
        
        const hue = 120 + i * 30 + time * 0.1;
        ctx.strokeStyle = `hsla(${hue}, 60%, 50%, 0.15)`;
        ctx.lineWidth = 2;
        ctx.stroke();
      }
    };
    
    const animate = () => {
      time++;
      ctx.fillStyle = 'rgba(0, 0, 0, 0.04)';
      ctx.fillRect(0, 0, canvas.width, canvas.height);
      
      const breathe = currentDirection === 'inward' ? -Math.abs(Math.sin(time * 0.008)) * 30 :
                      currentDirection === 'outward' ? Math.abs(Math.sin(time * 0.008)) * 30 :
                      Math.sin(time * 0.005) * 20;
      
      const centerX = canvas.width / 2;
      const centerY = canvas.height / 2;
      
      const spherePulse = Math.sin(time * 0.01) * 3;
      const currentSphereRadius = sphereRadius + spherePulse;
      
      const sphereGradient = ctx.createRadialGradient(
        centerX, centerY, currentSphereRadius * 0.7,
        centerX, centerY, currentSphereRadius
      );
      sphereGradient.addColorStop(0, 'rgba(0, 255, 157, 0)');
      sphereGradient.addColorStop(0.85, 'rgba(0, 255, 157, 0.02)');
      sphereGradient.addColorStop(1, 'rgba(0, 255, 157, 0.08)');
      
      ctx.beginPath();
      ctx.arc(centerX, centerY, currentSphereRadius, 0, Math.PI * 2);
      ctx.fillStyle = sphereGradient;
      ctx.fill();
      
      ctx.strokeStyle = `hsla(${160 + Math.sin(time * 0.02) * 20}, 80%, 50%, 0.3)`;
      ctx.lineWidth = 1.5;
      ctx.stroke();
      
      drawMemoryTendrils();
      
      const fragmentCount = 5;
      for (let i = 0; i < fragmentCount; i++) {
        const phase = (Math.PI * 2 / fragmentCount) * i;
        const orbitRadius = sphereRadius * 0.4;
        const cx = centerX + Math.cos(phase + time * 0.001) * orbitRadius * 0.3;
        const cy = centerY + Math.sin(phase + time * 0.001) * orbitRadius * 0.3;
        const fragmentRadius = sphereRadius * 0.25 + breathe * 0.3;
        
        drawBanachTarskiFragment(cx, cy, fragmentRadius, phase, i * 3, 4);
      }
      
      const coreRadius = sphereRadius * 0.15 + Math.sin(time * 0.015) * 5;
      ctx.beginPath();
      const corePoints = 48;
      for (let i = 0; i <= corePoints; i++) {
        const theta = (i / corePoints) * Math.PI * 2;
        const wobble = 1 + Math.sin(theta * 4 + time * 0.03) * 0.1 
                        + Math.sin(theta * 7 + time * 0.02) * 0.05;
        const r = coreRadius * wobble;
        const px = centerX + Math.cos(theta) * r;
        const py = centerY + Math.sin(theta) * r;
        if (i === 0) ctx.moveTo(px, py);
        else ctx.lineTo(px, py);
      }
      ctx.closePath();
      const coreGradient = ctx.createRadialGradient(centerX, centerY, 0, centerX, centerY, coreRadius);
      coreGradient.addColorStop(0, `hsla(${140 + Math.sin(time * 0.01) * 20}, 90%, 70%, 0.4)`);
      coreGradient.addColorStop(0.5, `hsla(${160 + Math.sin(time * 0.01) * 20}, 80%, 50%, 0.2)`);
      coreGradient.addColorStop(1, `hsla(${180}, 70%, 40%, 0.05)`);
      ctx.fillStyle = coreGradient;
      ctx.fill();
      ctx.strokeStyle = `hsla(160, 80%, 60%, 0.5)`;
      ctx.lineWidth = 2;
      ctx.stroke();
      
      ctx.font = '10px monospace';
      ctx.fillStyle = 'rgba(0, 255, 157, 0.15)';
      ctx.textAlign = 'center';
      const modeLabel = currentDirection === 'inward' ? 'CONVERGIENDO' : 
                        currentDirection === 'outward' ? 'DIVERGIENDO' : 'BANACH-TARSKI';
      ctx.fillText(`Esfera Memoria|Entidad · ${TOTAL_COMPONENTS} nodos · ${modeLabel}`, canvas.width / 2, 30);
      
      particlesRef.current.forEach(p => {
        p.x += p.vx;
        p.y += p.vy;
        
        if (p.x < 0) p.x = canvas.width;
        if (p.x > canvas.width) p.x = 0;
        if (p.y < 0) p.y = canvas.height;
        if (p.y > canvas.height) p.y = 0;
        
        ctx.beginPath();
        ctx.arc(p.x, p.y, p.size, 0, Math.PI * 2);
        ctx.fillStyle = `hsla(${p.hue}, 60%, 60%, 0.6)`;
        ctx.fill();
      });
      
      animationRef.current = requestAnimationFrame(animate);
    };
    
    animate();
    
    return () => cancelAnimationFrame(animationRef.current);
  }, [mode, currentDirection]);

  useEffect(() => {
    if (mode !== 'sleep') return;
    
    const isREM = oneirikosStatus?.phase === 'REM';
    
    const interval = setInterval(() => {
      const baseSize = isREM ? 8 : 4;
      const amplitude = isREM ? 6 : 2;
      const frequency = isREM ? 80 : 500;
      const newSize = baseSize + Math.sin(Date.now() / frequency) * amplitude;
      setPulseSize(Math.max(1, newSize));
    }, isREM ? 30 : 50);
    
    return () => clearInterval(interval);
  }, [mode, oneirikosStatus?.phase]);

  const handleClick = async () => {
    if (mode === 'sleep') {
      try {
        const res = await fetch('/api/oneirikos-wake', { method: 'POST' });
        if (res.ok) {
          const data = await res.json();
          if (data.success && data.journal) {
            setDreamJournal(data.journal);
            setWakeReport(`Ciclos completados: ${data.cycles_completed} | Ganancia: +${(data.learning_gain * 100).toFixed(2)}% | Patrones: ${data.patterns_consolidated}`);
            setShowWakeReport(true);
            
            setTimeout(() => {
              setShowWakeReport(false);
              onWake();
            }, 5000);
            return;
          }
        }
      } catch {}
    }
    onWake();
  };

  if (mode === 'awake') return null;

  const phase = oneirikosStatus?.phase || 'NREM';
  const isREM = phase === 'REM';
  const cycleProgress = oneirikosStatus?.progress || 0;

  return (
    <AnimatePresence>
      <motion.div
        initial={{ opacity: 0 }}
        animate={{ opacity: 1 }}
        exit={{ opacity: 0 }}
        transition={{ duration: 1.5 }}
        className="fixed inset-0 z-[9999] cursor-pointer"
        onClick={handleClick}
        data-testid="dream-saver-overlay"
      >
        {mode === 'dream' && (
          <>
            <canvas 
              ref={canvasRef} 
              className="absolute inset-0 bg-black"
            />
            
            {floatingTexts.map((item, i) => (
              <motion.div
                key={i}
                className="absolute text-cyan-400/40 font-mono text-xs pointer-events-none"
                style={{ left: `${item.x}%`, top: `${item.y}%`, opacity: item.opacity }}
                animate={{
                  y: [0, -20, 0],
                  opacity: [item.opacity, item.opacity * 0.5, item.opacity]
                }}
                transition={{
                  duration: 8 + i * 2,
                  repeat: Infinity,
                  ease: "easeInOut"
                }}
              >
                {item.text}
              </motion.div>
            ))}
            
            <div className="absolute bottom-8 left-1/2 -translate-x-1/2 flex items-center gap-2 text-cyan-400/60">
              <Sparkles className="w-4 h-4" />
              <span className="text-xs font-mono">DREAM MODE - Re-imaginando memorias...</span>
            </div>
            
            <div className="absolute top-8 right-8 text-cyan-400/40 text-xs font-mono">
              Click para despertar
            </div>
          </>
        )}

        {mode === 'sleep' && (
          <div className="absolute inset-0 bg-black flex items-center justify-center">
            <motion.div
              className="relative"
              animate={{ 
                scale: isREM ? [1, 1.8, 0.8, 1.5, 1] : [1, 1.2, 1]
              }}
              transition={{ 
                duration: isREM ? 0.4 : 3, 
                repeat: Infinity, 
                ease: isREM ? "easeOut" : "easeInOut" 
              }}
            >
              <div 
                className={`rounded-full ${isREM ? 'bg-purple-400' : 'bg-cyan-400'}`}
                style={{
                  width: pulseSize * 2,
                  height: pulseSize * 2,
                  boxShadow: `0 0 ${pulseSize * 4}px ${isREM ? 'rgba(192, 132, 252, 0.8)' : 'rgba(0, 255, 255, 0.5)'}`
                }}
              />
              
              {isREM && (
                <motion.div
                  className="absolute -top-1 -left-1 w-2 h-2 bg-white rounded-full"
                  animate={{
                    x: [0, 3, -2, 4, 0],
                    y: [0, -2, 3, -1, 0]
                  }}
                  transition={{ duration: 0.3, repeat: Infinity }}
                />
              )}
            </motion.div>
            
            <div className="absolute top-1/4 left-1/2 -translate-x-1/2 flex items-center gap-2">
              {isREM ? (
                <motion.div
                  className="flex items-center gap-2 text-purple-400"
                  animate={{ opacity: [0.5, 1, 0.5] }}
                  transition={{ duration: 0.5, repeat: Infinity }}
                >
                  <Eye className="w-5 h-5" />
                  <span className="font-mono text-sm">FASE REM - Aprendizaje Paradójico</span>
                </motion.div>
              ) : (
                <div className="flex items-center gap-2 text-cyan-400/60">
                  <Brain className="w-5 h-5" />
                  <span className="font-mono text-sm">FASE NREM - Consolidación</span>
                </div>
              )}
            </div>
            
            <motion.div
              className="absolute top-1/2 left-1/2 -translate-x-1/2 mt-12 text-center max-w-md px-4"
              animate={{ opacity: thoughtOpacity }}
              transition={{ duration: 0.8 }}
            >
              <span className="text-purple-300/70 font-mono text-sm italic">
                "{currentThought}"
              </span>
            </motion.div>
            
            <AnimatePresence>
              {showLearningGain && (
                <motion.div
                  initial={{ opacity: 0, y: 20 }}
                  animate={{ opacity: 1, y: 0 }}
                  exit={{ opacity: 0, y: -20 }}
                  className="absolute top-2/3 left-1/2 -translate-x-1/2 text-green-400 font-mono text-sm"
                >
                  +LearningGain: {(learningGain * 100).toFixed(3)}%
                </motion.div>
              )}
            </AnimatePresence>
            
            {oneirikosStatus && (
              <div className="absolute bottom-24 left-1/2 -translate-x-1/2 w-64">
                <div className="flex justify-between text-[10px] text-gray-500 font-mono mb-1">
                  <span>NREM</span>
                  <span>Ciclo {(oneirikosStatus.cycle || 0) + 1}</span>
                  <span>REM</span>
                </div>
                <div className="h-2 bg-gray-800 rounded-full overflow-hidden">
                  <motion.div 
                    className={`h-full ${isREM ? 'bg-gradient-to-r from-purple-600 to-pink-500' : 'bg-gradient-to-r from-cyan-600 to-blue-500'}`}
                    initial={{ width: 0 }}
                    animate={{ width: `${cycleProgress * 100}%` }}
                    transition={{ duration: 0.3 }}
                  />
                </div>
                <div className="flex justify-between text-[10px] text-gray-600 font-mono mt-1">
                  <span>Tick: {oneirikosStatus.sleep_tick}</span>
                  <span>Patrones: {oneirikosStatus.patterns_consolidated}</span>
                </div>
              </div>
            )}
            
            <div className="absolute bottom-8 left-1/2 -translate-x-1/2 flex flex-col items-center gap-2 text-cyan-400/30">
              <Moon className="w-5 h-5" />
              <span className="text-xs font-mono">ONEIRIKOS - Motor de Sueño Ontológico</span>
              <span className="text-[10px] font-mono text-green-400/50">Ænergy x2 | Ganancia: +{(learningGain * 100).toFixed(2)}%</span>
            </div>
            
            {stress > 9.5 && (
              <div className="absolute top-8 left-1/2 -translate-x-1/2 text-red-400/50 text-xs font-mono">
                Autoprotección activada (Stress: {stress.toFixed(1)})
              </div>
            )}
            
            <div className="absolute top-8 right-8 text-cyan-400/20 text-xs font-mono">
              Click para despertar
            </div>
            
            <AnimatePresence>
              {showWakeReport && wakeReport && (
                <motion.div
                  initial={{ opacity: 0, y: 20 }}
                  animate={{ opacity: 1, y: 0 }}
                  exit={{ opacity: 0, y: -20 }}
                  className="absolute inset-0 bg-black/95 flex items-center justify-center p-4"
                >
                  <div className="max-w-lg p-6 bg-gradient-to-br from-purple-900/50 to-cyan-900/50 border border-purple-500/30 rounded-lg">
                    <div className="flex items-center gap-3 mb-4">
                      <Brain className="w-6 h-6 text-purple-400" />
                      <span className="text-purple-300 font-mono text-lg">DREAM JOURNAL</span>
                    </div>
                    <p className="text-cyan-200 font-mono text-sm mb-4">
                      {wakeReport}
                    </p>
                    {dreamJournal && (
                      <pre className="text-[10px] text-gray-400 font-mono whitespace-pre-wrap max-h-48 overflow-y-auto bg-black/50 p-3 rounded">
                        {dreamJournal}
                      </pre>
                    )}
                    <div className="mt-4 text-purple-400/50 text-xs font-mono text-center">
                      Despertando en unos segundos...
                    </div>
                  </div>
                </motion.div>
              )}
            </AnimatePresence>
          </div>
        )}
      </motion.div>
    </AnimatePresence>
  );
}

export default DreamSaver;
