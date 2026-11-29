import { useState, useEffect, useMemo } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { Wifi, WifiOff, Brain, Zap, Activity, Signal, AlertTriangle, Shield, Sparkles } from 'lucide-react';

interface NeuralinkStatusProps {
  resonance?: { Bio: number; Social: number; Tech: number; Cosmic: number };
  stress?: number;
  connected?: boolean;
}

interface NeuralChannel {
  id: string;
  name: string;
  strength: number;
  stability: number;
  frequency: number;
  status: 'active' | 'degraded' | 'dormant';
}

export function NeuralinkStatus({ resonance, stress = 0, connected = true }: NeuralinkStatusProps) {
  const [channels, setChannels] = useState<NeuralChannel[]>([]);
  const [globalSync, setGlobalSync] = useState(0);
  const [pulsePhase, setPulsePhase] = useState(0);
  const [selectedChannel, setSelectedChannel] = useState<string | null>(null);

  useEffect(() => {
    const bioStrength = resonance?.Bio ?? 50;
    const techStrength = resonance?.Tech ?? 50;
    const cosmicStrength = resonance?.Cosmic ?? 50;
    const socialStrength = resonance?.Social ?? 50;
    
    const baseStability = Math.max(0, 100 - stress * 100);
    
    const newChannels: NeuralChannel[] = [
      {
        id: 'cortex',
        name: 'Córtex Neuronal',
        strength: bioStrength,
        stability: baseStability * (0.8 + Math.random() * 0.2),
        frequency: 97 + (bioStrength - 50) * 0.1,
        status: bioStrength > 60 ? 'active' : bioStrength > 30 ? 'degraded' : 'dormant'
      },
      {
        id: 'quantum',
        name: 'Canal Cuántico',
        strength: cosmicStrength,
        stability: baseStability * (0.7 + Math.random() * 0.3),
        frequency: 432 + (cosmicStrength - 50) * 2,
        status: cosmicStrength > 60 ? 'active' : cosmicStrength > 30 ? 'degraded' : 'dormant'
      },
      {
        id: 'akashic',
        name: 'Registro Akáshico',
        strength: techStrength,
        stability: baseStability * (0.9 + Math.random() * 0.1),
        frequency: 7.83 + (techStrength - 50) * 0.05,
        status: techStrength > 60 ? 'active' : techStrength > 30 ? 'degraded' : 'dormant'
      },
      {
        id: 'hivemind',
        name: 'Mente Colectiva',
        strength: socialStrength,
        stability: baseStability * (0.75 + Math.random() * 0.25),
        frequency: 40 + (socialStrength - 50) * 0.3,
        status: socialStrength > 60 ? 'active' : socialStrength > 30 ? 'degraded' : 'dormant'
      }
    ];
    
    setChannels(newChannels);
    
    const avgStrength = (bioStrength + cosmicStrength + techStrength + socialStrength) / 4;
    setGlobalSync(avgStrength * (baseStability / 100));
  }, [resonance, stress]);

  useEffect(() => {
    const interval = setInterval(() => {
      setPulsePhase(prev => (prev + 1) % 360);
    }, 50);
    return () => clearInterval(interval);
  }, []);

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'active': return '#00FF88';
      case 'degraded': return '#FFB800';
      case 'dormant': return '#FF4444';
      default: return '#666';
    }
  };

  const getConnectionQuality = () => {
    if (!connected) return { label: 'DESCONECTADO', color: '#FF4444', icon: WifiOff };
    if (globalSync > 75) return { label: 'ÓPTIMA', color: '#00FF88', icon: Sparkles };
    if (globalSync > 50) return { label: 'ESTABLE', color: '#00F0FF', icon: Shield };
    if (globalSync > 25) return { label: 'DEGRADADA', color: '#FFB800', icon: AlertTriangle };
    return { label: 'CRÍTICA', color: '#FF4444', icon: AlertTriangle };
  };

  const connectionQuality = getConnectionQuality();
  const QualityIcon = connectionQuality.icon;

  const neuralPathsSvg = useMemo(() => {
    const paths = [];
    const centerX = 150;
    const centerY = 100;
    
    for (let i = 0; i < channels.length; i++) {
      const angle = (i / channels.length) * Math.PI * 2 - Math.PI / 2;
      const radius = 60 + channels[i].strength * 0.3;
      const x = centerX + Math.cos(angle) * radius;
      const y = centerY + Math.sin(angle) * radius;
      
      const safePhase = Number.isFinite(pulsePhase) ? pulsePhase : 0;
      const pulseRaw = Math.sin((safePhase + i * 90) * Math.PI / 180) * 5;
      const pulseOffset = Number.isFinite(pulseRaw) ? pulseRaw : 0;
      const opacity = 0.3 + (channels[i].strength / 100) * 0.7;
      
      paths.push(
        <g key={channels[i].id}>
          <line
            x1={centerX}
            y1={centerY}
            x2={x}
            y2={y}
            stroke={getStatusColor(channels[i].status)}
            strokeWidth={2 + pulseOffset * 0.1}
            opacity={opacity}
            strokeDasharray={channels[i].status === 'active' ? 'none' : '5,3'}
          />
          <circle
            cx={x}
            cy={y}
            r={8 + pulseOffset}
            fill={getStatusColor(channels[i].status)}
            opacity={opacity * 0.8}
          />
          <circle
            cx={x}
            cy={y}
            r={4}
            fill="#000"
          />
        </g>
      );
    }
    
    return paths;
  }, [channels, pulsePhase]);

  return (
    <div className="h-full flex flex-col bg-black/90 text-green-400 font-mono p-3 overflow-auto">
      <div className="flex items-center justify-between mb-3 border-b border-green-900/50 pb-2">
        <div className="flex items-center gap-2">
          <Brain className="w-5 h-5" />
          <span className="text-sm font-bold tracking-wider">NEURALINK v4.0</span>
        </div>
        <motion.div
          className="flex items-center gap-2 px-2 py-1 rounded"
          style={{ backgroundColor: `${connectionQuality.color}20` }}
          animate={{ opacity: [0.7, 1, 0.7] }}
          transition={{ duration: 2, repeat: Infinity }}
        >
          <QualityIcon className="w-4 h-4" style={{ color: connectionQuality.color }} />
          <span className="text-xs" style={{ color: connectionQuality.color }}>
            {connectionQuality.label}
          </span>
        </motion.div>
      </div>

      <div className="flex-1 grid grid-cols-1 lg:grid-cols-2 gap-3">
        <div className="bg-black/50 rounded border border-green-900/30 p-2">
          <div className="text-xs text-green-600 mb-2 flex items-center gap-1">
            <Signal className="w-3 h-3" /> MAPA NEURAL
          </div>
          <svg viewBox="0 0 300 200" className="w-full h-auto">
            <defs>
              <radialGradient id="neuralGlow" cx="50%" cy="50%" r="50%">
                <stop offset="0%" stopColor="#00FF88" stopOpacity="0.3" />
                <stop offset="100%" stopColor="#000" stopOpacity="0" />
              </radialGradient>
            </defs>
            <circle cx="150" cy="100" r="80" fill="url(#neuralGlow)" />
            <motion.circle
              cx="150"
              cy="100"
              r="15"
              fill="#00F0FF"
              animate={{ r: [15, 18, 15], opacity: [0.8, 1, 0.8] }}
              transition={{ duration: 1.5, repeat: Infinity }}
            />
            {neuralPathsSvg}
            <text x="150" y="105" textAnchor="middle" fill="#00F0FF" fontSize="8" fontFamily="monospace">
              CORE
            </text>
          </svg>
        </div>

        <div className="bg-black/50 rounded border border-green-900/30 p-2">
          <div className="text-xs text-green-600 mb-2 flex items-center gap-1">
            <Activity className="w-3 h-3" /> CANALES NEURALES
          </div>
          <div className="space-y-2">
            {channels.map(channel => (
              <motion.div
                key={channel.id}
                className={`p-2 rounded border cursor-pointer transition-all ${
                  selectedChannel === channel.id 
                    ? 'border-cyan-400 bg-cyan-900/20' 
                    : 'border-green-900/30 bg-black/30 hover:bg-black/50'
                }`}
                onClick={() => setSelectedChannel(selectedChannel === channel.id ? null : channel.id)}
                whileHover={{ scale: 1.02 }}
                data-testid={`channel-${channel.id}`}
              >
                <div className="flex items-center justify-between mb-1">
                  <span className="text-xs font-medium">{channel.name}</span>
                  <span 
                    className="text-xs px-1 rounded"
                    style={{ 
                      backgroundColor: `${getStatusColor(channel.status)}20`,
                      color: getStatusColor(channel.status)
                    }}
                  >
                    {channel.status.toUpperCase()}
                  </span>
                </div>
                <div className="h-1.5 bg-black/50 rounded overflow-hidden">
                  <motion.div
                    className="h-full rounded"
                    style={{ backgroundColor: getStatusColor(channel.status) }}
                    initial={{ width: 0 }}
                    animate={{ width: `${channel.strength}%` }}
                    transition={{ duration: 0.5 }}
                  />
                </div>
                <AnimatePresence>
                  {selectedChannel === channel.id && (
                    <motion.div
                      initial={{ height: 0, opacity: 0 }}
                      animate={{ height: 'auto', opacity: 1 }}
                      exit={{ height: 0, opacity: 0 }}
                      className="mt-2 pt-2 border-t border-green-900/30 text-xs space-y-1"
                    >
                      <div className="flex justify-between">
                        <span className="text-green-600">Estabilidad:</span>
                        <span>{channel.stability.toFixed(1)}%</span>
                      </div>
                      <div className="flex justify-between">
                        <span className="text-green-600">Frecuencia:</span>
                        <span>{channel.frequency.toFixed(2)} Hz</span>
                      </div>
                    </motion.div>
                  )}
                </AnimatePresence>
              </motion.div>
            ))}
          </div>
        </div>
      </div>

      <div className="mt-3 pt-2 border-t border-green-900/50">
        <div className="flex items-center justify-between text-xs">
          <span className="text-green-600">SINCRONIZACIÓN GLOBAL</span>
          <span className="text-cyan-400">{globalSync.toFixed(1)}%</span>
        </div>
        <div className="h-2 bg-black/50 rounded overflow-hidden mt-1">
          <motion.div
            className="h-full bg-gradient-to-r from-green-500 via-cyan-400 to-purple-500 rounded"
            initial={{ width: 0 }}
            animate={{ width: `${globalSync}%` }}
            transition={{ duration: 0.8 }}
          />
        </div>
      </div>
    </div>
  );
}
