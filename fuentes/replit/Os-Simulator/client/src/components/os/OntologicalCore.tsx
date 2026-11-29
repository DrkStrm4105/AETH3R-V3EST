import { useState, useEffect, useCallback } from 'react';
import { motion, AnimatePresence } from 'framer-motion';

interface DispatcherStatus {
  active_packets: number;
  total_events: number;
  gatekeeper_experiences: number;
  axiom_history_count: number;
  recent_events: Array<{
    packet_id: string;
    from_phase: string;
    to_phase: string;
    polarity: number;
    timestamp: string;
  }>;
}

interface SeedAgentStatus {
  phase: string;
  nodes_count: number;
  observations_count: number;
  map_summary: Record<string, { category: string; connections: number }>;
}

interface CoreStatus {
  dispatcher: DispatcherStatus;
  seed_agent: SeedAgentStatus;
}

interface OntologicalNode {
  id: string;
  polarity: number;
  phase: string;
  layer: number;
  axioms: Record<string, unknown>;
  logic: Record<string, unknown>;
  state: Record<string, unknown>;
  interface: Record<string, unknown>;
  manifestation: Record<string, unknown>;
  metadata: Record<string, unknown>;
  signature: string;
}

interface CycleResult {
  packet: OntologicalNode;
  dispatcher_status: DispatcherStatus;
}

const PHASES = ['AXIOM', 'LOGIC', 'STATE', 'INTERFACE', 'MANIFEST', 'FEEDBACK'];
const PHASE_COLORS: Record<string, string> = {
  AXIOM: 'text-purple-400 border-purple-500',
  LOGIC: 'text-blue-400 border-blue-500',
  STATE: 'text-green-400 border-green-500',
  INTERFACE: 'text-amber-400 border-amber-500',
  MANIFEST: 'text-cyan-400 border-cyan-500',
  FEEDBACK: 'text-pink-400 border-pink-500'
};

