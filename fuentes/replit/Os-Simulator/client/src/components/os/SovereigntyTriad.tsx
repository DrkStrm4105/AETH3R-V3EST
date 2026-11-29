import { useState, useEffect, useMemo } from 'react';
import { useQuery } from '@tanstack/react-query';
import { 
  Shield, Diamond, Binary, Globe, Cpu, Clock, 
  Activity, Zap, Lock, AlertTriangle, Eye
} from 'lucide-react';
import type { TimeCrystalState, CrystalEvent } from '@/hooks/useSocket';

interface SovereigntyTriadProps {
  timeCrystal?: TimeCrystalState | null;
  lastCrystalEvent?: CrystalEvent | null;
  heartbeatTick?: number;
}

type TriadView = 'SOV' | 'CRYS' | 'BNX' | 'PAT';

const VIEW_STYLES: Record<TriadView, { active: string; inactive: string }> = {
  SOV: {
    active: 'bg-emerald-900/40 text-emerald-300 border-b-2 border-emerald-400',
    inactive: 'text-gray-500 hover:text-emerald-300 hover:bg-emerald-800/30',
  },
  CRYS: {
    active: 'bg-violet-900/40 text-violet-300 border-b-2 border-violet-400',
    inactive: 'text-gray-500 hover:text-violet-300 hover:bg-violet-800/30',
  },
  BNX: {
    active: 'bg-amber-900/40 text-amber-300 border-b-2 border-amber-400',
    inactive: 'text-gray-500 hover:text-amber-300 hover:bg-amber-800/30',
  },
  PAT: {
    active: 'bg-cyan-900/40 text-cyan-300 border-b-2 border-cyan-400',
    inactive: 'text-gray-500 hover:text-cyan-300 hover:bg-cyan-800/30',
  },
};

const VIEWS: { id: TriadView; label: string; icon: React.ReactNode }[] = [
  { id: 'SOV', label: 'DATAKAI', icon: <Shield size={12} /> },
  { id: 'CRYS', label: 'CRYSTAL', icon: <Diamond size={12} /> },
  { id: 'BNX', label: 'BNX', icon: <Binary size={12} /> },
  { id: 'PAT', label: 'OFFICES', icon: <Globe size={12} /> },
];

export function SovereigntyTriad({ timeCrystal, lastCrystalEvent, heartbeatTick }: SovereigntyTriadProps) {
  const [view, setView] = useState<TriadView>('SOV');
  const [crystalEvents, setCrystalEvents] = useState<CrystalEvent[]>([]);

  const { data: triadData } = useQuery({
    queryKey: ['/api/sovereignty/triad'],
    refetchInterval: 5000,
  });

  const { data: officesData } = useQuery({
    queryKey: ['/api/omega/offices'],
    refetchInterval: 15000,
  });

  useEffect(() => {
    if (lastCrystalEvent) {
      setCrystalEvents(prev => [lastCrystalEvent, ...prev].slice(0, 20));
    }
  }, [lastCrystalEvent]);

  const triad = triadData as any;

  return (
    <div data-testid="sovereignty-triad-panel" className="h-full flex flex-col bg-black/95 text-green-300 font-mono text-xs overflow-hidden">
      <div className="flex border-b border-green-900/50 bg-black/60">
        {VIEWS.map(v => (
          <button
            key={v.id}
            data-testid={`tab-${v.id.toLowerCase()}`}
            onClick={() => setView(v.id)}
            className={`flex-1 py-1.5 px-2 flex items-center justify-center gap-1 transition-all text-[10px] font-bold tracking-wider ${
              view === v.id ? VIEW_STYLES[v.id].active : VIEW_STYLES[v.id].inactive
            }`}
          >
            {v.icon} {v.label}
          </button>
        ))}
      </div>

      <div className="flex-1 overflow-y-auto p-2 space-y-2">
        {view === 'SOV' && <DatakaiView data={triad?.datakai} />}
        {view === 'CRYS' && (
          <CrystalView 
            crystal={timeCrystal} 
            events={crystalEvents} 
            staticData={triad?.timeCrystal}
            heartbeatTick={heartbeatTick}
          />
        )}
        {view === 'BNX' && <BnxView data={triad?.bnx} />}
        {view === 'PAT' && <OfficesView data={officesData as any} triadOffices={triad?.offices} />}
      </div>

      <div className="border-t border-green-900/50 px-2 py-1 flex justify-between text-[9px] text-green-700">
        <span data-testid="triad-tick">NX0:{heartbeatTick || 0}</span>
        <span>
          {triad?.offices && `${triad.offices.count} OFFICES`}
          {' | '}
          {triad?.offices && `${triad.offices.total_patents} PAT`}
        </span>
        <span className="text-emerald-500">SOV v3.0</span>
      </div>
    </div>
  );
}

