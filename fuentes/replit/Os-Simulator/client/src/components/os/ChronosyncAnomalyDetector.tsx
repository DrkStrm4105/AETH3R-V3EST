import { useState, useEffect } from "react";
import { motion, AnimatePresence } from "framer-motion";
import { useQuery } from "@tanstack/react-query";
import { AlertTriangle, Clock, Activity, Shield } from "lucide-react";
import { Button } from "@/components/ui/button";

interface Anomaly {
  id: string;
  type: "desync" | "paradox" | "drift" | "collapse";
  severity: "low" | "medium" | "high" | "critical";
  timestamp: number;
  description: string;
  resolved: boolean;
}

export function ChronosyncAnomalyDetector() {
  const [anomalies, setAnomalies] = useState<Anomaly[]>([]);
  const [alertActive, setAlertActive] = useState(false);

  const { data: kronosStatus } = useQuery({
    queryKey: ["chronosync-anomaly"],
    queryFn: () => fetch("/api/kronos/tick").then(r => r.json()).catch(() => ({})),
    refetchInterval: 1000,
  });

  useEffect(() => {
    const checkForAnomalies = () => {
      if (!kronosStatus) return;
      
      const syncFactor = kronosStatus.sync_factor || 1;
      const phase = kronosStatus.phase_name || "UNKNOWN";
      
      if (syncFactor < 0.3 && Math.random() > 0.7) {
        const newAnomaly: Anomaly = {
          id: `anomaly-${Date.now()}`,
          type: Math.random() > 0.5 ? "desync" : "drift",
          severity: syncFactor < 0.1 ? "critical" : syncFactor < 0.2 ? "high" : "medium",
          timestamp: Date.now(),
          description: `Temporal ${syncFactor < 0.2 ? 'critical' : 'minor'} desynchronization detected in phase ${phase}`,
          resolved: false,
        };
        
        setAnomalies(prev => [newAnomaly, ...prev].slice(0, 10));
        setAlertActive(true);
        
        setTimeout(() => setAlertActive(false), 3000);
      }
      
      if (phase === "PORTAL" && Math.random() > 0.9) {
        const newAnomaly: Anomaly = {
          id: `paradox-${Date.now()}`,
          type: "paradox",
          severity: "high",
          timestamp: Date.now(),
          description: "Temporal paradox potential detected during PORTAL phase",
          resolved: false,
        };
        setAnomalies(prev => [newAnomaly, ...prev].slice(0, 10));
      }
    };
    
    checkForAnomalies();
  }, [kronosStatus]);

  const resolveAnomaly = (id: string) => {
    setAnomalies(prev => prev.map(a => 
      a.id === id ? { ...a, resolved: true } : a
    ));
  };

  const severityColors: Record<string, { bg: string; text: string; border: string }> = {
    low: { bg: "bg-blue-900/30", text: "text-blue-400", border: "border-blue-700" },
    medium: { bg: "bg-yellow-900/30", text: "text-yellow-400", border: "border-yellow-700" },
    high: { bg: "bg-orange-900/30", text: "text-orange-400", border: "border-orange-700" },
    critical: { bg: "bg-red-900/30", text: "text-red-400", border: "border-red-700" },
  };

  const typeIcons: Record<string, string> = {
    desync: "⟳",
    paradox: "∞",
    drift: "↝",
    collapse: "◉",
  };

  const activeAnomalies = anomalies.filter(a => !a.resolved);

  return (
    <motion.div 
      className={`bg-gray-900/80 rounded-lg border p-4 transition-all duration-300 ${
        alertActive ? 'border-red-500 shadow-lg shadow-red-500/20' : 'border-orange-800/50'
      }`}
      initial={{ opacity: 0 }}
      animate={{ opacity: 1 }}
      data-testid="chronosync-anomaly-detector"
    >
      <div className="flex items-center justify-between mb-3">
        <div className="flex items-center gap-2">
          <Clock className={`w-4 h-4 ${alertActive ? 'text-red-400 animate-pulse' : 'text-orange-400'}`} />
          <span className="text-sm text-orange-400 font-mono">CHRONOSYNC ANOMALY DETECTOR</span>
        </div>
        <div className="flex items-center gap-2">
          {alertActive && (
            <motion.div
              initial={{ scale: 0 }}
              animate={{ scale: 1 }}
              className="flex items-center gap-1 text-red-400 text-xs"
            >
              <AlertTriangle className="w-3 h-3 animate-pulse" />
              ALERT
            </motion.div>
          )}
          <span className="text-xs text-gray-500">
            {activeAnomalies.length} active
          </span>
        </div>
      </div>

      <div className="grid grid-cols-4 gap-2 mb-3">
        <div className="bg-black/30 p-2 rounded text-center">
          <Activity className="w-3 h-3 mx-auto text-green-400 mb-1" />
          <span className="text-xs text-gray-400">Sync</span>
          <div className="text-green-400 text-sm">
            {((kronosStatus?.sync_factor || 1) * 100).toFixed(0)}%
          </div>
        </div>
        <div className="bg-black/30 p-2 rounded text-center">
          <span className="text-lg">{typeIcons.desync}</span>
          <span className="text-xs text-gray-400 block">Desync</span>
          <div className="text-cyan-400 text-sm">
            {anomalies.filter(a => a.type === "desync").length}
          </div>
        </div>
        <div className="bg-black/30 p-2 rounded text-center">
          <span className="text-lg">{typeIcons.paradox}</span>
          <span className="text-xs text-gray-400 block">Paradox</span>
          <div className="text-purple-400 text-sm">
            {anomalies.filter(a => a.type === "paradox").length}
          </div>
        </div>
        <div className="bg-black/30 p-2 rounded text-center">
          <Shield className="w-3 h-3 mx-auto text-green-400 mb-1" />
          <span className="text-xs text-gray-400">Resolved</span>
          <div className="text-green-400 text-sm">
            {anomalies.filter(a => a.resolved).length}
          </div>
        </div>
      </div>

      <div className="space-y-2 max-h-48 overflow-y-auto">
        <AnimatePresence>
          {anomalies.slice(0, 5).map((anomaly) => {
            const colors = severityColors[anomaly.severity];
            return (
              <motion.div
                key={anomaly.id}
                initial={{ opacity: 0, x: -20 }}
                animate={{ opacity: anomaly.resolved ? 0.5 : 1, x: 0 }}
                exit={{ opacity: 0, x: 20 }}
                className={`${colors.bg} border ${colors.border} rounded p-2 text-xs ${anomaly.resolved ? 'opacity-50' : ''}`}
              >
                <div className="flex items-center justify-between">
                  <div className="flex items-center gap-2">
                    <span className="text-lg">{typeIcons[anomaly.type]}</span>
                    <span className={colors.text}>{anomaly.type.toUpperCase()}</span>
                    <span className="text-gray-500">
                      {new Date(anomaly.timestamp).toLocaleTimeString()}
                    </span>
                  </div>
                  {!anomaly.resolved && (
                    <Button
                      size="sm"
                      variant="ghost"
                      onClick={() => resolveAnomaly(anomaly.id)}
                      className="h-5 px-2 text-xs"
                      data-testid={`btn-resolve-${anomaly.id}`}
                    >
                      Resolve
                    </Button>
                  )}
                </div>
                <p className="text-gray-400 mt-1 truncate">{anomaly.description}</p>
              </motion.div>
            );
          })}
        </AnimatePresence>
        
        {anomalies.length === 0 && (
          <div className="text-center py-4 text-gray-500 text-sm">
            No temporal anomalies detected
          </div>
        )}
      </div>
    </motion.div>
  );
}