export default function OntologicalCore() {
  const [status, setStatus] = useState<CoreStatus | null>(null);
  const [cycleResult, setCycleResult] = useState<CycleResult | null>(null);
  const [selectedPolarity, setSelectedPolarity] = useState<number>(0);
  const [intent, setIntent] = useState<string>('');
  const [isRunning, setIsRunning] = useState(false);
  const [activePhase, setActivePhase] = useState<string>('AXIOM');

  const fetchStatus = useCallback(async () => {
    try {
      const res = await fetch('/api/ontological-core/status');
      if (res.ok) {
        const data = await res.json();
        setStatus(data);
      }
    } catch (error) {
      console.error('[OntologicalCore] Error:', error);
    }
  }, []);

  const runFullCycle = useCallback(async () => {
    setIsRunning(true);
    setCycleResult(null);
    
    for (const phase of PHASES) {
      setActivePhase(phase);
      await new Promise(r => setTimeout(r, 300));
    }
    
    try {
      const res = await fetch('/api/ontological-core/full-cycle', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          polarity: selectedPolarity,
          intent: intent || 'USER_INITIATED_CYCLE',
          context: { source: 'frontend', timestamp: new Date().toISOString() }
        })
      });
      if (res.ok) {
        const data = await res.json();
        setCycleResult(data);
        fetchStatus();
      }
    } catch (error) {
      console.error('[OntologicalCore] Cycle error:', error);
    } finally {
      setIsRunning(false);
      setActivePhase('AXIOM');
    }
  }, [selectedPolarity, intent, fetchStatus]);

  useEffect(() => {
    fetchStatus();
    const interval = setInterval(fetchStatus, 5000);
    return () => clearInterval(interval);
  }, [fetchStatus]);

  const getPolaritySymbol = (p: number) => {
    return { [-1]: '◀ -1', [0]: '◆ 0', [1]: '▶ +1' }[p] || '?';
  };

  const getPolarityClass = (p: number) => {
    return {
      [-1]: 'bg-red-900/50 border-red-500 text-red-400',
      [0]: 'bg-gray-900/50 border-gray-500 text-gray-300',
      [1]: 'bg-green-900/50 border-green-500 text-green-400'
    }[p] || '';
  };

  return (
    <div className="p-4 bg-black/90 border border-cyan-500/30 rounded-lg font-mono" data-testid="ontological-core">
      <div className="flex items-center justify-between mb-4">
        <h2 className="text-cyan-400 text-lg">⚛️ NÚCLEO ONTOLÓGICO</h2>
        <div className="text-xs text-cyan-400/60">
          Triadic Dispatcher v7.2+
        </div>
      </div>

      <div className="mb-4 p-3 bg-gray-900/50 rounded border border-cyan-500/20">
        <div className="text-xs text-cyan-400/80 mb-2">CICLO ONTOLÓGICO</div>
        <div className="flex items-center justify-between gap-1">
          {PHASES.map((phase, i) => (
            <div key={phase} className="flex items-center">
              <motion.div
                className={`px-2 py-1 rounded text-[10px] border ${
                  activePhase === phase && isRunning
                    ? `${PHASE_COLORS[phase]} bg-opacity-30 animate-pulse`
                    : cycleResult?.packet.metadata.phases_visited?.includes(phase)
                    ? PHASE_COLORS[phase]
                    : 'border-gray-700 text-gray-600'
                }`}
                animate={activePhase === phase && isRunning ? { scale: [1, 1.1, 1] } : {}}
              >
                {phase}
              </motion.div>
              {i < PHASES.length - 1 && (
                <span className="text-gray-600 mx-1">→</span>
              )}
            </div>
          ))}
        </div>
      </div>

      <div className="grid grid-cols-2 gap-4 mb-4">
        <div className="space-y-2">
          <div className="text-xs text-cyan-400/80">POLARIDAD TRIÁDICA</div>
          <div className="flex gap-2">
            {[-1, 0, 1].map(p => (
              <button
                key={p}
                onClick={() => setSelectedPolarity(p)}
                className={`flex-1 px-2 py-2 rounded border text-sm transition-all ${
                  selectedPolarity === p
                    ? getPolarityClass(p)
                    : 'border-gray-700 text-gray-500 hover:border-gray-500'
                }`}
                data-testid={`polarity-${p}`}
              >
                {getPolaritySymbol(p)}
              </button>
            ))}
          </div>
          <div className="text-[10px] text-gray-500">
            {selectedPolarity === -1 && 'DIVERGENCIA: Exploración, ruptura, creatividad'}
            {selectedPolarity === 0 && 'EQUILIBRIO: Suspensión, coherencia, evaluación'}
            {selectedPolarity === 1 && 'CONVERGENCIA: Decisión, ejecución, manifestación'}
          </div>
        </div>

        <div className="space-y-2">
          <div className="text-xs text-cyan-400/80">INTENT</div>
          <input
            type="text"
            value={intent}
            onChange={(e) => setIntent(e.target.value)}
            placeholder="Intención del ciclo..."
            className="w-full px-3 py-2 bg-gray-900 border border-cyan-500/30 rounded text-cyan-400 text-sm"
            data-testid="input-intent"
          />
          <button
            onClick={runFullCycle}
            disabled={isRunning}
            className="w-full px-3 py-2 bg-cyan-900/50 border border-cyan-500/50 rounded text-cyan-400 text-sm hover:bg-cyan-800/50 disabled:opacity-50 transition-colors"
            data-testid="button-run-cycle"
          >
            {isRunning ? '🌀 Ejecutando ciclo...' : '⚡ EJECUTAR CICLO COMPLETO'}
          </button>
        </div>
      </div>

      {status && (
        <div className="grid grid-cols-4 gap-2 mb-4">
          <div className="p-2 bg-purple-900/20 rounded border border-purple-500/20 text-center">
            <div className="text-lg text-purple-400">{status.dispatcher.active_packets}</div>
            <div className="text-[10px] text-purple-400/60">Packets</div>
          </div>
          <div className="p-2 bg-blue-900/20 rounded border border-blue-500/20 text-center">
            <div className="text-lg text-blue-400">{status.dispatcher.total_events}</div>
            <div className="text-[10px] text-blue-400/60">Eventos</div>
          </div>
          <div className="p-2 bg-amber-900/20 rounded border border-amber-500/20 text-center">
            <div className="text-lg text-amber-400">{status.seed_agent.nodes_count}</div>
            <div className="text-[10px] text-amber-400/60">Nodos</div>
          </div>
          <div className="p-2 bg-green-900/20 rounded border border-green-500/20 text-center">
            <div className="text-lg text-green-400">{status.dispatcher.axiom_history_count}</div>
            <div className="text-[10px] text-green-400/60">Axiomas</div>
          </div>
        </div>
      )}

      <AnimatePresence>
        {cycleResult && (
          <motion.div
            initial={{ opacity: 0, height: 0 }}
            animate={{ opacity: 1, height: 'auto' }}
            exit={{ opacity: 0, height: 0 }}
            className="p-3 bg-cyan-900/20 border border-cyan-500/30 rounded"
            data-testid="cycle-result"
          >
            <div className="flex justify-between items-center mb-2">
              <span className="text-cyan-400 text-sm">Resultado del Ciclo</span>
              <button 
                onClick={() => setCycleResult(null)}
                className="text-cyan-400/50 hover:text-cyan-400"
              >✕</button>
            </div>
            <div className="grid grid-cols-2 gap-2 text-xs">
              <div>
                <span className="text-cyan-400/60">ID:</span>{' '}
                <span className="text-cyan-400">{cycleResult.packet.id}</span>
              </div>
              <div>
                <span className="text-cyan-400/60">Firma:</span>{' '}
                <span className="text-cyan-400">{cycleResult.packet.signature}</span>
              </div>
              <div>
                <span className="text-cyan-400/60">Fase Final:</span>{' '}
                <span className={PHASE_COLORS[cycleResult.packet.phase]}>{cycleResult.packet.phase}</span>
              </div>
              <div>
                <span className="text-cyan-400/60">Polaridad:</span>{' '}
                <span className={selectedPolarity === -1 ? 'text-red-400' : selectedPolarity === 1 ? 'text-green-400' : 'text-gray-400'}>
                  {getPolaritySymbol(cycleResult.packet.polarity)}
                </span>
              </div>
            </div>
            {cycleResult.packet.metadata.promoted_to_axiom && (
              <div className="mt-2 p-2 bg-purple-900/30 rounded text-purple-400 text-xs">
                ✨ Promovido a Axioma por el Gatekeeper Ontológico
              </div>
            )}
          </motion.div>
        )}
      </AnimatePresence>

      {status?.dispatcher.recent_events && status.dispatcher.recent_events.length > 0 && (
        <div className="mt-3">
          <div className="text-xs text-cyan-400/80 mb-1">EVENTOS RECIENTES</div>
          <div className="max-h-24 overflow-y-auto space-y-1 scrollbar-thin scrollbar-thumb-cyan-500/30">
            {status.dispatcher.recent_events.slice(-5).reverse().map((event, i) => (
              <div key={i} className="flex items-center gap-2 text-[10px] p-1 bg-gray-900/50 rounded">
                <span className={selectedPolarity === event.polarity ? getPolarityClass(event.polarity) : 'text-gray-500'}>
                  {getPolaritySymbol(event.polarity)}
                </span>
                <span className={PHASE_COLORS[event.from_phase]}>{event.from_phase}</span>
                <span className="text-gray-600">→</span>
                <span className={PHASE_COLORS[event.to_phase]}>{event.to_phase}</span>
                <span className="text-gray-600 ml-auto">{event.packet_id.slice(0, 6)}</span>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}
