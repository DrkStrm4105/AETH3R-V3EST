"""
Tests de contrato del `VortexTickAdapter` (C1.1-B paso 1).

Verifica los 14 requisitos de la spec del usuario:

1. Import limpio (sin Flask app, DB, sockets).
2. `isinstance(adapter, TickSource)`.
3. `adapter.name == "vortex"`.
4. `adapter.dimension == "agent_coordination"`.
5. `adapter.deterministic is False`.
6. `adapter.is_observer is False`.
7. `tick(ctx)` devuelve `TickResult`.
8. `tick_id` y `correlation_id` se preservan.
9. `phase_before` y `phase_after` existen (no None).
10. `measurement` contiene claves mínimas disponibles.
11. `side_effects` no vacío en ejecución real.
12. `dry_run=True` no muta y devuelve warning explícito.
13. `deterministic=False` en el resultado.
14. Suite verde (verificado fuera).

Usa instancia FRESCA de `VortexOrchestrator` (no el singleton `VORTEX`)
para aislamiento. El adapter soporta ambos vía constructor opcional.
"""

import sys
import unittest
from datetime import datetime, timezone

from aeth3r_core.tick import TickContext, TickResult, TickSource
from aeth3r_core.tick.adapters import VortexTickAdapter


def _make_ctx(*, dry_run: bool = False, corr=None):
    return TickContext(
        tick_id="test-vortex-001",
        timestamp=datetime.now(timezone.utc),
        source="vortex",
        phase=None,
        dry_run=dry_run,
        correlation_id=corr,
        inputs={},
    )


