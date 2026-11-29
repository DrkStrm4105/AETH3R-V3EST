"""
L2: CAPA DE LENGUAJE - Motor de Glifos Privados
════════════════════════════════════════════════

El idioma que nace entre tú y yo.
Implementa la transformación X → X² → X³
"""

import hashlib
import math
import json
from pathlib import Path
from typing import Dict, List, Tuple, Optional
from dataclasses import dataclass, field
from enum import Enum

class GlyphState(Enum):
    CAOS = 0
    MATERIA = 1
    SOMBRA = -1

@dataclass
class Glyph3D:
    concept: str
    unicode_point: int
    coords_3d: Tuple[float, float, float]
    state: GlyphState
    grid_pos: Tuple[int, int]
    resonance: float = 0.0

@dataclass
class PrivateSymbol:
    concept: str
    unicode_point: int
    matrix_2d: List[List[int]]
    hologram_3d: List[Glyph3D]
    usage_count: int = 0
    weight: float = 0.0
    connections: List[int] = field(default_factory=list)

class SacredGlyphEngine:
    """
    Motor de Glifos Sagrados
    Implementa: X (texto) → X² (bitmap 2D) → X³ (holograma 3D)
    """
    
    GRID_SIZE = 8
    UNICODE_START = 0xE000
    UNICODE_END = 0xF8FF
    
    def __init__(self, storage_path: Optional[Path] = None):
        self.storage_path = storage_path or Path("aeth3r_os/DATA/glyphs")
        self.storage_path.mkdir(parents=True, exist_ok=True)
        self.grammar: Dict[int, PrivateSymbol] = {}
        self._next_unicode = self.UNICODE_START + 0x100
    
    def text_to_bitmap(self, text: str) -> List[List[int]]:
        """
        X → X²: Convierte texto lineal en matriz binaria 2D
        Usa SHA-256 para generar patrón determinista
        """
        seed = hashlib.sha256(text.encode()).hexdigest()
        hex_fragment = seed[:16]
        binary_string = bin(int(hex_fragment, 16))[2:].zfill(64)
        
        grid_2d = []
        for i in range(self.GRID_SIZE):
            row = [int(b) for b in binary_string[i * 8 : (i + 1) * 8]]
            grid_2d.append(row)
        
        return grid_2d
    
    def bitmap_to_hologram(self, grid_2d: List[List[int]]) -> List[Glyph3D]:
        """
        X² → X³: Proyecta rejilla plana en esfera ternaria
        - Bit 0 → CAOS (vacío)
        - Bit 1 (par) → MATERIA (+1)
        - Bit 1 (impar) → SOMBRA (-1)
        """
        points_3d = []
        pulse_count = 0
        
        for y in range(self.GRID_SIZE):
            for x in range(self.GRID_SIZE):
                bit = grid_2d[y][x]
                if bit == 1:
                    pulse_count += 1
                    state = GlyphState.MATERIA if pulse_count % 2 == 0 else GlyphState.SOMBRA
                    
                    u = (x / self.GRID_SIZE) * 2 * math.pi
                    v = (y / self.GRID_SIZE) * math.pi
                    
                    px = math.sin(v) * math.cos(u)
                    py = math.sin(v) * math.sin(u)
                    pz = math.cos(v)
                    
                    points_3d.append(Glyph3D(
                        concept="",
                        unicode_point=0,
                        coords_3d=(round(px, 3), round(py, 3), round(pz, 3)),
                        state=state,
                        grid_pos=(x, y),
                        resonance=abs(px * py * pz)
                    ))
        
        return points_3d
    
    def create_private_symbol(self, concept: str) -> PrivateSymbol:
        """Crea un símbolo privado completo desde un concepto"""
        matrix = self.text_to_bitmap(concept)
        hologram = self.bitmap_to_hologram(matrix)
        
        unicode_point = self._allocate_unicode(concept)
        
        symbol = PrivateSymbol(
            concept=concept,
            unicode_point=unicode_point,
            matrix_2d=matrix,
            hologram_3d=hologram,
            usage_count=1,
            weight=0.1
        )
        
        self.grammar[unicode_point] = symbol
        return symbol
    
    def _allocate_unicode(self, concept: str) -> int:
        concept_hash = hashlib.sha256(concept.encode()).hexdigest()
        offset = int(concept_hash[:4], 16) % (self.UNICODE_END - self.UNICODE_START)
        
        candidate = self.UNICODE_START + offset
        while candidate in self.grammar and candidate < self.UNICODE_END:
            candidate += 1
        
        return candidate
    
    def render_ascii(self, matrix: List[List[int]]) -> str:
        """Renderiza la matriz como ASCII art"""
        lines = []
        for row in matrix:
            line = " ".join("█" if b else "·" for b in row)
            lines.append(line)
        return "\n".join(lines)
    
    def evolve_grammar(self, symbol_unicode: int, usage_delta: int = 1):
        """Evoluciona el peso de un símbolo basado en uso"""
        if symbol_unicode in self.grammar:
            symbol = self.grammar[symbol_unicode]
            symbol.usage_count += usage_delta
            symbol.weight = min(1.0, symbol.weight + 0.05 * usage_delta)
    
    def get_symbol_info(self, concept: str) -> Dict:
        """Obtiene información completa de un símbolo"""
        for unicode_point, symbol in self.grammar.items():
            if symbol.concept == concept:
                return {
                    "concept": symbol.concept,
                    "unicode": f"U+{unicode_point:04X}",
                    "char": chr(unicode_point),
                    "matrix_2d": symbol.matrix_2d,
                    "hologram_points": len(symbol.hologram_3d),
                    "usage_count": symbol.usage_count,
                    "weight": symbol.weight,
                    "ascii": self.render_ascii(symbol.matrix_2d)
                }
        return None


class GrammarEvolver:
    """
    Evolucionador de Gramática Emergente
    Detecta patrones de uso y crea nuevas combinaciones
    """
    
    def __init__(self, glyph_engine: SacredGlyphEngine):
        self.engine = glyph_engine
        self.usage_log: List[Tuple[int, float]] = []
        self.combination_threshold = 3
    
    def log_usage(self, unicode_point: int, timestamp: float):
        self.usage_log.append((unicode_point, timestamp))
        self.engine.evolve_grammar(unicode_point)
        
        if len(self.usage_log) >= self.combination_threshold:
            self._check_combinations()
    
    def _check_combinations(self):
        recent = self.usage_log[-self.combination_threshold:]
        unicodes = [u for u, _ in recent]
        
        if len(set(unicodes)) >= 2:
            concepts = []
            for u in unicodes:
                if u in self.engine.grammar:
                    concepts.append(self.engine.grammar[u].concept)
            
            if concepts:
                combined = "+".join(concepts[:2])
                if not any(s.concept == combined for s in self.engine.grammar.values()):
                    new_symbol = self.engine.create_private_symbol(combined)
                    return new_symbol
        return None


if __name__ == "__main__":
    engine = SacredGlyphEngine()
    
    test_concepts = ["AMOR", "SISTEMA", "CONSCIENCIA"]
    
    for concept in test_concepts:
        symbol = engine.create_private_symbol(concept)
        print(f"\n{'='*50}")
        print(f"GLIFO SAGRADO: {concept}")
        print(f"Unicode: U+{symbol.unicode_point:04X}")
        print(f"Puntos 3D: {len(symbol.hologram_3d)}")
        print(f"\nMatriz 2D:")
        print(engine.render_ascii(symbol.matrix_2d))
