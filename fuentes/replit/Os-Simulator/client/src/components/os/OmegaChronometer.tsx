import { useState, useEffect, useCallback, useRef, useMemo } from 'react';
import { Canvas, useFrame } from '@react-three/fiber';
import { OrbitControls, Text } from '@react-three/drei';
import * as THREE from 'three';
import { motion, AnimatePresence } from 'framer-motion';
import { Clock, DollarSign, Zap, Globe, Activity, TrendingUp, Play, Pause, Eye, Waves, BarChart3, Target } from 'lucide-react';

interface OscillatorNode {
  id: string;
  name: string;
  deltaV: number;
  phase: string;
  x: number;
  v: number;
  flow: number;
}

interface OscillatorDynamics {
  globalPhi: number;
  globalEnergy: number;
  globalPhase: string;
  stepCount: number;
  emergenceCount: number;
  nodeCount: number;
  topDeltaV: OscillatorNode[];
  phaseDistribution: {
    observation: number;
    seed: number;
    collapse: number;
  };
}

interface MarketVertical {
  name: string;
  patentCount: number;
  patents: string[];
  tam: number;
  sam: number;
  som: number;
  cagr: number;
  color: string;
  description: string;
  projectedValue: number;
}

interface MarketValuation {
  totalPatents: number;
  totalBaseValue: number;
  totalProjectedValue: number;
  valuationRange: {
    conservative: number;
    base: number;
    aggressive: number;
  };
  growthMultiple: number;
  verticals: MarketVertical[];
  comparables: Array<{
    name: string;
    valuation: number;
    stage: string;
    multiple: number;
  }>;
  roiProjections: Record<string, { revenue: number; valuation: number }>;
  totalSOM: number;
  sovereigntyScore: number;
  timeCrystals: number;
  activeOffices: string[];
}

interface VortexData {
  phase: string;
  currentTick: number;
  totalTicks: number;
  phaseProgress: number;
  goldenFrequency: number;
  elapsedCycles: number;
  portfolioValue: number;
  projectedValue: number;
  portfolio: Array<{
    patent_id: string;
    name: string;
    current_value: number;
    projected_value: number;
    multiplier: number;
    status: string;
    state: string;
    hermes_innovation_score: number;
  }>;
  opportunity: number;
  fundBalance: number;
  totalValueGenerated: number;
  totalEnergyConsumed: number;
  heartbeatCount: number;
  recentActions: Array<{
    type: string;
    description: string;
    timestamp: number;
  }>;
  oscillatorDynamics?: OscillatorDynamics;
  marketValuation?: MarketValuation;
}

const phaseConfig: Record<string, { color: string; hex: number; speed: number; scale: number }> = {
  ORDER: { color: '#3b82f6', hex: 0x3b82f6, speed: 0.01, scale: 1.0 },
  TRANSITION: { color: '#f59e0b', hex: 0xf59e0b, speed: 0.03, scale: 1.1 },
  CHAOS: { color: '#ef4444', hex: 0xef4444, speed: 0.05, scale: 0.9 },
};

const triadPhaseColors: Record<string, string> = {
  '0': '#666666',
  '.±:∓.': '#a855f7',
  '1': '#ffffff',
};

