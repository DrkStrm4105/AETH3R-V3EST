"""
aeth3r_core.tick.measurement_structured — UnifiedTick C2.2.2
=============================================================

Convención experimental para medidas estructuradas que NO caben bien en
`measurement: Dict[str, float]` plano del Protocol C1.

**Tesis:**

`measurement` plano es suficiente para escalares (energy, time, count).
Pero hay tres tipos de medida que NO son escalar único y necesitan
estructura:

  1. `health_metric` → vector de 7 componentes (anti-Goodhart C2.2.3).
  2. `transformation_evidence` → evidencia de capacidad nueva ganada.
  3. `transition_semantics` → metadata sobre QUÉ tipo de transición.

En vez de modificar el Protocol C1 (que rompería contrato), declaramos
una convención sobre `state_delta`:

```python
state_delta["__measurement_structured__"] = {
    "health_metric": {...vector dict...},
    "transformation_evidence": {...evidence dict...},
    "transition_semantics": {...semantics dict...},
}
```

El prefijo `__` señala campo experimental (mismo patrón que
`__branch_events__` canonizado en §C2.X #6 del Protocol C1).

**Restricciones de import (puro):**

Solo `__future__`, `dataclasses`, `numbers`, `typing`,
`aeth3r_core.tick.measurement`, `aeth3r_core.tick.health`. Cero Flask,
DB, sockets, numpy, adapters, validator. Verificado por test.
"""

from __future__ import annotations

import numbers
from dataclasses import dataclass, field
from typing import Any, List, Mapping, Optional, Tuple

from aeth3r_core.tick.health import (
    HEALTH_VECTOR_KEYS,
    validate_health_vector,
)


#: Clave canónica dentro de `state_delta`. Prefijo `__` señala
#: convención experimental (paralelo a `__branch_events__`).
MEASUREMENT_STRUCTURED_KEY: str = "__measurement_structured__"

#: Subkeys aceptadas. Cualquier otra → error.
#: NO se abre a todos los grupos del catálogo C2.2.1; se reserva para
#: lo que NO cabe bien en `measurement` plano.
#:
#: - `health_metric` (C2.2.2/C2.2.3) — vector de salud sistémica.
#: - `transformation_evidence` (C2.2.2) — evidencia de capacidad nueva.
#: - `transition_semantics` (C2.2.2) — metadata sobre tipo de transición.
#: - `value_mapping` (C2.2.4) — clasificación estructural 8-D del
#:   tipo de valor/dinero/activo participante.
STRUCTURED_SUBKEYS: Tuple[str, ...] = (
    "health_metric",
    "transformation_evidence",
    "transition_semantics",
    "value_mapping",
)

#: Claves conocidas de `transition_semantics`. Otras → warning.
#: NO se exige presencia de ninguna; el dict puede ser parcial.
TRANSITION_SEMANTICS_KNOWN_KEYS: Tuple[str, ...] = (
    "finality",
    "reversibility",
    "permissioning",
    "settlement_layer",
    "policy_constraint",
    "auditability",
)

#: Tipos JSON-like aceptados como valores de `transformation_evidence`.
#: Recursivo en list/dict. NO acepta sets, tuples, bytes, custom objects.
_JSON_LIKE_PRIMITIVES = (str, int, float, bool, type(None))


# ─── Reporte de validación ──────────────────────────────────────────


@dataclass(frozen=True)
class StructuredMeasurementReport:
    """Resultado inmutable de `validate_structured`."""

    valid: bool
    errors: Tuple[str, ...] = field(default_factory=tuple)
    warnings: Tuple[str, ...] = field(default_factory=tuple)

    def __bool__(self) -> bool:
        return self.valid


# ─── Helpers de extracción / construcción ───────────────────────────


def extract_structured(state_delta: Any) -> Optional[Any]:
    """Devuelve el valor de `state_delta[MEASUREMENT_STRUCTURED_KEY]` o None.

    Diseño:
      - `state_delta` no es Mapping → None.
      - clave ausente → None.
      - clave presente → devuelve el valor crudo (incluso si no-dict),
        para que `validate_structured` lo reporte.

    NO muta `state_delta`. NO hace copy.
    """
    if not isinstance(state_delta, Mapping):
        return None
    if MEASUREMENT_STRUCTURED_KEY not in state_delta:
        return None
    return state_delta[MEASUREMENT_STRUCTURED_KEY]


