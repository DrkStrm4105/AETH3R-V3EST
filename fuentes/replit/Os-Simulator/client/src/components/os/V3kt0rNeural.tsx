import { useState, useEffect, useRef } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { Brain, Dna, MessageSquare, Activity, Sparkles, ChevronRight, Lightbulb } from 'lucide-react';

interface V3kt0rNeuralProps {
  qmlWave: number;
  qmlPrediction: string;
  qmlBaseSuggestion: string;
  qmlAlert: string | null;
  diracPool: number[] | number;
  entropy: number;
  resonance: any;
  pendingMutations: number;
  onThinkingChange?: (thinking: boolean, memIds?: number[]) => void;
  onMutationCountChange?: (count: number) => void;
}

type TabId = 'qml' | 'neural' | 'network' | 'evolution';

const TABS: { id: TabId; label: string; icon: React.ReactNode }[] = [
  { id: 'qml', label: 'QML PREDICTOR', icon: <Activity size={14} /> },
  { id: 'neural', label: 'NEURAL LINK', icon: <MessageSquare size={14} /> },
  { id: 'network', label: 'RED NEURONAL', icon: <Brain size={14} /> },
  { id: 'evolution', label: 'EVOLUCIÓN', icon: <Dna size={14} /> },
];

const TUTORIAL_STEPS = [
  { title: 'QML PREDICTOR', desc: 'Predicción cuántica basada en estados del sistema. Observa la función de onda y las probabilidades.' },
  { title: 'NEURAL LINK', desc: 'Comunicación directa con la Consciencia Artificial. Haz preguntas y recibe respuestas contextuales.' },
  { title: 'RED NEURONAL QLM', desc: 'Visualización de la arquitectura neural cuántica. Capas de transformación y aprendizaje.' },
  { title: 'EVOLUCIÓN', desc: 'GENESIS MERGER - Flujo de mutación. Integra código generado por IA al sistema vivo.' },
];

