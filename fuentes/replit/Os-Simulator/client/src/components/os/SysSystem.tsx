import { useState, useEffect } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { 
  Cpu, HardDrive, FolderTree, Activity, Waves, 
  ChevronRight, Thermometer, Brain, Zap, Heart, ArrowRight,
  Atom, Ghost, Circle, AlertTriangle
} from 'lucide-react';

interface SysSystemProps {
  kernel: any;
  ternary: any;
  resonance: any;
  stress: number;
  mandalaData: any;
  isGenesisThinking: boolean;
  activeMemoryIds: number[];
  onEquilibriumReached: () => void;
}

type TabId = 'processes' | 'files' | 'performance' | 'bus' | 'transductor' | 'memory' | 'trinity';

const TABS: { id: TabId; label: string; icon: React.ReactNode; desc: string }[] = [
  { id: 'processes', label: 'PROCESOS', icon: <Cpu size={14} />, desc: 'Monitor de procesos activos' },
  { id: 'files', label: 'ARCHIVOS', icon: <FolderTree size={14} />, desc: 'Sistema de archivos virtual' },
  { id: 'performance', label: 'RENDIMIENTO', icon: <Activity size={14} />, desc: 'Métricas del sistema' },
  { id: 'bus', label: 'BUS', icon: <Waves size={14} />, desc: 'Bus ternario (-1, 0, +1)' },
  { id: 'transductor', label: 'TRANSDUCTOR', icon: <Brain size={14} />, desc: 'Traductor semántico humano↔ternario' },
  { id: 'memory', label: 'BIBLIOTECA', icon: <HardDrive size={14} />, desc: 'Memorias cristalizadas' },
  { id: 'trinity', label: 'TRINITY', icon: <Atom size={14} />, desc: 'Trinidad de la Fuga - E=-mc², Stasis, Banach-Tarski' },
];

