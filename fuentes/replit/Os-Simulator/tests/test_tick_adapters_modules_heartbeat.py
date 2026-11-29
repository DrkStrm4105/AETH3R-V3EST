"""Tests para ModulesHeartbeatTickAdapter (UnifiedTick C1.1-C-4A).

Cubre:
- Import limpio (no arrastra Flask app, DB ni sockets).
- isinstance(adapter, TickSource).
- Declaraciones (name/dimension/deterministic/is_observer).
- tick(ctx) → TickResult.
- tick_id/correlation_id preservados.
- phase_before/phase_after = None.
- measurement con claves reales del registry.
- state_delta == {} (no muta registry).
- side_effects con `emitted: event_bus.modules.heartbeat`.
- dry_run=True no emite y devuelve warning explícito.
- Test contractual: aunque sea read-only sobre registry, NO es observer
  porque emite (regla §6 #8 del spec).
"""
from __future__ import annotations

import importlib
import sys
import unittest
import uuid
from datetime import datetime, timezone

from aeth3r_core.tick.protocol import TickContext, TickResult, TickSource
from aeth3r_core.tick.adapters.modules_heartbeat import (
    ModulesHeartbeatTickAdapter,
)


def _make_ctx(*, dry_run: bool = False) -> TickContext:
    return TickContext(
        tick_id=uuid.uuid4().hex,
        timestamp=datetime.now(timezone.utc),
        source="modules_heartbeat",
        correlation_id="corr-modules-heartbeat-test",
        dry_run=dry_run,
        inputs={},
    )


class TestModulesHeartbeatAdapterImportClean(unittest.TestCase):
    def test_no_flask_app_pulled_by_adapter_module(self):
        """Importar el adapter NO debe arrastrar Flask `app` ni
        servidor SocketIO ni psycopg2.
        """
        # Forzar reimport limpio del módulo del adapter para validar
        # que su import top-level no importa cosas pesadas.
        mod_name = "aeth3r_core.tick.adapters.modules_heartbeat"
        if mod_name in sys.modules:
            del sys.modules[mod_name]
        # Limpiar cualquier import previo de app/Flask que podría
        # enmascarar el test (si corremos esto aislado).
        # NO eliminamos los que ya estén cargados por otros tests:
        # nos basta con verificar que NO los importa por nuestra cuenta.
        before_modules = set(sys.modules.keys())
        importlib.import_module(mod_name)
        new_modules = set(sys.modules.keys()) - before_modules
        # Permitidos (módulo + dependencias internas livianas).
        forbidden_substrings = ("flask_socketio", "socketio", "psycopg2")
        offenders = [
            m for m in new_modules
            if any(s in m for s in forbidden_substrings)
        ]
        self.assertEqual(
            offenders, [],
            f"Adapter pulled forbidden modules: {offenders}"
        )


class TestModulesHeartbeatAdapter(unittest.TestCase):
    def setUp(self):
        self.adapter = ModulesHeartbeatTickAdapter()

    def test_isinstance_ticksource(self):
        self.assertIsInstance(self.adapter, TickSource)

    def test_declarations(self):
        self.assertEqual(self.adapter.name, "modules_heartbeat")
        self.assertEqual(self.adapter.dimension, "module_registry_vitality")
        # deterministic=False porque event_bus.emit añade
        # Event(timestamp=time.time()).
        self.assertFalse(self.adapter.deterministic)
        # is_observer=False aunque la lectura del registry sea pura:
        # emitir a event_bus es un acto del sistema.
        self.assertFalse(self.adapter.is_observer)

    def test_tick_returns_tickresult(self):
        ctx = _make_ctx()
        res = self.adapter.tick(ctx)
        self.assertIsInstance(res, TickResult)

    def test_traceability_preserved(self):
        ctx = _make_ctx()
        res = self.adapter.tick(ctx)
        self.assertEqual(res.tick_id, ctx.tick_id)
        self.assertEqual(res.correlation_id, ctx.correlation_id)
        self.assertEqual(res.source, "modules_heartbeat")

    def test_phase_is_none(self):
        """No hay fase enum persistente para module registry."""
        res = self.adapter.tick(_make_ctx())
        self.assertIsNone(res.phase_before)
        self.assertIsNone(res.phase_after)

    def test_measurement_has_real_keys_only(self):
        """measurement debe contener solo claves reales del registry,
        sin invenciones. Las claves que SÍ deben aparecer (porque
        get_registry_status las garantiza tras initialize_modules):
        modules_total, modules_loaded, coverage, critical_missing_count,
        layers_count.
        """
        # Asegurar que el registry está inicializado (idempotente).
        from server.module_registry import initialize_modules
        initialize_modules()
        res = self.adapter.tick(_make_ctx())
        expected_keys = {
            "modules_total", "modules_loaded", "coverage",
            "critical_missing_count", "layers_count",
        }
        self.assertTrue(
            expected_keys.issubset(set(res.measurement.keys())),
            f"missing keys: {expected_keys - set(res.measurement.keys())}"
        )
        # Todos los valores deben ser float (numéricos).
        for k, v in res.measurement.items():
            self.assertIsInstance(v, float, f"{k}={v!r} no es float")

    def test_state_delta_is_empty(self):
        """El registry no muta — state_delta debe estar vacío."""
        res = self.adapter.tick(_make_ctx())
        self.assertEqual(res.state_delta, {})

    def test_side_effects_includes_emit(self):
        """El side-effect canónico del emit debe estar declarado."""
        res = self.adapter.tick(_make_ctx())
        self.assertIn(
            "emitted: event_bus.modules.heartbeat", res.side_effects
        )
        # También se declaran las mutaciones internas del bus
        # (metrics + log) para auditoría completa.
        self.assertIn(
            "mutated: event_bus._metrics.events_emitted", res.side_effects
        )
        self.assertIn(
            "appended: event_bus._event_log", res.side_effects
        )

    def test_dry_run_does_not_emit_and_warns(self):
        """dry_run=True NO debe emitir al bus y debe avisar."""
        from server.event_bus import event_bus
        # Asegurar registry inicializado para que measurement parcial
        # tenga datos.
        from server.module_registry import initialize_modules
        initialize_modules()
        emitted_before = event_bus._metrics.get("events_emitted", 0)
        log_size_before = len(event_bus._event_log)

        res = self.adapter.tick(_make_ctx(dry_run=True))

        emitted_after = event_bus._metrics.get("events_emitted", 0)
        log_size_after = len(event_bus._event_log)

        self.assertEqual(emitted_before, emitted_after,
                         "dry_run NO debe incrementar events_emitted")
        self.assertEqual(log_size_before, log_size_after,
                         "dry_run NO debe agregar al _event_log")
        self.assertIn("dry_run_not_supported_yet", res.warnings)
        self.assertEqual(res.side_effects, [])
        self.assertEqual(res.state_delta, {})
        # measurement parcial SÍ se permite en dry_run (lectura pura).
        # No imponemos contenido — solo que el warning esté.

    def test_real_tick_emits_to_event_bus(self):
        """El tick real DEBE incrementar el contador del bus
        (validación viva de que el side_effect declarado se honra).
        """
        from server.event_bus import event_bus
        emitted_before = event_bus._metrics.get("events_emitted", 0)
        log_size_before = len(event_bus._event_log)

        res = self.adapter.tick(_make_ctx())

        emitted_after = event_bus._metrics.get("events_emitted", 0)
        log_size_after = len(event_bus._event_log)

        self.assertEqual(res.errors, [])
        self.assertGreater(emitted_after, emitted_before,
                           "tick real debe emitir al bus")
        self.assertGreater(log_size_after, log_size_before,
                           "tick real debe agregar al _event_log")

    def test_event_payload_present_when_status_available(self):
        """Si el registry está inicializado, el evento
        MODULES_HEARTBEAT_EMITTED debe estar en events con payload
        no vacío y serializable.
        """
        from server.module_registry import initialize_modules
        initialize_modules()
        res = self.adapter.tick(_make_ctx())
        emit_events = [
            e for e in res.events if e.get("type") == "MODULES_HEARTBEAT_EMITTED"
        ]
        self.assertEqual(len(emit_events), 1)
        ev = emit_events[0]
        self.assertEqual(ev["source"], "modules_heartbeat")
        self.assertIn("payload", ev)
        # Payload mínimo esperado.
        for k in ("loaded", "total", "coverage", "critical_missing"):
            self.assertIn(k, ev["payload"], f"falta key '{k}' en payload")
        # Serializable JSON.
        import json
        json.dumps(ev)  # no debe levantar


