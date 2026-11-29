"""
aeth3r_core.tick.validator — UnifiedTick C2.1
==============================================

Validador puro de `TickResult` contra el contrato declarado por su
`TickSource`. Segundo paso de la fase C2 (coordinación).

**Tesis arquitectónica (ver §C2.X del spec):**

El validator NO es scheduler. NO ejecuta ticks. NO corrige resultados.
NO decide política. NO interpreta semántica. Solo declara si un
`TickResult` respeta el contrato observable declarado por su
`TickSource`.

**Cumplimiento del manifiesto C2.X:**

- NO autoridad temporal: no compara timestamps entre ticks, no impone
  orden temporal global.
- NO autoridad semántica: no juzga el contenido de `state_delta` ni
  el significado de `measurement`. Solo forma.
- NO autoridad causal absoluta: no infiere causalidad entre ticks
  (eso es C2.4 causal trace).
- NO fuente de verdad: el adapter sigue siendo fuente de verdad
  sobre su dominio.
- NO árbitro ontológico total: solo aplica invariantes contractuales
  declaradas en el Protocol y patrones canonizados en C1.

**Cobertura de capas transversales (§C2.Y):**

- ✅ Meta-invariantes: cross-checks entre observer/deterministic
  declaration y contenido del result.
- ✅ Semántica de transición (parcial): valida verbos canónicos de
  side_effects. La taxonomía completa STABILIZING/DESTABILIZING/...
  queda diferida (no toca Protocol en C2.1).
- ❌ Causalidad parcial explícita: queda para C2.4.
- ❌ Policy layer: queda para C2.4.5.
- ❌ Failure topology: errors siguen siendo `tuple[str, ...]` plano
  en C2.1; topología completa queda para C2.8.
- ❌ Economía computacional: validator NO mide su propio costo
  (overhead negligible esperado; si no, se mide en C2.9).

**Restricciones de import (puro):**

Solo `__future__`, `dataclasses`, `numbers`, `typing`,
`aeth3r_core.tick.protocol`. Cero Flask, DB, sockets, numpy,
adapters. Verificado con AST-audit en tests.
"""

from __future__ import annotations

import numbers
import re
from dataclasses import dataclass, field
from typing import Any, List, Tuple

from aeth3r_core.tick.protocol import TickResult, TickSource
from aeth3r_core.tick.measurement import (
    HEALTH_VECTOR_KEYS,
    is_canonical_measurement_key,
    unknown_measurement_keys,
)


# ─── Constantes canónicas ───────────────────────────────────────────

#: Verbos de side_effects aceptados sin error. `read` está incluido
#: aunque ningún adapter C1 lo emita todavía (declarado en spec §10).
CANONICAL_SIDE_EFFECT_VERBS: frozenset = frozenset({
    "mutated",
    "appended",
    "triggered",
    "emitted",
    "persisted",
    "redistributed",
    "invoked",
    "pruned",
    "read",
})

#: Patrones de no-determinismo en warnings (case-insensitive, word-boundary).
#: Usamos `\b` para evitar falsos positivos como `"tick_time_recorded"`
#: (substring "time" pero NO palabra "time"). Code review C2.1 §1.
NONDETERMINISM_TOKENS: tuple = (
    "random",
    "nondeterministic",
    "non_deterministic",
    "stochastic",
    "entropy",
    "wall_clock",
    "timestamp_dependency",
)
_NONDETERMINISM_RE = re.compile(
    r"\b(" + "|".join(re.escape(t) for t in NONDETERMINISM_TOKENS) + r")\b",
    re.IGNORECASE,
)


# ─── Reporte ────────────────────────────────────────────────────────


@dataclass(frozen=True)
class ValidationReport:
    """Resultado inmutable de la validación.

    `valid == True` ⇔ `len(errors) == 0`. Warnings NO afectan validez.
    """

    valid: bool
    errors: Tuple[str, ...] = field(default_factory=tuple)
    warnings: Tuple[str, ...] = field(default_factory=tuple)

    def __bool__(self) -> bool:
        return self.valid


