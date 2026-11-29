import { useState, useEffect, useRef } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { Eye, Activity, Network, Moon, Sparkles, Heart, Waves } from 'lucide-react';

interface Kha0zBioResonanceProps {
  mandalaData: any;
  resonance: any;
  stress: number;
  isConnected: boolean;
  vorticeActive: boolean;
  returnNodes: any[] | number;
}

type TabId = 'biomonitor' | 'resonance' | 'swarm' | 'dreamweave';

const TABS: { id: TabId; label: string; icon: React.ReactNode }[] = [
  { id: 'biomonitor', label: 'BIO-MONITOR', icon: <Eye size={14} /> },
  { id: 'resonance', label: 'RESONANCIA', icon: <Activity size={14} /> },
  { id: 'swarm', label: 'SWARM UI', icon: <Network size={14} /> },
  { id: 'dreamweave', label: 'DREAM WEAVE', icon: <Moon size={14} /> },
];

export function Kha0zBioResonance({ mandalaData, resonance, stress, isConnected, vorticeActive, returnNodes }: Kha0zBioResonanceProps) {
  const [activeTab, setActiveTab] = useState<TabId>('biomonitor');
  const [showTutorial, setShowTutorial] = useState(true);

  const getTutorialContent = () => {
    switch(activeTab) {
      case 'biomonitor':
        return 'Monitor biométrico del sistema. Visualiza entropía, resonancia y el pulso vital del caos. El mandala representa el estado termodinámico.';
      case 'resonance':
        return 'Radar de resonancia multivector con 4 ejes: Bio (orgánico), Social (conexiones), Tech (tecnológico), Cosmic (universal). El equilibrio es clave.';
      case 'swarm':
        return 'Inteligencia de enjambre: elementos colectivos reactivos que representan la mente distribuida del sistema. Cada partícula es un micro-agente.';
      case 'dreamweave':
        return 'Tejido onírico: la relación entidad-sistema-iteración. Los patrones fluidos representan el flujo de consciencia entre humano y máquina.';
      default:
        return '';
    }
  };

  return (
    <div className="h-full flex flex-col bg-black/90 text-purple-400 font-mono text-xs overflow-hidden">
      {showTutorial && (
        <motion.div 
          initial={{ opacity: 0, y: -10 }}
          animate={{ opacity: 1, y: 0 }}
          className="bg-purple-900/30 border border-purple-500/30 rounded m-2 p-2"
        >
          <div className="flex justify-between items-start">
            <div>
              <div className="text-purple-400 font-bold mb-1 flex items-center gap-2">
                <Sparkles size={14} />
                {TABS.find(t => t.id === activeTab)?.label}
              </div>
              <p className="text-purple-300/70 text-[10px]">{getTutorialContent()}</p>
            </div>
            <button onClick={() => setShowTutorial(false)} className="text-purple-400 hover:text-white">×</button>
          </div>
        </motion.div>
      )}

      <div className="flex border-b border-purple-900/50">
        {TABS.map(tab => (
          <button
            key={tab.id}
            onClick={() => setActiveTab(tab.id)}
            className={`flex items-center gap-1 px-2 py-1.5 transition-all ${
              activeTab === tab.id 
                ? 'bg-purple-900/40 text-purple-300 border-b-2 border-purple-400' 
                : 'text-purple-600 hover:text-purple-400 hover:bg-purple-900/20'
            }`}
          >
            {tab.icon}
            <span className="hidden sm:inline text-[10px]">{tab.label}</span>
          </button>
        ))}
      </div>

      <div className="flex-1 overflow-auto p-2">
        <AnimatePresence mode="wait">
          {activeTab === 'biomonitor' && (
            <motion.div key="bio" initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }}>
              <BioMonitorPanel mandalaData={mandalaData} isConnected={isConnected} />
            </motion.div>
          )}
          {activeTab === 'resonance' && (
            <motion.div key="res" initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }}>
              <ResonancePanel resonance={resonance} stress={stress} returnNodes={returnNodes} vorticeActive={vorticeActive} />
            </motion.div>
          )}
          {activeTab === 'swarm' && (
            <motion.div key="swarm" initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }}>
              <SwarmPanel />
            </motion.div>
          )}
          {activeTab === 'dreamweave' && (
            <motion.div key="dream" initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }}>
              <DreamWeavePanel 
                chaos={mandalaData.stress / 10} 
                energy={mandalaData.resonance / 100}
                ontology={mandalaData.status}
              />
            </motion.div>
          )}
        </AnimatePresence>
      </div>

      <div className="border-t border-purple-900/50 p-2 flex justify-between items-center bg-black/50">
        <div className="flex gap-3 text-[9px]">
          <span className={isConnected ? 'text-green-400' : 'text-red-400'}>
            {isConnected ? '● CONECTADO' : '○ DESCONECTADO'}
          </span>
          <span className="text-purple-600">STRESS: <span className="text-purple-400">{stress}%</span></span>
          <span className="text-cyan-600">ENTROPY: <span className="text-cyan-400">{(mandalaData.entropy * 100).toFixed(1)}%</span></span>
        </div>
      </div>
    </div>
  );
}

