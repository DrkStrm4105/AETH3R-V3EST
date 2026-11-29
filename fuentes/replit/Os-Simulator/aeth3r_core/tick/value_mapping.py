"""
aeth3r_core.tick.value_mapping — UnifiedTick C2.2.4
====================================================

Clasificación estructural del **tipo de valor / dinero / activo** que
participa en una transición. NO es catálogo monetario real; NO es
recomendación; NO es scoring.

**Tesis (regla rectora C2.2):**

C2.2 no decide valor. Crea lenguaje común para expresar valor
observable. Esto vale igual para `value_mapping`: NO afirma que
algorithmic stablecoins sean buenas/malas, NO afirma que opaque
auditability sea aceptable. Las describe **como categorías**.

Comparar fiat / CBDC / stablecoin / cripto / DeFi como **máquinas de
transición autorizada** requiere mínimo 8 dimensiones:

  1. settlement_finality   — cuándo el pago es firme.
  2. reversibility         — si la transición admite reverso.
  3. collateralization     — qué respalda la unidad.
  4. counterparty_risk     — riesgo de contraparte estructural.
  5. liquidity_model       — cómo se forma la liquidez.
  6. permissioning         — quién puede participar.
  7. policy_constraint     — qué regla impide o permite.
  8. auditability          — quién puede ver/auditar.

Otras dimensiones relevantes (privacy_model, programmability,
bridge_dependency, regulatory_status) quedan para extensiones C2.4+
o C2.Y.

**Restricciones de import (puro):**

Solo `__future__`, `dataclasses`, `typing`. Cero Flask, DB, sockets,
numpy, adapters, validator, measurement, health. Independencia
deliberada para que `value_mapping` sea reusable fuera del subsistema
de measurement_structured. Verificado por test.
"""

from __future__ import annotations

from dataclasses import dataclass, field, fields
from typing import Any, List, Mapping, Tuple


#: Subkey canónica dentro de `__measurement_structured__`.
VALUE_MAPPING_KEY: str = "value_mapping"


#: Las 8 dimensiones canónicas. Orden estable.
VALUE_MAPPING_DIMENSIONS: Tuple[str, ...] = (
    "settlement_finality",
    "reversibility",
    "collateralization",
    "counterparty_risk",
    "liquidity_model",
    "permissioning",
    "policy_constraint",
    "auditability",
)


#: Vocabularios cerrados por dimensión. `unknown` está en TODOS porque
#: clasificar honestamente "no lo sé" es preferible a inventar.
VALUE_MAPPING_VOCABULARY: Mapping[str, Tuple[str, ...]] = {
    "settlement_finality": (
        "instant",
        "deferred",
        "probabilistic",
        "conditional",
        "unknown",
    ),
    "reversibility": (
        "irreversible",
        "reversible",
        "disputable",
        "forkable",
        "unknown",
    ),
    "collateralization": (
        "central_bank_liability",
        "commercial_bank_liability",
        "asset_backed",
        "crypto_native",
        "algorithmic",
        "uncollateralized",
        "unknown",
    ),
    "counterparty_risk": (
        "none",
        "low",
        "medium",
        "high",
        "systemic",
        "unknown",
    ),
    "liquidity_model": (
        "central_bank",
        "bank_intermediated",
        "market_based",
        "amm_pool",
        "orderbook",
        "peer_to_peer",
        "unknown",
    ),
    "permissioning": (
        "permissioned",
        "permissionless",
        "hybrid",
        "whitelisted",
        "unknown",
    ),
    "policy_constraint": (
        "aml_kyc",
        "capital_controls",
        "sanctions",
        "smart_contract",
        "protocol_rules",
        "none",
        "unknown",
    ),
    "auditability": (
        "public_ledger",
        "permissioned_audit",
        "regulator_only",
        "internal_only",
        "opaque",
        "unknown",
    ),
}


# ─── Frozen dataclasses ─────────────────────────────────────────────


@dataclass(frozen=True)
class ValueMapping:
    """Clasificación estructural inmutable de un tipo de valor.

    Las 8 dimensiones son obligatorias. Para casos donde el clasificador
    honestamente no sabe, usar `"unknown"` (presente en todos los
    vocabularios).
    """

    settlement_finality: str
    reversibility: str
    collateralization: str
    counterparty_risk: str
    liquidity_model: str
    permissioning: str
    policy_constraint: str
    auditability: str

    def to_dict(self) -> dict:
        """Serializa a dict ordenado canónicamente."""
        return {d: getattr(self, d) for d in VALUE_MAPPING_DIMENSIONS}


@dataclass(frozen=True)
class ValueMappingReport:
    """Resultado inmutable de `validate_value_mapping`."""

    valid: bool
    errors: Tuple[str, ...] = field(default_factory=tuple)
    warnings: Tuple[str, ...] = field(default_factory=tuple)

    def __bool__(self) -> bool:
        return self.valid


# ─── Helpers ────────────────────────────────────────────────────────


def unknown_value_mapping_dimensions(mapping: Mapping[str, Any]) -> Tuple[str, ...]:
    """Devuelve dimensiones (claves string) presentes que NO son canónicas.

    Hardening (post code-review): filtra claves no-string ANTES de
    ordenar. Sin esto, un mapping con claves mezcladas (`{42: 'x',
    'zzz': 'y'}`) hace que `sorted` lance `TypeError` por comparar
    `int` vs `str`, rompiendo el contrato de `validate_value_mapping`
    (debe devolver `ValueMappingReport`, no excepcionar). Las claves
    no-string ya son reportadas como error `value_mapping_key_not_string`
    en `validate_value_mapping`; aquí solo nos interesan las extras
    string.
    """
    if not isinstance(mapping, Mapping):
        return ()
    canon = set(VALUE_MAPPING_DIMENSIONS)
    return tuple(sorted(
        k for k in mapping
        if isinstance(k, str) and k not in canon
    ))


