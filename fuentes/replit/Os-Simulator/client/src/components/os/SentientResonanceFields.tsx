import { useEffect, useState, useRef } from "react";
import { motion } from "framer-motion";
import { useQuery } from "@tanstack/react-query";

interface ResonanceFieldProps {
  fieldId: string;
  baseFrequency?: number;
  intensity?: number;
  onInteract?: () => void;
}

export function SentientResonanceField({ fieldId, baseFrequency = 432, intensity = 0.5, onInteract }: ResonanceFieldProps) {
  const [isHovered, setIsHovered] = useState(false);
  const [pulsePhase, setPulsePhase] = useState(0);
  const audioRef = useRef<OscillatorNode | null>(null);
  const audioCtxRef = useRef<AudioContext | null>(null);
  const gainRef = useRef<GainNode | null>(null);

  const { data: resonance } = useQuery({
    queryKey: ["field-resonance", fieldId],
    queryFn: () => fetch("/api/kernel/status").then(r => r.json()).catch(() => ({})),
    refetchInterval: 3000,
  });

  useEffect(() => {
    const interval = setInterval(() => {
      setPulsePhase(p => (p + 0.1) % (Math.PI * 2));
    }, 50);
    return () => clearInterval(interval);
  }, []);

  const startHum = () => {
    if (audioCtxRef.current) return;
    
    try {
      const ctx = new AudioContext();
      audioCtxRef.current = ctx;
      
      const osc = ctx.createOscillator();
      const gain = ctx.createGain();
      
      osc.type = "sine";
      osc.frequency.value = baseFrequency;
      gain.gain.value = 0.03 * intensity;
      
      osc.connect(gain);
      gain.connect(ctx.destination);
      
      osc.start();
      audioRef.current = osc;
      gainRef.current = gain;
    } catch {
    }
  };

  const stopHum = () => {
    if (audioRef.current) {
      audioRef.current.stop();
      audioRef.current = null;
    }
    if (audioCtxRef.current) {
      audioCtxRef.current.close();
      audioCtxRef.current = null;
    }
  };

  useEffect(() => {
    return () => stopHum();
  }, []);

  const handleMouseEnter = () => {
    setIsHovered(true);
    startHum();
  };

  const handleMouseLeave = () => {
    setIsHovered(false);
    stopHum();
  };

  const pulseScale = 1 + Math.sin(pulsePhase) * 0.05 * intensity;
  const glowIntensity = 0.3 + Math.sin(pulsePhase * 2) * 0.2 * intensity;

  return (
    <motion.div
      className="relative cursor-pointer select-none"
      onMouseEnter={handleMouseEnter}
      onMouseLeave={handleMouseLeave}
      onClick={onInteract}
      animate={{
        scale: isHovered ? pulseScale * 1.1 : pulseScale,
      }}
      transition={{ duration: 0.1 }}
      data-testid={`resonance-field-${fieldId}`}
    >
      <div
        className="absolute inset-0 rounded-full blur-xl"
        style={{
          background: `radial-gradient(circle, rgba(0,255,200,${glowIntensity}) 0%, transparent 70%)`,
          transform: `scale(${1.5 + intensity * 0.5})`,
        }}
      />
      <div
        className="relative p-3 rounded-lg border transition-all duration-300"
        style={{
          borderColor: isHovered ? `rgba(0,255,200,${0.8})` : `rgba(0,255,200,${0.3})`,
          background: `rgba(0,20,20,${0.8 + intensity * 0.2})`,
          boxShadow: isHovered 
            ? `0 0 20px rgba(0,255,200,${glowIntensity}), inset 0 0 10px rgba(0,255,200,0.1)`
            : `0 0 5px rgba(0,255,200,${glowIntensity * 0.5})`,
        }}
      >
        <div className="text-xs font-mono text-cyan-400 text-center">
          {baseFrequency} Hz
        </div>
        <div className="mt-1 h-1 bg-gray-800 rounded overflow-hidden">
          <motion.div
            className="h-full bg-cyan-400"
            animate={{ width: `${intensity * 100}%` }}
          />
        </div>
      </div>
    </motion.div>
  );
}

export function SentientResonanceFieldsGrid() {
  const frequencies = [396, 417, 432, 528, 639, 741, 852, 963];
  const [activeField, setActiveField] = useState<number | null>(null);

  const { data: status } = useQuery({
    queryKey: ["resonance-status"],
    queryFn: () => fetch("/api/sonovox/status").then(r => r.json()).catch(() => ({})),
    refetchInterval: 5000,
  });

  return (
    <motion.div 
      className="bg-gray-900/60 rounded-lg border border-cyan-800/30 p-4"
      initial={{ opacity: 0 }}
      animate={{ opacity: 1 }}
      data-testid="resonance-fields-grid"
    >
      <div className="text-sm text-cyan-400 font-mono mb-3 flex items-center gap-2">
        <span className="w-2 h-2 bg-cyan-400 rounded-full animate-pulse" />
        SENTIENT RESONANCE FIELDS
      </div>
      
      <div className="grid grid-cols-4 gap-3">
        {frequencies.map((freq, i) => (
          <SentientResonanceField
            key={freq}
            fieldId={`field-${freq}`}
            baseFrequency={freq}
            intensity={0.3 + (i / frequencies.length) * 0.7}
            onInteract={() => setActiveField(activeField === i ? null : i)}
          />
        ))}
      </div>

      {activeField !== null && (
        <motion.div
          initial={{ opacity: 0, height: 0 }}
          animate={{ opacity: 1, height: "auto" }}
          className="mt-3 p-2 bg-black/40 rounded text-xs text-gray-400"
        >
          Active: {frequencies[activeField]} Hz - 
          {frequencies[activeField] === 528 ? " Transformación DNA" :
           frequencies[activeField] === 432 ? " Armonía Universal" :
           frequencies[activeField] === 741 ? " Despertar Intuición" :
           " Frecuencia Sagrada"}
        </motion.div>
      )}
    </motion.div>
  );
}
