"""
ModulesHeartbeatTickAdapter — UnifiedTick C1.1-C-4A

Envuelve `emit_module_heartbeat()` (server/module_registry.py:342),
la función real invocada por `POST /api/modules/heartbeat`.

Caso especial del subgrupo C: PRIMER adapter que NO muta el módulo
envuelto pero SÍ emite a un bus externo (`event_bus`). La invariante
§6 #8 del spec (`is_observer=True ⇒ side_effects=[]`) fuerza
`is_observer=False` aunque la lectura del registry sea pura — emitir
a un bus es un acto del sistema.

Decisiones cerradas:
- `name = "modules_heartbeat"`
- `dimension = "module_registry_vitality"`
- `deterministic = False` (Event(timestamp=time.time()) añadido por
  event_bus.emit en server/event_bus.py:30)
- `is_observer = False` (emite + muta event_bus._metrics)
- `phase_before = phase_after = None` (no fase enum)
- `state_delta = {}` (registry no muta)
- side_effects: `emitted: event_bus.modules.heartbeat` + el side
  effect interno del bus (`mutated: event_bus._metrics.events_emitted`,
  `appended: event_bus._event_log`).

Cero modificación a server/module_registry.py ni server/event_bus.py.
Cero modificación al endpoint.
"""
from __future__ import annotations

import time
from typing import Any, Dict, List, Optional

from aeth3r_core.tick.protocol import TickContext, TickResult


def _read_registry_status_safe() -> Dict[str, Any]:
    """Lectura pura del registry. Devuelve {} si falla (no romper tick)."""
    try:
        from server.module_registry import get_registry_status
        return get_registry_status() or {}
    except Exception:
        return {}


def _build_measurement(status: Dict[str, Any]) -> Dict[str, float]:
    """measurement con claves reales del registry. Solo numéricos.
    No inventar — si una clave falta del status, no aparece.
    """
    measurement: Dict[str, float] = {}
    if "total_modules" in status:
        measurement["modules_total"] = float(status["total_modules"])
    if "loaded_modules" in status:
        measurement["modules_loaded"] = float(status["loaded_modules"])
    if "coverage" in status:
        measurement["coverage"] = float(status["coverage"])
    if "critical_missing" in status and isinstance(
        status["critical_missing"], list
    ):
        measurement["critical_missing_count"] = float(
            len(status["critical_missing"])
        )
    if "layers" in status and isinstance(status["layers"], dict):
        measurement["layers_count"] = float(len(status["layers"]))
    return measurement


def _build_event_payload(status: Dict[str, Any]) -> Dict[str, Any]:
    """Payload mínimo del evento — espejo del que emite_module_heartbeat
    pone en event_bus (loaded/total/coverage/critical_missing).
    Solo claves disponibles; no inventar.
    """
    payload: Dict[str, Any] = {}
    if "loaded_modules" in status:
        payload["loaded"] = status["loaded_modules"]
    if "total_modules" in status:
        payload["total"] = status["total_modules"]
    if "coverage" in status:
        payload["coverage"] = status["coverage"]
    if "critical_missing" in status:
        payload["critical_missing"] = list(status.get("critical_missing", []))
    return payload