def invalid_value_mapping_values(mapping: Mapping[str, Any]) -> Tuple[str, ...]:
    """Devuelve dimensiones canónicas cuyo valor NO está en su vocabulario."""
    if not isinstance(mapping, Mapping):
        return ()
    bad: List[str] = []
    for dim in VALUE_MAPPING_DIMENSIONS:
        if dim not in mapping:
            continue
        v = mapping[dim]
        vocab = VALUE_MAPPING_VOCABULARY[dim]
        if not isinstance(v, str) or v not in vocab:
            bad.append(dim)
    return tuple(bad)


def validate_value_mapping(mapping: Any) -> ValueMappingReport:
    """Valida un dict candidato a `value_mapping`.

    Reglas:
      - no Mapping → error `value_mapping_not_dict`.
      - vacío → error `value_mapping_empty`.
      - dimensión faltante → error `value_mapping_missing_dimension:<d>`.
      - dimensión extra → error `value_mapping_unknown_dimension:<d>`.
      - valor no en vocabulario → error
        `value_mapping_invalid_value:<dim>=<v>`.
      - clave no string → error `value_mapping_key_not_string`.

    NO emite warnings sobre `unknown` como valor: declarar `unknown`
    es honesto, no degradado.

    NO muta `mapping`. Puro.
    """
    errors: List[str] = []
    warnings_: List[str] = []

    if not isinstance(mapping, Mapping):
        errors.append(
            f"value_mapping_not_dict: got {type(mapping).__name__}"
        )
        return ValueMappingReport(
            valid=False, errors=tuple(errors), warnings=tuple(warnings_)
        )

    if len(mapping) == 0:
        errors.append(
            "value_mapping_empty: declared but contains no dimensions "
            "(omit the subkey if no classification to report)"
        )
        return ValueMappingReport(
            valid=False, errors=tuple(errors), warnings=tuple(warnings_)
        )

    # Claves no string.
    for k in mapping:
        if not isinstance(k, str):
            errors.append(
                f"value_mapping_key_not_string: got {type(k).__name__}"
            )

    # Dimensiones faltantes.
    for d in VALUE_MAPPING_DIMENSIONS:
        if d not in mapping:
            errors.append(f"value_mapping_missing_dimension:{d}")

    # Dimensiones extra.
    for d in unknown_value_mapping_dimensions(mapping):
        errors.append(f"value_mapping_unknown_dimension:{d}")

    # Valores fuera de vocabulario.
    for d in VALUE_MAPPING_DIMENSIONS:
        if d not in mapping:
            continue
        v = mapping[d]
        vocab = VALUE_MAPPING_VOCABULARY[d]
        if not isinstance(v, str):
            errors.append(
                f"value_mapping_invalid_value:{d}="
                f"<{type(v).__name__}> (must be str from vocabulary)"
            )
        elif v not in vocab:
            errors.append(
                f"value_mapping_invalid_value:{d}={v!r} "
                f"(allowed={list(vocab)})"
            )

    return ValueMappingReport(
        valid=len(errors) == 0,
        errors=tuple(errors),
        warnings=tuple(warnings_),
    )


def is_valid_value_mapping(mapping: Any) -> bool:
    """Predicado breve sobre `validate_value_mapping`."""
    return validate_value_mapping(mapping).valid


def to_structured_value_mapping(value_mapping: ValueMapping) -> dict:
    """Convierte `ValueMapping` frozen → dict apto para
    `state_delta["__measurement_structured__"]["value_mapping"]`.

    Ordenado canónicamente según `VALUE_MAPPING_DIMENSIONS`.
    """
    if not isinstance(value_mapping, ValueMapping):
        raise TypeError(
            f"to_structured_value_mapping requires ValueMapping, "
            f"got {type(value_mapping).__name__}"
        )
    return value_mapping.to_dict()


def from_structured_value_mapping(mapping: Mapping[str, str]) -> ValueMapping:
    """Convierte dict canónico → `ValueMapping` frozen.

    Estricto: exige las 8 dimensiones presentes con valores válidos.
    Para validación tolerante usar `validate_value_mapping`.
    """
    if not isinstance(mapping, Mapping):
        raise TypeError(
            f"from_structured_value_mapping requires Mapping, "
            f"got {type(mapping).__name__}"
        )
    rep = validate_value_mapping(mapping)
    if not rep.valid:
        raise ValueError(
            f"from_structured_value_mapping: invalid mapping; "
            f"errors={list(rep.errors)}"
        )
    kwargs = {d: mapping[d] for d in VALUE_MAPPING_DIMENSIONS}
    return ValueMapping(**kwargs)


__all__ = [
    "VALUE_MAPPING_KEY",
    "VALUE_MAPPING_DIMENSIONS",
    "VALUE_MAPPING_VOCABULARY",
    "ValueMapping",
    "ValueMappingReport",
    "validate_value_mapping",
    "is_valid_value_mapping",
    "unknown_value_mapping_dimensions",
    "invalid_value_mapping_values",
    "to_structured_value_mapping",
    "from_structured_value_mapping",
]
