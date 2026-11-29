"""
Tests de contrato del `RelojTickAdapter` (C1.1-C paso 2).

Cubre los 16 requisitos del usuario incluyendo:

- Auditoría de path real documentada en docstrings y aserciones.
- `is_observer=False` coherente con que el método envuelto (`tick()`)
  muta.
- Si fuera observer (no lo es), aplicaría la helper observer
  invariant — incluido por simetría con C1.1-C-1.5.
- Snapshot/restore del singleton del kernel para el test que sí
  toca `get_unified_kernel().reloj`.
"""

import sys
import unittest
from datetime import datetime, timezone

from aeth3r_core.tick import TickContext, TickResult, TickSource
from aeth3r_core.tick.adapters import RelojTickAdapter

from tests.test_observer_invariant import _assert_observer_invariant


def _make_ctx(*, dry_run: bool = False, corr=None):
    return TickContext(
        tick_id="test-reloj-001",
        timestamp=datetime.now(timezone.utc),
        source="reloj",
        phase=None,
        dry_run=dry_run,
        correlation_id=corr,
        inputs={},
    )


def _fresh_reloj():
    """Instancia local de RelojIndefinido (no toca singleton del kernel)."""
    from aeth3r_core.aether_kernel_unified import RelojIndefinido
    return RelojIndefinido()


class TestRelojAuditDocumentation(unittest.TestCase):
    """
    Auditoría declarada del módulo real envuelto. Si alguno de estos
    asserts falla, la auditoría documentada en C1.1-C-2 está obsoleta.
    """

    def test_endpoint_invokes_kernel_reloj_tick(self):
        """`POST /api/reloj/tick` invoca `get_unified_kernel().reloj.tick()`."""
        from aeth3r_core.aether_kernel_unified import (
            RelojIndefinido, get_unified_kernel,
        )
        kernel = get_unified_kernel()
        self.assertTrue(hasattr(kernel, "reloj"),
                        "kernel.reloj debe existir según auditoría C1.1-C-2")
        self.assertIsInstance(kernel.reloj, RelojIndefinido)

    def test_reloj_tick_method_is_mutator(self):
        """`tick()` muta tick_count + doe + boundary."""
        r = _fresh_reloj()
        self.assertEqual(r.tick_count, 0)
        r.tick()
        self.assertEqual(r.tick_count, 1)

    def test_reloj_get_state_is_read_only(self):
        """`get_state()` NO muta — confirma que existe lectura pura."""
        r = _fresh_reloj()
        r.tick()
        before = (r.tick_count, r.doe, r.boundary, len(r.memory))
        for _ in range(3):
            r.get_state()
        after = (r.tick_count, r.doe, r.boundary, len(r.memory))
        self.assertEqual(before, after)


