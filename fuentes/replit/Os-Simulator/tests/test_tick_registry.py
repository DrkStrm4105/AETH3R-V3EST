"""
tests/test_tick_registry.py — UnifiedTick C2.0
===============================================

Cubre:
- duplicate rejection,
- lazy loading (registry vacío al inicio, no auto-popula),
- query helpers (name/dimension/deterministic/is_observer),
- deterministic filtering,
- observer filtering,
- import hygiene (cero Flask/SocketIO/psycopg2/numpy/adapters),
- thread-safety básico,
- isinstance Protocol enforcement,
- forensic-honest errors (incluyen lista de nombres disponibles).
"""

from __future__ import annotations

import importlib
import sys
import threading
import unittest
from datetime import datetime, timezone
from typing import Optional

from aeth3r_core.tick.protocol import (
    TickContext,
    TickResult,
    TickSource,
)
from aeth3r_core.tick.registry import (
    DuplicateSourceError,
    InvalidSourceError,
    RegistrySnapshot,
    SourceNotFoundError,
    TickRegistry,
    default_registry,
    reset_default_registry,
    validate_source_contract,
)


# ─── Sources de prueba (NO importan adapters reales) ──────────────


class _FakeSource:
    """Implementación mínima del Protocol TickSource para tests."""

    def __init__(
        self,
        name: str,
        dimension: str = "test_dim",
        deterministic: bool = False,
        is_observer: bool = False,
    ) -> None:
        self.name = name
        self.dimension = dimension
        self.deterministic = deterministic
        self.is_observer = is_observer

    def tick(self, ctx: TickContext) -> TickResult:
        return TickResult(
            source=self.name,
            phase_before=None,
            phase_after=None,
            state_delta={},
            tick_id=ctx.tick_id,
        )

    def current_phase(self) -> Optional[str]:
        return None

    def supports_dry_run(self) -> bool:
        return True


class _BrokenSource:
    """Objeto que NO cumple el Protocol (le falta tick)."""
    name = "broken"
    dimension = "x"
    deterministic = False
    is_observer = False

    def current_phase(self):
        return None

    def supports_dry_run(self):
        return True


# ─── Suite ─────────────────────────────────────────────────────────


class TestRegistryBasics(unittest.TestCase):
    def setUp(self):
        self.reg = TickRegistry()

    def test_empty_at_creation(self):
        """Lazy loading: registry vacío al instanciarse."""
        self.assertEqual(len(self.reg), 0)
        self.assertEqual(self.reg.list_sources(), [])
        self.assertEqual(self.reg.list_names(), [])

    def test_register_and_get(self):
        s = _FakeSource("alpha")
        self.reg.register(s)
        self.assertIs(self.reg.get("alpha"), s)
        self.assertTrue(self.reg.has("alpha"))
        self.assertIn("alpha", self.reg)
        self.assertEqual(len(self.reg), 1)

    def test_register_multiple_preserves_order(self):
        for n in ["a", "b", "c", "d"]:
            self.reg.register(_FakeSource(n))
        self.assertEqual(self.reg.list_names(), ["a", "b", "c", "d"])

    def test_unregister_returns_source(self):
        s = _FakeSource("alpha")
        self.reg.register(s)
        out = self.reg.unregister("alpha")
        self.assertIs(out, s)
        self.assertFalse(self.reg.has("alpha"))

    def test_clear(self):
        self.reg.register(_FakeSource("a"))
        self.reg.register(_FakeSource("b"))
        self.reg.clear()
        self.assertEqual(len(self.reg), 0)


class TestRegistryDuplicates(unittest.TestCase):
    def test_duplicate_rejected(self):
        reg = TickRegistry()
        reg.register(_FakeSource("dup"))
        with self.assertRaises(DuplicateSourceError) as cm:
            reg.register(_FakeSource("dup"))
        # Forensic-honest: el error nombra el conflicto.
        self.assertIn("dup", str(cm.exception))

    def test_unregister_then_register_works(self):
        reg = TickRegistry()
        reg.register(_FakeSource("x"))
        reg.unregister("x")
        # Debe poder registrarse de nuevo (no es ban definitivo).
        reg.register(_FakeSource("x"))
        self.assertTrue(reg.has("x"))


