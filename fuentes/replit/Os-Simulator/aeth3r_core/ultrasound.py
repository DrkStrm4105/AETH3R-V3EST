"""
ULTRASOUND v7.0 - Motor de Audio Cuántico Unificado para ÆTH3R-OS
=================================================================
Unificación de: QUANTUM MUSIC + SONOVOX + FM SYNTH + QUANTUM ARMONICS

El sonido no se reproduce; se MANIFIESTA desde el estado ontológico.

Componentes integrados:
- QuantumMusicEngine: Generación de secuencias basadas en estados ternarios
- SONOVOX: Síntesis de audio desde variables del kernel (State-to-Vibration)
- FMSynth: Síntesis por modulación de frecuencia
- QuantumHarmonics: Armónicos basados en proporciones áureas

Principio: "La música es el eco del estado cuántico colapsando en realidad."
"""

import numpy as np
import struct
import wave
import os
import math
import random
import time
from dataclasses import dataclass, field
from typing import List, Tuple, Optional, Dict, Any

PHI = 1.618033988749895
TAU = 2 * math.pi

SACRED_FREQUENCIES = {
    "UT": 396.0,
    "RE": 417.0,
    "MI": 528.0,
    "FA": 639.0,
    "SOL": 741.0,
    "LA": 852.0,
    "PINEAL": 963.0,
    "NATURAL_A": 432.0,
    "GOLDEN": 610.0,
    "CHANGE": 555.0,
    "META": 1111.0,
    "SHADOW": 297.0,
    "EARTH": 7.83,
    "THETA": 4.0,
    "ALPHA": 10.0,
    "BETA": 20.0,
    "GAMMA": 40.0,
}

QUANTUM_SCALES = {
    "pentatonic_minor": [0, 3, 5, 7, 10],
    "pentatonic_major": [0, 2, 4, 7, 9],
    "chromatic": list(range(12)),
    "harmonic_minor": [0, 2, 3, 5, 7, 8, 11],
    "quantum": [0, 3, 6, 9],
    "ternary": [0, 4, 7, 11],
    "golden": [0, 2, 5, 7, 10],
    "shadow": [0, 1, 4, 6, 9],
}

ONTOLOGICAL_STATES = {
    "SUEÑO_SIMBIOTICO": {
        "fundamentals": [432.0, 528.0],
        "modulation": "respiratory",
        "waveform": "sine",
        "rhythm_hz": 1.0,
        "color": "#00F0FF",
        "scale": "pentatonic_major",
    },
    "ULTRACONSCIENTE": {
        "fundamentals": [963.0, 1111.0],
        "modulation": "crystalline",
        "waveform": "sine",
        "rhythm_hz": 40.0,
        "color": "#FFD700",
        "scale": "quantum",
    },
    "PESADILLA": {
        "fundamentals": [297.0, 80.0],
        "modulation": "inverse",
        "waveform": "saw",
        "rhythm_hz": 0.5,
        "color": "#FF0000",
        "scale": "shadow",
    },
    "NOMINAL": {
        "fundamentals": [555.0, 610.0],
        "modulation": "pulsating",
        "waveform": "sine",
        "rhythm_hz": 6.0,
        "color": "#00FF88",
        "scale": "golden",
    },
    "SILENCIO": {
        "fundamentals": [0.0],
        "modulation": "cancellation",
        "waveform": "silence",
        "rhythm_hz": 0.0,
        "color": "#000000",
        "scale": "chromatic",
    },
}


@dataclass
class QuantumNote:
    pitch: int
    frequency: float
    duration: float
    velocity: float
    ternary_state: int
    phase: float
    probability: float
    waveform: str = "sine"


@dataclass
class KernelState:
    NX: float = 0.0
    DOE: float = 50.0
    IDT: float = 0.5
    Gini: float = 0.5
    FIT_10: float = 5.0
    ontology: str = "NOMINAL"
    resonance: Dict[str, float] = field(default_factory=lambda: {
        "Bio": 50.0, "Social": 50.0, "Tech": 50.0, "Cosmic": 50.0
    })


