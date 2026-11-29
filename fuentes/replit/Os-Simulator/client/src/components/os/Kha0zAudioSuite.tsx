import { useState, useEffect, useRef } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { Music, Waves, Sliders, Play, Pause, Volume2, Sparkles, Lightbulb } from 'lucide-react';

interface Kha0zAudioSuiteProps {
  bus: number[];
  entropy: number;
  resonance: any;
  stress: number;
  s0?: any;
}

type TabId = 'feedback' | 'music' | 'composer' | 'harmonics' | 'fmsynth';

const TABS: { id: TabId; label: string; icon: React.ReactNode }[] = [
  { id: 'feedback', label: 'HARMONIC', icon: <Waves size={14} /> },
  { id: 'music', label: 'Q-MUSIC', icon: <Music size={14} /> },
  { id: 'composer', label: 'COMPOSER', icon: <Sparkles size={14} /> },
  { id: 'harmonics', label: 'HARMONICS', icon: <Volume2 size={14} /> },
  { id: 'fmsynth', label: 'FM SYNTH', icon: <Sliders size={14} /> },
];

const TUTORIAL_CONTENT: Record<TabId, { title: string; desc: string }> = {
  feedback: { 
    title: 'HARMONIC FEEDBACK LOOP', 
    desc: 'Sistema adaptativo que ajusta el tema UI basado en el estado del sistema. Los colores y sonidos responden al caos/orden.' 
  },
  music: { 
    title: 'QUANTUM MUSIC', 
    desc: 'Compositor musical cuántico. Genera melodías emergentes desde el bus ternario. Cada nota es un estado cuántico colapsado.' 
  },
  composer: { 
    title: 'QUANTUM COMPOSER', 
    desc: 'Generador de composiciones completas. Combina escalas sagradas, ritmos fractales y armonías basadas en PHI.' 
  },
  harmonics: { 
    title: 'QUANTUM HARMONICS', 
    desc: 'Armónicos basados en frecuencias sagradas (432Hz, Solfeggio). El TransductorS0 traduce estados a sonido celestial.' 
  },
  fmsynth: { 
    title: 'FM SYNTHESIZER', 
    desc: 'Síntesis FM del caos. Stress→Carrier, Resonance→Modulator, Entropy→Index. Sonidos generativos del vacío.' 
  },
};

export function Kha0zAudioSuite({ bus, entropy, resonance, stress, s0 }: Kha0zAudioSuiteProps) {
  const [activeTab, setActiveTab] = useState<TabId>('feedback');
  const [showTutorial, setShowTutorial] = useState(true);
  const [isPlaying, setIsPlaying] = useState(false);

  return (
    <div className="h-full flex flex-col bg-black/90 text-yellow-400 font-mono text-xs overflow-hidden">
      {showTutorial && (
        <motion.div 
          initial={{ opacity: 0, y: -10 }}
          animate={{ opacity: 1, y: 0 }}
          className="bg-yellow-900/30 border border-yellow-500/30 rounded m-2 p-2"
        >
          <div className="flex justify-between items-start">
            <div>
              <div className="text-yellow-400 font-bold mb-1 flex items-center gap-2">
                <Lightbulb size={14} />
                {TUTORIAL_CONTENT[activeTab].title}
              </div>
              <p className="text-yellow-300/70 text-[10px]">{TUTORIAL_CONTENT[activeTab].desc}</p>
            </div>
            <button onClick={() => setShowTutorial(false)} className="text-yellow-400 hover:text-white">×</button>
          </div>
        </motion.div>
      )}

      <div className="flex border-b border-yellow-900/50 overflow-x-auto">
        {TABS.map(tab => (
          <button
            key={tab.id}
            onClick={() => setActiveTab(tab.id)}
            className={`flex items-center gap-1 px-2 py-1.5 transition-all whitespace-nowrap ${
              activeTab === tab.id 
                ? 'bg-yellow-900/40 text-yellow-300 border-b-2 border-yellow-400' 
                : 'text-yellow-600 hover:text-yellow-400 hover:bg-yellow-900/20'
            }`}
          >
            {tab.icon}
            <span className="text-[9px]">{tab.label}</span>
          </button>
        ))}
      </div>

      <div className="flex-1 overflow-auto p-2">
        <AnimatePresence mode="wait">
          {activeTab === 'feedback' && (
            <motion.div key="fb" initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }}>
              <HarmonicFeedbackPanel entropy={entropy} stress={stress} />
            </motion.div>
          )}
          {activeTab === 'music' && (
            <motion.div key="music" initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }}>
              <QuantumMusicPanel bus={bus} entropy={entropy} resonance={resonance} isPlaying={isPlaying} setIsPlaying={setIsPlaying} />
            </motion.div>
          )}
          {activeTab === 'composer' && (
            <motion.div key="comp" initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }}>
              <ComposerPanel />
            </motion.div>
          )}
          {activeTab === 'harmonics' && (
            <motion.div key="harm" initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }}>
              <HarmonicsPanel s0={s0} />
            </motion.div>
          )}
          {activeTab === 'fmsynth' && (
            <motion.div key="fm" initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }}>
              <FMSynthPanel stress={stress} resonance={resonance} entropy={entropy} />
            </motion.div>
          )}
        </AnimatePresence>
      </div>

      <div className="border-t border-yellow-900/50 p-2 flex justify-between items-center bg-black/50">
        <div className="flex gap-3 text-[9px]">
          <button 
            onClick={() => setIsPlaying(!isPlaying)}
            className={`flex items-center gap-1 px-2 py-1 rounded ${isPlaying ? 'bg-green-700' : 'bg-yellow-900/40'}`}
          >
            {isPlaying ? <Pause size={12} /> : <Play size={12} />}
            {isPlaying ? 'STOP' : 'PLAY'}
          </button>
          <span className="text-yellow-600">FREQ: <span className="text-yellow-400">432Hz</span></span>
          <span className="text-purple-600">ENT: <span className="text-purple-400">{(entropy * 100).toFixed(0)}%</span></span>
        </div>
      </div>
    </div>
  );
}

