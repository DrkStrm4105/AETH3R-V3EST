import { useState, useEffect, useCallback } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { 
  Orbit, Zap, ArrowRight, Play, Pause, 
  TrendingUp, Shield, Shuffle, BarChart3
} from 'lucide-react';
import { Card } from '@/components/ui/card';

interface VortexStatus {
  tick: number;
  total_ticks: number;
  phase: string;
  phase_progress: number;
  ssb_balance: number;
  active_flows: number;
  total_flow_value: number;
  sovereignty_credits: number;
  total_credit_value: number;
  hermes_flow_rate: number;
  dirac_sacrifices: number;
  klein_factor: number;
  recent_actions: Array<{
    flow_id: string;
    direction: string;
    value: number;
  }>;
}

interface TickResult {
  tick: number;
  phase: string;
  actions: Array<{
    type: string;
    description: string;
    [key: string]: any;
  }>;
  ssb_balance: number;
  hermes_flow_rate: number;
}

export default function VortexOrchestrator() {
  const [status, setStatus] = useState<VortexStatus | null>(null);
  const [isRunning, setIsRunning] = useState(false);
  const [lastActions, setLastActions] = useState<TickResult['actions']>([]);
  const [activeTab, setActiveTab] = useState<'status' | 'flows' | 'optimize'>('status');

  const fetchStatus = useCallback(async () => {
    try {
      const res = await fetch('/api/vortex/status');
      const data = await res.json();
      if (data.success) {
        setStatus(data);
      }
    } catch (e) {
      console.error('Vortex status error:', e);
    }
  }, []);

  const advanceTick = useCallback(async () => {
    try {
      const res = await fetch('/api/vortex/advance', { method: 'POST' });
      const data = await res.json();
      if (data.success) {
        setLastActions(data.actions || []);
        fetchStatus();
      }
    } catch (e) {
      console.error('Vortex advance error:', e);
    }
  }, [fetchStatus]);

  useEffect(() => {
    fetchStatus();
  }, [fetchStatus]);

  useEffect(() => {
    if (!isRunning) return;
    const interval = setInterval(advanceTick, 1618);
    return () => clearInterval(interval);
  }, [isRunning, advanceTick]);

  const phaseColors = {
    ORDEN: 'text-purple-400 bg-purple-500/20 border-purple-500/30',
    TRANSICION: 'text-cyan-400 bg-cyan-500/20 border-cyan-500/30',
    CAOS: 'text-red-400 bg-red-500/20 border-red-500/30'
  };

  const phaseIcons = {
    ORDEN: <Shield className="w-4 h-4" />,
    TRANSICION: <Shuffle className="w-4 h-4" />,
    CAOS: <Orbit className="w-4 h-4" />
  };

  const tabs = [
    { id: 'status', label: 'Estado', icon: <BarChart3 className="w-3 h-3" /> },
    { id: 'flows', label: 'Flujos', icon: <TrendingUp className="w-3 h-3" /> },
    { id: 'optimize', label: 'Optimizar', icon: <Zap className="w-3 h-3" /> }
  ];

  return (
    <div className="space-y-3">
      <Card className="bg-gradient-to-br from-indigo-900/40 to-purple-900/40 border-indigo-500/30 p-3">
        <div className="flex items-center justify-between mb-3">
          <div className="flex items-center gap-2">
            <motion.div
              animate={{ rotate: isRunning ? 360 : 0 }}
              transition={{ duration: 2, repeat: isRunning ? Infinity : 0, ease: 'linear' }}
            >
              <Orbit className="w-5 h-5 text-indigo-400" />
            </motion.div>
            <span className="text-indigo-300 font-mono text-sm font-bold">VÓRTICE</span>
            {status && (
              <span className={`text-xs font-mono px-2 py-0.5 rounded border ${phaseColors[status.phase as keyof typeof phaseColors] || 'text-gray-400'}`}>
                {phaseIcons[status.phase as keyof typeof phaseIcons]}
                <span className="ml-1">{status.phase}</span>
              </span>
            )}
          </div>
          <div className="flex gap-1">
            <button
              onClick={() => setIsRunning(!isRunning)}
              className={`p-1.5 rounded transition-colors ${isRunning ? 'bg-red-500/30 text-red-300' : 'bg-green-500/30 text-green-300'}`}
              data-testid="btn-vortex-toggle"
            >
              {isRunning ? <Pause className="w-3 h-3" /> : <Play className="w-3 h-3" />}
            </button>
            <button
              onClick={advanceTick}
              disabled={isRunning}
              className="p-1.5 bg-indigo-500/30 text-indigo-300 rounded disabled:opacity-50"
              data-testid="btn-vortex-step"
            >
              <ArrowRight className="w-3 h-3" />
            </button>
          </div>
        </div>

        {status && (
          <div className="mb-3">
            <div className="flex justify-between text-[10px] font-mono text-indigo-400/70 mb-1">
              <span>Tick {status.tick}/{status.total_ticks}</span>
              <span>{(status.phase_progress * 100).toFixed(0)}% fase</span>
            </div>
            <div className="h-1.5 bg-black/40 rounded-full overflow-hidden">
              <motion.div
                className={`h-full ${status.phase === 'ORDEN' ? 'bg-purple-500' : status.phase === 'TRANSICION' ? 'bg-cyan-500' : 'bg-red-500'}`}
                initial={{ width: 0 }}
                animate={{ width: `${(status.tick / status.total_ticks) * 100}%` }}
              />
            </div>
          </div>
        )}

        <div className="flex gap-1 mb-3">
          {tabs.map(tab => (
            <button
              key={tab.id}
              onClick={() => setActiveTab(tab.id as any)}
              className={`flex-1 px-2 py-1 text-[10px] font-mono rounded transition-colors flex items-center justify-center gap-1 ${
                activeTab === tab.id 
                  ? 'bg-indigo-500/30 text-indigo-300' 
                  : 'bg-black/20 text-indigo-500/50 hover:text-indigo-400'
              }`}
              data-testid={`tab-vortex-${tab.id}`}
            >
              {tab.icon}
              {tab.label}
            </button>
          ))}
        </div>

        <AnimatePresence mode="wait">
          {activeTab === 'status' && status && (
            <motion.div
              key="status"
              initial={{ opacity: 0, y: 10 }}
              animate={{ opacity: 1, y: 0 }}
              exit={{ opacity: 0, y: -10 }}
              className="grid grid-cols-2 gap-2"
            >
              <div className="bg-black/30 rounded p-2">
                <div className="text-green-400 font-mono text-sm">${status.ssb_balance.toLocaleString()}</div>
                <div className="text-green-500/50 text-[10px] font-mono">SSB BALANCE</div>
              </div>
              <div className="bg-black/30 rounded p-2">
                <div className="text-cyan-400 font-mono text-sm">{status.active_flows}</div>
                <div className="text-cyan-500/50 text-[10px] font-mono">FLUJOS ACTIVOS</div>
              </div>
              <div className="bg-black/30 rounded p-2">
                <div className="text-purple-400 font-mono text-sm">{status.sovereignty_credits}</div>
                <div className="text-purple-500/50 text-[10px] font-mono">CRÉDITOS SOV.</div>
              </div>
              <div className="bg-black/30 rounded p-2">
                <div className="text-amber-400 font-mono text-sm">{(status.hermes_flow_rate * 100).toFixed(1)}%</div>
                <div className="text-amber-500/50 text-[10px] font-mono">HERMES RATE</div>
              </div>
              <div className="bg-black/30 rounded p-2 col-span-2">
                <div className="text-red-400 font-mono text-sm">{status.dirac_sacrifices} × {(status.klein_factor * 100).toFixed(0)}%</div>
                <div className="text-red-500/50 text-[10px] font-mono">SACRIFICIOS DIRAC | FACTOR KLEIN</div>
              </div>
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
              {lastActions.length > 0 ? (
                lastActions.map((action, i) => (
                  <div key={i} className="p-2 bg-black/30 rounded">
                    <div className="flex items-center gap-2 mb-1">
                      <span className={`px-1.5 py-0.5 rounded text-[10px] font-mono ${
                        action.type === 'CRYSTALLIZE' ? 'bg-purple-500/30 text-purple-300' :
                        action.type === 'FLOW' ? 'bg-cyan-500/30 text-cyan-300' :
                        action.type === 'INFILTRATE' ? 'bg-amber-500/30 text-amber-300' :
                        action.type === 'FOLD' ? 'bg-red-500/30 text-red-300' :
                        'bg-gray-500/30 text-gray-300'
                      }`}>
                        {action.type}
                      </span>
                    </div>
                    <div className="text-indigo-200/80 text-xs font-mono">{action.description}</div>
                  </div>
                ))
              ) : (
                <div className="p-4 text-center text-indigo-500/50 font-mono text-sm">
                  <Shuffle className="w-8 h-8 mx-auto mb-2 opacity-50" />
                  Inicia el Vórtice para ver flujos
                </div>
              )}
            </motion.div>
          )}

          {activeTab === 'optimize' && status && (
            <motion.div
              key="optimize"
              initial={{ opacity: 0, y: 10 }}
              animate={{ opacity: 1, y: 0 }}
              exit={{ opacity: 0, y: -10 }}
              className="space-y-2"
            >
              <div className="text-indigo-300 text-xs font-mono mb-2">Estrategia según fase:</div>
              <div className={`p-3 rounded border ${phaseColors[status.phase as keyof typeof phaseColors] || ''}`}>
                <div className="flex items-center gap-2 mb-2">
                  {phaseIcons[status.phase as keyof typeof phaseIcons]}
                  <span className="font-mono text-sm font-bold">{status.phase}</span>
                </div>
                <div className="text-xs font-mono space-y-1 opacity-80">
                  {status.phase === 'ORDEN' && (
                    <>
                      <div>• Desarrollo Patentes: 60%</div>
                      <div>• Mining Crystals: 30%</div>
                      <div>• Trading: 10%</div>
                      <div className="text-purple-300 mt-2">Bonus: 1.5x registros</div>
                    </>
                  )}
                  {status.phase === 'TRANSICION' && (
                    <>
                      <div>• Trading: 50%</div>
                      <div>• Desarrollo: 30%</div>
                      <div>• Mining: 20%</div>
                      <div className="text-cyan-300 mt-2">Bonus: φ multiplicador</div>
                    </>
                  )}
                  {status.phase === 'CAOS' && (
                    <>
                      <div>• Reserva: 70%</div>
                      <div>• Desarrollo: 10%</div>
                      <div>• Mining: 10%</div>
                      <div>• Trading: 10%</div>
                      <div className="text-red-300 mt-2">Persistencia: 0.00013%</div>
                    </>
                  )}
                </div>
              </div>
            </motion.div>
          )}
        </AnimatePresence>
      </Card>
    </div>
  );
}