# ─── Validación principal ───────────────────────────────────────────


def validate_tick_result(
    source: TickSource,
    result: TickResult,
) -> ValidationReport:
    """Valida un `TickResult` contra el contrato de su `TickSource`.

    NO ejecuta `source.tick()`. NO muta `result` ni `source`. Es puro:
    misma entrada → mismo report.

    Devuelve `ValidationReport(valid, errors, warnings)`. `valid`
    refleja solo errores; warnings son señales no fatales (ej:
    target sin namespace, mutator que no mutó esta vez, measurement
    no numérico).
    """
    errors: List[str] = []
    warnings: List[str] = []

    _check_source_identity(source, result, errors)
    _check_observer_invariant(source, result, errors)
    _check_mutator_honesty(source, result, warnings)
    _check_side_effects(result, errors, warnings)
    _check_phase_domain(result, errors, warnings)
    _check_branch_events(result, errors)
    _check_measurement(result, errors, warnings)
    _check_measurement_canon(result, errors, warnings)
    _check_measurement_structured(result, errors, warnings)
    _check_determinism(source, result, errors, warnings)
    _check_required_trace_fields(result, errors)

    return ValidationReport(
        valid=len(errors) == 0,
        errors=tuple(errors),
        warnings=tuple(warnings),
    )


# ─── Checks individuales ────────────────────────────────────────────


def _check_source_identity(
    source: TickSource,
    result: TickResult,
    errors: List[str],
) -> None:
    """#1: result.source debe coincidir con source.name."""
    if result.source != source.name:
        errors.append(
            f"source_identity_mismatch: result.source={result.source!r} "
            f"!= source.name={source.name!r}"
        )


def _check_observer_invariant(
    source: TickSource,
    result: TickResult,
    errors: List[str],
) -> None:
    """#2: observer puro NO puede tener state_delta ni side_effects."""
    if not source.is_observer:
        return
    if result.state_delta:
        errors.append(
            f"observer_invariant_violated: is_observer=True but "
            f"state_delta={dict(result.state_delta)!r}"
        )
    if result.side_effects:
        errors.append(
            f"observer_invariant_violated: is_observer=True but "
            f"side_effects={list(result.side_effects)!r}"
        )


def _check_mutator_honesty(
    source: TickSource,
    result: TickResult,
    warnings: List[str],
) -> None:
    """#3: mutador silencioso (sin delta/effect/warning) → warning.

    No es error: un mutador puede legítimamente no mutar en una
    invocación concreta (ej: kronos en una fase estable). Pero si
    además tampoco emite warning explicando, es opaco.
    """
    if source.is_observer:
        return
    if (not result.state_delta
            and not result.side_effects
            and not result.warnings):
        warnings.append("mutator_without_delta_side_effect_or_warning")


def _check_side_effects(
    result: TickResult,
    errors: List[str],
    warnings: List[str],
) -> None:
    """#4: verbos canónicos + formato `verb: target`.

    Decisión C2.1 (basada en inventario de adapters reales):
    - verbo no canónico → error.
    - formato sin `:` → error.
    - target con punto (`namespace.resource`) → ok.
    - target sin punto (`identifier`) → warning `non_namespaced_target`,
      NO error. Hay 2 casos legítimos en wallet C1
      (`triggered: klein_spillover`, `triggered: _crystallize_epoch`).
      Endurecer a error queda para C2.9 forensic pass cuando todos
      los adapters estén normalizados.
    """
    if not isinstance(result.side_effects, (list, tuple)):
        errors.append(
            f"side_effects_not_list: got {type(result.side_effects).__name__}"
        )
        return
    for i, effect in enumerate(result.side_effects):
        if not isinstance(effect, str):
            errors.append(
                f"side_effect[{i}]_not_string: {type(effect).__name__}"
            )
            continue
        if ":" not in effect:
            errors.append(
                f"side_effect[{i}]_format_invalid: missing ':' in {effect!r}"
            )
            continue
        verb, _, target = effect.partition(":")
        verb = verb.strip()
        target = target.strip()
        if not verb:
            errors.append(
                f"side_effect[{i}]_empty_verb: {effect!r}"
            )
            continue
        if not target:
            errors.append(
                f"side_effect[{i}]_empty_target: {effect!r}"
            )
            continue
        if verb not in CANONICAL_SIDE_EFFECT_VERBS:
            errors.append(
                f"side_effect[{i}]_unknown_verb: {verb!r} "
                f"(canonical: {sorted(CANONICAL_SIDE_EFFECT_VERBS)})"
            )
            continue
        if "." not in target:
            warnings.append(
                f"side_effect[{i}]_non_namespaced_target: {target!r} "
                f"(prefer 'namespace.resource')"
            )


