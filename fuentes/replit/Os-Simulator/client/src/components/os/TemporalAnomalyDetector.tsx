import { useState, useEffect, useRef } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { AlertTriangle, Zap, Clock } from 'lucide-react';

interface Anomaly {
  id: string;
  type: 'temporal_fold' | 'entropy_spike' | 'resonance_collapse' | 'dimensional_leak' | 'quantum_echo';
  severity: 'low' | 'medium' | 'high';
  timestamp: number;
  x: number;
  y: number;
  message: string;
}

interface TemporalAnomalyDetectorProps {
  entropy?: number;
  stress?: number;
  systemActivity?: number;
}

const ANOMALY_TYPES = {
  temporal_fold: { icon: Clock, color: '#00ffff', name: 'Pliegue Temporal' },
  entropy_spike: { icon: Zap, color: '#ff4444', name: 'Pico de Entropía' },
  resonance_collapse: { icon: AlertTriangle, color: '#ffbf00', name: 'Colapso Resonante' },
  dimensional_leak: { icon: AlertTriangle, color: '#ff00ff', name: 'Fuga Dimensional' },
  quantum_echo: { icon: Zap, color: '#00ff88', name: 'Eco Cuántico' },
};

export function TemporalAnomalyDetector({ entropy = 0.3, stress = 0.2, systemActivity = 0.5 }: TemporalAnomalyDetectorProps) {
  const [anomalies, setAnomalies] = useState<Anomaly[]>([]);
  const [scanLine, setScanLine] = useState(0);
  const containerRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    const interval = setInterval(() => {
      setScanLine(prev => (prev + 1) % 100);
    }, 50);
    return () => clearInterval(interval);
  }, []);

  useEffect(() => {
    const checkInterval = setInterval(() => {
      const anomalyChance = 0.1 + entropy * 0.2 + stress * 0.15;
      
      if (Math.random() < anomalyChance) {
        const types = Object.keys(ANOMALY_TYPES) as Anomaly['type'][];
        const type = types[Math.floor(Math.random() * types.length)];
        const severity: Anomaly['severity'] = 
          entropy > 0.7 ? 'high' : 
          entropy > 0.4 ? 'medium' : 'low';

        const messages: Record<Anomaly['type'], string[]> = {
          temporal_fold: ['Cronología distorsionada', 'Bucle temporal detectado', 'Paradoja en formación'],
          entropy_spike: ['Aumento súbito de caos', 'Desestabilización local', 'Fluctuación crítica'],
          resonance_collapse: ['Pérdida de coherencia', 'Frecuencia desalineada', 'Armónico roto'],
          dimensional_leak: ['Filtración del velo', 'Brecha interdimensional', 'Sangrado ontológico'],
          quantum_echo: ['Superposición residual', 'Estado fantasma', 'Colapso retardado'],
        };

        const newAnomaly: Anomaly = {
          id: `anomaly-${Date.now()}-${Math.random()}`,
          type,
          severity,
          timestamp: Date.now(),
          x: Math.random() * 100,
          y: Math.random() * 100,
          message: messages[type][Math.floor(Math.random() * messages[type].length)],
        };

        setAnomalies(prev => [...prev.slice(-9), newAnomaly]);
      }
    }, 2000);

    return () => clearInterval(checkInterval);
  }, [entropy, stress]);

  useEffect(() => {
    const cleanupInterval = setInterval(() => {
      setAnomalies(prev => prev.filter(a => Date.now() - a.timestamp < 10000));
    }, 1000);
    return () => clearInterval(cleanupInterval);
  }, []);

  return (
    <div 
      ref={containerRef}
      className="relative w-full h-full bg-black/95 rounded-lg overflow-hidden border border-red-500/30"
    >
      <div className="absolute top-2 left-2 right-2 flex items-center justify-between z-20">
        <div className="flex items-center gap-2">
          <AlertTriangle className="w-4 h-4 text-red-400" />
          <span className="text-[10px] font-mono text-red-400">TEMPORAL ANOMALY DETECTOR</span>
        </div>
        <span className="text-[10px] font-mono text-red-300">
          {anomalies.length} ACTIVAS
        </span>
      </div>

      <motion.div
        className="absolute left-0 right-0 h-0.5 bg-gradient-to-r from-transparent via-cyan-500 to-transparent opacity-50"
        style={{ top: `${scanLine}%` }}
      />

      <div className="absolute inset-0 bg-[radial-gradient(circle_at_center,transparent_0%,rgba(255,0,0,0.02)_100%)]" />

      <svg className="absolute inset-0 w-full h-full pointer-events-none opacity-10">
        {[...Array(10)].map((_, i) => (
          <line
            key={`h-${i}`}
            x1="0"
            y1={`${i * 10}%`}
            x2="100%"
            y2={`${i * 10}%`}
            stroke="#ff0000"
            strokeWidth="0.5"
          />
        ))}
        {[...Array(10)].map((_, i) => (
          <line
            key={`v-${i}`}
            x1={`${i * 10}%`}
            y1="0"
            x2={`${i * 10}%`}
            y2="100%"
            stroke="#ff0000"
            strokeWidth="0.5"
          />
        ))}
      </svg>

      <AnimatePresence>
        {anomalies.map(anomaly => {
          const typeInfo = ANOMALY_TYPES[anomaly.type];
          const Icon = typeInfo.icon;
          const age = (Date.now() - anomaly.timestamp) / 10000;
          
          return (
            <motion.div
              key={anomaly.id}
              className="absolute pointer-events-none"
              style={{
                left: `${anomaly.x}%`,
                top: `${anomaly.y}%`,
                transform: 'translate(-50%, -50%)',
              }}
              initial={{ scale: 0, opacity: 0 }}
              animate={{ 
                scale: [1, 1.2, 1],
                opacity: 1 - age,
              }}
              exit={{ scale: 0, opacity: 0 }}
              transition={{ duration: 0.3 }}
            >
              <motion.div
                className="absolute inset-0 -m-8"
                style={{
                  background: `radial-gradient(circle, ${typeInfo.color}22 0%, transparent 70%)`,
                }}
                animate={{
                  scale: [1, 1.5, 1],
                  opacity: [0.5, 0.2, 0.5],
                }}
                transition={{ repeat: Infinity, duration: 2 }}
              />
              
              <div 
                className="relative w-8 h-8 rounded-full flex items-center justify-center"
                style={{
                  background: `radial-gradient(circle, ${typeInfo.color}44 0%, ${typeInfo.color}11 100%)`,
                  boxShadow: `0 0 20px ${typeInfo.color}66`,
                  border: `1px solid ${typeInfo.color}88`,
                }}
              >
                <Icon 
                  className="w-4 h-4"
                  style={{ color: typeInfo.color }}
                />
              </div>

              {anomaly.severity === 'high' && (
                <motion.div
                  className="absolute w-16 h-16 rounded-full border-2"
                  style={{ 
                    borderColor: typeInfo.color,
                    left: '50%',
                    top: '50%',
                    transform: 'translate(-50%, -50%)',
                  }}
                  animate={{ 
                    scale: [1, 2],
                    opacity: [0.8, 0],
                  }}
                  transition={{ repeat: Infinity, duration: 1 }}
                />
              )}
            </motion.div>
          );
        })}
      </AnimatePresence>

      <div className="absolute bottom-2 left-2 right-2 max-h-20 overflow-y-auto space-y-1">
        {anomalies.slice(-3).reverse().map(anomaly => {
          const typeInfo = ANOMALY_TYPES[anomaly.type];
          return (
            <motion.div
              key={anomaly.id}
              initial={{ opacity: 0, x: -20 }}
              animate={{ opacity: 1, x: 0 }}
              className="flex items-center gap-2 text-[9px] font-mono px-2 py-1 rounded"
              style={{
                background: `${typeInfo.color}11`,
                borderLeft: `2px solid ${typeInfo.color}`,
              }}
            >
              <span style={{ color: typeInfo.color }}>{typeInfo.name}</span>
              <span className="text-gray-500">|</span>
              <span className="text-gray-400">{anomaly.message}</span>
              <span className={`ml-auto uppercase ${
                anomaly.severity === 'high' ? 'text-red-500' :
                anomaly.severity === 'medium' ? 'text-yellow-500' :
                'text-green-500'
              }`}>
                {anomaly.severity}
              </span>
            </motion.div>
          );
        })}
      </div>
    </div>
  );
}