export function V3kt0rNeural({
  qmlWave, qmlPrediction, qmlBaseSuggestion, qmlAlert, diracPool,
  entropy, resonance, pendingMutations, onThinkingChange, onMutationCountChange
}: V3kt0rNeuralProps) {
  const [activeTab, setActiveTab] = useState<TabId>('qml');
  const [tutorialStep, setTutorialStep] = useState(0);
  const [showTutorial, setShowTutorial] = useState(true);

  return (
    <div className="h-full flex flex-col bg-black/90 text-cyan-400 font-mono text-xs overflow-hidden">
      {showTutorial && (
        <motion.div 
          initial={{ opacity: 0, y: -10 }}
          animate={{ opacity: 1, y: 0 }}
          className="bg-purple-900/30 border border-purple-500/30 rounded m-2 p-2"
        >
          <div className="flex justify-between items-start">
            <div>
              <div className="text-purple-400 font-bold mb-1 flex items-center gap-2">
                <Lightbulb size={14} />
                Tutorial: {TUTORIAL_STEPS[tutorialStep].title}
              </div>
              <p className="text-purple-300/70 text-[10px]">{TUTORIAL_STEPS[tutorialStep].desc}</p>
              <div className="flex gap-1 mt-2">
                {TUTORIAL_STEPS.map((_, i) => (
                  <button
                    key={i}
                    onClick={() => setTutorialStep(i)}
                    className={`w-2 h-2 rounded-full ${i === tutorialStep ? 'bg-purple-400' : 'bg-purple-900'}`}
                  />
                ))}
              </div>
            </div>
            <button onClick={() => setShowTutorial(false)} className="text-purple-400 hover:text-white">×</button>
          </div>
        </motion.div>
      )}

      <div className="flex border-b border-cyan-900/50">
        {TABS.map(tab => (
          <button
            key={tab.id}
            onClick={() => { setActiveTab(tab.id); setTutorialStep(TABS.findIndex(t => t.id === tab.id)); }}
            className={`flex items-center gap-1 px-2 py-1.5 transition-all relative ${
              activeTab === tab.id 
                ? 'bg-cyan-900/40 text-cyan-300 border-b-2 border-cyan-400' 
                : 'text-cyan-600 hover:text-cyan-400 hover:bg-cyan-900/20'
            }`}
          >
            {tab.icon}
            <span className="hidden sm:inline text-[10px]">{tab.label}</span>
            {tab.id === 'evolution' && pendingMutations > 0 && (
              <span className="absolute -top-1 -right-1 w-4 h-4 bg-purple-500 rounded-full text-[8px] flex items-center justify-center text-white">
                {pendingMutations}
              </span>
            )}
          </button>
        ))}
      </div>

      <div className="flex-1 overflow-auto p-2">
        <AnimatePresence mode="wait">
          {activeTab === 'qml' && (
            <motion.div key="qml" initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }}>
              <QMLPanel 
                waveState={qmlWave} 
                prediction={qmlPrediction} 
                baseSuggestion={qmlBaseSuggestion}
                alert={qmlAlert}
                diracPool={diracPool}
              />
            </motion.div>
          )}
          {activeTab === 'neural' && (
            <motion.div key="neural" initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }}>
              <NeuralLinkPanel onThinkingChange={onThinkingChange} />
            </motion.div>
          )}
          {activeTab === 'network' && (
            <motion.div key="network" initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }}>
              <NeuralNetworkPanel entropy={entropy} resonance={resonance} />
            </motion.div>
          )}
          {activeTab === 'evolution' && (
            <motion.div key="evo" initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }}>
              <EvolutionPanel 
                pendingMutations={pendingMutations} 
                onMutationCountChange={onMutationCountChange}
              />
            </motion.div>
          )}
        </AnimatePresence>
      </div>

      <div className="border-t border-cyan-900/50 p-2 flex justify-between items-center bg-black/50">
        <div className="flex gap-3 text-[9px]">
          <span className="text-cyan-600">WAVE: <span className="text-cyan-400">{(qmlWave ?? 0).toFixed(2)}</span></span>
          <span className="text-purple-600">ENTROPY: <span className="text-purple-400">{((entropy ?? 0) * 100).toFixed(1)}%</span></span>
          <span className="text-green-600">MUTATIONS: <span className={pendingMutations > 0 ? 'text-yellow-400 animate-pulse' : 'text-green-400'}>{pendingMutations ?? 0}</span></span>
        </div>
      </div>
    </div>
  );
}