def _check_phase_domain(
    result: TickResult,
    errors: List[str],
    warnings: List[str],
) -> None:
    """#5: phase_before/after deben ser comparables.

    - ambos None: ok.
    - ambos str: ok.
    - uno None y otro str: warning (transición opaca, no error
      porque puede ser legítimo: source que entra/sale de fase).
    - tipos no esperados: error.
    """
    pb, pa = result.phase_before, result.phase_after
    for label, p in [("phase_before", pb), ("phase_after", pa)]:
        if p is not None and not isinstance(p, str):
            errors.append(
                f"phase_domain_invalid: {label} must be str or None, "
                f"got {type(p).__name__}"
            )
            return
    if (pb is None) != (pa is None):
        warnings.append(
            f"phase_domain_mixed: phase_before={pb!r} phase_after={pa!r} "
            f"(one is None, other is not)"
        )


def _check_branch_events(
    result: TickResult,
    errors: List[str],
) -> None:
    """#6: __branch_events__ experimental shape.

    Si está presente en state_delta:
    - debe ser list,
    - cada item debe ser dict,
    - cada dict debe tener clave 'type'.

    JSON-serializable se valida solo a nivel estructural: tipos
    permitidos en items son los que `json.dumps` aceptaría sin
    encoder custom. Validación profunda diferida (overhead alto;
    se hace en C2.4 causal trace si se necesita).
    """
    if not isinstance(result.state_delta, dict):
        return  # ya cubre #9 abajo si hace falta
    if "__branch_events__" not in result.state_delta:
        return
    be = result.state_delta["__branch_events__"]
    if not isinstance(be, list):
        errors.append(
            f"branch_events_not_list: got {type(be).__name__}"
        )
        return
    for i, item in enumerate(be):
        if not isinstance(item, dict):
            errors.append(
                f"branch_events[{i}]_not_dict: {type(item).__name__}"
            )
            continue
        if "type" not in item:
            errors.append(
                f"branch_events[{i}]_missing_type: keys={list(item)!r}"
            )


def _check_measurement(
    result: TickResult,
    errors: List[str],
    warnings: List[str],
) -> None:
    """#7: measurement debe ser dict de valores numéricos.

    - no-dict → error.
    - claves no-string → error.
    - valores no numéricos → warning (no error: telemetría tolerante
      hasta C2.2 measurement canonicalization).

    `bool` es subtipo de `int` y se acepta como numérico.
    """
    m = result.measurement
    if not isinstance(m, dict):
        errors.append(
            f"measurement_not_dict: got {type(m).__name__}"
        )
        return
    for k, v in m.items():
        if not isinstance(k, str):
            errors.append(
                f"measurement_key_not_string: {k!r} ({type(k).__name__})"
            )
            continue
        if not isinstance(v, numbers.Real) or isinstance(v, complex):
            warnings.append(
                f"measurement[{k!r}]_non_numeric: {type(v).__name__} "
                f"(measurement is telemetry, not control)"
            )


