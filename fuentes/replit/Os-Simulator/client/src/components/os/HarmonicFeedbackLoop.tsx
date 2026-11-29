import { useState, useEffect, useRef } from "react";
import { motion } from "framer-motion";
import { useQuery } from "@tanstack/react-query";
import { Music, Palette, Volume2, VolumeX } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Slider } from "@/components/ui/slider";

interface HarmonicTheme {
  name: string;
  primaryHue: number;
  secondaryHue: number;
  saturation: number;
  lightness: number;
  frequency: number;
  waveform: "sine" | "triangle" | "square" | "sawtooth";
}

export function HarmonicFeedbackLoop() {
  const [currentTheme, setCurrentTheme] = useState<HarmonicTheme>({
    name: "NOMINAL",
    primaryHue: 120,
    secondaryHue: 180,
    saturation: 70,
    lightness: 50,
    frequency: 432,
    waveform: "sine",
  });
  const [isMuted, setIsMuted] = useState(true);
  const [intensity, setIntensity] = useState(0.5);
  const audioContextRef = useRef<AudioContext | null>(null);
  const oscillatorRef = useRef<OscillatorNode | null>(null);
  const gainRef = useRef<GainNode | null>(null);

  const { data: systemState } = useQuery({
    queryKey: ["harmonic-feedback"],
    queryFn: async () => {
      const [kernel, kronos, sonovox] = await Promise.all([
        fetch("/api/kernel/status").then(r => r.json()).catch(() => ({})),
        fetch("/api/kronos/tick").then(r => r.json()).catch(() => ({})),
        fetch("/api/sonovox/status").then(r => r.json()).catch(() => ({})),
      ]);
      return { kernel, kronos, sonovox };
    },
    refetchInterval: 1500,
  });

  useEffect(() => {
    if (!systemState) return;
    
    const { kernel, kronos } = systemState;
    const chaos = kernel?.chaos || 0.5;
    const energy = kernel?.energy || 0.5;
    const phase = kronos?.phase_name || "ESTABILIDAD";
    const ontology = kernel?.ontology || "NOMINAL";
    
    const themeMap: Record<string, Partial<HarmonicTheme>> = {
      "SUEÑO_SIMBIOTICO": { 
        primaryHue: 180, secondaryHue: 220, 
        frequency: 528, waveform: "sine",
        name: "SYMBIOTIC DREAM"
      },
      "ULTRACONSCIENTE": { 
        primaryHue: 45, secondaryHue: 30, 
        frequency: 741, waveform: "triangle",
        name: "ULTRA-CONSCIOUS"
      },
      "PESADILLA": { 
        primaryHue: 0, secondaryHue: 330, 
        frequency: 396, waveform: "sawtooth",
        name: "NIGHTMARE"
      },
      "NOMINAL": { 
        primaryHue: 120, secondaryHue: 150, 
        frequency: 432, waveform: "sine",
        name: "NOMINAL"
      },
      "SILENCIO": { 
        primaryHue: 0, secondaryHue: 0, 
        saturation: 0, frequency: 0,
        name: "SILENCE"
      },
    };
    
    const phaseModifiers: Record<string, { satMod: number; lightMod: number; freqMod: number }> = {
      "INFRASONIDO": { satMod: -20, lightMod: -10, freqMod: -50 },
      "ESTABILIDAD": { satMod: 0, lightMod: 0, freqMod: 0 },
      "CLARIDAD": { satMod: 10, lightMod: 10, freqMod: 20 },
      "PORTAL": { satMod: 20, lightMod: 20, freqMod: 100 },
    };
    
    const baseTheme = themeMap[ontology] || themeMap["NOMINAL"];
    const phaseMod = phaseModifiers[phase] || phaseModifiers["ESTABILIDAD"];
    
    setCurrentTheme(prev => ({
      ...prev,
      ...baseTheme,
      saturation: Math.max(0, Math.min(100, 70 + phaseMod.satMod + (chaos - 0.5) * 30)),
      lightness: Math.max(20, Math.min(80, 50 + phaseMod.lightMod + (energy - 0.5) * 20)),
      frequency: (baseTheme.frequency || 432) + phaseMod.freqMod,
    }));
    
    setIntensity(energy);
  }, [systemState]);

  useEffect(() => {
    if (isMuted || currentTheme.frequency === 0) {
      if (oscillatorRef.current) {
        oscillatorRef.current.stop();
        oscillatorRef.current = null;
      }
      return;
    }
    
    try {
      if (!audioContextRef.current) {
        audioContextRef.current = new AudioContext();
      }
      const ctx = audioContextRef.current;
      
      if (oscillatorRef.current) {
        oscillatorRef.current.frequency.value = currentTheme.frequency;
        if (gainRef.current) {
          gainRef.current.gain.value = 0.03 * intensity;
        }
        return;
      }
      
      const osc = ctx.createOscillator();
      const gain = ctx.createGain();
      
      osc.type = currentTheme.waveform;
      osc.frequency.value = currentTheme.frequency;
      gain.gain.value = 0.03 * intensity;
      
      osc.connect(gain);
      gain.connect(ctx.destination);
      
      osc.start();
      oscillatorRef.current = osc;
      gainRef.current = gain;
    } catch {
    }
    
    return () => {
      if (oscillatorRef.current) {
        oscillatorRef.current.stop();
        oscillatorRef.current = null;
      }
    };
  }, [isMuted, currentTheme, intensity]);

  const primaryColor = `hsl(${currentTheme.primaryHue}, ${currentTheme.saturation}%, ${currentTheme.lightness}%)`;
  const secondaryColor = `hsl(${currentTheme.secondaryHue}, ${currentTheme.saturation}%, ${currentTheme.lightness}%)`;
  const glowColor = `hsla(${currentTheme.primaryHue}, ${currentTheme.saturation}%, ${currentTheme.lightness}%, 0.3)`;

  return (
    <motion.div 
      className="rounded-lg border p-4 transition-all duration-1000"
      style={{
        background: `linear-gradient(135deg, rgba(0,0,0,0.9) 0%, rgba(20,20,20,0.9) 100%)`,
        borderColor: primaryColor,
        boxShadow: `0 0 20px ${glowColor}`,
      }}
      initial={{ opacity: 0 }}
      animate={{ opacity: 1 }}
      data-testid="harmonic-feedback-loop"
    >
      <div className="flex items-center justify-between mb-3">
        <div className="flex items-center gap-2">
          <Music className="w-4 h-4" style={{ color: primaryColor }} />
          <span className="text-sm font-mono" style={{ color: primaryColor }}>
            HARMONIC FEEDBACK
          </span>
        </div>
        <Button
          size="sm"
          variant="ghost"
          onClick={() => setIsMuted(!isMuted)}
          className="h-6 w-6 p-0"
          data-testid="btn-toggle-audio"
        >
          {isMuted ? (
            <VolumeX className="w-4 h-4 text-gray-500" />
          ) : (
            <Volume2 className="w-4 h-4" style={{ color: primaryColor }} />
          )}
        </Button>
      </div>

      <div 
        className="rounded-lg p-3 mb-3 transition-all duration-1000"
        style={{
          background: `linear-gradient(45deg, ${primaryColor}20, ${secondaryColor}20)`,
        }}
      >
        <div className="flex items-center justify-between mb-2">
          <span className="text-xs text-gray-400">Theme</span>
          <span className="text-sm font-bold" style={{ color: primaryColor }}>
            {currentTheme.name}
          </span>
        </div>
        
        <div className="flex items-center gap-2">
          <Palette className="w-3 h-3 text-gray-500" />
          <div 
            className="flex-1 h-2 rounded"
            style={{
              background: `linear-gradient(90deg, ${primaryColor}, ${secondaryColor})`,
            }}
          />
        </div>
      </div>

      <div className="grid grid-cols-2 gap-2 text-xs">
        <div 
          className="p-2 rounded text-center transition-all duration-500"
          style={{ background: `${primaryColor}20` }}
        >
          <span className="text-gray-400">Frequency</span>
          <div style={{ color: primaryColor }}>{currentTheme.frequency} Hz</div>
        </div>
        <div 
          className="p-2 rounded text-center transition-all duration-500"
          style={{ background: `${secondaryColor}20` }}
        >
          <span className="text-gray-400">Waveform</span>
          <div style={{ color: secondaryColor }}>{currentTheme.waveform}</div>
        </div>
      </div>

      <div className="mt-3">
        <div className="flex items-center justify-between text-xs mb-1">
          <span className="text-gray-400">Intensity</span>
          <span style={{ color: primaryColor }}>{(intensity * 100).toFixed(0)}%</span>
        </div>
        <div 
          className="h-1 rounded overflow-hidden"
          style={{ background: `${primaryColor}30` }}
        >
          <motion.div
            className="h-full rounded"
            style={{ background: `linear-gradient(90deg, ${primaryColor}, ${secondaryColor})` }}
            animate={{ width: `${intensity * 100}%` }}
            transition={{ duration: 0.5 }}
          />
        </div>
      </div>

      <motion.div
        className="mt-3 h-8 rounded flex items-center justify-center overflow-hidden"
        style={{ background: 'rgba(0,0,0,0.5)' }}
      >
        {Array.from({ length: 20 }).map((_, i) => (
          <motion.div
            key={i}
            className="w-1 mx-0.5 rounded"
            style={{ background: i % 2 === 0 ? primaryColor : secondaryColor }}
            animate={{
              height: [
                4 + Math.sin((i + Date.now() / 200) * 0.5) * 10 * intensity,
                4 + Math.cos((i + Date.now() / 200) * 0.5) * 10 * intensity,
              ],
            }}
            transition={{ duration: 0.5, repeat: Infinity, repeatType: "reverse" }}
          />
        ))}
      </motion.div>
    </motion.div>
  );
}