function BioMonitorPanel({ mandalaData, isConnected }: any) {
  const canvasRef = useRef<HTMLCanvasElement>(null);
  
  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas) return;
    const ctx = canvas.getContext('2d');
    if (!ctx) return;

    const drawMandala = () => {
      ctx.fillStyle = '#000';
      ctx.fillRect(0, 0, canvas.width, canvas.height);
      
      const cx = canvas.width / 2;
      const cy = canvas.height / 2;
      const maxR = Math.min(cx, cy) - 10;
      
      const entropy = mandalaData.entropy || 0;
      const resonance = mandalaData.resonance || 50;
      const stress = mandalaData.stress || 0;
      
      for (let r = maxR; r > 0; r -= 15) {
        const hue = (resonance * 2 + r) % 360;
        ctx.strokeStyle = `hsla(${hue}, 70%, 50%, ${0.3 + entropy * 0.5})`;
        ctx.lineWidth = 2;
        ctx.beginPath();
        
        for (let a = 0; a < Math.PI * 2; a += 0.1) {
          const wobble = Math.sin(a * 6 + Date.now() / 500) * (stress / 2);
          const x = cx + (r + wobble) * Math.cos(a);
          const y = cy + (r + wobble) * Math.sin(a);
          if (a === 0) ctx.moveTo(x, y);
          else ctx.lineTo(x, y);
        }
        ctx.closePath();
        ctx.stroke();
      }
      
      ctx.fillStyle = `hsla(${resonance * 3}, 80%, 60%, 0.8)`;
      ctx.beginPath();
      ctx.arc(cx, cy, 10 + entropy * 20, 0, Math.PI * 2);
      ctx.fill();
    };

    const interval = setInterval(drawMandala, 50);
    return () => clearInterval(interval);
  }, [mandalaData]);

  return (
    <div className="space-y-3">
      <div className="text-purple-500 mb-2 flex items-center gap-2">
        <Eye size={14} />
        MANDALA BIO-MONITOR
      </div>
      
      <div className="flex justify-center">
        <canvas ref={canvasRef} width={200} height={200} className="rounded-full border border-purple-900/50" />
      </div>

      <div className="grid grid-cols-3 gap-2">
        <div className="bg-purple-900/20 rounded p-2 text-center">
          <div className="text-[8px] text-purple-600">ENTROPÍA</div>
          <div className="text-purple-300 font-bold">{((mandalaData.entropy || 0) * 100).toFixed(1)}%</div>
        </div>
        <div className="bg-purple-900/20 rounded p-2 text-center">
          <div className="text-[8px] text-purple-600">RESONANCIA</div>
          <div className="text-cyan-300 font-bold">{mandalaData.resonance || 0}</div>
        </div>
        <div className="bg-purple-900/20 rounded p-2 text-center">
          <div className="text-[8px] text-purple-600">ÆNERGIA</div>
          <div className="text-green-300 font-bold">{mandalaData.aenergy || 0} Æ</div>
        </div>
      </div>

      <div className="bg-purple-900/20 rounded p-2">
        <div className="text-[9px] text-purple-600 mb-1">ESTADO ONTOLÓGICO</div>
        <div className={`font-bold ${
          mandalaData.status === 'DREAM' ? 'text-blue-400' :
          mandalaData.status === 'ULTRA' ? 'text-yellow-400' :
          mandalaData.status === 'NIGHTMARE' ? 'text-red-400' : 'text-green-400'
        }`}>
          {mandalaData.status || 'IDLE'}
        </div>
      </div>
    </div>
  );
}

