import { useState, useEffect, useMemo } from 'react';
import { motion } from 'framer-motion';
import { Clock, Zap, Orbit, Timer, Calendar, Activity, Sparkles } from 'lucide-react';

interface ChronoSyncProps {
  systemTick?: number;
  entropy?: number;
  resonance?: number;
}

type TimeMode = 'linear' | 'fractal' | 'quantum' | 'spiral';

const PHI = 1.618033988749895;
const GOLDEN_ANGLE = 137.5077640500378546463487;

export function ChronoSync({ systemTick = 0, entropy = 0, resonance = 0 }: ChronoSyncProps) {
  const [currentTime, setCurrentTime] = useState(new Date());
  const [timeMode, setTimeMode] = useState<TimeMode>('fractal');
  const [cosmicPhase, setCosmicPhase] = useState(0);
  const [aetheralTime, setAetheralTime] = useState({ cycles: 0, beats: 0, pulses: 0 });
  const [temporalAnomaly, setTemporalAnomaly] = useState(false);

  useEffect(() => {
    const interval = setInterval(() => {
      setCurrentTime(new Date());
      setCosmicPhase(prev => (prev + 1) % 360);
    }, 100);
    return () => clearInterval(interval);
  }, []);

  useEffect(() => {
    const now = Date.now();
    const dayStart = new Date().setHours(0, 0, 0, 0);
    const msToday = now - dayStart;
    
    const totalPulses = Math.floor(msToday / (1000 / 97));
    const cycles = Math.floor(totalPulses / 367);
    const remainingPulses = totalPulses % 367;
    const beats = Math.floor(remainingPulses / PHI);
    const pulses = remainingPulses % Math.floor(PHI * 10);
    
    setAetheralTime({ cycles, beats: Math.floor(beats), pulses: Math.floor(pulses) });
  }, [currentTime]);

  useEffect(() => {
    const anomalyChance = entropy > 0.5 ? 0.1 : 0.02;
    if (Math.random() < anomalyChance) {
      setTemporalAnomaly(true);
      setTimeout(() => setTemporalAnomaly(false), 500);
    }
  }, [currentTime, entropy]);

  const fractalTime = useMemo(() => {
    const hours = currentTime.getHours();
    const minutes = currentTime.getMinutes();
    const seconds = currentTime.getSeconds();
    const ms = currentTime.getMilliseconds();
    
    const fractalHour = (hours * PHI) % 24;
    const fractalMin = (minutes * PHI) % 60;
    const fractalSec = (seconds * PHI) % 60;
    
    const spiralAngle = ((ms / 1000) * GOLDEN_ANGLE) % 360;
    
    return {
      hour: fractalHour.toFixed(3),
      min: fractalMin.toFixed(3),
      sec: fractalSec.toFixed(3),
      spiralAngle
    };
  }, [currentTime]);

  const quantumTime = useMemo(() => {
    const superposition = Math.sin(cosmicPhase * Math.PI / 180);
    const collapse = Math.cos(cosmicPhase * 2 * Math.PI / 180);
    const entanglement = (superposition + collapse) / 2;
    
    return {
      superposition: (superposition * 50 + 50).toFixed(1),
      collapse: (collapse * 50 + 50).toFixed(1),
      entanglement: (entanglement * 50 + 50).toFixed(1),
      probability: (Math.abs(superposition) * 100).toFixed(0)
    };
  }, [cosmicPhase]);

  const spiralPoints = useMemo(() => {
    const points = [];
    const centerX = 100;
    const centerY = 100;
    
    for (let n = 0; n < 100; n++) {
      const r = 3 * Math.sqrt(n);
      const theta = (n * GOLDEN_ANGLE + cosmicPhase) * Math.PI / 180;
      const x = centerX + r * Math.cos(theta);
      const y = centerY + r * Math.sin(theta);
      const opacity = 0.3 + (n / 100) * 0.7;
      const size = 2 + Math.sin((n + cosmicPhase) * 0.1) * 1;
      points.push({ x, y, opacity, size, n });
    }
    return points;
  }, [cosmicPhase]);

  const formatLinearTime = (date: Date) => {
    return date.toLocaleTimeString('es-ES', {
      hour: '2-digit',
      minute: '2-digit',
      second: '2-digit'
    });
  };

  const timeModes: { mode: TimeMode; icon: typeof Clock; label: string }[] = [
    { mode: 'linear', icon: Clock, label: 'LINEAL' },
    { mode: 'fractal', icon: Sparkles, label: 'FRACTAL' },
    { mode: 'quantum', icon: Orbit, label: 'CUÁNTICO' },
    { mode: 'spiral', icon: Activity, label: 'ESPIRAL' }
  ];

  return (
    <div className="h-full flex flex-col bg-black/90 text-purple-400 font-mono p-3 overflow-auto">
      <div className="flex items-center justify-between mb-3 border-b border-purple-900/50 pb-2">
        <div className="flex items-center gap-2">
          <Timer className="w-5 h-5" />
          <span className="text-sm font-bold tracking-wider">Khr0noSynC</span>
        </div>
        <motion.div
          className={`px-2 py-0.5 rounded text-xs ${
            temporalAnomaly ? 'bg-red-500/30 text-red-400' : 'bg-purple-900/30 text-purple-300'
          }`}
          animate={temporalAnomaly ? { scale: [1, 1.2, 1], opacity: [1, 0.5, 1] } : {}}
        >
          {temporalAnomaly ? 'ANOMALÍA' : 'SINCRONIZADO'}
        </motion.div>
      </div>

      <div className="flex gap-1 mb-3">
        {timeModes.map(({ mode, icon: Icon, label }) => (
          <motion.button
            key={mode}
            onClick={() => setTimeMode(mode)}
            className={`flex-1 px-2 py-1 text-xs rounded border flex items-center justify-center gap-1 ${
              timeMode === mode
                ? 'border-purple-400 bg-purple-900/40 text-purple-200'
                : 'border-purple-900/50 bg-black/30 text-purple-600 hover:text-purple-400'
            }`}
            whileHover={{ scale: 1.02 }}
            whileTap={{ scale: 0.98 }}
            data-testid={`mode-${mode}`}
          >
            <Icon className="w-3 h-3" />
            <span className="hidden sm:inline">{label}</span>
          </motion.button>
        ))}
      </div>

      <div className="flex-1 bg-black/50 rounded border border-purple-900/30 p-3 overflow-auto">
        {timeMode === 'linear' && (
          <div className="text-center">
            <motion.div
              className="text-4xl font-bold text-purple-300 mb-4"
              animate={temporalAnomaly ? { x: [-2, 2, -2, 2, 0] } : {}}
              transition={{ duration: 0.2 }}
            >
              {formatLinearTime(currentTime)}
            </motion.div>
            <div className="text-sm text-purple-600">
              {currentTime.toLocaleDateString('es-ES', { 
                weekday: 'long', 
                year: 'numeric', 
                month: 'long', 
                day: 'numeric' 
              })}
            </div>
            <div className="mt-4 text-xs text-purple-500">
              TICK SISTEMA: {systemTick}
            </div>
          </div>
        )}

        {timeMode === 'fractal' && (
          <div className="space-y-4">
            <div className="text-center text-xs text-purple-600 mb-2">
              TIEMPO ÆTHERAL (φ-modulado)
            </div>
            <div className="grid grid-cols-3 gap-2 text-center">
              <div className="bg-black/30 rounded p-2 border border-purple-900/30">
                <div className="text-2xl font-bold text-purple-300">{aetheralTime.cycles}</div>
                <div className="text-xs text-purple-600">CICLOS</div>
              </div>
              <div className="bg-black/30 rounded p-2 border border-purple-900/30">
                <div className="text-2xl font-bold text-cyan-300">{aetheralTime.beats}</div>
                <div className="text-xs text-purple-600">LATIDOS</div>
              </div>
              <div className="bg-black/30 rounded p-2 border border-purple-900/30">
                <div className="text-2xl font-bold text-green-300">{aetheralTime.pulses}</div>
                <div className="text-xs text-purple-600">PULSOS</div>
              </div>
            </div>
            <div className="text-center text-xs text-purple-500 mt-2">
              φ = {fractalTime.hour}:{fractalTime.min}:{fractalTime.sec}
            </div>
          </div>
        )}

        {timeMode === 'quantum' && (
          <div className="space-y-3">
            <div className="text-center text-xs text-purple-600 mb-2">
              ESTADO CUÁNTICO TEMPORAL
            </div>
            <div className="space-y-2">
              <div className="flex items-center justify-between">
                <span className="text-xs text-cyan-500">Superposición</span>
                <div className="flex-1 mx-2 h-2 bg-black/50 rounded overflow-hidden">
                  <motion.div
                    className="h-full bg-gradient-to-r from-cyan-500 to-blue-500"
                    animate={{ width: `${quantumTime.superposition}%` }}
                    transition={{ duration: 0.1 }}
                  />
                </div>
                <span className="text-xs w-10 text-right">{quantumTime.superposition}%</span>
              </div>
              <div className="flex items-center justify-between">
                <span className="text-xs text-purple-500">Colapso</span>
                <div className="flex-1 mx-2 h-2 bg-black/50 rounded overflow-hidden">
                  <motion.div
                    className="h-full bg-gradient-to-r from-purple-500 to-pink-500"
                    animate={{ width: `${quantumTime.collapse}%` }}
                    transition={{ duration: 0.1 }}
                  />
                </div>
                <span className="text-xs w-10 text-right">{quantumTime.collapse}%</span>
              </div>
              <div className="flex items-center justify-between">
                <span className="text-xs text-green-500">Entrelazamiento</span>
                <div className="flex-1 mx-2 h-2 bg-black/50 rounded overflow-hidden">
                  <motion.div
                    className="h-full bg-gradient-to-r from-green-500 to-teal-500"
                    animate={{ width: `${quantumTime.entanglement}%` }}
                    transition={{ duration: 0.1 }}
                  />
                </div>
                <span className="text-xs w-10 text-right">{quantumTime.entanglement}%</span>
              </div>
            </div>
            <div className="text-center mt-4">
              <span className="text-xs text-purple-600">PROBABILIDAD DE OBSERVACIÓN</span>
              <div className="text-3xl font-bold text-purple-300">{quantumTime.probability}%</div>
            </div>
          </div>
        )}

        {timeMode === 'spiral' && (
          <div className="flex flex-col items-center">
            <svg viewBox="0 0 200 200" className="w-full max-w-[200px] h-auto">
              <defs>
                <radialGradient id="spiralGlow" cx="50%" cy="50%" r="50%">
                  <stop offset="0%" stopColor="#8B5CF6" stopOpacity="0.3" />
                  <stop offset="100%" stopColor="#000" stopOpacity="0" />
                </radialGradient>
              </defs>
              <circle cx="100" cy="100" r="95" fill="url(#spiralGlow)" stroke="#4C1D95" strokeWidth="0.5" />
              {spiralPoints.map((point, i) => (
                <motion.circle
                  key={i}
                  cx={point.x}
                  cy={point.y}
                  r={point.size}
                  fill={i % 2 === 0 ? '#00F0FF' : '#8B5CF6'}
                  opacity={point.opacity}
                  initial={{ scale: 0 }}
                  animate={{ scale: 1 }}
                  transition={{ delay: i * 0.01 }}
                />
              ))}
              <motion.circle
                cx="100"
                cy="100"
                r="5"
                fill="#FFD700"
                animate={{ scale: [1, 1.5, 1], opacity: [0.8, 1, 0.8] }}
                transition={{ duration: 1, repeat: Infinity }}
              />
            </svg>
            <div className="text-xs text-purple-600 mt-2">
              ESPIRAL VOGEL · θ = {GOLDEN_ANGLE.toFixed(2)}°
            </div>
            <div className="text-xs text-purple-400">
              Fase Cósmica: {cosmicPhase.toFixed(0)}°
            </div>
          </div>
        )}
      </div>

      <div className="mt-3 pt-2 border-t border-purple-900/50 grid grid-cols-3 gap-2 text-center text-xs">
        <div>
          <div className="text-purple-600">ENTROPÍA</div>
          <div className="text-purple-300">{(entropy * 100).toFixed(1)}%</div>
        </div>
        <div>
          <div className="text-purple-600">RESONANCIA</div>
          <div className="text-cyan-300">{(resonance * 100).toFixed(1)}%</div>
        </div>
        <div>
          <div className="text-purple-600">SINCRONÍA</div>
          <div className="text-green-300">{((1 - entropy) * resonance * 100).toFixed(1)}%</div>
        </div>
      </div>
    </div>
  );
}
