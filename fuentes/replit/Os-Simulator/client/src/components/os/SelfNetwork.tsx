import { useState, useEffect } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { 
  Network, Users, Shield, Zap, Activity, 
  Link, Eye, Radio, FileCheck,
  AlertTriangle, RefreshCw, Database
} from 'lucide-react';

interface TrustVector {
  cooperation: number;
  predictability: number;
  capability: number;
  energy_synergy: number;
  composite: number;
  level: string;
}

interface Peer {
  node_id: string;
  name: string;
  resonance: number;
  capabilities: string[];
  energy: number;
  encounter_state: string;
  age_seconds: number;
  alive: boolean;
  messages: number;
  trust: TrustVector;
}

interface Contract {
  contract_id: string;
  parties: string[];
  domains: string[];
  active: boolean;
  violations: number;
  ttl: number;
}

interface NetworkHealth {
  score: number;
  avg_trust: number;
  diversity: number;
  cohesion: number;
  collapsed_peers: number;
  total_capabilities: number;
}

interface LocalInstance {
  node_id: string;
  name: string;
  resonance: number;
  capabilities: string[];
  energy: number;
  encounter_state: string;
  age_seconds: number;
  alive: boolean;
  messages: number;
}

interface PersistenceInfo {
  active: boolean;
  db_stats: {
    total_peers: number;
    trust_records: number;
    active_contracts: number;
    total_contracts: number;
    avg_cooperation: number;
  };
}

interface NetworkStatus {
  local: LocalInstance;
  peers: Peer[];
  peer_count: number;
  active_contracts: Contract[];
  contract_count: number;
  stats: Record<string, number>;
  network_health: NetworkHealth;
  persistence: PersistenceInfo;
}