function HarmonicFeedbackPanel({ entropy, stress }: { entropy: number; stress: number }) {
  const getTheme = () => {
    if (entropy > 0.7) return { name: 'CHAOS', color: 'red', desc: 'Alta entropía - Sistema en turbulencia' };
    if (stress > 50) return { name: 'TENSION', color: 'orange', desc: 'Estrés elevado - Requiere equilibrio' };
    if (entropy < 0.3) return { name: 'ORDER', color: 'green', desc: 'Baja entropía - Estado coherente' };
    return { name: 'BALANCE', color: 'cyan', desc: 'Equilibrio dinámico - Flujo óptimo' };
  };
  
  const theme = getTheme();
  const hue = { red: 0, orange: 30, green: 120, cyan: 180 }[theme.color] || 180;

  return (
    <div className="space-y-3">
      <div className="text-yellow-500 mb-2 flex items-center gap-2">
        <Waves size={14} />
        HARMONIC FEEDBACK LOOP
      </div>
      
      <div 
        className="h-24 rounded flex items-center justify-center text-2xl font-bold"
        style={{ 
          background: `linear-gradient(135deg, hsla(${hue}, 70%, 20%, 0.8), hsla(${hue + 30}, 70%, 10%, 0.8))`,
          border: `2px solid hsla(${hue}, 70%, 50%, 0.5)`
        }}
      >
        <motion.span
          animate={{ scale: [1, 1.05, 1] }}
          transition={{ duration: 2, repeat: Infinity }}
          style={{ color: `hsl(${hue}, 70%, 60%)` }}
        >
          {theme.name}
        </motion.span>
      </div>

      <div className="bg-yellow-900/20 rounded p-2 text-[10px]">
        <div className="text-yellow-600 mb-1">ESTADO ACTUAL</div>
        <div className="text-yellow-300">{theme.desc}</div>
      </div>

      <div className="grid grid-cols-2 gap-2">
        <div className="bg-yellow-900/20 rounded p-2">
          <div className="text-[8px] text-yellow-600">ENTROPÍA</div>
          <div className="h-2 bg-black/50 rounded mt-1">
            <motion.div 
              className="h-full rounded"
              style={{ background: `hsl(${(1 - entropy) * 120}, 70%, 50%)` }}
              animate={{ width: `${entropy * 100}%` }}
            />
          </div>
        </div>
        <div className="bg-yellow-900/20 rounded p-2">
          <div className="text-[8px] text-yellow-600">STRESS</div>
          <div className="h-2 bg-black/50 rounded mt-1">
            <motion.div 
              className="h-full rounded"
              style={{ background: `hsl(${(1 - stress / 100) * 120}, 70%, 50%)` }}
              animate={{ width: `${stress}%` }}
            />
          </div>
        </div>
      </div>

      <div className="text-[9px] text-yellow-600 text-center">
        El tema UI se adapta automáticamente al estado del sistema
      </div>
    </div>
  );
}

