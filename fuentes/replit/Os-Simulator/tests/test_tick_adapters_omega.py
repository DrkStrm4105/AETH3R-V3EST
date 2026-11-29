"""Tests para OmegaHeartbeatTickAdapter (UnifiedTick C1.1-C-4C).

Auditoría documentada como tests vivos:
- endpoint POST /api/omega/heartbeat → omega_heartbeat()
  → OMEGA.heartbeat()
- mutaciones reales en cascada por fase
- caps 500 (value_gradients) y 200 (action_log) → patrón evidencia
  secundaria del C-4B aplica.
"""
from __future__ import annotations

import importlib
import sys
import unittest
import uuid
from datetime import datetime, timezone

from aeth3r_core.tick.protocol import TickContext, TickResult, TickSource


def _make_ctx(*, dry_run: bool = False) -> TickContext:
    return TickContext(
        tick_id=uuid.uuid4().hex,
        timestamp=datetime.now(timezone.utc),
        source="omega_heartbeat",
        correlation_id="corr-omega-test",
        dry_run=dry_run,
        inputs={},
    )


class _OmegaSnapshot:
    """Snapshot/restore meticuloso del singleton OMEGA. Aísla los
    tests del estado global. Restaura escalares + listas + base_values
    de cada patent + market.active_licenses + market._otros."""
    def __init__(self):
        from server.omega_vortex import get_omega_vortex
        self.omega = get_omega_vortex()
        self._heartbeat_count = self.omega.heartbeat_count
        self._system_fund = self.omega.system_fund
        self._total_value_generated = self.omega.total_value_generated
        self._total_energy_consumed = getattr(
            self.omega, "total_energy_consumed", 0.0
        )
        self._value_gradients = list(self.omega.value_gradients)
        self._action_log = list(self.omega.action_log)
        # ip_portfolio: solo restaurar campos mutables.
        self._patent_state: dict = {}
        for pid, p in self.omega.ip_portfolio.items():
            self._patent_state[pid] = {
                "base_value": p.base_value,
                "license_revenue": p.license_revenue,
                "maintenance_costs": p.maintenance_costs,
            }
        # market.active_licenses + market._otros.
        try:
            self._active_licenses = list(self.omega.market.active_licenses)
        except Exception:
            self._active_licenses = None
        # chrono.cycle_count + start_time (para evitar drift).
        self._chrono_cycle = self.omega.chrono.cycle_count
        self._chrono_start = self.omega.chrono.start_time

    def restore(self):
        self.omega.heartbeat_count = self._heartbeat_count
        self.omega.system_fund = self._system_fund
        self.omega.total_value_generated = self._total_value_generated
        self.omega.total_energy_consumed = self._total_energy_consumed
        self.omega.value_gradients = list(self._value_gradients)
        self.omega.action_log = list(self._action_log)
        for pid, st in self._patent_state.items():
            if pid in self.omega.ip_portfolio:
                p = self.omega.ip_portfolio[pid]
                p.base_value = st["base_value"]
                p.license_revenue = st["license_revenue"]
                p.maintenance_costs = st["maintenance_costs"]
        if self._active_licenses is not None:
            try:
                self.omega.market.active_licenses = list(
                    self._active_licenses
                )
            except Exception:
                pass
        self.omega.chrono.cycle_count = self._chrono_cycle
        self.omega.chrono.start_time = self._chrono_start


class TestOmegaAuditTrail(unittest.TestCase):
    """Auditoría documentada como tests vivos."""

    def test_endpoint_blueprint_exists(self):
        from server.blueprints import omega_bp
        # blueprint registra /api/omega/heartbeat
        rules = []
        for rule in omega_bp.bp.deferred_functions:
            pass  # placeholder; verificación real abajo
        # Forma robusta: importar y verificar la función expuesta.
        from server.blueprints.omega_bp import omega_vortex_heartbeat
        self.assertTrue(callable(omega_vortex_heartbeat))

    def test_module_function_exists(self):
        from server.omega_vortex import omega_heartbeat, OMEGA
        self.assertTrue(callable(omega_heartbeat))
        self.assertTrue(hasattr(OMEGA, "heartbeat"))

    def test_heartbeat_actually_mutates(self):
        from server.omega_vortex import get_omega_vortex
        snap = _OmegaSnapshot()
        try:
            o = get_omega_vortex()
            before = o.heartbeat_count
            o.heartbeat()
            self.assertEqual(o.heartbeat_count, before + 1)
        finally:
            snap.restore()


class TestOmegaImportClean(unittest.TestCase):
    def test_no_flask_db_or_socket_pulled(self):
        mod_name = "aeth3r_core.tick.adapters.omega"
        if mod_name in sys.modules:
            del sys.modules[mod_name]
        before = set(sys.modules.keys())
        importlib.import_module(mod_name)
        new = set(sys.modules.keys()) - before
        forbidden = ("flask_socketio", "socketio", "psycopg2")
        offenders = [m for m in new if any(s in m for s in forbidden)]
        self.assertEqual(offenders, [])