def _check_measurement_canon(
    result: TickResult,
    errors: List[str],
    warnings: List[str],
) -> None:
    """#7b: catálogo canónico C2.2.1 + anti-Goodhart C2.2.3.

    Reglas (consume directamente `aeth3r_core.tick.measurement`, NO
    duplica lógica del catálogo):

    1. Claves no canónicas → warning `non_canonical_measurement_key:<k>`.
       Motivo: adapters C1 todavía tienen claves locales legítimas
       (ej: `wallet_klein_spillover`). Endurecer a error queda para
       C2.9 forensic pass.

    2. Falta de `physical_cost_*` → warning
       `missing_physical_cost_measurement`.
       Motivo: todo cómputo cuesta físicamente, pero adapters C1 NO
       fueron diseñados con esta métrica. Endurecer a error queda
       para C2.9.

    3. `health_metric` escalar único → ERROR
       `forbidden_scalar_health_metric`.
       Motivo: anti-Goodhart C2.2.3. Salud sistémica DEBE ser vectorial.
       Esta es la única regla del paquete C2.2.5 que es error duro.

    4. Claves `health_*` no canónicas (no en HEALTH_VECTOR_KEYS) →
       warning `non_canonical_health_component:<k>`. Excluye
       `health_metric` (ya capturado como error en regla 3).

    Validator NO muta measurement. NO normaliza. NO decide control.
    """
    if not isinstance(result.measurement, dict):
        return  # ya cubierto por _check_measurement
    m = result.measurement

    # Hardening (code review C2.2.5): operar SOLO sobre claves string.
    # `_check_measurement` ya emite `measurement_key_not_string` para
    # las invalidas; aqui filtramos para no reventar sorted() ni
    # startswith() ante mezcla de tipos. NO añadimos nuevos errores
    # (separation of concerns: shape vs canon).
    str_keys = tuple(k for k in m if isinstance(k, str))

    # Regla 3 (PRIMERO): error duro por anti-Goodhart.
    if "health_metric" in str_keys:
        errors.append(
            "forbidden_scalar_health_metric: 'health_metric' is a "
            "scalar shortcut prohibited by C2.2.3 (anti-Goodhart). "
            "Decompose into HEALTH_VECTOR_KEYS components."
        )

    # Regla 1: claves no canónicas → warning (excepto health_metric ya
    # marcado como error). Filtramos para evitar doble reporte.
    # Construimos un dict-vista solo-string para que el helper del
    # catálogo nunca vea claves no-string.
    str_only_view = {k: m[k] for k in str_keys}
    unknown = tuple(
        k for k in unknown_measurement_keys(str_only_view)
        if k != "health_metric"
    )
    for k in unknown:
        # Regla 4: si es no-canónica Y empieza por `health_`, mensaje
        # más específico (también es warning).
        if k.startswith("health_"):
            warnings.append(
                f"non_canonical_health_component:{k} (not in HEALTH_VECTOR_KEYS)"
            )
        else:
            warnings.append(
                f"non_canonical_measurement_key:{k} "
                f"(not in C2.2.1 catalog; C1 adapter local key tolerated)"
            )

    # Regla 2: al menos una clave physical_cost_*. Filtrado por
    # str_keys evita AttributeError sobre claves no-string.
    if not any(k.startswith("physical_cost_") for k in str_keys):
        warnings.append(
            "missing_physical_cost_measurement "
            "(every computation has physical cost; C1 adapters tolerated)"
        )


