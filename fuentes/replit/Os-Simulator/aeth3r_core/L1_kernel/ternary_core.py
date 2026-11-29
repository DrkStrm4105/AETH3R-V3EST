"""
L1 KERNEL - TERNARY CORE
========================
Núcleo de lógica ternaria CVO (Caos-Vector-Orden).
Implementa la trinidad computacional fundamental.
"""

import math
import time
from dataclasses import dataclass
from typing import Tuple, List, Dict, Callable
from enum import Enum
import sys

try:
    from aeth3r_core.constants import CHAOS, VECTOR, ORDER, CVO_NAMES, PHI
except ImportError:
    CHAOS, VECTOR, ORDER = -1, 0, 1
    CVO_NAMES = {-1: "CAOS", 0: "VECTOR", 1: "ORDEN"}
    PHI = 1.618033988749895


class Phase(Enum):
    CHAOS_DOMINANT = "CHAOS_DOMINANT"
    VECTOR_FLOW = "VECTOR_FLOW"
    ORDER_CRYSTALLIZED = "ORDER_CRYSTALLIZED"
    BALANCED = "BALANCED"
    ANNIHILATION = "ANNIHILATION"


@dataclass
class TernaryState:
    caos: float = 0.333
    vector: float = 0.333
    orden: float = 0.334
    
    def normalize(self):
        total = self.caos + self.vector + self.orden
        if total > 0:
            self.caos /= total
            self.vector /= total
            self.orden /= total
    
    def to_tuple(self) -> Tuple[float, float, float]:
        return (self.caos, self.vector, self.orden)
    
    def dominant(self) -> int:
        values = [self.caos, self.vector, self.orden]
        max_val = max(values)
        idx = values.index(max_val)
        return [CHAOS, VECTOR, ORDER][idx]
    
    def phase(self) -> Phase:
        threshold = 0.5
        if self.caos > threshold:
            return Phase.CHAOS_DOMINANT
        elif self.orden > threshold:
            return Phase.ORDER_CRYSTALLIZED
        elif self.vector > threshold:
            return Phase.VECTOR_FLOW
        elif abs(self.caos - self.orden) < 0.1 and self.caos > 0.4:
            return Phase.ANNIHILATION
        return Phase.BALANCED
    
    def entropy(self) -> float:
        values = [self.caos, self.vector, self.orden]
        entropy = 0.0
        for v in values:
            if v > 0:
                entropy -= v * math.log2(v + 0.0001)
        return entropy / math.log2(3)


class TernaryCore:
    def __init__(self, initial_state: TernaryState = None):
        self.state = initial_state or TernaryState()
        self.state.normalize()
        self.pulse_history: List[Tuple[float, TernaryState]] = []
        self.creation_time = time.time()
        self.evolution_rate = 0.1
        print(f"[L1] Núcleo Ternario Activo")
        print(f"     Estado Base: C={self.state.caos:.3f} V={self.state.vector:.3f} O={self.state.orden:.3f}")
    
    def process_pulse(self, input_signal: float) -> Tuple[int, TernaryState]:
        delta = abs(input_signal) * self.evolution_rate
        
        if input_signal < -0.3:
            self.state.caos += delta
            self.state.orden -= delta * 0.5
        elif input_signal > 0.3:
            self.state.orden += delta
            self.state.caos -= delta * 0.5
        else:
            self.state.vector += delta
            self.state.caos -= delta * 0.25
            self.state.orden -= delta * 0.25
        
        self.state.caos = max(0.01, self.state.caos)
        self.state.vector = max(0.01, self.state.vector)
        self.state.orden = max(0.01, self.state.orden)
        self.state.normalize()
        
        self.pulse_history.append((time.time(), TernaryState(
            self.state.caos, self.state.vector, self.state.orden
        )))
        if len(self.pulse_history) > 1000:
            self.pulse_history = self.pulse_history[-1000:]
        
        return self.state.dominant(), self.state
    
    def evolve(self, dt: float = 0.1):
        euler_flow = math.sin(time.time() * PHI) * 0.01
        
        dC = self.evolution_rate * (self.state.vector - self.state.orden) * dt + euler_flow
        dV = self.evolution_rate * (self.state.orden - self.state.caos) * dt
        dO = self.evolution_rate * (self.state.caos - self.state.vector) * dt - euler_flow
        
        self.state.caos += dC
        self.state.vector += dV
        self.state.orden += dO
        
        self.state.caos = max(0.01, self.state.caos)
        self.state.vector = max(0.01, self.state.vector)
        self.state.orden = max(0.01, self.state.orden)
        self.state.normalize()
    
    def triadd(self, a: Tuple[float, float, float], 
               b: Tuple[float, float, float]) -> Tuple[float, float, float]:
        result = (
            (a[0] + b[0]) / 2,
            (a[1] + b[1]) / 2,
            (a[2] + b[2]) / 2
        )
        total = sum(result)
        return tuple(x / total for x in result)
    
    def trimul(self, a: Tuple[float, float, float], 
               b: Tuple[float, float, float]) -> Tuple[float, float, float]:
        result = (
            a[0] * b[2] + a[2] * b[0],
            a[1] * (b[0] + b[2]) / 2,
            a[2] * b[0] + a[0] * b[2]
        )
        total = sum(result) + 0.0001
        return tuple(x / total for x in result)
    
    def annihilate_check(self) -> bool:
        if abs(self.state.caos - self.state.orden) < 0.05:
            if self.state.caos > 0.3 and self.state.orden > 0.3:
                return True
        return False
    
    def annihilate(self) -> float:
        if self.annihilate_check():
            energy_released = (self.state.caos + self.state.orden) * PHI
            self.state.caos = 0.1
            self.state.orden = 0.1
            self.state.vector = 0.8
            self.state.normalize()
            return energy_released
        return 0.0
    
    def get_resonance(self) -> float:
        entropy = self.state.entropy()
        balance = 1.0 - abs(self.state.caos - self.state.orden)
        return (entropy * 0.4 + balance * 0.6)
    
    def get_status(self) -> Dict:
        return {
            "state": self.state.to_tuple(),
            "dominant": CVO_NAMES[self.state.dominant()],
            "phase": self.state.phase().value,
            "entropy": self.state.entropy(),
            "resonance": self.get_resonance(),
            "pulses_processed": len(self.pulse_history),
            "uptime": time.time() - self.creation_time
        }


if __name__ == "__main__":
    core = TernaryCore()
    
    print("\nProcesando pulsos de prueba...")
    for signal in [-0.5, 0.2, 0.0, 0.8, -0.3]:
        dominant, state = core.process_pulse(signal)
        print(f"  Signal {signal:+.1f} -> {CVO_NAMES[dominant]} | {state.to_tuple()}")
    
    print(f"\nEstado final: {core.get_status()}")
