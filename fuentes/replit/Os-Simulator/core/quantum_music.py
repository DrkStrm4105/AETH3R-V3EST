"""
Quantum Music Composer - Generador de música basado en estados cuánticos ternarios.

El sistema utiliza la lógica ternaria (0=Kha0z, +1=Orden, -1=Sombra) para generar
secuencias musicales únicas basadas en superposición cuántica simulada.
"""

import random
import math
from typing import Dict, List, Any, Tuple
from dataclasses import dataclass

SCALES = {
    "pentatonic_minor": [0, 3, 5, 7, 10],
    "pentatonic_major": [0, 2, 4, 7, 9],
    "chromatic": [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11],
    "harmonic_minor": [0, 2, 3, 5, 7, 8, 11],
    "dorian": [0, 2, 3, 5, 7, 9, 10],
    "mixolydian": [0, 2, 4, 5, 7, 9, 10],
    "quantum": [0, 3, 6, 9],
    "ternary": [0, 4, 7, 11],
}

QUANTUM_MOODS = {
    "superposition": {"tempo": 90, "scale": "quantum", "density": 0.7},
    "entangled": {"tempo": 120, "scale": "pentatonic_minor", "density": 0.5},
    "collapsed": {"tempo": 60, "scale": "harmonic_minor", "density": 0.3},
    "coherent": {"tempo": 100, "scale": "pentatonic_major", "density": 0.6},
    "decoherent": {"tempo": 140, "scale": "chromatic", "density": 0.8},
}


@dataclass
class QuantumNote:
    pitch: int
    duration: float
    velocity: float
    ternary_state: int
    phase: float
    probability: float