def _check_measurement_structured(
    result: TickResult,
    errors: List[str],
    warnings: List[str],
) -> None:
    """#7c: convención experimental `state_delta["__measurement_structured__"]`.

    **C2.2.2 cerrado:** delega a `validate_structured` del módulo
    `aeth3r_core.tick.measurement_structured` para no duplicar
    semántica. Subkey desconocida pasa de tolerada a **error**.

    Reglas (delegadas):
    - debe ser dict → error `measurement_structured_not_dict`.
    - no vacío si se declara → error `measurement_structured_empty`.
    - subkey fuera de `STRUCTURED_SUBKEYS` → error
      `unknown_structured_subkey:<k>` (NUEVO en C2.2.2).
    - `health_metric`: validado vía `validate_health_vector(strict=False)`,
      errors/warnings prefijados con `structured_health:`.
    - `transformation_evidence`: dict no vacío con keys string y valores
      JSON-like.
    - `transition_semantics`: dict no vacío; keys conocidas opcionales,
      desconocidas warning `transition_semantics_unknown_key:<k>`.
    """
    # Lazy import para mantener el orden topológico claro y evitar
    # ciclos potenciales si en el futuro `measurement_structured`
    # importara helpers del validator.
    from aeth3r_core.tick.measurement_structured import (
        MEASUREMENT_STRUCTURED_KEY,
        validate_structured,
    )

    if not isinstance(result.state_delta, dict):
        return  # cubierto por #9
    if MEASUREMENT_STRUCTURED_KEY not in result.state_delta:
        return

    ms = result.state_delta[MEASUREMENT_STRUCTURED_KEY]
    rep = validate_structured(ms)
    errors.extend(rep.errors)
    warnings.extend(rep.warnings)


def _check_determinism(
    source: TickSource,
    result: TickResult,
    errors: List[str],
    warnings: List[str],
) -> None:
    """#8: cross-check entre source.deterministic y result.deterministic.

    - source.deterministic=True ∧ result.deterministic=False → error
      (contradicción del contrato declarado).
    - source.deterministic=True ∧ warning con random/time/
      nondeterministic → error (contradicción semántica).
    - source.deterministic=False ∧ result.deterministic=True → error
      (un source no determinista no debe emitir invocaciones
      deterministas falsamente; rompería confianza del scheduler).
    """
    src_det = source.deterministic
    res_det = result.deterministic
    if src_det and not res_det:
        errors.append(
            "determinism_contradiction: source.deterministic=True but "
            "result.deterministic=False"
        )
    if src_det:
        for w in result.warnings or ():
            if _NONDETERMINISM_RE.search(w):
                errors.append(
                    f"determinism_contradiction_in_warning: "
                    f"source.deterministic=True but warning={w!r}"
                )
    if not src_det and res_det:
        errors.append(
            "determinism_overclaim: source.deterministic=False but "
            "result.deterministic=True"
        )


def _check_required_trace_fields(
    result: TickResult,
    errors: List[str],
) -> None:
    """#9: campos obligatorios de traza."""
    if not isinstance(result.tick_id, str) or not result.tick_id:
        errors.append(
            f"tick_id_invalid: must be non-empty string, "
            f"got {result.tick_id!r}"
        )
    if not isinstance(result.duration_ms, (int, float)):
        errors.append(
            f"duration_ms_not_numeric: {type(result.duration_ms).__name__}"
        )
    elif result.duration_ms < 0:
        errors.append(
            f"duration_ms_negative: {result.duration_ms}"
        )
    if (result.correlation_id is not None
            and not isinstance(result.correlation_id, str)):
        errors.append(
            f"correlation_id_invalid: must be str or None, "
            f"got {type(result.correlation_id).__name__}"
        )
    for label, val in [("errors", result.errors), ("warnings", result.warnings)]:
        if not isinstance(val, (list, tuple)):
            errors.append(
                f"{label}_not_list: {type(val).__name__}"
            )
            continue
        for i, item in enumerate(val):
            if not isinstance(item, str):
                errors.append(
                    f"{label}[{i}]_not_string: {type(item).__name__}"
                )
    if not isinstance(result.events, (list, tuple)):
        errors.append(
            f"events_not_list: {type(result.events).__name__}"
        )
    if not isinstance(result.state_delta, dict):
        errors.append(
            f"state_delta_not_dict: {type(result.state_delta).__name__}"
        )
