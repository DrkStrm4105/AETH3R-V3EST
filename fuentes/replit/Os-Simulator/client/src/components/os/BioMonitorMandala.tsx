import { useState, useEffect, useMemo } from 'react';
import { motion, AnimatePresence } from 'framer-motion';

interface BiomonitorState {
  saturation_level: number;
  crystallization: number;
  vector_energy: number;
  chaos_potential: number;
  monitor_state: 'VIBRATING' | 'CRYSTALLIZING' | 'RESETTING' | 'BALANCED';
  dimension: number;
  dimensional_jumps: number;
}

interface S0State {
  tick?: number;
  timestamp?: string;
  s0?: {
    symbols: string[];
    dominant: string;
    resonance: number;
    hash: string;
    hash_short: string;
    depth?: number;
  };
  distribution?: {
    order: number;
    shadow: number;
    chaos: number;
    neutral: number;
  };
}

interface BioMonitorProps {
  base: number;
  resonance: number;
  stress: number;
  entropy: number;
  aenergy?: number;
  isConnected?: boolean;
  status?: string;
  pureMode?: boolean;
  biomonitor?: BiomonitorState;
  s0?: S0State | null;
}

const getPolygonPoints = (sides: number, radius: number, cx: number, cy: number): string => {
  if (sides <= 2) {
    return `${cx},${cy - radius} ${cx},${cy + radius}`;
  }
  
  const points: string[] = [];
  const angleOffset = -Math.PI / 2;
  
  for (let i = 0; i < sides; i++) {
    const angle = angleOffset + (2 * Math.PI * i) / sides;
    const x = cx + radius * Math.cos(angle);
    const y = cy + radius * Math.sin(angle);
    points.push(`${x.toFixed(2)},${y.toFixed(2)}`);
  }
  
  return points.join(' ');
};

const getBaseShape = (base: number): { sides: number; name: string } => {
  switch (base) {
    case 2: return { sides: 0, name: 'Círculo' };
    case 3: return { sides: 3, name: 'Trinidad' };
    case 12: return { sides: 12, name: 'Dodeka' };
    case 17: return { sides: 17, name: ';.D' };
    default: return { sides: base, name: `Base ${base}` };
  }
};

const getS0Color = (dominant: string): { primary: string; glow: string; name: string } => {
  switch (dominant) {
    case '+1':
      return { primary: '#FF6B00', glow: '#FFD70080', name: 'VECTOR' };
    case '-1':
      return { primary: '#00FFFF', glow: '#00FFFF80', name: 'ORDEN' };
    case 'Ø':
      return { primary: '#9333EA', glow: '#9333EA80', name: 'CAOS' };
    case '.0':
      return { primary: '#22C55E', glow: '#22C55E80', name: 'NEUTRO' };
    default:
      return { primary: '#00FFAA', glow: '#00FFAA80', name: 'UNKNOWN' };
  }
};

const getStatusColor = (status: string, resonance: number, s0Dominant?: string): { primary: string; glow: string; name: string } => {
  if (s0Dominant) {
    return getS0Color(s0Dominant);
  }
  if (status === 'MINING' || status === 'RESONANT') {
    return { primary: '#FFD700', glow: '#FFD70080', name: 'Minando' };
  }
  if (status === 'STRESSED' || status === 'BURNING') {
    return { primary: '#FF0044', glow: '#FF004480', name: 'Error' };
  }
  if (resonance > 0.7) {
    return { primary: '#00FFFF', glow: '#00FFFF80', name: 'Verdad' };
  }
  if (resonance > 0.3) {
    return { primary: '#00FF88', glow: '#00FF8880', name: 'Armonía' };
  }
  if (resonance > -0.3) {
    return { primary: '#00FFAA', glow: '#00FFAA80', name: 'Equilibrio' };
  }
  return { primary: '#FF6B00', glow: '#FF6B0080', name: 'Tensión' };
};

