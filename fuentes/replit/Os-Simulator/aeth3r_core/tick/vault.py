"""
aeth3r_core.tick.vault — UnifiedTick C2.2.Y
============================================

`end_of_universal_info_vault` — esquema puro para registrar
conocimiento, patentes, publicaciones defensivas, tecnologías
liberadas y activos simbólicos.

**ADVERTENCIA — LEER ANTES DE USAR:**

  El vault NO es oficina legal real.
  El vault NO concede patentes.
  El vault NO sustituye registros oficiales.
  El vault es registro interno/defensivo/auditable.

**Tesis (regla rectora C2.2):**

C2.2 no decide valor; crea lenguaje común. Para vault, esto significa
proporcionar un esquema de catalogación + validación que permita:

  1. Registrar `VaultEntry` con metadata estructurada y trazable.
  2. Distinguir tipo de registro (real_patent_office vs vault interno
     vs publicación defensiva, etc).
  3. Distinguir estado (OPEN, PUBLIC_DOMAIN, PATENT_*, etc) con
     coherencia entre `status` y `public_access`.
  4. Linkar opcionalmente a QuantumMarket asset, oficina de patentes,
     URL de publicación defensiva (referencias, no integración real).
  5. Capturar `health_metric_delta` y `physical_cost_reference` para
     vincular el vault con el eje trinitario Físico:Económico:Médico
     documentado en TEE-Φ-001.

**Restricciones de implementación:**

NO DB, NO endpoints, NO QuantumMarket integration, NO patent
registration, NO hashing de archivos, NO filesystem, NO red, NO
pricing, NO token. Solo esquema + validación pura.

**Imports:** `__future__`, `dataclasses`, `math`, `re`, `typing`. El
helper JSON-like se importa lazy desde `measurement_structured` para
evitar ciclos.
"""

from __future__ import annotations

import copy
import math
import re
from dataclasses import dataclass, asdict
from typing import Any, Dict, Mapping, Optional, Tuple


# ─── Constantes canónicas ───────────────────────────────────────────


#: Estados canónicos de un VaultEntry. Vocabulario CERRADO.
VAULT_STATUSES: Tuple[str, ...] = (
    "OPEN",
    "OPEN_LICENSED",
    "DEFENSIVE_PUBLICATION",
    "PUBLIC_DOMAIN",
    "PATENT_PENDING",
    "PATENT_GRANTED",
    "RESTRICTED",
    "DEPRECATED",
)

#: Tipos canónicos de registro. Vocabulario CERRADO.
#: Reflejan la decisión usuario: separar oficinas reales de vaults
#: internos y de publicaciones defensivas.
VAULT_REGISTRY_TYPES: Tuple[str, ...] = (
    "real_patent_office",
    "defensive_publication_registry",
    "virtual_vault_registry",
    "open_license_registry",
    "research_archive",
)

#: Estados que requieren `public_access=True` por coherencia semántica.
OPEN_STATUSES: frozenset = frozenset({
    "OPEN",
    "OPEN_LICENSED",
    "DEFENSIVE_PUBLICATION",
    "PUBLIC_DOMAIN",
})

#: Estados que son TERMINAL en el sentido de "públicos irreversibles".
#: Una vez aquí, no debería revertirse a privado sin justificación
#: forensic explícita (regla del vault: no se puede "unpublish").
TERMINAL_PUBLIC_STATUSES: frozenset = frozenset({
    "PUBLIC_DOMAIN",
    "DEFENSIVE_PUBLICATION",
})

#: Regex para hashes aceptados. Solo `sha256:` o `blake2b:` con hex.
#: sha256 = 64 hex chars exactos. blake2b = 32 a 128 hex chars
#: (longitud variable según `digest_size`).
_HASH_PATTERN = re.compile(
    r"^(sha256:[0-9a-f]{64}|blake2b:[0-9a-f]{32,128})$"
)


# ─── Frozen dataclasses ─────────────────────────────────────────────


@dataclass(frozen=True)
class VaultEntry:
    """Entrada inmutable del vault.

    Captura toda la información necesaria para registrar un activo
    (patente, publicación, tecnología, conocimiento) sin asumir
    persistencia ni mercado.

    Linkages opcionales (`linked_*`) son referencias documentales,
    NO integraciones activas.
    """

    asset_id: str
    title: str
    content_hash: str
    release_mode: str
    license_tag: str
    registry_type: str
    status: str
    public_access: bool
    author_or_source: str
    linked_quantum_market_asset: Optional[str]
    linked_patent_office: Optional[str]
    defensive_publication_url: Optional[str]
    evidence_quality: float
    health_metric_delta: Mapping[str, float]
    economic_value_delta: float
    physical_cost_reference: Mapping[str, float]
    created_at: str
    updated_at: str
    metadata: Mapping[str, Any]