function QuantumMusicPanel({ bus, entropy, resonance, isPlaying, setIsPlaying }: any) {
  const canvasRef = useRef<HTMLCanvasElement>(null);
  
  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas) return;
    const ctx = canvas.getContext('2d');
    if (!ctx) return;

    const draw = () => {
      ctx.fillStyle = '#000';
      ctx.fillRect(0, 0, canvas.width, canvas.height);
      
      const barWidth = canvas.width / (bus?.length || 8);
      (bus || [0,0,0,0,0,0,0,0]).forEach((val: number, i: number) => {
        const height = Math.abs(val) * canvas.height;
        const hue = val > 0 ? 60 : val < 0 ? 0 : 200;
        ctx.fillStyle = `hsla(${hue}, 70%, 50%, ${isPlaying ? 0.8 : 0.3})`;
        ctx.fillRect(i * barWidth, canvas.height - height, barWidth - 2, height);
      });
    };

    const interval = setInterval(draw, 100);
    return () => clearInterval(interval);
  }, [bus, isPlaying]);

  return (
    <div className="space-y-3">
      <div className="text-yellow-500 mb-2 flex items-center gap-2">
        <Music size={14} />
        QUANTUM MUSIC ENGINE
      </div>
      
      <canvas ref={canvasRef} width={280} height={80} className="rounded border border-yellow-900/50 w-full" />

      <div className="grid grid-cols-4 gap-1">
        {['C', 'D', 'E', 'G', 'A', 'B', 'C\'', 'D\''].map((note, i) => (
          <motion.button
            key={note}
            className="bg-yellow-900/30 rounded py-2 text-center hover:bg-yellow-800/50"
            whileTap={{ scale: 0.95 }}
          >
            {note}
          </motion.button>
        ))}
      </div>

      <div className="flex gap-2">
        <select className="flex-1 bg-yellow-900/30 border border-yellow-900/50 rounded px-2 py-1 text-yellow-300">
          <option>PENTATÓNICA</option>
          <option>DÓRICA</option>
          <option>FRIGIA</option>
          <option>LIDIA</option>
        </select>
        <button className="bg-yellow-700 hover:bg-yellow-600 px-3 rounded">
          ARPEGGIO
        </button>
      </div>
    </div>
  );
}

function ComposerPanel() {
  const [composing, setComposing] = useState(false);
  const [progress, setProgress] = useState(0);

  const startCompose = () => {
    setComposing(true);
    setProgress(0);
    const interval = setInterval(() => {
      setProgress(p => {
        if (p >= 100) {
          clearInterval(interval);
          setComposing(false);
          return 100;
        }
        return p + 10;
      });
    }, 200);
  };

  return (
    <div className="space-y-3">
      <div className="text-purple-500 mb-2 flex items-center gap-2">
        <Sparkles size={14} />
        QUANTUM COMPOSER
      </div>
      
      <div className="grid grid-cols-2 gap-2">
        <div className="bg-purple-900/20 rounded p-2">
          <div className="text-[8px] text-purple-600 mb-1">MOOD</div>
          <select className="w-full bg-purple-900/30 border border-purple-900/50 rounded px-2 py-1 text-purple-300 text-[10px]">
            <option>CELESTIAL</option>
            <option>DARK</option>
            <option>ETHEREAL</option>
            <option>GROUNDING</option>
          </select>
        </div>
        <div className="bg-purple-900/20 rounded p-2">
          <div className="text-[8px] text-purple-600 mb-1">ESCALA</div>
          <select className="w-full bg-purple-900/30 border border-purple-900/50 rounded px-2 py-1 text-purple-300 text-[10px]">
            <option>SOLFEGGIO</option>
            <option>PENTATÓNICA</option>
            <option>CROMÁTICA</option>
          </select>
        </div>
      </div>

      <div className="bg-purple-900/20 rounded p-2">
        <div className="text-[8px] text-purple-600 mb-1">DURACIÓN</div>
        <input 
          type="range" 
          min="4" 
          max="32" 
          defaultValue="8"
          className="w-full accent-purple-500"
        />
        <div className="flex justify-between text-[8px] text-purple-600">
          <span>4 bars</span>
          <span>32 bars</span>
        </div>
      </div>

      {composing ? (
        <div className="bg-purple-900/20 rounded p-2">
          <div className="text-[9px] text-purple-400 mb-1">COMPONIENDO...</div>
          <div className="h-2 bg-black/50 rounded">
            <motion.div 
              className="h-full bg-purple-500 rounded"
              animate={{ width: `${progress}%` }}
            />
          </div>
        </div>
      ) : (
        <button 
          onClick={startCompose}
          className="w-full bg-purple-700 hover:bg-purple-600 py-2 rounded flex items-center justify-center gap-2"
        >
          <Sparkles size={14} />
          GENERAR COMPOSICIÓN
        </button>
      )}

      {progress === 100 && (
        <motion.div 
          initial={{ opacity: 0, y: 10 }}
          animate={{ opacity: 1, y: 0 }}
          className="bg-green-900/30 border border-green-500/50 rounded p-2 text-green-300 text-[10px]"
        >
          ✓ Composición generada: quantum_opus_001.wav
        </motion.div>
      )}
    </div>
  );
}

