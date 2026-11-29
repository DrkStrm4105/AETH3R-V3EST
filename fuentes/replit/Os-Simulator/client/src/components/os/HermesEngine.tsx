import { useState, useEffect, useCallback } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { 
  Zap, TrendingUp, Activity, GitBranch, 
  Play, RefreshCw, Settings, BarChart3,
  ArrowRight, Circle, Gauge, Briefcase, Diamond, FileText
} from 'lucide-react';
import { Card } from '@/components/ui/card';

interface HermesValue {
  raw: number;
  normalized: number;
  gradient: number;
  volatility: number;
}

interface HermesNode {
  id: string;
  type: string;
  metabolic_centrality: number;
  energy_efficiency: number;
  context_relevance: number;
  relational_degree: number;
  hermes_value: HermesValue;
  connections: string[];
}

interface TransitionPath {
  source: string;
  target: string;
  hermes_value: number;
  energy_cost: number;
  expected_benefit: number;
  net_value: number;
  confidence: number;
}

interface FlowRecommendation {
  paths: TransitionPath[];
  total_value: number;
  estimated_energy_savings: number;
  priority: string;
  rationale: string;
}

interface HermesStatus {
  engine: string;
  version: string;
  flow_state: string;
  optimization_cycles: number;
  nodes_tracked: number;
  context: {
    energy_level: number;
    operative_mode: string;
    stress_level: number;
    active_flows: number;
  };
  cumulative: {
    total_value_generated: number;
    total_energy_optimized: number;
    transitions_processed: number;
  };
  nodes: Record<string, HermesNode>;
}

interface OptimizationResult {
  success: boolean;
  cycle: number;
  flow_state: string;
  node_ranking: Array<{node: string} & HermesValue>;
  recommendation: FlowRecommendation;
  cumulative: {
    total_value_generated: number;
    total_energy_optimized: number;
  };
}

const FLOW_STATE_COLORS: Record<string, string> = {
  stagnant: 'text-gray-500',
  flowing: 'text-blue-400',
  optimal: 'text-green-400',
  saturated: 'text-yellow-400'
};

const MODE_ICONS: Record<string, string> = {
  survival: '🛡️',
  efficiency: '⚡',
  growth: '🌱',
  generosity: '💝'
};

