"""
Tests de contrato del UnifiedTick Protocol (Fase C1.0).

Verifica que `aeth3r_core.tick.protocol` cumple las garantías
declaradas en `docs/UNIFIED_TICK_SPEC.md` §3-§5:

1. `TickSource` es Protocol runtime_checkable.
2. `TickContext` y `TickResult` son frozen dataclasses.
3. Una clase mínima que satisface el shape pasa `isinstance(_, TickSource)`.
4. Una clase incompleta falla `isinstance(_, TickSource)`.
5. Imports públicos vía `aeth3r_core.tick` funcionan.
6. Ningún side-effect en import (no toca DB, Flask, sockets).
"""

import unittest
import sys
from dataclasses import FrozenInstanceError, fields, is_dataclass
from datetime import datetime, timezone
from typing import Optional


class TestUnifiedTickProtocolImports(unittest.TestCase):
    """Imports públicos vía paquete y módulo directo."""

    def test_package_exports_three_symbols(self):
        from aeth3r_core.tick import TickSource, TickContext, TickResult
        self.assertTrue(callable(TickSource) or hasattr(TickSource, "__class_getitem__"))
        self.assertTrue(is_dataclass(TickContext))
        self.assertTrue(is_dataclass(TickResult))

    def test_module_path_resolves(self):
        from aeth3r_core.tick.protocol import (
            TickSource as PS,
            TickContext as PC,
            TickResult as PR,
        )
        from aeth3r_core.tick import TickSource, TickContext, TickResult
        self.assertIs(PS, TickSource)
        self.assertIs(PC, TickContext)
        self.assertIs(PR, TickResult)

    def test_import_is_side_effect_free(self):
        """
        No debe arrastrar Flask, DB ni sockets al importar.

        Estrategia: importar el protocolo en un subproceso aislado y
        validar que NINGUNO de los módulos pesados aparece en su
        `sys.modules`. Hacerlo en proceso (con `sys.modules` ya
        poblado por la suite) sería falso positivo siempre.
        """
        import subprocess
        result = subprocess.run(
            [
                sys.executable,
                "-c",
                (
                    "import sys; "
                    "import aeth3r_core.tick.protocol; "
                    "forbidden = ['flask', 'psycopg2', 'socketio', 'flask_socketio']; "
                    "leaked = [m for m in forbidden if m in sys.modules]; "
                    "print('LEAKED=' + ','.join(leaked) if leaked else 'CLEAN')"
                ),
            ],
            capture_output=True,
            text=True,
            timeout=15,
        )
        self.assertEqual(result.returncode, 0, f"subprocess error: {result.stderr}")
        self.assertIn(
            "CLEAN",
            result.stdout,
            f"protocol.py arrastra módulos pesados: {result.stdout.strip()}",
        )


class TestTickContextIsFrozen(unittest.TestCase):
    """`TickContext` es frozen dataclass con los 8 campos del spec."""

    def setUp(self):
        from aeth3r_core.tick import TickContext
        self.ctx = TickContext(
            tick_id="test-id-001",
            timestamp=datetime.now(timezone.utc),
            source="wallet",
            phase=None,
        )

    def test_is_frozen_dataclass(self):
        from aeth3r_core.tick import TickContext
        self.assertTrue(is_dataclass(TickContext))
        with self.assertRaises(FrozenInstanceError):
            self.ctx.tick_id = "mutated"  # type: ignore[misc]

    def test_has_all_spec_fields(self):
        from aeth3r_core.tick import TickContext
        names = {f.name for f in fields(TickContext)}
        self.assertEqual(
            names,
            {
                "tick_id",
                "timestamp",
                "source",
                "phase",
                "energy_budget",
                "correlation_id",
                "dry_run",
                "inputs",
            },
        )

    def test_defaults_are_safe(self):
        self.assertIsNone(self.ctx.phase)
        self.assertIsNone(self.ctx.energy_budget)
        self.assertIsNone(self.ctx.correlation_id)
        self.assertFalse(self.ctx.dry_run)
        self.assertEqual(self.ctx.inputs, {})

    def test_inputs_default_is_independent(self):
        """default_factory NO comparte el dict entre instancias."""
        from aeth3r_core.tick import TickContext
        a = TickContext(tick_id="a", timestamp=datetime.now(timezone.utc), source="x")
        b = TickContext(tick_id="b", timestamp=datetime.now(timezone.utc), source="y")
        a.inputs["k"] = 1
        self.assertNotIn("k", b.inputs)