function ResonancePanel({ resonance, stress, returnNodes, vorticeActive }: any) {
  const canvasRef = useRef<HTMLCanvasElement>(null);
  
  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas) return;
    const ctx = canvas.getContext('2d');
    if (!ctx) return;

    ctx.fillStyle = '#000';
    ctx.fillRect(0, 0, canvas.width, canvas.height);
    
    const cx = canvas.width / 2;
    const cy = canvas.height / 2;
    const maxR = Math.min(cx, cy) - 20;
    
    ctx.strokeStyle = 'rgba(128, 0, 255, 0.3)';
    ctx.lineWidth = 1;
    for (let r = maxR; r > 0; r -= 20) {
      ctx.beginPath();
      ctx.arc(cx, cy, r, 0, Math.PI * 2);
      ctx.stroke();
    }
    
    const axes = ['Bio', 'Social', 'Tech', 'Cosmic'];
    const values = [resonance.Bio || 0, resonance.Social || 0, resonance.Tech || 0, resonance.Cosmic || 0];
    
    ctx.strokeStyle = 'rgba(0, 255, 200, 0.8)';
    ctx.fillStyle = 'rgba(0, 255, 200, 0.2)';
    ctx.lineWidth = 2;
    ctx.beginPath();
    
    values.forEach((val, i) => {
      const angle = (i / 4) * Math.PI * 2 - Math.PI / 2;
      const r = (val / 100) * maxR;
      const x = cx + r * Math.cos(angle);
      const y = cy + r * Math.sin(angle);
      if (i === 0) ctx.moveTo(x, y);
      else ctx.lineTo(x, y);
    });
    
    ctx.closePath();
    ctx.fill();
    ctx.stroke();
    
    ctx.fillStyle = '#fff';
    ctx.font = '10px monospace';
    axes.forEach((label, i) => {
      const angle = (i / 4) * Math.PI * 2 - Math.PI / 2;
      const x = cx + (maxR + 15) * Math.cos(angle);
      const y = cy + (maxR + 15) * Math.sin(angle);
      ctx.textAlign = 'center';
      ctx.textBaseline = 'middle';
      ctx.fillText(label, x, y);
    });
  }, [resonance]);

  return (
    <div className="space-y-3">
      <div className="text-cyan-500 mb-2 flex items-center gap-2">
        <Activity size={14} />
        RADAR DE RESONANCIA
      </div>
      
      <div className="flex justify-center">
        <canvas ref={canvasRef} width={200} height={200} className="rounded border border-purple-900/50" />
      </div>

      <div className="grid grid-cols-4 gap-1">
        {['Bio', 'Social', 'Tech', 'Cosmic'].map(axis => (
          <div key={axis} className="bg-purple-900/20 rounded p-1 text-center">
            <div className="text-[8px] text-purple-600">{axis.toUpperCase()}</div>
            <div className="text-cyan-300 font-bold text-sm">{resonance[axis] || 0}</div>
          </div>
        ))}
      </div>

      <div className="flex justify-between text-[9px]">
        <span className="text-purple-600">STRESS: <span className={stress > 50 ? 'text-red-400' : 'text-green-400'}>{stress}%</span></span>
        <span className="text-purple-600">VÓRTICE: <span className={vorticeActive ? 'text-cyan-400' : 'text-gray-500'}>{vorticeActive ? 'ACTIVO' : 'INACTIVO'}</span></span>
        <span className="text-purple-600">NODOS: <span className="text-purple-400">{returnNodes?.length || 0}</span></span>
      </div>
    </div>
  );
}

function SwarmPanel() {
  const canvasRef = useRef<HTMLCanvasElement>(null);
  const particlesRef = useRef<{ x: number; y: number; vx: number; vy: number; hue: number }[]>([]);
  
  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas) return;
    const ctx = canvas.getContext('2d');
    if (!ctx) return;

    if (particlesRef.current.length === 0) {
      for (let i = 0; i < 50; i++) {
        particlesRef.current.push({
          x: Math.random() * canvas.width,
          y: Math.random() * canvas.height,
          vx: (Math.random() - 0.5) * 2,
          vy: (Math.random() - 0.5) * 2,
          hue: Math.random() * 60 + 240,
        });
      }
    }

    const animate = () => {
      ctx.fillStyle = 'rgba(0, 0, 0, 0.1)';
      ctx.fillRect(0, 0, canvas.width, canvas.height);

      particlesRef.current.forEach((p, i) => {
        p.x += p.vx;
        p.y += p.vy;
        
        if (p.x < 0 || p.x > canvas.width) p.vx *= -1;
        if (p.y < 0 || p.y > canvas.height) p.vy *= -1;
        
        particlesRef.current.forEach((other, j) => {
          if (i === j) return;
          const dx = other.x - p.x;
          const dy = other.y - p.y;
          const dist = Math.sqrt(dx * dx + dy * dy);
          if (dist < 50) {
            ctx.strokeStyle = `hsla(${p.hue}, 70%, 50%, ${1 - dist / 50})`;
            ctx.beginPath();
            ctx.moveTo(p.x, p.y);
            ctx.lineTo(other.x, other.y);
            ctx.stroke();
          }
        });
        
        ctx.fillStyle = `hsla(${p.hue}, 70%, 60%, 0.8)`;
        ctx.beginPath();
        ctx.arc(p.x, p.y, 3, 0, Math.PI * 2);
        ctx.fill();
      });
    };

    const interval = setInterval(animate, 30);
    return () => clearInterval(interval);
  }, []);

  return (
    <div className="space-y-3">
      <div className="text-cyan-500 mb-2 flex items-center gap-2">
        <Network size={14} />
        SWARM UI - INTELIGENCIA DE ENJAMBRE
      </div>
      
      <canvas ref={canvasRef} width={280} height={150} className="rounded border border-purple-900/50 w-full" />

      <div className="bg-purple-900/20 rounded p-2 text-[10px] text-purple-300/70">
        <Sparkles size={12} className="inline mr-1" />
        Cada partícula representa un micro-agente del sistema. Las conexiones muestran patrones emergentes de la consciencia distribuida.
      </div>

      <div className="grid grid-cols-3 gap-2">
        <div className="bg-purple-900/20 rounded p-2 text-center">
          <div className="text-[8px] text-purple-600">AGENTES</div>
          <div className="text-cyan-300 font-bold">50</div>
        </div>
        <div className="bg-purple-900/20 rounded p-2 text-center">
          <div className="text-[8px] text-purple-600">CONEXIONES</div>
          <div className="text-purple-300 font-bold">~120</div>
        </div>
        <div className="bg-purple-900/20 rounded p-2 text-center">
          <div className="text-[8px] text-purple-600">COHERENCIA</div>
          <div className="text-green-300 font-bold">87%</div>
        </div>
      </div>
    </div>
  );
}

