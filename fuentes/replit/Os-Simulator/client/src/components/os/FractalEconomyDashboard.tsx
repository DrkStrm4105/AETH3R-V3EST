import { useState, useEffect } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { 
  Coins, TrendingUp, Globe, Zap, Target, AlertTriangle, 
  Users, Shield, Activity, Flame, ArrowRightLeft, BookOpen, BarChart2
} from 'lucide-react';
import { EconomyVisualizations } from './EconomyVisualizations';
import { InteractiveTutorial } from './InteractiveTutorial';

interface EconomyStatus {
  total_air: number;
  max_air: number;
  air_utilization: number;
  fondo_comun: number;
  active_accounts: number;
  live_transactions: number;
  fractal: {
    doe: number;
    nx_factor: number;
    clock_phase: number;
    resonance: number;
  };
}

interface GeopoliticsStatus {
  total_alliances: number;
  active_conflicts: number;
  alliances: Array<{
    members: [string, string];
    type: string;
    strength: number;
  }>;
}

interface MissionsStatus {
  total_active: number;
  total_completed: number;
  total_achievements: number;
}

interface LastDayStatus {
  activated: boolean;
  events_executed: number;
  conditions_met: number;
}

interface FullStatus {
  economy?: EconomyStatus;
  markets?: Record<string, { active_offers: number; active_demands: number; total_matches: number }>;
  geopolitics?: GeopoliticsStatus;
  missions?: MissionsStatus;
  lastday?: LastDayStatus;
}

const REGION_COLORS: Record<string, string> = {
  USA: 'text-blue-400',
  CHN: 'text-red-400',
  EU: 'text-yellow-400',
  LAT: 'text-green-400',
  AFR: 'text-orange-400',
  RUS: 'text-purple-400',
  ARA: 'text-amber-400',
  IND: 'text-teal-400'
};

