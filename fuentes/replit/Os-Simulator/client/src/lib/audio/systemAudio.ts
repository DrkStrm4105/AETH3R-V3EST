let audioContext: AudioContext | null = null;
let masterGain: GainNode | null = null;
let droneOscillator: OscillatorNode | null = null;
let droneGain: GainNode | null = null;
let dissonanceOsc: OscillatorNode | null = null;
let dissonanceGain: GainNode | null = null;
let isMuted = true;

export function initSystemAudio(): AudioContext {
  if (!audioContext) {
    audioContext = new (window.AudioContext || (window as any).webkitAudioContext)();
    masterGain = audioContext.createGain();
    masterGain.gain.value = isMuted ? 0 : 0.3;
    masterGain.connect(audioContext.destination);
  }
  return audioContext;
}

export function isMutedState(): boolean {
  return isMuted;
}

export function toggleMute(): boolean {
  isMuted = !isMuted;
  
  if (!audioContext) {
    initSystemAudio();
  }
  
  if (audioContext && audioContext.state === 'suspended') {
    audioContext.resume();
  }
  
  if (masterGain && audioContext) {
    masterGain.gain.setTargetAtTime(
      isMuted ? 0 : 0.3,
      audioContext.currentTime,
      0.1
    );
  }
  return isMuted;
}

export function setMuted(muted: boolean): void {
  isMuted = muted;
  if (masterGain && audioContext) {
    masterGain.gain.setTargetAtTime(
      isMuted ? 0 : 0.3,
      audioContext.currentTime,
      0.1
    );
  }
}

export function updateResonanceDrone(resonance: number, stress: number): void {
  if (!audioContext || !masterGain) {
    initSystemAudio();
  }
  if (!audioContext || !masterGain) return;
  
  // No constant drone - only update frequency if drone already exists from explicit action
  // This prevents the continuous background sound when unmuting
  if (!droneOscillator) {
    return; // Don't create drone automatically
  }

  const baseFreq = 55 + (resonance / 100) * 55;
  droneOscillator.frequency.setTargetAtTime(baseFreq, audioContext.currentTime, 0.5);

  if (resonance > 80 && droneOscillator) {
    droneOscillator.type = 'sine';
    if (droneGain) {
      droneGain.gain.setTargetAtTime(0.2, audioContext.currentTime, 0.3);
    }
  } else if (droneOscillator) {
    droneOscillator.type = 'triangle';
    if (droneGain) {
      droneGain.gain.setTargetAtTime(0.1, audioContext.currentTime, 0.3);
    }
  }

  if (stress > 50) {
    if (!dissonanceOsc) {
      dissonanceOsc = audioContext.createOscillator();
      dissonanceGain = audioContext.createGain();
      
      dissonanceOsc.type = 'sawtooth';
      dissonanceOsc.frequency.value = baseFreq * 1.414;
      dissonanceGain.gain.value = 0;
      
      dissonanceOsc.connect(dissonanceGain);
      dissonanceGain.connect(masterGain);
      dissonanceOsc.start();
    }
    
    const dissonanceLevel = Math.min(0.15, (stress - 50) / 100 * 0.3);
    dissonanceGain!.gain.setTargetAtTime(dissonanceLevel, audioContext.currentTime, 0.3);
    
    const lfoFreq = 2 + (stress / 100) * 8;
    dissonanceOsc.frequency.setTargetAtTime(
      baseFreq * 1.414 + Math.sin(Date.now() / 200) * 20,
      audioContext.currentTime,
      0.1
    );
  } else if (dissonanceGain && audioContext) {
    dissonanceGain.gain.setTargetAtTime(0, audioContext.currentTime, 0.5);
  }
}

export function playForkSound(): void {
  if (!audioContext || !masterGain) {
    initSystemAudio();
  }
  if (!audioContext || !masterGain || isMuted) return;

  const osc = audioContext.createOscillator();
  const gain = audioContext.createGain();
  
  osc.type = 'square';
  osc.frequency.value = 880;
  
  gain.gain.setValueAtTime(0.25, audioContext.currentTime);
  gain.gain.exponentialRampToValueAtTime(0.01, audioContext.currentTime + 0.15);
  
  osc.connect(gain);
  gain.connect(masterGain);
  
  osc.start();
  osc.frequency.exponentialRampToValueAtTime(1760, audioContext.currentTime + 0.08);
  osc.stop(audioContext.currentTime + 0.2);
}

export function playReturnNodeSound(): void {
  if (!audioContext || !masterGain) {
    initSystemAudio();
  }
  if (!audioContext || !masterGain || isMuted) return;

  const fundamental = 110;
  const harmonics = [1, 2, 3, 4.5, 6];
  
  harmonics.forEach((harmonic, i) => {
    const osc = audioContext!.createOscillator();
    const gain = audioContext!.createGain();
    
    osc.type = 'sine';
    osc.frequency.value = fundamental * harmonic;
    
    const vol = 0.15 / (i + 1);
    gain.gain.setValueAtTime(vol, audioContext!.currentTime);
    gain.gain.exponentialRampToValueAtTime(0.001, audioContext!.currentTime + 2);
    
    osc.connect(gain);
    gain.connect(masterGain!);
    
    osc.start(audioContext!.currentTime + i * 0.02);
    osc.stop(audioContext!.currentTime + 2.5);
  });
}

