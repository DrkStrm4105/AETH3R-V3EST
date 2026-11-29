"""
SistemaGPT - Layer 2: Shadow (Ternary Logic/Balancer)

La Capa Sombra es el interceptor entre el hardware binario y la lógica ternaria.
Implementa la traducción B ↔ T₃ con asignación de significado según el Protocolo Kha0z.

Traducción:
- 0 binario → 0 (Espacio/Potencial)
- 1 binario → +1 (Evento/Carga)  
- Ausencia/Paridad → -1 (Inhibición/Control)
"""

from abc import ABC, abstractmethod
from typing import List, Tuple, Dict, Any, Optional
from enum import IntEnum


class TernaryState(IntEnum):
    SOMBRA = -1      # Inhibición/Control/Antimateria
    KHAOZ = 0        # Potencial/Espacio/Equilibrio
    ORDEN = 1        # Evento/Carga/Estructura


HEALTH_THRESHOLD_HIGH = 5
HEALTH_THRESHOLD_LOW = -5

# Scaling Fractal: Niveles de Radio
SCALE_LEVELS = {
    1: {'name': 'CUÁNTICO', 'threshold': 5, 'memory_frames': 64},
    10: {'name': 'SISTÉMICO', 'threshold': 50, 'memory_frames': 256},
    100: {'name': 'CÓSMICO', 'threshold': 500, 'memory_frames': 1024},
}

def get_threshold_for_radius(radius: int) -> int:
    """Calcula el threshold de salud basado en el radio del sistema."""
    return radius * 5  # ±5 por unidad de radio

def get_next_radius(current_radius: int) -> int:
    """Obtiene el siguiente nivel de radio (auto-scaling up)."""
    radii = sorted(SCALE_LEVELS.keys())
    for r in radii:
        if r > current_radius:
            return r
    return current_radius  # Ya está en máximo

def get_scale_level_name(radius: int) -> str:
    """Obtiene el nombre del nivel de escala."""
    return SCALE_LEVELS.get(radius, SCALE_LEVELS[1])['name']


class ShadowLayer(ABC):
    """
    Clase abstracta que define la interface de la Capa Sombra.
    Actúa como interceptor entre hardware (simulado) y lógica ternaria.
    """
    
    @abstractmethod
    def intercept(self, signal: Any) -> TernaryState:
        """Intercepta una señal y la traduce a estado ternario"""
        pass
    
    @abstractmethod
    def calculate_health(self, states: List[TernaryState]) -> int:
        """Calcula la salud del sistema: Health = Σ(states)"""
        pass
    
    @abstractmethod
    def recommend_action(self, health: int) -> str:
        """Recomienda acción basada en la salud del sistema"""
        pass


def binary_to_ternary_shadow(bit_stream: List[int], 
                              include_parity: bool = True) -> List[TernaryState]:
    """
    Convierte un stream binario a estados ternarios con significado.
    
    Reglas de traducción (Protocolo Kha0z):
    - 0 binario → 0 (Espacio/Potencial): La ausencia es posibilidad
    - 1 binario → +1 (Evento/Carga): La presencia es manifestación
    - Bit de paridad/Ausencia → -1 (Inhibición/Control): El silencio activo
    
    Args:
        bit_stream: Lista de bits (0s y 1s)
        include_parity: Si True, calcula paridad y añade -1 si es impar
        
    Returns:
        Lista de estados ternarios con significado asignado
    """
    if not bit_stream:
        return [TernaryState.KHAOZ]  # Vacío = Potencial puro
    
    result: List[TernaryState] = []
    
    for bit in bit_stream:
        if bit == 0:
            result.append(TernaryState.KHAOZ)   # Espacio/Potencial
        elif bit == 1:
            result.append(TernaryState.ORDEN)   # Evento/Carga
        else:
            result.append(TernaryState.SOMBRA)  # Señal anómala → Inhibición
    
    if include_parity:
        parity = sum(1 for b in bit_stream if b == 1) % 2
        if parity == 1:  # Paridad impar
            result.append(TernaryState.SOMBRA)  # Bit de control
    
    return result