class ModulesHeartbeatTickAdapter:
    """TickSource para POST /api/modules/heartbeat."""

    name: str = "modules_heartbeat"
    dimension: str = "module_registry_vitality"
    deterministic: bool = False
    is_observer: bool = False

    def current_phase(self) -> Optional[str]:
        # No hay fase enum para el module registry.
        return None

    def supports_dry_run(self) -> bool:
        # dry_run respetado: no emite, devuelve warning explícito.
        return True

    def tick(self, ctx: TickContext) -> TickResult:
        t0 = time.perf_counter()
        warnings: List[str] = []
        errors: List[str] = []

        if ctx.dry_run:
            # No emitir. Devolver measurement parcial vía lectura pura.
            status = _read_registry_status_safe()
            measurement = _build_measurement(status)
            warnings.append("dry_run_not_supported_yet")
            duration_ms = (time.perf_counter() - t0) * 1000.0
            return TickResult(
                source=self.name,
                phase_before=None,
                phase_after=None,
                state_delta={},
                measurement=measurement,
                events=[],
                warnings=warnings,
                errors=errors,
                duration_ms=duration_ms,
                deterministic=self.deterministic,
                tick_id=ctx.tick_id,
                correlation_id=ctx.correlation_id,
                side_effects=[],
            )

        # Camino real: invocar la función envuelta. NO modificamos el
        # módulo — usamos exactamente la misma entry-point que el
        # endpoint Flask.
        #
        # AUDITORÍA FORENSE (hallazgo del code review C1.1-C-4A):
        # `server.module_registry.emit_module_heartbeat()` envuelve
        # internamente `try/except Exception: pass` (líneas 342-353
        # del módulo). Si el bus, el registry o cualquier dependencia
        # interna falla, la función retorna SIN levantar y SIN señal.
        # Para evitar "falso positivo forense" (declarar
        # `emitted/mutated/appended` cuando la emisión silenciosamente
        # no ocurrió), instrumentamos el bus before/after y derivamos
        # los side_effects del cambio observado, no de la suposición.
        status = _read_registry_status_safe()

        try:
            from server.event_bus import event_bus as _bus_pre
            metrics_before = _bus_pre._metrics.get("events_emitted", 0)
            log_size_before = len(_bus_pre._event_log)
            bus_observable = True
        except Exception:
            metrics_before = None
            log_size_before = None
            bus_observable = False

        try:
            from server.module_registry import emit_module_heartbeat
            emit_module_heartbeat()
        except Exception as exc:
            # En la práctica esto no debería ocurrir (la función
            # envuelta atrapa todo internamente), pero si aguas abajo
            # alguien rompe la garantía, lo capturamos honestamente.
            errors.append(
                f"modules_heartbeat_emit_failed: "
                f"{type(exc).__name__}: {exc}"
            )

        # Verificar que la emisión realmente ocurrió.
        emit_actually_happened = False
        if bus_observable:
            try:
                from server.event_bus import event_bus as _bus_post
                metrics_after = _bus_post._metrics.get("events_emitted", 0)
                log_size_after = len(_bus_post._event_log)
                if (metrics_after > metrics_before
                        and log_size_after > log_size_before):
                    emit_actually_happened = True
                else:
                    warnings.append(
                        "modules_heartbeat_emit_silently_failed"
                    )
            except Exception:
                # No podemos verificar — no declarar nada que no
                # podemos respaldar.
                warnings.append(
                    "modules_heartbeat_emit_unverifiable"
                )
        else:
            warnings.append("modules_heartbeat_emit_unverifiable")

        measurement = _build_measurement(status)
        event_payload = _build_event_payload(status)

        events: List[Dict[str, Any]] = []
        # El evento solo se reporta si la emisión real ocurrió Y
        # tenemos payload para describirla. NO mentir.
        if event_payload and emit_actually_happened:
            events.append({
                "type": "MODULES_HEARTBEAT_EMITTED",
                "source": "modules_heartbeat",
                "payload": event_payload,
            })

        side_effects: List[str] = []
        # Solo declarar side_effects que el bus mismo confirmó.
        if emit_actually_happened:
            side_effects.append("emitted: event_bus.modules.heartbeat")
            side_effects.append("mutated: event_bus._metrics.events_emitted")
            side_effects.append("appended: event_bus._event_log")

        duration_ms = (time.perf_counter() - t0) * 1000.0

        return TickResult(
            source=self.name,
            phase_before=None,
            phase_after=None,
            state_delta={},
            measurement=measurement,
            events=events,
            warnings=warnings,
            errors=errors,
            duration_ms=duration_ms,
            deterministic=self.deterministic,
            tick_id=ctx.tick_id,
            correlation_id=ctx.correlation_id,
            side_effects=side_effects,
        )