class TestTickResultIsFrozen(unittest.TestCase):
    """`TickResult` es frozen dataclass con los 12 campos del spec."""

    def setUp(self):
        from aeth3r_core.tick import TickResult
        self.res = TickResult(
            source="wallet",
            phase_before=None,
            phase_after=None,
            state_delta={"pulse": 0.5},
        )

    def test_is_frozen_dataclass(self):
        from aeth3r_core.tick import TickResult
        self.assertTrue(is_dataclass(TickResult))
        with self.assertRaises(FrozenInstanceError):
            self.res.source = "vortex"  # type: ignore[misc]

    def test_has_all_spec_fields(self):
        from aeth3r_core.tick import TickResult
        names = {f.name for f in fields(TickResult)}
        self.assertEqual(
            names,
            {
                "source",
                "phase_before",
                "phase_after",
                "state_delta",
                "events",
                "warnings",
                "errors",
                "duration_ms",
                "deterministic",
                "tick_id",
                "correlation_id",
                "timestamp",
                "side_effects",
                "measurement",
            },
        )

    def test_collection_defaults_are_independent(self):
        from aeth3r_core.tick import TickResult
        a = TickResult(source="x", phase_before=None, phase_after=None, state_delta={})
        b = TickResult(source="y", phase_before=None, phase_after=None, state_delta={})
        a.events.append({"k": 1})
        a.warnings.append("w")
        a.side_effects.append("s")
        a.measurement["m"] = 0.1
        self.assertEqual(b.events, [])
        self.assertEqual(b.warnings, [])
        self.assertEqual(b.side_effects, [])
        self.assertEqual(b.measurement, {})

    def test_timestamp_default_is_per_instance(self):
        from aeth3r_core.tick import TickResult
        import time
        a = TickResult(source="x", phase_before=None, phase_after=None, state_delta={})
        time.sleep(0.001)
        b = TickResult(source="y", phase_before=None, phase_after=None, state_delta={})
        self.assertNotEqual(a.timestamp, b.timestamp)


class TestTickSourceIsRuntimeCheckableProtocol(unittest.TestCase):
    """Una clase con el shape correcto pasa `isinstance(_, TickSource)`."""

    def _make_complete_source(self):
        from aeth3r_core.tick import TickSource, TickContext, TickResult

        class WalletLikeAdapter:
            name: str = "wallet-mock"
            dimension: str = "internal_value"
            deterministic: bool = True
            is_observer: bool = False

            def tick(self, ctx: TickContext) -> TickResult:
                return TickResult(
                    source=self.name,
                    phase_before=None,
                    phase_after=None,
                    state_delta={"pulse": 0.0},
                    tick_id=ctx.tick_id,
                    deterministic=True,
                    measurement={"pulse_delta": 0.0},
                )

            def current_phase(self) -> Optional[str]:
                return None

            def supports_dry_run(self) -> bool:
                return False

        return WalletLikeAdapter()

    def test_complete_implementation_passes_isinstance(self):
        from aeth3r_core.tick import TickSource
        adapter = self._make_complete_source()
        self.assertIsInstance(adapter, TickSource)

    def test_incomplete_implementation_fails_isinstance(self):
        from aeth3r_core.tick import TickSource

        class IncompleteAdapter:
            # falta dimension, is_observer, supports_dry_run, current_phase
            name = "broken"
            deterministic = False

            def tick(self, ctx):
                pass

        self.assertNotIsInstance(IncompleteAdapter(), TickSource)

    def test_complete_adapter_can_be_invoked(self):
        from aeth3r_core.tick import TickContext
        adapter = self._make_complete_source()
        ctx = TickContext(
            tick_id="ctx-001",
            timestamp=datetime.now(timezone.utc),
            source=adapter.name,
        )
        res = adapter.tick(ctx)
        self.assertEqual(res.source, "wallet-mock")
        self.assertEqual(res.tick_id, "ctx-001")
        self.assertTrue(res.deterministic)
        self.assertIn("pulse_delta", res.measurement)


class TestSpecInvariantsOnProtocolSurface(unittest.TestCase):
    """Verifica invariantes del spec C0 §6 en la superficie del protocolo."""

    def test_dry_run_is_part_of_context(self):
        """Invariante #3: todo tick debe poder correr en dry_run."""
        from aeth3r_core.tick import TickContext
        names = {f.name for f in fields(TickContext)}
        self.assertIn("dry_run", names)

    def test_tick_id_is_in_both_context_and_result(self):
        """Invariante #4: trazabilidad explícita."""
        from aeth3r_core.tick import TickContext, TickResult
        self.assertIn("tick_id", {f.name for f in fields(TickContext)})
        self.assertIn("tick_id", {f.name for f in fields(TickResult)})

    def test_side_effects_is_explicit_list(self):
        """Invariante #2: efectos secundarios declarados."""
        from aeth3r_core.tick import TickResult
        self.assertIn("side_effects", {f.name for f in fields(TickResult)})

    def test_dimension_is_required_attribute_of_protocol(self):
        """Invariante #7: preservación de dimensión."""
        from aeth3r_core.tick import TickSource
        self.assertIn("dimension", TickSource.__annotations__)

    def test_is_observer_distinguishes_readers(self):
        """Invariante #8: distinción mutador / observador."""
        from aeth3r_core.tick import TickSource
        self.assertIn("is_observer", TickSource.__annotations__)

    def test_deterministic_is_declared_contractually(self):
        """Invariante #9: determinismo declarado."""
        from aeth3r_core.tick import TickSource, TickResult
        self.assertIn("deterministic", TickSource.__annotations__)
        self.assertIn("deterministic", {f.name for f in fields(TickResult)})


if __name__ == "__main__":
    unittest.main()
