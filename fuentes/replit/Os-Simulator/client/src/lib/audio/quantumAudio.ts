const PENTATONIC_SCALE = [261.63, 293.66, 329.63, 392.00, 440.00, 523.25, 587.33, 659.25];
const TERNARY_MODES = {
  shadow: [220.00, 246.94, 293.66, 329.63, 369.99],
  khaoz: [261.63, 293.66, 329.63, 392.00, 440.00],
  order: [329.63, 369.99, 415.30, 493.88, 554.37]
};

let audioContext: AudioContext | null = null;
let masterGain: GainNode | null = null;
let isPlaying = false;
let sequenceInterval: number | null = null;

export function initAudioContext(): AudioContext {
  if (!audioContext) {
    audioContext = new (window.AudioContext || (window as any).webkitAudioContext)();
    masterGain = audioContext.createGain();
    masterGain.gain.value = 0.3;
    masterGain.connect(audioContext.destination);
  }
  return audioContext;
}

export function getAudioContext(): AudioContext | null {
  return audioContext;
}

export function setMasterVolume(volume: number) {
  if (!masterGain) {
    initAudioContext();
  }
  if (masterGain) {
    masterGain.gain.value = Math.max(0, Math.min(1, volume));
  }
}

export interface QuantumNote {
  frequency: number;
  duration: number;
  spin: number;
  waveform: OscillatorType;
}

export function quantumStateToNote(
  bus: number[],
  entropy: number,
  resonance: { Bio: number; Social: number; Tech: number; Cosmic: number }
): QuantumNote {
  const spin = bus.reduce((a, b) => a + b, 0);
  
  let scale: number[];
  if (spin < 0) {
    scale = TERNARY_MODES.shadow;
  } else if (spin > 0) {
    scale = TERNARY_MODES.order;
  } else {
    scale = TERNARY_MODES.khaoz;
  }
  
  const cosmicIndex = Math.floor((resonance.Cosmic / 100) * (scale.length - 1));
  const baseFreq = scale[Math.max(0, Math.min(cosmicIndex, scale.length - 1))];
  
  const techMod = 1 + (resonance.Tech - 50) / 200;
  const frequency = baseFreq * techMod;
  
  const duration = 0.1 + (1 - entropy / 100) * 0.4;
  
  let waveform: OscillatorType;
  if (resonance.Bio > 60) {
    waveform = 'sine';
  } else if (resonance.Social > 60) {
    waveform = 'triangle';
  } else {
    waveform = 'square';
  }
  
  return { frequency, duration, spin, waveform };
}

export function playNote(note: QuantumNote) {
  if (!audioContext || !masterGain) {
    initAudioContext();
  }
  if (!audioContext || !masterGain) return;
  
  const osc = audioContext.createOscillator();
  const gain = audioContext.createGain();
  
  osc.type = note.waveform;
  osc.frequency.value = note.frequency;
  
  gain.gain.setValueAtTime(0.5, audioContext.currentTime);
  gain.gain.exponentialRampToValueAtTime(0.01, audioContext.currentTime + note.duration);
  
  osc.connect(gain);
  gain.connect(masterGain);
  
  osc.start();
  osc.stop(audioContext.currentTime + note.duration + 0.05);
}

export function playQuantumChord(notes: QuantumNote[]) {
  notes.forEach((note, i) => {
    setTimeout(() => playNote(note), i * 50);
  });
}

export function generateSequence(
  bus: number[],
  entropy: number,
  resonance: { Bio: number; Social: number; Tech: number; Cosmic: number },
  length: number = 8
): QuantumNote[] {
  const notes: QuantumNote[] = [];
  
  for (let i = 0; i < length; i++) {
    const modBus = bus.map((b, j) => {
      const phase = Math.sin((i + j) * Math.PI / 4);
      return Math.round(b + phase) as -1 | 0 | 1;
    });
    
    const modEntropy = entropy + Math.sin(i * Math.PI / 3) * 10;
    
    const note = quantumStateToNote(modBus, modEntropy, resonance);
    notes.push(note);
  }
  
  return notes;
}

export function startQuantumSequence(
  bus: number[],
  entropy: number,
  resonance: { Bio: number; Social: number; Tech: number; Cosmic: number },
  bpm: number = 120
): void {
  stopQuantumSequence();
  
  const sequence = generateSequence(bus, entropy, resonance, 16);
  let index = 0;
  const interval = (60 / bpm) * 1000;
  
  isPlaying = true;
  
  const play = () => {
    if (!isPlaying) return;
    playNote(sequence[index]);
    index = (index + 1) % sequence.length;
  };
  
  play();
  sequenceInterval = window.setInterval(play, interval);
}

export function stopQuantumSequence(): void {
  isPlaying = false;
  if (sequenceInterval) {
    clearInterval(sequenceInterval);
    sequenceInterval = null;
  }
}

export function isSequencePlaying(): boolean {
  return isPlaying;
}