class TestRegistryNotFound(unittest.TestCase):
    def test_get_missing_raises_with_available_list(self):
        """Forensic-honesty: el error incluye qué SÍ está registrado."""
        reg = TickRegistry()
        reg.register(_FakeSource("alpha"))
        reg.register(_FakeSource("beta"))
        with self.assertRaises(SourceNotFoundError) as cm:
            reg.get("gamma")
        msg = str(cm.exception)
        self.assertIn("gamma", msg)
        self.assertIn("alpha", msg)
        self.assertIn("beta", msg)

    def test_unregister_missing_raises(self):
        reg = TickRegistry()
        with self.assertRaises(SourceNotFoundError):
            reg.unregister("nope")

    def test_has_missing_returns_false(self):
        reg = TickRegistry()
        self.assertFalse(reg.has("nope"))
        self.assertNotIn("nope", reg)


class TestRegistryProtocolEnforcement(unittest.TestCase):
    def test_register_rejects_non_protocol(self):
        reg = TickRegistry()
        with self.assertRaises(InvalidSourceError):
            reg.register(_BrokenSource())  # type: ignore[arg-type]

    def test_register_rejects_random_object(self):
        reg = TickRegistry()
        with self.assertRaises(InvalidSourceError):
            reg.register("not a source")  # type: ignore[arg-type]

    def test_register_rejects_empty_name(self):
        s = _FakeSource("")
        reg = TickRegistry()
        with self.assertRaises(InvalidSourceError):
            reg.register(s)


class TestRegistryFindBy(unittest.TestCase):
    def setUp(self):
        self.reg = TickRegistry()
        self.reg.register(_FakeSource(
            "wallet_like", dimension="internal_value",
            deterministic=True, is_observer=False))
        self.reg.register(_FakeSource(
            "crystal_like", dimension="harmonic_resonance",
            deterministic=True, is_observer=False))
        self.reg.register(_FakeSource(
            "vortex_like", dimension="agent_coordination",
            deterministic=False, is_observer=False))
        self.reg.register(_FakeSource(
            "observer_like", dimension="telemetry",
            deterministic=True, is_observer=True))

    def test_find_by_no_filter_returns_all(self):
        self.assertEqual(len(self.reg.find_by()), 4)

    def test_find_by_dimension(self):
        out = self.reg.find_by_dimension("internal_value")
        self.assertEqual(len(out), 1)
        self.assertEqual(out[0].name, "wallet_like")

    def test_find_deterministic(self):
        out = self.reg.find_deterministic()
        names = sorted(s.name for s in out)
        self.assertEqual(
            names, ["crystal_like", "observer_like", "wallet_like"])

    def test_find_observers(self):
        out = self.reg.find_observers()
        self.assertEqual(len(out), 1)
        self.assertEqual(out[0].name, "observer_like")

    def test_find_by_combined(self):
        # Determinista AND no observer.
        out = self.reg.find_by(deterministic=True, is_observer=False)
        names = sorted(s.name for s in out)
        self.assertEqual(names, ["crystal_like", "wallet_like"])

    def test_find_by_no_match_returns_empty(self):
        out = self.reg.find_by(dimension="nonexistent_dim")
        self.assertEqual(out, [])

    def test_find_by_name_filter(self):
        out = self.reg.find_by(name="vortex_like")
        self.assertEqual(len(out), 1)
        self.assertEqual(out[0].name, "vortex_like")


class TestRegistryListIsolation(unittest.TestCase):
    def test_list_sources_returns_copy(self):
        """Mutar la lista devuelta NO debe afectar al registry."""
        reg = TickRegistry()
        reg.register(_FakeSource("a"))
        out = reg.list_sources()
        out.clear()
        self.assertEqual(len(reg), 1)

    def test_list_names_returns_copy(self):
        reg = TickRegistry()
        reg.register(_FakeSource("a"))
        names = reg.list_names()
        names.clear()
        self.assertEqual(len(reg), 1)


