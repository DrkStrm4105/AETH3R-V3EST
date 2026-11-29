"""
FIT-GML Audit Bridge — suscribe al Event Bus y registra merkle hashes
de la cinta fractal en el HLC log cada N appends.

Esta es la PRIMERA arista real de cohesión entre subsistemas:
  FIT-GML → Event Bus → HLC chain

Antes: el merkle de FractalTape era un hash huérfano sin auditoría.
Ahora: cada N=10 appends, el merkle entra en la cadena tamper-evident
del HLC validator global como un evento `fit_gml.merkle_anchor`.

Uso desde app.py:
  from aeth3r_core.fit_gml_audit import init_fit_gml_audit
  init_fit_gml_audit()  # idempotente
"""

from __future__ import annotations

import os
import threading
from typing import Any, Dict, Optional

from server.event_bus import event_bus, Event
from aeth3r_core.node_packet import NodePacket


# Estado del bridge — protege contra doble inicialización
_BRIDGE_STATE: Dict[str, Any] = {
    "initialized": False,
    "appends_seen": 0,
    "anchors_recorded": 0,
    "last_merkle_anchored": None,
    "last_anchor_ts": None,
    "last_anchor_status": None,
    "errors": 0,
}
_BRIDGE_LOCK = threading.Lock()


def get_audit_status() -> Dict[str, Any]:
    """Devuelve un snapshot del estado del puente + threshold efectivo."""
    with _BRIDGE_LOCK:
        snap = dict(_BRIDGE_STATE)
    snap["threshold"] = _get_threshold()
    return snap


def _anchor_in_hlc(merkle_hash: str, packet: NodePacket) -> Optional[Dict[str, Any]]:
    """
    Crea un evento HLC con el merkle como contenido y lo valida en el
    chain del producer local. Devuelve el dict de aceptación del validator
    o None si HLC no está disponible.
    """
    try:
        from aeth3r_core.hlc import (
            get_validator, get_node_hlc, get_local_producer_id,
            Event as HLCEvent, ZERO_HASH, event_hash, compute_mac,
        )
    except Exception:
        return {"ok": False, "reason": "HLC_UNAVAILABLE"}

    try:
        validator = get_validator()
        node = get_node_hlc()
        producer_id = get_local_producer_id()

        # Construir el siguiente seq y prev_hash desde la cadena del producer
        chain = validator._chain(producer_id)
        next_seq = chain.last_seq + 1
        prev_hash = chain.last_hash if chain.last_seq >= 0 else ZERO_HASH

        # Generar HLC monotónica (avanza el reloj local)
        hlc_now = node.generate()

        # Payload canónico: CBOR sobre el contenido (Event.payload es bytes)
        import cbor2 as _cbor
        payload_dict = {
            "merkle": merkle_hash,
            "packet_id": packet.packet_id,
            "layer": packet.layer,
            "source": packet.source_module,
            "appends_count": _BRIDGE_STATE["appends_seen"],
        }
        payload_bytes = _cbor.dumps(payload_dict, canonical=True)

        ev = HLCEvent(
            event_id=os.urandom(16),
            producer_id=producer_id,
            seq=next_seq,
            prev_core_hash=prev_hash,
            hlc=hlc_now,
            kind="fit_gml.merkle_anchor",
            payload=payload_bytes,
        )

        mac = compute_mac(ev, validator.session_key) if validator.session_key else None
        result = validator.accept_event(ev, mac=mac)
        return result
    except Exception as e:
        return {"ok": False, "reason": f"ANCHOR_ERROR:{type(e).__name__}"}


def _get_threshold() -> int:
    """Lee FIT_GML_ANCHOR_EVERY con bound check (>=1) para evitar mod 0."""
    try:
        raw = int(os.environ.get("FIT_GML_ANCHOR_EVERY", "10"))
    except (TypeError, ValueError):
        raw = 10
    return max(1, raw)


def _on_cell_appended(event: Event) -> None:
    """
    Suscriptor del bus. Recibe `fit_gml.cell_appended` y, cada N appends,
    ancla el merkle en el HLC log.
    """
    threshold = _get_threshold()
    with _BRIDGE_LOCK:
        _BRIDGE_STATE["appends_seen"] += 1
        should_anchor = (_BRIDGE_STATE["appends_seen"] % threshold) == 0

    if not should_anchor:
        return

    data = event.data or {}
    merkle = data.get("merkle")
    if not merkle:
        return

    # NodePacket que viaja como contenido auditable
    packet = NodePacket(
        layer="L7_METAKERNEL",
        source_module="fit_gml.fractal_tape",
        payload={
            "merkle": merkle,
            "cell_id": data.get("cell_id"),
            "trigger": "anchor_threshold",
        },
    )

    result = _anchor_in_hlc(merkle, packet)

    with _BRIDGE_LOCK:
        if result and result.get("ok"):
            _BRIDGE_STATE["anchors_recorded"] += 1
            _BRIDGE_STATE["last_merkle_anchored"] = merkle
            _BRIDGE_STATE["last_anchor_status"] = "ok"
        else:
            _BRIDGE_STATE["errors"] += 1
            _BRIDGE_STATE["last_anchor_status"] = (
                result.get("reason", "unknown") if result else "no_result"
            )
        import time as _t
        _BRIDGE_STATE["last_anchor_ts"] = _t.time()


def init_fit_gml_audit() -> bool:
    """
    Inscribe el suscriptor en el bus. Idempotente: llamar varias veces no
    duplica la suscripción.
    """
    with _BRIDGE_LOCK:
        if _BRIDGE_STATE["initialized"]:
            return False
        _BRIDGE_STATE["initialized"] = True

    event_bus.subscribe("fit_gml.cell_appended", _on_cell_appended)
    print("[FIT_GML_AUDIT] subscribed to fit_gml.cell_appended → HLC anchor every N")
    return True
