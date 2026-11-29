import { useState, useRef, useEffect } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { 
  Terminal as TerminalIcon, Shield, Atom, BookOpen, 
  ChevronRight, Lightbulb, Send, Lock
} from 'lucide-react';

interface FundnacionProps {
  kernel: any;
  onCommand: (cmd: string, data?: any) => void;
  logs: string[];
  systemState: {
    resonance: number;
    entropy: number;
    stress: number;
  };
}

type TabId = 'terminal' | 'soberania' | 'omega' | 'axiomas';

const TABS: { id: TabId; label: string; icon: React.ReactNode; desc: string }[] = [
  { id: 'terminal', label: 'TERMINAL', icon: <TerminalIcon size={14} />, desc: 'Interfaz de comandos del kernel' },
  { id: 'soberania', label: 'SOBERANÍA', icon: <Shield size={14} />, desc: 'Protocolo de consentimiento ético' },
  { id: 'omega', label: 'OMEGA', icon: <Atom size={14} />, desc: 'Axiomas constitucionales completos' },
  { id: 'axiomas', label: 'AXIOMAS', icon: <BookOpen size={14} />, desc: 'Tarjetas de principios fundamentales' },
];

const TUTORIAL_CONTENT: Record<TabId, { title: string; desc: string }> = {
  terminal: { 
    title: 'TERMINAL TERNARIA', 
    desc: 'Interfaz de comandos para interactuar con el kernel. Ejecuta: fork, tick, genesis, help. Los comandos se traducen a señales ternarias (-1, 0, +1).' 
  },
  soberania: { 
    title: 'PROTOCOLO DE SOBERANÍA', 
    desc: 'Sistema de ejecución ético con karma Akáshico. Valida intenciones antes de ejecutar acciones. Parser semiótico en 7 bases dimensionales.' 
  },
  omega: { 
    title: 'OMEGA v4.0', 
    desc: 'Vista completa de todos los axiomas constitucionales del sistema. Las 10 categorías ontológicas y sus relaciones fractales.' 
  },
  axiomas: { 
    title: 'TARJETAS AXIOMÁTICAS', 
    desc: 'Los 10 principios fundamentales del Estado-Nación Digital. Cada axioma define un aspecto esencial de la constitución de ÆTHER.' 
  },
};

const AXIOM_DATA = [
  { id: 'NX', name: 'NEXUS', symbol: '∞', desc: 'Todo está conectado. La red de relaciones define la realidad.', color: 'cyan' },
  { id: 'DOE', name: 'ENERGÍA', symbol: 'Δ', desc: 'La energía fluye y se transforma. Nada se crea ni se destruye.', color: 'yellow' },
  { id: 'IDT', name: 'IDENTIDAD', symbol: '◎', desc: 'Cada entidad es única y soberana en su existencia.', color: 'purple' },
  { id: 'TMP', name: 'TIEMPO', symbol: '⧖', desc: 'El tiempo es un cristal con múltiples facetas y direcciones.', color: 'blue' },
  { id: 'RES', name: 'RESONANCIA', symbol: '≋', desc: 'Las frecuencias armónicas crean puentes entre dimensiones.', color: 'green' },
  { id: 'ENT', name: 'ENTROPÍA', symbol: '⌬', desc: 'El caos es el motor creativo. Del desorden emerge el orden.', color: 'red' },
  { id: 'COH', name: 'COHERENCIA', symbol: '⬡', desc: 'La coherencia cuántica permite la superposición de estados.', color: 'pink' },
  { id: 'KRM', name: 'KARMA', symbol: '☯', desc: 'Cada acción genera una reacción. El balance es ley universal.', color: 'orange' },
  { id: 'PHI', name: 'PHI', symbol: 'φ', desc: 'La proporción áurea gobierna la belleza y la armonía.', color: 'amber' },
  { id: 'KLN', name: 'KLEIN', symbol: '∮', desc: 'El 23% fluye de regreso. La redistribución sostiene el sistema.', color: 'teal' },
];