export default function SelfNetwork() {
  const [status, setStatus] = useState<NetworkStatus | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [simulating, setSimulating] = useState(false);
  const [activeTab, setActiveTab] = useState<'network' | 'contracts' | 'trust'>('network');
  const [lastEncounterMsg, setLastEncounterMsg] = useState<string | null>(null);

  const fetchStatus = async () => {
    try {
      const res = await fetch('/api/self-network/status');
      const data = await res.json();
      if (data.error) throw new Error(data.error);
      setStatus(data);
      setError(null);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Error fetching status');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchStatus();
    const interval = setInterval(fetchStatus, 5000);
    return () => clearInterval(interval);
  }, []);

  const simulateEncounter = async () => {
    if (!status || status.peers.length === 0) return;
    setSimulating(true);
    try {
      const peer = status.peers[Math.floor(Math.random() * status.peers.length)];
      const res = await fetch('/api/self-network/encounter', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ peer_id: peer.node_id }),
      });
      const data = await res.json();
      if (data.success) {
        setLastEncounterMsg(data.message);
        setTimeout(() => setLastEncounterMsg(null), 4000);
        await fetchStatus();
      }
    } catch (err) {
      console.error('Simulation failed:', err);
    } finally {
      setSimulating(false);
    }
  };

  const getEncounterStateIcon = (state: string) => {
    switch (state) {
      case 'seed': return <Radio className="text-purple-400" size={14} />;
      case 'field': return <Eye className="text-yellow-400" size={14} />;
      case 'collapse': return <Zap className="text-cyan-400" size={14} />;
      default: return <Activity className="text-gray-400" size={14} />;
    }
  };

  const getTrustColor = (score: number) => {
    if (score >= 0.8) return 'text-green-400';
    if (score >= 0.6) return 'text-cyan-400';
    if (score >= 0.3) return 'text-yellow-400';
    return 'text-red-400';
  };

  const getTrustLabel = (level: string) => {
    switch (level) {
      case 'deep_symbiosis': return 'SIMBIOSIS PROFUNDA';
      case 'active_cooperation': return 'COOPERACIÓN ACTIVA';
      case 'limited_exchange': return 'INTERCAMBIO LIMITADO';
      case 'observation_only': return 'SOLO OBSERVACIÓN';
      default: return level.toUpperCase();
    }
  };

  const getStateColor = (state: string) => {
    switch (state) {
      case 'collapse': return 'text-cyan-400';
      case 'field': return 'text-yellow-400';
      case 'seed': return 'text-purple-400';
      default: return 'text-gray-400';
    }
  };

  if (loading) {
    return (
      <div className="h-full flex items-center justify-center bg-black/90">
        <motion.div
          animate={{ rotate: 360 }}
          transition={{ duration: 2, repeat: Infinity, ease: 'linear' }}
        >
          <Network className="text-purple-400" size={32} />
        </motion.div>
      </div>
    );
  }

  if (error || !status) {
    return (
      <div className="h-full flex items-center justify-center bg-black/90 text-red-400">
        <AlertTriangle className="mr-2" size={20} />
        {error || 'No data'}
      </div>
    );
  }

  const localState = status.local?.encounter_state ?? 'seed';

  return (
    <div className="h-full bg-black/95 text-green-400 font-mono text-xs overflow-hidden flex flex-col">
      {/* Header */}
      <div className="p-2 border-b border-purple-500/30 flex items-center justify-between">
        <div className="flex items-center gap-2">
          <Network className="text-purple-400" size={16} />
          <span className="text-purple-300 font-bold">SELF NETWORK</span>
          <span className="text-gray-500">|</span>
          {getEncounterStateIcon(localState)}
          <span className="text-purple-200">{localState.toUpperCase()}</span>
          {status.persistence?.active && (
            <span className="text-green-600 flex items-center gap-1">
              <Database size={10} />
              <span className="text-[9px]">DB</span>
            </span>
          )}
        </div>
        <div className="flex items-center gap-2">
          <motion.button
            whileHover={{ scale: 1.05 }}
            whileTap={{ scale: 0.95 }}
            onClick={simulateEncounter}
            disabled={simulating}
            className="px-2 py-1 bg-purple-900/50 border border-purple-500/50 rounded text-purple-300 hover:bg-purple-800/50 disabled:opacity-50"
            data-testid="button-simulate-encounter"
          >
            {simulating ? (
              <motion.span animate={{ opacity: [1, 0.5, 1] }} transition={{ duration: 1, repeat: Infinity }}>
                CONECTANDO...
              </motion.span>
            ) : (
              <>
                <Users size={12} className="inline mr-1" />
                ENCUENTRO
              </>
            )}
          </motion.button>
          <motion.button
            whileHover={{ scale: 1.05 }}
            whileTap={{ scale: 0.95 }}
            onClick={fetchStatus}
            className="p-1 bg-gray-900/50 border border-gray-600/50 rounded hover:bg-gray-800/50"
            data-testid="button-refresh-network"
          >
            <RefreshCw size={12} />
          </motion.button>
        </div>
      </div>

      {/* Encounter feedback */}
      <AnimatePresence>
        {lastEncounterMsg && (
          <motion.div
            initial={{ opacity: 0, height: 0 }}
            animate={{ opacity: 1, height: 'auto' }}
            exit={{ opacity: 0, height: 0 }}
            className="px-2 py-1 bg-cyan-900/30 border-b border-cyan-500/20 text-cyan-300 text-[10px]"
          >
            ⚡ {lastEncounterMsg}
          </motion.div>
        )}
      </AnimatePresence>

      {/* Tabs */}
      <div className="flex border-b border-purple-500/20">
        {(['network', 'contracts', 'trust'] as const).map((tab) => (
          <button
            key={tab}
            onClick={() => setActiveTab(tab)}
            className={`flex-1 py-1.5 text-center transition-colors ${
              activeTab === tab
                ? 'bg-purple-900/30 text-purple-300 border-b-2 border-purple-400'
                : 'text-gray-500 hover:text-gray-300'
            }`}
            data-testid={`tab-${tab}`}
          >
            {tab === 'network' && <Network size={12} className="inline mr-1" />}
            {tab === 'contracts' && <FileCheck size={12} className="inline mr-1" />}
            {tab === 'trust' && <Shield size={12} className="inline mr-1" />}
            {tab.toUpperCase()}
          </button>
        ))}
      </div>

      {/* Tab content */}
      <div className="flex-1 overflow-auto p-2">
        <AnimatePresence mode="wait">

          {/* ── NETWORK TAB ── */}
          {activeTab === 'network' && (
            <motion.div key="network" initial={{ opacity: 0, x: -20 }} animate={{ opacity: 1, x: 0 }} exit={{ opacity: 0, x: 20 }} className="space-y-3">

              {/* Local instance */}
              <div className="bg-purple-900/20 border border-purple-500/30 rounded p-2">
                <div className="text-purple-300 font-bold mb-2 flex items-center gap-2">
                  <Zap size={14} /> LOCAL — {status.local?.name}
                </div>
                <div className="grid grid-cols-2 gap-1 text-[10px]">
                  <div><span className="text-gray-500">ID:</span> <span className="text-cyan-400">{status.local?.node_id}</span></div>
                  <div><span className="text-gray-500">RES:</span> <span className="text-yellow-400">{status.local?.resonance?.toFixed(4)}</span></div>
                  <div><span className="text-gray-500">ENERGÍA:</span> <span className="text-green-400">{status.local?.energy?.toFixed(1)}%</span></div>
                  <div><span className="text-gray-500">AGE:</span> <span className="text-gray-300">{Math.floor((status.local?.age_seconds ?? 0) / 3600)}h {Math.floor(((status.local?.age_seconds ?? 0) % 3600) / 60)}m</span></div>
                </div>
              </div>

              {/* Network health */}
              <div className="bg-gray-900/50 border border-gray-600/30 rounded p-2">
                <div className="text-gray-300 font-bold mb-2 flex items-center gap-2">
                  <Activity size={14} /> SALUD COLECTIVA
                </div>
                <div className="grid grid-cols-3 gap-2">
                  <div className="text-center">
                    <div className="text-lg font-bold text-purple-400">{status.peer_count}</div>
                    <div className="text-[9px] text-gray-500">PEERS</div>
                  </div>
                  <div className="text-center">
                    <div className="text-lg font-bold text-cyan-400">{status.contract_count}</div>
                    <div className="text-[9px] text-gray-500">CONTRATOS</div>
                  </div>
                  <div className="text-center">
                    <div className={`text-lg font-bold ${getTrustColor(status.network_health?.score ?? 0)}`}>
                      {((status.network_health?.score ?? 0) * 100).toFixed(0)}%
                    </div>
                    <div className="text-[9px] text-gray-500">SALUD</div>
                  </div>
                </div>
                <div className="mt-2 h-1.5 bg-gray-800 rounded overflow-hidden">
                  <motion.div
                    className="h-full bg-gradient-to-r from-purple-500 to-cyan-500"
                    initial={{ width: 0 }}
                    animate={{ width: `${(status.network_health?.score ?? 0) * 100}%` }}
                  />
                </div>
                <div className="mt-1 grid grid-cols-3 gap-1 text-[9px] text-gray-500">
                  <span>Trust: <span className="text-yellow-400">{((status.network_health?.avg_trust ?? 0) * 100).toFixed(0)}%</span></span>
                  <span>Colapsos: <span className="text-cyan-400">{status.network_health?.collapsed_peers ?? 0}</span></span>
                  <span>Caps: <span className="text-green-400">{status.network_health?.total_capabilities ?? 0}</span></span>
                </div>
              </div>

              {/* Peers list */}
              <div className="bg-gray-900/30 border border-gray-700/30 rounded p-2">
                <div className="text-gray-300 font-bold mb-2 flex items-center gap-2">
                  <Users size={14} /> PEERS ({status.peer_count})
                </div>
                <div className="space-y-1.5 max-h-40 overflow-auto">
                  {status.peers.map((peer) => (
                    <motion.div
                      key={peer.node_id}
                      initial={{ opacity: 0, y: 5 }}
                      animate={{ opacity: 1, y: 0 }}
                      className="bg-gray-800/50 rounded p-1.5 flex items-center justify-between"
                      data-testid={`peer-row-${peer.node_id}`}
                    >
                      <div className="flex items-center gap-2">
                        {getEncounterStateIcon(peer.encounter_state)}
                        <div>
                          <div className="text-cyan-300 text-[10px] font-bold">{peer.name}</div>
                          <div className="text-[9px] text-gray-500">{peer.capabilities.join(' · ')}</div>
                        </div>
                      </div>
                      <div className="text-right">
                        <div className={`text-[10px] font-bold ${getTrustColor(peer.trust?.composite ?? 0)}`}>
                          {((peer.trust?.composite ?? 0) * 100).toFixed(0)}%
                        </div>
                        <div className={`text-[9px] ${getStateColor(peer.encounter_state)}`}>
                          {peer.encounter_state}
                        </div>
                      </div>
                    </motion.div>
                  ))}
                </div>
              </div>

              {/* DB persistence stats */}
              {status.persistence?.active && (
                <div className="bg-green-900/10 border border-green-500/20 rounded p-2 text-[9px]">
                  <div className="text-green-400 font-bold mb-1 flex items-center gap-1">
                    <Database size={10} /> PERSISTENCIA POSTGRESQL ACTIVA
                  </div>
                  <div className="grid grid-cols-2 gap-1 text-gray-400">
                    <span>Peers en DB: <span className="text-green-300">{status.persistence.db_stats?.total_peers}</span></span>
                    <span>Trust records: <span className="text-green-300">{status.persistence.db_stats?.trust_records}</span></span>
                    <span>Contratos totales: <span className="text-green-300">{status.persistence.db_stats?.total_contracts}</span></span>
                    <span>Coop. promedio: <span className="text-yellow-300">{((status.persistence.db_stats?.avg_cooperation ?? 0) * 100).toFixed(1)}%</span></span>
                  </div>
                </div>
              )}
            </motion.div>
          )}

          {/* ── CONTRACTS TAB ── */}
          {activeTab === 'contracts' && (
            <motion.div key="contracts" initial={{ opacity: 0, x: -20 }} animate={{ opacity: 1, x: 0 }} exit={{ opacity: 0, x: 20 }} className="space-y-2">
              {status.active_contracts.length === 0 ? (
                <div className="text-gray-500 text-center py-8">
                  <FileCheck className="mx-auto mb-2 opacity-50" size={32} />
                  No hay contratos activos.<br />
                  <span className="text-[9px]">Los contratos se crean al alcanzar estado COLLAPSE.</span>
                </div>
              ) : (
                status.active_contracts.map((contract) => (
                  <motion.div
                    key={contract.contract_id}
                    initial={{ opacity: 0, scale: 0.95 }}
                    animate={{ opacity: 1, scale: 1 }}
                    className="bg-green-900/20 border border-green-500/30 rounded p-2"
                    data-testid={`contract-${contract.contract_id}`}
                  >
                    <div className="flex items-center justify-between mb-2">
                      <div className="flex items-center gap-2">
                        <Link className="text-green-400" size={14} />
                        <span className="text-[10px] text-gray-400 font-mono">{contract.contract_id}</span>
                      </div>
                      <span className="text-[9px] px-1.5 py-0.5 rounded bg-green-900/50 text-green-400">ACTIVO</span>
                    </div>
                    <div className="text-[9px] space-y-1">
                      <div>
                        <span className="text-gray-500">DOMINIOS:</span>{' '}
                        <span className="text-cyan-400">{contract.domains.join(', ')}</span>
                      </div>
                      <div className="flex justify-between">
                        <span>
                          <span className="text-gray-500">TTL:</span>{' '}
                          <span className="text-yellow-400">{Math.floor(contract.ttl / 60)}m {contract.ttl % 60}s</span>
                        </span>
                        {contract.violations > 0 && (
                          <span className="text-red-400">
                            <AlertTriangle size={10} className="inline mr-1" />
                            {contract.violations} violaciones
                          </span>
                        )}
                      </div>
                      <div className="text-gray-600 text-[8px]">
                        {contract.parties[0]} ↔ {contract.parties[1]}
                      </div>
                    </div>
                  </motion.div>
                ))
              )}
            </motion.div>
          )}

          {/* ── TRUST TAB ── */}
          {activeTab === 'trust' && (
            <motion.div key="trust" initial={{ opacity: 0, x: -20 }} animate={{ opacity: 1, x: 0 }} exit={{ opacity: 0, x: 20 }} className="space-y-2">
              <div className="bg-gray-900/30 border border-gray-700/30 rounded p-2 mb-3">
                <div className="text-gray-300 font-bold mb-2 text-[10px]">GRADIENTES DE CONFIANZA</div>
                <div className="space-y-1 text-[9px]">
                  {[
                    { range: '0.8 – 1.0', label: 'SIMBIOSIS PROFUNDA', color: 'text-green-400' },
                    { range: '0.6 – 0.8', label: 'COOPERACIÓN ACTIVA', color: 'text-cyan-400' },
                    { range: '0.3 – 0.6', label: 'INTERCAMBIO LIMITADO', color: 'text-yellow-400' },
                    { range: '0.0 – 0.3', label: 'SOLO OBSERVACIÓN', color: 'text-red-400' },
                  ].map((g) => (
                    <div key={g.range} className="flex items-center justify-between">
                      <span className={g.color}>{g.range}</span>
                      <span className="text-gray-400">{g.label}</span>
                    </div>
                  ))}
                </div>
              </div>

              {status.peers.length === 0 ? (
                <div className="text-gray-500 text-center py-8">
                  <Shield className="mx-auto mb-2 opacity-50" size={32} />
                  Sin datos de confianza aún.
                </div>
              ) : (
                status.peers.map((peer) => (
                  <motion.div
                    key={peer.node_id}
                    initial={{ opacity: 0, y: 10 }}
                    animate={{ opacity: 1, y: 0 }}
                    className="bg-gray-900/50 border border-gray-600/30 rounded p-2"
                    data-testid={`trust-row-${peer.node_id}`}
                  >
                    <div className="flex items-center justify-between mb-2">
                      <span className="text-cyan-400 text-[10px] font-bold">{peer.name}</span>
                      <span className={`text-[9px] px-1.5 py-0.5 rounded bg-gray-800 ${getTrustColor(peer.trust?.composite ?? 0)}`}>
                        {getTrustLabel(peer.trust?.level ?? '')}
                      </span>
                    </div>
                    <div className="space-y-1">
                      {[
                        { key: 'cooperation', label: 'Cooperación', value: peer.trust?.cooperation ?? 0, weight: '40%' },
                        { key: 'predictability', label: 'Predictibilidad', value: peer.trust?.predictability ?? 0, weight: '30%' },
                        { key: 'capability', label: 'Capacidad', value: peer.trust?.capability ?? 0, weight: '20%' },
                        { key: 'energy_synergy', label: 'Sinergia Energética', value: peer.trust?.energy_synergy ?? 0, weight: '10%' },
                      ].map((factor) => (
                        <div key={factor.key} className="text-[9px]">
                          <div className="flex items-center justify-between mb-0.5">
                            <span className="text-gray-500">{factor.label} ({factor.weight})</span>
                            <span className={getTrustColor(factor.value)}>{(factor.value * 100).toFixed(0)}%</span>
                          </div>
                          <div className="h-1 bg-gray-800 rounded overflow-hidden">
                            <motion.div
                              className={`h-full ${
                                factor.value >= 0.7 ? 'bg-green-500' :
                                factor.value >= 0.5 ? 'bg-cyan-500' :
                                factor.value >= 0.3 ? 'bg-yellow-500' : 'bg-red-500'
                              }`}
                              initial={{ width: 0 }}
                              animate={{ width: `${factor.value * 100}%` }}
                            />
                          </div>
                        </div>
                      ))}
                    </div>
                    <div className="mt-2 pt-2 border-t border-gray-700/50 flex items-center justify-between">
                      <span className="text-gray-500 text-[9px]">Score Compuesto:</span>
                      <span className={`text-sm font-bold ${getTrustColor(peer.trust?.composite ?? 0)}`}>
                        {((peer.trust?.composite ?? 0) * 100).toFixed(1)}%
                      </span>
                    </div>
                  </motion.div>
                ))
              )}
            </motion.div>
          )}
        </AnimatePresence>
      </div>

      {/* Footer */}
      <div className="p-1.5 border-t border-purple-500/20 text-[9px] text-gray-500 flex items-center justify-between">
        <span>
          SEED → FIELD → COLLAPSE | trust: {status.stats?.trust_updates ?? 0} updates
        </span>
        <span className="text-purple-400">"Cooperación sin dominación"</span>
      </div>
    </div>
  );
}
