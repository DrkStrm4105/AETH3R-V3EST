import { useState, useRef, useEffect } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { 
  Terminal as TerminalIcon, Shield, Atom, BookOpen, 
  Lightbulb, Send, Lock, Coins, CreditCard, TrendingUp,
  DollarSign, PieChart, Wallet, BarChart2
} from 'lucide-react';

interface BioInfoEtikoEconomicoProps {
  kernel: any;
  onCommand: (cmd: string, data?: any) => void;
  logs: string[];
  systemState: {
    resonance: number;
    entropy: number;
    stress: number;
  };
  aenergy: number;
  walletData: {
    balance: number;
    gears: any;
    tick: number;
    base: string;
  };
}

type TabId = 'terminal' | 'soberania' | 'omega' | 'axiomas' | 'banking' | 'economia';

const TABS: { id: TabId; label: string; icon: React.ReactNode; desc: string }[] = [
  { id: 'terminal', label: 'TERMINAL', icon: <TerminalIcon size={14} />, desc: 'Interfaz de comandos del kernel' },
  { id: 'soberania', label: 'SOBERANÍA', icon: <Shield size={14} />, desc: 'Protocolo de consentimiento ético' },
  { id: 'omega', label: 'OMEGA', icon: <Atom size={14} />, desc: 'Axiomas constitucionales completos' },
  { id: 'axiomas', label: 'AXIOMAS', icon: <BookOpen size={14} />, desc: 'Tarjetas de principios fundamentales' },
  { id: 'banking', label: 'BANKING', icon: <CreditCard size={14} />, desc: 'APIs bancarias y financieras' },
  { id: 'economia', label: 'ECONOMÍA', icon: <Coins size={14} />, desc: 'Economía fractal y wallet' },
];

const TUTORIAL_CONTENT: Record<TabId, { title: string; desc: string }> = {
  terminal: { 
    title: 'TERMINAL TERNARIA', 
    desc: 'Interfaz de comandos para interactuar con el kernel. Ejecuta: fork, tick, genesis, help.' 
  },
  soberania: { 
    title: 'PROTOCOLO DE SOBERANÍA', 
    desc: 'Sistema de ejecución ético con karma Akáshico. Valida intenciones antes de ejecutar acciones.' 
  },
  omega: { 
    title: 'OMEGA v4.0', 
    desc: 'Vista completa de todos los axiomas constitucionales del sistema. Las 10 categorías ontológicas.' 
  },
  axiomas: { 
    title: 'TARJETAS AXIOMÁTICAS', 
    desc: 'Los 10 principios fundamentales del Estado-Nación Digital.' 
  },
  banking: { 
    title: 'BANKING APIs', 
    desc: 'Integración con Plaid, Stripe, Coinbase, Alpaca Markets, Wise y Yodlee para operaciones financieras.' 
  },
  economia: { 
    title: 'ECONOMÍA FRACTAL', 
    desc: 'Sistema económico basado en Æ-energía, minado PoR y engranajes Chronos. Klein 23% de redistribución.' 
  },
};

const AXIOM_DATA = [
  { id: 'NX', name: 'NEXUS', symbol: '∞', desc: 'Todo está conectado.', color: 'cyan' },
  { id: 'DOE', name: 'ENERGÍA', symbol: 'Δ', desc: 'La energía fluye y transforma.', color: 'yellow' },
  { id: 'IDT', name: 'IDENTIDAD', symbol: '◎', desc: 'Cada entidad es única.', color: 'purple' },
  { id: 'TMP', name: 'TIEMPO', symbol: '⧖', desc: 'El tiempo es un cristal.', color: 'blue' },
  { id: 'RES', name: 'RESONANCIA', symbol: '≋', desc: 'Las frecuencias armónicas.', color: 'green' },
  { id: 'ENT', name: 'ENTROPÍA', symbol: '⌬', desc: 'El caos es creativo.', color: 'red' },
  { id: 'COH', name: 'COHERENCIA', symbol: '⬡', desc: 'Superposición de estados.', color: 'pink' },
  { id: 'KRM', name: 'KARMA', symbol: '☯', desc: 'Acción-reacción.', color: 'orange' },
  { id: 'PHI', name: 'PHI', symbol: 'φ', desc: 'Proporción áurea.', color: 'amber' },
  { id: 'KLN', name: 'KLEIN', symbol: '∮', desc: '23% redistribución.', color: 'teal' },
];