class TestRelojAdapterImportClean(unittest.TestCase):
    def test_no_heavy_modules_pulled_by_adapter_module(self):
        import subprocess
        result = subprocess.run(
            [
                sys.executable,
                "-c",
                (
                    "import sys; "
                    "import aeth3r_core.tick.adapters.reloj as _r; "
                    "forbidden = ['flask', 'psycopg2', 'flask_socketio']; "
                    "leaked = [m for m in forbidden if m in sys.modules]; "
                    "print('LEAKED=' + ','.join(leaked) if leaked else 'CLEAN')"
                ),
            ],
            capture_output=True, text=True, timeout=30,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("CLEAN", result.stdout, result.stdout.strip())


class TestRelojAdapter(unittest.TestCase):

    def setUp(self):
        self.reloj = _fresh_reloj()
        self.adapter = RelojTickAdapter(self.reloj)

    def test_satisfies_protocol(self):
        self.assertIsInstance(self.adapter, TickSource)

    def test_name_is_reloj(self):
        self.assertEqual(self.adapter.name, "reloj")

    def test_dimension_is_kernel_time_projection(self):
        self.assertEqual(self.adapter.dimension, "kernel_time_projection")

    def test_deterministic_is_false(self):
        self.assertFalse(self.adapter.deterministic)

    def test_is_observer_is_false_coherent_with_audit(self):
        """Coherente con auditoría: tick() muta → is_observer=False."""
        self.assertFalse(self.adapter.is_observer)

    def test_tick_returns_tickresult(self):
        res = self.adapter.tick(_make_ctx())
        self.assertIsInstance(res, TickResult)
        self.assertEqual(res.source, "reloj")
        self.assertFalse(res.deterministic)

    def test_traceability_preserved(self):
        ctx = _make_ctx(corr="reloj-corr-1")
        res = self.adapter.tick(ctx)
        self.assertEqual(res.tick_id, ctx.tick_id)
        self.assertEqual(res.correlation_id, "reloj-corr-1")

    def test_measurement_contains_real_keys_only(self):
        res = self.adapter.tick(_make_ctx())
        for key in ("tick_count", "doe", "boundary",
                    "memory_length", "direction"):
            self.assertIn(key, res.measurement)
        for v in res.measurement.values():
            self.assertIsInstance(v, float)

    def test_measurement_includes_feigenbaum_ratio_from_get_state(self):
        res = self.adapter.tick(_make_ctx())
        self.assertIn("feigenbaum_ratio", res.measurement)

    def test_state_delta_reflects_mutation(self):
        res = self.adapter.tick(_make_ctx())
        self.assertIn("tick_count", res.state_delta)
        d = res.state_delta["tick_count"]
        self.assertEqual(d["after"] - d["before"], 1)

    def test_state_delta_tracks_boundary_decay(self):
        res = self.adapter.tick(_make_ctx())
        self.assertIn("boundary", res.state_delta)
        self.assertLess(
            res.state_delta["boundary"]["after"],
            res.state_delta["boundary"]["before"],
        )

    def test_side_effects_coherent_with_real_mutation(self):
        res = self.adapter.tick(_make_ctx())
        self.assertGreater(len(res.side_effects), 0)
        self.assertIn("mutated: reloj.tick_count", res.side_effects)
        self.assertIn("mutated: reloj.last_collapse", res.side_effects)
        self.assertIn("mutated: reloj.doe", res.side_effects)
        self.assertIn("mutated: reloj.boundary", res.side_effects)

    def test_side_effects_uses_canonical_verbs(self):
        canonical = {
            "mutated", "appended", "triggered", "emitted",
            "persisted", "read", "redistributed", "invoked",
        }
        res = self.adapter.tick(_make_ctx())
        for entry in res.side_effects:
            verb = entry.split(":", 1)[0].strip()
            self.assertIn(verb, canonical, f"verbo no canónico: {entry}")

    def test_event_phase_report_emitted(self):
        res = self.adapter.tick(_make_ctx())
        phase_reports = [e for e in res.events if e.get("type") == "PHASE_REPORT"]
        self.assertEqual(len(phase_reports), 1)
        ev = phase_reports[0]
        self.assertEqual(ev["source"], "reloj")
        self.assertIn(ev["event"], ("NORMAL", "BIFURCACIÓN", "RENACIMIENTO"))

    def test_renacimiento_triggers_rewrite_side_effect(self):
        """Forzar boundary < epsilon → RENACIMIENTO → triggered: reloj.rewrite."""
        from decimal import Decimal
        self.reloj.boundary = Decimal("0.0001")
        res = self.adapter.tick(_make_ctx())
        events = [e for e in res.events if e.get("type") == "PHASE_REPORT"]
        self.assertEqual(events[0]["event"], "RENACIMIENTO")
        self.assertIn("triggered: reloj.rewrite", res.side_effects)

    def test_phase_before_after_are_none(self):
        """Reloj no tiene fase enum persistente entre ticks."""
        res = self.adapter.tick(_make_ctx())
        self.assertIsNone(res.phase_before)
        self.assertIsNone(res.phase_after)

    def test_dry_run_does_not_mutate(self):
        before = (
            self.reloj.tick_count,
            self.reloj.doe,
            self.reloj.boundary,
            len(self.reloj.memory),
        )
        res = self.adapter.tick(_make_ctx(dry_run=True))
        after = (
            self.reloj.tick_count,
            self.reloj.doe,
            self.reloj.boundary,
            len(self.reloj.memory),
        )
        self.assertEqual(before, after)
        self.assertIn("dry_run_not_supported_yet", res.warnings)
        self.assertEqual(res.state_delta, {})
        self.assertEqual(res.side_effects, [])

    def test_dry_run_can_report_measurement(self):
        """get_state() es read-only → dry_run puede reportar telemetría."""
        self.reloj.tick()
        res = self.adapter.tick(_make_ctx(dry_run=True))
        self.assertIn("tick_count", res.measurement)

    def test_does_not_support_dry_run(self):
        self.assertFalse(self.adapter.supports_dry_run())

    def test_observer_invariant_helper_does_not_block_mutator(self):
        """is_observer=False → helper no aplica restricción."""
        res = _assert_observer_invariant(self, self.adapter, _make_ctx())
        self.assertNotEqual(res.state_delta, {})
        self.assertGreater(len(res.side_effects), 0)

    def test_does_not_falsely_declare_observer(self):
        """
        Regresión: el adapter NO debe declararse observer mientras
        envuelva tick() mutador.
        """
        self.assertFalse(self.adapter.is_observer,
                         "RelojTickAdapter envuelve tick() mutador; "
                         "is_observer debe ser False.")

    def test_consecutive_ticks_advance_counter(self):
        before_tc = self.reloj.tick_count
        self.adapter.tick(_make_ctx())
        self.adapter.tick(_make_ctx())
        self.adapter.tick(_make_ctx())
        self.assertEqual(self.reloj.tick_count, before_tc + 3)


class TestRelojAdapterDefaultSingleton(unittest.TestCase):
    """Cobertura del path lazy: adapter sin reloj → resuelve kernel.reloj."""

    def setUp(self):
        from aeth3r_core.aether_kernel_unified import get_unified_kernel
        kernel = get_unified_kernel()
        self.assertTrue(hasattr(kernel, "reloj"))
        self._reloj = kernel.reloj
        r = self._reloj
        self._snapshot = {
            "tick_count": r.tick_count,
            "doe": r.doe,
            "boundary": r.boundary,
            "memory": list(r.memory),
            "last_collapse": r.last_collapse,
        }

    def tearDown(self):
        r = self._reloj
        s = self._snapshot
        r.tick_count = s["tick_count"]
        r.doe = s["doe"]
        r.boundary = s["boundary"]
        r.memory = list(s["memory"])
        r.last_collapse = s["last_collapse"]

    def test_default_constructor_resolves_kernel_reloj(self):
        adapter = RelojTickAdapter()
        before = self._reloj.tick_count
        res = adapter.tick(_make_ctx())
        self.assertEqual(res.source, "reloj")
        self.assertEqual(self._reloj.tick_count, before + 1)


if __name__ == "__main__":
    unittest.main()
