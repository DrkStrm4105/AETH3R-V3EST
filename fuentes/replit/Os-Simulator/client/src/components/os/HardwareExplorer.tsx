import { useState, useEffect, useCallback } from 'react';
import { motion, AnimatePresence } from 'framer-motion';

interface HardwareNode {
  id: string;
  role: string;
  mode: number;
  seed: number;
  stability: number;
  accessibility: number;
  efficiency: number;
  fitness_score: number;
  metabolic_score: number;
  resilience_score: number;
  colonized: boolean;
  colonization_time: string | null;
  relations: string[];
}

interface SelfNode {
  id: string;
  invariants: string[];
  energy_budget: number;
  phase: string;
  history_hash: string;
  history_entries_count: number;
}

interface HomeostasisStatus {
  status: string;
  homeostasis_score: number;
  colonized_nodes: number;
  energy_budget: number;
  metabolic_primary: string;
  metabolic_secondary: string[];
  can_expand: boolean;
  needs_degradation: boolean;
}

interface ColonizationOrder {
  id: string;
  role: string;
  fitness_score: number;
  metabolic_score: number;
  is_metabolic_primary: boolean;
  is_metabolic_secondary: boolean;
  can_colonize: boolean;
  colonized: boolean;
}

interface ExplorerStatus {
  self: SelfNode;
  nodes: Record<string, HardwareNode>;
  colonization_order: ColonizationOrder[];
  homeostasis: HomeostasisStatus;
  metabolic_cores: {
    primary: string;
    secondary: string[];
  };
}

const ROLE_COLORS: Record<string, string> = {
  compute: 'text-blue-400 border-blue-500',
  memory: 'text-purple-400 border-purple-500',
  storage: 'text-amber-400 border-amber-500',
  network: 'text-green-400 border-green-500',
  scheduler: 'text-cyan-400 border-cyan-500',
  cache: 'text-pink-400 border-pink-500'
};

const ROLE_ICONS: Record<string, string> = {
  compute: '⚡',
  memory: '🧠',
  storage: '💾',
  network: '🌐',
  scheduler: '⏰',
  cache: '📦'
};

