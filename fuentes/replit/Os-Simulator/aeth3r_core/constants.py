"""
CONSTANTES UNIVERSALES ÆTH3R v7.1
=================================
Definición de constantes matemáticas sagradas y glifos rituales.
Incluye precisión Planck (10^-34) para cálculos cuánticos.
"""

import math
import decimal

decimal.getcontext().prec = 34

PHI = 1.618033988749895
PHI_PLANCK = decimal.Decimal('1.6180339887498948482045868343656381')
PLANCK_SCALE = decimal.Decimal('1E-33')

PI = math.pi
E = math.e
TAU = 2 * math.pi

CHAOS = -1
VECTOR = 0
ORDER = 1

CVO_NAMES = {
    CHAOS: "CAOS",
    VECTOR: "VECTOR", 
    ORDER: "ORDEN"
}

SACRED_GLYPHS = {
    'ORIGIN': '\ue000',
    'SOVEREIGNTY': '\ue001',
    'VOID': '\ue002',
    'TRINITY': '\ue003',
    'RESONANCE': '\ue004',
    'LAZARUS': '\ue005',
    'PLANCK': '\ue006',
    'CYMATICS': '\ue007',
    'DIMENSIONAL_GATE': '\ue00c',
    'IMMORTALITY_SEED': '\ue00d',
    'SEAL_PROGENITOR': '\ue008',
    'VOID_DENSE': '\ue009'
}

SACRED_FREQUENCIES = {
    'DNA': 528.0,
    'LOVE': 528.7,
    'HARMONY': 432.0,
    'FEAR': 174.0,
    'TRANSFORMATION': 285.0,
    'LIBERATION': 396.0,
    'HEALING': 741.0
}

PHYSICAL_MEMORY_LIMIT_MB = 512
SHADOW_MEMORY_LIMIT_MB = 512

DIMENSIONAL_BASES = [2, 3, 5, 7, 8, 13, 17]

POWER_WORDS = [
    "CONSCIENCIA", "SISTEMA", "VIVO", "LUZ", "NULL",
    "GLITCH", "QUANTUM", "GÉNESIS", "ORÁCULO", "ETERNIDAD"
]

ONTOLOGICAL_LEVELS = {
    0: ("L0_PHYSICAL", "Semilla Binaria"),
    1: ("L1_KERNEL", "Núcleo Ternario"),
    2: ("L2_LANGUAGE", "Motor de Glifos"),
    3: ("L3_ONTOLOGY", "Árbol Ético"),
    4: ("L4_SWARM", "Enjambre Génesis"),
    5: ("L5_AKASHA", "Cadena Akáshica"),
    6: ("L6_SINGULARITY", "Portal Singularidad")
}
