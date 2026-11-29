"""
Mn3m051n3 — capa de INTEGRIDAD del HoloNode (módulo hoja).

Materializa la capa de integridad/persistencia del esquema `HoloNode` v0.3
(docs/GENESIS_SPEC.md §4, §8). NO es el HoloNode completo: implementa el
sustrato verificable (sello, poda auditable, verificación de dos niveles); la
CAPA DE NAVEGACIÓN (summary, radical_signature computado, kaprekar_regime,
pivot, links...) se ACEPTA como datos no sellados pero su CÓMPUTO es
responsabilidad de una capa superior — computarlo aquí importaría A_∅ y
kaprekar y rompería la condición de módulo hoja. Ver §8.1 "dos capas, una regla".

SYNC v0.3 (HoloMemory, sync controlado — autoridad operativa: Replit):
    SCHEMA_VERSION sube a "0.3" para alinear la ETIQUETA con el estado sellado en
    VS Code, SIN cambiar la forma del nodo (bump documental/controlado, no churn).
    Equivalencias DECLARADAS (no se renombra nada — el módulo está cerrado con
    falsadores + architect PASS):
      - `navigation` ES la implementación de `annotations` (lente mutable; alias
        conceptual/documental, no rename).
      - `lifecycle.payload_state` ES la implementación de `payload_state` (NO sube a
        top-level: `lifecycle` conserva el tombstone completo —payload_state +
        pruned_at + pruned_reason—, más rico que v0.3 externo, y vive fuera del sello
        por D-HOLO-5).
    Invariantes intactos: self_hash sella SOLO el header; PII guard en la ingesta,
    tombstone, verify_node/verify_chain y los falsadores de limitación honesta
    (F_HOLO-2 no-autenticidad, F_HOLO-9 lifecycle reversible) se conservan. Sigue
    NOT CRYPTOGRAPHICALLY SECURE. No se integran P_K, PostgreSQL ni DataAkai.

POSTURA CRIPTOGRÁFICA (axioma vinculante — Regla #0):
    CRYPTOGRAPHICALLY_SECURE = False, sin excepción.
    "Cryptographic security is never presumed. It must be demonstrated."
    Esto es una hash-chain SIN clave, firma ni anclaje externo. Detecta
    CORRUPCIÓN ACCIDENTAL y TAMPERING INGENUO (modificar sin recomputar).
    NO resiste a un adversario con acceso de escritura: quien pueda reescribir
    el header recompone payload_digest + self_hash + continuidad y la
    verificación dará PASS sobre una historia falsificada. Es INTEGRIDAD,
    NO AUTENTICIDAD. La autenticidad exigiría firma/notarización externa
    (eje aparte, no presumido aquí). Falsador F_HOLO-2 lo demuestra.

Decisiones aplicadas (docs/GENESIS_SPEC.md §8):
    D-HOLO-1: self_hash sella el HEADER (que contiene payload_digest), NO el
              payload crudo. Permite podar el payload sin invalidar el sello.
    D-HOLO-2: CRYPTOGRAPHICALLY_SECURE=False declarado; sin sobreventa.
    D-HOLO-3: la capa de navegación NO está sellada (lente mutable); se DECLARA
              en header["sealed_fields"]. "mutable por diseño", no "garantizado".
    D-HOLO-4: canonical_digest rechaza NaN/Infinity (allow_nan=False) y claves
              no-string (fail-loud). Postura RFC 8259 estricta, como el vault.
    D-HOLO-5: estado de poda (payload_state/pruned_at) vive FUERA del sello, en
              `lifecycle`, para que podar NO cambie self_hash ni rompa la
              continuidad. verify_node es condicional: con payload presente lo
              valida contra el digest sellado; ausente, confía en el digest
              sellado sin recomputar. Coste honesto: el tombstone es AUDITABLE
              pero NO tamper-evidente (lifecycle fuera del sello → reversible por
              un adversario con acceso de escritura sin que self_hash lo delate).
    D-HOLO-6: verify_chain tipifica JSON inválido como FALLO FORENSE LIMPIO
              (reporte), nunca excepción no controlada.

Contrato de verificación de DOS niveles (§8.1):
    (1) bloque     — canonical_digest(header)==self_hash  y, si payload presente,
                     canonical_digest(payload)==header.payload_digest.
    (2) continuidad — header.prev_hash == self_hash del nodo previo (cadena).

Módulo HOJA: stdlib + `pii_guard` (otro módulo HOJA, stdlib-only). La INGESTA
responsable (F_HOLO-5) exige escanear PII ANTES de sellar el payload; `pii_guard`
no importa nada del kernel, así que la dependencia es HOJA→HOJA y NO crea ciclo.
Sigue SIN importar A_∅/kaprekar/adapters (eso sí rompería la condición hoja).
"""