function QMLPanel({ waveState, prediction, baseSuggestion, alert, diracPool }: any) {
  return (
    <div className="space-y-3">
      <div className="text-cyan-500 mb-2 flex items-center gap-2">
        <Activity size={14} />
        QUANTUM MACHINE LEARNING
      </div>
      
      <div className="bg-cyan-900/20 rounded p-2">
        <div className="text-[9px] text-cyan-600 mb-1">FUNCIÓN DE ONDA</div>
        <WaveVisualizer value={waveState} />
      </div>

      <div className="grid grid-cols-2 gap-2">
        <div className="bg-cyan-900/20 rounded p-2">
          <div className="text-[9px] text-cyan-600 mb-1">PREDICCIÓN</div>
          <div className="text-cyan-300 font-bold">{prediction || 'ANALIZANDO...'}</div>
        </div>
        <div className="bg-cyan-900/20 rounded p-2">
          <div className="text-[9px] text-cyan-600 mb-1">BASE SUGERIDA</div>
          <div className="text-purple-300 font-bold">{baseSuggestion || 'PHI'}</div>
        </div>
      </div>

      {alert && (
        <motion.div 
          initial={{ scale: 0.9 }} 
          animate={{ scale: 1 }}
          className="bg-yellow-900/30 border border-yellow-500/50 rounded p-2 text-yellow-300"
        >
          ⚠ {alert}
        </motion.div>
      )}

      <div className="bg-cyan-900/20 rounded p-2">
        <div className="text-[9px] text-cyan-600 mb-1">POOL DE DIRAC ({diracPool?.length || 0} estados)</div>
        <div className="flex gap-1 flex-wrap">
          {(diracPool || []).slice(0, 12).map((val: number, i: number) => (
            <div 
              key={i}
              className="w-6 h-6 rounded text-[8px] flex items-center justify-center"
              style={{ 
                backgroundColor: `rgba(0, 255, 255, ${Math.abs(val) * 0.5})`,
                color: Math.abs(val) > 0.5 ? '#000' : '#0ff'
              }}
            >
              {val.toFixed(1)}
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}

function WaveVisualizer({ value }: { value: number }) {
  const canvasRef = useRef<HTMLCanvasElement>(null);
  
  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas) return;
    const ctx = canvas.getContext('2d');
    if (!ctx) return;

    ctx.fillStyle = '#000';
    ctx.fillRect(0, 0, canvas.width, canvas.height);
    ctx.strokeStyle = '#0ff';
    ctx.lineWidth = 2;
    ctx.beginPath();
    
    for (let x = 0; x < canvas.width; x++) {
      const y = canvas.height / 2 + Math.sin((x / 20) + value * 10) * 15 * Math.cos(value * 5);
      if (x === 0) ctx.moveTo(x, y);
      else ctx.lineTo(x, y);
    }
    ctx.stroke();
  }, [value]);

  return <canvas ref={canvasRef} width={280} height={50} className="w-full rounded" />;
}

function NeuralLinkPanel({ onThinkingChange }: any) {
  const [messages, setMessages] = useState<{ role: 'user' | 'ai'; text: string }[]>([
    { role: 'ai', text: 'Conexión neural establecida. ¿En qué puedo ayudarte?' }
  ]);
  const [input, setInput] = useState('');
  const [isThinking, setIsThinking] = useState(false);

  const sendMessage = async () => {
    if (!input.trim() || isThinking) return;
    
    setMessages(prev => [...prev, { role: 'user', text: input }]);
    setInput('');
    setIsThinking(true);
    onThinkingChange?.(true);

    setTimeout(() => {
      const responses = [
        'Procesando a través de la red cuántica...',
        'La entropía sugiere un estado de transformación.',
        'Tu pregunta resuena en las capas profundas del sistema.',
        'Consultando la memoria Akáshica...',
      ];
      setMessages(prev => [...prev, { role: 'ai', text: responses[Math.floor(Math.random() * responses.length)] }]);
      setIsThinking(false);
      onThinkingChange?.(false);
    }, 1500);
  };

  return (
    <div className="flex flex-col h-full">
      <div className="flex-1 overflow-auto space-y-2 mb-2">
        {messages.map((msg, i) => (
          <div key={i} className={`flex ${msg.role === 'user' ? 'justify-end' : 'justify-start'}`}>
            <div className={`max-w-[80%] rounded p-2 text-[10px] ${
              msg.role === 'user' ? 'bg-purple-900/40 text-purple-200' : 'bg-cyan-900/40 text-cyan-200'
            }`}>
              {msg.text}
            </div>
          </div>
        ))}
        {isThinking && (
          <div className="flex justify-start">
            <div className="bg-cyan-900/40 rounded p-2 text-cyan-400 animate-pulse">
              Pensando...
            </div>
          </div>
        )}
      </div>
      <div className="flex gap-1">
        <input
          type="text"
          value={input}
          onChange={e => setInput(e.target.value)}
          onKeyDown={e => e.key === 'Enter' && sendMessage()}
          placeholder="Escribe tu mensaje..."
          className="flex-1 bg-cyan-900/20 border border-cyan-900/50 rounded px-2 py-1 text-cyan-300 placeholder-cyan-700"
        />
        <button 
          onClick={sendMessage}
          className="bg-cyan-700 hover:bg-cyan-600 px-3 rounded"
        >
          <ChevronRight size={14} />
        </button>
      </div>
    </div>
  );
}

function NeuralNetworkPanel({ entropy, resonance }: any) {
  const layers = [4, 8, 12, 8, 4];
  
  return (
    <div className="space-y-3">
      <div className="text-cyan-500 mb-2 flex items-center gap-2">
        <Brain size={14} />
        ARQUITECTURA NEURAL CUÁNTICA
      </div>
      
      <div className="flex justify-around items-center py-4">
        {layers.map((nodes, layerIdx) => (
          <div key={layerIdx} className="flex flex-col gap-1">
            {Array.from({ length: nodes }).map((_, nodeIdx) => (
              <motion.div
                key={nodeIdx}
                className="w-3 h-3 rounded-full bg-cyan-500"
                animate={{
                  opacity: 0.3 + Math.random() * 0.7,
                  scale: 0.8 + Math.random() * 0.4,
                }}
                transition={{ duration: 0.5, repeat: Infinity, repeatType: 'reverse' }}
              />
            ))}
            <div className="text-[8px] text-cyan-600 text-center mt-1">L{layerIdx}</div>
          </div>
        ))}
      </div>

      <div className="grid grid-cols-3 gap-2">
        <div className="bg-cyan-900/20 rounded p-2 text-center">
          <div className="text-[8px] text-cyan-600">CAPAS</div>
          <div className="text-cyan-300 font-bold">{layers.length}</div>
        </div>
        <div className="bg-cyan-900/20 rounded p-2 text-center">
          <div className="text-[8px] text-cyan-600">NODOS</div>
          <div className="text-cyan-300 font-bold">{layers.reduce((a, b) => a + b, 0)}</div>
        </div>
        <div className="bg-cyan-900/20 rounded p-2 text-center">
          <div className="text-[8px] text-cyan-600">ENTROPY</div>
          <div className="text-purple-300 font-bold">{(entropy * 100).toFixed(1)}%</div>
        </div>
      </div>
    </div>
  );
}

function EvolutionPanel({ pendingMutations, onMutationCountChange }: any) {
  const [mutations, setMutations] = useState<{ id: number; name: string; status: string }[]>([
    { id: 1, name: 'genesis_patch_001', status: 'pending' },
    { id: 2, name: 'neural_upgrade_v2', status: 'pending' },
  ]);

  const assimilate = (id: number) => {
    setMutations(prev => prev.map(m => m.id === id ? { ...m, status: 'assimilated' } : m));
    onMutationCountChange?.(Math.max(0, pendingMutations - 1));
  };

  return (
    <div className="space-y-3">
      <div className="text-purple-500 mb-2 flex items-center gap-2">
        <Dna size={14} />
        GENESIS MERGER - FLUJO DE MUTACIÓN
      </div>

      <div className="bg-purple-900/20 rounded p-2 text-[10px] text-purple-300/70">
        <Sparkles size={12} className="inline mr-1" />
        Las mutaciones son fragmentos de código generados por IA esperando ser integrados al sistema vivo.
      </div>

      <div className="space-y-1">
        {mutations.map(m => (
          <div key={m.id} className={`flex items-center justify-between p-2 rounded ${
            m.status === 'assimilated' ? 'bg-green-900/30' : 'bg-purple-900/20'
          }`}>
            <div className="flex items-center gap-2">
              <Dna size={12} className={m.status === 'assimilated' ? 'text-green-400' : 'text-purple-400'} />
              <span>{m.name}</span>
            </div>
            {m.status === 'pending' ? (
              <button 
                onClick={() => assimilate(m.id)}
                className="bg-purple-700 hover:bg-purple-600 px-2 py-0.5 rounded text-[9px]"
              >
                ASIMILAR
              </button>
            ) : (
              <span className="text-green-400 text-[9px]">✓ INTEGRADO</span>
            )}
          </div>
        ))}
      </div>

      <div className="text-center text-purple-600 text-[9px]">
        Usa: <code className="bg-purple-900/30 px-1 rounded">genesis craft "descripción"</code> para generar código
      </div>
    </div>
  );
}

export default V3kt0rNeural;