export function HermesEngine() {
  const [status, setStatus] = useState<HermesStatus | null>(null);
  const [lastOptimization, setLastOptimization] = useState<OptimizationResult | null>(null);
  const [isOptimizing, setIsOptimizing] = useState(false);
  const [selectedMode, setSelectedMode] = useState('efficiency');
  const [energyLevel, setEnergyLevel] = useState(1.0);
  const [autoOptimize, setAutoOptimize] = useState(false);
  const [activeTab, setActiveTab] = useState<'overview' | 'nodes' | 'flows' | 'finance'>('overview');
  const [financialStatus, setFinancialStatus] = useState<any>(null);
  const [patents, setPatents] = useState<any[]>([]);
  const [crystals, setCrystals] = useState<any[]>([]);

  const fetchStatus = useCallback(async () => {
    try {
      const res = await fetch('/api/hermes/status');
      if (res.ok) {
        const data = await res.json();
        setStatus(data);
      }
    } catch (error) {
      console.error('Error fetching HERMES status:', error);
    }
  }, []);

  const runOptimization = useCallback(async () => {
    setIsOptimizing(true);
    try {
      const res = await fetch('/api/hermes/optimize', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({})
      });
      if (res.ok) {
        const data = await res.json();
        setLastOptimization(data);
        await fetchStatus();
      }
    } catch (error) {
      console.error('Error running optimization:', error);
    } finally {
      setIsOptimizing(false);
    }
  }, [fetchStatus]);

  const updateContext = useCallback(async (mode: string, energy: number) => {
    try {
      await fetch('/api/hermes/context', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ mode, energy })
      });
      await fetchStatus();
    } catch (error) {
      console.error('Error updating context:', error);
    }
  }, [fetchStatus]);

  const fetchFinancialData = useCallback(async () => {
    try {
      const [statusRes, patentsRes, crystalsRes] = await Promise.all([
        fetch('/api/hermes/financial/status'),
        fetch('/api/hermes/patents'),
        fetch('/api/hermes/crystals')
      ]);
      
      if (statusRes.ok) {
        const data = await statusRes.json();
        setFinancialStatus(data);
      }
      if (patentsRes.ok) {
        const data = await patentsRes.json();
        setPatents(data.patents || []);
      }
      if (crystalsRes.ok) {
        const data = await crystalsRes.json();
        setCrystals(data.crystals || []);
      }
    } catch (error) {
      console.error('Error fetching financial data:', error);
    }
  }, []);

  useEffect(() => {
    fetchStatus();
    fetchFinancialData();
  }, [fetchStatus, fetchFinancialData]);

  useEffect(() => {
    if (autoOptimize) {
      const interval = setInterval(runOptimization, 3000);
      return () => clearInterval(interval);
    }
  }, [autoOptimize, runOptimization]);

  const handleModeChange = (mode: string) => {
    setSelectedMode(mode);
    updateContext(mode, energyLevel);
  };

  const handleEnergyChange = (energy: number) => {
    setEnergyLevel(energy);
    updateContext(selectedMode, energy);
  };

  if (!status) {
    return (
      <Card className="p-4 bg-black/80 border-amber-500/30">
        <div className="flex items-center gap-2 text-amber-400">
          <RefreshCw className="w-4 h-4 animate-spin" />
          <span className="font-mono text-sm">Inicializando HERMES...</span>
        </div>
      </Card>
    );
  }

  const flowColor = FLOW_STATE_COLORS[status.flow_state] || 'text-gray-400';

  return (
    <div className="space-y-4">
      <Card className="p-4 bg-gradient-to-br from-amber-900/20 to-orange-900/20 border-amber-500/30">
        <div className="flex items-center justify-between mb-4">
          <div className="flex items-center gap-3">
            <motion.div
              animate={{ rotate: isOptimizing ? 360 : 0 }}
              transition={{ duration: 2, repeat: isOptimizing ? Infinity : 0, ease: 'linear' }}
            >
              <Zap className="w-6 h-6 text-amber-400" />
            </motion.div>
            <div>
              <h3 className="text-amber-300 font-mono font-bold">HERMES ENGINE</h3>
              <p className="text-amber-500/60 text-xs font-mono">Meta-Optimizador de Flujo de Valor</p>
            </div>
          </div>
          
          <div className="flex items-center gap-2">
            <motion.div 
              className={`px-2 py-1 rounded text-xs font-mono ${flowColor} bg-black/50`}
              animate={{ opacity: [0.7, 1, 0.7] }}
              transition={{ duration: 2, repeat: Infinity }}
            >
              {status.flow_state.toUpperCase()}
            </motion.div>
            <span className="text-amber-400/60 text-xs font-mono">v{status.version}</span>
          </div>
        </div>

        <div className="grid grid-cols-4 gap-3 mb-4">
          <div className="bg-black/40 rounded p-2 text-center">
            <div className="text-amber-400 font-mono text-lg">{status.nodes_tracked}</div>
            <div className="text-amber-500/50 text-[10px] font-mono">NODOS</div>
          </div>
          <div className="bg-black/40 rounded p-2 text-center">
            <div className="text-green-400 font-mono text-lg">{status.cumulative.total_value_generated.toFixed(2)}</div>
            <div className="text-green-500/50 text-[10px] font-mono">VALOR GEN.</div>
          </div>
          <div className="bg-black/40 rounded p-2 text-center">
            <div className="text-cyan-400 font-mono text-lg">{status.cumulative.total_energy_optimized.toFixed(2)}</div>
            <div className="text-cyan-500/50 text-[10px] font-mono">E. OPTIM.</div>
          </div>
          <div className="bg-black/40 rounded p-2 text-center">
            <div className="text-purple-400 font-mono text-lg">{status.optimization_cycles}</div>
            <div className="text-purple-500/50 text-[10px] font-mono">CICLOS</div>
          </div>
        </div>

        <div className="flex gap-2 mb-4">
          {['overview', 'nodes', 'flows', 'finance'].map((tab) => (
            <button
              key={tab}
              onClick={() => setActiveTab(tab as typeof activeTab)}
              className={`px-3 py-1 rounded text-xs font-mono transition-colors ${
                activeTab === tab 
                  ? 'bg-amber-500/30 text-amber-300' 
                  : 'bg-black/30 text-amber-500/50 hover:text-amber-400'
              }`}
              data-testid={`tab-${tab}`}
            >
              {tab.toUpperCase()}
            </button>
          ))}
        </div>

        <AnimatePresence mode="wait">
          {activeTab === 'overview' && (
            <motion.div
              key="overview"
              initial={{ opacity: 0, y: 10 }}
              animate={{ opacity: 1, y: 0 }}
              exit={{ opacity: 0, y: -10 }}
              className="space-y-3"
            >
              <div className="flex items-center gap-4 p-3 bg-black/30 rounded">
                <Settings className="w-4 h-4 text-amber-400" />
                <div className="flex-1">
                  <div className="text-[10px] text-amber-500/60 font-mono mb-1">MODO OPERATIVO</div>
                  <div className="flex gap-2">
                    {['survival', 'efficiency', 'growth', 'generosity'].map((mode) => (
                      <button
                        key={mode}
                        onClick={() => handleModeChange(mode)}
                        className={`px-2 py-1 rounded text-xs font-mono flex items-center gap-1 transition-colors ${
                          status.context.operative_mode === mode
                            ? 'bg-amber-500/30 text-amber-300'
                            : 'bg-black/40 text-amber-500/50 hover:text-amber-400'
                        }`}
                        data-testid={`mode-${mode}`}
                      >
                        <span>{MODE_ICONS[mode]}</span>
                        <span>{mode}</span>
                      </button>
                    ))}
                  </div>
                </div>
              </div>

              <div className="flex items-center gap-4 p-3 bg-black/30 rounded">
                <Gauge className="w-4 h-4 text-green-400" />
                <div className="flex-1">
                  <div className="flex justify-between text-[10px] text-green-500/60 font-mono mb-1">
                    <span>NIVEL DE ENERGÍA</span>
                    <span>{(status.context.energy_level * 100).toFixed(0)}%</span>
                  </div>
                  <input
                    type="range"
                    min="0"
                    max="100"
                    value={status.context.energy_level * 100}
                    onChange={(e) => handleEnergyChange(Number(e.target.value) / 100)}
                    className="w-full h-2 bg-black/50 rounded-lg appearance-none cursor-pointer accent-green-500"
                    data-testid="energy-slider"
                  />
                </div>
              </div>

              <div className="flex gap-2">
                <button
                  onClick={runOptimization}
                  disabled={isOptimizing}
                  className="flex-1 flex items-center justify-center gap-2 px-4 py-2 bg-amber-500/20 hover:bg-amber-500/30 border border-amber-500/30 rounded text-amber-300 font-mono text-sm transition-colors disabled:opacity-50"
                  data-testid="btn-optimize"
                >
                  {isOptimizing ? (
                    <RefreshCw className="w-4 h-4 animate-spin" />
                  ) : (
                    <Play className="w-4 h-4" />
                  )}
                  <span>{isOptimizing ? 'Optimizando...' : 'Ejecutar Optimización'}</span>
                </button>
                
                <button
                  onClick={() => setAutoOptimize(!autoOptimize)}
                  className={`px-4 py-2 rounded font-mono text-sm transition-colors ${
                    autoOptimize
                      ? 'bg-green-500/30 text-green-300 border border-green-500/30'
                      : 'bg-black/30 text-amber-500/50 hover:text-amber-400 border border-amber-500/20'
                  }`}
                  data-testid="btn-auto"
                >
                  {autoOptimize ? 'AUTO ●' : 'AUTO'}
                </button>
              </div>

              {lastOptimization && (
                <div className="p-3 bg-black/40 rounded border border-amber-500/20">
                  <div className="flex items-center gap-2 mb-2">
                    <TrendingUp className="w-4 h-4 text-green-400" />
                    <span className="text-green-300 font-mono text-sm">Última Optimización</span>
                    <span className="text-amber-500/50 text-xs font-mono ml-auto">Ciclo #{lastOptimization.cycle}</span>
                  </div>
                  <div className="text-amber-200/70 text-xs font-mono mb-2">
                    {lastOptimization.recommendation.rationale}
                  </div>
                  <div className="flex gap-4 text-[10px] font-mono">
                    <span className="text-green-400">+{lastOptimization.recommendation.total_value.toFixed(3)} valor</span>
                    <span className="text-cyan-400">⚡{lastOptimization.recommendation.estimated_energy_savings.toFixed(3)} ahorro</span>
                    <span className={`${
                      lastOptimization.recommendation.priority === 'high' ? 'text-red-400' :
                      lastOptimization.recommendation.priority === 'medium' ? 'text-yellow-400' :
                      'text-gray-400'
                    }`}>
                      PRIORIDAD: {lastOptimization.recommendation.priority.toUpperCase()}
                    </span>
                  </div>
                </div>
              )}
            </motion.div>
          )}

          {activeTab === 'nodes' && (
            <motion.div
              key="nodes"
              initial={{ opacity: 0, y: 10 }}
              animate={{ opacity: 1, y: 0 }}
              exit={{ opacity: 0, y: -10 }}
              className="space-y-2 max-h-64 overflow-y-auto"
            >
              {Object.values(status.nodes)
                .sort((a, b) => b.hermes_value.normalized - a.hermes_value.normalized)
                .map((node) => (
                  <div key={node.id} className="p-2 bg-black/30 rounded flex items-center gap-3">
                    <div className="flex-shrink-0">
                      <Circle 
                        className="w-3 h-3" 
                        style={{ 
                          color: `hsl(${node.hermes_value.normalized * 120}, 70%, 50%)`,
                          fill: `hsl(${node.hermes_value.normalized * 120}, 70%, 50%)`
                        }} 
                      />
                    </div>
                    <div className="flex-1 min-w-0">
                      <div className="flex items-center gap-2">
                        <span className="text-amber-300 font-mono text-xs truncate">{node.id}</span>
                        <span className="text-amber-500/40 text-[10px] font-mono">{node.type}</span>
                      </div>
                      <div className="flex gap-2 text-[10px] font-mono text-amber-500/60">
                        <span>C:{(node.metabolic_centrality * 100).toFixed(0)}%</span>
                        <span>E:{(node.energy_efficiency * 100).toFixed(0)}%</span>
                        <span>R:{(node.context_relevance * 100).toFixed(0)}%</span>
                        <span>D:{(node.relational_degree * 100).toFixed(0)}%</span>
                      </div>
                    </div>
                    <div className="text-right">
                      <div className="text-green-400 font-mono text-sm font-bold">
                        {(node.hermes_value.normalized * 100).toFixed(1)}%
                      </div>
                      <div className={`text-[10px] font-mono ${
                        node.hermes_value.gradient > 0 ? 'text-green-500' :
                        node.hermes_value.gradient < 0 ? 'text-red-500' :
                        'text-gray-500'
                      }`}>
                        {node.hermes_value.gradient > 0 ? '↑' : node.hermes_value.gradient < 0 ? '↓' : '→'}
                      </div>
                    </div>
                  </div>
                ))}
            </motion.div>
          )}

          {activeTab === 'flows' && (
            <motion.div
              key="flows"
              initial={{ opacity: 0, y: 10 }}
              animate={{ opacity: 1, y: 0 }}
              exit={{ opacity: 0, y: -10 }}
              className="space-y-2"
            >
              {lastOptimization?.recommendation.paths.length ? (
                lastOptimization.recommendation.paths.map((path, i) => (
                  <div key={i} className="p-2 bg-black/30 rounded">
                    <div className="flex items-center gap-2 mb-1">
                      <span className="text-amber-300 font-mono text-xs">{path.source}</span>
                      <ArrowRight className="w-3 h-3 text-amber-500/50" />
                      <span className="text-amber-300 font-mono text-xs">{path.target}</span>
                      <span className="ml-auto text-green-400 font-mono text-xs">
                        +{path.hermes_value.toFixed(3)}
                      </span>
                    </div>
                    <div className="flex gap-3 text-[10px] font-mono">
                      <span className="text-red-400/60">Costo: {path.energy_cost.toFixed(3)}</span>
                      <span className="text-green-400/60">Beneficio: {path.expected_benefit.toFixed(3)}</span>
                      <span className="text-cyan-400/60">Conf: {(path.confidence * 100).toFixed(0)}%</span>
                    </div>
                  </div>
                ))
              ) : (
                <div className="p-4 text-center text-amber-500/50 font-mono text-sm">
                  <GitBranch className="w-8 h-8 mx-auto mb-2 opacity-50" />
                  Ejecuta una optimización para ver los flujos sugeridos
                </div>
              )}
            </motion.div>
          )}

          {activeTab === 'finance' && (
            <motion.div
              key="finance"
              initial={{ opacity: 0, y: 10 }}
              animate={{ opacity: 1, y: 0 }}
              exit={{ opacity: 0, y: -10 }}
              className="space-y-3"
            >
              {financialStatus && (
                <div className="grid grid-cols-3 gap-2 mb-3">
                  <div className="bg-black/40 rounded p-2 text-center">
                    <div className="text-green-400 font-mono text-sm">
                      ${(financialStatus.portfolio?.current_value_usd || 0).toLocaleString()}
                    </div>
                    <div className="text-green-500/50 text-[10px] font-mono">VALOR ACTUAL</div>
                  </div>
                  <div className="bg-black/40 rounded p-2 text-center">
                    <div className="text-cyan-400 font-mono text-sm">
                      ${(financialStatus.portfolio?.projected_value_usd || 0).toLocaleString()}
                    </div>
                    <div className="text-cyan-500/50 text-[10px] font-mono">PROYECTADO</div>
                  </div>
                  <div className="bg-black/40 rounded p-2 text-center">
                    <div className="text-purple-400 font-mono text-sm">
                      {financialStatus.portfolio?.sovereignty_score?.toFixed(2) || 0}
                    </div>
                    <div className="text-purple-500/50 text-[10px] font-mono">SOBERANÍA</div>
                  </div>
                </div>
              )}

              <div className="text-amber-300 font-mono text-xs flex items-center gap-2 mb-2">
                <FileText className="w-3 h-3" />
                PATENTES ({patents.length})
              </div>
              <div className="space-y-1 max-h-32 overflow-y-auto">
                {patents.slice(0, 4).map((p, i) => (
                  <div key={i} className="p-2 bg-black/30 rounded flex items-center gap-2">
                    <div className="flex-1 min-w-0">
                      <div className="text-amber-200 font-mono text-xs truncate">
                        {p?.patent?.title || 'N/A'}
                      </div>
                      <div className="text-amber-500/50 text-[10px] font-mono">
                        Dev: {p?.patent?.development_pct || 0}% | ${(p?.patent?.market_value_usd || 0).toLocaleString()}
                      </div>
                    </div>
                    <div className="text-right">
                      <div className={`text-xs font-mono ${
                        p?.hermes_analysis?.recommendation === 'INVEST_HEAVILY' ? 'text-green-400' :
                        p?.hermes_analysis?.recommendation === 'DEVELOP' ? 'text-cyan-400' :
                        'text-gray-400'
                      }`}>
                        {p?.hermes_analysis?.recommendation || 'HOLD'}
                      </div>
                      <div className="text-[10px] text-amber-500/50 font-mono">
                        P:{(p?.hermes_analysis?.priority_score || 0).toFixed(2)}
                      </div>
                    </div>
                  </div>
                ))}
              </div>

              <div className="text-purple-300 font-mono text-xs flex items-center gap-2 mb-2 mt-3">
                <Diamond className="w-3 h-3" />
                TIME CRYSTALS ({crystals.length})
              </div>
              <div className="space-y-1 max-h-24 overflow-y-auto">
                {crystals.slice(0, 3).map((c, i) => (
                  <div key={i} className="p-2 bg-black/30 rounded flex items-center gap-2">
                    <div className={`px-1.5 py-0.5 rounded text-[10px] font-mono font-bold ${
                      c?.crystal?.crystal_class === 'OMEGA' ? 'bg-purple-500/30 text-purple-300' :
                      c?.crystal?.crystal_class === 'ALPHA' ? 'bg-cyan-500/30 text-cyan-300' :
                      c?.crystal?.crystal_class === 'BETA' ? 'bg-green-500/30 text-green-300' :
                      'bg-gray-500/30 text-gray-300'
                    }`}>
                      {c?.crystal?.crystal_class || 'N/A'}
                    </div>
                    <div className="flex-1 min-w-0">
                      <div className="text-purple-200 font-mono text-xs">
                        {c?.crystal?.crystal_id || 'N/A'}
                      </div>
                      <div className="text-purple-500/50 text-[10px] font-mono">
                        Dim: {c?.crystal?.fractal_dimension?.toFixed(2) || 0}
                      </div>
                    </div>
                    <div className="text-right">
                      <div className="text-green-400 text-xs font-mono">
                        ${(c?.crystal?.market_value_usd || 0).toFixed(0)}
                      </div>
                      <div className="text-[10px] text-purple-500/50 font-mono">
                        HV:{(c?.crystal?.hermes_value || 0).toFixed(1)}
                      </div>
                    </div>
                  </div>
                ))}
              </div>

              <button
                onClick={fetchFinancialData}
                className="w-full mt-2 px-3 py-2 bg-purple-500/20 hover:bg-purple-500/30 border border-purple-500/30 rounded text-purple-300 font-mono text-xs transition-colors flex items-center justify-center gap-2"
                data-testid="btn-refresh-finance"
              >
                <RefreshCw className="w-3 h-3" />
                Actualizar Portfolio
              </button>
            </motion.div>
          )}
        </AnimatePresence>
      </Card>
    </div>
  );
}

export default HermesEngine;