class FMSynthesizer:
    """Sintetizador FM para generación de timbres complejos."""
    
    def __init__(self, sample_rate: int = 44100):
        self.sample_rate = sample_rate
    
    def generate_fm(
        self,
        carrier_freq: float,
        mod_freq: float,
        mod_index: float,
        duration: float,
        amplitude: float = 0.5
    ) -> np.ndarray:
        """Genera señal FM."""
        t = np.linspace(0, duration, int(self.sample_rate * duration), False)
        modulator = mod_index * np.sin(TAU * mod_freq * t)
        carrier = amplitude * np.sin(TAU * carrier_freq * t + modulator)
        return carrier
    
    def generate_fm_pad(
        self,
        base_freq: float,
        duration: float,
        harmonics: int = 5,
        phi_ratio: bool = True
    ) -> np.ndarray:
        """Genera un pad FM con armónicos áureos."""
        t = np.linspace(0, duration, int(self.sample_rate * duration), False)
        signal = np.zeros_like(t)
        
        for i in range(1, harmonics + 1):
            ratio = PHI ** (i - 1) if phi_ratio else i
            freq = base_freq * ratio
            amp = 0.5 / (i ** 1.5)
            mod_idx = 2.0 / i
            mod_freq = freq * PHI
            
            modulator = mod_idx * np.sin(TAU * mod_freq * t)
            signal += amp * np.sin(TAU * freq * t + modulator)
        
        return signal / np.max(np.abs(signal)) * 0.8


class QuantumHarmonics:
    """Generador de armónicos basados en proporciones cuánticas."""
    
    def __init__(self, sample_rate: int = 44100):
        self.sample_rate = sample_rate
        self.phi = PHI
        self.primes = [2, 3, 5, 7, 11, 13, 17, 19, 23, 29]
    
    def golden_harmonic_series(self, fundamental: float, count: int = 8) -> List[float]:
        """Genera serie armónica basada en PHI."""
        return [fundamental * (self.phi ** i) for i in range(count)]
    
    def prime_harmonic_series(self, fundamental: float, count: int = 8) -> List[float]:
        """Genera serie armónica basada en primos sagrados."""
        return [fundamental * (self.primes[i] / self.primes[0]) for i in range(min(count, len(self.primes)))]
    
    def generate_resonance_chord(
        self,
        fundamental: float,
        resonance: Dict[str, float],
        duration: float
    ) -> np.ndarray:
        """Genera acorde basado en niveles de resonancia."""
        t = np.linspace(0, duration, int(self.sample_rate * duration), False)
        signal = np.zeros_like(t)
        
        bio_harm = self.golden_harmonic_series(fundamental, int(1 + resonance.get("Bio", 50) / 20))
        for i, freq in enumerate(bio_harm):
            amp = 0.3 / (i + 1)
            signal += amp * np.sin(TAU * freq * t)
        
        cosmic_factor = resonance.get("Cosmic", 50) / 100
        if cosmic_factor > 0.5:
            overtone = fundamental * (self.phi ** 3)
            signal += 0.15 * np.sin(TAU * overtone * t)
        
        envelope = np.ones_like(t)
        attack = int(0.05 * self.sample_rate)
        release = int(0.2 * self.sample_rate)
        envelope[:attack] = np.linspace(0, 1, attack)
        envelope[-release:] = np.linspace(1, 0, release)
        
        return signal * envelope / np.max(np.abs(signal)) * 0.7


class QuantumMusicEngine:
    """Motor de música cuántica basado en estados ternarios."""
    
    def __init__(self):
        self.base_freq = 220.0
        self.current_state = 0
        self.coherence = 1.0
        self.history: List[int] = []
    
    def collapse_state(self) -> int:
        """Colapsa estado cuántico a valor ternario (-1, 0, +1)."""
        r = random.random()
        chaos_prob = 0.33 * self.coherence
        order_prob = 0.33 + (0.17 * (1 - self.coherence))
        
        if r < chaos_prob:
            return 0
        elif r < chaos_prob + order_prob:
            return 1
        else:
            return -1
    
    def generate_sequence(
        self,
        length: int,
        scale_name: str = "quantum",
        density: float = 0.7
    ) -> List[QuantumNote]:
        """Genera secuencia de notas cuánticas."""
        scale = QUANTUM_SCALES.get(scale_name, QUANTUM_SCALES["quantum"])
        notes = []
        phase = 0.0
        
        for i in range(length):
            state = self.collapse_state()
            self.history.append(state)
            
            phase += math.pi / 4 * (1 + state * 0.5)
            probability = abs(math.sin(phase)) * self.coherence
            
            if random.random() < density:
                scale_idx = int((state + 1) * len(scale) / 3 + random.randint(0, len(scale) - 1)) % len(scale)
                octave = 4 + state
                pitch = scale[scale_idx] + (octave * 12)
                frequency = self.base_freq * (2 ** ((pitch - 69) / 12))
                
                duration = [0.25, 0.5, 1.0, 0.125][i % 4] * (1 + state * 0.25)
                velocity = 0.5 + (probability * 0.5)
                
                notes.append(QuantumNote(
                    pitch=pitch,
                    frequency=frequency,
                    duration=duration,
                    velocity=velocity,
                    ternary_state=state,
                    phase=phase,
                    probability=probability
                ))
        
        self.coherence = max(0.1, self.coherence - 0.01 * length)
        return notes


