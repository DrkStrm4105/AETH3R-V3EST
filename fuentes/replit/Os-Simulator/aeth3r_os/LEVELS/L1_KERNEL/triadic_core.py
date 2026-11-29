"""
L1: TRIADIC CORE - Núcleo Ternario Avanzado
════════════════════════════════════════════

Implementa operaciones ternarias fundamentales:
- TRIADD: Suma ternaria
- TRIMUL: Multiplicación ternaria
- TRITRANSFORM: Rotación de fases C→V→O
- TRIENTANGLE: Entrelazado cuántico ternario
"""

import math
from typing import Tuple, Dict, List, Optional, Callable
from dataclasses import dataclass, field
from enum import Enum
import time
import hashlib

class TriadicDomain(Enum):
    CAOS = "caos"
    VECTOR = "vector"
    ORDEN = "orden"
    BALANCED = "balanced"
    CHAOTIC_ORDER = "chaotic_order"
    DIRECTED_CHAOS = "directed_chaos"

@dataclass
class TriadicState:
    """Estado ternario (C, V, O) normalizado"""
    caos: float = 0.33
    vector: float = 0.33
    orden: float = 0.34
    
    def __post_init__(self):
        self._normalize()
    
    def _normalize(self):
        total = self.caos + self.vector + self.orden
        if total > 0:
            self.caos /= total
            self.vector /= total
            self.orden /= total
    
    def as_tuple(self) -> Tuple[float, float, float]:
        return (self.caos, self.vector, self.orden)
    
    def as_array(self) -> List[float]:
        return [self.caos, self.vector, self.orden]
    
    @property
    def dominant(self) -> TriadicDomain:
        if self.caos > 0.6:
            return TriadicDomain.CAOS
        elif self.vector > 0.6:
            return TriadicDomain.VECTOR
        elif self.orden > 0.6:
            return TriadicDomain.ORDEN
        elif self.caos > 0.4 and self.orden > 0.4:
            return TriadicDomain.CHAOTIC_ORDER
        elif self.caos > 0.4 and self.vector > 0.4:
            return TriadicDomain.DIRECTED_CHAOS
        else:
            return TriadicDomain.BALANCED

@dataclass 
class PhaseSpace:
    """Espacio de fases ternario con atractores"""
    attractors: Dict[str, Tuple[float, float, float]] = field(default_factory=lambda: {
        'pure_chaos': (0.9, 0.05, 0.05),
        'pure_vector': (0.05, 0.9, 0.05),
        'pure_order': (0.05, 0.05, 0.9),
        'balanced': (0.33, 0.33, 0.34),
        'chaotic_order': (0.45, 0.1, 0.45),
        'directed_chaos': (0.45, 0.45, 0.1)
    })
    trajectories: List[Tuple[float, TriadicState]] = field(default_factory=list)
    bifurcations: List[Dict] = field(default_factory=list)

class TriadicOperations:
    """Operaciones fundamentales del álgebra ternaria"""
    
    @staticmethod
    def TRIADD(a: Tuple[float, float, float], 
               b: Tuple[float, float, float]) -> Tuple[float, float, float]:
        """Suma ternaria: cada componente suma y se satura a 1.0"""
        result = (
            min(1.0, a[0] + b[0]),
            min(1.0, a[1] + b[1]),
            min(1.0, a[2] + b[2])
        )
        total = sum(result)
        if total > 0:
            return (result[0]/total, result[1]/total, result[2]/total)
        return result
    
    @staticmethod
    def TRIMUL(a: Tuple[float, float, float], 
               b: Tuple[float, float, float]) -> Tuple[float, float, float]:
        """Multiplicación ternaria: producto componente a componente"""
        result = (a[0] * b[0], a[1] * b[1], a[2] * b[2])
        total = sum(result)
        if total > 0:
            return (result[0]/total, result[1]/total, result[2]/total)
        return (0.33, 0.33, 0.34)
    
    @staticmethod
    def TRITRANSFORM(a: Tuple[float, float, float]) -> Tuple[float, float, float]:
        """Rotación de fases: O→C, C→V, V→O"""
        return (a[2], a[0], a[1])
    
    @staticmethod
    def TRIENTANGLE(a: Tuple[float, float, float],
                    b: Tuple[float, float, float],
                    c: Tuple[float, float, float]) -> Tuple[float, float, float]:
        """Entrelazado cuántico ternario: mezcla cruzada"""
        return (
            (a[0] + b[1] + c[2]) / 3,
            (a[1] + b[2] + c[0]) / 3,
            (a[2] + b[0] + c[1]) / 3
        )
    
    @staticmethod
    def TRIANNIHILATE(a: Tuple[float, float, float]) -> Tuple[float, float, float]:
        """Aniquilación: cuando + y - están adyacentes, retornan a 0"""
        c, v, o = a
        if abs(c - o) < 0.1:
            return (0.0, v, 0.0)
        return a
    
    @staticmethod
    def distance(a: Tuple[float, float, float], 
                 b: Tuple[float, float, float]) -> float:
        """Distancia euclidiana en espacio ternario"""
        return math.sqrt(sum((ai - bi) ** 2 for ai, bi in zip(a, b)))
    
    @staticmethod
    def similarity(a: Tuple[float, float, float], 
                   b: Tuple[float, float, float]) -> float:
        """Similaridad coseno en espacio ternario"""
        dot = sum(ai * bi for ai, bi in zip(a, b))
        norm_a = sum(ai ** 2 for ai in a) ** 0.5
        norm_b = sum(bi ** 2 for bi in b) ** 0.5
        return dot / (norm_a * norm_b) if norm_a * norm_b > 0 else 0