from __future__ import annotations

import hashlib
import json
import uuid
from datetime import datetime, timezone
from typing import Any, Dict, Iterable, List, Optional, Union

from aeth3r_core import pii_guard

CRYPTOGRAPHICALLY_SECURE: bool = False

SCHEMA_VERSION: str = "0.3"
HASH_ALGO: str = "sha256"
CANONICALIZATION: str = "json;sort_keys;utf-8;allow_nan=false;str_keys_only"
GENESIS_PREV_HASH: str = "0" * 64

_SECURITY_NOTE: str = (
    "NOT CRYPTOGRAPHICALLY SECURE. Hash-chain sin clave/firma/anclaje externo. "
    "Detecta corrupcion accidental y tampering ingenuo; NO resiste adversario "
    "con acceso de escritura (recompone la cadena y verifica OK). Es integridad, "
    "no autenticidad. La seguridad no se presume: debe demostrarse."
)


class Mn3m051n3Error(Exception):
    """Error tipificado de dominio (fail-loud) para la capa de integridad."""


class PiiRejectedError(ValueError):
    """Rechazo de INGESTA: el payload contiene PII básica detectable (F_HOLO-5).

    Es un `ValueError` (contrato de INGESTA, no de canonicalización; por eso NO
    hereda de Mn3m051n3Error) por orden explícita: la ingesta responsable rechaza,
    no redacta en silencio. El mensaje lleva hallazgos REDACTADOS (nunca PII cruda).
    NO es seguridad criptográfica: `pii_guard` es heurístico ("básico", no
    exhaustivo); pasar el filtro NO garantiza ausencia de PII.
    """


def security_note() -> str:
    """Devuelve la postura criptográfica declarada (postura, no decoración)."""
    return _SECURITY_NOTE


def _now_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%fZ")


def _assert_str_keys(data: Any) -> None:
    """RFC 8259 estricto (D-HOLO-4): rechaza claves no-string recursivamente.

    json.dumps convierte claves int a "1" silenciosamente → {1:x} y {"1":x}
    colisionarian en el digest. Fail-loud para evitar la ambiguedad.
    """
    if isinstance(data, dict):
        for k, v in data.items():
            if not isinstance(k, str):
                raise Mn3m051n3Error(
                    f"clave no-string en payload: {k!r} ({type(k).__name__}); "
                    "RFC 8259 estricto exige claves string"
                )
            _assert_str_keys(v)
    elif isinstance(data, (list, tuple)):
        for item in data:
            _assert_str_keys(item)


def canonical_digest(data: Optional[Any]) -> Optional[str]:
    """Digest canonico determinista (SHA-256). None → None (payload ausente).

    D-HOLO-4: allow_nan=False rechaza NaN/Infinity; claves no-string rechazadas.
    """
    if data is None:
        return None
    _assert_str_keys(data)
    try:
        raw = json.dumps(
            data,
            sort_keys=True,
            separators=(",", ":"),
            allow_nan=False,
            ensure_ascii=False,
        )
    except ValueError as exc:
        raise Mn3m051n3Error(
            f"payload no canonicalizable (NaN/Infinity prohibidos, RFC 8259): {exc}"
        ) from exc
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