class TestRegistryThreadSafety(unittest.TestCase):
    def test_concurrent_registers_no_dup_no_loss(self):
        """100 hilos registrando nombres únicos: cero pérdida, cero dup."""
        reg = TickRegistry()
        N = 100

        def worker(i: int) -> None:
            reg.register(_FakeSource(f"src_{i:03d}"))

        threads = [threading.Thread(target=worker, args=(i,))
                   for i in range(N)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()
        self.assertEqual(len(reg), N)

    def test_concurrent_register_same_name_one_wins(self):
        """N hilos registrando MISMO nombre: 1 OK + N-1 DuplicateSourceError."""
        reg = TickRegistry()
        N = 20
        successes: list = []
        failures: list = []

        def worker() -> None:
            try:
                reg.register(_FakeSource("contested"))
                successes.append(1)
            except DuplicateSourceError:
                failures.append(1)

        threads = [threading.Thread(target=worker) for _ in range(N)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()
        self.assertEqual(len(successes), 1)
        self.assertEqual(len(failures), N - 1)


class TestDefaultRegistry(unittest.TestCase):
    def setUp(self):
        reset_default_registry()

    def tearDown(self):
        reset_default_registry()

    def test_default_registry_is_singleton(self):
        a = default_registry()
        b = default_registry()
        self.assertIs(a, b)

    def test_default_registry_does_NOT_auto_populate(self):
        """C2 spec: NO singleton mágico oculto. Debe nacer vacío."""
        reg = default_registry()
        self.assertEqual(len(reg), 0)
        self.assertEqual(reg.list_sources(), [])

    def test_reset_default_registry_creates_new_instance(self):
        a = default_registry()
        a.register(_FakeSource("ephemeral"))
        reset_default_registry()
        b = default_registry()
        self.assertIsNot(a, b)
        self.assertEqual(len(b), 0)


class TestImportHygiene(unittest.TestCase):
    """Crítico C2.0: importar el registry NO debe arrastrar nada pesado.

    Reglas:
    - cero Flask
    - cero SocketIO
    - cero psycopg2
    - cero numpy
    - cero adapters (deja la carga al caller)
    - cero módulos de server/
    """

    def test_registry_import_does_not_pull_heavy_deps(self):
        # Reload limpio del módulo en un sub-conjunto controlado de
        # sys.modules. NO podemos limpiar sys.modules del proceso
        # (otros tests pueden haber cargado pesados ya). Lo que SÍ
        # podemos auditar: el módulo registry.py en sí solo importa
        # threading, typing y aeth3r_core.tick.protocol.
        mod = importlib.import_module("aeth3r_core.tick.registry")
        # El módulo no debe tener referencias top-level a Flask/etc.
        forbidden = [
            "flask", "Flask",
            "flask_socketio", "SocketIO",
            "psycopg2",
            "numpy",
        ]
        for name in forbidden:
            self.assertFalse(
                hasattr(mod, name),
                f"registry.py leaked top-level reference to {name}",
            )

    def test_registry_does_not_import_adapters(self):
        """El registry NO debe importar adapters automáticamente."""
        import aeth3r_core.tick.registry as reg_mod
        # Audita el módulo reg_mod: no debe tener ningún adapter
        # como atributo top-level.
        adapter_classes = [
            "WalletTickAdapter", "CrystalTickAdapter",
            "VortexTickAdapter", "NexusTickAdapter",
            "HeartbeatTickAdapter", "KronosTickAdapter",
            "RelojTickAdapter", "TrinityFugaTickAdapter",
            "ModulesHeartbeatTickAdapter", "SymbiosisPulseTickAdapter",
            "OmegaHeartbeatTickAdapter", "SelfNetworkTickAdapter",
        ]
        for cls in adapter_classes:
            self.assertFalse(
                hasattr(reg_mod, cls),
                f"registry.py leaked top-level reference to adapter {cls}",
            )

    def test_registry_module_source_only_imports_protocol_and_stdlib(self):
        """Audita el AST del archivo: imports limitados a stdlib + protocol."""
        import ast
        import aeth3r_core.tick.registry as reg_mod
        with open(reg_mod.__file__) as f:
            tree = ast.parse(f.read())
        allowed_prefixes = (
            "threading",
            "typing",
            "inspect",
            "dataclasses",
            "aeth3r_core.tick.protocol",
            "__future__",
        )
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    self.assertTrue(
                        alias.name.startswith(allowed_prefixes),
                        f"registry.py imports forbidden module: "
                        f"{alias.name}"
                    )
            elif isinstance(node, ast.ImportFrom):
                mod = node.module or ""
                self.assertTrue(
                    mod.startswith(allowed_prefixes),
                    f"registry.py imports from forbidden module: {mod}"
                )


class TestRegistrySnapshot(unittest.TestCase):
    """C2.0 hardening del code review: snapshot atómico para C2.3."""

    def test_snapshot_returns_immutable_view(self):
        reg = TickRegistry()
        reg.register(_FakeSource("a"))
        reg.register(_FakeSource("b"))
        snap = reg.snapshot()
        self.assertIsInstance(snap, RegistrySnapshot)
        self.assertEqual(snap.names(), ("a", "b"))
        self.assertEqual(len(snap), 2)
        # Snapshot es frozen.
        with self.assertRaises(Exception):
            snap.entries = ()  # type: ignore[misc]

    def test_snapshot_isolates_from_later_mutation(self):
        """Mutar el registry tras snapshot NO debe afectar el snapshot."""
        reg = TickRegistry()
        reg.register(_FakeSource("a"))
        snap = reg.snapshot()
        reg.register(_FakeSource("b"))
        reg.unregister("a")
        # Snapshot original sigue mostrando solo "a".
        self.assertEqual(snap.names(), ("a",))
        # Registry actual muestra solo "b".
        self.assertEqual(reg.list_names(), ["b"])

    def test_snapshot_empty_registry(self):
        snap = TickRegistry().snapshot()
        self.assertEqual(len(snap), 0)
        self.assertEqual(snap.names(), ())
        self.assertEqual(snap.sources(), ())


class TestIdentityDrift(unittest.TestCase):
    """C2.0 hardening del code review: detectar drift de source.name."""

    def test_no_drift_returns_empty(self):
        reg = TickRegistry()
        reg.register(_FakeSource("clean"))
        self.assertEqual(reg.audit_identity_drift(), [])

    def test_drift_detected_when_name_mutated(self):
        s = _FakeSource("original")
        reg = TickRegistry()
        reg.register(s)
        # Mutación silenciosa post-register (el adapter no debería).
        s.name = "mutated"
        drift = reg.audit_identity_drift()
        self.assertEqual(len(drift), 1)
        self.assertEqual(drift[0]["registered_name"], "original")
        self.assertEqual(drift[0]["current_name"], "mutated")

    def test_get_uses_registered_name_after_drift(self):
        """El registry usa la clave congelada — get(original) sigue OK."""
        s = _FakeSource("original")
        reg = TickRegistry()
        reg.register(s)
        s.name = "mutated"
        # get() usa la clave del dict, no source.name vivo.
        self.assertIs(reg.get("original"), s)
        # get(name mutado) NO encuentra (la clave es la registrada).
        with self.assertRaises(SourceNotFoundError):
            reg.get("mutated")


class TestValidateSourceContract(unittest.TestCase):
    """C2.0 hardening del code review: contrato deeper-than-isinstance."""

    def test_valid_source_no_issues(self):
        s = _FakeSource("ok")
        self.assertEqual(validate_source_contract(s), [])

    def test_missing_attribute_detected(self):
        class NoName:
            dimension = "x"
            deterministic = False
            is_observer = False
            def tick(self, ctx): pass
            def current_phase(self): pass
            def supports_dry_run(self): pass
        issues = validate_source_contract(NoName())
        self.assertTrue(any("name" in i for i in issues))

    def test_wrong_type_detected(self):
        class WrongType:
            name = "x"
            dimension = "x"
            deterministic = "yes"  # debería ser bool
            is_observer = False
            def tick(self, ctx): pass
            def current_phase(self): pass
            def supports_dry_run(self): pass
        issues = validate_source_contract(WrongType())
        self.assertTrue(any("deterministic" in i for i in issues))

    def test_wrong_arity_detected(self):
        class WrongArity:
            name = "x"
            dimension = "x"
            deterministic = False
            is_observer = False
            def tick(self):  # falta ctx
                pass
            def current_phase(self): pass
            def supports_dry_run(self): pass
        issues = validate_source_contract(WrongArity())
        self.assertTrue(any("tick" in i for i in issues))

    def test_optional_default_arg_counts_as_satisfied(self):
        """Un método con arg-con-default cumple el contrato."""
        class WithDefault:
            name = "x"
            dimension = "x"
            deterministic = False
            is_observer = False
            def tick(self, ctx=None): pass
            def current_phase(self): pass
            def supports_dry_run(self): pass
        # tick(ctx=None) tiene 0 required + 1 optional → 0 != 1 esperado.
        # Esto ES un issue: el contrato dice "1 required arg".
        issues = validate_source_contract(WithDefault())
        self.assertTrue(any("tick" in i for i in issues))


class TestRegistryWithRealAdapter(unittest.TestCase):
    """Sanity: un adapter real C1 se registra sin friccción."""

    def test_register_real_wallet_adapter(self):
        # Importación tardía deliberada: el registry mismo NO los trae.
        from aeth3r_core.tick.adapters.wallet import WalletTickAdapter
        from aeth3r_core.fractal_wallet import FractalWallet

        wallet = FractalWallet()
        adapter = WalletTickAdapter(wallet)
        reg = TickRegistry()
        reg.register(adapter)
        self.assertIs(reg.get("wallet"), adapter)


if __name__ == "__main__":
    unittest.main()