def embed_structured(state_delta: Mapping[str, Any], **subkeys: Any) -> dict:
    """Devuelve un nuevo `state_delta` con `__measurement_structured__`.

    Reglas:
      - puro: NO muta `state_delta` ni los dicts internos referenciados.
      - rechaza subkeys no incluidas en `STRUCTURED_SUBKEYS` con
        `ValueError(unknown_structured_subkey:<k>)`.
      - si `state_delta` ya contenía `__measurement_structured__`, los
        subkeys nuevos se fusionan SOBRE el existente (las claves nuevas
        sobreescriben las viejas en colisión).
      - si no se pasan subkeys, devuelve copia de `state_delta` sin
        tocar `__measurement_structured__`.
    """
    if not isinstance(state_delta, Mapping):
        raise TypeError(
            f"embed_structured requires Mapping state_delta, got "
            f"{type(state_delta).__name__}"
        )
    unknown = tuple(k for k in subkeys if k not in STRUCTURED_SUBKEYS)
    if unknown:
        raise ValueError(
            f"unknown_structured_subkey:{sorted(unknown)} "
            f"(allowed={list(STRUCTURED_SUBKEYS)})"
        )

    new_sd = dict(state_delta)
    if not subkeys:
        return new_sd

    existing = new_sd.get(MEASUREMENT_STRUCTURED_KEY)
    if isinstance(existing, Mapping):
        merged = dict(existing)
    else:
        # Si existía pero no era dict, lo descartamos al fusionar
        # (el caller debe corregir el estado previo). Reportamos en
        # validate; embed solo construye limpio.
        merged = {}
    merged.update(subkeys)
    new_sd[MEASUREMENT_STRUCTURED_KEY] = merged
    return new_sd


# ─── Validación interna ─────────────────────────────────────────────


#: Profundidad máxima de recursión en `_is_json_like`. Suficiente
#: para payloads legítimos de evidencia/semantics; previene
#: stack-overflow en estructuras patológicas. Junto con el set de IDs
#: vistos, garantiza terminación en grafos cíclicos reales.
_JSON_LIKE_MAX_DEPTH: int = 16


def _is_json_like(
    value: Any,
    _depth: int = 0,
    _seen: Optional[set] = None,
) -> bool:
    """True ⇔ value es JSON-like (str/int/float/bool/None/list/dict).

    Hardening (post code-review):
      - `_seen: set[id]` detecta ciclos reales (self-referential dicts,
        listas que se contienen). Sin esto, una estructura con ciclo
        "ganaba" porque la profundidad solo se cortaba a 6.
      - `_JSON_LIKE_MAX_DEPTH = 16` reduce falsos negativos en payloads
        legítimos profundos (era 6).

    NO muta `_seen` del caller (cada nivel decide si añadir su id).
    """
    if _depth > _JSON_LIKE_MAX_DEPTH:
        return False
    # bool es subtipo de int; OK aceptarlo.
    if isinstance(value, _JSON_LIKE_PRIMITIVES):
        return True
    if isinstance(value, (list, dict)):
        if _seen is None:
            _seen = set()
        vid = id(value)
        if vid in _seen:
            # Ciclo detectado: NO es JSON-serializable.
            return False
        _seen = _seen | {vid}  # nuevo set por nivel; no muta el del caller
        if isinstance(value, list):
            return all(
                _is_json_like(v, _depth + 1, _seen) for v in value
            )
        return all(
            isinstance(k, str) and _is_json_like(v, _depth + 1, _seen)
            for k, v in value.items()
        )
    return False


def _validate_health_metric_subkey(
    hm: Any,
    errors: List[str],
    warnings_: List[str],
) -> None:
    """Valida `structured["health_metric"]`. Reusa health validator."""
    if not isinstance(hm, dict):
        # Mensaje canónico: el validator C2.2.5 ya lo emite con este
        # nombre exacto; lo reusamos para coherencia.
        errors.append(
            f"health_metric_structured_not_dict: "
            f"got {type(hm).__name__} (must be dict of "
            f"HEALTH_VECTOR_KEYS components)"
        )
        return

    # Claves desconocidas → warning (mismo label del validator C2.2.5).
    for k in hm:
        if not isinstance(k, str):
            errors.append(
                f"structured_health_key_not_string: "
                f"got {type(k).__name__}"
            )
            continue
        if k not in HEALTH_VECTOR_KEYS and k != "health_metric":
            warnings_.append(f"structured_health_unknown_component:{k}")

    # Delegar validación de valores al health validator (strict=False).
    # NO exige vector completo (faltantes son warning).
    rep = validate_health_vector(hm, strict=False)
    for e in rep.errors:
        errors.append(f"structured_health:{e}")
    for w in rep.warnings:
        # Filtramos `non_canonical_health_component` para no duplicar
        # con el warning local arriba (mismo origen, distinto label).
        if w.startswith("non_canonical_health_component:"):
            continue
        warnings_.append(f"structured_health:{w}")


def _validate_transformation_evidence_subkey(
    te: Any,
    errors: List[str],
) -> None:
    """Valida `structured["transformation_evidence"]`. Schema libre,
    forma mínima."""
    if not isinstance(te, dict):
        # Reuso label canónico del validator C2.2.5.
        errors.append(
            f"transformation_evidence_not_dict: got {type(te).__name__}"
        )
        return
    if len(te) == 0:
        errors.append(
            "transformation_evidence_empty: declared but no fields "
            "(omit the subkey if no evidence to report)"
        )
        return
    for k, v in te.items():
        if not isinstance(k, str):
            errors.append(
                f"transformation_evidence_key_not_string: "
                f"got {type(k).__name__}"
            )
            continue
        if not _is_json_like(v):
            errors.append(
                f"transformation_evidence_value_not_json_like:{k}: "
                f"got {type(v).__name__}"
            )


