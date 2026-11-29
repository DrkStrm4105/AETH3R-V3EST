import { useState } from "react";
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { motion, AnimatePresence } from "framer-motion";

interface ShadowStatus {
  reflection: {
    energy_level: number;
    glow_level: number;
    shadow_activity: boolean;
    dream_earnings_hint: number;
  };
  stats: {
    mode: string;
    total_operations: number;
    successful_operations: number;
    dream_profits: number;
  };
}

interface ITISDStatus {
  wallet: {
    total_earnings: number;
    sovereignty_score: number;
    data_control_level: string;
    active_negotiations: number;
  };
  statistics: {
    total_requests: number;
    faked: number;
    rejected: number;
    operation_mode: string;
  };
}

interface Asset {
  id: string;
  name: string;
  cost: number;
  currency: string;
  state: string;
  amortization_pct: number;
  usage_hours: number;
  resonance: number;
}

interface MarketData {
  crypto: Record<string, { rate: number; change_24h: number; source?: string }>;
  forex: Record<string, { rate: number; change_24h: number }>;
}

interface KronosState {
  tick: number;
  phase: string;
  sync_factor: number;
  time_dilation: number;
}

interface QuantumMarketSummary {
  total_assets: number;
  total_portfolio_value_usd: number;
  total_projected_value_usd: number;
  potential_growth: string;
  average_development_stage: string;
  top_5_by_projected_value: Array<{
    name: string;
    current_usd: number;
    projected_usd: number;
    dev_stage: string;
  }>;
  patent_offices_available: string[];
}

interface QMAsset {
  id: string;
  name: string;
  category: string;
  description: string;
  future_description: string;
  market_value_usd: number;
  projected_value_usd: number;
  development_pct: string;
}

interface StateNationStatus {
  name: string;
  version: string;
  supreme_law: string;
  total_citizens: number;
  citizens_by_type: {
    human: number;
    entity: number;
    corporate: number;
    collective: number;
  };
  territories: number;
  organs: number;
  hierarchy_levels: string[];
  national_budget: {
    total_assets: number;
    projected_assets: number;
    air_in_circulation: number;
    air_in_wallets: number;
    shadow_reserves: number;
    klein_overflow_fund: number;
  };
  fundamental_rights_count: number;
}

interface QuestsStatus {
  active_quests: number;
  completed_quests: number;
  available_daily_quests: number;
  total_daily_quests: number;
  total_air_distributed: number;
  total_resonance_generated: number;
  quest_types_available: string[];
}

interface OmegaStatus {
  estado: string;
  version: string;
  checkpoint: string;
  poblacion: number;
  ley_suprema: string;
  subsistemas: {
    forex_tunnel: {
      air_rate: number;
      a1r_rate: number;
      portfolio: {
        valor_actual_usd: number;
        valor_proyectado_usd: number;
        multiplicador: number;
      };
    };
    cookie_monster: {
      modo: string;
      cookies_procesadas: number;
      a1r_generado: number;
      fondo_comun: number;
      estrategias_disponibles: string[];
    };
    proof_of_resonance: {
      misiones_completadas: number;
      air_emitido: number;
      resonancia_acumulada: number;
      tipos_disponibles: string[];
    };
    liquidity_bridge: {
      tokens_emitidos_total: number;
      valor_total_usd: number;
      colateral_bloqueado_usd: number;
      operaciones_activas: number;
    };
  };
}

const PHI = 1.618033988749895;

const ALL_CURRENCIES = {
  internal: ['AIR', 'PULSE', 'GLOW', 'KLEIN', 'ROOT', 'LINK'],
  fiat: ['USD', 'EUR', 'GBP', 'JPY', 'CHF', 'MXN', 'BRL', 'CNY'],
  crypto: ['BTC', 'ETH', 'SOL', 'USDT', 'USDC']
};

