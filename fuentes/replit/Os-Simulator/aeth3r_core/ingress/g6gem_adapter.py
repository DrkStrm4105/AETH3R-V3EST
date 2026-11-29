"""
G6Gem -> NodePacket Adapter (G6GEM-Φ-001, spec congelada).

Traductor puro: sobre externo G6Gem -> NodePacket canónico -> event_bus existente.

Frontera dura (ver docs/G6GEM_ADAPTER_SPEC.md §8):
  - NO escribe en disco. NO crea storage/. NO rutas paralelas.
  - NO inventa bus (usa server.event_bus, inyectable).
  - NO ejecuta la intención (eso es de un subscriber del bus).
  - NO usa uuid4: la identidad es determinista por contenido invariante.

Frase de pared: G6Gem no ejecuta. G6Gem ingresa. NodePacket transporta. El bus decide.
"""

from __future__ import annotations

import copy
import hashlib
import json
import re
from datetime import datetime, timezone
from typing import Any, Dict, Optional

from aeth3r_core.node_packet import NodePacket

# --- Decisiones firmadas (§7) -------------------------------------------------
ALLOWED_PROTOCOLS = {"G6Gem"}
ALLOWED_VERSIONS = {"0.1"}            # RECHAZA "0.1-B" (sin emisor real)
INGRESS_LAYER = "L5_API"             # frontera de transporte, no núcleo
INGRESS_EVENT = "ingress.g6gem"      # convención 2 segmentos del bus
ADAPTER_SOURCE = "g6gem_adapter"

_SAFE_RE = re.compile(r"[^a-zA-Z0-9_\-]")


def _now_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%fZ")


def safe_name(value: Any) -> str:
    """Sanea un valor que aparecerá como entrada de log/evento."""
    return _SAFE_RE.sub("_", str(value))[:64]


def _invariant_packet_id(root_id: Any, intent: Any, context: Any, content: Any) -> str:
    """
    packet_id determinista sobre el CONTENIDO INVARIANTE únicamente.

    Excluye origin/validation/version/packet_type/return/canal/timestamp:
    mismo contenido semántico => mismo id, venga del canal que venga (F1/F7).

    JSON estricto SIN default=str: un tipo no serializable a JSON levanta
    TypeError, que el llamante traduce a `contenido_no_serializable` (no se
    coerciona a string para no introducir colisiones por stringify).
    """
    raw = json.dumps(
        {"root_id": root_id, "intent": intent, "context": context, "content": content},
        sort_keys=True,
        separators=(",", ":"),
    ).encode("utf-8")
    return hashlib.blake2b(raw, digest_size=16).hexdigest()


def _err(code: str) -> Dict[str, Any]:
    return {"ok": False, "error": code}


def adapt_g6gem(raw: Any, *, bus: Optional[Any] = None) -> Dict[str, Any]:
    """
    Traduce un sobre G6Gem (str JSON o dict ya parseado) a NodePacket y lo
    emite al bus interno. Devuelve {"ok": True, ...} o {"ok": False, "error"}.
    Nunca lanza por entrada inválida: el rechazo es tipificado.
    """
    # 1. Parse tolerante (str/bytes JSON o dict).
    if isinstance(raw, (str, bytes)):
        try:
            envelope = json.loads(raw)
        except (json.JSONDecodeError, ValueError):
            return _err("json_invalido")
    elif isinstance(raw, dict):
        envelope = raw
    else:
        return _err("json_invalido")

    if not isinstance(envelope, dict):
        return _err("json_invalido")

    # 2. Validación (rechazo limpio, nunca excepción cruda).
    if envelope.get("protocol") not in ALLOWED_PROTOCOLS:
        return _err("protocolo_no_permitido")
    if envelope.get("version") not in ALLOWED_VERSIONS:
        return _err("version_no_permitida")

    root_id = envelope.get("root_id")
    if not isinstance(root_id, str) or not root_id:
        return _err("falta_root_id")

    intent = envelope.get("intent")
    if not isinstance(intent, dict):
        return _err("intent_no_dict")
    context = envelope.get("context")
    if not isinstance(context, dict):
        return _err("context_no_dict")
    content = envelope.get("payload")
    if not isinstance(content, dict):
        return _err("payload_no_dict")

    # 3. Identidad invariante al canal.
    try:
        packet_id = _invariant_packet_id(root_id, intent, context, content)
    except TypeError:
        return _err("contenido_no_serializable")

    # 4. Payload canónico — preservación lossless (todo el sobre se conserva;
    #    sólo {root_id,intent,context,content} afectaron la identidad).
    #    SNAPSHOT defensivo (deepcopy): congela la evidencia en el momento del
    #    ingreso. Mutar el `envelope` del llamante DESPUÉS no debe alterar lo ya
    #    emitido (forensic-honesty: la evidencia no se reescribe a posteriori).
    payload = {
        "root_id": root_id,
        "intent": copy.deepcopy(intent),
        "context": copy.deepcopy(context),
        "content": copy.deepcopy(content),
        "origin": copy.deepcopy(envelope.get("origin")),
        "validation": copy.deepcopy(envelope.get("validation")),
        "g6gem_version": envelope.get("version"),
        "packet_type": envelope.get("packet_type"),
        "return": copy.deepcopy(envelope.get("return")),
        "received_at": _now_iso(),
    }

    packet = NodePacket(
        layer=INGRESS_LAYER,
        payload=payload,
        source_module=ADAPTER_SOURCE,
        packet_id=packet_id,          # explícito => el canónico NO recomputa
        correlation_id=root_id,       # agrupa por raíz
    )

    # 5. Emisión al bus existente (inyectable; default = singleton lazy).
    if bus is None:
        from server.event_bus import event_bus as bus  # lazy: mantiene módulo hoja

    bus.emit(
        INGRESS_EVENT,
        {"node_packet": packet.to_dict(), "root_id": safe_name(root_id)},
        source=ADAPTER_SOURCE,
    )

    # El adaptador termina aquí. Ejecutar la intención es de un subscriber.
    return {
        "ok": True,
        "packet_id": packet_id,
        "root_id": root_id,
        "intent": intent,
        "emitted_event": INGRESS_EVENT,
    }