class TriadicKernel:
    """
    Núcleo Ternario Principal
    
    Gestiona el estado del sistema a través de tres principios:
    1. CAOS (C): Entropía generativa, exploración, aleatoriedad controlada
    2. VECTOR (V): Direccionalidad, propósito, flujo intencional
    3. ORDEN (O): Estructura, patrón, estabilidad emergente
    """
    
    EVOLUTION_RATE = 0.1
    EXTERNAL_INFLUENCE = 0.05
    
    def __init__(self, memory_budget_mb: int = 50):
        self.memory_budget = memory_budget_mb * 1024 * 1024
        self.state = TriadicState()
        self.phase_space = PhaseSpace()
        self.ops = TriadicOperations()
        self._tick_count = 0
        self._created_at = time.time()
    
    def evolve_state(self, input_vector: Tuple[float, float, float]) -> TriadicState:
        """
        Evolución del estado ternario basada en ecuaciones diferenciales.
        
        dc/dt = 0.1 * (V - O) + 0.05 * input_C
        dv/dt = 0.1 * (O - C) + 0.05 * input_V
        do/dt = 0.1 * (C - V) + 0.05 * input_O
        """
        c, v, o = self.state.caos, self.state.vector, self.state.orden
        
        dc = self.EVOLUTION_RATE * (v - o) + self.EXTERNAL_INFLUENCE * input_vector[0]
        dv = self.EVOLUTION_RATE * (o - c) + self.EXTERNAL_INFLUENCE * input_vector[1]
        do = self.EVOLUTION_RATE * (c - v) + self.EXTERNAL_INFLUENCE * input_vector[2]
        
        self.state.caos = max(0.0, min(1.0, c + dc))
        self.state.vector = max(0.0, min(1.0, v + dv))
        self.state.orden = max(0.0, min(1.0, o + do))
        
        self.state._normalize()
        
        self.phase_space.trajectories.append((time.time(), TriadicState(
            self.state.caos, self.state.vector, self.state.orden
        )))
        
        if len(self.phase_space.trajectories) > 1000:
            self.phase_space.trajectories = self.phase_space.trajectories[-500:]
        
        self._tick_count += 1
        return self.state
    
    def detect_bifurcation(self) -> Optional[Dict]:
        """Detecta bifurcaciones en el espacio de fases"""
        if len(self.phase_space.trajectories) < 10:
            return None
        
        recent = self.phase_space.trajectories[-10:]
        states = [s.as_array() for _, s in recent]
        
        means = [sum(s[i] for s in states) / len(states) for i in range(3)]
        variance = [sum((s[i] - means[i])**2 for s in states) / len(states) for i in range(3)]
        mean_variance = sum(variance) / 3
        
        if mean_variance > 0.05:
            bifurcation = {
                'tick': self._tick_count,
                'timestamp': time.time(),
                'variance': mean_variance,
                'attractor': self._find_nearest_attractor()
            }
            self.phase_space.bifurcations.append(bifurcation)
            return bifurcation
        
        return None
    
    def _find_nearest_attractor(self) -> str:
        """Encuentra el atractor más cercano al estado actual"""
        current = self.state.as_tuple()
        min_dist = float('inf')
        nearest = 'balanced'
        
        for name, attractor in self.phase_space.attractors.items():
            dist = self.ops.distance(current, attractor)
            if dist < min_dist:
                min_dist = dist
                nearest = name
        
        return nearest
    
    def process_input(self, text: str, emotional_context: Dict) -> Tuple[float, float, float]:
        """Procesa entrada y retorna vector ternario"""
        text_hash = int(hashlib.sha256(text.encode()).hexdigest()[:8], 16)
        
        base_c = (text_hash % 100) / 100
        base_v = ((text_hash >> 8) % 100) / 100
        base_o = ((text_hash >> 16) % 100) / 100
        
        joy = emotional_context.get('joy', 0.5)
        trust = emotional_context.get('trust', 0.5)
        fear = emotional_context.get('fear', 0.1)
        
        c = base_c * 0.7 + (1 - trust) * 0.3
        v = base_v * 0.7 + joy * 0.3
        o = base_o * 0.7 + (1 - fear) * 0.3
        
        input_vector = (c, v, o)
        self.evolve_state(input_vector)
        
        return self.state.as_tuple()
    
    def get_state(self) -> Dict:
        return {
            "state": self.state.as_tuple(),
            "dominant": self.state.dominant.value,
            "tick": self._tick_count,
            "nearest_attractor": self._find_nearest_attractor(),
            "trajectory_length": len(self.phase_space.trajectories),
            "bifurcations": len(self.phase_space.bifurcations)
        }


if __name__ == "__main__":
    import random
    print("=== TRIADIC CORE TEST ===")
    
    kernel = TriadicKernel()
    ops = TriadicOperations()
    
    print(f"\nInitial State: {kernel.state.as_tuple()}")
    print(f"Dominant: {kernel.state.dominant.value}")
    
    print("\n--- Testing Triadic Operations ---")
    a = (0.5, 0.3, 0.2)
    b = (0.2, 0.5, 0.3)
    
    print(f"TRIADD({a}, {b}) = {ops.TRIADD(a, b)}")
    print(f"TRIMUL({a}, {b}) = {ops.TRIMUL(a, b)}")
    print(f"TRITRANSFORM({a}) = {ops.TRITRANSFORM(a)}")
    print(f"TRIENTANGLE({a}, {b}, {a}) = {ops.TRIENTANGLE(a, b, a)}")
    
    print("\n--- Evolving State ---")
    for i in range(5):
        input_v = (random.random(), random.random(), random.random())
        kernel.evolve_state(input_v)
        state = kernel.get_state()
        print(f"Tick {state['tick']}: {state['state']} | {state['dominant']}")