class TestOmegaAdapter(unittest.TestCase):
    def setUp(self):
        from aeth3r_core.tick.adapters.omega import (
            OmegaHeartbeatTickAdapter,
        )
        self.adapter = OmegaHeartbeatTickAdapter()
        self.snap = _OmegaSnapshot()

    def tearDown(self):
        self.snap.restore()

    def test_isinstance_ticksource(self):
        self.assertIsInstance(self.adapter, TickSource)

    def test_declarations(self):
        self.assertEqual(self.adapter.name, "omega_heartbeat")
        self.assertEqual(
            self.adapter.dimension, "omega_network_vitality"
        )
        self.assertFalse(self.adapter.deterministic)
        self.assertFalse(self.adapter.is_observer)

    def test_tick_returns_tickresult(self):
        res = self.adapter.tick(_make_ctx())
        self.assertIsInstance(res, TickResult)
        self.assertEqual(res.source, "omega_heartbeat")

    def test_traceability_preserved(self):
        ctx = _make_ctx()
        res = self.adapter.tick(ctx)
        self.assertEqual(res.tick_id, ctx.tick_id)
        self.assertEqual(res.correlation_id, ctx.correlation_id)

    def test_phase_uses_omega_phase_domain(self):
        valid = {None, "ORDER", "TRANSITION", "CHAOS"}
        res = self.adapter.tick(_make_ctx())
        self.assertIn(res.phase_before, valid)
        self.assertIn(res.phase_after, valid)

    def test_measurement_has_real_keys(self):
        res = self.adapter.tick(_make_ctx())
        # Del payload garantizado por heartbeat().
        for k in ("heartbeat", "gradient", "fund_balance",
                  "total_value_generated", "tick", "phase_progress",
                  "actions_emitted_count"):
            self.assertIn(k, res.measurement, f"falta {k}")
            self.assertIsInstance(res.measurement[k], float)
        # Del snapshot (siempre presentes).
        for k in ("heartbeat_count", "portfolio_size",
                  "value_gradients_count", "action_log_count"):
            self.assertIn(k, res.measurement)

    def test_state_delta_reflects_heartbeat_count(self):
        before = self.snap.omega.heartbeat_count
        res = self.adapter.tick(_make_ctx())
        self.assertEqual(
            res.state_delta.get("heartbeat_count_before"), before
        )
        self.assertEqual(
            res.state_delta.get("heartbeat_count_after"), before + 1
        )
        self.assertIn(
            "value_gradients_count_before", res.state_delta
        )
        self.assertIn(
            "value_gradients_count_after", res.state_delta
        )

    def test_side_effects_includes_heartbeat_count(self):
        res = self.adapter.tick(_make_ctx())
        self.assertIn(
            "mutated: omega.heartbeat_count", res.side_effects
        )
        self.assertIn(
            "appended: omega.value_gradients", res.side_effects
        )

    def test_dry_run_does_not_mutate(self):
        hb_before = self.snap.omega.heartbeat_count
        vg_before = list(self.snap.omega.value_gradients)
        al_before = list(self.snap.omega.action_log)
        sf_before = self.snap.omega.system_fund

        res = self.adapter.tick(_make_ctx(dry_run=True))

        self.assertEqual(self.snap.omega.heartbeat_count, hb_before)
        self.assertEqual(self.snap.omega.value_gradients, vg_before)
        self.assertEqual(self.snap.omega.action_log, al_before)
        self.assertEqual(self.snap.omega.system_fund, sf_before)
        self.assertIn("dry_run_not_supported_yet", res.warnings)
        self.assertEqual(res.side_effects, [])
        self.assertEqual(res.state_delta, {})
        # measurement parcial debe estar disponible (lectura segura).
        self.assertIn("heartbeat_count", res.measurement)

    def test_events_serialize_actions(self):
        # Forzar fase ORDER y tick == 30 para garantizar al menos
        # CRYSTALLIZE actions.
        from server.omega_vortex import OmegaPhase
        # Sintonizar chrono para que devuelva tick=30, phase=ORDER.
        # tick = (time.time() - start_time) % 367 == 30
        # → start_time = time.time() - 30
        import time as _time
        self.snap.omega.chrono.start_time = _time.time() - 30
        # Forzar todas las patentes a FILED para maximizar chance.
        for p in self.snap.omega.ip_portfolio.values():
            from server.omega_vortex import PatentStatus
            p.status = PatentStatus.FILED

        res = self.adapter.tick(_make_ctx())
        # Debe haber al menos un evento CRYSTALLIZE serializable.
        crystallize = [
            e for e in res.events if e.get("type") == "CRYSTALLIZE"
        ]
        self.assertGreater(len(crystallize), 0)
        import json
        for ev in res.events:
            json.dumps(ev)  # serializable

    def test_actions_emit_appends_to_action_log(self):
        """Cuando hay actions, side_effects debe incluir
        appended: omega.action_log."""
        from server.omega_vortex import PatentStatus
        import time as _time
        self.snap.omega.chrono.start_time = _time.time() - 30
        for p in self.snap.omega.ip_portfolio.values():
            p.status = PatentStatus.FILED
        res = self.adapter.tick(_make_ctx())
        self.assertIn(
            "appended: omega.action_log", res.side_effects
        )
        self.assertIn(
            "mutated: omega.ip_portfolio", res.side_effects,
            "CRYSTALLIZE muta base_value → portfolio_value_sum cambia"
        )
        self.assertIn(
            "mutated: omega.total_value_generated", res.side_effects
        )

    def test_current_phase_does_not_invoke_heartbeat(self):
        hb_before = self.snap.omega.heartbeat_count
        _ = self.adapter.current_phase()
        self.assertEqual(self.snap.omega.heartbeat_count, hb_before)


