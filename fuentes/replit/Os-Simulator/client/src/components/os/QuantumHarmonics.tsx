import { useState, useEffect, useRef, useCallback } from 'react';
import { motion } from 'framer-motion';
import { Music, Volume2, VolumeX, Waves, Activity } from 'lucide-react';

interface S0State {
  resonance: number;
  dominant: string;
  hash: string;
  symbols?: string[];
}

interface HarmonicsProps {
  s0?: S0State | null;
}

const BASE_FREQUENCY = 432;
const SAMPLE_RATE = 60;

export function QuantumHarmonics({ s0 }: HarmonicsProps) {
  const [isActive, setIsActive] = useState(false);
  const [resonance, setResonance] = useState(0);
  const [currentMode, setCurrentMode] = useState<'celestial' | 'dark' | 'silence'>('silence');
  const [waveformData, setWaveformData] = useState<number[]>(new Array(64).fill(0));
  
  const audioContextRef = useRef<AudioContext | null>(null);
  const oscillatorRef = useRef<OscillatorNode | null>(null);
  const harmonicOscRef = useRef<OscillatorNode | null>(null);
  const gainNodeRef = useRef<GainNode | null>(null);
  const noiseNodeRef = useRef<AudioBufferSourceNode | null>(null);
  const distortionRef = useRef<WaveShaperNode | null>(null);
  const reverbRef = useRef<ConvolverNode | null>(null);
  const analyserRef = useRef<AnalyserNode | null>(null);
  const canvasRef = useRef<HTMLCanvasElement>(null);
  const animationRef = useRef<number>(0);

  const createDistortionCurve = (amount: number): Float32Array => {
    const samples = 44100;
    const curve = new Float32Array(samples);
    const deg = Math.PI / 180;
    for (let i = 0; i < samples; i++) {
      const x = (i * 2) / samples - 1;
      curve[i] = ((3 + amount) * x * 20 * deg) / (Math.PI + amount * Math.abs(x));
    }
    return curve;
  };

  const createReverb = async (context: AudioContext): Promise<ConvolverNode> => {
    const convolver = context.createConvolver();
    const rate = context.sampleRate;
    const length = rate * 2;
    const decay = 2;
    const impulse = context.createBuffer(2, length, rate);
    
    for (let channel = 0; channel < 2; channel++) {
      const data = impulse.getChannelData(channel);
      for (let i = 0; i < length; i++) {
        data[i] = (Math.random() * 2 - 1) * Math.pow(1 - i / length, decay);
      }
    }
    
    convolver.buffer = impulse;
    return convolver;
  };

  const createPinkNoise = (context: AudioContext): AudioBufferSourceNode => {
    const bufferSize = 2 * context.sampleRate;
    const noiseBuffer = context.createBuffer(1, bufferSize, context.sampleRate);
    const output = noiseBuffer.getChannelData(0);
    
    let b0 = 0, b1 = 0, b2 = 0, b3 = 0, b4 = 0, b5 = 0, b6 = 0;
    for (let i = 0; i < bufferSize; i++) {
      const white = Math.random() * 2 - 1;
      b0 = 0.99886 * b0 + white * 0.0555179;
      b1 = 0.99332 * b1 + white * 0.0750759;
      b2 = 0.96900 * b2 + white * 0.1538520;
      b3 = 0.86650 * b3 + white * 0.3104856;
      b4 = 0.55000 * b4 + white * 0.5329522;
      b5 = -0.7616 * b5 - white * 0.0168980;
      output[i] = (b0 + b1 + b2 + b3 + b4 + b5 + b6 + white * 0.5362) * 0.05;
      b6 = white * 0.115926;
    }
    
    const noise = context.createBufferSource();
    noise.buffer = noiseBuffer;
    noise.loop = true;
    return noise;
  };

  const initAudio = useCallback(async () => {
    if (!audioContextRef.current) {
      audioContextRef.current = new (window.AudioContext || (window as any).webkitAudioContext)();
      
      gainNodeRef.current = audioContextRef.current.createGain();
      gainNodeRef.current.gain.value = 0;
      
      analyserRef.current = audioContextRef.current.createAnalyser();
      analyserRef.current.fftSize = 128;
      
      distortionRef.current = audioContextRef.current.createWaveShaper();
      distortionRef.current.curve = createDistortionCurve(0);
      
      reverbRef.current = await createReverb(audioContextRef.current);
      
      gainNodeRef.current.connect(analyserRef.current);
      analyserRef.current.connect(audioContextRef.current.destination);
    }
    return audioContextRef.current;
  }, []);

  const updateSound = useCallback(async (res: number) => {
    if (!audioContextRef.current || !gainNodeRef.current) return;
    
    const ctx = audioContextRef.current;
    
    if (oscillatorRef.current) {
      oscillatorRef.current.stop();
      oscillatorRef.current.disconnect();
      oscillatorRef.current = null;
    }
    if (harmonicOscRef.current) {
      harmonicOscRef.current.stop();
      harmonicOscRef.current.disconnect();
      harmonicOscRef.current = null;
    }
    if (noiseNodeRef.current) {
      noiseNodeRef.current.stop();
      noiseNodeRef.current.disconnect();
      noiseNodeRef.current = null;
    }

    if (Math.abs(res) < 0.1) {
      setCurrentMode('silence');
      const noise = createPinkNoise(ctx);
      noiseNodeRef.current = noise;
      noise.connect(gainNodeRef.current!);
      noise.start();
      gainNodeRef.current.gain.setTargetAtTime(0.02, ctx.currentTime, 0.1);
    } else if (res > 0) {
      setCurrentMode('celestial');
      const osc = ctx.createOscillator();
      oscillatorRef.current = osc;
      
      const freq = BASE_FREQUENCY * (1 + res * 0.618);
      osc.frequency.value = freq;
      osc.type = 'sine';
      
      const harmonicOsc = ctx.createOscillator();
      harmonicOscRef.current = harmonicOsc;
      harmonicOsc.frequency.value = freq * 1.5;
      harmonicOsc.type = 'triangle';
      
      const harmonicGain = ctx.createGain();
      harmonicGain.gain.value = 0.15 * res;
      
      osc.connect(reverbRef.current!);
      harmonicOsc.connect(harmonicGain);
      harmonicGain.connect(reverbRef.current!);
      reverbRef.current!.connect(gainNodeRef.current!);
      
      osc.start();
      harmonicOsc.start();
      
      gainNodeRef.current.gain.setTargetAtTime(0.12 + res * 0.08, ctx.currentTime, 0.1);
    } else {
      setCurrentMode('dark');
      const osc = ctx.createOscillator();
      oscillatorRef.current = osc;
      
      const freq = BASE_FREQUENCY * (1 + res * 0.3);
      osc.frequency.value = Math.max(freq, 60);
      osc.type = 'sawtooth';
      
      distortionRef.current!.curve = createDistortionCurve(Math.abs(res) * 50);
      
      osc.connect(distortionRef.current!);
      distortionRef.current!.connect(gainNodeRef.current!);
      
      const noise = createPinkNoise(ctx);
      noiseNodeRef.current = noise;
      const noiseGain = ctx.createGain();
      noiseGain.gain.value = Math.abs(res) * 0.1;
      noise.connect(noiseGain);
      noiseGain.connect(gainNodeRef.current!);
      noise.start();
      
      osc.start();
      
      gainNodeRef.current.gain.setTargetAtTime(0.1 + Math.abs(res) * 0.05, ctx.currentTime, 0.1);
    }
  }, []);

  const drawWaveform = useCallback(() => {
    if (!canvasRef.current || !analyserRef.current) return;
    
    const canvas = canvasRef.current;
    const ctx = canvas.getContext('2d');
    if (!ctx) return;
    
    const bufferLength = analyserRef.current.frequencyBinCount;
    const dataArray = new Uint8Array(bufferLength);
    analyserRef.current.getByteTimeDomainData(dataArray);
    
    ctx.fillStyle = 'rgba(0, 0, 0, 0.3)';
    ctx.fillRect(0, 0, canvas.width, canvas.height);
    
    const modeColors = {
      celestial: '#fbbf24',
      dark: '#ef4444',
      silence: '#22d3ee'
    };
    
    ctx.lineWidth = 2;
    ctx.strokeStyle = modeColors[currentMode];
    ctx.shadowBlur = 10;
    ctx.shadowColor = modeColors[currentMode];
    
    ctx.beginPath();
    const sliceWidth = canvas.width / bufferLength;
    let x = 0;
    
    for (let i = 0; i < bufferLength; i++) {
      const v = dataArray[i] / 128.0;
      const y = (v * canvas.height) / 2;
      
      if (i === 0) {
        ctx.moveTo(x, y);
      } else {
        ctx.lineTo(x, y);
      }
      x += sliceWidth;
    }
    
    ctx.lineTo(canvas.width, canvas.height / 2);
    ctx.stroke();
    
    setWaveformData(Array.from(dataArray.slice(0, 64)));
    
    animationRef.current = requestAnimationFrame(drawWaveform);
  }, [currentMode]);

  const toggleAudio = async () => {
    if (!isActive) {
      await initAudio();
      setIsActive(true);
      if (audioContextRef.current?.state === 'suspended') {
        await audioContextRef.current.resume();
      }
      updateSound(resonance);
      drawWaveform();
    } else {
      setIsActive(false);
      if (gainNodeRef.current) {
        gainNodeRef.current.gain.setTargetAtTime(0, audioContextRef.current!.currentTime, 0.1);
      }
      cancelAnimationFrame(animationRef.current);
    }
  };

  useEffect(() => {
    if (s0?.resonance !== undefined) {
      setResonance(s0.resonance);
      if (isActive) {
        updateSound(s0.resonance);
      }
    }
  }, [s0, isActive, updateSound]);

  useEffect(() => {
    return () => {
      cancelAnimationFrame(animationRef.current);
      if (oscillatorRef.current) {
        oscillatorRef.current.stop();
      }
      if (harmonicOscRef.current) {
        harmonicOscRef.current.stop();
      }
      if (noiseNodeRef.current) {
        noiseNodeRef.current.stop();
      }
      if (audioContextRef.current) {
        audioContextRef.current.close();
      }
    };
  }, []);

  const getModeLabel = () => {
    switch (currentMode) {
      case 'celestial': return 'CELESTIAL';
      case 'dark': return 'DARK SCI-FI';
      case 'silence': return 'EQUILIBRIO';
    }
  };

  const getModeColor = () => {
    switch (currentMode) {
      case 'celestial': return 'text-amber-400';
      case 'dark': return 'text-red-500';
      case 'silence': return 'text-cyan-400';
    }
  };

  const getFrequency = () => {
    if (Math.abs(resonance) < 0.1) return 'PINK NOISE';
    const freq = BASE_FREQUENCY * (1 + resonance * (resonance > 0 ? 0.5 : 0.3));
    return `${Math.max(freq, 60).toFixed(1)} Hz`;
  };

  return (
    <div className="flex flex-col h-full bg-black/60 p-3 font-mono text-xs" data-testid="quantum-harmonics">
      <div className="flex items-center justify-between mb-3">
        <div className="flex items-center gap-2">
          <Music className="w-4 h-4 text-purple-400" />
          <span className="text-purple-300 text-[10px]">QUANTUM HARMONICS</span>
        </div>
        <div className={`text-[10px] ${getModeColor()}`}>
          {isActive ? getModeLabel() : 'OFFLINE'}
        </div>
      </div>

      <div className="relative flex-1 mb-3 rounded border border-purple-500/30 overflow-hidden bg-black/50">
        <canvas
          ref={canvasRef}
          width={240}
          height={80}
          className="w-full h-full"
        />
        
        {!isActive && (
          <div className="absolute inset-0 flex items-center justify-center bg-black/70">
            <span className="text-purple-500/50 text-[10px]">AUDIO INACTIVO</span>
          </div>
        )}
        
        <div className="absolute bottom-1 left-1 text-[8px] text-purple-400/60">
          {getFrequency()}
        </div>
        <div className="absolute bottom-1 right-1 text-[8px] text-purple-400/60">
          BASE: 432Hz
        </div>
      </div>

      <div className="grid grid-cols-3 gap-2 mb-3 text-[9px]">
        <div className="bg-black/40 rounded p-2 border border-purple-500/20">
          <div className="text-purple-400/60 mb-1">RESONANCIA</div>
          <div className={`font-bold ${resonance > 0 ? 'text-amber-400' : resonance < 0 ? 'text-red-400' : 'text-cyan-400'}`}>
            {resonance > 0 ? '+' : ''}{(resonance * 100).toFixed(0)}%
          </div>
        </div>
        <div className="bg-black/40 rounded p-2 border border-purple-500/20">
          <div className="text-purple-400/60 mb-1">SÍMBOLO</div>
          <div className="font-bold text-purple-300">{s0?.dominant || 'Ø'}</div>
        </div>
        <div className="bg-black/40 rounded p-2 border border-purple-500/20">
          <div className="text-purple-400/60 mb-1">HASH</div>
          <div className="font-bold text-green-400 truncate">{s0?.hash?.slice(0, 6) || '------'}</div>
        </div>
      </div>

      <motion.button
        onClick={toggleAudio}
        whileHover={{ scale: 1.02 }}
        whileTap={{ scale: 0.98 }}
        className={`
          flex items-center justify-center gap-2 py-3 rounded-lg font-bold
          transition-all duration-300
          ${isActive 
            ? 'bg-red-500/20 border-2 border-red-500 text-red-400 hover:bg-red-500/30' 
            : 'bg-purple-500/20 border-2 border-purple-500 text-purple-400 hover:bg-purple-500/30'}
        `}
        data-testid="harmonics-toggle"
      >
        {isActive ? (
          <>
            <VolumeX className="w-5 h-5" />
            <span>SILENCIAR</span>
          </>
        ) : (
          <>
            <Volume2 className="w-5 h-5" />
            <span>ACTIVAR AUDIO</span>
          </>
        )}
      </motion.button>

      <div className="mt-3 flex items-center gap-2">
        <Activity className={`w-3 h-3 ${isActive ? 'text-green-400 animate-pulse' : 'text-gray-600'}`} />
        <div className="flex-1 h-1 bg-black/50 rounded overflow-hidden">
          {isActive && (
            <motion.div
              className={`h-full ${currentMode === 'celestial' ? 'bg-amber-400' : currentMode === 'dark' ? 'bg-red-500' : 'bg-cyan-400'}`}
              animate={{ width: `${Math.abs(resonance) * 100}%` }}
              transition={{ duration: 0.3 }}
            />
          )}
        </div>
        <Waves className={`w-3 h-3 ${isActive ? getModeColor() : 'text-gray-600'}`} />
      </div>

      <div className="mt-2 text-[8px] text-purple-500/40 text-center">
        {isActive 
          ? resonance > 0 
            ? '♪ Frecuencia elevada + Reverb celestial' 
            : resonance < 0 
              ? '♫ Sub-graves + Distorsión oscura'
              : '~ Pink Noise suave (viento)'
          : 'Click para escuchar la resonancia del sistema'}
      </div>
    </div>
  );
}

export default QuantumHarmonics;
