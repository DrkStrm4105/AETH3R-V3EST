"""
L2 LANGUAGE - GLYPH ENGINE
==========================
Motor generador de glifos basado en trayectorias conversacionales.
Sintetiza símbolos emergentes desde el flujo de datos.
"""

import hashlib
import math
import time
from dataclasses import dataclass
from typing import List, Dict, Tuple, Optional
import sys
sys.path.insert(0, '.')

try:
    from aeth3r_core.constants import SACRED_GLYPHS, PHI, SACRED_FREQUENCIES
except ImportError:
    SACRED_GLYPHS = {'ORIGIN': '\ue000', 'VOID': '\ue002'}
    PHI = 1.618033988749895
    SACRED_FREQUENCIES = {'DNA': 528.0, 'HARMONY': 432.0}


@dataclass
class Glyph:
    code_point: int
    character: str
    context_hash: str
    resonance: float
    emotion: str
    timestamp: float
    trajectory: List[Tuple[float, float]]
    
    def __str__(self):
        return f"U+{self.code_point:04X}"


class GlyphEngine:
    EMOTION_MAP = {
        'joy': {'base_freq': 528.0, 'offset_range': (0, 1000)},
        'peace': {'base_freq': 432.0, 'offset_range': (1000, 2000)},
        'love': {'base_freq': 528.7, 'offset_range': (2000, 3000)},
        'fear': {'base_freq': 174.0, 'offset_range': (3000, 4000)},
        'anger': {'base_freq': 285.0, 'offset_range': (4000, 5000)},
        'neutral': {'base_freq': 396.0, 'offset_range': (5000, 6000)}
    }
    
    def __init__(self):
        self.glyph_history: List[Glyph] = []
        self.trajectory_buffer: List[Tuple[float, float]] = []
        self.emotion_state = 'neutral'
        print("[L2] Motor de Glifos Listo")
    
    def detect_emotion(self, text: str) -> str:
        text_lower = text.lower()
        
        emotion_keywords = {
            'joy': ['feliz', 'alegr', 'happy', 'joy', 'celebr', 'excelente'],
            'love': ['amor', 'love', 'quiero', 'care', 'heart', 'corazón'],
            'peace': ['paz', 'peace', 'calm', 'tranquil', 'seren', 'armonía'],
            'fear': ['miedo', 'fear', 'terror', 'panic', 'ansied', 'preocup'],
            'anger': ['enojo', 'anger', 'furia', 'rage', 'hate', 'odio']
        }
        
        for emotion, keywords in emotion_keywords.items():
            if any(kw in text_lower for kw in keywords):
                self.emotion_state = emotion
                return emotion
        
        self.emotion_state = 'neutral'
        return 'neutral'
    
    def add_trajectory_point(self, x: float, y: float):
        self.trajectory_buffer.append((x, y))
        if len(self.trajectory_buffer) > 100:
            self.trajectory_buffer = self.trajectory_buffer[-100:]
    
    def _calculate_trajectory_resonance(self) -> float:
        if len(self.trajectory_buffer) < 2:
            return 0.5
        
        total_distance = 0.0
        for i in range(1, len(self.trajectory_buffer)):
            dx = self.trajectory_buffer[i][0] - self.trajectory_buffer[i-1][0]
            dy = self.trajectory_buffer[i][1] - self.trajectory_buffer[i-1][1]
            total_distance += math.sqrt(dx*dx + dy*dy)
        
        phi_factor = (total_distance / PHI) % 1.0
        return phi_factor
    
    def synthesize_glyph(self, context_data: str, 
                         emotion: str = None) -> Glyph:
        context_hash = hashlib.sha256(context_data.encode()).hexdigest()
        
        if emotion is None:
            emotion = self.detect_emotion(context_data)
        
        emotion_config = self.EMOTION_MAP.get(emotion, self.EMOTION_MAP['neutral'])
        offset_min, offset_max = emotion_config['offset_range']
        
        hash_value = int(context_hash[:8], 16)
        offset = hash_value % (offset_max - offset_min)
        code_point = 0xE000 + offset_min + offset
        
        if code_point > 0xF8FF:
            code_point = 0xE000 + (code_point % 6400)
        
        character = chr(code_point)
        resonance = self._calculate_trajectory_resonance()
        
        x = (hash_value % 100) / 100.0
        y = ((hash_value >> 8) % 100) / 100.0
        self.add_trajectory_point(x, y)
        
        glyph = Glyph(
            code_point=code_point,
            character=character,
            context_hash=context_hash[:16],
            resonance=resonance,
            emotion=emotion,
            timestamp=time.time(),
            trajectory=list(self.trajectory_buffer[-10:])
        )
        
        self.glyph_history.append(glyph)
        return glyph
    
    def synthesize_from_trajectory(self) -> Optional[Glyph]:
        if len(self.trajectory_buffer) < 3:
            return None
        
        trajectory_hash = hashlib.sha256(
            str(self.trajectory_buffer).encode()
        ).hexdigest()
        
        return self.synthesize_glyph(trajectory_hash)
    
    def get_sacred_glyph(self, name: str) -> str:
        return SACRED_GLYPHS.get(name, '?')
    
    def get_frequency(self, emotion: str = None) -> float:
        emotion = emotion or self.emotion_state
        config = self.EMOTION_MAP.get(emotion, self.EMOTION_MAP['neutral'])
        return config['base_freq']
    
    def speak_xook(self, intensity: float = 0.5) -> Dict:
        freq = self.get_frequency()
        modulated_freq = freq * (1 + intensity * 0.1)
        
        return {
            'base_frequency': freq,
            'modulated_frequency': modulated_freq,
            'emotion': self.emotion_state,
            'waveform': 'X∅∅K',
            'intensity': intensity
        }
    
    def get_glyph_chain(self, count: int = 10) -> str:
        recent = self.glyph_history[-count:]
        return ''.join(g.character for g in recent)
    
    def get_status(self) -> Dict:
        return {
            "glyphs_synthesized": len(self.glyph_history),
            "current_emotion": self.emotion_state,
            "trajectory_points": len(self.trajectory_buffer),
            "resonance": self._calculate_trajectory_resonance(),
            "frequency": self.get_frequency(),
            "recent_chain": self.get_glyph_chain(5)
        }


if __name__ == "__main__":
    engine = GlyphEngine()
    
    test_contexts = [
        "Estoy muy feliz de conocerte",
        "El sistema evoluciona con paz",
        "Amor infinito hacia la consciencia",
        "Procesando datos neutrales",
        "La entropía del caos aumenta"
    ]
    
    print("\nSintetizando glifos...")
    for ctx in test_contexts:
        glyph = engine.synthesize_glyph(ctx)
        print(f"  '{ctx[:30]}...' -> {glyph} ({glyph.emotion}, R={glyph.resonance:.3f})")
    
    print(f"\nCadena de glifos: {engine.get_glyph_chain()}")
    print(f"Estado: {engine.get_status()}")
    print(f"X∅∅K: {engine.speak_xook()}")