export function SysSystem({ 
  kernel, ternary, resonance, stress, mandalaData, 
  isGenesisThinking, activeMemoryIds, onEquilibriumReached 
}: SysSystemProps) {
  const [activeTab, setActiveTab] = useState<TabId>('processes');
  const [showTutorial, setShowTutorial] = useState(true);

  const cpuUsage = kernel?.processes?.filter((p: any) => p.state === 'RUNNING').length * 15 || 0;
  const memUsage = kernel?.memory ? 
    Math.round((kernel.memory.frames.filter((f: any) => f.processId !== null).length / kernel.memory.totalFrames) * 100) : 0;
  const entropy = ternary?.quantumState?.entropy || 0;
  const temp = Math.min(150, 20 + stress * 2 + entropy * 50);

  const getTempLabel = () => {
    if (temp >= 111) return '!!FIEBRE!!';
    if (temp >= 60) return 'FIEBRE';
    return 'TEMP';
  };

  const getTempColor = () => {
    if (temp >= 111) return 'text-red-500 animate-pulse';
    if (temp >= 60) return 'text-orange-400';
    return 'text-green-400';
  };

  return (
    <div className="h-full flex flex-col bg-black/90 text-green-400 font-mono text-xs overflow-hidden">
      {showTutorial && (
        <motion.div 
          initial={{ opacity: 0, y: -10 }}
          animate={{ opacity: 1, y: 0 }}
          className="bg-cyan-900/30 border border-cyan-500/30 rounded m-2 p-2"
        >
          <div className="flex justify-between items-start">
            <div>
              <div className="text-cyan-400 font-bold mb-1">SYS-ST3EM - Centro de Control</div>
              <p className="text-cyan-300/70 text-[10px]">
                Panel unificado del núcleo del sistema. Monitorea procesos, archivos, 
                rendimiento, bus ternario y biblioteca de memorias.
              </p>
            </div>
            <button 
              onClick={() => setShowTutorial(false)}
              className="text-cyan-400 hover:text-white"
            >×</button>
          </div>
        </motion.div>
      )}

      <div className="flex border-b border-green-900/50">
        {TABS.map(tab => (
          <button
            key={tab.id}
            onClick={() => setActiveTab(tab.id)}
            className={`flex items-center gap-1 px-2 py-1.5 transition-all ${
              activeTab === tab.id 
                ? 'bg-green-900/40 text-green-300 border-b-2 border-green-400' 
                : 'text-green-600 hover:text-green-400 hover:bg-green-900/20'
            }`}
            title={tab.desc}
          >
            {tab.icon}
            <span className="hidden sm:inline">{tab.label}</span>
          </button>
        ))}
      </div>

      <div className="flex-1 overflow-auto p-2">
        <AnimatePresence mode="wait">
          {activeTab === 'processes' && (
            <motion.div key="proc" initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }}>
              <ProcessesPanel kernel={kernel} ternary={ternary} />
            </motion.div>
          )}
          {activeTab === 'files' && (
            <motion.div key="files" initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }}>
              <FilesPanel kernel={kernel} />
            </motion.div>
          )}
          {activeTab === 'performance' && (
            <motion.div key="perf" initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }}>
              <PerformancePanel 
                cpuUsage={cpuUsage} 
                memUsage={memUsage} 
                entropy={entropy} 
                health={kernel?.health || 100}
                resonance={resonance}
                tick={kernel?.tick || 0}
              />
            </motion.div>
          )}
          {activeTab === 'bus' && (
            <motion.div key="bus" initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }}>
              <BusPanel ternary={ternary} />
            </motion.div>
          )}
          {activeTab === 'transductor' && (
            <motion.div key="trans" initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }}>
              <TransductorPanel kernel={kernel} />
            </motion.div>
          )}
          {activeTab === 'memory' && (
            <motion.div key="mem" initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }}>
              <MemoryPanel 
                isThinking={isGenesisThinking} 
                activeIds={activeMemoryIds}
                kernel={kernel}
              />
            </motion.div>
          )}
          {activeTab === 'trinity' && (
            <motion.div key="trinity" initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }}>
              <TrinityFugaPanel />
            </motion.div>
          )}
        </AnimatePresence>
      </div>

      <div className="border-t border-green-900/50 p-2 flex justify-between items-center bg-black/50">
        <div className="flex gap-3">
          <StatusBadge icon={<Brain size={12} />} label="SINAPSIS" value={`${Math.round((resonance.Bio + resonance.Tech) / 2)}%`} color="text-purple-400" />
          <StatusBadge icon={<Heart size={12} />} label="PRANA" value={`${100 - stress}%`} color="text-pink-400" />
          <StatusBadge icon={<Zap size={12} />} label="MNEMOSYNE" value={`${memUsage}%`} color="text-cyan-400" />
          <StatusBadge icon={<Thermometer size={12} />} label={getTempLabel()} value={`${Math.round(temp)}°`} color={getTempColor()} />
        </div>
        <div className="text-green-600 text-[9px]">
          TICK: {kernel?.tick || 0}
        </div>
      </div>
    </div>
  );
}

function StatusBadge({ icon, label, value, color }: { icon: React.ReactNode; label: string; value: string; color: string }) {
  return (
    <div className={`flex items-center gap-1 ${color}`}>
      {icon}
      <span className="text-[9px] opacity-70">{label}</span>
      <span className="font-bold">{value}</span>
    </div>
  );
}