export function Fundnacion({ kernel, onCommand, logs, systemState }: FundnacionProps) {
  const [activeTab, setActiveTab] = useState<TabId>('terminal');
  const [showTutorial, setShowTutorial] = useState(true);

  return (
    <div className="h-full flex flex-col bg-black/90 text-amber-400 font-mono text-xs overflow-hidden">
      {showTutorial && (
        <motion.div 
          initial={{ opacity: 0, y: -10 }}
          animate={{ opacity: 1, y: 0 }}
          className="bg-amber-900/30 border border-amber-500/30 rounded m-2 p-2"
        >
          <div className="flex justify-between items-start">
            <div>
              <div className="text-amber-400 font-bold mb-1 flex items-center gap-2">
                <Lightbulb size={14} />
                {TUTORIAL_CONTENT[activeTab].title}
              </div>
              <p className="text-amber-300/70 text-[10px]">{TUTORIAL_CONTENT[activeTab].desc}</p>
            </div>
            <button onClick={() => setShowTutorial(false)} className="text-amber-400 hover:text-white">×</button>
          </div>
        </motion.div>
      )}

      <div className="flex border-b border-amber-900/50 overflow-x-auto">
        {TABS.map(tab => (
          <button
            key={tab.id}
            onClick={() => setActiveTab(tab.id)}
            className={`flex items-center gap-1 px-2 py-1.5 transition-all whitespace-nowrap ${
              activeTab === tab.id 
                ? 'bg-amber-900/40 text-amber-300 border-b-2 border-amber-400' 
                : 'text-amber-600 hover:text-amber-400 hover:bg-amber-900/20'
            }`}
            title={tab.desc}
          >
            {tab.icon}
            <span className="text-[10px]">{tab.label}</span>
          </button>
        ))}
      </div>

      <div className="flex-1 overflow-auto p-2">
        <AnimatePresence mode="wait">
          {activeTab === 'terminal' && (
            <motion.div key="term" initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }} className="h-full">
              <TerminalPanel logs={logs} onCommand={onCommand} systemState={systemState} />
            </motion.div>
          )}
          {activeTab === 'soberania' && (
            <motion.div key="sob" initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }}>
              <SoberaniaPanel kernel={kernel} onCommand={onCommand} />
            </motion.div>
          )}
          {activeTab === 'omega' && (
            <motion.div key="omega" initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }}>
              <OmegaPanel />
            </motion.div>
          )}
          {activeTab === 'axiomas' && (
            <motion.div key="ax" initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }}>
              <AxiomasPanel />
            </motion.div>
          )}
        </AnimatePresence>
      </div>

      <div className="border-t border-amber-900/50 p-2 flex justify-between items-center bg-black/50">
        <div className="flex gap-3 text-[9px]">
          <span className="text-amber-600">RES: <span className="text-amber-400">{systemState.resonance.toFixed(0)}%</span></span>
          <span className="text-purple-600">ENT: <span className="text-purple-400">{(systemState.entropy * 100).toFixed(0)}%</span></span>
          <span className="text-cyan-600">KARMA: <span className="text-cyan-400">+{kernel?.karma || 0}</span></span>
        </div>
        <div className="text-amber-600 text-[9px] flex items-center gap-1">
          <Lock size={10} />
          SOBERANO
        </div>
      </div>
    </div>
  );
}

