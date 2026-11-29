"""
Tests de contrato del `HeartbeatTickAdapter` (C1.1-B paso 3).

Cubre los 18 requisitos del usuario.

Aislamiento del singleton `MASTER` (convención del review de C1.1-B
pasos 1 y 2): snapshot/restore en setUp/tearDown.
"""

import sys
import unittest
from datetime import datetime, timezone

from aeth3r_core.tick import TickContext, TickResult, TickSource
from aeth3r_core.tick.adapters import HeartbeatTickAdapter


def _make_ctx(*, dry_run: bool = False, inputs=None, corr=None):
    return TickContext(
        tick_id="test-heartbeat-001",
        timestamp=datetime.now(timezone.utc),
        source="heartbeat",
        phase=None,
        dry_run=dry_run,
        correlation_id=corr,
        inputs=inputs or {},
    )


class TestHeartbeatAdapterImportClean(unittest.TestCase):
    """Requisito #1: import limpio."""

    def test_no_heavy_modules_pulled_by_adapter_module(self):
        import subprocess
        result = subprocess.run(
            [
                sys.executable,
                "-c",
                (
                    "import sys; "
                    "import aeth3r_core.tick.adapters.heartbeat as _h; "
                    "forbidden = ['flask', 'psycopg2', 'flask_socketio']; "
                    "leaked = [m for m in forbidden if m in sys.modules]; "
                    "print('LEAKED=' + ','.join(leaked) if leaked else 'CLEAN')"
                ),
            ],
            capture_output=True, text=True, timeout=30,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("CLEAN", result.stdout, result.stdout.strip())


class TestHeartbeatAdapter(unittest.TestCase):
    """Requisitos #2-#17."""

    def setUp(self):
        # Snapshot del singleton MASTER (mantiene aislamiento entre tests
        # y respecto al resto de la suite).
        from server.master_integration import MASTER
        self._master = MASTER
        self._snapshot = {
            "heartbeat_count": MASTER.heartbeat_count,
            "total_value_generated": MASTER.total_value_generated,
            "total_energy_consumed": MASTER.total_energy_consumed,
            "active_flows": list(MASTER.active_flows),
            "flow_history": list(MASTER.flow_history),
            "organ_health": dict(MASTER.organ_health),
        }
        self.adapter = HeartbeatTickAdapter(MASTER)

    def tearDown(self):
        m = self._master
        s = self._snapshot
        m.heartbeat_count = s["heartbeat_count"]
        m.total_value_generated = s["total_value_generated"]
        m.total_energy_consumed = s["total_energy_consumed"]
        m.active_flows[:] = s["active_flows"]
        m.flow_history[:] = s["flow_history"]
        m.organ_health.clear()
        m.organ_health.update(s["organ_health"])

    def test_satisfies_protocol(self):
        self.assertIsInstance(self.adapter, TickSource)

    def test_class_attributes_correct(self):
        self.assertEqual(self.adapter.name, "heartbeat")
        self.assertEqual(self.adapter.dimension, "system_vitality")
        self.assertFalse(self.adapter.deterministic)
        self.assertFalse(self.adapter.is_observer)

    def test_meta_tick_attribute_true(self):
        self.assertTrue(getattr(self.adapter, "meta_tick", False))

    def test_tick_returns_tickresult(self):
        ctx = _make_ctx()
        res = self.adapter.tick(ctx)
        self.assertIsInstance(res, TickResult)
        self.assertEqual(res.source, "heartbeat")
        self.assertFalse(res.deterministic)

    def test_traceability_preserved(self):
        ctx = _make_ctx(corr="hb-corr-1")
        res = self.adapter.tick(ctx)
        self.assertEqual(res.tick_id, ctx.tick_id)
        self.assertEqual(res.correlation_id, "hb-corr-1")

    def test_measurement_has_minimum_keys(self):
        ctx = _make_ctx()
        res = self.adapter.tick(ctx)
        for key in (
            "heartbeat_count", "total_energy_consumed", "total_value_generated",
            "energy_consumed_delta", "value_generated_delta",
            "organs_count", "healthy_organs_count",
            "anomalies_found_count", "active_flows_count",
        ):
            self.assertIn(key, res.measurement, f"falta {key}")
        for v in res.measurement.values():
            self.assertIsInstance(v, float)

    def test_measurement_reflects_physics_economy_health(self):
        """
        Física (vitalidad): heartbeat_count > 0 tras 1 tick.
        Economía: total_value_generated y energy_consumed >= 0.
        Salud: healthy_organs_count entre 0 y organs_count.
        """
        ctx = _make_ctx()
        res = self.adapter.tick(ctx)
        m = res.measurement
        self.assertGreater(m["heartbeat_count"], 0)
        self.assertGreaterEqual(m["total_value_generated"], 0.0)
        self.assertGreaterEqual(m["total_energy_consumed"], 0.0)
        self.assertGreater(m["organs_count"], 0)
        self.assertGreaterEqual(m["healthy_organs_count"], 0)
        self.assertLessEqual(m["healthy_organs_count"], m["organs_count"])

    def test_state_delta_includes_heartbeat_count(self):
        ctx = _make_ctx()
        res = self.adapter.tick(ctx)
        self.assertIn("heartbeat_count", res.state_delta)
        d = res.state_delta["heartbeat_count"]
        self.assertEqual(d["after"] - d["before"], 1)

    def test_state_delta_exposes_organ_health_or_status_after(self):
        """O bien hay diff (organ_health) o bien status_after explícito."""
        ctx = _make_ctx()
        res = self.adapter.tick(ctx)
        has_diff = "organ_health" in res.state_delta
        has_status = "organ_health_status_after" in res.state_delta
        self.assertTrue(has_diff or has_status)

    def test_state_delta_includes_flow_history_growth(self):
        ctx = _make_ctx()
        res = self.adapter.tick(ctx)
        self.assertIn("flow_history_count", res.state_delta)
        d = res.state_delta["flow_history_count"]
        self.assertGreater(d["after"], d["before"])

    def test_side_effects_not_empty_on_real_run(self):
        ctx = _make_ctx()
        res = self.adapter.tick(ctx)
        self.assertGreater(len(res.side_effects), 0)

    def test_side_effects_include_subpulses_invocation(self):
        ctx = _make_ctx()
        res = self.adapter.tick(ctx)
        self.assertIn("invoked: heartbeat.sub_pulses", res.side_effects)

    def test_side_effects_include_canonical_mutations(self):
        ctx = _make_ctx()
        res = self.adapter.tick(ctx)
        self.assertIn("mutated: heartbeat.heartbeat_count", res.side_effects)
        self.assertIn("appended: heartbeat.flow_history", res.side_effects)

    def test_dry_run_does_not_mutate(self):
        before_hb = self._master.heartbeat_count
        before_history_len = len(self._master.flow_history)
        before_energy = self._master.total_energy_consumed

        ctx = _make_ctx(dry_run=True)
        res = self.adapter.tick(ctx)

        self.assertIn("dry_run_not_supported_yet", res.warnings)
        self.assertEqual(res.state_delta, {})
        self.assertEqual(res.side_effects, [])
        self.assertEqual(self._master.heartbeat_count, before_hb)
        self.assertEqual(len(self._master.flow_history), before_history_len)
        self.assertEqual(self._master.total_energy_consumed, before_energy)

    def test_dry_run_can_report_phase(self):
        ctx = _make_ctx(dry_run=True)
        res = self.adapter.tick(ctx)
        self.assertEqual(res.phase_before, res.phase_after)

    def test_does_not_support_dry_run(self):
        self.assertFalse(self.adapter.supports_dry_run())

    def test_two_consecutive_ticks_advance_counter(self):
        before = self._master.heartbeat_count
        self.adapter.tick(_make_ctx())
        self.adapter.tick(_make_ctx())
        self.assertEqual(self._master.heartbeat_count, before + 2)

    def test_events_are_serializable_dicts(self):
        import json
        ctx = _make_ctx()
        res = self.adapter.tick(ctx)
        for ev in res.events:
            self.assertIsInstance(ev, dict)
            self.assertIn("type", ev)
            json.dumps(ev, default=str)

    def test_phase_before_after_same_domain(self):
        """
        Aplicado tras code review: phase_before y phase_after deben estar
        en el mismo dominio para que la transición sea auditable.
        Ambos como proxy nexus (`clock_phase=...`). La fase enum
        (`ORDEN/TRANSICION/CAOS`) viaja como evento explícito.
        """
        ctx = _make_ctx()
        res = self.adapter.tick(ctx)
        if res.phase_before is not None:
            self.assertTrue(res.phase_before.startswith("clock_phase="))
        if res.phase_after is not None:
            self.assertTrue(res.phase_after.startswith("clock_phase="))
        phase_events = [e for e in res.events if e.get("type") == "PHASE_REPORT"]
        self.assertEqual(len(phase_events), 1)
        self.assertIn(phase_events[0]["phase_enum"],
                      {"ORDEN", "TRANSICION", "CAOS"})


class TestHeartbeatAdapterDefaultSingleton(unittest.TestCase):
    """Cobertura del path lazy: adapter sin master → resuelve `MASTER`."""

    def setUp(self):
        from server.master_integration import MASTER
        self._master = MASTER
        self._snapshot = {
            "heartbeat_count": MASTER.heartbeat_count,
            "total_value_generated": MASTER.total_value_generated,
            "total_energy_consumed": MASTER.total_energy_consumed,
            "active_flows": list(MASTER.active_flows),
            "flow_history": list(MASTER.flow_history),
            "organ_health": dict(MASTER.organ_health),
        }

    def tearDown(self):
        m = self._master
        s = self._snapshot
        m.heartbeat_count = s["heartbeat_count"]
        m.total_value_generated = s["total_value_generated"]
        m.total_energy_consumed = s["total_energy_consumed"]
        m.active_flows[:] = s["active_flows"]
        m.flow_history[:] = s["flow_history"]
        m.organ_health.clear()
        m.organ_health.update(s["organ_health"])

    def test_default_constructor_uses_singleton(self):
        adapter = HeartbeatTickAdapter()
        before = self._master.heartbeat_count
        ctx = _make_ctx()
        res = adapter.tick(ctx)
        self.assertEqual(res.source, "heartbeat")
        self.assertEqual(self._master.heartbeat_count, before + 1)


if __name__ == "__main__":
    unittest.main()