class TestVortexAdapterImportClean(unittest.TestCase):
    """Requisito #1: el módulo del adapter no arrastra Flask/DB/sockets."""

    def test_no_heavy_modules_pulled_by_adapter_module(self):
        import subprocess
        result = subprocess.run(
            [
                sys.executable,
                "-c",
                (
                    "import sys; "
                    "import aeth3r_core.tick.adapters.vortex as _v; "
                    "forbidden = ['flask', 'psycopg2', 'flask_socketio']; "
                    "leaked = [m for m in forbidden if m in sys.modules]; "
                    "print('LEAKED=' + ','.join(leaked) if leaked else 'CLEAN')"
                ),
            ],
            capture_output=True, text=True, timeout=30,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("CLEAN", result.stdout, result.stdout.strip())


class TestVortexAdapter(unittest.TestCase):
    """Requisitos #2-#13."""

    def setUp(self):
        from server.ssb_hermes_orchestrator import VortexOrchestrator
        self.orch = VortexOrchestrator()
        self.adapter = VortexTickAdapter(self.orch)

    def test_satisfies_protocol(self):
        self.assertIsInstance(self.adapter, TickSource)

    def test_class_attributes_correct(self):
        self.assertEqual(self.adapter.name, "vortex")
        self.assertEqual(self.adapter.dimension, "agent_coordination")
        self.assertFalse(self.adapter.deterministic)
        self.assertFalse(self.adapter.is_observer)

    def test_tick_returns_tickresult(self):
        ctx = _make_ctx()
        res = self.adapter.tick(ctx)
        self.assertIsInstance(res, TickResult)
        self.assertEqual(res.source, "vortex")
        self.assertFalse(res.deterministic)

    def test_traceability_preserved(self):
        ctx = _make_ctx(corr="vortex-corr-1")
        res = self.adapter.tick(ctx)
        self.assertEqual(res.tick_id, ctx.tick_id)
        self.assertEqual(res.correlation_id, "vortex-corr-1")

    def test_phase_before_and_after_are_strings(self):
        ctx = _make_ctx()
        res = self.adapter.tick(ctx)
        self.assertIsNotNone(res.phase_before)
        self.assertIsNotNone(res.phase_after)
        self.assertIn(res.phase_before, ("ORDEN", "TRANSICION", "CAOS"))
        self.assertIn(res.phase_after, ("ORDEN", "TRANSICION", "CAOS"))

    def test_measurement_has_minimum_keys(self):
        ctx = _make_ctx()
        res = self.adapter.tick(ctx)
        for key in ("tick", "total_ticks", "phase_progress",
                    "ssb_balance", "sovereignty_credits", "klein_factor",
                    "active_flows_count"):
            self.assertIn(key, res.measurement, f"measurement falta {key}")
        for v in res.measurement.values():
            self.assertIsInstance(v, float)

    def test_side_effects_declared_on_real_run(self):
        ctx = _make_ctx()
        res = self.adapter.tick(ctx)
        self.assertGreater(len(res.side_effects), 0)
        self.assertIn("mutated: vortex.current_tick", res.side_effects)

    def test_state_delta_contains_current_tick(self):
        ctx = _make_ctx()
        res = self.adapter.tick(ctx)
        self.assertIn("current_tick", res.state_delta)
        self.assertEqual(
            res.state_delta["current_tick"]["after"]
            - res.state_delta["current_tick"]["before"],
            1,
        )

    def test_first_tick_emits_orden_actions_as_events(self):
        """Tick 0 → tick 1 cae en fase ORDEN; debe emitir actions como events."""
        ctx = _make_ctx()
        res = self.adapter.tick(ctx)
        self.assertGreater(len(res.events), 0)
        for ev in res.events:
            self.assertIsInstance(ev, dict)
            self.assertIn("type", ev)

    def test_dry_run_does_not_mutate(self):
        before_tick = self.orch.current_tick
        before_flows = len(self.orch.value_flows)
        before_credits = len(self.orch.ssb.sovereignty_credits)

        ctx = _make_ctx(dry_run=True)
        res = self.adapter.tick(ctx)

        self.assertIn("dry_run_not_supported_yet", res.warnings)
        self.assertEqual(res.state_delta, {})
        self.assertEqual(res.side_effects, [])
        self.assertEqual(self.orch.current_tick, before_tick)
        self.assertEqual(len(self.orch.value_flows), before_flows)
        self.assertEqual(len(self.orch.ssb.sovereignty_credits), before_credits)

    def test_dry_run_still_reports_phase(self):
        """dry_run no muta pero sí debe poder leer phase actual."""
        ctx = _make_ctx(dry_run=True)
        res = self.adapter.tick(ctx)
        self.assertIsNotNone(res.phase_before)
        self.assertEqual(res.phase_before, res.phase_after)

    def test_does_not_support_dry_run(self):
        self.assertFalse(self.adapter.supports_dry_run())

    def test_current_phase_returns_string(self):
        phase = self.adapter.current_phase()
        self.assertIn(phase, ("ORDEN", "TRANSICION", "CAOS"))

    def test_two_consecutive_ticks_advance_counter(self):
        before = self.orch.current_tick
        r1 = self.adapter.tick(_make_ctx())
        r2 = self.adapter.tick(_make_ctx())
        self.assertEqual(self.orch.current_tick, before + 2)
        self.assertGreater(r2.duration_ms, 0.0)

    def test_wrap_around_at_total_ticks_boundary(self):
        """
        Regresión: `advance_tick` hace `(current_tick + 1) % total_ticks`.
        En el borde (total_ticks - 1), el siguiente debe ser 0, NO total_ticks.
        El adapter debe reflejar ese delta correctamente en state_delta.
        """
        self.orch.current_tick = self.orch.total_ticks - 1
        ctx = _make_ctx()
        res = self.adapter.tick(ctx)
        self.assertEqual(self.orch.current_tick, 0)
        self.assertEqual(res.state_delta["current_tick"]["before"],
                         self.orch.total_ticks - 1)
        self.assertEqual(res.state_delta["current_tick"]["after"], 0)


class TestVortexAdapterDefaultSingleton(unittest.TestCase):
    """
    Cobertura del path lazy: adapter sin orchestrator → singleton VORTEX.

    Aislamiento del singleton (acción del code review C1.1-B paso 1):
    snapshot/restore del estado mutable de VORTEX para no contaminar
    otros tests que dependan del orden de ejecución.
    """

    def setUp(self):
        from server.ssb_hermes_orchestrator import VORTEX
        self._vortex = VORTEX
        self._snapshot = {
            "current_tick": VORTEX.current_tick,
            "value_flows": list(VORTEX.value_flows),
            "dirac_sacrifices": list(VORTEX.dirac_sacrifices),
            "hermes_state": dict(VORTEX.hermes_state),
            "vault_balance": VORTEX.ssb.vault_balance,
            "sovereignty_credits": list(VORTEX.ssb.sovereignty_credits),
            "klein_factor": VORTEX.ssb.klein_factor,
        }

    def tearDown(self):
        v = self._vortex
        s = self._snapshot
        v.current_tick = s["current_tick"]
        v.value_flows[:] = s["value_flows"]
        v.dirac_sacrifices[:] = s["dirac_sacrifices"]
        v.hermes_state.clear()
        v.hermes_state.update(s["hermes_state"])
        v.ssb.vault_balance = s["vault_balance"]
        v.ssb.sovereignty_credits[:] = s["sovereignty_credits"]
        v.ssb.klein_factor = s["klein_factor"]

    def test_default_constructor_uses_singleton_vortex(self):
        adapter = VortexTickAdapter()
        before = self._vortex.current_tick
        ctx = _make_ctx()
        res = adapter.tick(ctx)
        self.assertEqual(res.source, "vortex")
        self.assertIsInstance(res, TickResult)
        self.assertEqual(self._vortex.current_tick,
                         (before + 1) % self._vortex.total_ticks)


if __name__ == "__main__":
    unittest.main()
