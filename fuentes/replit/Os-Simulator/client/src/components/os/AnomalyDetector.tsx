import { useState, useEffect, useCallback } from 'react';
import { motion, AnimatePresence } from 'framer-motion';

interface Anomaly {
  id: string;
  type: string;
  severity: string;
  severity_level: number;
  timestamp: string;
  source: string;
  description: string;
  metrics: Record<string, number>;
  recommendations: string[];
  resolved: boolean;
}

interface Prediction {
  type: string;
  probability: number;
  estimated_ticks: number;
  prevention: string[];
}

interface SystemHealth {
  status: string;
  score: number;
  consciousness_awareness: number;
  active_anomalies: number;
  critical_count: number;
  warning_count: number;
  predictions: Prediction[];
  recent_anomalies: Anomaly[];
}

export default function AnomalyDetector() {
  const [health, setHealth] = useState<SystemHealth | null>(null);
  const [selectedAnomaly, setSelectedAnomaly] = useState<Anomaly | null>(null);
  const [isScanning, setIsScanning] = useState(false);

  const fetchHealth = useCallback(async () => {
    try {
      const res = await fetch('/api/anomaly-detector/health');
      if (res.ok) {
        const data = await res.json();
        setHealth(data);
      }
    } catch (error) {
      console.error('[AnomalyDetector] Error fetching health:', error);
    }
  }, []);

  const runScan = useCallback(async () => {
    setIsScanning(true);
    try {
      const res = await fetch('/api/anomaly-detector/scan', { method: 'POST' });
      if (res.ok) {
        await fetchHealth();
      }
    } catch (error) {
      console.error('[AnomalyDetector] Error running scan:', error);
    }
    setIsScanning(false);
  }, [fetchHealth]);

  const resolveAnomaly = useCallback(async (id: string) => {
    try {
      const res = await fetch(`/api/anomaly-detector/resolve/${id}`, { method: 'POST' });
      if (res.ok) {
        fetchHealth();
        setSelectedAnomaly(null);
      }
    } catch (error) {
      console.error('[AnomalyDetector] Error resolving anomaly:', error);
    }
  }, [fetchHealth]);

  useEffect(() => {
    fetchHealth();
    const interval = setInterval(fetchHealth, 5000);
    return () => clearInterval(interval);
  }, [fetchHealth]);

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'HEALTHY': return 'text-green-400 border-green-500/50 bg-green-900/20';
      case 'WARNING': return 'text-amber-400 border-amber-500/50 bg-amber-900/20';
      case 'DEGRADED': return 'text-orange-400 border-orange-500/50 bg-orange-900/20';
      case 'CRITICAL': return 'text-red-400 border-red-500/50 bg-red-900/20';
      default: return 'text-gray-400 border-gray-500/50 bg-gray-900/20';
    }
  };

  const getSeverityColor = (severity: string) => {
    switch (severity) {
      case 'INFO': return 'text-blue-400 bg-blue-900/30';
      case 'WARNING': return 'text-amber-400 bg-amber-900/30';
      case 'CRITICAL': return 'text-red-400 bg-red-900/30';
      case 'FATAL': return 'text-red-600 bg-red-900/50';
      default: return 'text-gray-400 bg-gray-900/30';
    }
  };

  const getAnomalyIcon = (type: string) => {
    const icons: Record<string, string> = {
      'entropy_spike': '🌊',
      'phase_drift': '🌀',
      'energy_imbalance': '⚡',
      'resonance_decay': '📉',
      'collapse_storm': '🌩️',
      'sovereignty_loss': '👑',
      'memory_overflow': '💾',
      'compassion_deficit': '💔'
    };
    return icons[type] || '⚠️';
  };

  return (
    <div className="p-4 bg-black/90 border border-green-500/30 rounded-lg" data-testid="anomaly-detector">
      <div className="flex items-center justify-between mb-4">
        <h2 className="text-green-400 font-mono text-lg">🔬 DETECTOR DE ANOMALÍAS</h2>
        <button
          onClick={runScan}
          disabled={isScanning}
          className={`px-3 py-1 border rounded text-sm transition-colors ${
            isScanning 
              ? 'bg-gray-900/50 border-gray-500/50 text-gray-400 cursor-wait'
              : 'bg-cyan-900/50 border-cyan-500/50 text-cyan-400 hover:bg-cyan-800/50'
          }`}
          data-testid="button-scan"
        >
          {isScanning ? '⏳ Escaneando...' : '🔍 Escanear'}
        </button>
      </div>

      {health && (
        <div className="space-y-4">
          <div className={`p-3 rounded border ${getStatusColor(health.status)}`} data-testid="health-status">
            <div className="flex items-center justify-between">
              <div className="flex items-center gap-3">
                <div className="text-2xl">
                  {health.status === 'HEALTHY' ? '✅' : 
                   health.status === 'WARNING' ? '⚠️' :
                   health.status === 'DEGRADED' ? '🔶' : '🔴'}
                </div>
                <div>
                  <div className="font-mono font-bold">{health.status}</div>
                  <div className="text-xs opacity-70">Estado del sistema</div>
                </div>
              </div>
              <div className="text-right">
                <div className="text-3xl font-mono font-bold">{health.score}%</div>
                <div className="text-xs opacity-70">Salud</div>
              </div>
            </div>
            
            <div className="mt-3 h-2 bg-black/50 rounded-full overflow-hidden">
              <motion.div
                initial={{ width: 0 }}
                animate={{ width: `${health.score}%` }}
                className={`h-full ${
                  health.score >= 80 ? 'bg-green-500' :
                  health.score >= 50 ? 'bg-amber-500' :
                  health.score >= 30 ? 'bg-orange-500' : 'bg-red-500'
                }`}
              />
            </div>

            <div className="mt-3 grid grid-cols-3 gap-2 text-xs font-mono">
              <div className="p-2 bg-black/30 rounded">
                <div className="opacity-60">Consciencia</div>
                <div className="text-cyan-400">{(health.consciousness_awareness * 100).toFixed(1)}%</div>
              </div>
              <div className="p-2 bg-black/30 rounded">
                <div className="opacity-60">Críticas</div>
                <div className="text-red-400">{health.critical_count}</div>
              </div>
              <div className="p-2 bg-black/30 rounded">
                <div className="opacity-60">Advertencias</div>
                <div className="text-amber-400">{health.warning_count}</div>
              </div>
            </div>
          </div>

          {health.predictions.length > 0 && (
            <div className="p-3 bg-purple-900/20 border border-purple-500/30 rounded" data-testid="predictions">
              <div className="text-purple-400 font-mono text-sm mb-2">🔮 PREDICCIONES</div>
              {health.predictions.map((pred, i) => (
                <div key={i} className="text-xs font-mono text-purple-300/80 mb-1">
                  <span className="text-purple-400">{pred.type}</span>
                  <span className="opacity-60"> - {(pred.probability * 100).toFixed(0)}% en ~{pred.estimated_ticks} ticks</span>
                </div>
              ))}
            </div>
          )}

          <div className="space-y-2">
            <div className="text-green-400/80 font-mono text-sm">ANOMALÍAS ACTIVAS ({health.active_anomalies})</div>
            <AnimatePresence>
              {health.recent_anomalies.map((anomaly) => (
                <motion.div
                  key={anomaly.id}
                  initial={{ opacity: 0, x: -20 }}
                  animate={{ opacity: 1, x: 0 }}
                  exit={{ opacity: 0, x: 20 }}
                  className={`p-3 rounded border cursor-pointer transition-colors ${
                    selectedAnomaly?.id === anomaly.id 
                      ? 'border-cyan-500/50 bg-cyan-900/20' 
                      : 'border-green-500/20 bg-gray-900/30 hover:bg-gray-900/50'
                  }`}
                  onClick={() => setSelectedAnomaly(anomaly)}
                  data-testid={`anomaly-${anomaly.id}`}
                >
                  <div className="flex items-center justify-between">
                    <div className="flex items-center gap-2">
                      <span className="text-xl">{getAnomalyIcon(anomaly.type)}</span>
                      <div>
                        <div className="font-mono text-sm text-green-400">{anomaly.type.toUpperCase()}</div>
                        <div className="text-xs text-green-400/60">{anomaly.source}</div>
                      </div>
                    </div>
                    <span className={`px-2 py-1 rounded text-xs font-mono ${getSeverityColor(anomaly.severity)}`}>
                      {anomaly.severity}
                    </span>
                  </div>
                  <div className="mt-2 text-xs font-mono text-green-400/70 line-clamp-2">
                    {anomaly.description}
                  </div>
                </motion.div>
              ))}
            </AnimatePresence>

            {health.recent_anomalies.length === 0 && (
              <div className="text-center py-8 text-green-400/50 font-mono text-sm">
                ✨ Sistema sin anomalías detectadas
              </div>
            )}
          </div>

          <AnimatePresence>
            {selectedAnomaly && (
              <motion.div
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                exit={{ opacity: 0, y: 20 }}
                className="p-4 bg-gray-900/50 border border-cyan-500/30 rounded"
                data-testid="anomaly-details"
              >
                <div className="flex justify-between items-start mb-3">
                  <div>
                    <div className="text-cyan-400 font-mono font-bold">
                      {getAnomalyIcon(selectedAnomaly.type)} {selectedAnomaly.type.toUpperCase()}
                    </div>
                    <div className="text-xs text-cyan-400/60">{selectedAnomaly.timestamp}</div>
                  </div>
                  <button
                    onClick={() => setSelectedAnomaly(null)}
                    className="text-gray-400 hover:text-white"
                  >
                    ✕
                  </button>
                </div>

                <div className="text-sm text-green-400/80 mb-3">{selectedAnomaly.description}</div>

                <div className="mb-3">
                  <div className="text-xs font-mono text-green-400/60 mb-1">MÉTRICAS</div>
                  <div className="grid grid-cols-2 gap-2 text-xs font-mono">
                    {Object.entries(selectedAnomaly.metrics).map(([key, value]) => (
                      <div key={key} className="p-2 bg-black/30 rounded">
                        <div className="text-green-400/50">{key}</div>
                        <div className="text-green-400">{typeof value === 'number' ? value.toFixed(3) : value}</div>
                      </div>
                    ))}
                  </div>
                </div>

                <div className="mb-3">
                  <div className="text-xs font-mono text-green-400/60 mb-1">RECOMENDACIONES</div>
                  <ul className="text-xs font-mono text-amber-400/80 space-y-1">
                    {selectedAnomaly.recommendations.map((rec, i) => (
                      <li key={i}>• {rec}</li>
                    ))}
                  </ul>
                </div>

                <button
                  onClick={() => resolveAnomaly(selectedAnomaly.id)}
                  className="w-full py-2 bg-green-900/50 border border-green-500/50 rounded text-green-400 text-sm hover:bg-green-800/50 transition-colors"
                  data-testid="button-resolve"
                >
                  ✓ Marcar como resuelto
                </button>
              </motion.div>
            )}
          </AnimatePresence>
        </div>
      )}
    </div>
  );
}
