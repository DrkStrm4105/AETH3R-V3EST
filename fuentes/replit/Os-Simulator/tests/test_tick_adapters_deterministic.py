"""
Tests de contrato de los adapters deterministas (C1.1-A).

Cubre `WalletTickAdapter` y `CrystalTickAdapter`.

Verifica los 12 requisitos del bloque "Tests obligatorios" de la spec
de C1.1-A:

1. Imports limpios (sin Flask/DB/socket).
2. Ambos pasan `isinstance(adapter, TickSource)`.
3. `WalletTickAdapter.tick(ctx)` devuelve `TickResult`.
4. `CrystalTickAdapter.tick(ctx)` devuelve `TickResult`.
5. `tick_id` y `correlation_id` se preservan.
6. `deterministic=True` en source y por invocación.
7. `dimension` correcta.
8. `measurement` contiene claves mínimas.
9. `side_effects` no vacío en invocación real (no dry-run).
10. `dry_run=True` NO finge éxito: warning explícito sin mutar.
11. `CrystalTickAdapter` respeta `ticks` default y rango [1, 100].
12. Suite global verde (no medido aquí; se valida fuera).
"""

import sys
import unittest
from datetime import datetime, timezone

from aeth3r_core.tick import TickContext, TickResult, TickSource
from aeth3r_core.tick.adapters import CrystalTickAdapter, WalletTickAdapter


def _make_ctx(source: str, *, dry_run: bool = False, inputs=None, corr=None):
    return TickContext(
        tick_id=f"test-{source}-001",
        timestamp=datetime.now(timezone.utc),
        source=source,
        phase=None,
        dry_run=dry_run,
        correlation_id=corr,
        inputs=inputs or {},
    )