def _validate_transition_semantics_subkey(
    ts: Any,
    errors: List[str],
    warnings_: List[str],
) -> None:
    """Valida `structured["transition_semantics"]`. Schema libre con
    warning para claves no conocidas."""
    if not isinstance(ts, dict):
        errors.append(
            f"transition_semantics_not_dict: got {type(ts).__name__}"
        )
        return
    if len(ts) == 0:
        errors.append(
            "transition_semantics_empty: declared but no fields "
            "(omit the subkey if no semantics to report)"
        )
        return
    known = set(TRANSITION_SEMANTICS_KNOWN_KEYS)
    for k, v in ts.items():
        if not isinstance(k, str):
            errors.append(
                f"transition_semantics_key_not_string: "
                f"got {type(k).__name__}"
            )
            continue
        if k not in known:
            warnings_.append(
                f"transition_semantics_unknown_key:{k}"
            )
        if not _is_json_like(v):
            errors.append(
                f"transition_semantics_value_not_json_like:{k}: "
                f"got {type(v).__name__}"
            )


def _validate_value_mapping_subkey(
    vm: Any,
    errors: List[str],
    warnings_: List[str],
) -> None:
    """Valida `structured["value_mapping"]` delegando al módulo
    `aeth3r_core.tick.value_mapping`.

    Reglas (delegadas):
      - no dict → error `structured_value_mapping:value_mapping_not_dict`.
      - dimensión faltante / extra / valor inválido → errores prefijados.

    Lazy import para mantener `value_mapping` independiente de este
    módulo en términos de ciclo (value_mapping NO importa
    measurement_structured).
    """
    from aeth3r_core.tick.value_mapping import validate_value_mapping

    rep = validate_value_mapping(vm)
    for e in rep.errors:
        errors.append(f"structured_value_mapping:{e}")
    for w in rep.warnings:
        warnings_.append(f"structured_value_mapping:{w}")


# ─── Entry point: validate_structured ───────────────────────────────


def validate_structured(structured: Any) -> StructuredMeasurementReport:
    """Valida el contenido de `structured` (lo que vive bajo
    `state_delta["__measurement_structured__"]`).

    Reglas globales:
      - no dict → error `measurement_structured_not_dict`.
      - dict vacío → error `measurement_structured_empty`.
      - subkey no canónica → **error** `unknown_structured_subkey:<k>`
        (decisión del usuario: preferimos error sobre warning).

    Reglas por subkey: ver `_validate_*_subkey`.

    NO muta `structured`. Puro.

    Labels reutilizados intencionalmente desde el validator C2.2.5
    para coherencia (mismo error, mismo nombre):
      - `measurement_structured_not_dict`
      - `measurement_structured_empty`
      - `transformation_evidence_not_dict`
      - `health_metric_structured_not_dict`
      - `structured_health_unknown_component:<k>`
    """
    errors: List[str] = []
    warnings_: List[str] = []

    if not isinstance(structured, dict):
        errors.append(
            f"measurement_structured_not_dict: "
            f"got {type(structured).__name__}"
        )
        return StructuredMeasurementReport(
            valid=False, errors=tuple(errors), warnings=tuple(warnings_)
        )

    if len(structured) == 0:
        errors.append(
            "measurement_structured_empty: declared but contains no keys "
            "(omit the key entirely if no structured measurement to report)"
        )
        return StructuredMeasurementReport(
            valid=False, errors=tuple(errors), warnings=tuple(warnings_)
        )

    # Subkey desconocida → ERROR (decisión usuario C2.2.2).
    for k in structured:
        if not isinstance(k, str):
            errors.append(
                f"structured_subkey_not_string: got {type(k).__name__}"
            )
            continue
        if k not in STRUCTURED_SUBKEYS:
            errors.append(
                f"unknown_structured_subkey:{k} "
                f"(allowed={list(STRUCTURED_SUBKEYS)})"
            )

    if "health_metric" in structured:
        _validate_health_metric_subkey(
            structured["health_metric"], errors, warnings_
        )
    if "transformation_evidence" in structured:
        _validate_transformation_evidence_subkey(
            structured["transformation_evidence"], errors
        )
    if "transition_semantics" in structured:
        _validate_transition_semantics_subkey(
            structured["transition_semantics"], errors, warnings_
        )
    if "value_mapping" in structured:
        _validate_value_mapping_subkey(
            structured["value_mapping"], errors, warnings_
        )

    return StructuredMeasurementReport(
        valid=len(errors) == 0,
        errors=tuple(errors),
        warnings=tuple(warnings_),
    )


__all__ = [
    "MEASUREMENT_STRUCTURED_KEY",
    "STRUCTURED_SUBKEYS",
    "TRANSITION_SEMANTICS_KNOWN_KEYS",
    "StructuredMeasurementReport",
    "extract_structured",
    "embed_structured",
    "validate_structured",
]