@dataclass(frozen=True)
class VaultValidationReport:
    """Reporte inmutable de validación de un VaultEntry."""

    valid: bool
    errors: Tuple[str, ...] = ()
    warnings: Tuple[str, ...] = ()


# ─── Helpers de validación interna ──────────────────────────────────


def _is_finite_number(v: Any) -> bool:
    """True si `v` es int/float finito (rechaza bool, NaN, inf)."""
    if isinstance(v, bool):
        return False
    if not isinstance(v, (int, float)):
        return False
    return math.isfinite(float(v))


def _is_json_like(value: Any, _seen: Optional[set] = None,
                  _depth: int = 0, _max_depth: int = 16) -> bool:
    """Versión local mínima del check JSON-like.

    Acepta: None, bool, int, float (finito), str, dict (claves str)
    o list/tuple. Rechaza: sets, objetos custom, NaN/inf, ciclos,
    profundidad > 16.

    Implementación local (en vez de lazy-import de
    `measurement_structured`) para evitar dependencia direccional
    vault → measurement_structured. C2.2.Y debe poder validar entries
    sin haber importado nunca measurement_structured.
    """
    if _depth > _max_depth:
        return False
    if _seen is None:
        _seen = set()
    if value is None or isinstance(value, (bool, str)):
        return True
    if isinstance(value, (int, float)):
        if isinstance(value, bool):
            return True  # bool es subclase de int; aceptable como JSON
        return math.isfinite(float(value))
    if isinstance(value, dict):
        if id(value) in _seen:
            return False  # ciclo
        _seen.add(id(value))
        try:
            for k, v in value.items():
                if not isinstance(k, str):
                    return False
                if not _is_json_like(v, _seen, _depth + 1, _max_depth):
                    return False
            return True
        finally:
            _seen.discard(id(value))
    if isinstance(value, (list, tuple)):
        if id(value) in _seen:
            return False
        _seen.add(id(value))
        try:
            for v in value:
                if not _is_json_like(v, _seen, _depth + 1, _max_depth):
                    return False
            return True
        finally:
            _seen.discard(id(value))
    return False


# ─── Helpers públicos ───────────────────────────────────────────────


def is_open_status(status: str) -> bool:
    """True si `status` requiere `public_access=True` por coherencia."""
    return status in OPEN_STATUSES


def is_terminal_public_status(status: str) -> bool:
    """True si `status` es público IRREVERSIBLE (PUBLIC_DOMAIN o
    DEFENSIVE_PUBLICATION). Implica `public_access=True` siempre."""
    return status in TERMINAL_PUBLIC_STATUSES


