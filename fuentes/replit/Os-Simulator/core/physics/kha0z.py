"""
SistemaGPT - Physics Layer: Kha0z Protocol
Lógica Ternaria Balanceada y Aniquilación

Kha0z Protocol:
- 0 = Kha0z/Potencial (maximum entropy potential, NOT "off")
- +1 = Orden (positive, order, structure)
- -1 = Sombra (negative, shadow, antimateria)
- Annihilation: Adjacent +1/-1 without 0 buffer → both return to Kha0z
"""
import math
from typing import Union

MEMORY_SIZE = 64

PHANTOM_POLARITY = 11

BASE_BINARY = 2
BASE_TERNARY = 3
BASE_DECIMAL = 10
BASE_SECRET = 11


def scale_decimal_to_binary(value: int) -> int:
    """
    Ley de Escalado: 10^k → 2^k
    
    Convierte magnitudes decimales a peso interno binario.
    Fórmula: 2^(log10(value))
    """
    if value <= 0:
        return 0
    return int(2 ** math.log10(value))


def interpret_signal(value: int, base_mode: int = BASE_DECIMAL) -> Union[int, None, str]:
    """
    La Base es la Llave: Interpreta la magnitud de una señal según el contexto de base.
    
    Returns:
        Magnitud interpretada según la base activa
        None si el proceso es NULL (invisible)
        'PHANTOM' si el proceso existe pero es invisible al radar visual
    """
    if value == 11:
        return 'PHANTOM'
    
    if base_mode == BASE_BINARY:
        if value <= 0:
            return 0
        internal_weight = math.log2(value + 1)
        result = max(1, int(round(internal_weight)))
        if result == 11:
            return 'PHANTOM'
        return result
    elif base_mode == BASE_TERNARY:
        if value <= 0:
            return 0
        internal_weight = math.log(value + 1, 3)
        result = max(1, int(round(internal_weight)))
        if result == 11:
            return 'PHANTOM'
        return result
    elif base_mode == BASE_SECRET:
        if value == 11:
            return 'PHANTOM'
        if value <= 0:
            return 0
        internal_weight = math.log2(value + 1)
        result = max(1, int(round(internal_weight)))
        if result == 11:
            return 'PHANTOM'
        return result
    else:
        result = value
        if result == 11:
            return 'PHANTOM'
        return result


def allocate_memory_with_annihilation(
    memory_map: list, 
    blocks: int, 
    polarity: int, 
    phantom: bool = False
) -> tuple:
    """
    Allocate memory blocks with ternary polarity.
    Returns (success, start_index, annihilation_events, updated_memory_map)
    
    Kha0z Protocol:
    - If + block placed adjacent to - block (without 0 buffer), annihilation occurs
    - Both blocks return to 0 (Kha0z)
    """
    start_idx = -1
    count = 0
    for i, val in enumerate(memory_map):
        if val == 0:
            if count == 0:
                start_idx = i
            count += 1
            if count >= blocks:
                break
        else:
            count = 0
            start_idx = -1
    
    if count < blocks:
        return (False, -1, [], memory_map)
    
    updated_map = memory_map.copy()
    for i in range(start_idx, start_idx + blocks):
        if phantom:
            updated_map[i] = PHANTOM_POLARITY
        else:
            updated_map[i] = polarity
    
    annihilation_events = []
    for i in range(start_idx, start_idx + blocks):
        if i > 0 and updated_map[i] != 0 and updated_map[i-1] != 0:
            if updated_map[i] == -updated_map[i-1]:
                annihilation_events.append((i-1, i))
        if i < len(updated_map) - 1 and updated_map[i] != 0 and updated_map[i+1] != 0:
            if updated_map[i] == -updated_map[i+1]:
                if (i, i+1) not in annihilation_events:
                    annihilation_events.append((i, i+1))
    
    for (a, b) in annihilation_events:
        updated_map[a] = 0
        updated_map[b] = 0
    
    return (True, start_idx, annihilation_events, updated_map)


def get_base_name(base_mode: int) -> str:
    """Convert base mode to display name."""
    if base_mode == BASE_BINARY:
        return 'BINARY'
    elif base_mode == BASE_TERNARY:
        return 'TERNARY'
    elif base_mode == BASE_SECRET:
        return 'SECRET'
    else:
        return 'DECIMAL'