export function playGlitchSound(): void {
  if (!audioContext || !masterGain) {
    initSystemAudio();
  }
  if (!audioContext || !masterGain || isMuted) return;

  const bufferSize = audioContext.sampleRate * 0.3;
  const buffer = audioContext.createBuffer(1, bufferSize, audioContext.sampleRate);
  const data = buffer.getChannelData(0);
  
  for (let i = 0; i < bufferSize; i++) {
    if (Math.random() > 0.7) {
      data[i] = (Math.random() * 2 - 1) * Math.exp(-i / (bufferSize * 0.3));
    } else {
      data[i] = 0;
    }
  }
  
  const noise = audioContext.createBufferSource();
  const gain = audioContext.createGain();
  const filter = audioContext.createBiquadFilter();
  
  noise.buffer = buffer;
  filter.type = 'highpass';
  filter.frequency.value = 2000;
  
  gain.gain.setValueAtTime(0.4, audioContext.currentTime);
  gain.gain.exponentialRampToValueAtTime(0.01, audioContext.currentTime + 0.25);
  
  noise.connect(filter);
  filter.connect(gain);
  gain.connect(masterGain);
  
  noise.start();
}

export function playAnnihilationSound(): void {
  if (!audioContext || !masterGain) {
    initSystemAudio();
  }
  if (!audioContext || !masterGain || isMuted) return;

  const osc1 = audioContext.createOscillator();
  const osc2 = audioContext.createOscillator();
  const gain = audioContext.createGain();
  
  osc1.type = 'sawtooth';
  osc2.type = 'sawtooth';
  osc1.frequency.value = 440;
  osc2.frequency.value = 445;
  
  gain.gain.setValueAtTime(0.2, audioContext.currentTime);
  gain.gain.exponentialRampToValueAtTime(0.001, audioContext.currentTime + 0.5);
  
  osc1.connect(gain);
  osc2.connect(gain);
  gain.connect(masterGain);
  
  osc1.start();
  osc2.start();
  
  osc1.frequency.exponentialRampToValueAtTime(55, audioContext.currentTime + 0.4);
  osc2.frequency.exponentialRampToValueAtTime(52, audioContext.currentTime + 0.4);
  
  osc1.stop(audioContext.currentTime + 0.6);
  osc2.stop(audioContext.currentTime + 0.6);
}

export function stopDrone(): void {
  if (droneOscillator) {
    droneOscillator.stop();
    droneOscillator = null;
  }
  if (dissonanceOsc) {
    dissonanceOsc.stop();
    dissonanceOsc = null;
  }
}

export function cleanup(): void {
  stopDrone();
  if (audioContext) {
    audioContext.close();
    audioContext = null;
    masterGain = null;
  }
}

let speechEnabled = false;
let systemVoice: SpeechSynthesisVoice | null = null;
let voicesLoaded = false;

interface SystemState {
  resonance?: number;
  entropy?: number;
  stress?: number;
  glitch?: boolean;
  annihilation?: boolean;
}

let currentSystemState: SystemState = {};

const PREFERRED_VOICES = [
  'google uk english female',
  'microsoft sophia',
  'microsoft zira',
  'google español',
  'monica',
  'paulina',
  'samantha',
  'karen',
  'daniel',
  'alex',
];

function scoreVoice(voice: SpeechSynthesisVoice): number {
  const name = voice.name.toLowerCase();
  const lang = voice.lang.toLowerCase();
  
  for (let i = 0; i < PREFERRED_VOICES.length; i++) {
    if (name.includes(PREFERRED_VOICES[i])) {
      return 100 - i;
    }
  }
  
  if (name.includes('female') || name.includes('woman')) return 50;
  if (name.includes('google')) return 45;
  if (name.includes('microsoft')) return 40;
  if (lang.startsWith('es')) return 35;
  if (lang.startsWith('en')) return 30;
  if (!name.includes('assistant') && !name.includes('siri')) return 20;
  
  return 10;
}

function selectBestVoice(voices: SpeechSynthesisVoice[]): SpeechSynthesisVoice | null {
  if (!voices.length) return null;
  
  const scored = voices.map(v => ({ voice: v, score: scoreVoice(v) }));
  scored.sort((a, b) => b.score - a.score);
  
  return scored[0]?.voice || voices[0];
}

export function getAvailableVoices(): SpeechSynthesisVoice[] {
  if (!('speechSynthesis' in window)) return [];
  return window.speechSynthesis.getVoices();
}

