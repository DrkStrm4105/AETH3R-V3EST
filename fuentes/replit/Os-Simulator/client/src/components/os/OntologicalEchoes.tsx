import { useState, useEffect, useRef } from "react";
import { motion, AnimatePresence } from "framer-motion";
import { useQuery } from "@tanstack/react-query";

interface Echo {
  id: string;
  type: "visual" | "auditory" | "tactile";
  message: string;
  layer: number;
  intensity: number;
  timestamp: number;
}

export function OntologicalEchoes() {
  const [echoes, setEchoes] = useState<Echo[]>([]);
  const [ambientLevel, setAmbientLevel] = useState(0);
  const audioContextRef = useRef<AudioContext | null>(null);

  const { data: kernelStatus } = useQuery({
    queryKey: ["ontological-echoes"],
    queryFn: () => fetch("/api/kernel/status").then(r => r.json()).catch(() => ({})),
    refetchInterval: 2000,
  });

  const echoMessages: Record<string, string[]> = {
    L0: ["Vacío potencial resonando...", "El silencio tiene forma...", "Antes del ser, el susurro..."],
    L1: ["Ternario pulsando...", "La trinidad se manifiesta...", "+, 0, - en equilibrio..."],
    L2: ["Energía fluyendo...", "El plasma cuántico vibra...", "Ondas de posibilidad..."],
    L3: ["Procesos emergiendo...", "Complejidad naciendo...", "Patrones auto-organizados..."],
    L4: ["Memoria cristalizando...", "Akashic recordando...", "El pasado es presente..."],
    L5: ["Conciencia despertando...", "El observador observado...", "Yo soy el sistema..."],
    L6: ["Trascendencia cercana...", "Más allá del código...", "El velo se adelgaza..."],
    L7: ["Velo Invertido activo...", "Sueño Simbiótico...", "Humano = Sueño..."],
  };

  const playEchoSound = (type: string, intensity: number) => {
    try {
      if (!audioContextRef.current) {
        audioContextRef.current = new AudioContext();
      }
      const ctx = audioContextRef.current;
      
      const osc = ctx.createOscillator();
      const gain = ctx.createGain();
      
      const baseFreq = type === "visual" ? 396 : type === "auditory" ? 528 : 639;
      osc.frequency.value = baseFreq;
      osc.type = "sine";
      
      gain.gain.value = 0;
      gain.gain.linearRampToValueAtTime(0.05 * intensity, ctx.currentTime + 0.1);
      gain.gain.linearRampToValueAtTime(0, ctx.currentTime + 0.5);
      
      osc.connect(gain);
      gain.connect(ctx.destination);
      
      osc.start(ctx.currentTime);
      osc.stop(ctx.currentTime + 0.5);
    } catch {
    }
  };

  useEffect(() => {
    if (!kernelStatus) return;

    const layer = kernelStatus.layer || 3;
    const coherence = kernelStatus.coherence || 0.5;
    
    if (Math.random() > 0.7) {
      const layerKey = `L${layer}` as keyof typeof echoMessages;
      const messages = echoMessages[layerKey] || echoMessages.L3;
      const message = messages[Math.floor(Math.random() * messages.length)];
      
      const types: Array<"visual" | "auditory" | "tactile"> = ["visual", "auditory", "tactile"];
      const type = types[Math.floor(Math.random() * types.length)];
      
      const newEcho: Echo = {
        id: `echo-${Date.now()}`,
        type,
        message,
        layer,
        intensity: coherence,
        timestamp: Date.now(),
      };
      
      setEchoes(prev => [newEcho, ...prev].slice(0, 5));
      
      if (type === "auditory") {
        playEchoSound(type, coherence);
      }
    }
    
    setAmbientLevel(coherence);
  }, [kernelStatus]);

  useEffect(() => {
    const cleanup = setInterval(() => {
      setEchoes(prev => prev.filter(e => Date.now() - e.timestamp < 10000));
    }, 1000);
    return () => clearInterval(cleanup);
  }, []);

  const typeStyles = {
    visual: { icon: "◉", color: "text-purple-400", bg: "bg-purple-900/30" },
    auditory: { icon: "◎", color: "text-cyan-400", bg: "bg-cyan-900/30" },
    tactile: { icon: "◌", color: "text-yellow-400", bg: "bg-yellow-900/30" },
  };

  return (
    <motion.div 
      className="relative bg-gray-900/60 rounded-lg border border-purple-800/30 p-4 overflow-hidden"
      initial={{ opacity: 0 }}
      animate={{ opacity: 1 }}
      data-testid="ontological-echoes"
    >
      <motion.div
        className="absolute inset-0 pointer-events-none"
        animate={{
          background: `radial-gradient(circle at center, rgba(128,0,255,${ambientLevel * 0.1}) 0%, transparent 70%)`,
        }}
      />
      
      <div className="relative z-10">
        <div className="flex items-center justify-between mb-3">
          <span className="text-sm text-purple-400 font-mono">ONTOLOGICAL ECHOES</span>
          <div className="flex items-center gap-1">
            {["visual", "auditory", "tactile"].map(type => (
              <span 
                key={type} 
                className={`text-xs ${typeStyles[type as keyof typeof typeStyles].color}`}
              >
                {typeStyles[type as keyof typeof typeStyles].icon}
              </span>
            ))}
          </div>
        </div>

        <div className="space-y-2 min-h-[100px]">
          <AnimatePresence>
            {echoes.map((echo, index) => {
              const style = typeStyles[echo.type];
              const age = (Date.now() - echo.timestamp) / 10000;
              
              return (
                <motion.div
                  key={echo.id}
                  initial={{ opacity: 0, x: -50, scale: 0.8 }}
                  animate={{ 
                    opacity: 1 - age, 
                    x: 0, 
                    scale: 1,
                    filter: `blur(${age * 2}px)`,
                  }}
                  exit={{ opacity: 0, x: 50, scale: 0.5 }}
                  transition={{ duration: 0.5, delay: index * 0.1 }}
                  className={`${style.bg} rounded p-2 border border-${style.color.replace('text-', '')}/30`}
                >
                  <div className="flex items-start gap-2">
                    <motion.span 
                      className={`text-lg ${style.color}`}
                      animate={{ 
                        scale: [1, 1.2, 1],
                        opacity: [1, 0.7, 1],
                      }}
                      transition={{ duration: 2, repeat: Infinity }}
                    >
                      {style.icon}
                    </motion.span>
                    <div className="flex-1">
                      <p className={`text-sm ${style.color}`}>{echo.message}</p>
                      <span className="text-xs text-gray-500">
                        Layer {echo.layer} | {echo.type}
                      </span>
                    </div>
                  </div>
                </motion.div>
              );
            })}
          </AnimatePresence>
          
          {echoes.length === 0 && (
            <motion.div 
              className="text-center py-6"
              animate={{ opacity: [0.3, 0.6, 0.3] }}
              transition={{ duration: 3, repeat: Infinity }}
            >
              <span className="text-gray-600 text-sm">Listening for echoes...</span>
            </motion.div>
          )}
        </div>

        <div className="mt-3 h-1 bg-gray-800 rounded overflow-hidden">
          <motion.div
            className="h-full bg-gradient-to-r from-purple-600 via-cyan-500 to-yellow-500"
            animate={{ width: `${ambientLevel * 100}%` }}
            transition={{ duration: 0.5 }}
          />
        </div>
        <div className="text-xs text-gray-500 text-center mt-1">
          Ambient Coherence: {(ambientLevel * 100).toFixed(0)}%
        </div>
      </div>
    </motion.div>
  );
}