function DatakaiView({ data }: { data: any }) {
  if (!data) return <div className="text-gray-600 text-center py-4">Cargando DATAKAI...</div>;

  const modeColors: Record<string, string> = {
    auto: 'text-emerald-400',
    mirror: 'text-amber-400',
    stealth: 'text-red-400',
  };

  return (
    <div className="space-y-2">
      <div className="border border-emerald-800/50 rounded p-2 bg-emerald-950/20">
        <div className="flex items-center justify-between mb-1">
          <span className="text-emerald-400 font-bold flex items-center gap-1">
            <Shield size={14} /> DATAKAI - Soberanía Informacional
          </span>
          <span data-testid="datakai-mode" className={`text-[10px] font-bold px-1.5 py-0.5 rounded ${modeColors[data.modo_actual] || 'text-gray-400'} bg-black/40`}>
            {(data.modo_actual || 'AUTO').toUpperCase()}
          </span>
        </div>
        <div className="grid grid-cols-2 gap-1 text-[10px]">
          <Stat label="Procesadas" value={data.total_procesadas || 0} color="emerald" />
          <Stat label="Bloqueadas" value={data.bloqueadas || 0} color="red" />
          <Stat label="Contratos" value={data.contratos_activos || 0} color="cyan" />
          <Stat label="Bloch Esferas" value={data.esferas_bloch || 0} color="violet" />
        </div>
      </div>

      <div className="border border-emerald-800/30 rounded p-2 bg-black/30">
        <div className="text-[10px] text-emerald-600 mb-1 font-bold">PIPELINE ACTIVO</div>
        <div className="flex gap-0.5 text-[9px]">
          {['FILTRO', 'EVAL', 'TRANSFORM', 'SELLO', 'CONTRATO'].map((step, i) => (
            <div key={step} className="flex-1 text-center py-0.5 bg-emerald-900/20 border border-emerald-800/30 rounded text-emerald-500">
              {step}
              {i < 4 && <span className="text-emerald-700 ml-0.5">→</span>}
            </div>
          ))}
        </div>
      </div>

      <div className="border border-emerald-800/30 rounded p-2 bg-black/30">
        <div className="text-[10px] text-emerald-600 mb-1 font-bold">MODOS OPERATIVOS</div>
        <div className="space-y-0.5 text-[10px]">
          <ModeRow label="AUTO" desc="Sistema decide" active={data.modo_actual === 'auto'} color="emerald" />
          <ModeRow label="MIRROR" desc="Aprobación usuario" active={data.modo_actual === 'mirror'} color="amber" />
          <ModeRow label="STEALTH" desc="Datos sintéticos" active={data.modo_actual === 'stealth'} color="red" />
        </div>
      </div>
    </div>
  );
}