export function BioMonitorMandala({ 
  base = 17, 
  resonance = 0, 
  stress = 0, 
  entropy = 0,
  aenergy = 0,
  isConnected = true,
  status = 'IDLE',
  pureMode = false,
  biomonitor,
  s0
}: BioMonitorProps) {
  const [rotation, setRotation] = useState(0);
  const [jitter, setJitter] = useState({ x: 0, y: 0 });
  const [pulseFlash, setPulseFlash] = useState(false);
  const [prevTick, setPrevTick] = useState(0);
  const [glitchOffset, setGlitchOffset] = useState({ r: 0, g: 0, b: 0 });
  
  const isVibrating = biomonitor?.monitor_state === 'VIBRATING';
  const isCrystallizing = biomonitor?.monitor_state === 'CRYSTALLIZING';
  const saturation = biomonitor?.saturation_level || 0;
  const dimension = biomonitor?.dimension || 0;
  const isGlitching = stress > 9.0;
  
  const s0Dominant = s0?.s0?.dominant;
  const s0Hash = s0?.s0?.hash_short || '--------';
  const s0Resonance = s0?.s0?.resonance ?? 0;
  const s0Tick = s0?.tick ?? 0;
  
  useEffect(() => {
    if (!isGlitching) {
      setGlitchOffset({ r: 0, g: 0, b: 0 });
      return;
    }
    const interval = setInterval(() => {
      const intensity = (stress - 9) * 3;
      setGlitchOffset({
        r: (Math.random() - 0.5) * intensity,
        g: (Math.random() - 0.5) * intensity,
        b: (Math.random() - 0.5) * intensity
      });
    }, 50);
    return () => clearInterval(interval);
  }, [isGlitching, stress]);
  
  useEffect(() => {
    if (s0Tick > prevTick) {
      setPulseFlash(true);
      setPrevTick(s0Tick);
      setTimeout(() => setPulseFlash(false), 200);
    }
  }, [s0Tick, prevTick]);
  
  const shape = getBaseShape(base);
  const color = getStatusColor(status, resonance, s0Dominant);
  
  const rotationSpeed = useMemo(() => {
    if (isVibrating) return 5 + saturation * 10;
    if (isCrystallizing) return 0.3;
    if (entropy < 0.2) return 0.5;
    if (entropy < 0.5) return 1.5;
    if (entropy < 0.8) return 3;
    return 5 + Math.random() * 3;
  }, [entropy, isVibrating, isCrystallizing, saturation]);
  
  const shouldVibrate = isVibrating || stress > 5.0;
  
  useEffect(() => {
    const interval = setInterval(() => {
      setRotation(prev => prev + rotationSpeed);
    }, 50);
    return () => clearInterval(interval);
  }, [rotationSpeed]);
  
  useEffect(() => {
    if (!shouldVibrate) {
      setJitter({ x: 0, y: 0 });
      return;
    }
    
    const jitterInterval = setInterval(() => {
      const intensity = isGlitching ? 8 : (isVibrating ? 5 : 3);
      setJitter({
        x: (Math.random() - 0.5) * intensity,
        y: (Math.random() - 0.5) * intensity
      });
    }, isGlitching ? 30 : (isVibrating ? 50 : 80));
    
    return () => clearInterval(jitterInterval);
  }, [shouldVibrate, isGlitching, isVibrating]);
  
  const cx = 100;
  const cy = 100;
  const outerRadius = 80;
  const innerRadius = 50;
  const coreRadius = 20;
  
  return (
    <div 
      className="relative flex flex-col items-center justify-center p-4"
      data-testid="bio-monitor-mandala"
    >
      <div className="relative">
        <svg 
          width="200" 
          height="200" 
          viewBox="0 0 200 200"
          className="drop-shadow-2xl"
          style={{
            filter: `drop-shadow(0 0 20px ${color.glow})`,
            transform: `translate(${jitter.x}px, ${jitter.y}px)`
          }}
        >
          <defs>
            <radialGradient id="mandalaGradient" cx="50%" cy="50%" r="50%">
              <stop offset="0%" stopColor={color.primary} stopOpacity="0.9" />
              <stop offset="70%" stopColor={color.primary} stopOpacity="0.3" />
              <stop offset="100%" stopColor={color.primary} stopOpacity="0" />
            </radialGradient>
            
            <filter id="glitch" x="-50%" y="-50%" width="200%" height="200%">
              <feOffset in="SourceGraphic" dx={glitchOffset.r} dy={0} result="red" />
              <feOffset in="SourceGraphic" dx={-glitchOffset.g} dy={glitchOffset.g * 0.5} result="green" />
              <feOffset in="SourceGraphic" dx={glitchOffset.b * 0.5} dy={-glitchOffset.b} result="blue" />
              <feColorMatrix in="red" type="matrix" values="1 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0 0 0 1 0" result="redOut" />
              <feColorMatrix in="green" type="matrix" values="0 0 0 0 0  0 1 0 0 0  0 0 0 0 0  0 0 0 1 0" result="greenOut" />
              <feColorMatrix in="blue" type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 1 0 0  0 0 0 1 0" result="blueOut" />
              <feBlend in="redOut" in2="greenOut" mode="screen" result="rgMix" />
              <feBlend in="rgMix" in2="blueOut" mode="screen" />
            </filter>
            
            <filter id="glow">
              <feGaussianBlur stdDeviation="3" result="coloredBlur"/>
              <feMerge>
                <feMergeNode in="coloredBlur"/>
                <feMergeNode in="SourceGraphic"/>
              </feMerge>
            </filter>
          </defs>
          
          <circle cx={cx} cy={cy} r={outerRadius + 10} fill="url(#mandalaGradient)" />
          
          <motion.g
            style={{ 
              transformOrigin: `${cx}px ${cy}px`,
            }}
            animate={{ rotate: rotation }}
            transition={{ duration: 0, ease: "linear" }}
          >
            {shape.sides === 0 ? (
              <circle
                cx={cx}
                cy={cy}
                r={outerRadius}
                fill="none"
                stroke={color.primary}
                strokeWidth="2"
                filter={isGlitching ? "url(#glitch)" : "url(#glow)"}
              />
            ) : (
              <polygon
                points={getPolygonPoints(shape.sides, outerRadius, cx, cy)}
                fill="none"
                stroke={color.primary}
                strokeWidth="2"
                filter={isGlitching ? "url(#glitch)" : "url(#glow)"}
              />
            )}
            
            {shape.sides === 0 ? (
              <circle
                cx={cx}
                cy={cy}
                r={innerRadius}
                fill="none"
                stroke={color.primary}
                strokeWidth="1.5"
                opacity="0.7"
              />
            ) : (
              <polygon
                points={getPolygonPoints(shape.sides, innerRadius, cx, cy)}
                fill="none"
                stroke={color.primary}
                strokeWidth="1.5"
                opacity="0.7"
              />
            )}
          </motion.g>
          
          <motion.circle
            cx={cx}
            cy={cy}
            r={coreRadius}
            fill={color.primary}
            opacity={0.8}
            animate={{
              r: [coreRadius, coreRadius + 5, coreRadius],
              opacity: [0.8, 1, 0.8]
            }}
            transition={{
              duration: 2,
              repeat: Infinity,
              ease: "easeInOut"
            }}
            filter="url(#glow)"
          />
          
          <text
            x={cx}
            y={cy + 5}
            textAnchor="middle"
            fill="#000"
            fontSize={s0 ? "10" : "14"}
            fontWeight="bold"
            fontFamily="monospace"
            data-testid="text-base-center"
          >
            {s0 ? s0Hash : base}
          </text>
          
          {pulseFlash && (
            <circle
              cx={cx}
              cy={cy}
              r={outerRadius + 10}
              fill="none"
              stroke={color.primary}
              strokeWidth="4"
              opacity="0.8"
            >
              <animate attributeName="r" from={outerRadius} to={outerRadius + 30} dur="0.3s" />
              <animate attributeName="opacity" from="0.8" to="0" dur="0.3s" />
            </circle>
          )}
          
          {Array.from({ length: shape.sides || 8 }).map((_, i) => {
            const angle = -Math.PI / 2 + (2 * Math.PI * i) / (shape.sides || 8);
            const x = cx + (outerRadius + 5) * Math.cos(angle);
            const y = cy + (outerRadius + 5) * Math.sin(angle);
            return (
              <motion.circle
                key={i}
                cx={x}
                cy={y}
                r="2"
                fill={color.primary}
                animate={{
                  opacity: [0.3, 1, 0.3],
                  r: [1.5, 2.5, 1.5]
                }}
                transition={{
                  duration: 1.5,
                  delay: i * 0.1,
                  repeat: Infinity
                }}
              />
            );
          })}
        </svg>
        
        {isGlitching && (
          <motion.div
            className="absolute inset-0 bg-red-500/10 rounded-full"
            animate={{ opacity: [0, 0.3, 0] }}
            transition={{ duration: 0.2, repeat: Infinity }}
          />
        )}
      </div>
      
      {!pureMode && (
        <div className="mt-4 text-center font-mono text-xs space-y-1">
          <div className="flex items-center justify-center gap-2">
            <span 
              className={`px-2 py-1 rounded text-black font-bold ${pulseFlash ? 'animate-pulse' : ''}`}
              style={{ backgroundColor: color.primary }}
              data-testid="status-mandala"
            >
              {color.name.toUpperCase()}
            </span>
            <span className="text-green-400" data-testid="text-shape-name">{shape.name}</span>
          </div>
          
          {s0 && (
            <div className="flex items-center justify-center gap-1 text-[10px]">
              {s0.s0?.symbols?.slice(0, 4).map((sym, i) => (
                <span 
                  key={i}
                  className={`px-1 rounded ${
                    sym === '+1' ? 'bg-orange-500/30 text-orange-400' :
                    sym === '-1' ? 'bg-cyan-500/30 text-cyan-400' :
                    sym === 'Ø' ? 'bg-purple-500/30 text-purple-400' :
                    'bg-green-500/30 text-green-400'
                  }`}
                >
                  {sym}
                </span>
              ))}
              <span className="text-zinc-500 ml-1">T:{s0Tick}</span>
            </div>
          )}
          
          <div className="grid grid-cols-2 gap-x-4 gap-y-1 text-green-300/80">
            <span data-testid="text-resonance">
              {s0 ? `S0: ${s0Resonance > 0 ? '+' : ''}${s0Resonance.toFixed(3)}` : `RES: ${(resonance * 100).toFixed(0)}%`}
            </span>
            <span data-testid="text-entropy">ENT: {(entropy * 100).toFixed(0)}%</span>
            <span className={stress > 5 ? 'text-red-400 animate-pulse' : ''} data-testid="text-stress">
              STR: {stress.toFixed(1)}
            </span>
            <span className="text-yellow-400" data-testid="text-aenergy">Æ{aenergy.toFixed(2)}</span>
          </div>
          
          <div className={`text-xs ${isConnected ? 'text-green-500' : 'text-red-500'}`} data-testid="status-connection">
            {isConnected ? '● ONLINE' : '○ OFFLINE'}
          </div>
        </div>
      )}
    </div>
  );
}

export default BioMonitorMandala;