class TestModulesHeartbeatForensicHonesty(unittest.TestCase):
    """Tests del hallazgo del code review C1.1-C-4A:
    `emit_module_heartbeat()` tiene `try/except: pass` interno.
    El adapter NO debe declarar side_effects que no puede verificar.
    """

    def test_silent_emit_failure_no_false_positive_side_effects(self):
        """Si el emit falla silenciosamente (sin levantar excepción
        pero tampoco emitiendo al bus), el adapter debe:
        - NO declarar `emitted/mutated/appended` en side_effects
        - NO incluir el evento MODULES_HEARTBEAT_EMITTED
        - Emitir warning `modules_heartbeat_emit_silently_failed`
        """
        from unittest import mock
        adapter = ModulesHeartbeatTickAdapter()

        # Patch: emit_module_heartbeat se vuelve no-op (no emite, no
        # levanta) — exactamente el comportamiento del bug forense.
        with mock.patch(
            "server.module_registry.emit_module_heartbeat",
            new=lambda: None,
        ):
            res = adapter.tick(_make_ctx())

        self.assertNotIn(
            "emitted: event_bus.modules.heartbeat", res.side_effects,
            "side_effects no debe declarar emit que no ocurrió"
        )
        self.assertNotIn(
            "mutated: event_bus._metrics.events_emitted", res.side_effects
        )
        self.assertNotIn(
            "appended: event_bus._event_log", res.side_effects
        )
        self.assertEqual(
            [e for e in res.events if e.get("type") == "MODULES_HEARTBEAT_EMITTED"],
            [],
            "evento MODULES_HEARTBEAT_EMITTED no debe aparecer si no se emitió"
        )
        self.assertIn(
            "modules_heartbeat_emit_silently_failed", res.warnings
        )
        self.assertEqual(res.errors, [],
                         "fallo silencioso NO debe poblar errors")


class TestModulesHeartbeatNotObserverContract(unittest.TestCase):
    """Test contractual del cierre del subgrupo C: read-only-sobre-fuente
    NO implica is_observer=True si emite a un bus externo.
    """

    def test_emit_forces_is_observer_false(self):
        """Aunque get_registry_status() es lectura pura, el adapter
        emite a event_bus → no puede declararse observer (regla §6 #8
        del spec: is_observer=True ⇒ side_effects=[]).
        """
        adapter = ModulesHeartbeatTickAdapter()
        self.assertFalse(adapter.is_observer)
        res = adapter.tick(_make_ctx())
        # Si is_observer=False, el adapter PUEDE tener side_effects.
        # Verificamos que efectivamente los tiene (no es observer
        # disfrazado).
        self.assertGreater(
            len(res.side_effects), 0,
            "modules_heartbeat declara is_observer=False — debe tener "
            "side_effects reales (emit) que justifiquen la declaración."
        )


if __name__ == "__main__":
    unittest.main()