function CrystalView({ crystal, events, staticData, heartbeatTick }: { crystal?: TimeCrystalState | null; events: CrystalEvent[]; staticData: any; heartbeatTick?: number }) {
  const data = crystal || staticData;
  if (!data) return <div className="text-gray-600 text-center py-4">Cargando Time Crystal...</div>;

  const phases = data.phases || data.phases;
  const phaseNames = ['MIND', 'EARTH', 'SPIRIT', 'MASTER'];
  const phaseColors = ['text-violet-400', 'text-emerald-400', 'text-cyan-400', 'text-amber-400'];
  const phaseMeanings = ['Consciencia/3', 'Integridad/5', 'Espíritu/7', 'Evolución/11'];

  return (
    <div className="space-y-2">
      <div className="border border-violet-800/50 rounded p-2 bg-violet-950/20">
        <div className="flex items-center justify-between mb-1">
          <span className="text-violet-400 font-bold flex items-center gap-1">
            <Diamond size={14} /> TIME CRYSTAL 5:7:3:11
          </span>
          <span data-testid="crystal-tick" className="text-[10px] text-violet-500">
            TICK:{data.tick || 0}
          </span>
        </div>

        <div className="space-y-1">
          {phaseNames.map((name, i) => {
            const phase = phases?.[name] || 0;
            return (
              <div key={name} className="flex items-center gap-1">
                <span className={`w-14 text-[9px] ${phaseColors[i]}`}>{name}</span>
                <div className="flex-1 h-2 bg-black/50 rounded overflow-hidden">
                  <div
                    className={`h-full transition-all duration-500 ${
                      i === 0 ? 'bg-violet-500' : i === 1 ? 'bg-emerald-500' : i === 2 ? 'bg-cyan-500' : 'bg-amber-500'
                    }`}
                    style={{ width: `${(phase * 100)}%` }}
                  />
                </div>
                <span className="w-10 text-right text-[9px] text-gray-500">{(phase * 100).toFixed(0)}%</span>
              </div>
            );
          })}
        </div>
      </div>

      <div className="grid grid-cols-2 gap-1">
        <div className="border border-violet-800/30 rounded p-1.5 bg-black/30 text-center">
          <div className="text-[9px] text-violet-600">FREQ ARMÓNICA</div>
          <div data-testid="crystal-freq" className="text-sm text-violet-300 font-bold">
            {(data.harmonicHz || data.harmonic_hz || 432).toFixed(1)} Hz
          </div>
        </div>
        <div className="border border-violet-800/30 rounded p-1.5 bg-black/30 text-center">
          <div className="text-[9px] text-violet-600">FASE COMPUESTA</div>
          <div className="text-sm text-violet-300 font-bold">
            {((data.compositePhase || data.composite_phase || 0) * 100).toFixed(1)}%
          </div>
        </div>
      </div>

      <div className="border border-violet-800/30 rounded p-2 bg-black/30">
        <div className="text-[10px] text-violet-600 mb-1 font-bold">CONVERGENCIAS</div>
        <div className="flex gap-2 text-[10px]">
          <div>
            <span className="text-gray-500">MAJOR (3∩5∩7): </span>
            <span data-testid="crystal-major" className="text-violet-300 font-bold">
              {data.ticksToMajor || data.ticks_to_major || '?'} ticks
            </span>
          </div>
          <div>
            <span className="text-gray-500">GRAND (3∩5∩7∩11): </span>
            <span data-testid="crystal-grand" className="text-amber-300 font-bold">
              {data.ticksToGrand || data.ticks_to_grand || '?'} ticks
            </span>
          </div>
        </div>
      </div>

      {crystal?.event && (
        <div className="border border-amber-600/50 rounded p-2 bg-amber-950/20 animate-pulse">
          <div className="text-[10px] text-amber-400 font-bold flex items-center gap-1">
            <Zap size={12} /> {crystal.event.level}
          </div>
          <div className="text-[10px] text-amber-300 mt-0.5">{crystal.event.message}</div>
        </div>
      )}

      {events.length > 0 && (
        <div className="border border-violet-800/30 rounded p-2 bg-black/30">
          <div className="text-[10px] text-violet-600 mb-1 font-bold">EVENTOS RECIENTES</div>
          <div className="space-y-0.5 max-h-24 overflow-y-auto">
            {events.slice(0, 8).map((e, i) => (
              <div key={i} className="text-[9px] flex items-center gap-1">
                <span className={`font-bold ${
                  e.level === 'GRAND' ? 'text-amber-400' : e.level === 'CRYSTALLINE' ? 'text-violet-400' : 
                  e.level === 'MAJOR' ? 'text-cyan-400' : 'text-gray-500'
                }`}>
                  [{e.level}]
                </span>
                <span className="text-gray-400 truncate">{e.message}</span>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}

function BnxView({ data }: { data: any }) {
  if (!data) return <div className="text-gray-600 text-center py-4">Cargando BNX Logic...</div>;

  const dist = data.distribution || {};
  const total = (dist.order || 0) + (dist.vector || 0) + (dist.chaos || 0);
  const orderPct = total > 0 ? ((dist.order / total) * 100).toFixed(1) : '0';
  const vectorPct = total > 0 ? ((dist.vector / total) * 100).toFixed(1) : '0';
  const chaosPct = total > 0 ? ((dist.chaos / total) * 100).toFixed(1) : '0';

  return (
    <div className="space-y-2">
      <div className="border border-amber-800/50 rounded p-2 bg-amber-950/20">
        <div className="flex items-center justify-between mb-1">
          <span className="text-amber-400 font-bold flex items-center gap-1">
            <Binary size={14} /> BNX Logic — Base {data.base || 3}
          </span>
          <span className={`text-[10px] font-bold px-1.5 py-0.5 rounded ${
            data.stasis ? 'text-red-400 bg-red-950/40' : 'text-emerald-400 bg-emerald-950/40'
          }`}>
            {data.stasis ? 'STASIS' : 'ACTIVE'}
          </span>
        </div>

        <div className="grid grid-cols-3 gap-1 text-[10px]">
          <Stat label="Coherencia" value={data.coherence || 0} color="amber" />
          <Stat label="Fear Signal" value={(data.fear || 0).toFixed(3)} color="red" />
          <Stat label="Shadow" value={data.shadow_size || 0} color="purple" />
        </div>
      </div>

      <div className="border border-amber-800/30 rounded p-2 bg-black/30">
        <div className="text-[10px] text-amber-600 mb-1 font-bold">DISTRIBUCIÓN TERNARIA</div>
        <div className="space-y-1">
          <TernaryBar label="+1 ORDEN" value={Number(orderPct)} color="bg-cyan-500" count={dist.order || 0} />
          <TernaryBar label=" 0 VECTOR" value={Number(vectorPct)} color="bg-amber-500" count={dist.vector || 0} />
          <TernaryBar label="-1 CAOS" value={Number(chaosPct)} color="bg-purple-500" count={dist.chaos || 0} />
        </div>
      </div>

      <div className="border border-amber-800/30 rounded p-2 bg-black/30">
        <div className="text-[10px] text-amber-600 mb-1 font-bold">OPERACIONES TERNARIAS</div>
        <div className="grid grid-cols-4 gap-1 text-[9px] text-center">
          {['add', 'mul', 'xor', 'annihilate'].map(op => (
            <div key={op} className="py-1 px-0.5 bg-amber-900/20 border border-amber-800/30 rounded text-amber-500 uppercase">
              {op}
            </div>
          ))}
        </div>
        <div className="mt-1 text-[9px] text-gray-600">
          Transducción: Binario → Ternario con Canal Fantasma
        </div>
      </div>

      <div className="border border-amber-800/30 rounded p-2 bg-black/30">
        <div className="text-[10px] text-amber-600 mb-1 font-bold">CAPAS ONTOLÓGICAS</div>
        <div className="flex gap-0.5">
          {['L0', 'L1', 'L2', 'L3', 'L4', 'L5', 'L6', 'L7'].map(layer => (
            <div key={layer} className="flex-1 text-center py-0.5 text-[8px] bg-amber-900/15 border border-amber-800/20 rounded text-amber-600">
              {layer}
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}

function OfficesView({ data, triadOffices }: { data: any; triadOffices: any }) {
  const offices = data?.offices || {};
  const coverage = data?.patent_coverage || {};

  const officeFlags: Record<string, string> = {
    WIPO: '🌐', USPTO: '🇺🇸', EUIPO: '🇪🇺', EPO: '🇪🇺', IPI: '🇨🇭',
  };

  return (
    <div className="space-y-2">
      <div className="border border-cyan-800/50 rounded p-2 bg-cyan-950/20">
        <div className="flex items-center justify-between mb-1">
          <span className="text-cyan-400 font-bold flex items-center gap-1">
            <Globe size={14} /> OFICINAS DE PATENTES
          </span>
          <span data-testid="office-count" className="text-[10px] text-cyan-500">
            {data?.office_count || triadOffices?.count || 5} ACTIVAS
          </span>
        </div>
        <div className="grid grid-cols-2 gap-1 text-[10px]">
          <Stat label="Total Patentes" value={triadOffices?.total_patents || 23} color="cyan" />
          <Stat label="Total Filings" value={data?.total_filings || triadOffices?.total_filings || 0} color="emerald" />
        </div>
      </div>

      <div className="space-y-1">
        {Object.entries(offices).map(([name, info]: [string, any]) => (
          <div key={name} className="border border-cyan-800/30 rounded p-2 bg-black/30">
            <div className="flex items-center justify-between mb-1">
              <span className="text-cyan-300 font-bold flex items-center gap-1">
                <span>{officeFlags[name] || '📋'}</span> {name}
              </span>
              <span className="text-[9px] text-gray-500">{info.jurisdiction}</span>
            </div>
            <div className="grid grid-cols-3 gap-1 text-[9px]">
              <div>
                <span className="text-gray-500">Filing: </span>
                <span className="text-emerald-400">${info.filing_fee?.toLocaleString()}</span>
              </div>
              <div>
                <span className="text-gray-500">Days: </span>
                <span className="text-amber-400">{info.processing_days}d</span>
              </div>
              <div>
                <span className="text-gray-500">Patents: </span>
                <span className="text-cyan-400">{coverage[name]?.length || 0}</span>
              </div>
            </div>
            <div className="text-[8px] text-gray-600 mt-0.5">
              Treaty: {info.treaty}
            </div>
            {coverage[name] && (
              <div className="flex flex-wrap gap-0.5 mt-1">
                {coverage[name].slice(0, 6).map((pid: string) => (
                  <span key={pid} className="text-[7px] px-1 py-0.5 bg-cyan-900/30 border border-cyan-800/20 rounded text-cyan-500">
                    {pid}
                  </span>
                ))}
                {coverage[name].length > 6 && (
                  <span className="text-[7px] text-gray-500">+{coverage[name].length - 6}</span>
                )}
              </div>
            )}
          </div>
        ))}
      </div>
    </div>
  );
}

function Stat({ label, value, color }: { label: string; value: number | string; color: string }) {
  return (
    <div className={`text-center py-0.5 px-1 bg-${color}-900/15 rounded border border-${color}-800/20`}>
      <div className={`text-[9px] text-${color}-600`}>{label}</div>
      <div className={`text-sm font-bold text-${color}-300`}>{value}</div>
    </div>
  );
}

function ModeRow({ label, desc, active, color }: { label: string; desc: string; active: boolean; color: string }) {
  return (
    <div className={`flex items-center gap-2 py-0.5 px-1 rounded ${active ? `bg-${color}-900/30 border border-${color}-700/50` : 'opacity-40'}`}>
      <div className={`w-1.5 h-1.5 rounded-full ${active ? `bg-${color}-400` : 'bg-gray-700'}`} />
      <span className={`font-bold ${active ? `text-${color}-300` : 'text-gray-600'}`}>{label}</span>
      <span className="text-gray-600 text-[9px]">{desc}</span>
    </div>
  );
}

function TernaryBar({ label, value, color, count }: { label: string; value: number; color: string; count: number }) {
  return (
    <div className="flex items-center gap-1">
      <span className="w-16 text-[9px] text-gray-400">{label}</span>
      <div className="flex-1 h-2 bg-black/50 rounded overflow-hidden">
        <div className={`h-full transition-all duration-500 ${color}`} style={{ width: `${value}%` }} />
      </div>
      <span className="w-14 text-right text-[9px] text-gray-500">{count} ({value}%)</span>
    </div>
  );
}
