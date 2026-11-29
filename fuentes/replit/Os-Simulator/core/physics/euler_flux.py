"""
SistemaGPT - Physics Layer: Euler Flux
Probabilidad y pulso matemático basado en la Identidad de Euler

Protocolo Euler: Pulso matemático basado en π/e
- euler_pulse(tick) genera onda de probabilidad "viva"
- Ritmo no repetitivo debido a relación irracional π/e
"""
import math
from typing import Optional, Dict, Any

EULER_SPARK_THRESHOLD = 0.9
EULER_DECAY_THRESHOLD = 0.1
EULER_RESONANCE_LOW = 0.48
EULER_RESONANCE_HIGH = 0.52


def euler_tide(tick: int, base_n: int, x: float = 1.0) -> float:
    """
    Marea de Euler usando la ecuación extendida: e^(iπ) + 1 - (n*x) = 0
    
    Donde n es la Base Actual (2 o 10).
    - En modo Binario (n=2): Mareas suaves
    - En modo Decimal (n=10): Mareas violentas
    
    Returns:
        Intensidad de marea escalada por la base
    """
    euler_base = math.sin(tick * math.pi / math.e)
    tide_intensity = euler_base * (base_n * x)
    return tide_intensity


def euler_pulse(tick: int, radius: int = 1) -> float:
    """
    Protocolo Euler: Pulso matemático ESCALAR basado en la Identidad de Euler.
    
    La intensidad escala con el radio del sistema:
    euler_intensity = sin(tick * π / e) * radius
    
    Args:
        tick: Contador de tiempo del kernel
        radius: Radio del sistema (1=Cuántico, 10=Sistémico, 100=Cósmico)
    
    Returns: valor entre -radius y +radius
    """
    return math.sin(tick * math.pi / math.e) * radius


def euler_pulse_normalized(tick: int) -> float:
    """
    Versión normalizada 0-1 del pulso Euler para UI.
    """
    return (math.sin(tick * math.pi / math.e) + 1) / 2


def process_euler_event(
    euler_intensity: float, 
    system_radius: int,
    current_health: int,
    quantum_state: Dict[str, Any]
) -> tuple:
    """
    Protocolo Euler ESCALAR: Procesa eventos espontáneos basados en intensidad.
    
    Returns: (event_description, health_delta, entropy_reset)
    """
    event = None
    health_delta = 0
    entropy_reset = False
    
    spark_threshold = 0.9 * system_radius
    decay_threshold = -0.9 * system_radius
    resonance_band = 0.05 * system_radius
    
    if euler_intensity > spark_threshold:
        health_delta = 1
        event = f"[SPARK] +1 Health={current_health + health_delta}"
        
    elif euler_intensity < decay_threshold:
        health_delta = -1
        event = f"[DECAY] -1 Health={current_health + health_delta}"
        
    elif abs(euler_intensity) < resonance_band:
        entropy_reset = True
        event = "[RESONANCE] Entropy→0"
    
    return (event, health_delta, entropy_reset)