class TestOmegaForensicSaturation(unittest.TestCase):
    """Hardening del patrón generalizado C-4B: caps 500 / 200.
    El adapter usa id() del último elemento para detectar
    append+trim en saturación, no solo diff de count.
    """

    def setUp(self):
        from aeth3r_core.tick.adapters.omega import (
            OmegaHeartbeatTickAdapter,
        )
        self.adapter = OmegaHeartbeatTickAdapter()
        self.snap = _OmegaSnapshot()

    def tearDown(self):
        self.snap.restore()

    def test_transition_license_detected_without_base_value_change(self):
        """Cierra el falso negativo del code review C-4C:
        en TRANSITION, create_license() muta patent.status y
        license_revenue (vía add_revenue del market) + market.active_licenses,
        SIN tocar base_value. Las 3 evidencias del portfolio detectan
        el cambio donde portfolio_value_sum solo no podría."""
        from server.omega_vortex import PatentStatus
        import time as _time
        # Limpiar licencias previas para garantizar create_license.
        self.snap.omega.market.active_licenses = []
        # Forzar tick == 123 (123%40==3 y >122 → TRANSITION).
        # tick=43 estaría en ORDER. Margen: el wall clock avanza
        # 1-2ms entre asignación y llamada al adapter, pero 123 sigue
        # en TRANSITION hasta 244 y %40==3 mantiene el branch.
        self.snap.omega.chrono.start_time = _time.time() - 123
        # Forzar TODAS las patentes a GRANTED (condición create_license).
        for p in self.snap.omega.ip_portfolio.values():
            p.status = PatentStatus.GRANTED

        # Snapshot de base_values ANTES.
        bv_before = {
            pid: p.base_value
            for pid, p in self.snap.omega.ip_portfolio.items()
        }

        res = self.adapter.tick(_make_ctx())

        # Verificar que create_license SÍ se ejecutó.
        self.assertGreater(
            len(self.snap.omega.market.active_licenses), 0,
            "test setup: TRANSITION debió crear al menos una licencia"
        )
        # base_value NO debe haber cambiado (LICENSE no toca base_value).
        for pid, p in self.snap.omega.ip_portfolio.items():
            self.assertEqual(
                p.base_value, bv_before[pid],
                f"LICENSE no debe tocar base_value de {pid}"
            )

        # ip_portfolio detectado por OR de evidencias (status changed).
        self.assertIn(
            "mutated: omega.ip_portfolio", res.side_effects,
            "evidencia de status cambiado debe denunciar ip_portfolio"
        )
        # market.active_licenses declarado explícitamente.
        self.assertIn(
            "appended: omega.market.active_licenses", res.side_effects
        )
        self.assertIn(
            "mutated: omega.market.active_licenses", res.side_effects
        )
        # state_delta refleja la firma de status cambiada.
        self.assertTrue(
            res.state_delta.get("portfolio_status_changed", False)
        )
        self.assertIn(
            "active_licenses_count_after", res.state_delta
        )

    def test_value_gradients_saturated_uses_last_id(self):
        # Llenar value_gradients a 500 con dicts distintos.
        self.snap.omega.value_gradients = [
            {"tick": i, "phase": "ORDER", "gradient": 0.0,
             "timestamp": float(i)}
            for i in range(500)
        ]
        old_last_id = id(self.snap.omega.value_gradients[-1])
        res = self.adapter.tick(_make_ctx())
        # Tras tick: count sigue 500 pero last id cambió.
        self.assertEqual(len(self.snap.omega.value_gradients), 500)
        self.assertNotEqual(
            id(self.snap.omega.value_gradients[-1]), old_last_id
        )
        self.assertIn(
            "appended: omega.value_gradients", res.side_effects
        )
        self.assertIn(
            "mutated: omega.value_gradients", res.side_effects
        )


if __name__ == "__main__":
    unittest.main()