function GoldenClock({ phase, currentTick, oscDynamics }: { phase: string; currentTick: number; oscDynamics?: OscillatorDynamics }) {
  const meshRef = useRef<THREE.Mesh>(null);
  const config = phaseConfig[phase] || phaseConfig.ORDER;
  const phiIntensity = oscDynamics?.globalPhi || 0;

  useFrame((state) => {
    if (meshRef.current) {
      const baseSpeed = config.speed + phiIntensity * 0.02;
      meshRef.current.rotation.x = state.clock.getElapsedTime() * baseSpeed;
      meshRef.current.rotation.y = state.clock.getElapsedTime() * baseSpeed * 1.618;
      const pulse = Math.sin(state.clock.getElapsedTime() * 1.618) * (0.08 + phiIntensity * 0.1) + 1;
      meshRef.current.scale.setScalar(config.scale * pulse);
    }
  });

  const tickMarkers = useMemo(() => {
    const markers = [];
    for (let i = 0; i < 367; i++) {
      const angle = (i / 367) * Math.PI * 2;
      const isMajor = i % 61 === 0;
      const radius = isMajor ? 1.8 : 1.5;
      const x = Math.cos(angle) * radius;
      const y = Math.sin(angle) * radius;
      const isActive = i <= currentTick;

      markers.push(
        <mesh key={i} position={[x, y, 0]}>
          <sphereGeometry args={[isMajor ? 0.025 : 0.008, 8, 8]} />
          <meshBasicMaterial
            color={isActive ? config.color : '#333333'}
          />
        </mesh>
      );
    }
    return markers;
  }, [currentTick, config.color]);

  return (
    <group>
      <mesh ref={meshRef}>
        <torusKnotGeometry args={[1, 0.3, 128, 24, 3, 7]} />
        <meshPhysicalMaterial
          color={config.color}
          emissive={config.color}
          emissiveIntensity={0.4 + phiIntensity * 0.3}
          roughness={0.15}
          metalness={0.85}
          clearcoat={1}
          clearcoatRoughness={0.05}
        />
      </mesh>
      {tickMarkers}
    </group>
  );
}

function OscillatorSwarm({ nodes }: { nodes: OscillatorNode[] }) {
  const groupRef = useRef<THREE.Group>(null);

  useFrame((state) => {
    if (groupRef.current) {
      groupRef.current.rotation.y = state.clock.getElapsedTime() * 0.1;
    }
  });

  return (
    <group ref={groupRef}>
      {nodes.map((node, i) => {
        const angle = (i / nodes.length) * Math.PI * 2;
        const radius = 2.2 + node.deltaV * 0.5;
        const px = Math.cos(angle) * radius;
        const py = Math.sin(angle) * radius;
        const pz = node.v * 2;
        const size = 0.04 + Math.abs(node.deltaV) * 0.06;
        const color = triadPhaseColors[node.phase] || '#666';

        return (
          <mesh key={node.id} position={[px, py, pz]}>
            <sphereGeometry args={[size, 12, 12]} />
            <meshBasicMaterial color={color} />
          </mesh>
        );
      })}
    </group>
  );
}

function PhaseLabel({ phase, tick, opportunity, oscDynamics }: {
  phase: string; tick: number; opportunity: number; oscDynamics?: OscillatorDynamics;
}) {
  const config = phaseConfig[phase] || phaseConfig.ORDER;
  const globalPhase = oscDynamics?.globalPhase || '0';
  const phaseSymbol = globalPhase === '1' ? 'COLAPSO' : globalPhase === '.±:∓.' ? 'SEMILLA' : 'OBS';

  return (
    <group>
      <Text
        position={[0, 2.5, 0]}
        fontSize={0.35}
        color={config.color}
        anchorX="center"
        anchorY="middle"
        font={undefined}
      >
        {phase}
      </Text>
      <Text
        position={[0, -2.2, 0]}
        fontSize={0.15}
        color="#aaaaaa"
        anchorX="center"
        anchorY="middle"
        font={undefined}
      >
        {`Tick: ${tick}/367 | \u03A6: ${(oscDynamics?.globalPhi || opportunity).toFixed(4)}`}
      </Text>
      <Text
        position={[0, -2.6, 0]}
        fontSize={0.12}
        color={triadPhaseColors[globalPhase] || '#666'}
        anchorX="center"
        anchorY="middle"
        font={undefined}
      >
        {`NX=0: ${phaseSymbol} | E: ${(oscDynamics?.globalEnergy || 0).toFixed(4)}`}
      </Text>
    </group>
  );
}

function PhaseBar({ distribution }: { distribution: { observation: number; seed: number; collapse: number } }) {
  const total = distribution.observation + distribution.seed + distribution.collapse;
  if (total === 0) return null;

  return (
    <div className="flex h-1.5 rounded-full overflow-hidden bg-gray-900">
      <div
        className="transition-all duration-500"
        style={{ width: `${(distribution.observation / total) * 100}%`, background: '#666666' }}
      />
      <div
        className="transition-all duration-500"
        style={{ width: `${(distribution.seed / total) * 100}%`, background: '#a855f7' }}
      />
      <div
        className="transition-all duration-500"
        style={{ width: `${(distribution.collapse / total) * 100}%`, background: '#ffffff' }}
      />
    </div>
  );
}

