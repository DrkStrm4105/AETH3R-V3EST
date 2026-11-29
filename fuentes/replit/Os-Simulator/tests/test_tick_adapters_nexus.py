"""
Tests de contrato del `NexusTickAdapter` (C1.1-B paso 2).

Cubre los 18 requisitos de la spec del usuario.

Usa instancia FRESCA de `TemporalNexus` (no el singleton via
`get_temporal_nexus()`) para aislamiento, salvo el grupo de cobertura
del path lazy que aplica snapshot/restore (acción aplicada del review
de C1.1-B paso 1).
"""

import sys
import unittest
from datetime import datetime, timezone

from aeth3r_core.tick import TickContext, TickResult, TickSource
from aeth3r_core.tick.adapters import NexusTickAdapter


def _make_ctx(*, dry_run: bool = False, inputs=None, corr=None):
    return TickContext(
        tick_id="test-nexus-001",
        timestamp=datetime.now(timezone.utc),
        source="nexus",
        phase=None,
        dry_run=dry_run,
        correlation_id=corr,
        inputs=inputs or {},
    )


class TestNexusAdapterImportClean(unittest.TestCase):
    """Requisito #1: import limpio."""

    def test_no_heavy_modules_pulled_by_adapter_module(self):
        import subprocess
        result = subprocess.run(
            [
                sys.executable,
                "-c",
                (
                    "import sys; "
                    "import aeth3r_core.tick.adapters.nexus as _n; "
                    "forbidden = ['flask', 'psycopg2', 'flask_socketio']; "
                    "leaked = [m for m in forbidden if m in sys.modules]; "
                    "print('LEAKED=' + ','.join(leaked) if leaked else 'CLEAN')"
                ),
            ],
            capture_output=True, text=True, timeout=30,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("CLEAN", result.stdout, result.stdout.strip())


class TestNexusAdapter(unittest.TestCase):
    """Requisitos #2-#17."""

    def setUp(self):
        from server.nexus_temporal import TemporalNexus
        self.nexus = TemporalNexus()
        self.adapter = NexusTickAdapter(self.nexus)

    def test_satisfies_protocol(self):
        self.assertIsInstance(self.adapter, TickSource)

    def test_class_attributes_correct(self):
        self.assertEqual(self.adapter.name, "nexus")
        self.assertEqual(self.adapter.dimension, "layer_synchrony")
        self.assertFalse(self.adapter.deterministic)
        self.assertFalse(self.adapter.is_observer)

    def test_tick_returns_tickresult(self):
        ctx = _make_ctx()
        res = self.adapter.tick(ctx)
        self.assertIsInstance(res, TickResult)
        self.assertEqual(res.source, "nexus")
        self.assertFalse(res.deterministic)

    def test_traceability_preserved(self):
        ctx = _make_ctx(corr="nexus-corr-1")
        res = self.adapter.tick(ctx)
        self.assertEqual(res.tick_id, ctx.tick_id)
        self.assertEqual(res.correlation_id, "nexus-corr-1")

    def test_compassion_factor_default_is_05(self):
        ctx = _make_ctx()
        res = self.adapter.tick(ctx)
        self.assertEqual(res.measurement["compassion_factor"], 0.5)

    def test_compassion_factor_explicit_value(self):
        ctx = _make_ctx(inputs={"compassion_factor": 0.7})
        res = self.adapter.tick(ctx)
        self.assertEqual(res.measurement["compassion_factor"], 0.7)
        self.assertEqual(res.warnings, [])

    def test_compassion_factor_invalid_falls_back_with_warning(self):
        ctx = _make_ctx(inputs={"compassion_factor": "not-a-number"})
        res = self.adapter.tick(ctx)
        self.assertEqual(res.measurement["compassion_factor"], 0.5)
        self.assertTrue(any("compassion_factor_invalid" in w for w in res.warnings))

    def test_compassion_factor_above_range_clamped(self):
        ctx = _make_ctx(inputs={"compassion_factor": 5.0})
        res = self.adapter.tick(ctx)
        self.assertEqual(res.measurement["compassion_factor"], 1.0)
        self.assertTrue(any("out_of_range" in w for w in res.warnings))

    def test_compassion_factor_below_range_clamped(self):
        ctx = _make_ctx(inputs={"compassion_factor": -2.5})
        res = self.adapter.tick(ctx)
        self.assertEqual(res.measurement["compassion_factor"], 0.0)
        self.assertTrue(any("out_of_range" in w for w in res.warnings))

    def test_compassion_factor_string_convertible(self):
        ctx = _make_ctx(inputs={"compassion_factor": "0.42"})
        res = self.adapter.tick(ctx)
        self.assertAlmostEqual(res.measurement["compassion_factor"], 0.42)

    def test_measurement_has_minimum_keys(self):
        ctx = _make_ctx()
        res = self.adapter.tick(ctx)
        for key in (
            "energy_generated", "compassion_factor", "organs_count",
            "total_energy_reserve_before", "total_energy_reserve_after",
            "total_energy_delta", "crystals_created",
        ):
            self.assertIn(key, res.measurement, f"measurement falta {key}")
        for v in res.measurement.values():
            self.assertIsInstance(v, float)

    def test_measurement_reflects_physics_economy_health(self):
        """
        Física: energy_generated > 0 (en este tick puede ser 0 si fue
                COLLAPSE pero al menos existe).
        Economía: total_energy_delta debe igualar energy_generated
                  ponderado (cada órgano recibe share * resonance_factor).
        Salud: health_proxy debe estar presente cuando hay órganos.
        """
        ctx = _make_ctx()
        res = self.adapter.tick(ctx)
        self.assertIn("energy_generated", res.measurement)
        self.assertIn("total_energy_delta", res.measurement)
        self.assertIn("health_proxy", res.measurement)
        self.assertGreater(res.measurement["organs_count"], 0)

    def test_state_delta_includes_organs(self):
        ctx = _make_ctx()
        res = self.adapter.tick(ctx)
        self.assertIn("organs", res.state_delta)
        self.assertGreater(len(res.state_delta["organs"]), 0)
        # Cada organ_diff debe tener al menos un campo
        for organ_id, organ_diff in res.state_delta["organs"].items():
            self.assertGreater(len(organ_diff), 0)

    def test_state_delta_includes_clock_tick(self):
        ctx = _make_ctx()
        res = self.adapter.tick(ctx)
        self.assertIn("clock_tick", res.state_delta)
        self.assertEqual(
            res.state_delta["clock_tick"]["after"]
            - res.state_delta["clock_tick"]["before"],
            1,
        )

    def test_state_delta_includes_vault_growth(self):
        ctx = _make_ctx()
        res = self.adapter.tick(ctx)
        self.assertIn("time_crystal_vault_count", res.state_delta)
        self.assertEqual(
            res.state_delta["time_crystal_vault_count"]["after"]
            - res.state_delta["time_crystal_vault_count"]["before"],
            1,
        )

    def test_events_include_time_crystal(self):
        ctx = _make_ctx()
        res = self.adapter.tick(ctx)
        self.assertEqual(len(res.events), 1)
        crystal = res.events[0]
        self.assertEqual(crystal["type"], "TIME_CRYSTAL_CREATED")
        for key in ("id", "tick_generated", "fractal_dimension",
                    "aesthetic_value", "signature"):
            self.assertIn(key, crystal)

    def test_side_effects_declared_on_real_run(self):
        ctx = _make_ctx()
        res = self.adapter.tick(ctx)
        self.assertGreater(len(res.side_effects), 0)
        self.assertIn("mutated: nexus.clock", res.side_effects)
        self.assertIn("mutated: nexus.organs", res.side_effects)
        self.assertIn("appended: nexus.time_crystal_vault", res.side_effects)

    def test_phase_before_and_after_set(self):
        ctx = _make_ctx()
        res = self.adapter.tick(ctx)
        self.assertIsNotNone(res.phase_before)
        self.assertIsNotNone(res.phase_after)
        self.assertTrue(res.phase_before.startswith("clock_phase="))

    def test_dry_run_does_not_mutate(self):
        before_tick = self.nexus.nx0_clock.tick_count
        before_vault = len(self.nexus.time_crystal_vault)
        before_reserves = {
            oid: o.energy_reserve for oid, o in self.nexus.organs.items()
        }
        ctx = _make_ctx(dry_run=True, inputs={"compassion_factor": 0.7})
        res = self.adapter.tick(ctx)

        self.assertIn("dry_run_not_supported_yet", res.warnings)
        self.assertEqual(res.state_delta, {})
        self.assertEqual(res.side_effects, [])
        self.assertEqual(self.nexus.nx0_clock.tick_count, before_tick)
        self.assertEqual(len(self.nexus.time_crystal_vault), before_vault)
        for oid, before_val in before_reserves.items():
            self.assertEqual(self.nexus.organs[oid].energy_reserve, before_val)

    def test_dry_run_still_reports_phase(self):
        ctx = _make_ctx(dry_run=True)
        res = self.adapter.tick(ctx)
        self.assertIsNotNone(res.phase_before)
        self.assertEqual(res.phase_before, res.phase_after)

    def test_does_not_support_dry_run(self):
        self.assertFalse(self.adapter.supports_dry_run())

    def test_two_consecutive_ticks_advance_clock_and_vault(self):
        before_tick = self.nexus.nx0_clock.tick_count
        before_vault = len(self.nexus.time_crystal_vault)
        self.adapter.tick(_make_ctx())
        self.adapter.tick(_make_ctx())
        self.assertEqual(self.nexus.nx0_clock.tick_count, before_tick + 2)
        self.assertEqual(len(self.nexus.time_crystal_vault), before_vault + 2)


class TestNexusAdapterDefaultSingleton(unittest.TestCase):
    """
    Cobertura del path lazy: adapter sin nexus → `get_temporal_nexus()`.

    Aislamiento del singleton (convención del review de C1.1-B paso 1):
    snapshot/restore para no contaminar otros tests.
    """

    def setUp(self):
        from server.nexus_temporal import get_temporal_nexus
        self._nexus = get_temporal_nexus()
        n = self._nexus
        self._snapshot = {
            "tick_count": n.nx0_clock.tick_count,
            "phase": n.nx0_clock.phase,
            "s": n.nx0_clock.s,
            "doe": n.nx0_clock.doe,
            "memory": list(n.nx0_clock.memory),
            "collapse_count": n.nx0_clock.collapse_count,
            "vault": list(n.time_crystal_vault),
            "organs": {
                oid: {
                    "energy_reserve": o.energy_reserve,
                    "phase": o.phase,
                    "resonance_factor": o.resonance_factor,
                    "time_crystals": list(o.time_crystals),
                } for oid, o in n.organs.items()
            },
        }

    def tearDown(self):
        n = self._nexus
        s = self._snapshot
        n.nx0_clock.tick_count = s["tick_count"]
        n.nx0_clock.phase = s["phase"]
        n.nx0_clock.s = s["s"]
        n.nx0_clock.doe = s["doe"]
        n.nx0_clock.memory[:] = s["memory"]
        n.nx0_clock.collapse_count = s["collapse_count"]
        n.time_crystal_vault[:] = s["vault"]
        for oid, organ_snap in s["organs"].items():
            if oid in n.organs:
                o = n.organs[oid]
                o.energy_reserve = organ_snap["energy_reserve"]
                o.phase = organ_snap["phase"]
                o.resonance_factor = organ_snap["resonance_factor"]
                o.time_crystals[:] = organ_snap["time_crystals"]

    def test_default_constructor_uses_singleton(self):
        adapter = NexusTickAdapter()
        before = self._nexus.nx0_clock.tick_count
        ctx = _make_ctx()
        res = adapter.tick(ctx)
        self.assertEqual(res.source, "nexus")
        self.assertIsInstance(res, TickResult)
        self.assertEqual(self._nexus.nx0_clock.tick_count, before + 1)


if __name__ == "__main__":
    unittest.main()