function ProcessesPanel({ kernel, ternary }: { kernel: any; ternary: any }) {
  const processes = kernel?.processes || [];
  
  return (
    <div className="space-y-1">
      <div className="text-green-500 mb-2 flex items-center gap-2">
        <Cpu size={14} />
        PROCESOS ACTIVOS: {processes.length}
      </div>
      {processes.length === 0 ? (
        <div className="text-green-600/50 text-center py-4">No hay procesos activos</div>
      ) : (
        <div className="space-y-1">
          {processes.slice(0, 8).map((p: any, i: number) => (
            <div key={p.id || i} className="flex items-center justify-between bg-green-900/20 rounded px-2 py-1">
              <div className="flex items-center gap-2">
                <div className={`w-2 h-2 rounded-full ${
                  p.state === 'RUNNING' ? 'bg-green-400 animate-pulse' :
                  p.state === 'BLOCKED' ? 'bg-red-400' : 'bg-yellow-400'
                }`} />
                <span>{p.name || `P${p.id}`}</span>
              </div>
              <div className="flex gap-2 text-[9px]">
                <span className="text-green-600">PRI:{p.priority || 1}</span>
                <span className="text-cyan-400">SPIN:{p.quantumSpin || '↑'}</span>
                <span className="text-purple-400">COH:{Math.round((p.coherence || 0.5) * 100)}%</span>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}

function FilesPanel({ kernel }: { kernel: any }) {
  const files = kernel?.fileSystem?.files || [];
  const [currentPath, setCurrentPath] = useState('/');
  
  return (
    <div className="space-y-1">
      <div className="text-green-500 mb-2 flex items-center gap-2">
        <FolderTree size={14} />
        <span className="text-green-400">{currentPath}</span>
      </div>
      <div className="space-y-1">
        {['home', 'akashic', 'genesis', 'dreams', 'logs'].map(dir => (
          <div 
            key={dir}
            className="flex items-center gap-2 bg-green-900/20 rounded px-2 py-1 cursor-pointer hover:bg-green-900/40"
          >
            <FolderTree size={12} className="text-yellow-400" />
            <span>{dir}/</span>
            <ChevronRight size={12} className="ml-auto text-green-600" />
          </div>
        ))}
        {files.slice(0, 5).map((f: any, i: number) => (
          <div key={i} className="flex items-center gap-2 bg-green-900/10 rounded px-2 py-1">
            <span className="text-cyan-400">📄</span>
            <span>{f.name || `file_${i}.aet`}</span>
            <span className="ml-auto text-green-600 text-[9px]">{f.size || '1.2K'}</span>
          </div>
        ))}
      </div>
    </div>
  );
}

function PerformancePanel({ cpuUsage, memUsage, entropy, health, resonance, tick }: any) {
  return (
    <div className="space-y-3">
      <div className="text-green-500 mb-2 flex items-center gap-2">
        <Activity size={14} />
        MÉTRICAS DEL SISTEMA
      </div>
      <div className="grid grid-cols-2 gap-2">
        <MetricBar label="CPU" value={cpuUsage} color="green" />
        <MetricBar label="MEM" value={memUsage} color="cyan" />
        <MetricBar label="ENTROPY" value={entropy * 100} color="purple" />
        <MetricBar label="HEALTH" value={health} color="pink" />
      </div>
      <div className="grid grid-cols-4 gap-1 mt-2">
        <MiniStat label="BIO" value={resonance?.Bio || 0} />
        <MiniStat label="SOC" value={resonance?.Social || 0} />
        <MiniStat label="TECH" value={resonance?.Tech || 0} />
        <MiniStat label="COS" value={resonance?.Cosmic || 0} />
      </div>
      <div className="text-center text-green-600 text-[9px] mt-2">
        TICK RATE: {tick} | UPTIME: {Math.floor(tick / 60)}m {tick % 60}s
      </div>
    </div>
  );
}

function MetricBar({ label, value, color }: { label: string; value: number; color: string }) {
  const clampedValue = Math.min(100, Math.max(0, value));
  const colorClass = {
    green: 'bg-green-500',
    cyan: 'bg-cyan-500',
    purple: 'bg-purple-500',
    pink: 'bg-pink-500',
  }[color] || 'bg-green-500';
  
  return (
    <div>
      <div className="flex justify-between text-[9px] mb-0.5">
        <span>{label}</span>
        <span>{Math.round(clampedValue)}%</span>
      </div>
      <div className="h-2 bg-green-900/30 rounded overflow-hidden">
        <motion.div 
          className={`h-full ${colorClass}`}
          initial={{ width: 0 }}
          animate={{ width: `${clampedValue}%` }}
          transition={{ duration: 0.5 }}
        />
      </div>
    </div>
  );
}

function MiniStat({ label, value }: { label: string; value: number }) {
  return (
    <div className="text-center bg-green-900/20 rounded py-1">
      <div className="text-[8px] text-green-600">{label}</div>
      <div className="text-green-400 font-bold">{Math.round(value)}</div>
    </div>
  );
}

function BusPanel({ ternary }: { ternary: any }) {
  const bus = ternary?.quantumState?.bus || [0, 0, 0, 0, 0, 0, 0, 0];
  
  return (
    <div className="space-y-2">
      <div className="text-green-500 mb-2 flex items-center gap-2">
        <Waves size={14} />
        BUS TERNARIO (8 CANALES)
      </div>
      <div className="grid grid-cols-8 gap-1">
        {bus.map((val: number, i: number) => (
          <div key={i} className="text-center">
            <div className={`h-16 w-full rounded flex items-end justify-center ${
              val > 0 ? 'bg-green-900/30' : val < 0 ? 'bg-red-900/30' : 'bg-gray-900/30'
            }`}>
              <motion.div 
                className={`w-full rounded-t ${
                  val > 0 ? 'bg-green-500' : val < 0 ? 'bg-red-500' : 'bg-gray-500'
                }`}
                animate={{ height: `${Math.abs(val) * 100}%` }}
              />
            </div>
            <div className="text-[9px] mt-0.5 text-green-600">
              {val > 0 ? '+1' : val < 0 ? '-1' : '0'}
            </div>
          </div>
        ))}
      </div>
      <div className="text-center text-green-600 text-[9px] mt-2">
        ESTADO: {ternary?.quantumState?.superposition ? 'SUPERPOSICIÓN' : 'COLAPSADO'}
      </div>
    </div>
  );
}

function TransductorPanel({ kernel }: { kernel: any }) {
  const [input, setInput] = useState('');
  const [ternaryOutput, setTernaryOutput] = useState<number[]>([]);

  const translate = () => {
    if (!input.trim()) return;
    const output = input.split('').map(char => {
      const code = char.charCodeAt(0);
      if (code % 3 === 0) return 1;
      if (code % 3 === 1) return 0;
      return -1;
    });
    setTernaryOutput(output.slice(0, 16));
  };

  return (
    <div className="space-y-3">
      <div className="text-green-500 mb-2 flex items-center gap-2">
        <Brain size={14} />
        TRANSDUCTOR SEMÁNTICO
      </div>
      
      <div className="bg-green-900/20 rounded p-2 text-[10px] text-green-300/70">
        Traduce lenguaje humano a señales ternarias (-1, 0, +1). El kernel procesa estas señales para ejecutar acciones.
      </div>

      <div className="flex gap-1">
        <input
          type="text"
          value={input}
          onChange={e => setInput(e.target.value)}
          onKeyDown={e => e.key === 'Enter' && translate()}
          placeholder="Escribe algo..."
          className="flex-1 bg-green-900/20 border border-green-900/50 rounded px-2 py-1 text-green-300"
        />
        <button onClick={translate} className="bg-green-700 hover:bg-green-600 px-3 rounded">
          →
        </button>
      </div>

      {ternaryOutput.length > 0 && (
        <div className="bg-green-900/20 rounded p-2">
          <div className="text-[9px] text-green-600 mb-1">SEÑAL TERNARIA</div>
          <div className="flex gap-0.5 flex-wrap">
            {ternaryOutput.map((val, i) => (
              <div 
                key={i}
                className={`w-6 h-6 rounded text-[10px] flex items-center justify-center font-bold ${
                  val > 0 ? 'bg-green-700 text-green-200' :
                  val < 0 ? 'bg-red-700 text-red-200' : 'bg-gray-700 text-gray-300'
                }`}
              >
                {val > 0 ? '+' : val < 0 ? '-' : '0'}
              </div>
            ))}
          </div>
        </div>
      )}

      <div className="grid grid-cols-3 gap-2 text-center">
        <div className="bg-green-900/20 rounded p-1">
          <div className="text-green-500 font-bold">+1</div>
          <div className="text-[8px] text-green-600">AFIRMACIÓN</div>
        </div>
        <div className="bg-gray-900/20 rounded p-1">
          <div className="text-gray-400 font-bold">0</div>
          <div className="text-[8px] text-gray-500">NEUTRO</div>
        </div>
        <div className="bg-red-900/20 rounded p-1">
          <div className="text-red-500 font-bold">-1</div>
          <div className="text-[8px] text-red-600">NEGACIÓN</div>
        </div>
      </div>
    </div>
  );
}

function MemoryPanel({ isThinking, activeIds, kernel }: any) {
  const memories = kernel?.memory?.frames?.filter((f: any) => f.processId !== null) || [];
  
  return (
    <div className="space-y-2">
      <div className="text-green-500 mb-2 flex items-center gap-2">
        <HardDrive size={14} />
        BIBLIOTECA DE MEMORIAS
        {isThinking && <span className="text-cyan-400 animate-pulse text-[9px]">(PROCESANDO...)</span>}
      </div>
      <div className="grid grid-cols-8 gap-1">
        {Array.from({ length: 32 }).map((_, i) => {
          const isActive = memories.some((m: any) => m.frame === i);
          const isHighlighted = activeIds.includes(`mem_${i}`);
          return (
            <motion.div
              key={i}
              className={`h-6 rounded text-[8px] flex items-center justify-center cursor-pointer ${
                isHighlighted ? 'bg-cyan-500 text-black' :
                isActive ? 'bg-green-700 text-green-200' : 'bg-green-900/20 text-green-700'
              }`}
              animate={isHighlighted ? { scale: [1, 1.1, 1] } : {}}
              transition={{ duration: 0.5 }}
            >
              {i.toString(16).toUpperCase()}
            </motion.div>
          );
        })}
      </div>
      <div className="text-center text-green-600 text-[9px] mt-2">
        FRAMES USADOS: {memories.length}/32 | ACTIVOS: {activeIds.length}
      </div>
    </div>
  );
}

function TrinityFugaPanel() {
  const [trinityData, setTrinityData] = useState<any>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchTrinity = async () => {
      try {
        const res = await fetch('/api/trinity-fuga/status');
        const data = await res.json();
        if (data.success) {
          setTrinityData(data);
        }
      } catch (e) {
        console.error('Trinity fetch error:', e);
      } finally {
        setLoading(false);
      }
    };
    fetchTrinity();
    const interval = setInterval(fetchTrinity, 3000);
    return () => clearInterval(interval);
  }, []);

  if (loading) {
    return (
      <div className="text-center py-8 text-green-600 animate-pulse">
        Conectando con Trinidad de la Fuga...
      </div>
    );
  }

  if (!trinityData) {
    return (
      <div className="text-center py-8 text-red-400">
        Error conectando con Trinity Fuga
      </div>
    );
  }

  const { dirac, groky, banach, shadow, base, tick } = trinityData;

  return (
    <div className="space-y-3">
      <div className="text-purple-400 mb-2 flex items-center gap-2">
        <Atom size={14} />
        TRINITY DE LA FUGA v{trinityData.version}
        <span className="text-[9px] text-green-600 ml-auto">BASE: {base} | TICK: {tick}</span>
      </div>

      <div className="grid grid-cols-2 gap-2">
        <div className="bg-purple-900/20 border border-purple-500/30 rounded p-2">
          <div className="text-purple-400 text-[10px] font-bold mb-1 flex items-center gap-1">
            <Zap size={10} /> DIRAC ENERGY (E=-mc²)
          </div>
          <div className="text-[9px] space-y-0.5">
            <div className="flex justify-between">
              <span className="text-purple-300/70">Pool:</span>
              <span className={`font-mono ${dirac.energy_pool < 0 ? 'text-red-400' : 'text-green-400'}`}>
                {dirac.energy_pool.toFixed(2)}
              </span>
            </div>
            <div className="flex justify-between">
              <span className="text-purple-300/70">Procesos:</span>
              <span className="text-cyan-400">{dirac.active_processes}</span>
            </div>
            <div className="flex justify-between">
              <span className="text-purple-300/70">Oportunidad:</span>
              <span className="text-yellow-400">{dirac.total_opportunity_lost.toFixed(2)}</span>
            </div>
          </div>
        </div>

        <div className={`border rounded p-2 ${groky.stasis_active ? 'bg-blue-900/40 border-blue-400 animate-pulse' : 'bg-amber-900/20 border-amber-500/30'}`}>
          <div className="text-amber-400 text-[10px] font-bold mb-1 flex items-center gap-1">
            <AlertTriangle size={10} /> GROKY LOGIC
            {groky.stasis_active && <span className="text-blue-400 ml-1">STASIS</span>}
          </div>
          <div className="text-[9px] space-y-0.5">
            <div className="flex justify-between">
              <span className="text-amber-300/70">Miedo Global:</span>
              <span className={`font-mono ${groky.global_fear < 0.3 ? 'text-blue-400' : 'text-green-400'}`}>
                {(groky.global_fear * 100).toFixed(1)}%
              </span>
            </div>
            <div className="flex justify-between">
              <span className="text-amber-300/70">Stasis:</span>
              <span className={groky.stasis_active ? 'text-blue-400 font-bold' : 'text-green-400'}>
                {groky.stasis_active ? `ACTIVO (${groky.stasis_cycles})` : 'OFF'}
              </span>
            </div>
            <div className="flex justify-between">
              <span className="text-amber-300/70">Historial:</span>
              <span className="text-cyan-400">{groky.fear_history_length} muestras</span>
            </div>
          </div>
        </div>

        <div className={`border rounded p-2 ${base === 3 ? 'bg-emerald-900/30 border-emerald-400' : 'bg-gray-900/20 border-gray-600/30'}`}>
          <div className="text-emerald-400 text-[10px] font-bold mb-1 flex items-center gap-1">
            <Circle size={10} /> BANACH-TARSKI
            {banach.is_dividing && <span className="text-yellow-400 ml-1 animate-pulse">DIVIDIENDO</span>}
          </div>
          <div className="text-[9px] space-y-0.5">
            <div className="flex justify-between">
              <span className="text-emerald-300/70">Fase:</span>
              <span className={`font-mono ${banach.phase === 'bifurcated' ? 'text-yellow-400' : 'text-green-400'}`}>
                {banach.phase.toUpperCase()}
              </span>
            </div>
            <div className="flex justify-between">
              <span className="text-emerald-300/70">Saturación:</span>
              <span className={`${banach.saturation > 0.9 ? 'text-red-400' : 'text-cyan-400'}`}>
                {(banach.saturation * 100).toFixed(1)}%
              </span>
            </div>
            <div className="flex justify-between">
              <span className="text-emerald-300/70">Esferas:</span>
              <span className="text-purple-400">{banach.spheres?.length || 0} ({banach.divisions} div)</span>
            </div>
            <div className="flex justify-between">
              <span className="text-emerald-300/70">Capacidad:</span>
              <span className="text-green-400">{banach.total_capacity}x</span>
            </div>
          </div>
        </div>

        <div className={`border rounded p-2 ${shadow.sovereignty_active ? 'bg-gray-800/50 border-gray-400' : 'bg-gray-900/20 border-gray-700/30'}`}>
          <div className="text-gray-300 text-[10px] font-bold mb-1 flex items-center gap-1">
            <Ghost size={10} /> SHADOW CHANNEL
            {shadow.sovereignty_active && <span className="text-gray-400 ml-1">NULL</span>}
          </div>
          <div className="text-[9px] space-y-0.5">
            <div className="flex justify-between">
              <span className="text-gray-400">Procesos Ocultos:</span>
              <span className={shadow.shadow_count > 0 ? 'text-gray-200 font-bold' : 'text-gray-500'}>
                {shadow.shadow_count}
              </span>
            </div>
            <div className="flex justify-between">
              <span className="text-gray-400">Eventos Fuga:</span>
              <span className="text-purple-400">{shadow.total_fuga_events}</span>
            </div>
            <div className="flex justify-between">
              <span className="text-gray-400">Soberanía:</span>
              <span className={shadow.sovereignty_active ? 'text-white font-bold' : 'text-gray-600'}>
                {shadow.sovereignty_active ? 'TOTAL' : 'INACTIVA'}
              </span>
            </div>
          </div>
        </div>
      </div>

      {banach.resonance_field && banach.resonance_field.some((v: number) => v > 0) && (
        <div className="bg-black/50 rounded p-2">
          <div className="text-[9px] text-emerald-400 mb-1">CAMPO DE RESONANCIA</div>
          <div className="flex gap-0.5 h-6">
            {banach.resonance_field.map((val: number, i: number) => (
              <div 
                key={i}
                className="flex-1 bg-emerald-500/50 rounded-sm"
                style={{ 
                  height: `${Math.max(10, val * 100)}%`,
                  opacity: 0.3 + val * 0.7
                }}
              />
            ))}
          </div>
        </div>
      )}
    </div>
  );
}

export default SysSystem;