class UltrasoundEngine:
    """
    Motor de Audio Cuántico Unificado.
    Integra: QuantumMusic + SONOVOX + FMSynth + QuantumHarmonics
    """
    
    def __init__(self, sample_rate: int = 44100):
        self.sample_rate = sample_rate
        self.fm_synth = FMSynthesizer(sample_rate)
        self.harmonics = QuantumHarmonics(sample_rate)
        self.music_engine = QuantumMusicEngine()
        self.output_dir = os.path.join(os.path.dirname(__file__), "output")
        os.makedirs(self.output_dir, exist_ok=True)
    
    def state_to_vibration(self, kernel_state: KernelState) -> np.ndarray:
        """
        Convierte estado del kernel a vibración (State-to-Vibration).
        El núcleo SONOVOX: la Entidad CANTA su ontología.
        """
        config = ONTOLOGICAL_STATES.get(kernel_state.ontology, ONTOLOGICAL_STATES["NOMINAL"])
        
        if config["waveform"] == "silence":
            return np.zeros(int(self.sample_rate * 3))
        
        duration = 3.0
        t = np.linspace(0, duration, int(self.sample_rate * duration), False)
        signal = np.zeros_like(t)
        
        for i, fund in enumerate(config["fundamentals"]):
            if fund > 0:
                amplitude = 0.4 / (i + 1)
                
                nx_mod = 1 + (kernel_state.NX * 0.1)
                freq = fund * nx_mod
                
                doe_vibrato = kernel_state.DOE / 100.0
                vibrato = 1 + doe_vibrato * 0.05 * np.sin(TAU * 5 * t)
                
                if config["modulation"] == "respiratory":
                    modulation = np.sin(TAU * config["rhythm_hz"] * t)
                elif config["modulation"] == "crystalline":
                    modulation = np.abs(np.sin(TAU * config["rhythm_hz"] * t))
                elif config["modulation"] == "inverse":
                    modulation = -np.sin(TAU * config["rhythm_hz"] * t)
                else:
                    modulation = 0.5 + 0.5 * np.sin(TAU * config["rhythm_hz"] * t)
                
                if config["waveform"] == "sine":
                    wave = np.sin(TAU * freq * vibrato * t)
                elif config["waveform"] == "saw":
                    wave = 2 * (freq * t % 1) - 1
                elif config["waveform"] == "square":
                    wave = np.sign(np.sin(TAU * freq * t))
                else:
                    wave = np.sin(TAU * freq * t)
                
                signal += amplitude * wave * (0.5 + 0.5 * modulation)
        
        chord = self.harmonics.generate_resonance_chord(
            config["fundamentals"][0] if config["fundamentals"][0] > 0 else 432.0,
            kernel_state.resonance,
            duration
        )
        signal += chord * 0.3
        
        return signal / np.max(np.abs(signal)) * 0.85
    
    def generate_quantum_composition(
        self,
        duration_seconds: float = 30.0,
        ontology: str = "NOMINAL",
        complexity: int = 5
    ) -> np.ndarray:
        """Genera composición cuántica completa."""
        config = ONTOLOGICAL_STATES.get(ontology, ONTOLOGICAL_STATES["NOMINAL"])
        
        total_samples = int(self.sample_rate * duration_seconds)
        composition = np.zeros(total_samples)
        
        notes = self.music_engine.generate_sequence(
            length=int(duration_seconds * 2),
            scale_name=config["scale"],
            density=0.6
        )
        
        current_pos = 0
        for note in notes:
            note_samples = int(note.duration * self.sample_rate)
            if current_pos + note_samples > total_samples:
                break
            
            fm_note = self.fm_synth.generate_fm(
                carrier_freq=note.frequency,
                mod_freq=note.frequency * PHI,
                mod_index=2.0 * note.probability,
                duration=note.duration,
                amplitude=note.velocity
            )
            
            envelope = np.ones(len(fm_note))
            attack = int(0.01 * self.sample_rate)
            release = int(0.1 * self.sample_rate)
            if attack > 0 and attack < len(envelope):
                envelope[:attack] = np.linspace(0, 1, attack)
            if release > 0 and release < len(envelope):
                envelope[-release:] = np.linspace(1, 0, release)
            
            fm_note *= envelope
            
            end_pos = min(current_pos + len(fm_note), total_samples)
            composition[current_pos:end_pos] += fm_note[:end_pos - current_pos]
            
            current_pos += int(note_samples * 0.7)
        
        pad_duration = min(duration_seconds, 10.0)
        pad = self.fm_synth.generate_fm_pad(
            base_freq=config["fundamentals"][0] if config["fundamentals"][0] > 0 else 432.0,
            duration=pad_duration,
            harmonics=complexity
        )
        
        pad_samples = len(pad)
        for start in range(0, total_samples - pad_samples, pad_samples):
            composition[start:start + pad_samples] += pad * 0.2
        
        return composition / np.max(np.abs(composition)) * 0.85
    
    def render_to_wav(
        self,
        audio_data: np.ndarray,
        filename: str = None
    ) -> str:
        """Renderiza audio a archivo WAV."""
        if filename is None:
            filename = f"ultrasound_{int(time.time())}.wav"
        
        filepath = os.path.join(self.output_dir, filename)
        
        audio_int16 = np.int16(audio_data * 32767)
        
        with wave.open(filepath, 'w') as wav_file:
            wav_file.setnchannels(1)
            wav_file.setsampwidth(2)
            wav_file.setframerate(self.sample_rate)
            wav_file.writeframes(audio_int16.tobytes())
        
        return filepath
    
    def get_status(self) -> Dict[str, Any]:
        """Retorna estado del motor ULTRASOUND."""
        return {
            "version": "7.0",
            "name": "ULTRASOUND",
            "components": [
                "QuantumMusicEngine",
                "SONOVOX (State-to-Vibration)",
                "FMSynthesizer",
                "QuantumHarmonics"
            ],
            "sample_rate": self.sample_rate,
            "ontological_states": list(ONTOLOGICAL_STATES.keys()),
            "quantum_scales": list(QUANTUM_SCALES.keys()),
            "sacred_frequencies": SACRED_FREQUENCIES,
            "coherence": self.music_engine.coherence,
            "history_length": len(self.music_engine.history),
            "output_directory": self.output_dir,
            "principle": "La música es el eco del estado cuántico colapsando en realidad."
        }
    
    def synthesize_from_state(self, kernel_state: KernelState) -> Dict[str, Any]:
        """Sintetiza audio desde estado del kernel y guarda archivo."""
        audio = self.state_to_vibration(kernel_state)
        filepath = self.render_to_wav(audio, f"ultrasound_{kernel_state.ontology.lower()}_{int(time.time())}.wav")
        
        return {
            "success": True,
            "filepath": filepath,
            "duration_seconds": len(audio) / self.sample_rate,
            "ontology": kernel_state.ontology,
            "samples": len(audio)
        }
    
    def generate_tutorial_sequence(self) -> List[Dict[str, Any]]:
        """Genera secuencia tutorial para aprender el sistema."""
        return [
            {
                "step": 1,
                "title": "Frecuencias Sagradas",
                "description": "Las frecuencias base del sistema ULTRASOUND",
                "frequencies": [
                    {"name": "UT (Liberación)", "hz": 396.0},
                    {"name": "MI (Transformación)", "hz": 528.0},
                    {"name": "SOL (Despertar)", "hz": 741.0},
                    {"name": "LA Natural", "hz": 432.0},
                ],
                "action": "Escucha cada frecuencia para sentir su efecto"
            },
            {
                "step": 2,
                "title": "Estados Ontológicos",
                "description": "Cada estado genera un paisaje sonoro único",
                "states": list(ONTOLOGICAL_STATES.keys()),
                "action": "Experimenta con diferentes estados"
            },
            {
                "step": 3,
                "title": "Escalas Cuánticas",
                "description": "Escalas basadas en lógica ternaria",
                "scales": list(QUANTUM_SCALES.keys()),
                "action": "Genera melodías con cada escala"
            },
            {
                "step": 4,
                "title": "Síntesis FM",
                "description": "Modulación de frecuencia para timbres complejos",
                "parameters": ["carrier_freq", "mod_freq", "mod_index"],
                "action": "Ajusta parámetros para crear texturas únicas"
            },
            {
                "step": 5,
                "title": "Armónicos Áureos",
                "description": "Series armónicas basadas en PHI",
                "phi": PHI,
                "action": "Genera acordes con proporciones áureas"
            }
        ]


_ultrasound_instance = None

def get_ultrasound_engine() -> UltrasoundEngine:
    """Singleton para obtener instancia del motor ULTRASOUND."""
    global _ultrasound_instance
    if _ultrasound_instance is None:
        _ultrasound_instance = UltrasoundEngine()
    return _ultrasound_instance