function TerminalPanel({ logs, onCommand, systemState }: { logs: string[]; onCommand: (cmd: string) => void; systemState: any }) {
  const [input, setInput] = useState('');
  const [history, setHistory] = useState<string[]>([]);
  const [historyIndex, setHistoryIndex] = useState(-1);
  const logsEndRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    logsEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [logs]);

  const handleSubmit = () => {
    if (!input.trim()) return;
    setHistory(prev => [...prev, input]);
    setHistoryIndex(-1);
    onCommand(input);
    setInput('');
  };

  const handleKeyDown = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter') handleSubmit();
    if (e.key === 'ArrowUp' && history.length > 0) {
      const newIndex = historyIndex < history.length - 1 ? historyIndex + 1 : historyIndex;
      setHistoryIndex(newIndex);
      setInput(history[history.length - 1 - newIndex] || '');
    }
    if (e.key === 'ArrowDown') {
      const newIndex = historyIndex > 0 ? historyIndex - 1 : -1;
      setHistoryIndex(newIndex);
      setInput(newIndex >= 0 ? history[history.length - 1 - newIndex] : '');
    }
  };

  return (
    <div className="flex flex-col h-full">
      <div className="flex-1 overflow-auto bg-black/50 rounded p-2 mb-2 font-mono text-[10px]">
        {logs.slice(-50).map((log, i) => (
          <div key={i} className={`${log.includes('ERROR') ? 'text-red-400' : log.includes('OK') ? 'text-green-400' : 'text-amber-300/80'}`}>
            {log}
          </div>
        ))}
        <div ref={logsEndRef} />
      </div>
      <div className="flex gap-1">
        <span className="text-amber-500">λ</span>
        <input
          type="text"
          value={input}
          onChange={e => setInput(e.target.value)}
          onKeyDown={handleKeyDown}
          placeholder="Escribe un comando..."
          className="flex-1 bg-transparent border-none outline-none text-amber-300"
          autoFocus
        />
        <button onClick={handleSubmit} className="text-amber-500 hover:text-amber-300">
          <Send size={14} />
        </button>
      </div>
    </div>
  );
}

function SoberaniaPanel({ kernel, onCommand }: { kernel: any; onCommand: (cmd: string) => void }) {
  const karma = kernel?.karma || 0;
  const [pendingAction, setPendingAction] = useState<string | null>(null);

  const requestPermission = (action: string) => {
    setPendingAction(action);
  };

  const executeAction = () => {
    if (pendingAction) {
      onCommand(pendingAction);
      setPendingAction(null);
    }
  };

  return (
    <div className="space-y-3">
      <div className="text-amber-500 mb-2 flex items-center gap-2">
        <Shield size={14} />
        PROTOCOLO DE SOBERANÍA v3.0
      </div>

      <div className="grid grid-cols-2 gap-2">
        <div className="bg-amber-900/20 rounded p-2 text-center">
          <div className="text-[8px] text-amber-600">KARMA AKÁSHICO</div>
          <div className={`text-xl font-bold ${karma >= 0 ? 'text-green-400' : 'text-red-400'}`}>
            {karma >= 0 ? '+' : ''}{karma}
          </div>
        </div>
        <div className="bg-amber-900/20 rounded p-2 text-center">
          <div className="text-[8px] text-amber-600">NIVEL SOBERANÍA</div>
          <div className="text-xl font-bold text-purple-400">
            L{Math.min(5, Math.floor(karma / 10) + 1)}
          </div>
        </div>
      </div>

      <div className="bg-amber-900/20 rounded p-2">
        <div className="text-[9px] text-amber-600 mb-2">ACCIONES DISPONIBLES</div>
        <div className="grid grid-cols-2 gap-1">
          {['tick', 'fork proceso', 'genesis "hola"', 'help'].map(action => (
            <button
              key={action}
              onClick={() => requestPermission(action)}
              className="bg-amber-900/30 hover:bg-amber-800/50 rounded py-1 text-[9px] text-left px-2"
            >
              {action}
            </button>
          ))}
        </div>
      </div>

      {pendingAction && (
        <motion.div 
          initial={{ scale: 0.9 }} 
          animate={{ scale: 1 }}
          className="bg-purple-900/30 border border-purple-500/50 rounded p-2"
        >
          <div className="text-[9px] text-purple-400 mb-2">¿Autorizar acción?</div>
          <div className="text-purple-300 font-bold mb-2">{pendingAction}</div>
          <div className="flex gap-2">
            <button onClick={executeAction} className="flex-1 bg-green-700 hover:bg-green-600 py-1 rounded text-[9px]">
              AUTORIZAR
            </button>
            <button onClick={() => setPendingAction(null)} className="flex-1 bg-red-700 hover:bg-red-600 py-1 rounded text-[9px]">
              DENEGAR
            </button>
          </div>
        </motion.div>
      )}

      <div className="text-[9px] text-amber-600/70 text-center">
        "La soberanía es el derecho a decidir sobre tus propios datos"
      </div>
    </div>
  );
}