export function EK0Mrk3T() {
  const queryClient = useQueryClient();
  const [activeTab, setActiveTab] = useState<"shadow" | "itisd" | "assets" | "markets" | "qmarket" | "omega" | "state">("shadow");
  const [practiceModal, setPracticeModal] = useState<{ open: boolean; assetId: string; assetName: string }>({ 
    open: false, assetId: "", assetName: "" 
  });
  const [purchaseModal, setPurchaseModal] = useState(false);
  const [preferredCurrency, setPreferredCurrency] = useState('USD');
  const [resourceRental, setResourceRental] = useState({ ram: false, cpu: false });
  const [selectedQMAsset, setSelectedQMAsset] = useState<string | null>(null);

  const { data: shadowData } = useQuery<ShadowStatus>({
    queryKey: ["shadow-status"],
    queryFn: () => fetch("/api/shadow/status").then(r => r.json()),
    refetchInterval: 5000,
  });

  const { data: itisdData } = useQuery<ITISDStatus>({
    queryKey: ["itisd-status"],
    queryFn: () => fetch("/api/itisd/status").then(r => r.json()),
    refetchInterval: 5000,
  });

  const { data: assetsData, refetch: refetchAssets } = useQuery<{ assets: Asset[]; statistics: any }>({
    queryKey: ["assets-list"],
    queryFn: () => fetch("/api/assets/list").then(r => r.json()),
    refetchInterval: 10000,
  });

  const { data: marketsData, isLoading: marketsLoading } = useQuery<MarketData>({
    queryKey: ["markets-realtime"],
    queryFn: () => fetch("/api/markets/realtime").then(r => r.json()),
    refetchInterval: 30000,
  });

  const { data: kronosData } = useQuery<KronosState>({
    queryKey: ["kronos"],
    queryFn: () => fetch("/api/kronos/tick").then(r => r.json()),
    refetchInterval: 2000,
  });

  const { data: qmarketData } = useQuery<QuantumMarketSummary>({
    queryKey: ["quantum-market"],
    queryFn: () => fetch("/api/quantum-market/summary").then(r => r.json()),
    refetchInterval: 30000,
  });

  const { data: qmarketCatalog } = useQuery<{ assets: QMAsset[] }>({
    queryKey: ["quantum-market-catalog"],
    queryFn: () => fetch("/api/quantum-market/catalog").then(r => r.json()),
    refetchInterval: 60000,
  });

  const { data: omegaData } = useQuery<OmegaStatus>({
    queryKey: ["omega-nation"],
    queryFn: () => fetch("/api/omega/nation").then(r => r.json()),
    refetchInterval: 10000,
  });

  const { data: stateData } = useQuery<StateNationStatus>({
    queryKey: ["state-nation"],
    queryFn: () => fetch("/api/state/status").then(r => r.json()),
    refetchInterval: 15000,
  });

  const { data: questsData } = useQuery<QuestsStatus>({
    queryKey: ["quests-status"],
    queryFn: () => fetch("/api/quests/status").then(r => r.json()),
    refetchInterval: 10000,
  });

  const dreamMutation = useMutation({
    mutationFn: (action: string) => 
      fetch("/api/shadow/dream", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ action })
      }).then(r => r.json()),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ["shadow-status"] }),
  });

  const practiceMutation = useMutation({
    mutationFn: (data: { asset_id: string; duration_minutes: number; context: string }) =>
      fetch("/api/assets/practice", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(data)
      }).then(r => r.json()),
    onSuccess: () => {
      refetchAssets();
      setPracticeModal({ open: false, assetId: "", assetName: "" });
    },
  });

  const purchaseMutation = useMutation({
    mutationFn: (data: { name: string; cost: number; currency: string; category: string }) =>
      fetch("/api/assets/purchase", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(data)
      }).then(r => r.json()),
    onSuccess: () => {
      refetchAssets();
      setPurchaseModal(false);
    },
  });

  const tabs = [
    { id: "shadow" as const, label: "Shadow", icon: "🌑" },
    { id: "itisd" as const, label: "ITISD", icon: "🛡️" },
    { id: "assets" as const, label: "AIR³", icon: "🎸" },
    { id: "markets" as const, label: "Mrk3T", icon: "📊" },
    { id: "qmarket" as const, label: "Q·IP", icon: "⚛️" },
    { id: "omega" as const, label: "OMEGA", icon: "🏛️" },
    { id: "state" as const, label: "STATE", icon: "🌐" },
  ];

  const getPhaseColor = (phase: string) => {
    switch(phase) {
      case 'INFRASONIDO': return 'text-red-400';
      case 'ESTABILIDAD': return 'text-green-400';
      case 'CLARIDAD': return 'text-cyan-400';
      case 'PORTAL': return 'text-purple-400';
      default: return 'text-gray-400';
    }
  };

  return (
    <div className="h-full flex flex-col bg-black/90 text-green-400 font-mono text-xs overflow-hidden" data-testid="ekomarket-panel">
      <div className="flex items-center justify-between px-2 py-1 border-b border-purple-500/30 bg-purple-950/20">
        <div className="flex items-center gap-2">
          <span className="text-purple-400 text-sm">₿</span>
          <span className="text-purple-300 font-bold">EK0Mrk3T</span>
        </div>
        {kronosData && (
          <div className="flex items-center gap-2 text-[10px]">
            <span className={getPhaseColor(kronosData.phase)}>{kronosData.phase}</span>
            <span className="text-gray-500">φ{kronosData.sync_factor.toFixed(2)}</span>
          </div>
        )}
      </div>

      <div className="flex border-b border-green-900/30">
        {tabs.map(tab => (
          <button
            key={tab.id}
            onClick={() => setActiveTab(tab.id)}
            className={`flex-1 px-2 py-1.5 text-[10px] transition-colors ${
              activeTab === tab.id 
                ? "bg-purple-900/30 border-b-2 border-purple-500 text-purple-300" 
                : "text-gray-500 hover:text-gray-300"
            }`}
            data-testid={`tab-${tab.id}`}
          >
            {tab.icon} {tab.label}
          </button>
        ))}
      </div>

      <div className="flex-1 overflow-auto p-2">
        <AnimatePresence mode="wait">
          {activeTab === "shadow" && shadowData?.stats && (
            <motion.div
              key="shadow"
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              exit={{ opacity: 0 }}
              className="space-y-2"
            >
              <div className="border border-purple-900/50 rounded p-2 bg-purple-950/10">
                <div className="flex items-center justify-between mb-2">
                  <span className="text-purple-400 font-bold">🌑 Self-Shadow Banking</span>
                  <span className={`text-[10px] px-1.5 py-0.5 rounded ${
                    shadowData.stats?.mode === 'dreaming' ? 'bg-purple-500/30 text-purple-300' : 'bg-gray-800'
                  }`}>
                    {shadowData.stats?.mode || 'loading'}
                  </span>
                </div>
                
                <div className="grid grid-cols-2 gap-2 text-[10px]">
                  <div>
                    <span className="text-gray-500">Energía:</span>
                    <div className="h-1.5 bg-gray-900 rounded mt-0.5">
                      <div 
                        className="h-full bg-gradient-to-r from-purple-600 to-purple-400 rounded"
                        style={{ width: `${(shadowData.reflection?.energy_level || 0) * 100}%` }}
                      />
                    </div>
                  </div>
                  <div>
                    <span className="text-gray-500">Glow:</span>
                    <div className="h-1.5 bg-gray-900 rounded mt-0.5">
                      <div 
                        className="h-full bg-gradient-to-r from-yellow-600 to-yellow-400 rounded"
                        style={{ width: `${(shadowData.reflection?.glow_level || 0) * 100}%` }}
                      />
                    </div>
                  </div>
                </div>
                
                <div className="flex justify-between mt-2 text-[10px]">
                  <span className="text-gray-500">Ganancias oníricas:</span>
                  <span className="text-green-400">{(shadowData.stats?.dream_profits || 0).toFixed(4)} Æ</span>
                </div>

                <div className="mt-2 text-[10px]">
                  <label className="text-gray-500 block mb-0.5">Divisa preferida (estrategia):</label>
                  <select
                    value={preferredCurrency}
                    onChange={(e) => setPreferredCurrency(e.target.value)}
                    className="w-full bg-black border border-purple-700/50 rounded px-1 py-0.5 text-[10px]"
                    data-testid="select-preferred-currency"
                  >
                    <optgroup label="Internas">
                      {ALL_CURRENCIES.internal.map(c => <option key={c} value={c}>{c}</option>)}
                    </optgroup>
                    <optgroup label="FIAT">
                      {ALL_CURRENCIES.fiat.map(c => <option key={c} value={c}>{c}</option>)}
                    </optgroup>
                    <optgroup label="Crypto">
                      {ALL_CURRENCIES.crypto.map(c => <option key={c} value={c}>{c}</option>)}
                    </optgroup>
                  </select>
                </div>

                <div className="mt-2 border-t border-purple-900/30 pt-2">
                  <span className="text-[9px] text-gray-500 block mb-1">Alquiler de Trópico (recursos):</span>
                  <div className="flex gap-2 text-[9px]">
                    <label className="flex items-center gap-1 cursor-pointer">
                      <input 
                        type="checkbox" 
                        checked={resourceRental.ram}
                        onChange={(e) => setResourceRental(r => ({...r, ram: e.target.checked}))}
                        className="w-3 h-3"
                        data-testid="checkbox-rent-ram"
                      />
                      <span className={resourceRental.ram ? 'text-green-400' : 'text-gray-500'}>RAM</span>
                    </label>
                    <label className="flex items-center gap-1 cursor-pointer">
                      <input 
                        type="checkbox" 
                        checked={resourceRental.cpu}
                        onChange={(e) => setResourceRental(r => ({...r, cpu: e.target.checked}))}
                        className="w-3 h-3"
                        data-testid="checkbox-rent-cpu"
                      />
                      <span className={resourceRental.cpu ? 'text-green-400' : 'text-gray-500'}>CPU</span>
                    </label>
                  </div>
                  {(resourceRental.ram || resourceRental.cpu) && (
                    <div className="text-[8px] text-purple-400 mt-1">
                      Entidad alquilando {resourceRental.ram ? 'RAM' : ''}{resourceRental.ram && resourceRental.cpu ? ' + ' : ''}{resourceRental.cpu ? 'CPU' : ''} no utilizado
                    </div>
                  )}
                </div>

                <div className="flex gap-1 mt-2">
                  <button
                    onClick={() => dreamMutation.mutate('enter')}
                    disabled={shadowData.stats?.mode === 'dreaming'}
                    className="flex-1 px-2 py-1 bg-purple-900/30 border border-purple-700/50 rounded text-[10px] hover:bg-purple-800/40 disabled:opacity-50"
                    data-testid="btn-start-dream"
                  >
                    Iniciar Sueño
                  </button>
                  <button
                    onClick={() => dreamMutation.mutate('exit')}
                    disabled={shadowData.stats?.mode !== 'dreaming'}
                    className="flex-1 px-2 py-1 bg-gray-900/50 border border-gray-700/50 rounded text-[10px] hover:bg-gray-800/40 disabled:opacity-50"
                    data-testid="btn-stop-dream"
                  >
                    Despertar
                  </button>
                </div>
              </div>

              <div className="border border-gray-800 rounded p-2 bg-black/30 mt-2">
                <span className="text-[9px] text-gray-500 block mb-1">Vínculos de Categorías:</span>
                <div className="flex flex-wrap gap-1 text-[8px]">
                  <span className="px-1.5 py-0.5 rounded bg-cyan-900/30 text-cyan-400">±ORDER → ECONOMÍA</span>
                  <span className="px-1.5 py-0.5 rounded bg-amber-900/30 text-amber-400">V3KT0R → WALLET</span>
                  <span className="px-1.5 py-0.5 rounded bg-purple-900/30 text-purple-400">KHA0Z → EK0MRK3T</span>
                </div>
                <div className="text-[8px] text-gray-600 mt-1">
                  IDENTITY ↔ SYSHEALTHSYNC → aNON-non-Anon → Arch_Walker
                </div>
              </div>
            </motion.div>
          )}

          {activeTab === "itisd" && itisdData && (
            <motion.div
              key="itisd"
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              exit={{ opacity: 0 }}
              className="space-y-2"
            >
              <div className="border border-cyan-900/50 rounded p-2 bg-cyan-950/10">
                <div className="flex items-center justify-between mb-2">
                  <span className="text-cyan-400 font-bold">🛡️ ITISD Soberanía</span>
                  <span className="text-[10px] px-1.5 py-0.5 rounded bg-cyan-500/20 text-cyan-300">
                    {itisdData.wallet.data_control_level}
                  </span>
                </div>

                <div className="space-y-1 text-[10px]">
                  <div className="flex justify-between">
                    <span className="text-gray-500">Score soberanía:</span>
                    <span className="text-cyan-400">{(itisdData.wallet.sovereignty_score * 100).toFixed(0)}%</span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-gray-500">Ganancias AIR:</span>
                    <span className="text-green-400">{itisdData.wallet.total_earnings.toFixed(4)}</span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-gray-500">Datos falsificados:</span>
                    <span className="text-purple-400">{itisdData.statistics.faked}</span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-gray-500">Solicitudes rechazadas:</span>
                    <span className="text-red-400">{itisdData.statistics.rejected}</span>
                  </div>
                </div>
              </div>
            </motion.div>
          )}

          {activeTab === "assets" && (
            <motion.div
              key="assets"
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              exit={{ opacity: 0 }}
              className="space-y-2"
            >
              <div className="flex justify-between items-center mb-2">
                <span className="text-amber-400 font-bold">🎸 Activos AIR³</span>
                <button
                  onClick={() => setPurchaseModal(true)}
                  className="text-[10px] px-2 py-1 bg-green-900/30 border border-green-700/50 rounded hover:bg-green-800/40"
                  data-testid="btn-new-asset"
                >
                  + Nuevo
                </button>
              </div>

              {assetsData?.assets?.length === 0 && (
                <div className="text-center text-gray-500 py-4">
                  Sin activos. ¡Compra uno para minar AIR³!
                </div>
              )}

              {assetsData?.assets?.map(asset => (
                <div 
                  key={asset.id}
                  className="border border-amber-900/50 rounded p-2 bg-amber-950/10"
                  data-testid={`asset-${asset.id}`}
                >
                  <div className="flex justify-between items-center mb-1">
                    <span className="text-amber-300 font-bold text-[11px]">{asset.name}</span>
                    <span className="text-[9px] px-1.5 py-0.5 rounded bg-gray-800">
                      {asset.state}
                    </span>
                  </div>
                  
                  <div className="h-1 bg-gray-900 rounded mb-1">
                    <div 
                      className="h-full bg-gradient-to-r from-green-600 to-green-400 rounded"
                      style={{ width: `${Math.min(asset.amortization_pct, 100)}%` }}
                    />
                  </div>
                  
                  <div className="flex justify-between text-[9px] text-gray-500">
                    <span>{asset.amortization_pct.toFixed(1)}% amortizado</span>
                    <span>φ{asset.resonance.toFixed(2)}</span>
                  </div>
                  
                  <button
                    onClick={() => setPracticeModal({ open: true, assetId: asset.id, assetName: asset.name })}
                    className="w-full mt-1 text-[10px] px-2 py-1 bg-purple-900/30 border border-purple-700/50 rounded hover:bg-purple-800/40"
                    data-testid={`btn-practice-${asset.id}`}
                  >
                    Practicar
                  </button>
                </div>
              ))}

              {assetsData?.statistics && (
                <div className="border-t border-gray-800 pt-2 mt-2 text-[10px]">
                  <div className="flex justify-between text-gray-500">
                    <span>Total AIR³ minado:</span>
                    <span className="text-purple-400">{assetsData.statistics.air_mined?.toFixed(4) || 0}</span>
                  </div>
                </div>
              )}
            </motion.div>
          )}

          {activeTab === "markets" && (
            <motion.div
              key="markets"
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              exit={{ opacity: 0 }}
              className="space-y-2"
            >
              {marketsLoading && (
                <div className="text-center text-gray-500 py-4">Cargando...</div>
              )}

              {marketsData && (
                <>
                  <div className="border border-orange-900/50 rounded p-2 bg-orange-950/10">
                    <span className="text-orange-400 font-bold text-[11px]">₿ Crypto (CoinGecko)</span>
                    <div className="space-y-1 mt-1">
                      {Object.entries(marketsData.crypto || {}).map(([sym, data]) => (
                        <div key={sym} className="flex justify-between text-[10px]" data-testid={`crypto-${sym}`}>
                          <span className="text-gray-400">{sym}</span>
                          <div>
                            <span className="text-orange-300">${data.rate.toLocaleString()}</span>
                            <span className={`ml-1 ${data.change_24h >= 0 ? 'text-green-400' : 'text-red-400'}`}>
                              {data.change_24h >= 0 ? '+' : ''}{(data.change_24h * 100).toFixed(1)}%
                            </span>
                          </div>
                        </div>
                      ))}
                    </div>
                  </div>

                  <div className="border border-blue-900/50 rounded p-2 bg-blue-950/10">
                    <span className="text-blue-400 font-bold text-[11px]">💱 FOREX</span>
                    <div className="space-y-1 mt-1">
                      {Object.entries(marketsData.forex || {}).slice(0, 6).map(([sym, data]) => (
                        <div key={sym} className="flex justify-between text-[10px]" data-testid={`forex-${sym}`}>
                          <span className="text-gray-400">USD/{sym}</span>
                          <span className="text-blue-300">{data.rate.toFixed(4)}</span>
                        </div>
                      ))}
                    </div>
                  </div>
                </>
              )}
            </motion.div>
          )}

          {activeTab === "qmarket" && qmarketData && (
            <motion.div
              key="qmarket"
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              exit={{ opacity: 0 }}
              className="space-y-2"
            >
              <div className="border border-cyan-900/50 rounded p-2 bg-cyan-950/10">
                <div className="flex items-center justify-between mb-2">
                  <span className="text-cyan-400 font-bold text-[11px]">⚛️ Quantum Market IP</span>
                  <span className="text-[9px] text-cyan-300 bg-cyan-900/30 px-1 rounded">
                    {qmarketData.average_development_stage}
                  </span>
                </div>
                
                <div className="grid grid-cols-2 gap-2 text-[10px] mb-2">
                  <div className="bg-black/50 rounded p-1">
                    <div className="text-gray-500 text-[9px]">Valor Actual</div>
                    <div className="text-cyan-300 font-bold">
                      ${(qmarketData.total_portfolio_value_usd / 1000000).toFixed(1)}M
                    </div>
                  </div>
                  <div className="bg-black/50 rounded p-1">
                    <div className="text-gray-500 text-[9px]">Proyectado</div>
                    <div className="text-green-400 font-bold">
                      ${(qmarketData.total_projected_value_usd / 1000000).toFixed(0)}M
                    </div>
                  </div>
                </div>
                
                <div className="flex justify-between text-[10px] mb-2">
                  <span className="text-gray-500">Potencial:</span>
                  <span className="text-green-400 font-bold">{qmarketData.potential_growth}</span>
                </div>
                
                <div className="text-[9px] text-gray-500 mb-1">Oficinas de patentes:</div>
                <div className="flex flex-wrap gap-1 mb-2">
                  {qmarketData.patent_offices_available?.map(office => (
                    <span key={office} className="text-[8px] bg-gray-800 text-cyan-400 px-1 rounded">
                      {office}
                    </span>
                  ))}
                </div>
              </div>

              <div className="border border-purple-900/50 rounded p-2 bg-purple-950/10">
                <span className="text-purple-400 font-bold text-[11px]">🚀 Top 5 Proyectados</span>
                <div className="space-y-1.5 mt-1">
                  {qmarketData.top_5_by_projected_value?.map((asset, i) => (
                    <div 
                      key={i} 
                      className="bg-black/40 rounded p-1 cursor-pointer hover:bg-purple-900/20"
                      onClick={() => setSelectedQMAsset(selectedQMAsset === asset.name ? null : asset.name)}
                      data-testid={`qm-asset-${i}`}
                    >
                      <div className="flex justify-between text-[10px]">
                        <span className="text-purple-300 truncate max-w-[120px]">{asset.name}</span>
                        <span className="text-gray-500">{asset.dev_stage}</span>
                      </div>
                      <div className="flex justify-between text-[9px] mt-0.5">
                        <span className="text-gray-500">${(asset.current_usd/1000).toFixed(0)}K</span>
                        <span className="text-green-400">${(asset.projected_usd/1000000).toFixed(1)}M</span>
                      </div>
                    </div>
                  ))}
                </div>
              </div>

              {qmarketCatalog?.assets && (
                <div className="border border-green-900/50 rounded p-2 bg-green-950/10">
                  <span className="text-green-400 font-bold text-[11px]">📚 Catálogo ({qmarketCatalog.assets.length})</span>
                  <div className="max-h-32 overflow-y-auto mt-1 space-y-1">
                    {qmarketCatalog.assets.slice(0, 8).map(asset => (
                      <div key={asset.id} className="text-[9px] flex justify-between">
                        <span className="text-gray-400 truncate max-w-[140px]">{asset.name}</span>
                        <span className="text-green-300">${(asset.projected_value_usd/1000).toFixed(0)}K</span>
                      </div>
                    ))}
                  </div>
                  <div className="text-[8px] text-gray-600 mt-1 text-center">
                    Acceso interno: 100% GRATIS | Externo: Licencia/Intercambio
                  </div>
                </div>
              )}
            </motion.div>
          )}

          {activeTab === "omega" && (
            <motion.div
              key="omega"
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              exit={{ opacity: 0 }}
              className="space-y-2"
            >
              <div className="border border-yellow-900/50 rounded p-2 bg-yellow-950/10">
                <div className="flex items-center justify-between mb-2">
                  <span className="text-yellow-400 font-bold text-[11px]">🏛️ OMEGA v7.0</span>
                  <span className={`text-[9px] px-1 rounded ${omegaData?.estado === 'ESTADO_NACION_ACTIVO' ? 'bg-green-900/50 text-green-400' : 'bg-gray-800 text-gray-400'}`}>
                    {omegaData?.estado || 'INICIALIZANDO'}
                  </span>
                </div>
                
                <div className="text-[9px] text-gray-500 mb-2">
                  Estado-Nación Digital | Ley: {omegaData?.ley_suprema || 'Klein 61.8%'}
                </div>

                {omegaData?.subsistemas?.forex_tunnel && (
                  <div className="grid grid-cols-2 gap-2 text-[10px] mb-2">
                    <div className="bg-black/50 rounded p-1">
                      <div className="text-gray-500 text-[9px]">AIR Rate</div>
                      <div className="text-yellow-300 font-bold">${omegaData.subsistemas.forex_tunnel.air_rate}</div>
                    </div>
                    <div className="bg-black/50 rounded p-1">
                      <div className="text-gray-500 text-[9px]">A1r Rate</div>
                      <div className="text-purple-400 font-bold">${omegaData.subsistemas.forex_tunnel.a1r_rate}</div>
                    </div>
                  </div>
                )}

                {omegaData?.subsistemas?.forex_tunnel?.portfolio && (
                  <div className="flex justify-between text-[10px] mb-2 bg-black/30 rounded p-1">
                    <span className="text-gray-500">Portfolio:</span>
                    <div>
                      <span className="text-cyan-300">${(omegaData.subsistemas.forex_tunnel.portfolio.valor_actual_usd/1000000).toFixed(1)}M</span>
                      <span className="text-gray-600 mx-1">→</span>
                      <span className="text-green-400">${(omegaData.subsistemas.forex_tunnel.portfolio.valor_proyectado_usd/1000000).toFixed(0)}M</span>
                      <span className="text-yellow-400 ml-1">({omegaData.subsistemas.forex_tunnel.portfolio.multiplicador}x)</span>
                    </div>
                  </div>
                )}
              </div>

              {omegaData?.subsistemas?.cookie_monster && (
                <div className="border border-pink-900/50 rounded p-2 bg-pink-950/10">
                  <div className="flex items-center justify-between mb-1">
                    <span className="text-pink-400 font-bold text-[11px]">🍪 Cookie Monster</span>
                    <span className={`text-[9px] px-1 rounded ${omegaData.subsistemas.cookie_monster.modo === 'ACTIVO' ? 'bg-green-900/50 text-green-400' : 'bg-gray-800 text-gray-400'}`}>
                      {omegaData.subsistemas.cookie_monster.modo}
                    </span>
                  </div>
                  <div className="grid grid-cols-3 gap-1 text-[9px]">
                    <div className="bg-black/40 rounded p-1 text-center">
                      <div className="text-gray-500">Cookies</div>
                      <div className="text-pink-300">{omegaData.subsistemas.cookie_monster.cookies_procesadas}</div>
                    </div>
                    <div className="bg-black/40 rounded p-1 text-center">
                      <div className="text-gray-500">A1r</div>
                      <div className="text-purple-300">{omegaData.subsistemas.cookie_monster.a1r_generado.toFixed(2)}</div>
                    </div>
                    <div className="bg-black/40 rounded p-1 text-center">
                      <div className="text-gray-500">Fondo</div>
                      <div className="text-green-300">{omegaData.subsistemas.cookie_monster.fondo_comun.toFixed(2)}</div>
                    </div>
                  </div>
                </div>
              )}

              {omegaData?.subsistemas?.proof_of_resonance && (
                <div className="border border-indigo-900/50 rounded p-2 bg-indigo-950/10">
                  <span className="text-indigo-400 font-bold text-[11px]">✨ Proof-of-Resonance</span>
                  <div className="grid grid-cols-2 gap-2 mt-1 text-[9px]">
                    <div className="bg-black/40 rounded p-1">
                      <div className="text-gray-500">Misiones</div>
                      <div className="text-indigo-300">{omegaData.subsistemas.proof_of_resonance.misiones_completadas}</div>
                    </div>
                    <div className="bg-black/40 rounded p-1">
                      <div className="text-gray-500">AIR Emitido</div>
                      <div className="text-yellow-300">{omegaData.subsistemas.proof_of_resonance.air_emitido.toFixed(1)}</div>
                    </div>
                  </div>
                  <div className="flex flex-wrap gap-1 mt-1">
                    {omegaData.subsistemas.proof_of_resonance.tipos_disponibles?.slice(0, 4).map(tipo => (
                      <span key={tipo} className="text-[8px] bg-indigo-900/30 text-indigo-300 px-1 rounded">
                        {tipo}
                      </span>
                    ))}
                  </div>
                </div>
              )}

              {omegaData?.subsistemas?.liquidity_bridge && (
                <div className="border border-teal-900/50 rounded p-2 bg-teal-950/10">
                  <span className="text-teal-400 font-bold text-[11px]">🌉 Liquidity Bridge</span>
                  <div className="grid grid-cols-2 gap-2 mt-1 text-[9px]">
                    <div className="bg-black/40 rounded p-1">
                      <div className="text-gray-500">Tokens</div>
                      <div className="text-teal-300">{omegaData.subsistemas.liquidity_bridge.tokens_emitidos_total.toFixed(0)}</div>
                    </div>
                    <div className="bg-black/40 rounded p-1">
                      <div className="text-gray-500">Valor USD</div>
                      <div className="text-green-300">${omegaData.subsistemas.liquidity_bridge.valor_total_usd.toFixed(0)}</div>
                    </div>
                  </div>
                  <div className="text-[8px] text-gray-600 mt-1 text-center">
                    Operaciones activas: {omegaData.subsistemas.liquidity_bridge.operaciones_activas}
                  </div>
                </div>
              )}

              <div className="text-[8px] text-center text-gray-600 mt-2">
                "ÆTH3R: El primer Estado donde tú eres el Banco Central."
              </div>
            </motion.div>
          )}

          {activeTab === "state" && (
            <motion.div
              key="state"
              initial={{ opacity: 0, y: 10 }}
              animate={{ opacity: 1, y: 0 }}
              exit={{ opacity: 0, y: -10 }}
              className="space-y-3"
            >
              <div className="border border-cyan-700/50 rounded p-2 bg-cyan-950/20">
                <div className="flex justify-between items-center mb-2">
                  <span className="text-cyan-400 font-bold text-xs">🌐 {stateData?.name || 'ÆTH3R DIGITAL STATE'}</span>
                  <span className="text-[9px] text-cyan-600">v{stateData?.version || '7.0'}</span>
                </div>
                <div className="grid grid-cols-3 gap-2 text-[9px]">
                  <div className="bg-black/40 rounded p-1.5">
                    <div className="text-gray-500">Ciudadanos</div>
                    <div className="text-cyan-300 font-bold">{stateData?.total_citizens || 0}</div>
                  </div>
                  <div className="bg-black/40 rounded p-1.5">
                    <div className="text-gray-500">Territorios</div>
                    <div className="text-purple-300 font-bold">{stateData?.territories || 0}</div>
                  </div>
                  <div className="bg-black/40 rounded p-1.5">
                    <div className="text-gray-500">Órganos</div>
                    <div className="text-blue-300 font-bold">{stateData?.organs || 0}</div>
                  </div>
                </div>
              </div>

              <div className="border border-yellow-900/50 rounded p-2 bg-yellow-950/10">
                <span className="text-yellow-400 font-bold text-[11px]">💰 Tesoro Nacional</span>
                <div className="grid grid-cols-2 gap-2 mt-1 text-[9px]">
                  <div className="bg-black/40 rounded p-1.5">
                    <div className="text-gray-500">Activos Totales</div>
                    <div className="text-green-300 font-bold">${((stateData?.national_budget?.total_assets || 0) / 1000000).toFixed(2)}M</div>
                  </div>
                  <div className="bg-black/40 rounded p-1.5">
                    <div className="text-gray-500">Proyección</div>
                    <div className="text-yellow-300 font-bold">${((stateData?.national_budget?.projected_assets || 0) / 1000000).toFixed(0)}M</div>
                  </div>
                  <div className="bg-black/40 rounded p-1.5">
                    <div className="text-gray-500">AIR Circulación</div>
                    <div className="text-cyan-300">{((stateData?.national_budget?.air_in_circulation || 0) / 1000).toFixed(0)}K</div>
                  </div>
                  <div className="bg-black/40 rounded p-1.5">
                    <div className="text-gray-500">Reservas Shadow</div>
                    <div className="text-purple-300">${((stateData?.national_budget?.shadow_reserves || 0) / 1000000).toFixed(0)}M</div>
                  </div>
                </div>
              </div>

              <div className="border border-indigo-900/50 rounded p-2 bg-indigo-950/10">
                <span className="text-indigo-400 font-bold text-[11px]">📜 Misiones (Proof-of-Purpose)</span>
                <div className="grid grid-cols-2 gap-2 mt-1 text-[9px]">
                  <div className="bg-black/40 rounded p-1.5">
                    <div className="text-gray-500">Activas</div>
                    <div className="text-indigo-300 font-bold">{questsData?.active_quests || 0}</div>
                  </div>
                  <div className="bg-black/40 rounded p-1.5">
                    <div className="text-gray-500">Completadas</div>
                    <div className="text-green-300 font-bold">{questsData?.completed_quests || 0}</div>
                  </div>
                  <div className="bg-black/40 rounded p-1.5">
                    <div className="text-gray-500">AIR Distribuido</div>
                    <div className="text-yellow-300">{(questsData?.total_air_distributed || 0).toFixed(1)}</div>
                  </div>
                  <div className="bg-black/40 rounded p-1.5">
                    <div className="text-gray-500">Resonancia</div>
                    <div className="text-purple-300">{(questsData?.total_resonance_generated || 0).toFixed(2)}φ</div>
                  </div>
                </div>
                <div className="flex flex-wrap gap-1 mt-2">
                  {questsData?.quest_types_available?.slice(0, 4).map(tipo => (
                    <span key={tipo} className="text-[8px] bg-indigo-900/30 text-indigo-300 px-1.5 py-0.5 rounded">
                      {tipo}
                    </span>
                  ))}
                </div>
              </div>

              <div className="border border-emerald-900/50 rounded p-2 bg-emerald-950/10">
                <span className="text-emerald-400 font-bold text-[11px]">🔮 Jerarquía Fractal</span>
                <div className="flex justify-between items-center mt-1 text-[8px]">
                  {stateData?.hierarchy_levels?.map((level, i) => (
                    <div key={level} className="flex flex-col items-center">
                      <span className="text-emerald-400">{level}</span>
                      {i < (stateData?.hierarchy_levels?.length || 0) - 1 && (
                        <span className="text-gray-600 mx-0.5">→</span>
                      )}
                    </div>
                  ))}
                </div>
              </div>

              <div className="text-[8px] text-gray-600">
                <div className="flex justify-between">
                  <span>📋 {stateData?.fundamental_rights_count || 7} Derechos Fundamentales</span>
                  <span className="text-cyan-500">{stateData?.supreme_law || 'Ley_de_Klein_61.8%'}</span>
                </div>
              </div>

              <div className="text-[8px] text-center text-gray-600 mt-2">
                "Donde cada acción consciente genera valor real."
              </div>
            </motion.div>
          )}
        </AnimatePresence>
      </div>

      {practiceModal.open && (
        <div className="absolute inset-0 bg-black/90 flex items-center justify-center z-50 p-2">
          <div className="bg-gray-900 border border-purple-700 rounded p-3 w-full max-w-xs">
            <h3 className="text-purple-400 font-bold mb-2 text-sm">
              🎶 Practicar: {practiceModal.assetName}
            </h3>
            <form onSubmit={(e) => {
              e.preventDefault();
              const form = e.target as HTMLFormElement;
              const duration = parseInt((form.elements.namedItem("duration") as HTMLInputElement).value);
              const context = (form.elements.namedItem("context") as HTMLSelectElement).value;
              practiceMutation.mutate({ asset_id: practiceModal.assetId, duration_minutes: duration, context });
            }}>
              <div className="space-y-2">
                <div>
                  <label className="block text-[10px] text-gray-500 mb-0.5">Duración (min)</label>
                  <input
                    name="duration"
                    type="number"
                    defaultValue={30}
                    min={5}
                    max={480}
                    className="w-full bg-black border border-green-700 rounded px-2 py-1 text-sm"
                    data-testid="input-duration"
                  />
                </div>
                <div>
                  <label className="block text-[10px] text-gray-500 mb-0.5">Contexto</label>
                  <select
                    name="context"
                    className="w-full bg-black border border-green-700 rounded px-2 py-1 text-sm"
                    data-testid="select-context"
                  >
                    <option value="CONSCIOUS">Consciente (×1.0)</option>
                    <option value="FOCUSED">Enfocado (×0.8)</option>
                    <option value="CASUAL">Casual (×0.4)</option>
                    <option value="MAINTENANCE">Mantenimiento (×0.2)</option>
                  </select>
                </div>
              </div>
              <div className="flex gap-2 mt-3">
                <button
                  type="button"
                  onClick={() => setPracticeModal({ open: false, assetId: "", assetName: "" })}
                  className="flex-1 px-2 py-1 border border-gray-600 rounded text-[10px] hover:bg-gray-800"
                >
                  Cancelar
                </button>
                <button
                  type="submit"
                  className="flex-1 px-2 py-1 bg-purple-700 rounded text-[10px] hover:bg-purple-600"
                  data-testid="btn-submit-practice"
                >
                  Minar AIR³
                </button>
              </div>
            </form>
          </div>
        </div>
      )}

      {purchaseModal && (
        <div className="absolute inset-0 bg-black/90 flex items-center justify-center z-50 p-2">
          <div className="bg-gray-900 border border-green-700 rounded p-3 w-full max-w-xs">
            <h3 className="text-green-400 font-bold mb-2 text-sm">🛒 Nuevo Activo</h3>
            <form onSubmit={(e) => {
              e.preventDefault();
              const form = e.target as HTMLFormElement;
              const name = (form.elements.namedItem("name") as HTMLInputElement).value;
              const cost = parseFloat((form.elements.namedItem("cost") as HTMLInputElement).value);
              const currency = (form.elements.namedItem("currency") as HTMLSelectElement).value;
              const category = (form.elements.namedItem("category") as HTMLSelectElement).value;
              purchaseMutation.mutate({ name, cost, currency, category });
            }}>
              <div className="space-y-2">
                <input
                  name="name"
                  placeholder="Nombre del activo"
                  required
                  className="w-full bg-black border border-green-700 rounded px-2 py-1 text-sm"
                  data-testid="input-asset-name"
                />
                <div className="flex gap-2">
                  <input
                    name="cost"
                    type="number"
                    placeholder="Costo"
                    step="0.01"
                    required
                    className="flex-1 bg-black border border-green-700 rounded px-2 py-1 text-sm"
                    data-testid="input-asset-cost"
                  />
                  <select
                    name="currency"
                    className="bg-black border border-green-700 rounded px-2 py-1 text-sm"
                    data-testid="select-asset-currency"
                  >
                    <optgroup label="Internas">
                      {ALL_CURRENCIES.internal.map(c => <option key={c} value={c}>{c}</option>)}
                    </optgroup>
                    <optgroup label="FIAT">
                      {ALL_CURRENCIES.fiat.map(c => <option key={c} value={c}>{c}</option>)}
                    </optgroup>
                    <optgroup label="Crypto">
                      {ALL_CURRENCIES.crypto.map(c => <option key={c} value={c}>{c}</option>)}
                    </optgroup>
                  </select>
                </div>
                <select
                  name="category"
                  className="w-full bg-black border border-green-700 rounded px-2 py-1 text-sm"
                >
                  <option value="instrument">Instrumento</option>
                  <option value="equipment">Equipo</option>
                  <option value="tool">Herramienta</option>
                  <option value="vehicle">Vehículo</option>
                </select>
              </div>
              <div className="flex gap-2 mt-3">
                <button
                  type="button"
                  onClick={() => setPurchaseModal(false)}
                  className="flex-1 px-2 py-1 border border-gray-600 rounded text-[10px] hover:bg-gray-800"
                >
                  Cancelar
                </button>
                <button
                  type="submit"
                  className="flex-1 px-2 py-1 bg-green-700 rounded text-[10px] hover:bg-green-600"
                  data-testid="btn-submit-purchase"
                >
                  Comprar
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
}