class TestAdaptersImportClean(unittest.TestCase):
    """Requisito #1: imports limpios."""

    def test_no_heavy_modules_pulled(self):
        import subprocess
        result = subprocess.run(
            [
                sys.executable,
                "-c",
                (
                    "import sys; "
                    "from aeth3r_core.tick.adapters import "
                    "WalletTickAdapter, CrystalTickAdapter; "
                    "forbidden = ['flask', 'psycopg2', 'flask_socketio']; "
                    "leaked = [m for m in forbidden if m in sys.modules]; "
                    "print('LEAKED=' + ','.join(leaked) if leaked else 'CLEAN')"
                ),
            ],
            capture_output=True, text=True, timeout=30,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("CLEAN", result.stdout, result.stdout.strip())


class TestWalletAdapter(unittest.TestCase):
    """Requisitos #2, #3, #5, #6, #7, #8, #9, #10 para wallet."""

    def setUp(self):
        from aeth3r_core.fractal_wallet import FractalWallet
        self.wallet = FractalWallet()
        self.adapter = WalletTickAdapter(self.wallet)

    def test_satisfies_protocol(self):
        self.assertIsInstance(self.adapter, TickSource)

    def test_class_attributes_correct(self):
        self.assertEqual(self.adapter.name, "wallet")
        self.assertEqual(self.adapter.dimension, "internal_value")
        self.assertTrue(self.adapter.deterministic)
        self.assertFalse(self.adapter.is_observer)

    def test_tick_returns_tickresult(self):
        ctx = _make_ctx("wallet", corr="run-1")
        res = self.adapter.tick(ctx)
        self.assertIsInstance(res, TickResult)
        self.assertEqual(res.source, "wallet")
        self.assertTrue(res.deterministic)

    def test_traceability_preserved(self):
        ctx = _make_ctx("wallet", corr="corr-xyz")
        res = self.adapter.tick(ctx)
        self.assertEqual(res.tick_id, ctx.tick_id)
        self.assertEqual(res.correlation_id, "corr-xyz")

    def test_measurement_has_minimum_keys(self):
        ctx = _make_ctx("wallet")
        res = self.adapter.tick(ctx)
        for key in ("pulse", "air", "glow", "klein"):
            self.assertIn(key, res.measurement, f"measurement falta {key}")
        for key in ("pulse", "air", "glow", "klein"):
            self.assertIsInstance(res.measurement[key], float)

    def test_side_effects_declared_on_real_run(self):
        ctx = _make_ctx("wallet")
        res = self.adapter.tick(ctx)
        self.assertGreater(len(res.side_effects), 0)
        self.assertIn("mutated: wallet.balance", res.side_effects)

    def test_dry_run_does_not_mutate(self):
        before_pulse = float(self.wallet.balance.pulse)
        before_air = float(self.wallet.balance.air)
        ctx = _make_ctx("wallet", dry_run=True)
        res = self.adapter.tick(ctx)
        self.assertIn("dry_run_not_supported_yet", res.warnings)
        self.assertEqual(res.state_delta, {})
        self.assertEqual(res.side_effects, [])
        self.assertEqual(float(self.wallet.balance.pulse), before_pulse)
        self.assertEqual(float(self.wallet.balance.air), before_air)

    def test_does_not_support_dry_run(self):
        self.assertFalse(self.adapter.supports_dry_run())

    def test_current_phase_is_none(self):
        self.assertIsNone(self.adapter.current_phase())


class TestCrystalAdapter(unittest.TestCase):
    """Requisitos #2, #4, #5, #6, #7, #8, #9, #10, #11 para crystal."""

    def setUp(self):
        from aeth3r_core.time_crystal import TimeCrystalEngine
        self.engine = TimeCrystalEngine()
        self.adapter = CrystalTickAdapter(self.engine)

    def test_satisfies_protocol(self):
        self.assertIsInstance(self.adapter, TickSource)

    def test_class_attributes_correct(self):
        self.assertEqual(self.adapter.name, "crystal")
        self.assertEqual(self.adapter.dimension, "harmonic_resonance")
        self.assertTrue(self.adapter.deterministic)
        self.assertFalse(self.adapter.is_observer)

    def test_tick_returns_tickresult(self):
        ctx = _make_ctx("crystal")
        res = self.adapter.tick(ctx)
        self.assertIsInstance(res, TickResult)
        self.assertEqual(res.source, "crystal")
        self.assertTrue(res.deterministic)

    def test_traceability_preserved(self):
        ctx = _make_ctx("crystal", corr="batch-1")
        res = self.adapter.tick(ctx)
        self.assertEqual(res.tick_id, ctx.tick_id)
        self.assertEqual(res.correlation_id, "batch-1")

    def test_measurement_has_minimum_keys(self):
        ctx = _make_ctx("crystal", inputs={"ticks": 5})
        res = self.adapter.tick(ctx)
        for key in ("tick_count", "events_generated", "resonance_count", "batch_size"):
            self.assertIn(key, res.measurement)
        self.assertEqual(res.measurement["batch_size"], 5.0)

    def test_side_effects_declared_on_real_run(self):
        ctx = _make_ctx("crystal")
        res = self.adapter.tick(ctx)
        self.assertGreater(len(res.side_effects), 0)
        self.assertIn("mutated: crystal.tick_count", res.side_effects)

    def test_default_ticks_is_one(self):
        ctx = _make_ctx("crystal")
        before = self.engine.tick_count
        res = self.adapter.tick(ctx)
        self.assertEqual(self.engine.tick_count - before, 1)
        self.assertEqual(res.measurement["batch_size"], 1.0)

    def test_ticks_clamped_to_max_100(self):
        ctx = _make_ctx("crystal", inputs={"ticks": 500})
        before = self.engine.tick_count
        res = self.adapter.tick(ctx)
        self.assertEqual(self.engine.tick_count - before, 100)
        self.assertEqual(res.measurement["batch_size"], 100.0)

    def test_ticks_clamped_to_min_1(self):
        ctx = _make_ctx("crystal", inputs={"ticks": -5})
        before = self.engine.tick_count
        res = self.adapter.tick(ctx)
        self.assertEqual(self.engine.tick_count - before, 1)
        self.assertEqual(res.measurement["batch_size"], 1.0)

    def test_invalid_ticks_falls_back_to_default(self):
        ctx = _make_ctx("crystal", inputs={"ticks": "abc"})
        before = self.engine.tick_count
        res = self.adapter.tick(ctx)
        self.assertEqual(self.engine.tick_count - before, 1)

    def test_dry_run_does_not_mutate(self):
        before_count = self.engine.tick_count
        ctx = _make_ctx("crystal", dry_run=True, inputs={"ticks": 10})
        res = self.adapter.tick(ctx)
        self.assertIn("dry_run_not_supported_yet", res.warnings)
        self.assertEqual(res.state_delta, {})
        self.assertEqual(res.side_effects, [])
        self.assertEqual(self.engine.tick_count, before_count)

    def test_events_are_serializable_dicts(self):
        ctx = _make_ctx("crystal", inputs={"ticks": 50})
        res = self.adapter.tick(ctx)
        for ev in res.events:
            self.assertIsInstance(ev, dict)
            for key in ("tick", "resonances", "level", "phase_state",
                        "timestamp", "message", "harmonic_frequency"):
                self.assertIn(key, ev)

    def test_state_delta_records_tick_count(self):
        ctx = _make_ctx("crystal", inputs={"ticks": 3})
        res = self.adapter.tick(ctx)
        self.assertIn("tick_count", res.state_delta)
        self.assertEqual(
            res.state_delta["tick_count"]["after"]
            - res.state_delta["tick_count"]["before"],
            3,
        )

    def test_does_not_support_dry_run(self):
        self.assertFalse(self.adapter.supports_dry_run())


if __name__ == "__main__":
    unittest.main()