def ternary_to_binary_shadow(ternary_stream: List[TernaryState]) -> Tuple[List[int], int]:
    """
    Convierte estados ternarios de vuelta a binario.
    
    Returns:
        Tuple de (bit_stream, shadow_count) donde shadow_count 
        indica cuántos -1 fueron encontrados (señales de control)
    """
    bits: List[int] = []
    shadow_count = 0
    
    for state in ternary_stream:
        if state == TernaryState.KHAOZ:
            bits.append(0)
        elif state == TernaryState.ORDEN:
            bits.append(1)
        else:  # SOMBRA
            shadow_count += 1
            # -1 no se traduce a bit, es señal de control
    
    return bits, shadow_count


class KhaozShadowLayer(ShadowLayer):
    """
    Implementación concreta de la Capa Sombra según Protocolo Kha0z.
    """
    
    def __init__(self):
        self.event_log: List[Dict[str, Any]] = []
        self.current_health = 0
    
    def intercept(self, signal: Any) -> TernaryState:
        """
        Intercepta y traduce señal a estado ternario.
        """
        if signal is None:
            return TernaryState.SOMBRA  # Ausencia = Inhibición
        
        if isinstance(signal, bool):
            return TernaryState.ORDEN if signal else TernaryState.KHAOZ
        
        if isinstance(signal, (int, float)):
            if signal > 0:
                return TernaryState.ORDEN
            elif signal < 0:
                return TernaryState.SOMBRA
            else:
                return TernaryState.KHAOZ
        
        # Para otros tipos, evaluar "presencia"
        if signal:
            return TernaryState.ORDEN
        return TernaryState.KHAOZ
    
    def calculate_health(self, states: List[TernaryState]) -> int:
        """
        Calcula salud del sistema: Health = Σ(states)
        El objetivo es mantener Health ≈ 0
        """
        self.current_health = sum(int(s) for s in states)
        return self.current_health
    
    def recommend_action(self, health: int) -> str:
        """
        Recomienda acción basada en la salud del sistema.
        
        - Health > +5 → Invocar procesos de limpieza (-1)
        - Health < -5 → Permitir nuevos procesos (+1)
        - Health ≈ 0 → Equilibrio óptimo
        """
        if health > HEALTH_THRESHOLD_HIGH:
            return "INVOKE_CLEANUP"  # Necesita procesos -1
        elif health < HEALTH_THRESHOLD_LOW:
            return "ALLOW_SPAWN"     # Necesita procesos +1
        else:
            return "EQUILIBRIUM"     # Estado Kha0z alcanzado
    
    def log_event(self, event_type: TernaryState, context: str = "") -> None:
        """Registra evento sin eliminar historia"""
        self.event_log.append({
            'type': int(event_type),
            'type_name': event_type.name,
            'context': context,
            'health_at_event': self.current_health
        })
    
    def check_annihilation(self, states: List[TernaryState]) -> List[Tuple[int, int]]:
        """
        Detecta pares adyacentes +1/-1 sin buffer 0 para aniquilación.
        Retorna índices de pares a aniquilar.
        """
        annihilations = []
        for i in range(len(states) - 1):
            current = states[i]
            next_state = states[i + 1]
            
            if (current == TernaryState.ORDEN and next_state == TernaryState.SOMBRA) or \
               (current == TernaryState.SOMBRA and next_state == TernaryState.ORDEN):
                annihilations.append((i, i + 1))
        
        return annihilations
    
    def execute_annihilation(self, states: List[TernaryState], 
                             pairs: List[Tuple[int, int]]) -> List[TernaryState]:
        """
        Ejecuta aniquilación: pares +1/-1 retornan a 0 (Kha0z)
        """
        result = list(states)
        for i, j in pairs:
            result[i] = TernaryState.KHAOZ
            result[j] = TernaryState.KHAOZ
            self.log_event(TernaryState.KHAOZ, f"Annihilation at {i},{j}")
        
        return result