def validate_vault_entry(entry: VaultEntry) -> VaultValidationReport:
    """Valida un `VaultEntry` y devuelve `VaultValidationReport`.

    Reglas (en orden):
      1. content_hash matches `sha256:<hex64>` o `blake2b:<hex32-128>`.
      2. status ∈ VAULT_STATUSES.
      3. registry_type ∈ VAULT_REGISTRY_TYPES.
      4. coherencia status ↔ public_access (terminal/open).
      5. OPEN_LICENSED → license_tag no vacío.
      6. DEFENSIVE_PUBLICATION → defensive_publication_url presente.
      7. real_patent_office → linked_patent_office presente.
      8. evidence_quality ∈ [0.0, 1.0] finito.
      9. health_metric_delta es dict; si tiene `health_*` keys,
         valores numéricos finitos en [0.0, 1.0].
      10. physical_cost_reference es dict con ≥1 clave `physical_cost_*`
          y todos los valores numéricos finitos.
      11. economic_value_delta numérico finito (puede ser 0.0).
      12. created_at / updated_at strings no vacíos.
      13. metadata es dict JSON-like.
    """
    errors: list = []
    warnings: list = []

    # ── 1. content_hash ──
    ch = entry.content_hash
    if not isinstance(ch, str) or not ch.strip():
        errors.append("content_hash_empty")
    elif not _HASH_PATTERN.match(ch):
        errors.append(
            f"content_hash_format_invalid:{ch!r} "
            f"(expected sha256:<hex64> or blake2b:<hex32-128>)"
        )

    # ── 2. status ──
    if entry.status not in VAULT_STATUSES:
        errors.append(
            f"status_not_canonical:{entry.status!r} "
            f"(allowed={list(VAULT_STATUSES)})"
        )

    # ── 3. registry_type ──
    if entry.registry_type not in VAULT_REGISTRY_TYPES:
        errors.append(
            f"registry_type_not_canonical:{entry.registry_type!r} "
            f"(allowed={list(VAULT_REGISTRY_TYPES)})"
        )

    # ── 4. coherencia status ↔ public_access ──
    if not isinstance(entry.public_access, bool):
        errors.append(
            f"public_access_not_bool:{type(entry.public_access).__name__}"
        )
    else:
        if is_terminal_public_status(entry.status) and not entry.public_access:
            errors.append(
                f"public_access_required_for_terminal_status:{entry.status}"
            )
        elif is_open_status(entry.status) and not entry.public_access:
            # OPEN/OPEN_LICENSED: error (preferencia usuario, no warning)
            errors.append(
                f"public_access_required_for_open_status:{entry.status}"
            )

    # ── 5. OPEN_LICENSED → license_tag ──
    if entry.status == "OPEN_LICENSED":
        if not isinstance(entry.license_tag, str) or not entry.license_tag.strip():
            errors.append("license_tag_required_for_open_licensed")

    # ── 6. DEFENSIVE_PUBLICATION → URL ──
    if entry.status == "DEFENSIVE_PUBLICATION":
        if (entry.defensive_publication_url is None
                or not isinstance(entry.defensive_publication_url, str)
                or not entry.defensive_publication_url.strip()):
            errors.append("defensive_publication_url_required")

    # ── 7. real_patent_office → linked_patent_office ──
    if entry.registry_type == "real_patent_office":
        if (entry.linked_patent_office is None
                or not isinstance(entry.linked_patent_office, str)
                or not entry.linked_patent_office.strip()):
            errors.append("linked_patent_office_required_for_real_office")

    # ── 8. evidence_quality ──
    eq = entry.evidence_quality
    if not _is_finite_number(eq):
        errors.append(
            f"evidence_quality_not_finite:{eq!r}"
        )
    elif not (0.0 <= float(eq) <= 1.0):
        errors.append(
            f"evidence_quality_out_of_range:{eq!r} (must be in [0.0, 1.0])"
        )

    # ── 9. health_metric_delta ──
    hmd = entry.health_metric_delta
    if not isinstance(hmd, Mapping):
        errors.append(
            f"health_metric_delta_not_dict:{type(hmd).__name__}"
        )
    else:
        for k, v in hmd.items():
            if not isinstance(k, str):
                errors.append(f"health_metric_delta_key_not_string:{k!r}")
                continue
            if k.startswith("health_"):
                if not _is_finite_number(v):
                    errors.append(
                        f"health_metric_delta_value_not_finite:{k}={v!r}"
                    )
                elif not (0.0 <= float(v) <= 1.0):
                    errors.append(
                        f"health_metric_delta_value_out_of_range:{k}={v!r}"
                    )

    # ── 10. physical_cost_reference ──
    pcr = entry.physical_cost_reference
    if not isinstance(pcr, Mapping):
        errors.append(
            f"physical_cost_reference_not_dict:{type(pcr).__name__}"
        )
    else:
        physical_keys = [k for k in pcr
                         if isinstance(k, str) and k.startswith("physical_cost_")]
        if not physical_keys:
            errors.append(
                "physical_cost_reference_missing_physical_cost_key "
                "(at least one key must start with 'physical_cost_')"
            )
        for k, v in pcr.items():
            if not isinstance(k, str):
                errors.append(f"physical_cost_reference_key_not_string:{k!r}")
                continue
            if not _is_finite_number(v):
                errors.append(
                    f"physical_cost_reference_value_not_finite:{k}={v!r}"
                )

    # ── 11. economic_value_delta ──
    if not _is_finite_number(entry.economic_value_delta):
        errors.append(
            f"economic_value_delta_not_finite:{entry.economic_value_delta!r}"
        )

    # ── 12. timestamps ──
    for ts_name in ("created_at", "updated_at"):
        ts = getattr(entry, ts_name)
        if not isinstance(ts, str) or not ts.strip():
            errors.append(f"{ts_name}_empty_or_not_string")

    # ── 13. metadata ──
    md = entry.metadata
    if not isinstance(md, Mapping):
        errors.append(f"metadata_not_dict:{type(md).__name__}")
    else:
        # Convertir a dict para JSON-like check (acepta Mapping arbitrario).
        try:
            md_dict = dict(md)
        except Exception:
            errors.append("metadata_not_convertible_to_dict")
            md_dict = None
        if md_dict is not None:
            if not _is_json_like(md_dict):
                errors.append("metadata_not_json_like")

    # ── Warnings auxiliares ──
    if entry.status == "DEPRECATED" and entry.public_access:
        warnings.append("deprecated_entry_still_public_access_true")

    return VaultValidationReport(
        valid=not errors,
        errors=tuple(errors),
        warnings=tuple(warnings),
    )


