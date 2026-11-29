"""
Tests de contrato del `KronosTickAdapter` (C1.1-C paso 1).

Cubre los 16 requisitos del usuario, incluyendo el test crítico:
Kronos legacy parece lectura por ser GET pero muta — el adapter
debe declararlo mutator (`is_observer=False`).

Aislamiento del singleton vía snapshot/restore en setUp/tearDown
(convención del subgrupo B).
"""

import sys
import unittest
from datetime import datetime, timezone

from aeth3r_core.tick import TickContext, TickResult, TickSource
from aeth3r_core.tick.adapters import KronosTickAdapter


def _make_ctx(*, dry_run: bool = False, corr=None):
    return TickContext(
        tick_id="test-kronos-001",
        timestamp=datetime.now(timezone.utc),
        source="kronos",
        phase=None,
        dry_run=dry_run,
        correlation_id=corr,
        inputs={},
    )


class TestKronosAdapterImportClean(unittest.TestCase):
    def test_no_heavy_modules_pulled_by_adapter_module(self):
        import subprocess
        result = subprocess.run(
            [
                sys.executable,
                "-c",
                (
                    "import sys; "
                    "import aeth3r_core.tick.adapters.kronos as _k; "
                    "forbidden = ['flask', 'psycopg2', 'flask_socketio']; "
                    "leaked = [m for m in forbidden if m in sys.modules]; "
                    "print('LEAKED=' + ','.join(leaked) if leaked else 'CLEAN')"
                ),
            ],
            capture_output=True, text=True, timeout=30,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("CLEAN", result.stdout, result.stdout.strip())


class TestKronosAdapter(unittest.TestCase):

    def setUp(self):
        from aeth3r_core.L4_swarm.kronosync import get_kronos
        self._kronos = get_kronos()
        k = self._kronos
        self._snapshot = {
            "tick_count": k.tick_count,
            "phi_pulse": k.phi_pulse,
            "phase": k.phase,
            "last_tick": k.last_tick,
            "statistics": dict(k.statistics),
        }
        self.adapter = KronosTickAdapter(k)

    def tearDown(self):
        k = self._kronos
        s = self._snapshot
        k.tick_count = s["tick_count"]
        k.phi_pulse = s["phi_pulse"]
        k.phase = s["phase"]
        k.last_tick = s["last_tick"]
        k.statistics.clear()
        k.statistics.update(s["statistics"])

    def test_satisfies_protocol(self):
        self.assertIsInstance(self.adapter, TickSource)

    def test_name_is_kronos(self):
        self.assertEqual(self.adapter.name, "kronos")

    def test_dimension_is_formal_time_phase(self):
        self.assertEqual(self.adapter.dimension, "formal_time_phase")

    def test_deterministic_is_false(self):
        self.assertFalse(self.adapter.deterministic)

    def test_is_observer_is_false(self):
        """
        Crítico: aunque el endpoint legacy sea GET, Kronos muta.
        El adapter NO debe mentir.
        """
        self.assertFalse(self.adapter.is_observer)

    def test_tick_returns_tickresult(self):
        ctx = _make_ctx()
        res = self.adapter.tick(ctx)
        self.assertIsInstance(res, TickResult)
        self.assertEqual(res.source, "kronos")
        self.assertFalse(res.deterministic)

    def test_traceability_preserved(self):
        ctx = _make_ctx(corr="kronos-corr-1")
        res = self.adapter.tick(ctx)
        self.assertEqual(res.tick_id, ctx.tick_id)
        self.assertEqual(res.correlation_id, "kronos-corr-1")

    def test_measurement_has_minimum_keys(self):
        ctx = _make_ctx()
        res = self.adapter.tick(ctx)
        for key in (
            "tick_count", "sync_factor", "phi_pulse",
            "cycle_position", "time_dilation", "optimal_for_exchange",
        ):
            self.assertIn(key, res.measurement, f"falta {key}")
        for v in res.measurement.values():
            self.assertIsInstance(v, float)

    def test_measurement_values_in_expected_ranges(self):
        ctx = _make_ctx()
        res = self.adapter.tick(ctx)
        m = res.measurement
        self.assertGreater(m["tick_count"], 0)
        self.assertGreaterEqual(m["sync_factor"], 0.0)
        self.assertLessEqual(m["sync_factor"], 1.0)
        self.assertGreaterEqual(m["phi_pulse"], 0.0)
        self.assertLessEqual(m["phi_pulse"], 1.0)
        self.assertGreaterEqual(m["cycle_position"], 0.0)
        self.assertLess(m["cycle_position"], 26.0)
        self.assertIn(m["optimal_for_exchange"], (0.0, 1.0))

    def test_state_delta_reflects_tick_mutation(self):
        ctx = _make_ctx()
        res = self.adapter.tick(ctx)
        self.assertIn("tick_count", res.state_delta)
        d = res.state_delta["tick_count"]
        self.assertEqual(d["after"] - d["before"], 1)

    def test_state_delta_includes_status_after_for_derived_fields(self):
        ctx = _make_ctx()
        res = self.adapter.tick(ctx)
        self.assertIn("status_after", res.state_delta)
        for key in ("sync_factor", "quality", "cycle_position",
                    "time_dilation", "optimal_for_exchange"):
            self.assertIn(key, res.state_delta["status_after"])

    def test_side_effects_not_empty_on_real_run(self):
        ctx = _make_ctx()
        res = self.adapter.tick(ctx)
        self.assertGreater(len(res.side_effects), 0)

    def test_side_effects_declare_canonical_mutations(self):
        ctx = _make_ctx()
        res = self.adapter.tick(ctx)
        self.assertIn("mutated: kronos.tick_count", res.side_effects)
        self.assertIn("mutated: kronos.phi_pulse", res.side_effects)
        self.assertIn("mutated: kronos.statistics", res.side_effects)

    def test_legacy_get_appears_read_but_adapter_declares_mutator(self):
        """
        Kronos legacy: `GET /api/kronos/tick` parece lectura.
        Realidad: `KronoSync.get_state()` llama `tick()` y muta.
        El adapter debe (a) declararse `is_observer=False` y
        (b) producir mutaciones reales tras un tick.
        """
        self.assertFalse(self.adapter.is_observer)

        before_tc = self._kronos.tick_count
        before_total = self._kronos.statistics["total_ticks"]

        res = self.adapter.tick(_make_ctx())

        self.assertEqual(self._kronos.tick_count, before_tc + 1)
        self.assertEqual(self._kronos.statistics["total_ticks"], before_total + 1)
        self.assertGreater(len(res.side_effects), 0)

    def test_dry_run_does_not_mutate(self):
        before_tc = self._kronos.tick_count
        before_total = self._kronos.statistics["total_ticks"]
        before_phi = self._kronos.phi_pulse

        ctx = _make_ctx(dry_run=True)
        res = self.adapter.tick(ctx)

        self.assertIn("dry_run_not_supported_yet", res.warnings)
        self.assertEqual(res.state_delta, {})
        self.assertEqual(res.side_effects, [])
        self.assertEqual(self._kronos.tick_count, before_tc)
        self.assertEqual(self._kronos.statistics["total_ticks"], before_total)
        self.assertEqual(self._kronos.phi_pulse, before_phi)

    def test_dry_run_can_report_phase(self):
        ctx = _make_ctx(dry_run=True)
        res = self.adapter.tick(ctx)
        self.assertEqual(res.phase_before, res.phase_after)

    def test_does_not_support_dry_run(self):
        self.assertFalse(self.adapter.supports_dry_run())

    def test_phase_before_after_same_domain(self):
        ctx = _make_ctx()
        res = self.adapter.tick(ctx)
        valid_phases = {"INFRASONIDO", "ESTABILIDAD", "CLARIDAD", "PORTAL"}
        if res.phase_before is not None:
            self.assertIn(res.phase_before, valid_phases)
        if res.phase_after is not None:
            self.assertIn(res.phase_after, valid_phases)

    def test_phase_report_event_emitted(self):
        ctx = _make_ctx()
        res = self.adapter.tick(ctx)
        phase_events = [e for e in res.events if e.get("type") == "PHASE_REPORT"]
        self.assertEqual(len(phase_events), 1)
        ev = phase_events[0]
        self.assertEqual(ev["source"], "kronos")
        self.assertIn("phase_before", ev)
        self.assertIn("phase_after", ev)


class TestKronosAdapterDefaultSingleton(unittest.TestCase):
    """Cobertura del path lazy: adapter sin kronos → resuelve singleton."""

    def setUp(self):
        from aeth3r_core.L4_swarm.kronosync import get_kronos
        self._kronos = get_kronos()
        k = self._kronos
        self._snapshot = {
            "tick_count": k.tick_count,
            "phi_pulse": k.phi_pulse,
            "phase": k.phase,
            "last_tick": k.last_tick,
            "statistics": dict(k.statistics),
        }

    def tearDown(self):
        k = self._kronos
        s = self._snapshot
        k.tick_count = s["tick_count"]
        k.phi_pulse = s["phi_pulse"]
        k.phase = s["phase"]
        k.last_tick = s["last_tick"]
        k.statistics.clear()
        k.statistics.update(s["statistics"])

    def test_default_constructor_uses_singleton(self):
        adapter = KronosTickAdapter()
        before = self._kronos.tick_count
        res = adapter.tick(_make_ctx())
        self.assertEqual(res.source, "kronos")
        self.assertEqual(self._kronos.tick_count, before + 1)


if __name__ == "__main__":
    unittest.main()
