import { useState, useEffect, useRef, useCallback } from 'react';
import { motion } from 'framer-motion';
import { Music, Volume2, VolumeX, Activity } from 'lucide-react';

interface QuantumMusicProps {
  stress?: number;
  resonance?: number;
  entropy?: number;
}

export function QuantumMusic({ stress = 0, resonance = 0, entropy = 0 }: QuantumMusicProps) {
  const [isActive, setIsActive] = useState(false);
  const [isMuted, setIsMuted] = useState(true);
  const [barData, setBarData] = useState<number[]>(new Array(16).fill(0));
  const [synthState, setSynthState] = useState({ carrier: 0, modulator: 0, index: 0 });
  
  const audioContextRef = useRef<AudioContext | null>(null);
  const carrierRef = useRef<OscillatorNode | null>(null);
  const modulatorRef = useRef<OscillatorNode | null>(null);
  const modulatorGainRef = useRef<GainNode | null>(null);
  const masterGainRef = useRef<GainNode | null>(null);
  const analyserRef = useRef<AnalyserNode | null>(null);
  const animationRef = useRef<number>(0);

  const initAudio = useCallback(async () => {
    if (audioContextRef.current) return audioContextRef.current;
    
    const ctx = new AudioContext();
    audioContextRef.current = ctx;
    
    masterGainRef.current = ctx.createGain();
    masterGainRef.current.gain.value = 0;
    
    analyserRef.current = ctx.createAnalyser();
    analyserRef.current.fftSize = 64;
    
    masterGainRef.current.connect(analyserRef.current);
    analyserRef.current.connect(ctx.destination);
    
    return ctx;
  }, []);

  const updateFMSynthesis = useCallback((stressVal: number, resVal: number, entropyVal: number) => {
    if (!audioContextRef.current || !carrierRef.current || !modulatorRef.current || !modulatorGainRef.current) return;
    
    const ctx = audioContextRef.current;
    const now = ctx.currentTime;
    
    const carrierFreq = 800 + (stressVal / 10) * 700;
    const modulatorFreq = Math.abs(resVal) * 20;
    const modIndex = 5 + (entropyVal / 100) * 45;
    
    carrierRef.current.frequency.setTargetAtTime(carrierFreq, now, 0.1);
    modulatorRef.current.frequency.setTargetAtTime(modulatorFreq, now, 0.1);
    modulatorGainRef.current.gain.setTargetAtTime(modIndex * modulatorFreq, now, 0.1);
    
    setSynthState({
      carrier: Math.round(carrierFreq),
      modulator: modulatorFreq.toFixed(1) as unknown as number,
      index: Math.round(modIndex)
    });
  }, []);

  const startSynth = useCallback(async () => {
    const ctx = await initAudio();
    if (ctx.state === 'suspended') await ctx.resume();
    
    if (carrierRef.current) {
      carrierRef.current.stop();
      carrierRef.current.disconnect();
    }
    if (modulatorRef.current) {
      modulatorRef.current.stop();
      modulatorRef.current.disconnect();
    }
    
    const carrier = ctx.createOscillator();
    const modulator = ctx.createOscillator();
    const modulatorGain = ctx.createGain();
    
    carrierRef.current = carrier;
    modulatorRef.current = modulator;
    modulatorGainRef.current = modulatorGain;
    
    carrier.type = 'sine';
    modulator.type = 'sine';
    
    const carrierFreq = 800 + (stress / 10) * 700;
    const modulatorFreq = Math.abs(resonance) * 20;
    const modIndex = 5 + (entropy / 100) * 45;
    
    carrier.frequency.value = carrierFreq;
    modulator.frequency.value = modulatorFreq;
    modulatorGain.gain.value = modIndex * modulatorFreq;
    
    modulator.connect(modulatorGain);
    modulatorGain.connect(carrier.frequency);
    carrier.connect(masterGainRef.current!);
    
    modulator.start();
    carrier.start();
    
    masterGainRef.current!.gain.setTargetAtTime(0.15, ctx.currentTime, 0.1);
    setIsActive(true);
  }, [initAudio, stress, resonance, entropy]);

  const stopSynth = useCallback(() => {
    if (carrierRef.current) {
      carrierRef.current.stop();
      carrierRef.current.disconnect();
      carrierRef.current = null;
    }
    if (modulatorRef.current) {
      modulatorRef.current.stop();
      modulatorRef.current.disconnect();
      modulatorRef.current = null;
    }
    if (masterGainRef.current) {
      masterGainRef.current.gain.value = 0;
    }
    setIsActive(false);
  }, []);

  const toggleMute = async () => {
    if (isMuted) {
      await startSynth();
      setIsMuted(false);
    } else {
      stopSynth();
      setIsMuted(true);
    }
  };

  useEffect(() => {
    if (isActive) {
      updateFMSynthesis(stress, resonance, entropy);
    }
  }, [stress, resonance, entropy, isActive, updateFMSynthesis]);

  useEffect(() => {
    const updateBars = () => {
      if (analyserRef.current && isActive) {
        const data = new Uint8Array(analyserRef.current.frequencyBinCount);
        analyserRef.current.getByteFrequencyData(data);
        const bars = Array.from(data.slice(0, 16)).map(v => v / 255);
        setBarData(bars);
      } else {
        setBarData(prev => prev.map((v, i) => {
          const target = Math.sin(Date.now() / 500 + i * 0.5) * 0.3 + 0.3;
          return v + (target - v) * 0.1;
        }));
      }
      animationRef.current = requestAnimationFrame(updateBars);
    };
    
    updateBars();
    return () => cancelAnimationFrame(animationRef.current);
  }, [isActive]);

  useEffect(() => {
    return () => {
      stopSynth();
      if (audioContextRef.current) {
        audioContextRef.current.close();
      }
    };
  }, [stopSynth]);

  const getStateDescription = () => {
    if (stress > 8) return 'CAÓTICO';
    if (stress > 5) return 'TENSO';
    if (Math.abs(resonance) < 0.2) return 'EQUILIBRIO';
    if (resonance > 0.5) return 'RESONANTE';
    return 'NOMINAL';
  };

  const stateColor = stress > 8 ? '#FF0044' : stress > 5 ? '#FFD700' : '#00FFAA';

  return (
    <div className="h-full flex flex-col bg-black/90 text-green-400 font-mono p-3 overflow-hidden">
      <div className="flex items-center justify-between mb-3 border-b border-green-900/50 pb-2">
        <div className="flex items-center gap-2">
          <Music className="w-4 h-4" />
          <span className="text-xs uppercase tracking-wider">FM Synth</span>
        </div>
        <motion.button
          onClick={toggleMute}
          className={`p-2 rounded border ${isMuted ? 'border-red-500/50 bg-red-900/20' : 'border-green-500/50 bg-green-900/20'}`}
          whileHover={{ scale: 1.05 }}
          whileTap={{ scale: 0.95 }}
          data-testid="button-toggle-mute"
        >
          {isMuted ? <VolumeX className="w-5 h-5 text-red-400" /> : <Volume2 className="w-5 h-5 text-green-400" />}
        </motion.button>
      </div>

      <div className="flex-1 flex flex-col gap-3">
        <div 
          className="flex items-end justify-center gap-1 h-24 bg-black/50 rounded border border-green-900/30 p-2"
          data-testid="visualizer-bars"
        >
          {barData.map((height, i) => (
            <motion.div
              key={i}
              className="w-3 rounded-t"
              style={{
                height: `${Math.max(4, height * 80)}%`,
                backgroundColor: stress > 8 ? '#FF0044' : stress > 5 ? '#FFD700' : `hsl(${120 + i * 10}, 80%, 50%)`,
                boxShadow: isActive ? `0 0 8px ${stress > 8 ? '#FF004480' : '#00FFAA80'}` : 'none'
              }}
              animate={{ opacity: isActive ? 1 : 0.4 }}
            />
          ))}
        </div>

        <div className="grid grid-cols-3 gap-2 text-xs">
          <div className="bg-black/50 rounded border border-cyan-900/30 p-2 text-center">
            <div className="text-cyan-400/60 text-[10px]">CARRIER</div>
            <div className="text-cyan-300 font-bold">{synthState.carrier}Hz</div>
          </div>
          <div className="bg-black/50 rounded border border-purple-900/30 p-2 text-center">
            <div className="text-purple-400/60 text-[10px]">LFO</div>
            <div className="text-purple-300 font-bold">{synthState.modulator}Hz</div>
          </div>
          <div className="bg-black/50 rounded border border-orange-900/30 p-2 text-center">
            <div className="text-orange-400/60 text-[10px]">INDEX</div>
            <div className="text-orange-300 font-bold">{synthState.index}</div>
          </div>
        </div>

        <div className="mt-auto space-y-2">
          <div className="flex justify-between text-xs">
            <span className="text-green-400/60">STRESS</span>
            <span style={{ color: stateColor }}>{stress.toFixed(1)}</span>
          </div>
          <div className="h-2 bg-black/50 rounded overflow-hidden border border-green-900/30">
            <motion.div
              className="h-full"
              style={{ backgroundColor: stateColor }}
              animate={{ width: `${(stress / 10) * 100}%` }}
              transition={{ duration: 0.3 }}
            />
          </div>
          
          <div className="flex items-center justify-between pt-2 border-t border-green-900/30">
            <div className="flex items-center gap-1">
              <Activity className="w-3 h-3" style={{ color: stateColor }} />
              <span className="text-xs" style={{ color: stateColor }}>{getStateDescription()}</span>
            </div>
            <span className="text-[10px] text-green-400/40">
              {isActive ? 'SYNTH ACTIVO' : 'STANDBY'}
            </span>
          </div>
        </div>
      </div>
    </div>
  );
}