export function initSpeech(): void {
  if (!('speechSynthesis' in window)) return;
  
  speechEnabled = true;
  
  const loadVoices = () => {
    const voices = window.speechSynthesis.getVoices();
    if (voices.length > 0) {
      systemVoice = selectBestVoice(voices);
      voicesLoaded = true;
      console.log('[VOZ] Seleccionada:', systemVoice?.name || 'default');
    }
  };
  
  loadVoices();
  
  window.speechSynthesis.onvoiceschanged = loadVoices;
}

export function updateVoiceState(state: SystemState): void {
  currentSystemState = { ...currentSystemState, ...state };
}

function calculateVoiceParams(state: SystemState): { pitch: number; rate: number } {
  const resonance = state.resonance ?? 50;
  const entropy = state.entropy ?? 0;
  const stress = state.stress ?? 0;
  const glitch = state.glitch ?? false;
  const annihilation = state.annihilation ?? false;
  
  if (annihilation) {
    return {
      pitch: Math.random() > 0.5 ? 0.5 : 1.5,
      rate: 0.7
    };
  }
  
  if (glitch || entropy > 80) {
    return {
      pitch: 1.1 + (Math.random() * 0.3),
      rate: 1.2 + (Math.random() * 0.2)
    };
  }
  
  if (entropy > 70) {
    return {
      pitch: 1.0 + (Math.random() * 0.2),
      rate: 1.15 + (entropy / 500)
    };
  }
  
  if (resonance > 60) {
    const zenFactor = (resonance - 60) / 40;
    return {
      pitch: 0.9 - (zenFactor * 0.1),
      rate: 0.9 - (zenFactor * 0.05)
    };
  }
  
  if (stress > 60) {
    return {
      pitch: 0.95 + (stress / 200),
      rate: 1.0 + (stress / 150)
    };
  }
  
  return { pitch: 0.95, rate: 0.95 };
}

export function speakLog(text: string, state?: SystemState): void {
  if (!speechEnabled || isMuted || !('speechSynthesis' in window)) return;
  
  const shouldSpeak = 
    text.includes('[ORÁCULO]') ||
    text.includes('[GENESIS]') ||
    text.includes('[GENESIS:') ||
    text.includes('🧬') ||
    text.includes('[CRITICAL]') ||
    text.includes('[ALERT]') ||
    text.includes('[QML') ||
    text.startsWith('⚠');
  
  if (!shouldSpeak) return;
  
  window.speechSynthesis.cancel();
  
  const cleanText = text
    .replace(/\[.*?\]/g, '')
    .replace(/🧬/g, 'Genesis')
    .replace(/⚠/g, 'Alerta')
    .replace(/[^\w\sáéíóúñ.,!?'-]/gi, '')
    .trim()
    .slice(0, 250);
  
  if (!cleanText) return;
  
  const effectiveState = state || currentSystemState;
  const { pitch, rate } = calculateVoiceParams(effectiveState);
  
  const isAnnihilation = effectiveState.annihilation;
  
  if (isAnnihilation) {
    const words = cleanText.split(' ');
    words.forEach((word, i) => {
      setTimeout(() => {
        if (isMuted) return;
        
        const wordUtterance = new SpeechSynthesisUtterance(word);
        wordUtterance.pitch = i % 2 === 0 ? 0.4 : 1.6;
        wordUtterance.rate = 0.6;
        wordUtterance.volume = 0.8;
        
        if (systemVoice) {
          wordUtterance.voice = systemVoice;
        }
        
        window.speechSynthesis.speak(wordUtterance);
      }, i * 400);
    });
    return;
  }
  
  const utterance = new SpeechSynthesisUtterance(cleanText);
  utterance.rate = Math.max(0.5, Math.min(2.0, rate));
  utterance.pitch = Math.max(0.1, Math.min(2.0, pitch));
  utterance.volume = 0.75;
  
  if (systemVoice) {
    utterance.voice = systemVoice;
  }
  
  window.speechSynthesis.speak(utterance);
}

export function speakDirect(text: string, options?: { pitch?: number; rate?: number; volume?: number }): void {
  if (!speechEnabled || isMuted || !('speechSynthesis' in window)) return;
  
  window.speechSynthesis.cancel();
  
  const utterance = new SpeechSynthesisUtterance(text);
  utterance.pitch = options?.pitch ?? 0.95;
  utterance.rate = options?.rate ?? 0.95;
  utterance.volume = options?.volume ?? 0.75;
  
  if (systemVoice) {
    utterance.voice = systemVoice;
  }
  
  window.speechSynthesis.speak(utterance);
}

export function cancelSpeech(): void {
  if ('speechSynthesis' in window) {
    window.speechSynthesis.cancel();
  }
}

export function isSpeechEnabled(): boolean {
  return speechEnabled && !isMuted;
}

export function getSelectedVoice(): string {
  return systemVoice?.name || 'default';
}

initSpeech();