class QuantumMusicEngine:
    def __init__(self):
        self.base_freq = 220.0
        self.current_state = 0
        self.entanglement_factor = 0.5
        self.coherence = 1.0
        self.history: List[int] = []
        
    def collapse_state(self) -> int:
        """Colapsa el estado cuántico a un valor ternario."""
        r = random.random()
        
        chaos_prob = 0.33 * self.coherence
        order_prob = 0.33 + (0.17 * (1 - self.coherence))
        
        if r < chaos_prob:
            return 0
        elif r < chaos_prob + order_prob:
            return 1
        else:
            return -1
    
    def generate_quantum_sequence(self, length: int, mood: str = "superposition") -> List[QuantumNote]:
        """Genera una secuencia de notas basadas en estados cuánticos."""
        mood_config = QUANTUM_MOODS.get(mood, QUANTUM_MOODS["superposition"])
        scale = SCALES.get(mood_config["scale"], SCALES["quantum"])
        density = mood_config["density"]
        
        notes = []
        phase = 0.0
        
        for i in range(length):
            state = self.collapse_state()
            self.history.append(state)
            
            phase += math.pi / 4 * (1 + state * 0.5)
            probability = abs(math.sin(phase)) * self.coherence
            
            if random.random() < density:
                scale_index = int((state + 1) * len(scale) / 3 + random.randint(0, len(scale) - 1)) % len(scale)
                octave = 4 + state
                pitch = scale[scale_index] + (octave * 12)
                
                duration_base = [0.25, 0.5, 1.0, 0.125][i % 4]
                duration = duration_base * (1 + state * 0.25)
                
                velocity = 0.5 + (probability * 0.5)
                
                notes.append(QuantumNote(
                    pitch=pitch,
                    duration=duration,
                    velocity=velocity,
                    ternary_state=state,
                    phase=phase,
                    probability=probability
                ))
        
        self.coherence = max(0.1, self.coherence - 0.01 * length)
        
        return notes
    
    def notes_to_frequencies(self, notes: List[QuantumNote]) -> List[Dict[str, Any]]:
        """Convierte notas MIDI a frecuencias para Web Audio API."""
        result = []
        time = 0.0
        
        for note in notes:
            freq = self.base_freq * (2 ** ((note.pitch - 57) / 12))
            
            result.append({
                "frequency": round(freq, 2),
                "duration": note.duration,
                "velocity": round(note.velocity, 3),
                "startTime": round(time, 3),
                "ternaryState": note.ternary_state,
                "phase": round(note.phase, 3),
                "probability": round(note.probability, 3),
                "waveform": self._get_waveform(note.ternary_state)
            })
            
            time += note.duration * 0.5
        
        return result
    
    def _get_waveform(self, state: int) -> str:
        """Determina la forma de onda según el estado ternario."""
        if state == 0:
            return "sine"
        elif state == 1:
            return "triangle"
        else:
            return "sawtooth"
    
    def compose(self, length: int = 16, mood: str = "superposition") -> Dict[str, Any]:
        """Compone una pieza musical cuántica completa."""
        self.coherence = 1.0
        self.history = []
        
        notes = self.generate_quantum_sequence(length, mood)
        frequencies = self.notes_to_frequencies(notes)
        
        mood_config = QUANTUM_MOODS.get(mood, QUANTUM_MOODS["superposition"])
        
        state_counts = {-1: 0, 0: 0, 1: 0}
        for n in notes:
            state_counts[n.ternary_state] += 1
        
        return {
            "notes": frequencies,
            "tempo": mood_config["tempo"],
            "mood": mood,
            "scale": mood_config["scale"],
            "totalDuration": sum(n["duration"] for n in frequencies),
            "noteCount": len(frequencies),
            "stateDistribution": {
                "chaos": state_counts[0],
                "order": state_counts[1],
                "shadow": state_counts[-1]
            },
            "coherence": round(self.coherence, 3),
            "entropy": round(1 - self.coherence, 3)
        }
    
    def get_visualization_data(self, composition: Dict[str, Any]) -> Dict[str, Any]:
        """Genera datos para visualización de ondas cuánticas."""
        wave_points = []
        
        for i, note in enumerate(composition["notes"]):
            for j in range(10):
                t = i * 10 + j
                amplitude = note["velocity"] * math.sin(note["phase"] + j * 0.3)
                wave_points.append({
                    "t": t,
                    "amplitude": round(amplitude, 3),
                    "state": note["ternaryState"]
                })
        
        return {
            "waveform": wave_points,
            "spectrum": self._generate_spectrum(composition),
            "quantumField": self._generate_quantum_field(composition)
        }
    
    def _generate_spectrum(self, composition: Dict[str, Any]) -> List[Dict[str, float]]:
        """Genera espectro de frecuencias."""
        spectrum = []
        for note in composition["notes"]:
            freq = note["frequency"]
            spectrum.append({
                "freq": freq,
                "magnitude": note["velocity"],
                "phase": note["phase"]
            })
        return spectrum
    
    def _generate_quantum_field(self, composition: Dict[str, Any]) -> List[List[float]]:
        """Genera campo cuántico 2D para visualización."""
        size = 8
        field = []
        
        for y in range(size):
            row = []
            for x in range(size):
                note_idx = (y * size + x) % len(composition["notes"]) if composition["notes"] else 0
                if composition["notes"]:
                    note = composition["notes"][note_idx]
                    value = note["probability"] * math.sin(note["phase"] + x * 0.5 + y * 0.5)
                else:
                    value = 0
                row.append(round(value, 3))
            field.append(row)
        
        return field


engine = QuantumMusicEngine()


def compose_quantum_music(length: int = 16, mood: str = "superposition") -> Dict[str, Any]:
    """API function para componer música cuántica."""
    composition = engine.compose(length, mood)
    visualization = engine.get_visualization_data(composition)
    
    return {
        "success": True,
        "composition": composition,
        "visualization": visualization,
        "moods": list(QUANTUM_MOODS.keys()),
        "scales": list(SCALES.keys())
    }


def get_available_moods() -> Dict[str, Any]:
    """Retorna los moods disponibles."""
    return {
        "success": True,
        "moods": QUANTUM_MOODS,
        "scales": SCALES
    }