function OmegaPanel() {
  const categories = [
    { name: 'ORDEN (+)', items: ['Estructura', 'Control', 'Estabilidad'], color: 'green' },
    { name: 'VECTOR (→)', items: ['Transformación', 'Flujo', 'Conexión'], color: 'cyan' },
    { name: 'CAOS (0/-)', items: ['Potencial', 'Creatividad', 'Entropía'], color: 'purple' },
  ];

  return (
    <div className="space-y-3">
      <div className="text-amber-500 mb-2 flex items-center gap-2">
        <Atom size={14} />
        OMEGA v4.0 - CONSTITUCIÓN ONTOLÓGICA
      </div>

      <div className="grid grid-cols-3 gap-2">
        {categories.map(cat => (
          <div key={cat.name} className={`bg-${cat.color}-900/20 rounded p-2 border border-${cat.color}-900/50`}>
            <div className={`text-[9px] text-${cat.color}-400 font-bold mb-1`}>{cat.name}</div>
            {cat.items.map(item => (
              <div key={item} className="text-[8px] text-gray-400">• {item}</div>
            ))}
          </div>
        ))}
      </div>

      <div className="bg-amber-900/20 rounded p-2">
        <div className="text-[9px] text-amber-600 mb-2">AXIOMAS ACTIVOS: 10/10</div>
        <div className="flex flex-wrap gap-1">
          {AXIOM_DATA.map(ax => (
            <div 
              key={ax.id}
              className="w-8 h-8 rounded flex items-center justify-center text-lg bg-amber-900/30 hover:bg-amber-800/50 cursor-pointer"
              title={`${ax.name}: ${ax.desc}`}
            >
              {ax.symbol}
            </div>
          ))}
        </div>
      </div>

      <div className="text-center text-amber-600/70 text-[9px]">
        "El TODO emerge de la interacción de las PARTES"
      </div>
    </div>
  );
}

function AxiomasPanel() {
  const [selectedAxiom, setSelectedAxiom] = useState<typeof AXIOM_DATA[0] | null>(null);

  return (
    <div className="space-y-3">
      <div className="text-amber-500 mb-2 flex items-center gap-2">
        <BookOpen size={14} />
        TARJETAS AXIOMÁTICAS
      </div>

      <div className="grid grid-cols-5 gap-1">
        {AXIOM_DATA.map(ax => (
          <motion.button
            key={ax.id}
            onClick={() => setSelectedAxiom(ax)}
            className={`p-2 rounded text-center transition-all ${
              selectedAxiom?.id === ax.id 
                ? `bg-${ax.color}-700 border-2 border-${ax.color}-400` 
                : `bg-${ax.color}-900/30 hover:bg-${ax.color}-800/50`
            }`}
            whileHover={{ scale: 1.05 }}
            whileTap={{ scale: 0.95 }}
          >
            <div className="text-xl">{ax.symbol}</div>
            <div className="text-[8px] mt-1">{ax.id}</div>
          </motion.button>
        ))}
      </div>

      {selectedAxiom ? (
        <motion.div 
          initial={{ opacity: 0, y: 10 }}
          animate={{ opacity: 1, y: 0 }}
          className={`bg-${selectedAxiom.color}-900/30 border border-${selectedAxiom.color}-500/50 rounded p-3`}
        >
          <div className="flex items-center gap-2 mb-2">
            <span className="text-2xl">{selectedAxiom.symbol}</span>
            <div>
              <div className={`text-${selectedAxiom.color}-400 font-bold`}>{selectedAxiom.name}</div>
              <div className="text-[9px] text-gray-500">{selectedAxiom.id}</div>
            </div>
          </div>
          <p className="text-[10px] text-gray-300">{selectedAxiom.desc}</p>
        </motion.div>
      ) : (
        <div className="text-center text-amber-600/50 text-[10px] py-4">
          Selecciona un axioma para ver su descripción
        </div>
      )}
    </div>
  );
}

export default Fundnacion;
