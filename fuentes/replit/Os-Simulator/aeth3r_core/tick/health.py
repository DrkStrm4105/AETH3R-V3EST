"""
aeth3r_core.tick.health — UnifiedTick C2.2.3
=============================================

Vector de salud sistémica. Anti-Goodhart total: NUNCA un escalar único.

**Tesis:**

Salud sistémica NO es un número. Es un vector de 7 componentes mínimos
declarados en `HEALTH_VECTOR_KEYS` (catálogo C2.2.1). Permitir un
`health_metric` escalar único colapsaría toda la dinámica del sistema
en una variable que un adapter podría optimizar individualmente
(Goodhart). Este módulo formaliza el vector como tipo de primer orden
y bloquea TODO helper que pretenda agregarlo a un escalar.

**Lo que este módulo NO ofrece:**

- `health_score`
- `health_metric_scalar`
- `overall_health`
- `average_health`
- `mean()`, `sum()`, `agg()` — ninguna función de colapso.

**Lo que sí ofrece:**

- `HealthVector` frozen dataclass (7 componentes en `[0.0, 1.0]`).
- `to_measurement()` / `from_measurement()` — round-trip con catálogo C2.2.1.
- `available_components()` / `missing_components()` / `is_complete_health_vector()`.
- `validate_health_vector(measurement, strict=False)` — report estructurado.

**Semántica de los componentes (importante para no malinterpretar):**

- `stability`: estabilidad observada (alto = bueno).
- `resilience`: capacidad de absorber perturbación (alto = bueno).
- `recovery`: velocidad de retorno a baseline tras perturbación (alto = bueno).
- `stress`: carga sistémica acumulada (alto = MALO, NO bueno).
- `damage_reduction`: reducción de daño contra escenario sin intervención (alto = bueno).
- `functional_improvement`: mejora de capacidad funcional vs baseline (alto = bueno).
- `maintenance_cost`: coste continuo de mantener el sistema operando (alto = MALO, NO bueno).

`stress` y `maintenance_cost` son **componentes de carga/coste**: NO se
invierten ni se "normalizan a positivo". El consumidor decide cómo
interpretar; este módulo solo preserva.

**Restricciones de import (puro):**

Solo `__future__`, `dataclasses`, `numbers`, `typing`,
`aeth3r_core.tick.measurement`. Cero Flask, DB, sockets, numpy,
adapters, validator. Verificado por test AST + test de import.
"""

from __future__ import annotations

import math
import numbers
from dataclasses import dataclass, field, fields
from typing import Any, List, Mapping, Tuple

from aeth3r_core.tick.measurement import HEALTH_VECTOR_KEYS


# ─── Mapeo atributo corto ↔ clave canónica con prefijo `health_` ───

#: Orden canónico de los 7 componentes (alineado con HEALTH_VECTOR_KEYS).
#: NO ordenar alfabéticamente: el orden de declaración es semántico
#: (positivos primero, cargas después).
COMPONENT_ATTRS: Tuple[str, ...] = (
    "stability",
    "resilience",
    "recovery",
    "stress",
    "damage_reduction",
    "functional_improvement",
    "maintenance_cost",
)

#: Componentes de carga/coste (alto = peor). NO se invierten.
LOAD_COMPONENTS: frozenset = frozenset({"stress", "maintenance_cost"})

#: Rango canónico para C2.2.3. Componentes con escala distinta
#: quedan diferidos a C2.4+.
RANGE_MIN: float = 0.0
RANGE_MAX: float = 1.0


def _attr_to_canonical(attr: str) -> str:
    """`stability` → `health_stability`."""
    return f"health_{attr}"


def _canonical_to_attr(key: str) -> str:
    """`health_stability` → `stability`. Asume prefijo presente."""
    return key[len("health_"):] if key.startswith("health_") else key


# ─── Validación interna ─────────────────────────────────────────────


