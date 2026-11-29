import { useState, useEffect, useCallback, useRef } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import {
  Heart, Play, Pause, Map, BookOpen, Zap,
  ArrowRight, Circle, ChevronRight
} from 'lucide-react';
import { Card } from '@/components/ui/card';

interface Organ {
  id: string;
  name: string;
  role: string;
  description: string;
  color: string;
  health: number;
}

interface Link {
  source: string;
  target: string;
  flow_type: string;
  data: string;
  active: boolean;
}

interface HeartbeatData {
  tick: number;
  phase: string;
  organs: Record<string, any>;
  flows: Array<{ from: string; to: string; type: string; value: number }>;
  hermes: { total_value: number; flow_state: string; mode: string };
  financial: { portfolio_value: number; sovereignty: number };
  value_generated: number;
}

interface DriveStep {
  step: number;
  organ: string;
  action: string;
  description: string;
  why: string;
  data_out: string;
}

const ORGAN_POSITIONS: Record<string, { x: number; y: number }> = {
  nexus_temporal: { x: 50, y: 5 },
  quantum_observer: { x: 15, y: 30 },
  anomaly_detector: { x: 85, y: 30 },
  ontological_core: { x: 50, y: 32 },
  hardware_explorer: { x: 10, y: 60 },
  hermes_engine: { x: 50, y: 55 },
  hermes_financial: { x: 85, y: 60 },
  ssb_orchestrator: { x: 50, y: 78 },
  self_network: { x: 50, y: 95 },
};