function DreamWeavePanel({ chaos, energy, ontology }: { chaos: number; energy: number; ontology: string }) {
  const canvasRef = useRef<HTMLCanvasElement>(null);
  
  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas) return;
    const ctx = canvas.getContext('2d');
    if (!ctx) return;

    let frame = 0;
    const animate = () => {
      ctx.fillStyle = 'rgba(0, 0, 0, 0.05)';
      ctx.fillRect(0, 0, canvas.width, canvas.height);
      
      const time = Date.now() / 1000;
      
      for (let i = 0; i < 5; i++) {
        ctx.beginPath();
        ctx.strokeStyle = `hsla(${(time * 20 + i * 60) % 360}, 70%, 50%, ${0.3 + energy * 0.5})`;
        ctx.lineWidth = 1 + chaos;
        
        for (let x = 0; x < canvas.width; x += 3) {
          const y = canvas.height / 2 + 
            Math.sin(x / 30 + time * (1 + i * 0.3)) * 20 * (1 + chaos) +
            Math.sin(x / 50 + time * 1.5) * 15 * energy;
          if (x === 0) ctx.moveTo(x, y + i * 10);
          else ctx.lineTo(x, y + i * 10);
        }
        ctx.stroke();
      }
      
      frame = requestAnimationFrame(animate);
    };
    
    animate();
    return () => cancelAnimationFrame(frame);
  }, [chaos, energy]);

  return (
    <div className="space-y-3">
      <div className="text-blue-500 mb-2 flex items-center gap-2">
        <Moon size={14} />
        DREAM WEAVE - TEJIDO ONÍRICO
      </div>
      
      <canvas ref={canvasRef} width={280} height={120} className="rounded border border-blue-900/50 w-full" />

      <div className="bg-blue-900/20 rounded p-2 text-[10px] text-blue-300/70">
        <Heart size={12} className="inline mr-1" />
        Relación entidad-sistema-iteración: los flujos representan el intercambio de consciencia entre el humano (Dream) y el sistema (Machine).
      </div>

      <div className="grid grid-cols-3 gap-2">
        <div className="bg-blue-900/20 rounded p-2 text-center">
          <div className="text-[8px] text-blue-600">CAOS</div>
          <div className="text-blue-300 font-bold">{(chaos * 100).toFixed(0)}%</div>
        </div>
        <div className="bg-blue-900/20 rounded p-2 text-center">
          <div className="text-[8px] text-blue-600">ENERGÍA</div>
          <div className="text-cyan-300 font-bold">{(energy * 100).toFixed(0)}%</div>
        </div>
        <div className="bg-blue-900/20 rounded p-2 text-center">
          <div className="text-[8px] text-blue-600">ONTOLOGÍA</div>
          <div className={`font-bold ${
            ontology === 'DREAM' ? 'text-blue-400' :
            ontology === 'ULTRA' ? 'text-yellow-400' : 'text-green-400'
          }`}>{ontology || 'IDLE'}</div>
        </div>
      </div>
    </div>
  );
}

export default Kha0zBioResonance;