export default function HardwareExplorer() {
  const [status, setStatus] = useState<ExplorerStatus | null>(null);
  const [loading, setLoading] = useState(false);
  const [selectedNode, setSelectedNode] = useState<string | null>(null);

  const fetchStatus = useCallback(async () => {
    try {
      const res = await fetch('/api/hardware-explorer/status');
      if (res.ok) {
        const data = await res.json();
        setStatus(data);
      }
    } catch (error) {
      console.error('[HardwareExplorer] Error:', error);
    }
  }, []);

  const colonizeNode = async (nodeId: string) => {
    setLoading(true);
    try {
      const res = await fetch('/api/hardware-explorer/colonize', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ node_id: nodeId })
      });
      if (res.ok) {
        fetchStatus();
      }
    } finally {
      setLoading(false);
    }
  };

  const decolonizeNode = async (nodeId: string) => {
    setLoading(true);
    try {
      const res = await fetch('/api/hardware-explorer/decolonize', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ node_id: nodeId })
      });
      if (res.ok) {
        fetchStatus();
      }
    } finally {
      setLoading(false);
    }
  };

  const executeDegradation = async () => {
    setLoading(true);
    try {
      const res = await fetch('/api/hardware-explorer/degrade', {
        method: 'POST'
      });
      if (res.ok) {
        fetchStatus();
      }
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchStatus();
    const interval = setInterval(fetchStatus, 10000);
    return () => clearInterval(interval);
  }, [fetchStatus]);

  if (!status) {
    return (
      <div className="p-4 bg-black/90 border border-green-500/30 rounded-lg font-mono">
        <div className="text-green-400 animate-pulse">Escaneando hardware...</div>
      </div>
    );
  }

  const getHomeostasisColor = (s: string) => {
    if (s === 'HEALTHY') return 'text-green-400 border-green-500';
    if (s === 'DEGRADED') return 'text-amber-400 border-amber-500';
    return 'text-red-400 border-red-500';
  };

  return (
    <div className="p-4 bg-black/90 border border-green-500/30 rounded-lg font-mono" data-testid="hardware-explorer">
      <div className="flex items-center justify-between mb-4">
        <h2 className="text-green-400 text-lg">🌱 HARDWARE EXPLORER</h2>
        <div className="flex items-center gap-2">
          <span className="text-xs text-green-400/60">SELF: {status.self.phase}</span>
          <button
            onClick={fetchStatus}
            className="px-2 py-1 text-xs bg-green-900/30 border border-green-500/30 rounded text-green-400 hover:bg-green-800/30"
            data-testid="refresh-scan"
          >
            ↻
          </button>
        </div>
      </div>

      <div className="grid grid-cols-2 gap-4 mb-4">
        <div className={`p-3 rounded border ${getHomeostasisColor(status.homeostasis.status)}`}>
          <div className="text-xs opacity-60 mb-1">HOMEOSTASIS</div>
          <div className="text-xl">{status.homeostasis.status}</div>
          <div className="text-xs mt-1">
            Score: {(status.homeostasis.homeostasis_score * 100).toFixed(0)}%
          </div>
        </div>
        
        <div className="p-3 rounded border border-cyan-500/30">
          <div className="text-xs text-cyan-400/60 mb-1">ENERGY BUDGET</div>
          <div className="w-full bg-gray-800 rounded-full h-4">
            <motion.div
              className="bg-cyan-500 h-4 rounded-full"
              initial={{ width: 0 }}
              animate={{ width: `${status.self.energy_budget * 100}%` }}
            />
          </div>
          <div className="text-xs text-cyan-400 mt-1">
            {(status.self.energy_budget * 100).toFixed(0)}% disponible
          </div>
        </div>
      </div>

      <div className="mb-4 p-3 bg-gray-900/50 rounded border border-green-500/20">
        <div className="text-xs text-green-400/80 mb-2">NÚCLEOS METABÓLICOS</div>
        <div className="flex items-center gap-2 flex-wrap">
          <span className="px-2 py-1 bg-cyan-900/50 border border-cyan-500/50 rounded text-cyan-400 text-xs">
            ⭐ {status.metabolic_cores.primary} (Primario)
          </span>
          {status.metabolic_cores.secondary.map(sec => (
            <span key={sec} className="px-2 py-1 bg-green-900/30 border border-green-500/30 rounded text-green-400 text-xs">
              ◆ {sec}
            </span>
          ))}
        </div>
      </div>

      <div className="mb-4">
        <div className="text-xs text-green-400/80 mb-2">NODOS HARDWARE (ordenados por fitness)</div>
        <div className="space-y-2 max-h-48 overflow-y-auto scrollbar-thin scrollbar-thumb-green-500/30">
          {status.colonization_order.map(node => (
            <motion.div
              key={node.id}
              className={`p-2 rounded border cursor-pointer transition-all ${
                node.colonized 
                  ? 'bg-green-900/30 border-green-500/50' 
                  : 'bg-gray-900/30 border-gray-700 hover:border-green-500/30'
              } ${selectedNode === node.id ? 'ring-1 ring-green-500' : ''}`}
              onClick={() => setSelectedNode(selectedNode === node.id ? null : node.id)}
              whileHover={{ scale: 1.01 }}
            >
              <div className="flex items-center justify-between">
                <div className="flex items-center gap-2">
                  <span className={`text-lg ${ROLE_COLORS[node.role] || 'text-gray-400'}`}>
                    {ROLE_ICONS[node.role] || '●'}
                  </span>
                  <span className={`text-sm ${node.colonized ? 'text-green-400' : 'text-gray-400'}`}>
                    {node.id}
                  </span>
                  {node.is_metabolic_primary && (
                    <span className="px-1 bg-cyan-900/50 text-cyan-400 text-[10px] rounded">PRIMARY</span>
                  )}
                  {node.is_metabolic_secondary && (
                    <span className="px-1 bg-green-900/50 text-green-400 text-[10px] rounded">SECONDARY</span>
                  )}
                </div>
                <div className="flex items-center gap-2 text-xs">
                  <span className="text-gray-500">fitness:</span>
                  <span className={node.fitness_score > 0.5 ? 'text-green-400' : 'text-amber-400'}>
                    {(node.fitness_score * 100).toFixed(0)}%
                  </span>
                  {node.colonized ? (
                    <button
                      onClick={(e) => { e.stopPropagation(); decolonizeNode(node.id); }}
                      disabled={loading}
                      className="px-2 py-0.5 bg-red-900/30 border border-red-500/30 rounded text-red-400 hover:bg-red-800/30 text-[10px]"
                      data-testid={`decolonize-${node.id}`}
                    >
                      DECOLONIZE
                    </button>
                  ) : node.can_colonize ? (
                    <button
                      onClick={(e) => { e.stopPropagation(); colonizeNode(node.id); }}
                      disabled={loading}
                      className="px-2 py-0.5 bg-green-900/30 border border-green-500/30 rounded text-green-400 hover:bg-green-800/30 text-[10px]"
                      data-testid={`colonize-${node.id}`}
                    >
                      COLONIZE
                    </button>
                  ) : (
                    <span className="text-gray-600 text-[10px]">LOW FITNESS</span>
                  )}
                </div>
              </div>
              
              <AnimatePresence>
                {selectedNode === node.id && status.nodes[node.id] && (
                  <motion.div
                    initial={{ opacity: 0, height: 0 }}
                    animate={{ opacity: 1, height: 'auto' }}
                    exit={{ opacity: 0, height: 0 }}
                    className="mt-2 pt-2 border-t border-green-500/20 grid grid-cols-3 gap-2 text-[10px]"
                  >
                    <div>
                      <span className="text-green-400/60">Stability:</span>
                      <span className="ml-1 text-green-400">{(status.nodes[node.id].stability * 100).toFixed(0)}%</span>
                    </div>
                    <div>
                      <span className="text-green-400/60">Accessibility:</span>
                      <span className="ml-1 text-green-400">{(status.nodes[node.id].accessibility * 100).toFixed(0)}%</span>
                    </div>
                    <div>
                      <span className="text-green-400/60">Efficiency:</span>
                      <span className="ml-1 text-green-400">{(status.nodes[node.id].efficiency * 100).toFixed(0)}%</span>
                    </div>
                    <div>
                      <span className="text-cyan-400/60">Metabolic:</span>
                      <span className="ml-1 text-cyan-400">{node.metabolic_score.toFixed(2)}</span>
                    </div>
                    <div className="col-span-2">
                      <span className="text-gray-500">Relations:</span>
                      <span className="ml-1 text-gray-400">{status.nodes[node.id].relations.join(', ')}</span>
                    </div>
                  </motion.div>
                )}
              </AnimatePresence>
            </motion.div>
          ))}
        </div>
      </div>

      {status.homeostasis.needs_degradation && (
        <motion.div
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          className="p-3 bg-red-900/20 border border-red-500/30 rounded mb-4"
        >
          <div className="flex items-center justify-between">
            <div>
              <div className="text-red-400 text-sm">⚠️ Sistema necesita degradación</div>
              <div className="text-red-400/60 text-xs">Energía baja - se recomienda liberar nodos</div>
            </div>
            <button
              onClick={executeDegradation}
              disabled={loading}
              className="px-3 py-1 bg-red-900/50 border border-red-500/50 rounded text-red-400 hover:bg-red-800/50 text-sm"
              data-testid="execute-degradation"
            >
              Ejecutar Degradación
            </button>
          </div>
        </motion.div>
      )}

      <div className="p-3 bg-purple-900/20 border border-purple-500/20 rounded">
        <div className="flex items-center justify-between mb-2">
          <span className="text-purple-400 text-sm">NODO SELF - Identidad</span>
          <span className="text-purple-400/60 text-xs">hash: {status.self.history_hash.slice(0, 12)}...</span>
        </div>
        <div className="text-[10px] text-purple-400/60 space-y-1">
          {status.self.invariants.slice(0, 3).map((inv, i) => (
            <div key={i}>• {inv.replace(/_/g, ' ')}</div>
          ))}
        </div>
      </div>
    </div>
  );
}