const BANKING_APIS = [
  { name: 'Plaid', status: 'ready', desc: 'Conexión bancaria agregada' },
  { name: 'Stripe', status: 'ready', desc: 'Pagos y suscripciones' },
  { name: 'Coinbase', status: 'ready', desc: 'Trading crypto' },
  { name: 'Alpaca', status: 'ready', desc: 'Trading de acciones' },
  { name: 'Wise', status: 'ready', desc: 'Transferencias FOREX' },
  { name: 'Yodlee', status: 'ready', desc: 'Agregación financiera' },
];

export function BioInfoEtikoEconomico({ 
  kernel, onCommand, logs, systemState, aenergy, walletData 
}: BioInfoEtikoEconomicoProps) {
  const [activeTab, setActiveTab] = useState<TabId>('terminal');
  const [showTutorial, setShowTutorial] = useState(true);

  return (
    <div className="h-full flex flex-col bg-black/90 text-emerald-400 font-mono text-xs overflow-hidden">
      {showTutorial && (
        <motion.div 
          initial={{ opacity: 0, y: -10 }}
          animate={{ opacity: 1, y: 0 }}
          className="bg-emerald-900/30 border border-emerald-500/30 rounded m-2 p-2"
        >
          <div className="flex justify-between items-start">
            <div>
              <div className="text-emerald-400 font-bold mb-1 flex items-center gap-2">
                <Lightbulb size={14} />
                {TUTORIAL_CONTENT[activeTab].title}
              </div>
              <p className="text-emerald-300/70 text-[10px]">{TUTORIAL_CONTENT[activeTab].desc}</p>
            </div>
            <button onClick={() => setShowTutorial(false)} className="text-emerald-400 hover:text-white">×</button>
          </div>
        </motion.div>
      )}

      <div className="flex border-b border-emerald-900/50 overflow-x-auto">
        {TABS.map(tab => (
          <button
            key={tab.id}
            onClick={() => setActiveTab(tab.id)}
            className={`flex items-center gap-1 px-2 py-1.5 transition-all whitespace-nowrap ${
              activeTab === tab.id 
                ? 'bg-emerald-900/40 text-emerald-300 border-b-2 border-emerald-400' 
                : 'text-emerald-600 hover:text-emerald-400 hover:bg-emerald-900/20'
            }`}
            title={tab.desc}
          >
            {tab.icon}
            <span className="text-[9px]">{tab.label}</span>
          </button>
        ))}
      </div>

      <div className="flex-1 overflow-auto p-2">
        <AnimatePresence mode="wait">
          {activeTab === 'terminal' && (
            <motion.div key="term" initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }} className="h-full">
              <TerminalPanel logs={logs} onCommand={onCommand} />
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
          {activeTab === 'banking' && (
            <motion.div key="bank" initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }}>
              <BankingPanel />
            </motion.div>
          )}
          {activeTab === 'economia' && (
            <motion.div key="eco" initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }}>
              <EconomiaPanel aenergy={aenergy} walletData={walletData} />
            </motion.div>
          )}
        </AnimatePresence>
      </div>

      <div className="border-t border-emerald-900/50 p-2 flex justify-between items-center bg-black/50">
        <div className="flex gap-3 text-[9px]">
          <span className="text-emerald-600">Æ: <span className="text-emerald-400">{aenergy}</span></span>
          <span className="text-purple-600">KARMA: <span className="text-purple-400">+{kernel?.karma || 0}</span></span>
          <span className="text-cyan-600">KLEIN: <span className="text-cyan-400">23%</span></span>
        </div>
        <div className="text-emerald-600 text-[9px] flex items-center gap-1">
          <Lock size={10} />
          BIOINFOETIÍKO
        </div>
      </div>
    </div>
  );
}

