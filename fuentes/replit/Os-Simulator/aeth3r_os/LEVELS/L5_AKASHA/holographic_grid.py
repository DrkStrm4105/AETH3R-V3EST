"""
L5: AKASHA - Memoria Holográfica 2D con Geometría Sagrada
═════════════════════════════════════════════════════════

Rejilla 2D basada en el principio holográfico:
cada celda contiene información del todo.
Inicializada con la Flor de la Vida.
"""

import math
import hashlib
import time
from pathlib import Path
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass, field

@dataclass
class InterferencePattern:
    symbol_id: str
    timestamp: float
    emotional_context: Dict[str, float]
    triadic_signature: Tuple[float, float, float]
    pattern_hash: str
    coordinates: Tuple[int, int]

class HolographicGrid2D:
    """
    Rejilla 2D de memoria holográfica inspirada en el concepto Akasha.
    Cada celda contiene información del todo (principio holográfico).
    """
    
    PHI = 1.618033988749895
    TAU = 6.283185307179586
    
    def __init__(self, width: int = 80, height: int = 80):
        self.width = width
        self.height = height
        self.grid: Dict[Tuple[int, int], List[complex]] = {}
        self.interference_patterns: List[InterferencePattern] = []
        self.total_magnitude = 0.0
        self.pattern_count = 0
        
        self._initialize_sacred_geometry()
    
    def _sinc(self, x: float) -> float:
        """Función sinc: sin(pi*x)/(pi*x)"""
        if abs(x) < 1e-10:
            return 1.0
        return math.sin(math.pi * x) / (math.pi * x)
    
    def _initialize_sacred_geometry(self):
        """Inicializar rejilla con la Flor de la Vida (versión simplificada)"""
        for y in range(self.height):
            for x in range(self.width):
                nx = x / self.width * 2 - 1
                ny = y / self.height * 2 - 1
                
                r = math.sqrt(nx**2 + ny**2)
                theta = math.atan2(ny, nx)
                
                flower_real = math.cos(6 * theta) * self._sinc(r * 7)
                flower_imag = math.sin(6 * theta) * self._sinc(r * 7)
                
                metatron_real = math.cos(13 * theta) * math.exp(-r**2 * self.PHI)
                metatron_imag = math.sin(13 * theta) * math.exp(-r**2 * self.PHI)
                
                vesica_real = math.cos(r * self.TAU) * math.cos(theta)
                vesica_imag = math.cos(r * self.TAU) * math.sin(theta)
                
                self.grid[(x, y)] = [
                    complex(flower_real, flower_imag),
                    complex(metatron_real, metatron_imag),
                    complex(vesica_real, vesica_imag)
                ]
    
    def store_symbol(self, symbol_id: str, triadic_signature: Tuple[float, float, float],
                     emotional_context: Dict[str, float]) -> InterferencePattern:
        """Almacenar símbolo en la rejilla holográfica"""
        interference = self._create_interference_pattern(
            symbol_id, triadic_signature, emotional_context
        )
        
        x_center = interference['center'][0]
        y_center = interference['center'][1]
        
        pattern = InterferencePattern(
            symbol_id=symbol_id,
            timestamp=time.time(),
            emotional_context=emotional_context,
            triadic_signature=triadic_signature,
            pattern_hash=interference['hash'],
            coordinates=(x_center, y_center)
        )
        
        self.interference_patterns.append(pattern)
        
        if len(self.interference_patterns) > 500:
            self._compact_grid()
        
        return pattern
    
    def _create_interference_pattern(self, symbol_id: str, 
                                      triadic_signature: Tuple[float, float, float],
                                      emotional_context: Dict[str, float]) -> Dict:
        """Crear patrón de interferencia complejo basado en firma ternaria"""
        c, v, o = triadic_signature
        
        freq_c = 440 * (1 + c)
        freq_v = 440 * (1 + v)
        freq_o = 440 * (1 + o)
        
        joy = emotional_context.get('joy', 0.5)
        trust = emotional_context.get('trust', 0.5)
        fear = emotional_context.get('fear', 0.1)
        
        x_center = int(v * self.width) % self.width
        y_center = int(c * self.height) % self.height
        
        for dy in range(-5, 6):
            for dx in range(-5, 6):
                x = (x_center + dx) % self.width
                y = (y_center + dy) % self.height
                
                nx = x / self.width * self.TAU
                ny = y / self.height * self.TAU
                
                phase_c = freq_c * nx / 440 + freq_v * ny / 440
                phase_v = freq_v * nx / 440 + freq_o * ny / 440
                phase_o = freq_o * nx / 440 + freq_c * ny / 440
                
                wave_c = complex(math.cos(phase_c), math.sin(phase_c)) * joy * c * 0.01
                wave_v = complex(math.cos(phase_v), math.sin(phase_v)) * trust * v * 0.01
                wave_o = complex(math.cos(phase_o), math.sin(phase_o)) * (1-fear) * o * 0.01
                
                if (x, y) in self.grid:
                    self.grid[(x, y)][0] += wave_c
                    self.grid[(x, y)][1] += wave_v
                    self.grid[(x, y)][2] += wave_o
        
        hash_data = f"{symbol_id}:{triadic_signature}:{emotional_context}"
        pattern_hash = hashlib.sha256(hash_data.encode()).hexdigest()
        
        self.pattern_count += 1
        
        return {
            'center': (x_center, y_center),
            'hash': pattern_hash
        }
    
    def recall_by_triadic(self, target_signature: Tuple[float, float, float],
                          threshold: float = 0.7) -> List[InterferencePattern]:
        """Recuperar símbolos por firma ternaria similar"""
        results = []
        
        for pattern in self.interference_patterns:
            similarity = self._triadic_similarity(
                pattern.triadic_signature,
                target_signature
            )
            
            if similarity >= threshold:
                results.append(pattern)
        
        results.sort(key=lambda p: self._triadic_similarity(
            p.triadic_signature, target_signature
        ), reverse=True)
        
        return results
    
    def recall_by_emotion(self, target_emotion: str,
                          intensity: float = 0.5) -> List[InterferencePattern]:
        """Recuperar símbolos por estado emocional"""
        results = []
        
        for pattern in self.interference_patterns:
            if target_emotion in pattern.emotional_context:
                if pattern.emotional_context[target_emotion] >= intensity:
                    results.append(pattern)
        
        results.sort(
            key=lambda p: p.emotional_context.get(target_emotion, 0),
            reverse=True
        )
        
        return results
    
    def _triadic_similarity(self, a: Tuple[float, float, float],
                            b: Tuple[float, float, float]) -> float:
        """Similaridad coseno en espacio ternario"""
        dot = sum(ai * bi for ai, bi in zip(a, b))
        norm_a = sum(ai ** 2 for ai in a) ** 0.5
        norm_b = sum(bi ** 2 for bi in b) ** 0.5
        return dot / (norm_a * norm_b) if norm_a * norm_b > 0 else 0
    
    def _compact_grid(self):
        """Compactar grid preservando patrones importantes"""
        if len(self.interference_patterns) <= 250:
            return
        
        sorted_patterns = sorted(
            self.interference_patterns,
            key=lambda p: sum(p.emotional_context.values()),
            reverse=True
        )
        
        self.interference_patterns = sorted_patterns[:250]
        
        self._initialize_sacred_geometry()
        
        for pattern in self.interference_patterns:
            self._create_interference_pattern(
                pattern.symbol_id,
                pattern.triadic_signature,
                pattern.emotional_context
            )
    
    def get_grid_stats(self) -> Dict:
        """Obtener estadísticas de la rejilla"""
        magnitudes = []
        for coords, values in self.grid.items():
            for v in values:
                magnitudes.append(abs(v))
        
        if magnitudes:
            mag_mean = sum(magnitudes) / len(magnitudes)
            mag_max = max(magnitudes)
            variance = sum((m - mag_mean)**2 for m in magnitudes) / len(magnitudes)
            complexity = variance ** 0.5
        else:
            mag_mean = mag_max = complexity = 0.0
        
        return {
            "dimensions": f"{self.width}x{self.height}",
            "total_cells": self.width * self.height,
            "patterns_stored": len(self.interference_patterns),
            "magnitude_mean": round(mag_mean, 4),
            "magnitude_max": round(mag_max, 4),
            "complexity": round(complexity, 4)
        }
    
    def visualize_ascii(self, channel: int = 0) -> str:
        """Visualización ASCII de un canal de la rejilla"""
        magnitudes = {}
        min_mag = float('inf')
        max_mag = 0.0
        
        for (x, y), values in self.grid.items():
            mag = abs(values[channel])
            magnitudes[(x, y)] = mag
            min_mag = min(min_mag, mag)
            max_mag = max(max_mag, mag)
        
        if max_mag == min_mag:
            max_mag = min_mag + 1
        
        chars = " .:-=+*#%@"
        lines = []
        
        step_y = max(1, self.height // 20)
        step_x = max(1, self.width // 40)
        
        for y in range(0, self.height, step_y):
            line = ""
            for x in range(0, self.width, step_x):
                mag = magnitudes.get((x, y), 0)
                normalized = (mag - min_mag) / (max_mag - min_mag)
                idx = int(normalized * (len(chars) - 1))
                line += chars[idx]
            lines.append(line)
        
        return "\n".join(lines)


if __name__ == "__main__":
    print("=== HOLOGRAPHIC GRID 2D TEST ===")
    
    grid = HolographicGrid2D(80, 80)
    
    print("\n1. Grid initialized with sacred geometry")
    stats = grid.get_grid_stats()
    print(f"   Dimensions: {stats['dimensions']}")
    print(f"   Complexity: {stats['complexity']:.4f}")
    
    print("\n2. Storing symbols...")
    
    grid.store_symbol(
        "SYM_AMOR",
        (0.2, 0.7, 0.1),
        {"joy": 0.9, "trust": 0.8, "fear": 0.0}
    )
    
    grid.store_symbol(
        "SYM_SISTEMA",
        (0.3, 0.3, 0.4),
        {"joy": 0.5, "trust": 0.7, "fear": 0.1}
    )
    
    grid.store_symbol(
        "SYM_CAOS",
        (0.8, 0.1, 0.1),
        {"joy": 0.3, "trust": 0.2, "fear": 0.6}
    )
    
    print(f"   Patterns stored: {len(grid.interference_patterns)}")
    
    print("\n3. Recalling by triadic signature...")
    results = grid.recall_by_triadic((0.25, 0.65, 0.1), threshold=0.8)
    for r in results:
        print(f"   Found: {r.symbol_id} at {r.coordinates}")
    
    print("\n4. Recalling by emotion (joy)...")
    results = grid.recall_by_emotion("joy", intensity=0.7)
    for r in results:
        print(f"   Found: {r.symbol_id} (joy={r.emotional_context['joy']})")
    
    print("\n5. Grid visualization (channel 0 - Flower of Life):")
    print(grid.visualize_ascii(0))