export default function IntegrationMap() {
  const [organs, setOrgans] = useState<Organ[]>([]);
  const [links, setLinks] = useState<Link[]>([]);
  const [heartbeat, setHeartbeat] = useState<HeartbeatData | null>(null);
  const [isBeating, setIsBeating] = useState(false);
  const [beatCount, setBeatCount] = useState(0);
  const [activeTab, setActiveTab] = useState<'map' | 'drivetrough' | 'heartbeat'>('map');
  const [driveSteps, setDriveSteps] = useState<DriveStep[]>([]);
  const [drivePhilosophy, setDrivePhilosophy] = useState('');
  const [activeStep, setActiveStep] = useState(-1);
  const [selectedOrgan, setSelectedOrgan] = useState<Organ | null>(null);
  const [pulsingLinks, setPulsingLinks] = useState<Set<string>>(new Set());

  const fetchMap = useCallback(async () => {
    try {
      const res = await fetch('/api/integration-map');
      const data = await res.json();
      if (data.success) {
        setOrgans(data.organs || []);
        setLinks(data.links || []);
        setBeatCount(data.heartbeats || 0);
      }
    } catch (e) { console.error('Map error:', e); }
  }, []);

  const fetchDrivetrough = useCallback(async () => {
    try {
      const res = await fetch('/api/drivetrough');
      const data = await res.json();
      if (data.success) {
        setDriveSteps(data.steps || []);
        setDrivePhilosophy(data.philosophy || '');
      }
    } catch (e) { console.error('Drivetrough error:', e); }
  }, []);

  const executeHeartbeat = useCallback(async () => {
    try {
      const res = await fetch('/api/heartbeat', { method: 'POST' });
      const data = await res.json();
      if (data.success) {
        setHeartbeat(data);
        setBeatCount(prev => prev + 1);

        const newPulsing = new Set<string>();
        (data.flows || []).forEach((f: any) => {
          newPulsing.add(`${f.from}-${f.to}`);
        });
        setPulsingLinks(newPulsing);
        setTimeout(() => setPulsingLinks(new Set()), 800);
      }
    } catch (e) { console.error('Heartbeat error:', e); }
  }, []);

  useEffect(() => {
    fetchMap();
    fetchDrivetrough();
  }, [fetchMap, fetchDrivetrough]);

  useEffect(() => {
    if (!isBeating) return;
    const interval = setInterval(executeHeartbeat, 2000);
    return () => clearInterval(interval);
  }, [isBeating, executeHeartbeat]);

  const getOrganColor = (id: string): string => {
    const organ = organs.find(o => o.id === id);
    return organ?.color || '#666';
  };

  const tabs = [
    { id: 'map', label: 'Mapa', icon: <Map className="w-3 h-3" /> },
    { id: 'heartbeat', label: 'Heartbeat', icon: <Heart className="w-3 h-3" /> },
    { id: 'drivetrough', label: 'Drivetrough', icon: <BookOpen className="w-3 h-3" /> },
  ];

  return (
    <div className="space-y-2">
      <Card className="bg-gradient-to-br from-gray-900/80 to-black/80 border-cyan-500/30 p-3">
        <div className="flex items-center justify-between mb-3">
          <div className="flex items-center gap-2">
            <motion.div
              animate={isBeating ? {
                scale: [1, 1.3, 1],
                opacity: [1, 0.7, 1]
              } : {}}
              transition={{ duration: 0.8, repeat: isBeating ? Infinity : 0 }}
            >
              <Heart className="w-5 h-5 text-red-400" />
            </motion.div>
            <span className="text-cyan-300 font-mono text-sm font-bold">INTEGRACIÓN MAESTRA</span>
            <span className="text-cyan-500/50 font-mono text-[10px]">
              {beatCount} latidos
            </span>
          </div>
          <div className="flex gap-1">
            <button
              onClick={() => setIsBeating(!isBeating)}
              className={`p-1.5 rounded transition-colors ${isBeating ? 'bg-red-500/30 text-red-300' : 'bg-green-500/30 text-green-300'}`}
              data-testid="btn-heartbeat-toggle"
            >
              {isBeating ? <Pause className="w-3 h-3" /> : <Play className="w-3 h-3" />}
            </button>
            <button
              onClick={executeHeartbeat}
              disabled={isBeating}
              className="p-1.5 bg-cyan-500/30 text-cyan-300 rounded disabled:opacity-50"
              data-testid="btn-heartbeat-single"
            >
              <Heart className="w-3 h-3" />
            </button>
          </div>
        </div>

        {heartbeat && (
          <div className="grid grid-cols-4 gap-1 mb-3">
            <div className="bg-black/40 rounded p-1.5 text-center">
              <div className="text-purple-400 font-mono text-xs">{heartbeat.phase}</div>
              <div className="text-purple-500/50 text-[9px] font-mono">FASE</div>
            </div>
            <div className="bg-black/40 rounded p-1.5 text-center">
              <div className="text-green-400 font-mono text-xs">{(heartbeat.value_generated ?? 0).toFixed(3)}</div>
              <div className="text-green-500/50 text-[9px] font-mono">VALOR</div>
            </div>
            <div className="bg-black/40 rounded p-1.5 text-center">
              <div className="text-amber-400 font-mono text-xs">{heartbeat.hermes?.flow_state ?? '---'}</div>
              <div className="text-amber-500/50 text-[9px] font-mono">FLUJO</div>
            </div>
            <div className="bg-black/40 rounded p-1.5 text-center">
              <div className="text-cyan-400 font-mono text-xs">{(heartbeat.financial?.sovereignty ?? 0).toFixed(1)}</div>
              <div className="text-cyan-500/50 text-[9px] font-mono">SOV.</div>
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
                  ? 'bg-cyan-500/30 text-cyan-300'
                  : 'bg-black/20 text-cyan-500/50 hover:text-cyan-400'
              }`}
              data-testid={`tab-integration-${tab.id}`}
            >
              {tab.icon}
              {tab.label}
            </button>
          ))}
        </div>

        <AnimatePresence mode="wait">
          {activeTab === 'map' && (
            <motion.div
              key="map"
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              exit={{ opacity: 0 }}
            >
              <div className="relative bg-black/50 rounded-lg p-2" style={{ height: '320px' }}>
                {links.map((link, i) => {
                  const src = ORGAN_POSITIONS[link.source];
                  const tgt = ORGAN_POSITIONS[link.target];
                  if (!src || !tgt) return null;
                  const isPulsing = pulsingLinks.has(`${link.source}-${link.target}`);
                  return (
                    <svg
                      key={i}
                      className="absolute inset-0 w-full h-full pointer-events-none"
                      style={{ zIndex: 0 }}
                    >
                      <line
                        x1={`${src.x}%`} y1={`${src.y + 4}%`}
                        x2={`${tgt.x}%`} y2={`${tgt.y}%`}
                        stroke={isPulsing ? getOrganColor(link.source) : '#333'}
                        strokeWidth={isPulsing ? 2 : 0.5}
                        strokeOpacity={isPulsing ? 0.8 : 0.3}
                        strokeDasharray={isPulsing ? '' : '3,3'}
                      />
                    </svg>
                  );
                })}

                {organs.map(organ => {
                  const pos = ORGAN_POSITIONS[organ.id];
                  if (!pos) return null;
                  const isActive = heartbeat?.organs?.[organ.id];
                  return (
                    <motion.div
                      key={organ.id}
                      className="absolute cursor-pointer"
                      style={{
                        left: `${pos.x}%`,
                        top: `${pos.y}%`,
                        transform: 'translate(-50%, -50%)',
                        zIndex: 10
                      }}
                      whileHover={{ scale: 1.2 }}
                      onClick={() => setSelectedOrgan(selectedOrgan?.id === organ.id ? null : organ)}
                    >
                      <div
                        className="rounded-lg px-2 py-1 text-center border"
                        style={{
                          borderColor: organ.color + '60',
                          backgroundColor: organ.color + '15',
                          boxShadow: isActive ? `0 0 8px ${organ.color}40` : 'none'
                        }}
                      >
                        <div className="font-mono text-[9px] font-bold" style={{ color: organ.color }}>
                          {organ.role.toUpperCase()}
                        </div>
                        <div className="text-[8px] text-gray-400 font-mono whitespace-nowrap">
                          {organ.name.split(' ').pop()}
                        </div>
                        <div className="h-0.5 rounded mt-0.5" style={{
                          backgroundColor: organ.color,
                          width: `${organ.health * 100}%`,
                          opacity: 0.6
                        }} />
                      </div>
                    </motion.div>
                  );
                })}

                {selectedOrgan && (
                  <motion.div
                    initial={{ opacity: 0, y: 10 }}
                    animate={{ opacity: 1, y: 0 }}
                    className="absolute bottom-2 left-2 right-2 bg-black/90 border rounded p-2 z-20"
                    style={{ borderColor: selectedOrgan.color + '60' }}
                  >
                    <div className="font-mono text-xs font-bold" style={{ color: selectedOrgan.color }}>
                      {selectedOrgan.name} ({selectedOrgan.role})
                    </div>
                    <div className="text-gray-400 text-[10px] font-mono mt-1">
                      {selectedOrgan.description}
                    </div>
                    <div className="flex items-center gap-2 mt-1">
                      <span className="text-[9px] text-gray-500 font-mono">Conexiones:</span>
                      <span className="text-[9px] font-mono" style={{ color: selectedOrgan.color }}>
                        {links.filter(l => l.source === selectedOrgan.id || l.target === selectedOrgan.id).length}
                      </span>
                      <span className="text-[9px] text-gray-500 font-mono ml-2">Salud:</span>
                      <span className="text-[9px] font-mono" style={{ color: selectedOrgan.color }}>
                        {(selectedOrgan.health * 100).toFixed(0)}%
                      </span>
                    </div>
                  </motion.div>
                )}
              </div>
            </motion.div>
          )}

          {activeTab === 'heartbeat' && (
            <motion.div
              key="heartbeat"
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              exit={{ opacity: 0 }}
              className="space-y-2"
            >
              {heartbeat?.flows ? (
                heartbeat.flows.map((flow, i) => (
                  <motion.div
                    key={i}
                    initial={{ opacity: 0, x: -20 }}
                    animate={{ opacity: 1, x: 0 }}
                    transition={{ delay: i * 0.05 }}
                    className="flex items-center gap-2 p-1.5 bg-black/30 rounded"
                  >
                    <span className="font-mono text-[10px] font-bold" style={{ color: getOrganColor(flow.from), minWidth: '60px' }}>
                      {flow.from.split('_').pop()?.toUpperCase()}
                    </span>
                    <ArrowRight className="w-3 h-3 text-gray-500 flex-shrink-0" />
                    <span className="font-mono text-[10px] font-bold" style={{ color: getOrganColor(flow.to), minWidth: '60px' }}>
                      {flow.to.split('_').pop()?.toUpperCase()}
                    </span>
                    <span className="text-gray-500 font-mono text-[9px] flex-1 truncate">
                      {flow.type}
                    </span>
                    <span className="text-green-400 font-mono text-[9px]">
                      +{flow.value.toFixed(2)}
                    </span>
                  </motion.div>
                ))
              ) : (
                <div className="p-4 text-center text-gray-500 font-mono text-sm">
                  <Heart className="w-8 h-8 mx-auto mb-2 opacity-30" />
                  Pulsa el corazón para ejecutar un heartbeat
                </div>
              )}
            </motion.div>
          )}

          {activeTab === 'drivetrough' && (
            <motion.div
              key="drivetrough"
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              exit={{ opacity: 0 }}
              className="space-y-2 max-h-[340px] overflow-y-auto"
            >
              {driveSteps.map((step, i) => (
                <motion.div
                  key={i}
                  className={`p-2 rounded cursor-pointer transition-all ${
                    activeStep === i ? 'bg-black/60 border' : 'bg-black/20'
                  }`}
                  style={{ borderColor: activeStep === i ? getOrganColor(step.organ) + '60' : 'transparent' }}
                  onClick={() => setActiveStep(activeStep === i ? -1 : i)}
                >
                  <div className="flex items-center gap-2">
                    <span className="w-5 h-5 rounded-full flex items-center justify-center text-[10px] font-bold font-mono" style={{
                      backgroundColor: getOrganColor(step.organ) + '30',
                      color: getOrganColor(step.organ)
                    }}>
                      {step.step}
                    </span>
                    <span className="font-mono text-xs font-bold" style={{ color: getOrganColor(step.organ) }}>
                      {step.action}
                    </span>
                    <ChevronRight className={`w-3 h-3 text-gray-500 transition-transform ${activeStep === i ? 'rotate-90' : ''}`} />
                  </div>
                  <div className="text-gray-300 text-[11px] font-mono mt-1 ml-7">
                    {step.description}
                  </div>
                  {activeStep === i && (
                    <motion.div
                      initial={{ height: 0, opacity: 0 }}
                      animate={{ height: 'auto', opacity: 1 }}
                      className="ml-7 mt-2 space-y-1"
                    >
                      <div className="text-amber-300/80 text-[10px] font-mono italic">
                        Por qué: {step.why}
                      </div>
                      <div className="text-cyan-400/60 text-[10px] font-mono bg-black/40 p-1 rounded">
                        {step.data_out}
                      </div>
                    </motion.div>
                  )}
                </motion.div>
              ))}

              {drivePhilosophy && (
                <div className="p-3 bg-purple-500/10 border border-purple-500/20 rounded mt-3">
                  <div className="text-purple-300 text-[10px] font-mono leading-relaxed">
                    {drivePhilosophy}
                  </div>
                </div>
              )}
            </motion.div>
          )}
        </AnimatePresence>
      </Card>
    </div>
  );
}