def _validate_value(attr: str, value: Any) -> str:
    """Devuelve mensaje de error o cadena vacía si OK."""
    # bool es subtipo de int, pero NO lo aceptamos: salud no es booleano.
    if isinstance(value, bool):
        return (
            f"component_not_numeric:health_{attr}: bool is not accepted "
            f"(salud no es booleano)"
        )
    if not isinstance(value, numbers.Real) or isinstance(value, complex):
        return (
            f"component_not_numeric:health_{attr}: "
            f"got {type(value).__name__}"
        )
    f = float(value)
    # Hardening (code review C2.2.3): NaN/+inf/-inf burlan el check
    # de rango porque toda comparacion contra NaN es False. Rechazamos
    # explicitamente no finitos ANTES del rango para que la garantia
    # "componentes en [0, 1]" sea realmente sound.
    if not math.isfinite(f):
        return (
            f"component_not_finite:health_{attr}={f!r} "
            f"(NaN/+inf/-inf prohibido; salud requiere valor finito)"
        )
    if f < RANGE_MIN or f > RANGE_MAX:
        return (
            f"component_out_of_range:health_{attr}={f} "
            f"(allowed [{RANGE_MIN}, {RANGE_MAX}])"
        )
    return ""


# ─── Reporte de validación ──────────────────────────────────────────


@dataclass(frozen=True)
class HealthVectorValidationReport:
    """Resultado inmutable de `validate_health_vector`."""

    valid: bool
    errors: Tuple[str, ...] = field(default_factory=tuple)
    warnings: Tuple[str, ...] = field(default_factory=tuple)

    def __bool__(self) -> bool:
        return self.valid


# ─── HealthVector frozen ────────────────────────────────────────────


@dataclass(frozen=True)
class HealthVector:
    """Vector de salud de 7 componentes en `[0.0, 1.0]`.

    Frozen por diseño: una vez construido es auditable e inmutable.

    Construcción:
        HealthVector(stability=.., resilience=.., recovery=..,
                     stress=.., damage_reduction=..,
                     functional_improvement=.., maintenance_cost=..)

    Construcción desde dict canónico (con prefijo `health_`):
        HealthVector.from_measurement({"health_stability": 0.9, ...})

    Anti-Goodhart: NO existe constructor desde un único escalar. Si
    intentas `HealthVector(0.95)` el dataclass rechaza por argumentos
    posicionales insuficientes (Python lo refuerza estructuralmente).
    """

    stability: float
    resilience: float
    recovery: float
    stress: float
    damage_reduction: float
    functional_improvement: float
    maintenance_cost: float

    def __post_init__(self) -> None:
        # Validamos cada componente al construir. Inmutable después.
        errors: List[str] = []
        for attr in COMPONENT_ATTRS:
            val = getattr(self, attr)
            err = _validate_value(attr, val)
            if err:
                errors.append(err)
        if errors:
            raise ValueError(
                f"HealthVector construction failed: {'; '.join(errors)}"
            )

    # ── Serialización ─────────────────────────────────────────────

    def to_measurement(self) -> dict:
        """Devuelve dict con las 7 claves canónicas (`health_*`)."""
        return {
            _attr_to_canonical(attr): float(getattr(self, attr))
            for attr in COMPONENT_ATTRS
        }

    @classmethod
    def from_measurement(
        cls,
        measurement: Mapping[str, Any],
    ) -> "HealthVector":
        """Constructor estricto: exige las 7 claves canónicas presentes.

        Reglas:
          - cualquier clave `health_metric` presente en el dict (escalar
            o no) → `ValueError`. La sola presencia de la clave es
            sospecha de colapso a escalar; alineado con regla dura del
            validator C2.2.5 (anti-Goodhart C2.2.3).
          - falta cualquiera de las 7 claves canónicas → `ValueError`.
          - claves canónicas pero valores no numéricos / fuera de rango
            → `ValueError` (vía `__post_init__`).

        NO consume ni rechaza claves extra (responsabilidad del validador
        canónico C2.2.5; aquí preservamos el contrato de tipo).
        """
        if not isinstance(measurement, Mapping):
            raise TypeError(
                f"from_measurement requires Mapping, got "
                f"{type(measurement).__name__}"
            )
        if "health_metric" in measurement:
            raise ValueError(
                "forbidden_scalar_health_metric: 'health_metric' is a "
                "scalar shortcut prohibited by C2.2.3 (anti-Goodhart). "
                "Use the 7 canonical health_* components instead."
            )
        missing = tuple(
            k for k in HEALTH_VECTOR_KEYS if k not in measurement
        )
        if missing:
            raise ValueError(
                f"missing_health_components: strict construction requires "
                f"all 7 components; missing={list(missing)}"
            )
        kwargs = {
            _canonical_to_attr(k): measurement[k]
            for k in HEALTH_VECTOR_KEYS
        }
        return cls(**kwargs)


# ─── Helpers funcionales ────────────────────────────────────────────


