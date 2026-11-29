"""
SistemaGPT - Kernel Tripartito
Arquitectura de tres capas según el Manual de Diseño

Layer 1: Physical (Binary/Legacy) - core/layers/physical.py
Layer 2: Shadow (Ternary Logic/Balancer) - core/layers/shadow.py  
Layer 3: Cognitive (Neural/LLM Agent) - core/layers/cognitive.py
"""

from core.layers.shadow import ShadowLayer, binary_to_ternary_shadow
from core.layers.physical import PhysicalLayer
from core.layers.cognitive import CognitiveLayer

__all__ = [
    'ShadowLayer',
    'PhysicalLayer', 
    'CognitiveLayer',
    'binary_to_ternary_shadow'
]