def build_node(
    payload: Any,
    navigation: Optional[Dict[str, Any]] = None,
    prev_hash: str = GENESIS_PREV_HASH,
    *,
    node_id: Optional[str] = None,
    created_at: Optional[str] = None,
    caused_by: Optional[str] = None,
    scan_pii: bool = True,
) -> Dict[str, Any]:
    """Construye un HoloNode (capa integridad). node_id/created_at inyectables
    para tests reproducibles (patron canonizado: injection opcional).

    El header SELLADO contiene solo lo invariante a la poda. El estado de poda
    vive en `lifecycle` (NO sellado). La navegacion es lente mutable (NO sellada).

    INGESTA RESPONSABLE (F_HOLO-5): con scan_pii=True (defecto) el payload se
    escanea con pii_guard ANTES de sellar; si hay PII basica detectable se LANZA
    PiiRejectedError y el nodo NO se construye ni se sella (no llega al ledger).
    scan_pii=False es un opt-out EXPLICITO y auditable (no un bypass silencioso);
    heuristico, no exhaustivo (Regla #0: no es seguridad cripto).
    """
    if scan_pii and payload is not None:
        hallazgos = pii_guard.scan(payload)
        if hallazgos:
            tipos = sorted({h["tipo"] for h in hallazgos})
            muestras = [h["muestra_redactada"] for h in hallazgos]
            raise PiiRejectedError(
                f"payload rechazado en ingesta: PII basica detectada "
                f"({len(hallazgos)} hallazgo(s), tipos={tipos}, "
                f"muestras_redactadas={muestras}). El nodo NO se construye ni se "
                "sella. pii_guard es heuristico: pasar el filtro NO garantiza "
                "ausencia de PII."
            )
    digest = canonical_digest(payload)
    raw = json.dumps(payload, sort_keys=True, separators=(",", ":"), default=str)
    payload_size = len(raw.encode("utf-8")) if payload is not None else 0

    header: Dict[str, Any] = {
        "node_id": node_id or f"HN-{uuid.uuid4().hex[:12].upper()}",
        "schema_version": SCHEMA_VERSION,
        "created_at": created_at or _now_iso(),
        "hash_algo": HASH_ALGO,
        "canonicalization": CANONICALIZATION,
        "crypto_secure": CRYPTOGRAPHICALLY_SECURE,
        "prev_hash": prev_hash,
        "payload_digest": digest,
        "payload_size": payload_size,
        "caused_by": caused_by,
        "sealed_fields": {
            "sealed": "header (todos los campos, incl. payload_digest)",
            "unsealed_mutable": ["navigation", "lifecycle", "payload"],
            "note": "navigation/lifecycle son lente mutable por DISEÑO (D-HOLO-3), "
            "no garantia. payload se valida contra payload_digest cuando presente.",
        },
    }
    self_hash = canonical_digest(header)

    return {
        "header": header,
        "self_hash": self_hash,
        "lifecycle": {"payload_state": "full", "pruned_at": None, "pruned_reason": None},
        "payload": payload,
        "navigation": dict(navigation) if navigation else {},
    }


def prune_payload(node: Dict[str, Any], reason: str, *, pruned_at: Optional[str] = None) -> Dict[str, Any]:
    """Transicion full → pruned (D-HOLO-5). Descarta el payload pero conserva
    self_hash (sella el header, invariante a la poda) y registra un tombstone
    en `lifecycle`. Devuelve un nodo NUEVO (no muta el original).

    HONESTIDAD (architect): el tombstone es AUDITABLE pero NO tamper-evidente.
    `lifecycle` vive FUERA del sello (necesario para no romper la continuidad),
    asi que un adversario con acceso de escritura puede revertir payload_state o
    borrar pruned_at sin que self_hash lo delate. Limitacion declarada, no oculta
    (falsador F_HOLO-9). Tamper-evidencia del ciclo de vida exigiria firma externa.
    """
    if node.get("lifecycle", {}).get("payload_state") == "pruned":
        raise Mn3m051n3Error("nodo ya podado; poda no es reversible ni repetible")
    pruned = json.loads(json.dumps(node))  # copia profunda JSON-safe
    pruned["payload"] = None
    pruned["lifecycle"] = {
        "payload_state": "pruned",
        "pruned_at": pruned_at or _now_iso(),
        "pruned_reason": reason,
    }
    return pruned