function HarmonicsPanel({ s0 }: { s0?: any }) {
  const frequencies = [396, 417, 432, 528, 639, 741, 852, 963];
  const [activeFreq, setActiveFreq] = useState(432);

  return (
    <div className="space-y-3">
      <div className="text-cyan-500 mb-2 flex items-center gap-2">
        <Volume2 size={14} />
        QUANTUM HARMONICS (TransductorS0)
      </div>
      
      <div className="grid grid-cols-4 gap-1">
        {frequencies.map(freq => (
          <motion.button
            key={freq}
            onClick={() => setActiveFreq(freq)}
            className={`py-2 rounded text-[10px] ${
              activeFreq === freq 
                ? 'bg-cyan-700 text-white' 
                : 'bg-cyan-900/30 text-cyan-400 hover:bg-cyan-900/50'
            }`}
            whileTap={{ scale: 0.95 }}
          >
            {freq}Hz
          </motion.button>
        ))}
      </div>

      <div className="bg-cyan-900/20 rounded p-2">
        <div className="text-[8px] text-cyan-600 mb-2">FRECUENCIA ACTIVA</div>
        <div className="flex items-center gap-2">
          <span className="text-2xl text-cyan-300 font-bold">{activeFreq}</span>
          <span className="text-cyan-600">Hz</span>
          <span className="text-[9px] text-cyan-500 ml-auto">
            {activeFreq === 432 ? 'Universal' : 
             activeFreq === 528 ? 'Sanación' :
             activeFreq === 963 ? 'Despertar' : 'Solfeggio'}
          </span>
        </div>
      </div>

      <div className="grid grid-cols-3 gap-2">
        <div className="bg-cyan-900/20 rounded p-2 text-center">
          <div className="text-[8px] text-cyan-600">RESONANCE</div>
          <div className="text-cyan-300 font-bold">{s0?.s0?.resonance?.toFixed(2) || '0.50'}</div>
        </div>
        <div className="bg-cyan-900/20 rounded p-2 text-center">
          <div className="text-[8px] text-cyan-600">HARMONIC</div>
          <div className="text-purple-300 font-bold">PHI</div>
        </div>
        <div className="bg-cyan-900/20 rounded p-2 text-center">
          <div className="text-[8px] text-cyan-600">MODE</div>
          <div className="text-yellow-300 font-bold">CELESTIAL</div>
        </div>
      </div>
    </div>
  );
}

function FMSynthPanel({ stress, resonance, entropy }: any) {
  const avgResonance = resonance ? (resonance.Bio + resonance.Social + resonance.Tech + resonance.Cosmic) / 4 : 50;
  
  return (
    <div className="space-y-3">
      <div className="text-orange-500 mb-2 flex items-center gap-2">
        <Sliders size={14} />
        FM SYNTHESIZER (CAOS → SONIDO)
      </div>
      
      <div className="space-y-2">
        <FMParam label="CARRIER (Stress)" value={stress} color="orange" />
        <FMParam label="MODULATOR (Resonance)" value={avgResonance} color="cyan" />
        <FMParam label="FM INDEX (Entropy)" value={entropy * 100} color="purple" />
      </div>

      <div className="bg-orange-900/20 rounded p-2 text-[10px] text-orange-300/70">
        <Sparkles size={12} className="inline mr-1" />
        El sintetizador FM genera sonidos a partir del estado caótico del sistema. Mayor entropía = mayor complejidad tímbrica.
      </div>

      <div className="grid grid-cols-3 gap-2">
        <button className="bg-orange-900/30 hover:bg-orange-800/50 rounded py-2 text-[10px]">
          TONO PURO
        </button>
        <button className="bg-orange-900/30 hover:bg-orange-800/50 rounded py-2 text-[10px]">
          DISTORSIÓN
        </button>
        <button className="bg-orange-900/30 hover:bg-orange-800/50 rounded py-2 text-[10px]">
          LFO
        </button>
      </div>
    </div>
  );
}

function FMParam({ label, value, color }: { label: string; value: number; color: string }) {
  const colorClass = {
    orange: 'bg-orange-500',
    cyan: 'bg-cyan-500',
    purple: 'bg-purple-500',
  }[color] || 'bg-orange-500';
  
  return (
    <div className="bg-orange-900/20 rounded p-2">
      <div className="flex justify-between text-[9px] mb-1">
        <span className="text-orange-600">{label}</span>
        <span className="text-orange-400">{value.toFixed(1)}%</span>
      </div>
      <div className="h-2 bg-black/50 rounded">
        <motion.div 
          className={`h-full rounded ${colorClass}`}
          animate={{ width: `${Math.min(100, value)}%` }}
        />
      </div>
    </div>
  );
}

export default Kha0zAudioSuite;