export function FractalEconomyDashboard() {
  const [status, setStatus] = useState<FullStatus>({});
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [activeTab, setActiveTab] = useState<'economy' | 'markets' | 'geo' | 'missions' | 'charts' | 'tutorial'>('economy');
  const [showTutorial, setShowTutorial] = useState(false);

  const fetchStatus = async () => {
    try {
      const response = await fetch('/api/economy/status');
      const data = await response.json();
      if (data.success) {
        setStatus(data);
        setError(null);
      } else {
        setError(data.error || 'Error loading status');
      }
    } catch {
      setError('Backend unavailable');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchStatus();
    const interval = setInterval(fetchStatus, 5000);
    return () => clearInterval(interval);
  }, []);

  const generateAir = async () => {
    try {
      await fetch('/api/economy/generate', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ user_id: 'dashboard', amount: 10, anonymous: true })
      });
      fetchStatus();
    } catch {}
  };

  const simulateYear = async () => {
    try {
      await fetch('/api/geopolitics/simulate', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' }
      });
      fetchStatus();
    } catch {}
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center h-full">
        <motion.div
          animate={{ rotate: 360 }}
          transition={{ duration: 2, repeat: Infinity, ease: "linear" }}
        >
          <Coins className="w-8 h-8 text-cyan-400" />
        </motion.div>
      </div>
    );
  }

  const economy = status.economy;
  const lastday = status.lastday;
  const geo = status.geopolitics;
  const missions = status.missions;

  return (
    <div className="font-mono text-xs p-3 space-y-3 h-full overflow-auto" data-testid="fractal-economy-dashboard">
      <div className="flex items-center justify-between border-b border-cyan-500/30 pb-2">
        <div className="flex items-center gap-2">
          <Coins className="w-5 h-5 text-yellow-400" />
          <span className="text-sm font-bold text-cyan-400">ECONOMÍA FRACTAL L4</span>
        </div>
        {lastday?.activated && (
          <motion.div
            animate={{ opacity: [1, 0.3, 1] }}
            transition={{ duration: 0.5, repeat: Infinity }}
            className="flex items-center gap-1 text-red-400"
          >
            <AlertTriangle className="w-4 h-4" />
            <span>LAST_DAY</span>
          </motion.div>
        )}
      </div>

      <div className="flex gap-1 mb-2 flex-wrap">
        {(['economy', 'markets', 'geo', 'missions', 'charts', 'tutorial'] as const).map(tab => (
          <button
            key={tab}
            onClick={() => setActiveTab(tab)}
            className={`px-2 py-1 rounded text-[10px] uppercase transition-all ${
              activeTab === tab 
                ? 'bg-cyan-500/30 text-cyan-400 border border-cyan-500/50' 
                : 'bg-black/30 text-gray-400 border border-gray-500/30 hover:border-cyan-500/30'
            }`}
            data-testid={`tab-${tab}`}
          >
            {tab === 'economy' && <Coins className="w-3 h-3 inline mr-1" />}
            {tab === 'markets' && <ArrowRightLeft className="w-3 h-3 inline mr-1" />}
            {tab === 'geo' && <Globe className="w-3 h-3 inline mr-1" />}
            {tab === 'missions' && <Target className="w-3 h-3 inline mr-1" />}
            {tab === 'charts' && <BarChart2 className="w-3 h-3 inline mr-1" />}
            {tab === 'tutorial' && <BookOpen className="w-3 h-3 inline mr-1" />}
            {tab}
          </button>
        ))}
      </div>

      {error && (
        <div className="text-red-400 text-center py-2 bg-red-500/10 rounded border border-red-500/30">
          {error}
        </div>
      )}

      <AnimatePresence mode="wait">
        {activeTab === 'economy' && economy && (
          <motion.div
            key="economy"
            initial={{ opacity: 0, y: 10 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, y: -10 }}
            className="space-y-3"
          >
            <div className="grid grid-cols-2 gap-2">
              <div className="bg-black/40 rounded p-2 border border-yellow-500/30">
                <div className="flex items-center gap-1 text-yellow-400 mb-1">
                  <Coins className="w-3 h-3" />
                  <span>AIR TOTAL</span>
                </div>
                <div className="text-lg font-bold text-yellow-400" data-testid="text-air-total">
                  {economy.total_air.toFixed(2)} / {economy.max_air}
                </div>
                <div className="h-1 bg-black/50 rounded mt-1">
                  <motion.div 
                    className="h-full bg-yellow-500 rounded"
                    initial={{ width: 0 }}
                    animate={{ width: `${economy.air_utilization * 100}%` }}
                  />
                </div>
              </div>
              
              <div className="bg-black/40 rounded p-2 border border-purple-500/30">
                <div className="flex items-center gap-1 text-purple-400 mb-1">
                  <Users className="w-3 h-3" />
                  <span>FONDO COMÚN</span>
                </div>
                <div className="text-lg font-bold text-purple-400" data-testid="text-fondo-comun">
                  {economy.fondo_comun.toFixed(2)}
                </div>
                <div className="text-[10px] text-gray-400">
                  {economy.active_accounts} cuentas activas
                </div>
              </div>
            </div>

            <div className="bg-black/40 rounded p-2 border border-cyan-500/30">
              <div className="flex items-center gap-1 text-cyan-400 mb-2">
                <Activity className="w-3 h-3" />
                <span>MOTOR FRACTAL</span>
              </div>
              <div className="grid grid-cols-4 gap-2 text-center">
                <div>
                  <div className="text-[10px] text-gray-400">DOE</div>
                  <div className="text-cyan-400 font-bold">{economy.fractal.doe.toFixed(2)}</div>
                </div>
                <div>
                  <div className="text-[10px] text-gray-400">NX</div>
                  <div className={`font-bold ${economy.fractal.nx_factor >= 0 ? 'text-green-400' : 'text-red-400'}`}>
                    {economy.fractal.nx_factor.toFixed(3)}
                  </div>
                </div>
                <div>
                  <div className="text-[10px] text-gray-400">FASE</div>
                  <div className="text-amber-400 font-bold">{economy.fractal.clock_phase.toFixed(1)}</div>
                </div>
                <div>
                  <div className="text-[10px] text-gray-400">RES</div>
                  <div className="text-purple-400 font-bold">{economy.fractal.resonance.toFixed(2)}</div>
                </div>
              </div>
            </div>

            <button
              onClick={generateAir}
              className="w-full py-2 bg-green-500/20 text-green-400 rounded border border-green-500/50 hover:bg-green-500/30 transition-all flex items-center justify-center gap-2"
              data-testid="button-generate-air"
            >
              <Zap className="w-4 h-4" />
              GENERAR 10 AIR
            </button>
          </motion.div>
        )}

        {activeTab === 'markets' && status.markets && (
          <motion.div
            key="markets"
            initial={{ opacity: 0, y: 10 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, y: -10 }}
            className="space-y-2"
          >
            <div className="text-cyan-400 mb-2 flex items-center gap-1">
              <ArrowRightLeft className="w-4 h-4" />
              MERCADOS REGIONALES
            </div>
            <div className="grid grid-cols-2 gap-2">
              {Object.entries(status.markets).map(([region, market]) => (
                <div 
                  key={region}
                  className="bg-black/40 rounded p-2 border border-gray-500/30"
                >
                  <div className={`font-bold ${REGION_COLORS[region] || 'text-gray-400'}`}>
                    {region}
                  </div>
                  <div className="text-[10px] text-gray-400">
                    <div>Ofertas: {market.active_offers}</div>
                    <div>Demandas: {market.active_demands}</div>
                    <div>Matches: {market.total_matches}</div>
                  </div>
                </div>
              ))}
            </div>
          </motion.div>
        )}

        {activeTab === 'geo' && geo && (
          <motion.div
            key="geo"
            initial={{ opacity: 0, y: 10 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, y: -10 }}
            className="space-y-2"
          >
            <div className="flex items-center justify-between">
              <div className="text-cyan-400 flex items-center gap-1">
                <Globe className="w-4 h-4" />
                GEOPOLÍTICA FRACTAL
              </div>
              <button
                onClick={simulateYear}
                className="px-2 py-1 text-[10px] bg-cyan-500/20 text-cyan-400 rounded border border-cyan-500/50 hover:bg-cyan-500/30"
                data-testid="button-simulate-year"
              >
                SIMULAR AÑO
              </button>
            </div>

            <div className="grid grid-cols-2 gap-2">
              <div className="bg-black/40 rounded p-2 border border-green-500/30">
                <div className="flex items-center gap-1 text-green-400">
                  <Shield className="w-3 h-3" />
                  <span>Alianzas</span>
                </div>
                <div className="text-lg font-bold text-green-400">{geo.total_alliances}</div>
              </div>
              <div className="bg-black/40 rounded p-2 border border-red-500/30">
                <div className="flex items-center gap-1 text-red-400">
                  <Flame className="w-3 h-3" />
                  <span>Conflictos</span>
                </div>
                <div className="text-lg font-bold text-red-400">{geo.active_conflicts}</div>
              </div>
            </div>

            {geo.alliances && geo.alliances.length > 0 && (
              <div className="space-y-1">
                <div className="text-gray-400 text-[10px]">ALIANZAS ACTIVAS:</div>
                {geo.alliances.slice(0, 5).map((alliance, i) => (
                  <div key={i} className="flex items-center justify-between bg-black/30 rounded px-2 py-1 border border-gray-500/20">
                    <span className="text-cyan-400">
                      {alliance.members[0]} ⟷ {alliance.members[1]}
                    </span>
                    <span className="text-[10px] text-gray-400">{alliance.type}</span>
                  </div>
                ))}
              </div>
            )}
          </motion.div>
        )}

        {activeTab === 'missions' && missions && (
          <motion.div
            key="missions"
            initial={{ opacity: 0, y: 10 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, y: -10 }}
            className="space-y-2"
          >
            <div className="text-cyan-400 flex items-center gap-1">
              <Target className="w-4 h-4" />
              SISTEMA DE MISIONES
            </div>

            <div className="grid grid-cols-3 gap-2">
              <div className="bg-black/40 rounded p-2 border border-cyan-500/30 text-center">
                <div className="text-[10px] text-gray-400">Activas</div>
                <div className="text-lg font-bold text-cyan-400">{missions.total_active}</div>
              </div>
              <div className="bg-black/40 rounded p-2 border border-green-500/30 text-center">
                <div className="text-[10px] text-gray-400">Completadas</div>
                <div className="text-lg font-bold text-green-400">{missions.total_completed}</div>
              </div>
              <div className="bg-black/40 rounded p-2 border border-yellow-500/30 text-center">
                <div className="text-[10px] text-gray-400">Logros</div>
                <div className="text-lg font-bold text-yellow-400">{missions.total_achievements}</div>
              </div>
            </div>

            {lastday && (
              <div className={`p-2 rounded border ${lastday.activated ? 'bg-red-500/20 border-red-500/50' : 'bg-black/40 border-gray-500/30'}`}>
                <div className="flex items-center gap-1 mb-1">
                  <AlertTriangle className={`w-3 h-3 ${lastday.activated ? 'text-red-400' : 'text-gray-400'}`} />
                  <span className={lastday.activated ? 'text-red-400' : 'text-gray-400'}>LAST_DAY</span>
                </div>
                <div className="text-[10px] text-gray-400">
                  Condiciones: {lastday.conditions_met}/4 | Eventos: {lastday.events_executed}
                </div>
              </div>
            )}
          </motion.div>
        )}

        {activeTab === 'charts' && (
          <motion.div
            key="charts"
            initial={{ opacity: 0, y: 10 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, y: -10 }}
          >
            <EconomyVisualizations />
          </motion.div>
        )}

        {activeTab === 'tutorial' && (
          <motion.div
            key="tutorial"
            initial={{ opacity: 0, y: 10 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, y: -10 }}
          >
            <InteractiveTutorial onClose={() => setActiveTab('economy')} />
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  );
}