function TerminalPanel({ logs, onCommand }: { logs: string[]; onCommand: (cmd: string) => void }) {
  const [input, setInput] = useState('');
  const logsEndRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    logsEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [logs]);

  const handleSubmit = () => {
    if (!input.trim()) return;
    onCommand(input);
    setInput('');
  };

  return (
    <div className="flex flex-col h-full">
      <div className="flex-1 overflow-auto bg-black/50 rounded p-2 mb-2 font-mono text-[10px]">
        {(logs || []).slice(-30).map((log, i) => (
          <div key={i} className={`${log?.includes?.('ERROR') ? 'text-red-400' : log?.includes?.('OK') ? 'text-green-400' : 'text-emerald-300/80'}`}>
            {log}
          </div>
        ))}
        <div ref={logsEndRef} />
      </div>
      <div className="flex gap-1">
        <span className="text-emerald-500">λ</span>
        <input
          type="text"
          value={input}
          onChange={e => setInput(e.target.value)}
          onKeyDown={e => e.key === 'Enter' && handleSubmit()}
          placeholder="Escribe un comando..."
          className="flex-1 bg-transparent border-none outline-none text-emerald-300"
        />
        <button onClick={handleSubmit} className="text-emerald-500 hover:text-emerald-300">
          <Send size={14} />
        </button>
      </div>
    </div>
  );
}

function SoberaniaPanel({ kernel, onCommand }: { kernel: any; onCommand: (cmd: string) => void }) {
  const karma = kernel?.karma || 0;

  return (
    <div className="space-y-3">
      <div className="text-emerald-500 mb-2 flex items-center gap-2">
        <Shield size={14} />
        PROTOCOLO DE SOBERANÍA v3.0
      </div>

      <div className="grid grid-cols-2 gap-2">
        <div className="bg-emerald-900/20 rounded p-2 text-center">
          <div className="text-[8px] text-emerald-600">KARMA AKÁSHICO</div>
          <div className={`text-xl font-bold ${karma >= 0 ? 'text-green-400' : 'text-red-400'}`}>
            {karma >= 0 ? '+' : ''}{karma}
          </div>
        </div>
        <div className="bg-emerald-900/20 rounded p-2 text-center">
          <div className="text-[8px] text-emerald-600">NIVEL SOBERANÍA</div>
          <div className="text-xl font-bold text-purple-400">
            L{Math.min(5, Math.floor(karma / 10) + 1)}
          </div>
        </div>
      </div>

      <div className="bg-emerald-900/20 rounded p-2 text-[10px] text-emerald-300/70">
        "La soberanía es el derecho a decidir sobre tus propios datos y destino digital"
      </div>
    </div>
  );
}

function OmegaPanel() {
  return (
    <div className="space-y-3">
      <div className="text-emerald-500 mb-2 flex items-center gap-2">
        <Atom size={14} />
        OMEGA v4.0 - CONSTITUCIÓN
      </div>

      <div className="grid grid-cols-3 gap-2">
        <div className="bg-green-900/20 rounded p-2 border border-green-900/50">
          <div className="text-[9px] text-green-400 font-bold mb-1">ORDEN (+)</div>
          <div className="text-[8px] text-gray-400">Estructura, Control</div>
        </div>
        <div className="bg-cyan-900/20 rounded p-2 border border-cyan-900/50">
          <div className="text-[9px] text-cyan-400 font-bold mb-1">VECTOR (→)</div>
          <div className="text-[8px] text-gray-400">Flujo, Conexión</div>
        </div>
        <div className="bg-purple-900/20 rounded p-2 border border-purple-900/50">
          <div className="text-[9px] text-purple-400 font-bold mb-1">CAOS (0/-)</div>
          <div className="text-[8px] text-gray-400">Creatividad</div>
        </div>
      </div>

      <div className="flex flex-wrap gap-1">
        {AXIOM_DATA.map(ax => (
          <div 
            key={ax.id}
            className="w-8 h-8 rounded flex items-center justify-center text-lg bg-emerald-900/30 hover:bg-emerald-800/50 cursor-pointer"
            title={`${ax.name}: ${ax.desc}`}
          >
            {ax.symbol}
          </div>
        ))}
      </div>
    </div>
  );
}

