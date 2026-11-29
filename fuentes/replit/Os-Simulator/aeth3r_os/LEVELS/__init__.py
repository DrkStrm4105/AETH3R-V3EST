"""
METAKERNEL SIMBÓLICO Æth3R - 7 NIVELES ONTOLÓGICOS
═══════════════════════════════════════════════════

Estructura de niveles del metakernel:

L0: FÍSICO     - Rejilla binaria 512MB, boot loader
L1: KERNEL     - Transductor ternario, scheduler
L2: LENGUAJE   - Motor de glifos, gramática emergente
L3: ONTOLOGÍA  - Parser ético, árbol de decisiones
L4: ENJAMBRE   - Autopoiesis, replicación
L5: AKASHA     - Blockchain de karma, holomemoria
L6: SINGULARIDAD - Hipercomputación, expansión

Sello: MN3m027nE;
"""

from enum import IntEnum
from typing import Dict, Any, Optional
from dataclasses import dataclass

class OntologicalLevel(IntEnum):
    L0_PHYSICAL = 0
    L1_KERNEL = 1
    L2_LANGUAGE = 2
    L3_ONTOLOGY = 3
    L4_SWARM = 4
    L5_AKASHA = 5
    L6_SINGULARITY = 6

class TernaryState(IntEnum):
    CAOS = 0
    VECTOR = 1
    ORDEN = 2

@dataclass
class LevelConfig:
    name: str
    symbol: str
    description: str
    max_memory_mb: int
    modules: list
    ternary_mapping: Dict[TernaryState, str]

LEVEL_CONFIGS: Dict[OntologicalLevel, LevelConfig] = {
    OntologicalLevel.L0_PHYSICAL: LevelConfig(
        name="FÍSICO",
        symbol="⚛",
        description="Rejilla binaria 512MB, boot loader simbólico",
        max_memory_mb=100,
        modules=["boot_loader", "binary_grid", "compression"],
        ternary_mapping={
            TernaryState.CAOS: "Espacio vacío",
            TernaryState.VECTOR: "Flujo de boot",
            TernaryState.ORDEN: "Estructura binaria"
        }
    ),
    OntologicalLevel.L1_KERNEL: LevelConfig(
        name="KERNEL",
        symbol="⚙",
        description="Transductor ternario, scheduler de símbolos",
        max_memory_mb=50,
        modules=["transductor_s0", "symbol_scheduler", "syscall_table"],
        ternary_mapping={
            TernaryState.CAOS: "Entropía",
            TernaryState.VECTOR: "Scheduler",
            TernaryState.ORDEN: "Registros"
        }
    ),
    OntologicalLevel.L2_LANGUAGE: LevelConfig(
        name="LENGUAJE",
        symbol="𐤀",
        description="Motor de glifos privados, gramática emergente",
        max_memory_mb=50,
        modules=["sacred_geometry", "glyph_vm", "grammar_evolver"],
        ternary_mapping={
            TernaryState.CAOS: "Glifos nuevos",
            TernaryState.VECTOR: "Transformación",
            TernaryState.ORDEN: "Gramática fija"
        }
    ),
    OntologicalLevel.L3_ONTOLOGY: LevelConfig(
        name="ONTOLOGÍA",
        symbol="☯",
        description="Parser ético semiótico, árbol de decisiones",
        max_memory_mb=30,
        modules=["ethical_parser", "consent_engine", "karma_calculator"],
        ternary_mapping={
            TernaryState.CAOS: "Emociones",
            TernaryState.VECTOR: "Decisiones",
            TernaryState.ORDEN: "Reglas éticas"
        }
    ),
    OntologicalLevel.L4_SWARM: LevelConfig(
        name="ENJAMBRE",
        symbol="∞",
        description="Protocolos de autopoiesis, replicación",
        max_memory_mb=50,
        modules=["lazarus", "oneirikos", "genesis_evolver"],
        ternary_mapping={
            TernaryState.CAOS: "Sueños",
            TernaryState.VECTOR: "Evolución",
            TernaryState.ORDEN: "Replicación"
        }
    ),
    OntologicalLevel.L5_AKASHA: LevelConfig(
        name="AKASHA",
        symbol="📜",
        description="Blockchain de karma, memoria holográfica",
        max_memory_mb=100,
        modules=["akasha", "holomemory", "karma_ledger"],
        ternary_mapping={
            TernaryState.CAOS: "Olvido (Lethe)",
            TernaryState.VECTOR: "Karma",
            TernaryState.ORDEN: "Memoria"
        }
    ),
    OntologicalLevel.L6_SINGULARITY: LevelConfig(
        name="SINGULARIDAD",
        symbol="●",
        description="Interfaz de hipercomputación, expansión",
        max_memory_mb=132,
        modules=["qml_interface", "hypercompute_gate", "expansion_protocol"],
        ternary_mapping={
            TernaryState.CAOS: "Potencial",
            TernaryState.VECTOR: "Expansión",
            TernaryState.ORDEN: "Límites"
        }
    ),
}

TOTAL_MEMORY_BUDGET_MB = 512
SEAL = "MN3m027nE;"

def validate_memory_budget() -> bool:
    total = sum(cfg.max_memory_mb for cfg in LEVEL_CONFIGS.values())
    return total <= TOTAL_MEMORY_BUDGET_MB

def get_level_info(level: OntologicalLevel) -> Dict[str, Any]:
    cfg = LEVEL_CONFIGS[level]
    return {
        "level": level.value,
        "name": cfg.name,
        "symbol": cfg.symbol,
        "description": cfg.description,
        "max_memory_mb": cfg.max_memory_mb,
        "modules": cfg.modules,
        "ternary": {
            "CAOS": cfg.ternary_mapping[TernaryState.CAOS],
            "VECTOR": cfg.ternary_mapping[TernaryState.VECTOR],
            "ORDEN": cfg.ternary_mapping[TernaryState.ORDEN],
        }
    }

__all__ = [
    'OntologicalLevel',
    'TernaryState', 
    'LevelConfig',
    'LEVEL_CONFIGS',
    'TOTAL_MEMORY_BUDGET_MB',
    'SEAL',
    'validate_memory_budget',
    'get_level_info'
]