def _safe_digest(data: Optional[Any]) -> "tuple[Optional[str], Optional[str]]":
    """canonical_digest absorbiendo Mn3m051n3Error → (digest, error_msg). Permite
    que el verificador nunca lance ante nodos malformados (D-HOLO-6 extendido)."""
    try:
        return canonical_digest(data), None
    except Mn3m051n3Error as exc:
        return None, str(exc)


def verify_node(node: Dict[str, Any]) -> Dict[str, Any]:
    """Nivel (1) bloque. Reporte forense — NUNCA lanza por nodos malformados.

    - self_hash == canonical_digest(header)
    - payload presente → canonical_digest(payload) == header.payload_digest
    - payload ausente (pruned) → confia en payload_digest sellado, no recomputa.
    - header/payload no canonicalizable (NaN, claves no-str) → fallo tipificado,
      no excepcion (architect: la promesa de auditor robusto cubre dicts, no solo str).
    """
    errors: List[str] = []
    try:
        header = node["header"]
        self_hash = node["self_hash"]
    except (KeyError, TypeError):
        return {"ok": False, "level": "block", "errors": ["estructura de nodo invalida"]}

    hdr_digest, hdr_err = _safe_digest(header)
    if hdr_err is not None:
        seal_ok = False
        errors.append(f"header no canonicalizable: {hdr_err}")
    else:
        seal_ok = hdr_digest == self_hash
        if not seal_ok:
            errors.append("self_hash no coincide con digest(header): header alterado")

    payload_state = node.get("lifecycle", {}).get("payload_state", "full")
    payload_ok: Optional[bool] = None
    if node.get("payload") is not None:
        pl_digest, pl_err = _safe_digest(node["payload"])
        if pl_err is not None:
            payload_ok = False
            errors.append(f"payload no canonicalizable: {pl_err}")
        else:
            payload_ok = pl_digest == header.get("payload_digest")
            if not payload_ok:
                errors.append("payload no coincide con payload_digest sellado: tampering ingenuo")
    elif payload_state != "pruned":
        errors.append("payload ausente pero lifecycle no declara 'pruned'")

    return {
        "ok": not errors,
        "level": "block",
        "seal_ok": seal_ok,
        "payload_ok": payload_ok,
        "payload_state": payload_state,
        "errors": errors,
    }


def verify_chain(nodes: Iterable[Union[Dict[str, Any], str]]) -> Dict[str, Any]:
    """Niveles (1)+(2). D-HOLO-6: JSON invalido → parse_failure (reporte limpio),
    NUNCA excepcion no controlada. Acepta dicts o lineas .jsonl (str).
    """
    parse_failures: List[Dict[str, Any]] = []
    block_failures: List[Dict[str, Any]] = []
    continuity_failures: List[Dict[str, Any]] = []
    parsed: List[Dict[str, Any]] = []

    for idx, item in enumerate(nodes):
        if isinstance(item, str):
            try:
                parsed.append(json.loads(item))
            except (json.JSONDecodeError, ValueError) as exc:
                parse_failures.append({"index": idx, "error": f"JSON invalido: {exc}"})
                parsed.append(None)  # placeholder para no desalinear continuidad
        else:
            parsed.append(item)

    prev_self = GENESIS_PREV_HASH
    for idx, node in enumerate(parsed):
        if node is None:
            prev_self = None  # cadena rota por linea corrupta
            continue
        block = verify_node(node)
        if not block["ok"]:
            block_failures.append({"index": idx, "errors": block["errors"]})
        declared_prev = node.get("header", {}).get("prev_hash")
        if prev_self is None or declared_prev != prev_self:
            continuity_failures.append(
                {"index": idx, "expected_prev": prev_self, "declared_prev": declared_prev}
            )
        prev_self = node.get("self_hash")

    ok = not (parse_failures or block_failures or continuity_failures)
    return {
        "ok": ok,
        "n_nodes": len(parsed),
        "parse_failures": parse_failures,
        "block_failures": block_failures,
        "continuity_failures": continuity_failures,
    }


def to_jsonl_line(node: Dict[str, Any]) -> str:
    """Serializa un nodo a una linea JSONL (persistencia es del llamador)."""
    return json.dumps(node, sort_keys=True, separators=(",", ":"), default=str)