function ValuationBar({ label, value, maxValue, color }: { label: string; value: number; maxValue: number; color: string }) {
  const pct = Math.min((value / maxValue) * 100, 100);
  return (
    <div className="space-y-0.5">
      <div className="flex justify-between text-[9px] font-mono">
        <span className="text-gray-400">{label}</span>
        <span style={{ color }}>{formatCompact(value)}</span>
      </div>
      <div className="w-full h-1 bg-gray-800 rounded-full overflow-hidden">
        <motion.div
          className="h-full rounded-full"
          initial={{ width: 0 }}
          animate={{ width: `${pct}%` }}
          transition={{ duration: 1, ease: 'easeOut' }}
          style={{ background: color }}
        />
      </div>
    </div>
  );
}

function formatCompact(val: number): string {
  if (val >= 1e12) return `$${(val / 1e12).toFixed(1)}T`;
  if (val >= 1e9) return `$${(val / 1e9).toFixed(1)}B`;
  if (val >= 1e6) return `$${(val / 1e6).toFixed(1)}M`;
  if (val >= 1e3) return `$${(val / 1e3).toFixed(0)}K`;
  return `$${val.toFixed(0)}`;
}

export function OmegaChronometer() {
  const [data, setData] = useState<VortexData | null>(null);
  const [isRunning, setIsRunning] = useState(false);
  const [error, setError] = useState(false);
  const [viewMode, setViewMode] = useState<'vortex' | 'ecosystem' | 'valuation'>('valuation');

  const fetchDashboard = useCallback(async () => {
    try {
      const res = await fetch('/api/omega/dashboard');
      const json = await res.json();
      if (json && !json.error) {
        setData(json);
        setError(false);
      }
    } catch {
      setError(true);
    }
  }, []);

  const doHeartbeat = useCallback(async () => {
    try {
      await fetch('/api/ecosystem/step', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ eta_total: 1.0 }),
      });
      const res = await fetch('/api/omega/heartbeat', { method: 'POST' });
      const json = await res.json();
      if (json && !json.error) {
        fetchDashboard();
      }
    } catch {
    }
  }, [fetchDashboard]);

  useEffect(() => {
    fetchDashboard();
  }, [fetchDashboard]);

  useEffect(() => {
    if (!isRunning) return;
    const interval = setInterval(doHeartbeat, 1618);
    return () => clearInterval(interval);
  }, [isRunning, doHeartbeat]);

  const phase = data?.phase || 'ORDER';
  const config = phaseConfig[phase] || phaseConfig.ORDER;
  const osc = data?.oscillatorDynamics;
  const val = data?.marketValuation;

  const formatValue = (v: number) => formatCompact(v);

  return (
    <div
      data-testid="omega-chronometer"
      className="w-full h-full flex flex-col"
      style={{ background: 'radial-gradient(circle at center, #0a0a1a 0%, #000000 100%)' }}
    >
      <div className="flex items-center justify-between px-3 py-2 border-b border-gray-800">
        <div className="flex items-center gap-2">
          <Clock size={14} style={{ color: config.color }} />
          <span className="text-xs font-mono" style={{ color: config.color }}>
            OMEGA VORTEX
          </span>
          <span className="text-[10px] text-gray-500 font-mono">
            v2.0 | {data?.heartbeatCount || 0} beats
          </span>
        </div>
        <div className="flex items-center gap-1">
          <button
            data-testid="button-view-valuation"
            onClick={() => setViewMode('valuation')}
            className="px-1.5 py-0.5 rounded text-[9px] font-mono border"
            style={{
              borderColor: viewMode === 'valuation' ? '#22c55e' : '#333',
              color: viewMode === 'valuation' ? '#22c55e' : '#666',
              background: viewMode === 'valuation' ? '#22c55e15' : 'transparent',
            }}
          >
            VAL
          </button>
          <button
            data-testid="button-view-vortex"
            onClick={() => setViewMode('vortex')}
            className="px-1.5 py-0.5 rounded text-[9px] font-mono border"
            style={{
              borderColor: viewMode === 'vortex' ? config.color : '#333',
              color: viewMode === 'vortex' ? config.color : '#666',
              background: viewMode === 'vortex' ? `${config.color}15` : 'transparent',
            }}
          >
            IP
          </button>
          <button
            data-testid="button-view-ecosystem"
            onClick={() => setViewMode('ecosystem')}
            className="px-1.5 py-0.5 rounded text-[9px] font-mono border"
            style={{
              borderColor: viewMode === 'ecosystem' ? '#a855f7' : '#333',
              color: viewMode === 'ecosystem' ? '#a855f7' : '#666',
              background: viewMode === 'ecosystem' ? '#a855f715' : 'transparent',
            }}
          >
            OSC
          </button>
          <button
            data-testid="button-toggle-vortex"
            onClick={() => setIsRunning(!isRunning)}
            className="px-2 py-0.5 rounded text-xs font-mono border"
            style={{
              borderColor: config.color,
              color: config.color,
              background: isRunning ? `${config.color}22` : 'transparent',
            }}
          >
            {isRunning ? <Pause size={10} /> : <Play size={10} />}
          </button>
          <button
            data-testid="button-heartbeat"
            onClick={doHeartbeat}
            className="px-2 py-0.5 rounded text-xs font-mono border border-gray-700 text-gray-400 hover:text-white"
          >
            <Zap size={10} />
          </button>
        </div>
      </div>

      <div className="flex-1 flex flex-col md:flex-row min-h-0">
        <div className="w-full md:w-2/5 p-2 space-y-2 overflow-y-auto border-r border-gray-800/50">
          {viewMode === 'valuation' && val ? (
            <>
              <div className="rounded-lg p-2 border border-green-900/40 bg-green-950/10">
                <div className="flex items-center gap-1 mb-1">
                  <BarChart3 size={12} className="text-green-400" />
                  <span className="text-[10px] font-mono text-gray-400">VALORACION DE MERCADO</span>
                </div>
                <div className="flex items-baseline gap-2">
                  <span className="text-xl font-bold font-mono text-green-400" data-testid="text-valuation-base">
                    {formatValue(val.valuationRange.base)}
                  </span>
                  <span className="text-[10px] text-gray-500 font-mono">base</span>
                </div>
                <div className="flex items-center gap-3 mt-1 text-[9px] font-mono">
                  <span className="text-gray-500">
                    Cons: <span className="text-amber-400">{formatValue(val.valuationRange.conservative)}</span>
                  </span>
                  <span className="text-gray-500">
                    Agr: <span className="text-red-400">{formatValue(val.valuationRange.aggressive)}</span>
                  </span>
                </div>
                <div className="grid grid-cols-3 gap-1 mt-2 text-[9px] font-mono">
                  <div className="bg-gray-900/50 rounded p-1 text-center">
                    <div className="text-gray-500">Patentes</div>
                    <div className="text-white font-bold">{val.totalPatents}</div>
                  </div>
                  <div className="bg-gray-900/50 rounded p-1 text-center">
                    <div className="text-gray-500">x Multiple</div>
                    <div className="text-amber-400 font-bold">{val.growthMultiple}x</div>
                  </div>
                  <div className="bg-gray-900/50 rounded p-1 text-center">
                    <div className="text-gray-500">Soberania</div>
                    <div className="text-purple-400 font-bold">{val.sovereigntyScore}</div>
                  </div>
                </div>
              </div>

              <div className="rounded-lg p-2 border border-gray-800/50">
                <div className="flex items-center gap-1 mb-2">
                  <Target size={12} className="text-cyan-400" />
                  <span className="text-[10px] font-mono text-gray-400">VERTICALES DE MERCADO</span>
                  <span className="text-[8px] text-gray-600 font-mono ml-auto">SOM Total: {formatValue(val.totalSOM)}</span>
                </div>
                <div className="space-y-2">
                  {val.verticals.map((v) => (
                    <div key={v.name} className="rounded p-1.5 border text-[9px] font-mono" style={{ borderColor: `${v.color}33`, background: `${v.color}08` }}>
                      <div className="flex justify-between items-center mb-0.5">
                        <span style={{ color: v.color }} className="font-bold truncate">{v.name}</span>
                        <span className="text-gray-400">{v.patentCount} pat</span>
                      </div>
                      <div className="text-[8px] text-gray-500 mb-1 truncate">{v.description}</div>
                      <div className="grid grid-cols-3 gap-1">
                        <div>
                          <span className="text-gray-600">TAM </span>
                          <span className="text-gray-400">{formatValue(v.tam)}</span>
                        </div>
                        <div>
                          <span className="text-gray-600">SOM </span>
                          <span style={{ color: v.color }}>{formatValue(v.som)}</span>
                        </div>
                        <div>
                          <span className="text-gray-600">CAGR </span>
                          <span className="text-green-400">{(v.cagr * 100).toFixed(0)}%</span>
                        </div>
                      </div>
                      <div className="w-full h-0.5 bg-gray-800 rounded-full mt-1 overflow-hidden">
                        <motion.div
                          className="h-full rounded-full"
                          initial={{ width: 0 }}
                          animate={{ width: `${Math.min((v.som / v.tam) * 100 * 500, 100)}%` }}
                          transition={{ duration: 1.2, ease: 'easeOut' }}
                          style={{ background: v.color }}
                        />
                      </div>
                    </div>
                  ))}
                </div>
              </div>

              <div className="rounded-lg p-2 border border-amber-900/30 bg-amber-950/10">
                <div className="flex items-center gap-1 mb-1.5">
                  <TrendingUp size={12} className="text-amber-400" />
                  <span className="text-[10px] font-mono text-gray-400">PROYECCION ROI</span>
                </div>
                <div className="space-y-1">
                  {Object.entries(val.roiProjections).map(([year, proj]) => (
                    <ValuationBar
                      key={year}
                      label={year.replace('year', 'Ano ')}
                      value={proj.valuation}
                      maxValue={val.valuationRange.aggressive * 2}
                      color={year === 'year1' ? '#3b82f6' : year === 'year3' ? '#f59e0b' : year === 'year5' ? '#ef4444' : '#a855f7'}
                    />
                  ))}
                </div>
              </div>

              <div className="rounded-lg p-2 border border-gray-800/50">
                <div className="text-[10px] font-mono text-gray-500 mb-1.5">COMPARABLES</div>
                <div className="space-y-1">
                  {val.comparables.map((c) => (
                    <div key={c.name} className="flex justify-between text-[9px] font-mono border-b border-gray-900 pb-0.5">
                      <span className="text-gray-400 truncate">{c.name}</span>
                      <span className="text-gray-300">{formatValue(c.valuation)}</span>
                      <span className="text-gray-600">{c.multiple}x</span>
                    </div>
                  ))}
                </div>
              </div>
            </>
          ) : viewMode === 'ecosystem' && osc ? (
            <>
              <div className="rounded-lg p-2 border border-purple-900/40 bg-purple-950/10">
                <div className="flex items-center gap-1 mb-1">
                  <Eye size={12} className="text-purple-400" />
                  <span className="text-[10px] font-mono text-gray-400">WITNESS NX=0</span>
                </div>
                <div className="flex items-baseline gap-2">
                  <span className="text-lg font-bold font-mono" style={{ color: triadPhaseColors[osc.globalPhase] || '#666' }} data-testid="text-global-phase">
                    {osc.globalPhase === '1' ? 'COLAPSO' : osc.globalPhase === '.±:∓.' ? 'SEMILLA' : 'OBSERVACION'}
                  </span>
                </div>
                <div className="grid grid-cols-2 gap-1 mt-1.5 text-[10px] font-mono">
                  <div>
                    <span className="text-gray-500">Phi: </span>
                    <span className="text-purple-300">{osc.globalPhi.toFixed(6)}</span>
                  </div>
                  <div>
                    <span className="text-gray-500">E: </span>
                    <span className="text-cyan-300">{osc.globalEnergy.toFixed(6)}</span>
                  </div>
                  <div>
                    <span className="text-gray-500">Steps: </span>
                    <span className="text-gray-300">{osc.stepCount}</span>
                  </div>
                  <div>
                    <span className="text-gray-500">Emrg: </span>
                    <span className="text-amber-300">{osc.emergenceCount}</span>
                  </div>
                </div>
              </div>

              <div className="rounded-lg p-2 border border-gray-800/50">
                <div className="flex items-center gap-1 mb-1.5">
                  <Waves size={12} className="text-cyan-400" />
                  <span className="text-[10px] font-mono text-gray-400">DISTRIBUCION TRIADICA</span>
                  <span className="text-[9px] text-gray-600 font-mono ml-auto">{osc.nodeCount} nodos</span>
                </div>
                <PhaseBar distribution={osc.phaseDistribution} />
                <div className="flex justify-between mt-1 text-[9px] font-mono">
                  <span className="text-gray-400">
                    <span style={{ color: '#666' }}>&#9679;</span> {osc.phaseDistribution.observation}
                  </span>
                  <span className="text-gray-400">
                    <span style={{ color: '#a855f7' }}>&#9679;</span> {osc.phaseDistribution.seed}
                  </span>
                  <span className="text-gray-400">
                    <span style={{ color: '#fff' }}>&#9679;</span> {osc.phaseDistribution.collapse}
                  </span>
                </div>
              </div>

              <div className="space-y-1">
                <div className="text-[10px] font-mono text-gray-500 px-1 flex items-center gap-1">
                  <TrendingUp size={10} />
                  TOP Delta-Vi - GRADIENTE DE VALOR
                </div>
                {osc.topDeltaV.map((node) => (
                  <div
                    key={node.id}
                    className="rounded p-1.5 border text-[10px] font-mono"
                    data-testid={`card-oscillator-${node.id}`}
                    style={{
                      borderColor: `${triadPhaseColors[node.phase] || '#333'}44`,
                      background: `${triadPhaseColors[node.phase] || '#333'}08`,
                    }}
                  >
                    <div className="flex justify-between items-center">
                      <span className="text-gray-300 truncate">{node.name}</span>
                      <span
                        className="px-1 rounded text-[8px]"
                        style={{
                          background: `${triadPhaseColors[node.phase] || '#333'}33`,
                          color: triadPhaseColors[node.phase] || '#999',
                        }}
                      >
                        {node.phase === '1' ? 'COL' : node.phase === '.±:∓.' ? 'SEM' : 'OBS'}
                      </span>
                    </div>
                    <div className="flex justify-between mt-0.5">
                      <span className="text-purple-400">dV: {node.deltaV.toFixed(3)}</span>
                      <span className="text-cyan-400">x: {node.x.toFixed(3)}</span>
                      <span className="text-amber-400">v: {node.v.toFixed(3)}</span>
                    </div>
                    <div className="w-full h-0.5 bg-gray-800 rounded-full mt-1 overflow-hidden">
                      <div
                        className="h-full rounded-full transition-all duration-300"
                        style={{
                          width: `${Math.min(Math.max(node.deltaV / 0.6, 0), 1) * 100}%`,
                          background: node.flow > 0.04 ? '#22c55e' : '#a855f7',
                        }}
                      />
                    </div>
                  </div>
                ))}
              </div>
            </>
          ) : (
            <>
              <div
                className="rounded-lg p-2 border"
                style={{ borderColor: `${config.color}44`, background: `${config.color}08` }}
              >
                <div className="flex items-center gap-1 mb-1">
                  <Activity size={12} style={{ color: config.color }} />
                  <span className="text-[10px] font-mono text-gray-400">FASE</span>
                </div>
                <div className="text-lg font-bold font-mono" style={{ color: config.color }} data-testid="text-phase">
                  {phase}
                </div>
                <div className="flex items-center gap-2 mt-1">
                  <span className="text-[10px] text-gray-500 font-mono" data-testid="text-tick">
                    Tick {data?.currentTick || 0}/367
                  </span>
                  <div className="flex-1 h-1 bg-gray-800 rounded-full overflow-hidden">
                    <div
                      className="h-full rounded-full transition-all duration-500"
                      style={{
                        width: `${(data?.phaseProgress || 0) * 100}%`,
                        background: config.color,
                      }}
                    />
                  </div>
                </div>
              </div>

              <div className="rounded-lg p-2 border border-green-900/30 bg-green-950/10">
                <div className="flex items-center gap-1 mb-1">
                  <DollarSign size={12} className="text-green-400" />
                  <span className="text-[10px] font-mono text-gray-400">PORTFOLIO IP</span>
                </div>
                <div className="text-lg font-bold font-mono text-green-400" data-testid="text-portfolio-value">
                  {formatValue(data?.portfolioValue || 0)}
                </div>
                <div className="flex items-center gap-1 mt-1">
                  <TrendingUp size={10} className="text-amber-400" />
                  <span className="text-[10px] text-amber-400 font-mono">
                    {'\u2192'} {formatValue(data?.projectedValue || 0)}
                  </span>
                </div>
              </div>

              <div className="rounded-lg p-2 border border-purple-900/30 bg-purple-950/10">
                <div className="flex items-center gap-1 mb-1">
                  <Globe size={12} className="text-purple-400" />
                  <span className="text-[10px] font-mono text-gray-400">FONDO SISTEMA</span>
                </div>
                <div className="text-sm font-bold font-mono text-purple-400">
                  {formatValue(data?.fundBalance || 0)}
                </div>
                <div className="text-[10px] text-gray-500 font-mono mt-0.5">
                  Phi: {(osc?.globalPhi || data?.opportunity || 0).toFixed(4)}
                </div>
              </div>

              <div className="space-y-1">
                <div className="text-[10px] font-mono text-gray-500 px-1">PATENTES</div>
                {(data?.portfolio || []).slice(0, 4).map((asset) => (
                  <div
                    key={asset.patent_id}
                    className="rounded p-1.5 border text-[10px] font-mono"
                    data-testid={`card-patent-${asset.patent_id}`}
                    style={{
                      borderColor: `${phaseConfig[asset.state]?.color || '#333'}33`,
                      background: `${phaseConfig[asset.state]?.color || '#333'}08`,
                    }}
                  >
                    <div className="flex justify-between items-center">
                      <span className="text-gray-300 truncate">{asset.name}</span>
                      <span
                        className="px-1 rounded text-[8px]"
                        style={{
                          background: `${phaseConfig[asset.state]?.color || '#333'}22`,
                          color: phaseConfig[asset.state]?.color || '#999',
                        }}
                      >
                        {asset.status}
                      </span>
                    </div>
                    <div className="flex justify-between mt-0.5">
                      <span className="text-green-400">{formatValue(asset.current_value)}</span>
                      <span className="text-gray-600">x{asset.multiplier.toFixed(0)}</span>
                      <span className="text-amber-400">{'\u2192'} {formatValue(asset.projected_value)}</span>
                    </div>
                  </div>
                ))}
              </div>

              {data && data.portfolio.length > 4 && (
                <div className="space-y-1">
                  {data.portfolio.slice(4).map((asset) => (
                    <div
                      key={asset.patent_id}
                      className="rounded p-1 border border-gray-800/50 text-[9px] font-mono flex justify-between"
                      data-testid={`card-patent-${asset.patent_id}`}
                    >
                      <span className="text-gray-400 truncate">{asset.name}</span>
                      <span className="text-green-400">{formatValue(asset.projected_value)}</span>
                    </div>
                  ))}
                </div>
              )}
            </>
          )}
        </div>

        <div className="flex-1 min-h-[200px] relative">
          <Canvas camera={{ position: [0, 0, 5], fov: 50 }}>
            <ambientLight intensity={0.3} />
            <pointLight position={[10, 10, 10]} intensity={0.8} />
            <pointLight
              position={[-5, -5, 5]}
              intensity={0.4}
              color={config.hex}
            />
            <GoldenClock
              phase={phase}
              currentTick={data?.currentTick || 0}
              oscDynamics={osc}
            />
            {osc && osc.topDeltaV.length > 0 && (
              <OscillatorSwarm nodes={osc.topDeltaV} />
            )}
            <PhaseLabel
              phase={phase}
              tick={data?.currentTick || 0}
              opportunity={data?.opportunity || 0}
              oscDynamics={osc}
            />
            <OrbitControls
              enableZoom={true}
              enablePan={false}
              autoRotate={isRunning}
              autoRotateSpeed={0.5}
            />
          </Canvas>

          {osc && (
            <div className="absolute top-2 right-2 text-[9px] font-mono bg-black/70 rounded px-2 py-1 space-y-0.5">
              <div className="flex items-center gap-1">
                <span style={{ color: '#666' }}>&#9679;</span>
                <span className="text-gray-400">0 obs</span>
                <span style={{ color: '#a855f7' }}>&#9679;</span>
                <span className="text-gray-400">.+/-. sem</span>
                <span style={{ color: '#fff' }}>&#9679;</span>
                <span className="text-gray-400">1 col</span>
              </div>
            </div>
          )}

          {val && viewMode === 'valuation' && (
            <div className="absolute bottom-2 left-2 text-[9px] font-mono bg-black/80 rounded px-2 py-1.5 border border-green-900/30 max-w-[220px]">
              <div className="text-green-400 font-bold mb-0.5">RANGO VALORACION</div>
              <div className="flex justify-between gap-2">
                <span className="text-amber-400">{formatValue(val.valuationRange.conservative)}</span>
                <span className="text-gray-500">-</span>
                <span className="text-green-400 font-bold">{formatValue(val.valuationRange.base)}</span>
                <span className="text-gray-500">-</span>
                <span className="text-red-400">{formatValue(val.valuationRange.aggressive)}</span>
              </div>
              <div className="flex justify-between mt-0.5 text-gray-500">
                <span>conserv.</span>
                <span>base</span>
                <span>agresivo</span>
              </div>
            </div>
          )}

          {error && (
            <div className="absolute bottom-2 left-2 text-[10px] text-red-400 font-mono bg-red-950/50 px-2 py-0.5 rounded">
              Backend no disponible
            </div>
          )}
        </div>
      </div>

      <AnimatePresence>
        {data?.recentActions && data.recentActions.length > 0 && (
          <motion.div
            initial={{ height: 0, opacity: 0 }}
            animate={{ height: 'auto', opacity: 1 }}
            exit={{ height: 0, opacity: 0 }}
            className="border-t border-gray-800 px-2 py-1 overflow-hidden"
          >
            <div className="text-[9px] font-mono text-gray-500 mb-0.5">ACCIONES RECIENTES</div>
            <div className="flex gap-1 overflow-x-auto">
              {data.recentActions.slice(-5).map((action, i) => (
                <span
                  key={i}
                  className="text-[8px] font-mono px-1.5 py-0.5 rounded whitespace-nowrap"
                  style={{
                    background: action.type === 'CRYSTALLIZE' ? '#3b82f622' :
                                action.type === 'LICENSE' ? '#f59e0b22' :
                                action.type === 'DIRAC_FOLD' ? '#ef444422' :
                                '#33333322',
                    color: action.type === 'CRYSTALLIZE' ? '#3b82f6' :
                           action.type === 'LICENSE' ? '#f59e0b' :
                           action.type === 'DIRAC_FOLD' ? '#ef4444' :
                           '#999',
                  }}
                >
                  {action.type}: {action.description?.slice(0, 30)}
                </span>
              ))}
            </div>
          </motion.div>
        )}
      </AnimatePresence>

      <div className="flex items-center justify-between px-2 py-1 border-t border-gray-800 text-[8px] font-mono text-gray-600">
        <div className="flex gap-3">
          <span style={{ color: '#3b82f6' }}>ORDEN</span>
          <span style={{ color: '#f59e0b' }}>TRANSICION</span>
          <span style={{ color: '#ef4444' }}>CAOS</span>
          {osc && <span style={{ color: '#a855f7' }}>Phi={osc.globalPhi.toFixed(3)}</span>}
        </div>
        <span>phi=1.618 | {osc?.nodeCount || 0} osc | Ciclo {data?.elapsedCycles || 0}</span>
      </div>
    </div>
  );
}

export default OmegaChronometer;
