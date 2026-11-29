"""
aeth3r_core.tick.measurement — Catálogo de claves canónicas de measurement
==========================================================================

Sub-paso C2.2.1 del UnifiedTick. Spec autorizada: docs/C2_2_SPEC.md §1
y §2.1. Módulo PURO: no importa Flask, DB, adapters, numpy ni nada del
runtime. Solo declara el catálogo + helpers de validación de forma.

Principio rector (C2.2 §0):
    measurement = telemetría observable.
    NO control. NO precio. NO score absoluto.

Reglas absolutas (heredadas):
    - NO toca Protocol C1.
    - NO toca adapters.
    - NO toca registry/validator (extensiones del validator viven en
      aeth3r_core/tick/validator.py — sub-paso C2.2.5).

Convención de nombres:
    - snake_case obligatorio.
    - sufijo de unidad/componente cuando ayuda (kwh, ms, mb, ratio).
    - prefijo de grupo en la mayoría de claves (physical_*, economic_*,
      health_*). Excepciones documentadas: scores composite y métricas
      de transición/red ya tienen nombre canonizado por adapters
      existentes (tick, total_ticks, peer_count, ...).

`health_metric` como escalar único NO existe en este catálogo. Tiene
que descomponerse en HEALTH_VECTOR_KEYS (7 componentes mínimos
fijados por spec C2.2.3).
"""

from __future__ import annotations

from types import MappingProxyType
from typing import Mapping, Optional


# ──────────────────────────────────────────────────────────────────────
# §1. Claves canónicas escalares — agrupadas por grupo semántico
# ──────────────────────────────────────────────────────────────────────

PHYSICAL_KEYS: frozenset[str] = frozenset({
    "physical_cost_kwh",
    "physical_cost_compute_ms",
    "physical_cost_memory_mb",
    "physical_cost_io_ops",
})

ECONOMIC_KEYS: frozenset[str] = frozenset({
    "economic_value_delta",
    "economic_liquidity_delta",
    "economic_settlement_value",
    "economic_risk_delta",
})

HEALTH_KEYS: frozenset[str] = frozenset({
    "health_stability",
    "health_resilience",
    "health_recovery",
    "health_stress",
    "health_damage_reduction",
    "health_functional_improvement",
    "health_maintenance_cost",
})

TRANSFORMATION_KEYS: frozenset[str] = frozenset({
    "transformation_score",
    "circularity_score",
    "auditability_score",
    "evidence_quality",
})

TRANSITION_KEYS: frozenset[str] = frozenset({
    "tick",
    "total_ticks",
    "phase_progress",
    "duration_ms",
})

NETWORK_KEYS: frozenset[str] = frozenset({
    "peer_count",
    "contract_count",
    "network_health_score",
    "avg_trust",
    "diversity",
    "cohesion",
})


# ──────────────────────────────────────────────────────────────────────
# §2. Health vector canon (C2.2.3)
#
# health_metric NO es escalar único — debe descomponerse en estos 7
# componentes. Anti-Goodhart: si un adapter declara "health_metric=0.95"
# sin descomponer, el validator C2.2.5 lo rechaza.
# ──────────────────────────────────────────────────────────────────────

HEALTH_VECTOR_KEYS: tuple[str, ...] = (
    "health_stability",
    "health_resilience",
    "health_recovery",
    "health_stress",
    "health_damage_reduction",
    "health_functional_improvement",
    "health_maintenance_cost",
)


# ──────────────────────────────────────────────────────────────────────
# §3. Mapping grupo → claves (orden de búsqueda fijo, determinístico)
# ──────────────────────────────────────────────────────────────────────

_CANONICAL_GROUPS_RAW: dict[str, frozenset[str]] = {
    "physical":       PHYSICAL_KEYS,
    "economic":       ECONOMIC_KEYS,
    "health":         HEALTH_KEYS,
    "transformation": TRANSFORMATION_KEYS,
    "transition":     TRANSITION_KEYS,
    "network":        NETWORK_KEYS,
}

# Vista de solo-lectura: previene mutación accidental desde fuera del módulo
# (consumidores como el validator C2.2.5 o tests no pueden reasignar grupos).
# El orden de iteración se mantiene determinístico (insertion order).
CANONICAL_GROUPS: Mapping[str, frozenset[str]] = MappingProxyType(_CANONICAL_GROUPS_RAW)

# Catálogo plano para checks rápidos
ALL_CANONICAL_KEYS: frozenset[str] = frozenset().union(*CANONICAL_GROUPS.values())


# ──────────────────────────────────────────────────────────────────────
# §4. Helpers puros
# ──────────────────────────────────────────────────────────────────────

def is_canonical_measurement_key(key: str) -> bool:
    """
    True si `key` está en el catálogo canónico C2.2.1.

    Forensic-honesty: NO acepta ningún alias, ninguna variante,
    ningún prefijo. Solo claves exactas. Si un adapter declara
    `wallet_klein_spillover`, NO es canónica — es local-de-adapter
    (el validator C2.2.5 emite warning, no error).
    """
    return key in ALL_CANONICAL_KEYS


def measurement_group(key: str) -> Optional[str]:
    """
    Devuelve el nombre del grupo al que pertenece `key`, o None si no
    es canónica. Búsqueda determinística por orden de CANONICAL_GROUPS.
    """
    for group_name, group_keys in CANONICAL_GROUPS.items():
        if key in group_keys:
            return group_name
    return None


def unknown_measurement_keys(measurement: Mapping[str, float]) -> tuple[str, ...]:
    """
    Devuelve tupla ordenada (orden alfabético determinístico) con las
    claves de `measurement` que NO están en el catálogo canónico.

    Útil para warnings del validator C2.2.5 (`non_canonical_measurement_key`).
    """
    return tuple(sorted(k for k in measurement if k not in ALL_CANONICAL_KEYS))


def has_health_vector_component(measurement: Mapping[str, float]) -> bool:
    """
    True si `measurement` contiene al menos UN componente del health
    vector canónico (HEALTH_VECTOR_KEYS).

    Útil para detectar anti-pattern Goodhart: un adapter que declara
    health sin descomponer (ej: `health_metric=0.95` solo) → False
    aquí + warning del validator.
    """
    return any(k in measurement for k in HEALTH_VECTOR_KEYS)


__all__ = [
    "PHYSICAL_KEYS",
    "ECONOMIC_KEYS",
    "HEALTH_KEYS",
    "TRANSFORMATION_KEYS",
    "TRANSITION_KEYS",
    "NETWORK_KEYS",
    "HEALTH_VECTOR_KEYS",
    "CANONICAL_GROUPS",
    "ALL_CANONICAL_KEYS",
    "is_canonical_measurement_key",
    "measurement_group",
    "unknown_measurement_keys",
    "has_health_vector_component",
]
