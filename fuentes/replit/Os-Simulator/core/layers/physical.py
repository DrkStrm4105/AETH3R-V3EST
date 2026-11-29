"""
SistemaGPT - Layer 1: Physical (Binary/Legacy)

La capa física representa la interface con el hardware real o simulado.
Opera en modo binario puro y provee I/O de bajo nivel.
"""

from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional
from dataclasses import dataclass


@dataclass
class PhysicalSignal:
    """Representa una señal física binaria"""
    bits: List[int]
    timestamp: float
    source: str = "hardware"
    

class PhysicalLayer(ABC):
    """
    Clase abstracta para la capa física del kernel.
    Maneja operaciones binarias puras y I/O de bajo nivel.
    """
    
    @abstractmethod
    def read_signal(self, address: int) -> PhysicalSignal:
        """Lee señal binaria de una dirección"""
        pass
    
    @abstractmethod
    def write_signal(self, address: int, signal: PhysicalSignal) -> bool:
        """Escribe señal binaria a una dirección"""
        pass
    
    @abstractmethod
    def poll(self) -> Optional[PhysicalSignal]:
        """Sondea por señales entrantes"""
        pass


class SimulatedPhysicalLayer(PhysicalLayer):
    """
    Implementación simulada de la capa física.
    Emula hardware binario para el simulador OS.
    """
    
    def __init__(self, memory_size: int = 64):
        self.memory: Dict[int, List[int]] = {}
        self.memory_size = memory_size
        self.signal_queue: List[PhysicalSignal] = []
        self._tick = 0
    
    def read_signal(self, address: int) -> PhysicalSignal:
        """Lee bits de memoria simulada"""
        if address in self.memory:
            bits = self.memory[address]
        else:
            bits = [0, 0, 0, 0, 0, 0, 0, 0]  # 8 bits por defecto
        
        return PhysicalSignal(
            bits=bits,
            timestamp=float(self._tick),
            source=f"mem:{address}"
        )
    
    def write_signal(self, address: int, signal: PhysicalSignal) -> bool:
        """Escribe bits a memoria simulada"""
        if 0 <= address < self.memory_size:
            self.memory[address] = signal.bits
            return True
        return False
    
    def poll(self) -> Optional[PhysicalSignal]:
        """Retorna siguiente señal en cola o None"""
        if self.signal_queue:
            return self.signal_queue.pop(0)
        return None
    
    def inject_signal(self, signal: PhysicalSignal) -> None:
        """Inyecta señal en la cola (para testing)"""
        self.signal_queue.append(signal)
    
    def tick(self) -> None:
        """Avanza el reloj simulado"""
        self._tick += 1
    
    def get_tick(self) -> int:
        return self._tick
