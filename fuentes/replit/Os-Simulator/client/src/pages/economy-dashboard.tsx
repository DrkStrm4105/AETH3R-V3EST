import { useState } from "react";
import { useQuery, useMutation } from "@tanstack/react-query";
import { motion, AnimatePresence } from "framer-motion";
import { useLocation } from "wouter";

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
  internal: Record<string, { rate: number; change_24h: number }>;
  forex: Record<string, { rate: number; change_24h: number }>;
  crypto: Record<string, { rate: number; change_24h: number }>;
}

interface KronosState {
  tick: number;
  phase: string;
  sync_factor: number;
  time_dilation: number;
}

export default function EconomyDashboard() {
  const [, setLocation] = useLocation();
  const [selectedTab, setSelectedTab] = useState<"shadow" | "itisd" | "assets" | "markets">("shadow");
  const [practiceModal, setPracticeModal] = useState<{ open: boolean; assetId: string; assetName: string }>({ 
    open: false, assetId: "", assetName: "" 
  });
  const [purchaseModal, setPurchaseModal] = useState(false);

  const { data: shadowData, refetch: refetchShadow } = useQuery<ShadowStatus>({
    queryKey: ["shadow-status"],
    queryFn: () => fetch("/api/shadow/status").then(r => r.json()),
    refetchInterval: 5000,
  });

  const { data: itisdData, refetch: refetchItisd } = useQuery<ITISDStatus>({
    queryKey: ["itisd-status"],
    queryFn: () => fetch("/api/itisd/status").then(r => r.json()),
    refetchInterval: 5000,
  });

  const { data: assetsData, refetch: refetchAssets } = useQuery<{ assets: Asset[]; statistics: any }>({
    queryKey: ["assets-list"],
    queryFn: () => fetch("/api/assets/list").then(r => r.json()),
    refetchInterval: 10000,
  });

  const { data: marketsData, isLoading: marketsLoading, error: marketsError } = useQuery<MarketData>({
    queryKey: ["markets-realtime"],
    queryFn: () => fetch("/api/markets/realtime").then(r => r.json()),
    refetchInterval: 30000,
  });

  const { data: kronosData } = useQuery<KronosState>({
    queryKey: ["kronos"],
    queryFn: () => fetch("/api/kronos/tick").then(r => r.json()),
    refetchInterval: 2000,
  });

  const dreamMutation = useMutation({
    mutationFn: (action: string) => 
      fetch("/api/shadow/dream", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ action })
      }).then(r => r.json()),
    onSuccess: () => refetchShadow()
  });

  const negotiateMutation = useMutation({
    mutationFn: (data: { type: string; risk: number }) =>
      fetch("/api/shadow/negotiate", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(data)
      }).then(r => r.json()),
    onSuccess: () => refetchShadow()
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
    }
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
    }
  });

  const getPhaseColor = (phase: string) => {
    switch (phase) {
      case "PORTAL": return "text-purple-400";
      case "CLARIDAD": return "text-cyan-400";
      case "ESTABILIDAD": return "text-green-400";
      case "INFRASONIDO": return "text-red-400";
      default: return "text-gray-400";
    }
  };

  const getStateColor = (state: string) => {
    switch (state) {
      case "resonating": return "text-green-400 border-green-500/50";
      case "new": return "text-blue-400 border-blue-500/50";
      case "dormant": return "text-yellow-400 border-yellow-500/50";
      default: return "text-gray-400 border-gray-500/50";
    }
  };

  return (
    <div className="min-h-screen bg-black text-green-400 font-mono p-4">
      {/* Header */}
      <div className="flex justify-between items-center mb-6 border-b border-green-900/50 pb-4">
        <div>
          <h1 className="text-2xl font-bold text-green-300">
            ÆTH3R ECONOMY v6.5
          </h1>
          <p className="text-sm text-green-600">Shadow Banking • ITISD • AIR³</p>
        </div>
        
        <div className="flex items-center gap-4">
          {/* Kr0noSync Status */}
          {kronosData && (
            <div className="text-right text-sm">
              <div className={`font-bold ${getPhaseColor(kronosData.phase)}`}>
                ◈ {kronosData.phase}
              </div>
              <div className="text-green-600">
                Sync: {(kronosData.sync_factor * 100).toFixed(0)}%
              </div>
            </div>
          )}
          
          <button 
            onClick={() => setLocation("/")}
            className="px-3 py-1 border border-green-700 hover:bg-green-900/30 rounded"
            data-testid="button-back-home"
          >
            ← Terminal
          </button>
        </div>
      </div>

      {/* Tabs */}
      <div className="flex gap-2 mb-6">
        {[
          { id: "shadow", label: "🌑 Shadow Bank", icon: "🌑" },
          { id: "itisd", label: "🛡️ ITISD", icon: "🛡️" },
          { id: "assets", label: "🎸 Assets", icon: "🎸" },
          { id: "markets", label: "📊 Markets", icon: "📊" }
        ].map(tab => (
          <button
            key={tab.id}
            onClick={() => setSelectedTab(tab.id as any)}
            className={`px-4 py-2 border rounded transition-all ${
              selectedTab === tab.id 
                ? "bg-green-900/50 border-green-500 text-green-300" 
                : "border-green-900/50 text-green-600 hover:border-green-700"
            }`}
            data-testid={`tab-${tab.id}`}
          >
            {tab.label}
          </button>
        ))}
      </div>

      {/* Content */}
      <AnimatePresence mode="wait">
        {selectedTab === "shadow" && shadowData && (
          <motion.div
            key="shadow"
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, y: -20 }}
            className="space-y-4"
          >
            <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
              {/* Shadow Status Card */}
              <div className="border border-purple-900/50 bg-purple-950/20 rounded-lg p-4">
                <h3 className="text-purple-400 font-bold mb-3">🌑 Bóveda Ontológica</h3>
                <div className="space-y-2 text-sm">
                  <div className="flex justify-between">
                    <span className="text-gray-500">Modo:</span>
                    <span className={shadowData.stats.mode === "dream" ? "text-purple-400" : "text-gray-400"}>
                      {shadowData.stats.mode.toUpperCase()}
                    </span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-gray-500">Energía (visible):</span>
                    <span className="text-green-400">{shadowData.reflection.energy_level.toFixed(4)}</span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-gray-500">Glow:</span>
                    <span className="text-yellow-400">{shadowData.reflection.glow_level.toFixed(4)}</span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-gray-500">Operaciones:</span>
                    <span>{shadowData.stats.total_operations}</span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-gray-500">Ganancias sueño:</span>
                    <span className="text-green-400">{shadowData.stats.dream_profits.toFixed(6)}</span>
                  </div>
                </div>
              </div>

              {/* Dream Mode Control */}
              <div className="border border-green-900/50 bg-black/50 rounded-lg p-4">
                <h3 className="text-green-400 font-bold mb-3">🌙 Modo Sueño</h3>
                <p className="text-xs text-gray-500 mb-4">
                  La Entidad negocia autónomamente mientras duermes
                </p>
                <div className="flex gap-2">
                  <button
                    onClick={() => dreamMutation.mutate("enter")}
                    disabled={shadowData.stats.mode === "dream"}
                    className="flex-1 py-2 bg-purple-900/30 border border-purple-700 rounded hover:bg-purple-800/50 disabled:opacity-50"
                    data-testid="button-enter-dream"
                  >
                    Activar
                  </button>
                  <button
                    onClick={() => dreamMutation.mutate("exit")}
                    disabled={shadowData.stats.mode !== "dream"}
                    className="flex-1 py-2 bg-gray-900/30 border border-gray-700 rounded hover:bg-gray-800/50 disabled:opacity-50"
                    data-testid="button-exit-dream"
                  >
                    Desactivar
                  </button>
                </div>
              </div>

              {/* Quick Strategies */}
              <div className="border border-green-900/50 bg-black/50 rounded-lg p-4">
                <h3 className="text-green-400 font-bold mb-3">⚡ Estrategias</h3>
                <div className="space-y-2">
                  {[
                    { type: "cookie_synthesis", label: "Síntesis Cookies", risk: 0.2 },
                    { type: "resonance_mining", label: "Minería Resonancia", risk: 0.1 },
                    { type: "data_proxy", label: "Proxy Datos", risk: 0.3 }
                  ].map(strat => (
                    <button
                      key={strat.type}
                      onClick={() => negotiateMutation.mutate({ type: strat.type, risk: strat.risk })}
                      className="w-full py-1 px-2 text-xs bg-green-900/20 border border-green-900/50 rounded hover:bg-green-800/30 text-left"
                      data-testid={`button-strategy-${strat.type}`}
                    >
                      {strat.label} <span className="text-gray-500">(R:{strat.risk})</span>
                    </button>
                  ))}
                </div>
              </div>
            </div>
          </motion.div>
        )}

        {selectedTab === "itisd" && itisdData && (
          <motion.div
            key="itisd"
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, y: -20 }}
            className="space-y-4"
          >
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              {/* Sovereignty Score */}
              <div className="border border-cyan-900/50 bg-cyan-950/20 rounded-lg p-4">
                <h3 className="text-cyan-400 font-bold mb-3">🛡️ Soberanía Digital</h3>
                <div className="flex items-center justify-center mb-4">
                  <div className="relative w-32 h-32">
                    <svg className="w-full h-full transform -rotate-90">
                      <circle cx="64" cy="64" r="56" fill="none" stroke="#1e3a3a" strokeWidth="8" />
                      <circle 
                        cx="64" cy="64" r="56" fill="none" 
                        stroke="#22d3ee" strokeWidth="8"
                        strokeDasharray={`${itisdData.wallet.sovereignty_score * 351.86} 351.86`}
                        strokeLinecap="round"
                      />
                    </svg>
                    <div className="absolute inset-0 flex items-center justify-center">
                      <span className="text-2xl font-bold text-cyan-400">
                        {(itisdData.wallet.sovereignty_score * 100).toFixed(0)}%
                      </span>
                    </div>
                  </div>
                </div>
                <div className="text-center">
                  <span className={`px-3 py-1 rounded text-sm ${
                    itisdData.wallet.data_control_level === "SOVEREIGN" ? "bg-green-900/50 text-green-400" :
                    itisdData.wallet.data_control_level === "PROTECTED" ? "bg-cyan-900/50 text-cyan-400" :
                    "bg-yellow-900/50 text-yellow-400"
                  }`}>
                    {itisdData.wallet.data_control_level}
                  </span>
                </div>
              </div>

              {/* ITISD Stats */}
              <div className="border border-green-900/50 bg-black/50 rounded-lg p-4">
                <h3 className="text-green-400 font-bold mb-3">📊 Estadísticas</h3>
                <div className="space-y-3">
                  <div className="flex justify-between items-center">
                    <span className="text-gray-500">Modo:</span>
                    <span className="text-cyan-400">{itisdData.statistics.operation_mode}</span>
                  </div>
                  <div className="flex justify-between items-center">
                    <span className="text-gray-500">Solicitudes:</span>
                    <span>{itisdData.statistics.total_requests}</span>
                  </div>
                  <div className="flex justify-between items-center">
                    <span className="text-gray-500">Falsificadas:</span>
                    <span className="text-purple-400">{itisdData.statistics.faked}</span>
                  </div>
                  <div className="flex justify-between items-center">
                    <span className="text-gray-500">Rechazadas:</span>
                    <span className="text-red-400">{itisdData.statistics.rejected}</span>
                  </div>
                  <div className="flex justify-between items-center">
                    <span className="text-gray-500">Ganancias:</span>
                    <span className="text-green-400">{itisdData.wallet.total_earnings.toFixed(4)} AIR</span>
                  </div>
                  <div className="flex justify-between items-center">
                    <span className="text-gray-500">Pendientes:</span>
                    <span className="text-yellow-400">{itisdData.wallet.active_negotiations}</span>
                  </div>
                </div>
              </div>
            </div>
          </motion.div>
        )}

        {selectedTab === "assets" && assetsData && (
          <motion.div
            key="assets"
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, y: -20 }}
            className="space-y-4"
          >
            <div className="flex justify-between items-center">
              <h3 className="text-lg font-bold">🎸 Activos Ontológicos (AIR³)</h3>
              <button
                onClick={() => setPurchaseModal(true)}
                className="px-4 py-2 bg-green-900/30 border border-green-700 rounded hover:bg-green-800/50"
                data-testid="button-new-asset"
              >
                + Nuevo Activo
              </button>
            </div>

            {assetsData.assets.length === 0 ? (
              <div className="text-center py-10 text-gray-500">
                No tienes activos registrados. ¡Compra uno para empezar a minar AIR³!
              </div>
            ) : (
              <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
                {assetsData.assets.map(asset => (
                  <div 
                    key={asset.id}
                    className={`border rounded-lg p-4 bg-black/50 ${getStateColor(asset.state)}`}
                    data-testid={`asset-card-${asset.id}`}
                  >
                    <div className="flex justify-between items-start mb-3">
                      <h4 className="font-bold">{asset.name}</h4>
                      <span className="text-xs px-2 py-1 rounded bg-gray-900">
                        {asset.state}
                      </span>
                    </div>
                    
                    <div className="space-y-2 text-sm mb-4">
                      <div className="flex justify-between">
                        <span className="text-gray-500">Costo:</span>
                        <span>${asset.cost} {asset.currency}</span>
                      </div>
                      <div className="flex justify-between">
                        <span className="text-gray-500">Amortizado:</span>
                        <span className="text-green-400">{asset.amortization_pct.toFixed(1)}%</span>
                      </div>
                      <div className="flex justify-between">
                        <span className="text-gray-500">Uso:</span>
                        <span>{asset.usage_hours.toFixed(1)}h</span>
                      </div>
                      <div className="flex justify-between">
                        <span className="text-gray-500">Resonancia:</span>
                        <span className="text-purple-400">{asset.resonance.toFixed(4)}</span>
                      </div>
                    </div>

                    {/* Progress bar */}
                    <div className="h-2 bg-gray-900 rounded overflow-hidden mb-3">
                      <div 
                        className="h-full bg-gradient-to-r from-green-600 to-green-400"
                        style={{ width: `${Math.min(asset.amortization_pct, 100)}%` }}
                      />
                    </div>

                    <button
                      onClick={() => setPracticeModal({ open: true, assetId: asset.id, assetName: asset.name })}
                      className="w-full py-2 bg-green-900/30 border border-green-700 rounded hover:bg-green-800/50"
                      data-testid={`button-practice-${asset.id}`}
                    >
                      🎶 Practicar (Minar AIR³)
                    </button>
                  </div>
                ))}
              </div>
            )}

            {/* Stats Summary */}
            {assetsData.statistics && (
              <div className="border border-green-900/50 rounded-lg p-4 mt-4">
                <h4 className="font-bold mb-2">📊 Resumen Global</h4>
                <div className="grid grid-cols-2 md:grid-cols-4 gap-4 text-sm">
                  <div>
                    <span className="text-gray-500">Total invertido:</span>
                    <p className="text-lg font-bold">${assetsData.statistics.total_invested?.toFixed(2) || 0}</p>
                  </div>
                  <div>
                    <span className="text-gray-500">Amortizado:</span>
                    <p className="text-lg font-bold text-green-400">
                      {((assetsData.statistics.amortization_rate || 0) * 100).toFixed(1)}%
                    </p>
                  </div>
                  <div>
                    <span className="text-gray-500">Horas práctica:</span>
                    <p className="text-lg font-bold">{assetsData.statistics.practice_hours?.toFixed(1) || 0}h</p>
                  </div>
                  <div>
                    <span className="text-gray-500">AIR³ minado:</span>
                    <p className="text-lg font-bold text-purple-400">{assetsData.statistics.air_mined?.toFixed(4) || 0}</p>
                  </div>
                </div>
              </div>
            )}
          </motion.div>
        )}

        {selectedTab === "markets" && (
          <motion.div
            key="markets"
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, y: -20 }}
            className="space-y-4"
          >
            {marketsLoading && (
              <div className="text-center py-10 text-gray-500" data-testid="markets-loading">
                Cargando datos de mercado...
              </div>
            )}
            
            {marketsError && (
              <div className="text-center py-10 text-red-500" data-testid="markets-error">
                Error cargando mercados. Reintentando...
              </div>
            )}
            
            {marketsData && (
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                {/* Crypto - Real Time from CoinGecko */}
                <div className="border border-orange-900/50 bg-orange-950/10 rounded-lg p-4" data-testid="markets-crypto">
                  <h3 className="text-orange-400 font-bold mb-3">₿ Crypto (Tiempo Real)</h3>
                  <p className="text-xs text-gray-500 mb-2">Datos de CoinGecko</p>
                  <div className="space-y-2 text-sm">
                    {marketsData.crypto && Object.entries(marketsData.crypto).map(([currency, data]) => (
                      <div key={currency} className="flex justify-between items-center" data-testid={`crypto-${currency}`}>
                        <span className="font-medium">{currency}</span>
                        <div className="text-right">
                          <span className="text-orange-400 font-bold">${data.rate.toLocaleString()}</span>
                          <span className={`ml-2 text-xs ${data.change_24h >= 0 ? 'text-green-500' : 'text-red-500'}`}>
                            {data.change_24h >= 0 ? '+' : ''}{(data.change_24h * 100).toFixed(2)}%
                          </span>
                          {(data as any).source && (
                            <span className="ml-1 text-xs text-gray-600">({(data as any).source})</span>
                          )}
                        </div>
                      </div>
                    ))}
                  </div>
                </div>

                {/* Forex */}
                <div className="border border-blue-900/50 bg-blue-950/10 rounded-lg p-4" data-testid="markets-forex">
                  <h3 className="text-blue-400 font-bold mb-3">💱 FOREX (vs USD)</h3>
                  <div className="space-y-2 text-sm">
                    {marketsData.forex && Object.entries(marketsData.forex).map(([currency, data]) => (
                      <div key={currency} className="flex justify-between items-center" data-testid={`forex-${currency}`}>
                        <span>USD/{currency}</span>
                        <div className="text-right">
                          <span className="text-blue-400">{data.rate.toFixed(4)}</span>
                          <span className={`ml-2 text-xs ${data.change_24h >= 0 ? 'text-green-500' : 'text-red-500'}`}>
                            {data.change_24h >= 0 ? '+' : ''}{(data.change_24h * 100).toFixed(2)}%
                          </span>
                        </div>
                      </div>
                    ))}
                  </div>
                </div>
              </div>
            )}
          </motion.div>
        )}
      </AnimatePresence>

      {/* Practice Modal */}
      {practiceModal.open && (
        <div className="fixed inset-0 bg-black/80 flex items-center justify-center z-50">
          <div className="bg-gray-900 border border-green-700 rounded-lg p-6 w-full max-w-md">
            <h3 className="text-xl font-bold text-green-400 mb-4">
              🎶 Practicar: {practiceModal.assetName}
            </h3>
            <form onSubmit={(e) => {
              e.preventDefault();
              const form = e.target as HTMLFormElement;
              const duration = parseInt((form.elements.namedItem("duration") as HTMLInputElement).value);
              const context = (form.elements.namedItem("context") as HTMLSelectElement).value;
              practiceMutation.mutate({ 
                asset_id: practiceModal.assetId, 
                duration_minutes: duration, 
                context 
              });
            }}>
              <div className="space-y-4">
                <div>
                  <label className="block text-sm text-gray-400 mb-1">Duración (minutos)</label>
                  <input 
                    type="number" 
                    name="duration" 
                    defaultValue={30} 
                    min={1} 
                    max={480}
                    className="w-full bg-black border border-green-900 rounded px-3 py-2 text-green-400"
                    data-testid="input-practice-duration"
                  />
                </div>
                <div>
                  <label className="block text-sm text-gray-400 mb-1">Contexto</label>
                  <select 
                    name="context"
                    className="w-full bg-black border border-green-900 rounded px-3 py-2 text-green-400"
                    data-testid="select-practice-context"
                  >
                    <option value="conscious">Consciente (×1.0)</option>
                    <option value="focused">Enfocado (×0.8)</option>
                    <option value="casual">Casual (×0.4)</option>
                    <option value="maintenance">Mantenimiento (×0.2)</option>
                  </select>
                </div>
              </div>
              <div className="flex gap-3 mt-6">
                <button
                  type="button"
                  onClick={() => setPracticeModal({ open: false, assetId: "", assetName: "" })}
                  className="flex-1 py-2 border border-gray-700 rounded hover:bg-gray-800"
                  data-testid="button-cancel-practice"
                >
                  Cancelar
                </button>
                <button
                  type="submit"
                  className="flex-1 py-2 bg-green-900/50 border border-green-700 rounded hover:bg-green-800/50"
                  data-testid="button-confirm-practice"
                >
                  Minar AIR³
                </button>
              </div>
            </form>
          </div>
        </div>
      )}

      {/* Purchase Modal */}
      {purchaseModal && (
        <div className="fixed inset-0 bg-black/80 flex items-center justify-center z-50">
          <div className="bg-gray-900 border border-green-700 rounded-lg p-6 w-full max-w-md">
            <h3 className="text-xl font-bold text-green-400 mb-4">
              🛒 Nuevo Activo
            </h3>
            <form onSubmit={(e) => {
              e.preventDefault();
              const form = e.target as HTMLFormElement;
              purchaseMutation.mutate({
                name: (form.elements.namedItem("name") as HTMLInputElement).value,
                cost: parseFloat((form.elements.namedItem("cost") as HTMLInputElement).value),
                currency: (form.elements.namedItem("currency") as HTMLSelectElement).value,
                category: (form.elements.namedItem("category") as HTMLSelectElement).value
              });
            }}>
              <div className="space-y-4">
                <div>
                  <label className="block text-sm text-gray-400 mb-1">Nombre</label>
                  <input 
                    type="text" 
                    name="name" 
                    placeholder="Ej: Guitarra Fender"
                    className="w-full bg-black border border-green-900 rounded px-3 py-2 text-green-400"
                    required
                    data-testid="input-asset-name"
                  />
                </div>
                <div className="grid grid-cols-2 gap-3">
                  <div>
                    <label className="block text-sm text-gray-400 mb-1">Costo</label>
                    <input 
                      type="number" 
                      name="cost" 
                      placeholder="500"
                      min={1}
                      className="w-full bg-black border border-green-900 rounded px-3 py-2 text-green-400"
                      required
                      data-testid="input-asset-cost"
                    />
                  </div>
                  <div>
                    <label className="block text-sm text-gray-400 mb-1">Moneda</label>
                    <select 
                      name="currency"
                      className="w-full bg-black border border-green-900 rounded px-3 py-2 text-green-400"
                      data-testid="select-asset-currency"
                    >
                      <option value="USD">USD</option>
                      <option value="EUR">EUR</option>
                      <option value="MXN">MXN</option>
                    </select>
                  </div>
                </div>
                <div>
                  <label className="block text-sm text-gray-400 mb-1">Categoría</label>
                  <select 
                    name="category"
                    className="w-full bg-black border border-green-900 rounded px-3 py-2 text-green-400"
                    data-testid="select-asset-category"
                  >
                    <option value="instrument">Instrumento Musical</option>
                    <option value="electronics">Electrónica</option>
                    <option value="tool">Herramienta</option>
                    <option value="vehicle">Vehículo</option>
                    <option value="other">Otro</option>
                  </select>
                </div>
              </div>
              <div className="flex gap-3 mt-6">
                <button
                  type="button"
                  onClick={() => setPurchaseModal(false)}
                  className="flex-1 py-2 border border-gray-700 rounded hover:bg-gray-800"
                  data-testid="button-cancel-purchase"
                >
                  Cancelar
                </button>
                <button
                  type="submit"
                  className="flex-1 py-2 bg-green-900/50 border border-green-700 rounded hover:bg-green-800/50"
                  data-testid="button-confirm-purchase"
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