def available_components(
    measurement: Mapping[str, Any],
) -> Tuple[str, ...]:
    """Claves de `HEALTH_VECTOR_KEYS` presentes en `measurement`.

    Devuelve en orden canónico (orden de `HEALTH_VECTOR_KEYS`).
    """
    if not isinstance(measurement, Mapping):
        return ()
    return tuple(k for k in HEALTH_VECTOR_KEYS if k in measurement)


def missing_components(
    measurement: Mapping[str, Any],
) -> Tuple[str, ...]:
    """Claves de `HEALTH_VECTOR_KEYS` ausentes en `measurement`."""
    if not isinstance(measurement, Mapping):
        return tuple(HEALTH_VECTOR_KEYS)
    return tuple(k for k in HEALTH_VECTOR_KEYS if k not in measurement)


def is_complete_health_vector(measurement: Mapping[str, Any]) -> bool:
    """True ⇔ las 7 claves canónicas están presentes."""
    return len(missing_components(measurement)) == 0


def validate_health_vector(
    measurement: Mapping[str, Any],
    strict: bool = False,
) -> HealthVectorValidationReport:
    """Valida un dict como vector de salud SIN construir el objeto.

    Modo `strict=False` (default):
      - faltan componentes → warning `incomplete_health_vector:<k>`.
    Modo `strict=True`:
      - faltan componentes → error `missing_health_component:<k>`.

    SIEMPRE error (independiente de strict):
      - `health_metric` escalar presente → `forbidden_scalar_health_metric`.
      - componente canónico no numérico → `component_not_numeric:<k>:...`.
      - componente canónico fuera de rango → `component_out_of_range:<k>=...`.

    Warnings (independientes de strict):
      - claves `health_*` no canónicas → `non_canonical_health_component:<k>`.

    NO muta `measurement`. Puro.
    """
    errors: List[str] = []
    warnings_: List[str] = []

    if not isinstance(measurement, Mapping):
        errors.append(
            f"measurement_not_mapping: got {type(measurement).__name__}"
        )
        return HealthVectorValidationReport(
            valid=False, errors=tuple(errors), warnings=tuple(warnings_)
        )

    # Anti-Goodhart hard.
    if "health_metric" in measurement:
        errors.append(
            "forbidden_scalar_health_metric: 'health_metric' scalar "
            "is prohibited by C2.2.3 (anti-Goodhart)."
        )

    # Validar valores de componentes canónicos presentes.
    for k in HEALTH_VECTOR_KEYS:
        if k not in measurement:
            continue
        attr = _canonical_to_attr(k)
        msg = _validate_value(attr, measurement[k])
        if msg:
            errors.append(msg)

    # Faltantes.
    missing = missing_components(measurement)
    if missing:
        for k in missing:
            if strict:
                errors.append(f"missing_health_component:{k}")
            else:
                warnings_.append(f"incomplete_health_vector:{k}")

    # Claves health_* no canónicas (ej: `health_imaginary_axis`).
    # SOLO consideramos las que parecen ser intentos de health components
    # pero no están en el catálogo. NO incluye `health_metric` (ya
    # capturado como error duro arriba).
    canon_set = set(HEALTH_VECTOR_KEYS)
    for k in measurement:
        if not isinstance(k, str):
            continue
        if not k.startswith("health_"):
            continue
        if k == "health_metric":
            continue
        if k in canon_set:
            continue
        warnings_.append(f"non_canonical_health_component:{k}")

    return HealthVectorValidationReport(
        valid=len(errors) == 0,
        errors=tuple(errors),
        warnings=tuple(warnings_),
    )


# ─── Anti-aggregation guard (test-friendly) ─────────────────────────

#: Lista explícita de nombres de helpers PROHIBIDOS. Tests verifican
#: que ninguno existe en este módulo. Si en el futuro alguien intenta
#: añadir un colapso a escalar, romperá el test.
FORBIDDEN_AGGREGATION_HELPERS: Tuple[str, ...] = (
    "health_score",
    "health_metric_scalar",
    "overall_health",
    "average_health",
    "mean_health",
    "sum_health",
    "aggregate_health",
    "compose_health_metric",
)


__all__ = [
    "COMPONENT_ATTRS",
    "LOAD_COMPONENTS",
    "RANGE_MIN",
    "RANGE_MAX",
    "FORBIDDEN_AGGREGATION_HELPERS",
    "HealthVector",
    "HealthVectorValidationReport",
    "available_components",
    "missing_components",
    "is_complete_health_vector",
    "validate_health_vector",
]