def vault_entry_to_dict(entry: VaultEntry) -> Dict[str, Any]:
    """Serializa `VaultEntry` a dict (round-trip con `from_dict`).

    Devuelve copia PROFUNDA: mutar cualquier nivel del dict resultante
    (incluso sub-mappings y listas anidadas) NO afecta al entry
    original.

    Implementación: `asdict()` hace deep copy de dicts/list/tuple
    nativos; para garantizar también casos Mapping no-dict (e.g.
    `MappingProxyType`), aplicamos `copy.deepcopy` a los 3 campos
    Mapping. Hardening por code review architect.
    """
    # No usamos `asdict()` directamente porque revienta en Mapping
    # no-dict (e.g. `MappingProxyType`). Construimos manualmente con
    # deep copy explícita para los 3 campos Mapping.
    d: Dict[str, Any] = {
        "asset_id": entry.asset_id,
        "title": entry.title,
        "content_hash": entry.content_hash,
        "release_mode": entry.release_mode,
        "license_tag": entry.license_tag,
        "registry_type": entry.registry_type,
        "status": entry.status,
        "public_access": entry.public_access,
        "author_or_source": entry.author_or_source,
        "linked_quantum_market_asset": entry.linked_quantum_market_asset,
        "linked_patent_office": entry.linked_patent_office,
        "defensive_publication_url": entry.defensive_publication_url,
        "evidence_quality": entry.evidence_quality,
        "health_metric_delta": copy.deepcopy(dict(entry.health_metric_delta)),
        "economic_value_delta": entry.economic_value_delta,
        "physical_cost_reference": copy.deepcopy(dict(entry.physical_cost_reference)),
        "created_at": entry.created_at,
        "updated_at": entry.updated_at,
        "metadata": copy.deepcopy(dict(entry.metadata)),
    }
    return d


def vault_entry_from_dict(data: Mapping[str, Any]) -> VaultEntry:
    """Deserializa dict a `VaultEntry`.

    Estricto: exige TODOS los campos canónicos; raise `ValueError` en
    caso de campo faltante o inesperado.
    """
    if not isinstance(data, Mapping):
        raise ValueError(f"vault_entry_from_dict_not_mapping:{type(data).__name__}")

    expected = {
        "asset_id", "title", "content_hash", "release_mode", "license_tag",
        "registry_type", "status", "public_access", "author_or_source",
        "linked_quantum_market_asset", "linked_patent_office",
        "defensive_publication_url", "evidence_quality",
        "health_metric_delta", "economic_value_delta",
        "physical_cost_reference", "created_at", "updated_at", "metadata",
    }
    actual = set(data.keys())
    missing = expected - actual
    extra = actual - expected
    if missing:
        raise ValueError(f"vault_entry_from_dict_missing_fields:{sorted(missing)}")
    if extra:
        raise ValueError(f"vault_entry_from_dict_unexpected_fields:{sorted(extra)}")

    return VaultEntry(
        asset_id=data["asset_id"],
        title=data["title"],
        content_hash=data["content_hash"],
        release_mode=data["release_mode"],
        license_tag=data["license_tag"],
        registry_type=data["registry_type"],
        status=data["status"],
        public_access=data["public_access"],
        author_or_source=data["author_or_source"],
        linked_quantum_market_asset=data["linked_quantum_market_asset"],
        linked_patent_office=data["linked_patent_office"],
        defensive_publication_url=data["defensive_publication_url"],
        evidence_quality=data["evidence_quality"],
        health_metric_delta=dict(data["health_metric_delta"]),
        economic_value_delta=data["economic_value_delta"],
        physical_cost_reference=dict(data["physical_cost_reference"]),
        created_at=data["created_at"],
        updated_at=data["updated_at"],
        metadata=dict(data["metadata"]),
    )


__all__ = [
    "VAULT_STATUSES",
    "VAULT_REGISTRY_TYPES",
    "OPEN_STATUSES",
    "TERMINAL_PUBLIC_STATUSES",
    "VaultEntry",
    "VaultValidationReport",
    "validate_vault_entry",
    "vault_entry_to_dict",
    "vault_entry_from_dict",
    "is_open_status",
    "is_terminal_public_status",
]