function AxiomasPanel() {
  const [selected, setSelected] = useState<typeof AXIOM_DATA[0] | null>(null);

  return (
    <div className="space-y-3">
      <div className="text-emerald-500 mb-2 flex items-center gap-2">
        <BookOpen size={14} />
        AXIOMAS ONTOLÓGICOS
      </div>

      <div className="grid grid-cols-5 gap-1">
        {AXIOM_DATA.map(ax => (
          <motion.button
            key={ax.id}
            onClick={() => setSelected(ax)}
            className={`p-2 rounded text-center ${selected?.id === ax.id ? 'bg-emerald-700' : 'bg-emerald-900/30 hover:bg-emerald-800/50'}`}
            whileTap={{ scale: 0.95 }}
          >
            <div className="text-xl">{ax.symbol}</div>
            <div className="text-[8px] mt-1">{ax.id}</div>
          </motion.button>
        ))}
      </div>

      {selected && (
        <motion.div 
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          className="bg-emerald-900/30 border border-emerald-500/50 rounded p-2"
        >
          <div className="flex items-center gap-2">
            <span className="text-2xl">{selected.symbol}</span>
            <div>
              <div className="text-emerald-400 font-bold">{selected.name}</div>
              <div className="text-[9px] text-gray-400">{selected.desc}</div>
            </div>
          </div>
        </motion.div>
      )}
    </div>
  );
}

function BankingPanel() {
  return (
    <div className="space-y-3">
      <div className="text-emerald-500 mb-2 flex items-center gap-2">
        <CreditCard size={14} />
        BANKING APIs INTEGRADAS
      </div>

      <div className="grid grid-cols-2 gap-2">
        {BANKING_APIS.map(api => (
          <div key={api.name} className="bg-emerald-900/20 rounded p-2 flex items-center gap-2">
            <div className="w-2 h-2 rounded-full bg-green-500 animate-pulse" />
            <div>
              <div className="text-emerald-300 font-bold text-[10px]">{api.name}</div>
              <div className="text-[8px] text-emerald-600">{api.desc}</div>
            </div>
          </div>
        ))}
      </div>

      <div className="bg-emerald-900/20 rounded p-2 text-center">
        <div className="text-[9px] text-emerald-600 mb-1">ESTADO GLOBAL</div>
        <div className="text-emerald-400 font-bold">6/6 APIS CONECTADAS</div>
      </div>
    </div>
  );
}

function EconomiaPanel({ aenergy, walletData }: { aenergy: number; walletData: any }) {
  return (
    <div className="space-y-3">
      <div className="text-emerald-500 mb-2 flex items-center gap-2">
        <Coins size={14} />
        ECONOMÍA FRACTAL
      </div>

      <div className="grid grid-cols-3 gap-2">
        <div className="bg-emerald-900/20 rounded p-2 text-center">
          <div className="text-[8px] text-emerald-600">Æ-ENERGÍA</div>
          <div className="text-xl font-bold text-yellow-400">{aenergy}</div>
        </div>
        <div className="bg-emerald-900/20 rounded p-2 text-center">
          <div className="text-[8px] text-emerald-600">GEARS</div>
          <div className="text-xl font-bold text-purple-400">{typeof walletData?.gears === 'object' ? Object.values(walletData.gears).reduce((a: number, b: any) => a + (Number(b) || 0), 0) : (walletData?.gears || 0)}</div>
        </div>
        <div className="bg-emerald-900/20 rounded p-2 text-center">
          <div className="text-[8px] text-emerald-600">KLEIN</div>
          <div className="text-xl font-bold text-cyan-400">23%</div>
        </div>
      </div>

      <div className="bg-emerald-900/20 rounded p-2">
        <div className="text-[9px] text-emerald-600 mb-2">FLUJO ECONÓMICO</div>
        <div className="flex items-center justify-between text-[10px]">
          <span>AIR</span>
          <span className="text-emerald-400">→</span>
          <span>PULSE</span>
          <span className="text-emerald-400">→</span>
          <span>GLOW</span>
          <span className="text-emerald-400">→</span>
          <span className="text-yellow-400">KLEIN</span>
        </div>
      </div>

      <div className="text-center text-[9px] text-emerald-600/70">
        1 PULSE = 1 Segundo de Vida Soberana
      </div>
    </div>
  );
}

export default BioInfoEtikoEconomico;
