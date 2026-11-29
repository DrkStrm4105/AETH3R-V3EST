"""
Quantum Circuit Simulator - Ternary Quantum Computing
Implementa circuitos cuánticos usando lógica ternaria (Kha0z Protocol)
Pure Python implementation (no numpy dependency)
"""
import math
import cmath
import random
from typing import List, Dict, Any, Tuple


class TernaryQubit:
    """
    Qutrit: Extensión cuántica de lógica ternaria
    Estados base (indices): |−1⟩ (Sombra, idx=0), |0⟩ (Kha0z, idx=1), |+1⟩ (Orden, idx=2)
    """
    def __init__(self, state: List[complex] | None = None):
        if state is None:
            # Estado inicial: superposición equilibrada
            val = 1.0 / math.sqrt(3)
            self.state = [complex(val, 0), complex(val, 0), complex(val, 0)]
        else:
            self.state = [complex(s) for s in state]
            self.normalize()
    
    def normalize(self):
        """Normalizar estado cuántico"""
        norm_squared = sum(abs(s)**2 for s in self.state)
        norm = math.sqrt(norm_squared)
        if norm > 0:
            self.state = [s / norm for s in self.state]
    
    def measure(self) -> int:
        """
        Medición: colapsa a uno de los tres estados
        Returns: -1 (Sombra), 0 (Kha0z), 1 (Orden)
        """
        probabilities = [abs(s)**2 for s in self.state]
        rand = random.random()
        cumulative = 0.0
        
        for i, prob in enumerate(probabilities):
            cumulative += prob
            if rand <= cumulative:
                # Mapeo: 0 -> -1 (Sombra), 1 -> 0 (Kha0z), 2 -> +1 (Orden)
                return [-1, 0, 1][i]
        
        return 1  # Fallback
    
    def get_amplitudes(self) -> List[complex]:
        """Obtener amplitudes del estado"""
        return self.state.copy()


def matrix_vector_mult(matrix: List[List[complex]], vector: List[complex]) -> List[complex]:
    """Multiplicar matriz 3x3 por vector de 3 elementos"""
    result = []
    for row in matrix:
        value = sum(row[j] * vector[j] for j in range(len(vector)))
        result.append(value)
    return result


class QuantumGate:
    """
    Compuertas cuánticas ternarias
    Matrices unitarias 3x3 para qutrits
    """
    @staticmethod
    def hadamard() -> List[List[complex]]:
        """
        Hadamard ternario: Crea superposición equilibrada
        """
        omega = cmath.exp(2j * cmath.pi / 3)
        omega2 = cmath.exp(4j * cmath.pi / 3)
        factor = 1.0 / math.sqrt(3)
        
        return [
            [factor * 1, factor * 1, factor * 1],
            [factor * 1, factor * omega, factor * omega2],
            [factor * 1, factor * omega2, factor * omega]
        ]
    
    @staticmethod
    def phase(angle: float) -> List[List[complex]]:
        """Compuerta de fase ternaria"""
        return [
            [1, 0, 0],
            [0, cmath.exp(1j * angle), 0],
            [0, 0, cmath.exp(1j * angle * 2)]
        ]
    
    @staticmethod
    def rotation_x(angle: float) -> List[List[complex]]:
        """Rotación en eje X"""
        c = math.cos(angle)
        s = math.sin(angle)
        return [
            [complex(c, 0), complex(0, -s), 0],
            [complex(0, -s), complex(c, 0), 0],
            [0, 0, 1]
        ]
    
    @staticmethod
    def rotation_y(angle: float) -> List[List[complex]]:
        """Rotación en eje Y"""
        c = math.cos(angle)
        s = math.sin(angle)
        return [
            [complex(c, 0), complex(-s, 0), 0],
            [complex(s, 0), complex(c, 0), 0],
            [0, 0, 1]
        ]
    
    @staticmethod
    def rotation_z(angle: float) -> List[List[complex]]:
        """Rotación en eje Z"""
        return [
            [cmath.exp(-1j * angle), 0, 0],
            [0, 1, 0],
            [0, 0, cmath.exp(1j * angle)]
        ]


class QuantumCircuit:
    """
    Circuito cuántico ternario
    Representa una secuencia de compuertas aplicadas a qutrits
    """
    def __init__(self, num_qutrits: int):
        self.num_qutrits = num_qutrits
        self.qutrits = [TernaryQubit() for _ in range(num_qutrits)]
        self.gates = []
        self.measurements = []
    
    def add_gate(self, gate_type: str, target: int, params: Dict[str, float] | None = None):
        """
        Añadir compuerta al circuito
        
        Args:
            gate_type: 'H', 'PHASE', 'RX', 'RY', 'RZ'
            target: Índice del qutrit objetivo
            params: Parámetros de la compuerta (e.g., angle)
        """
        if params is None:
            params = {}
        
        self.gates.append({
            'type': gate_type,
            'target': target,
            'params': params
        })
    
    def execute(self) -> List[int]:
        """
        Ejecutar circuito y medir todos los qutrits
        
        Returns:
            Lista de resultados de medición (-1, 0, 1)
        """
        # Aplicar compuertas
        for gate_info in self.gates:
            gate_type = gate_info['type']
            target = gate_info['target']
            params = gate_info['params']
            
            if gate_type == 'H':
                matrix = QuantumGate.hadamard()
            elif gate_type == 'PHASE':
                matrix = QuantumGate.phase(params.get('angle', 0))
            elif gate_type == 'RX':
                matrix = QuantumGate.rotation_x(params.get('angle', 0))
            elif gate_type == 'RY':
                matrix = QuantumGate.rotation_y(params.get('angle', 0))
            elif gate_type == 'RZ':
                matrix = QuantumGate.rotation_z(params.get('angle', 0))
            else:
                continue
            
            # Aplicar matriz al qutrit
            self.qutrits[target].state = matrix_vector_mult(matrix, self.qutrits[target].state)
        
        # Medir todos los qutrits
        measurements = [q.measure() for q in self.qutrits]
        self.measurements = measurements
        return measurements
    
    def get_state_vector(self) -> List[List[complex]]:
        """Obtener vector de estado de todos los qutrits"""
        return [q.get_amplitudes() for q in self.qutrits]
    
    def reset(self):
        """Resetear circuito a estado inicial"""
        self.qutrits = [TernaryQubit() for _ in range(self.num_qutrits)]
        self.measurements = []
    
    def to_dict(self) -> Dict[str, Any]:
        """Serializar circuito a diccionario"""
        return {
            'num_qutrits': self.num_qutrits,
            'gates': self.gates,
            'measurements': self.measurements,
            'state_vector': [[{'real': s.real, 'imag': s.imag} for s in q] for q in self.get_state_vector()]
        }
