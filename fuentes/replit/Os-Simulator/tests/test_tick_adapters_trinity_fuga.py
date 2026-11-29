"""
Tests de contrato del `TrinityFugaTickAdapter` (C1.1-C paso 3).

Cubre:

- Auditoría viva: el módulo real (`core.physics.trinity_fuga`) y la
  forma de `process_tick()` siguen siendo lo documentado en spec
  §C1.1-C-3.
- Decisión §C1.1-C-C opción 2: `branch_events` viaja en
  `state_delta["__branch_events__"]` (experimental, candidato a
  promoción C2). NO se introduce recursividad en TickResult.
- Bifurcaciones reales: forzar saturación > 0.95 → división
  Banach-Tarski → branch_events con `type=BIFURCATION` por cada
  esfera nueva.
- Transiciones soberanas a Shadow (La Fuga) → branch_events con
  `type=POTENTIAL_BRANCH`.
- Caso STASIS (early return de process_tick).
- Coherencia con la invariante observer §6 (helper compartido).
"""

import sys
import unittest
from datetime import datetime, timezone
from decimal import Decimal

from aeth3r_core.tick import TickContext, TickResult, TickSource
from aeth3r_core.tick.adapters import TrinityFugaTickAdapter

from tests.test_observer_invariant import _assert_observer_invariant


def _make_ctx(*, dry_run: bool = False, corr=None, inputs=None):
    return TickContext(
        tick_id="test-trinity-001",
        timestamp=datetime.now(timezone.utc),
        source="trinity-fuga",
        phase=None,
        dry_run=dry_run,
        correlation_id=corr,
        inputs=inputs or {},
    )


def _fresh_trinity():
    """Instancia local de TrinityFuga (no toca singleton global)."""
    from core.physics.trinity_fuga import TrinityFuga
    return TrinityFuga()


class TestTrinityFugaAuditDocumentation(unittest.TestCase):
    """
    Auditoría viva. Si alguno falla, la spec §C1.1-C-3 está obsoleta.
    """

    def test_endpoint_invokes_singleton_process_tick(self):
        from core.physics.trinity_fuga import (
            TrinityFuga, get_trinity_fuga,
        )
        t = get_trinity_fuga()
        self.assertIsInstance(t, TrinityFuga)
        self.assertTrue(hasattr(t, "process_tick"))

    def test_process_tick_mutates_tick_count(self):
        t = _fresh_trinity()
        self.assertEqual(t.tick_count, 0)
        t.process_tick(memory_usage=0.3, fear_signal=Decimal("0.5"))
        self.assertEqual(t.tick_count, 1)

    def test_get_full_status_is_read_only(self):
        t = _fresh_trinity()
        t.process_tick(memory_usage=0.3, fear_signal=Decimal("0.5"))
        before = (
            t.tick_count, t.banach.saturation,
            len(t.banach.spheres), len(t.groky.fear_history),
        )
        for _ in range(3):
            t.get_full_status()
        after = (
            t.tick_count, t.banach.saturation,
            len(t.banach.spheres), len(t.groky.fear_history),
        )
        self.assertEqual(before, after)

    def test_process_tick_stasis_early_returns_without_banach(self):
        """STASIS (fear ≤ 0.01) → early return sin modules.banach."""
        t = _fresh_trinity()
        result = t.process_tick(
            memory_usage=0.5, fear_signal=Decimal("0.005"),
        )
        self.assertEqual(result.get("system_state"), "STASIS")
        self.assertNotIn("banach", result.get("modules", {}))

    def test_division_triggers_when_saturation_above_threshold(self):
        """saturation > 0.95 + base==3 → división Banach-Tarski."""
        t = _fresh_trinity()
        before_count = len(t.banach.spheres)
        before_div = t.banach.divisions_count
        t.process_tick(memory_usage=0.97, fear_signal=Decimal("0.5"))
        self.assertGreater(len(t.banach.spheres), before_count)
        self.assertGreater(t.banach.divisions_count, before_div)

    def test_module_resonant_range_does_not_raise(self):
        """Test directo del MÓDULO ENVUELTO (no del adapter). Tras el
        fix del enum SpherePhase, process_tick en el rango (0.5, 0.85]
        NO debe lanzar AttributeError y la fase efectiva del objeto
        debe ser `resonant`.

        NOTA sobre shape: `result["modules"]["banach"]["phase"]` reporta
        la fase PRE-tick (snapshot al inicio de update_saturation) por
        un quirk de orden en core/physics/trinity_fuga.py. Esto NO es
        parte del fix RESONANT — es un comportamiento separado del
        módulo. La fase POST-tick está en `t.banach.phase.value` y es
        lo que el adapter usa vía `_snapshot_trinity`. Documentado en
        replit.md como gotcha aparte.
        """
        from core.physics.trinity_fuga import SpherePhase
        # El enum debe definir RESONANT (verificación directa del fix).
        self.assertTrue(hasattr(SpherePhase, "RESONANT"))
        self.assertEqual(SpherePhase.RESONANT.value, "resonant")

        t = _fresh_trinity()
        # No debe levantar; capturamos para mensaje claro si regresiona.
        try:
            t.process_tick(
                memory_usage=0.6,
                fear_signal=Decimal("0.5"),
                semantic_input="",
            )
        except AttributeError as exc:
            self.fail(
                f"Regresión del fix SpherePhase.RESONANT: {exc}"
            )
        # La fase efectiva del objeto (post-tick) es RESONANT.
        self.assertEqual(t.banach.phase, SpherePhase.RESONANT)
        self.assertEqual(t.banach.phase.value, "resonant")


class TestTrinityFugaImportClean(unittest.TestCase):
    def test_no_heavy_modules_pulled_by_adapter_module(self):
        import subprocess
        result = subprocess.run(
            [
                sys.executable,
                "-c",
                (
                    "import sys; "
                    "import aeth3r_core.tick.adapters.trinity_fuga as _t; "
                    "forbidden = ['flask', 'psycopg2', 'flask_socketio']; "
                    "leaked = [m for m in forbidden if m in sys.modules]; "
                    "print('LEAKED=' + ','.join(leaked) if leaked else 'CLEAN')"
                ),
            ],
            capture_output=True, text=True, timeout=30,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("CLEAN", result.stdout)


class TestTrinityFugaAdapter(unittest.TestCase):

    def setUp(self):
        self.trinity = _fresh_trinity()
        self.adapter = TrinityFugaTickAdapter(self.trinity)

    def test_satisfies_protocol(self):
        self.assertIsInstance(self.adapter, TickSource)

    def test_name(self):
        self.assertEqual(self.adapter.name, "trinity-fuga")

    def test_dimension(self):
        self.assertEqual(self.adapter.dimension, "bifurcation_field")

    def test_deterministic_false(self):
        self.assertFalse(self.adapter.deterministic)

    def test_is_observer_false(self):
        self.assertFalse(self.adapter.is_observer)

    def test_tick_returns_tickresult(self):
        res = self.adapter.tick(_make_ctx())
        self.assertIsInstance(res, TickResult)
        self.assertEqual(res.source, "trinity-fuga")

    def test_traceability_preserved(self):
        ctx = _make_ctx(corr="trinity-corr-1")
        res = self.adapter.tick(ctx)
        self.assertEqual(res.tick_id, ctx.tick_id)
        self.assertEqual(res.correlation_id, "trinity-corr-1")

    def test_phase_is_banach_phase(self):
        res = self.adapter.tick(_make_ctx())
        valid = {"unified", "saturating", "resonant", "dividing", "bifurcated"}
        self.assertIn(res.phase_before, valid)
        self.assertIn(res.phase_after, valid)

    def test_measurement_contains_real_keys(self):
        res = self.adapter.tick(_make_ctx())
        for key in (
            "tick_count", "base", "saturation", "spheres_count",
            "divisions_count", "global_fear", "stasis_active",
            "active_processes", "shadow_count", "branches_emitted",
        ):
            self.assertIn(key, res.measurement)
        for k, v in res.measurement.items():
            self.assertIsInstance(v, float, f"{k} no es float: {type(v)}")

    def test_state_delta_reflects_tick_count_mutation(self):
        res = self.adapter.tick(_make_ctx())
        self.assertIn("tick_count", res.state_delta)
        d = res.state_delta["tick_count"]
        self.assertEqual(d["after"] - d["before"], 1)

    def test_state_delta_includes_branch_events_key(self):
        """Decisión §C1.1-C-C opción 2: branch_events viaja aquí."""
        res = self.adapter.tick(_make_ctx())
        self.assertIn("__branch_events__", res.state_delta)
        self.assertIsInstance(res.state_delta["__branch_events__"], list)

    def test_branch_events_empty_when_no_bifurcation(self):
        res = self.adapter.tick(_make_ctx(inputs={
            "memory_usage": 0.3,
            "fear_signal": 0.5,
        }))
        self.assertEqual(res.state_delta["__branch_events__"], [])

    def test_branch_events_emitted_on_banach_division(self):
        """saturation > 0.95 → BIFURCATION events por cada esfera nueva."""
        res = self.adapter.tick(_make_ctx(inputs={
            "memory_usage": 0.97,
            "fear_signal": 0.5,
        }))
        branches = res.state_delta["__branch_events__"]
        bifurcations = [b for b in branches if b["type"] == "BIFURCATION"]
        self.assertGreater(len(bifurcations), 0)
        for b in bifurcations:
            self.assertIn("branch_id", b)
            self.assertIn("phase", b)
            self.assertTrue(b.get("selected"))
            self.assertIn("resonance_avg", b)

    def test_branch_events_emitted_on_fuga(self):
        """Coherencia 11+ → POTENTIAL_BRANCH event con type FUGA."""
        self.trinity.fork_process("PROC-FUGA-1", Decimal("1"))
        self.trinity.increment_coherence("PROC-FUGA-1", amount=11)
        # increment_coherence puede haber disparado fuga ya. Re-fork
        # otro proceso para que el tick procese al menos una fuga.
        self.trinity.fork_process("PROC-FUGA-2", Decimal("1"))
        self.trinity.dirac.process_registry["PROC-FUGA-2"].coherence = 11

        res = self.adapter.tick(_make_ctx())
        branches = res.state_delta["__branch_events__"]
        potentials = [b for b in branches if b["type"] == "POTENTIAL_BRANCH"]
        self.assertGreater(len(potentials), 0)
        for b in potentials:
            self.assertIn("branch_id", b)
            self.assertEqual(b["phase"], "NULL_SOVEREIGNTY")
            self.assertTrue(b["selected"])

    def test_side_effects_canonical_verbs(self):
        canonical = {
            "mutated", "appended", "triggered", "emitted",
            "persisted", "read", "redistributed", "invoked",
        }
        res = self.adapter.tick(_make_ctx())
        for entry in res.side_effects:
            verb = entry.split(":", 1)[0].strip()
            self.assertIn(verb, canonical, f"verbo no canónico: {entry}")

    def test_side_effects_minimum_set(self):
        res = self.adapter.tick(_make_ctx())
        self.assertIn("mutated: trinity.tick_count", res.side_effects)
        self.assertIn("appended: groky.fear_history", res.side_effects)

    def test_side_effects_include_bifurcation_when_division(self):
        res = self.adapter.tick(_make_ctx(inputs={"memory_usage": 0.97}))
        self.assertIn("triggered: banach.bifurcation", res.side_effects)
        self.assertIn("appended: banach.spheres", res.side_effects)

    def test_stasis_early_return_handled(self):
        """fear ≤ 0.01 → STASIS event + sin side_effects de banach."""
        res = self.adapter.tick(_make_ctx(inputs={
            "fear_signal": 0.005,
        }))
        stasis_events = [e for e in res.events if e["type"] == "STASIS_ACTIVATED"]
        self.assertEqual(len(stasis_events), 1)
        # En STASIS NO se ejecuta banach → no debe declarar mutación banach.
        for e in res.side_effects:
            self.assertFalse(e.startswith("mutated: banach."),
                             f"En STASIS no debe haber side_effect de banach: {e}")
        # measurement.stasis_active == 1.0
        self.assertEqual(res.measurement["stasis_active"], 1.0)

    def test_phase_report_event_when_phase_changes(self):
        """Forzar cambio UNIFIED → SATURATING (memory_usage en (0.85, 0.95])."""
        res = self.adapter.tick(_make_ctx(inputs={
            "memory_usage": 0.86,
            "fear_signal": 0.5,
        }))
        # Caso: la fase REALMENTE debe cambiar (UNIFIED → SATURATING).
        self.assertEqual(res.phase_before, "unified")
        self.assertEqual(res.phase_after, "saturating")
        phase_events = [e for e in res.events if e["type"] == "PHASE_REPORT"]
        self.assertEqual(len(phase_events), 1)
        self.assertEqual(phase_events[0]["module"], "banach")
        self.assertEqual(res.errors, [])

    def test_safe_inputs_produce_no_errors(self):
        """Contractual: inputs nominales NO deben producir TickResult.errors.
        Tras el fix de SpherePhase.RESONANT, también el rango (0.5, 0.85]
        es seguro (ej. 0.6).
        """
        for mem in (0.3, 0.6, 0.86, 0.97):
            res = self.adapter.tick(_make_ctx(inputs={
                "memory_usage": mem,
                "fear_signal": 0.5,
            }))
            self.assertEqual(
                res.errors, [],
                f"memory_usage={mem} produjo errores inesperados: {res.errors}"
            )

    def test_resonant_range_works_after_fix(self):
        """
        Bug histórico CORREGIDO (sesión 2026-05-07): el enum SpherePhase
        ahora define RESONANT (línea 39 de core/physics/trinity_fuga.py).
        Para memory_usage en (0.5, 0.85] la fase debe ser `resonant`
        sin AttributeError. Si este test vuelve a fallar es regresión
        del fix. El warning histórico
        `known_bug_trinity_fuga_resonant_undefined` ya NO debe emitirse.
        """
        res = self.adapter.tick(_make_ctx(inputs={
            "memory_usage": 0.6,
            "fear_signal": 0.5,
        }))
        self.assertEqual(res.errors, [])
        self.assertNotIn(
            "known_bug_trinity_fuga_resonant_undefined", res.warnings
        )
        self.assertEqual(res.phase_after, "resonant")

    def test_stasis_inferred_from_diff_when_payload_missing_state(self):
        """STASIS hardening: si system_state falta pero stasis_active
        cambió True, inferir STASIS desde el diff y NO declarar
        side_effects de banach/dirac/shadow.
        """
        # Construir TrinityFuga "envuelta" que mute groky.stasis_active
        # pero NO devuelva system_state en el payload.
        from core.physics.trinity_fuga import TrinityFuga
        from decimal import Decimal

        class FakeTrinity(TrinityFuga):
            def process_tick(self, memory_usage=0.5,
                             fear_signal=Decimal("0.5"),
                             semantic_input=""):
                self.tick_count += 1
                self.groky.process_signal(Decimal("0.005"))
                # Devuelve payload SIN system_state
                return {"tick": self.tick_count, "base": self.current_base,
                        "modules": {"groky": self.groky.get_status()}}

        adapter = TrinityFugaTickAdapter(FakeTrinity())
        res = adapter.tick(_make_ctx())
        self.assertIn(
            "stasis_inferred_from_diff_payload_missing_state",
            res.warnings,
        )
        for e in res.side_effects:
            self.assertFalse(
                e.startswith("mutated: banach."),
                f"STASIS inferido no debería declarar banach: {e}"
            )

    def test_dry_run_does_not_mutate(self):
        before = (
            self.trinity.tick_count,
            len(self.trinity.banach.spheres),
            len(self.trinity.groky.fear_history),
        )
        res = self.adapter.tick(_make_ctx(dry_run=True))
        after = (
            self.trinity.tick_count,
            len(self.trinity.banach.spheres),
            len(self.trinity.groky.fear_history),
        )
        self.assertEqual(before, after)
        self.assertIn("dry_run_not_supported_yet", res.warnings)
        self.assertEqual(res.side_effects, [])
        self.assertEqual(res.state_delta.get("__branch_events__"), [])

    def test_dry_run_can_report_measurement(self):
        self.trinity.process_tick(memory_usage=0.5, fear_signal=Decimal("0.5"))
        res = self.adapter.tick(_make_ctx(dry_run=True))
        self.assertIn("tick_count", res.measurement)
        self.assertIn("saturation", res.measurement)

    def test_does_not_support_dry_run(self):
        self.assertFalse(self.adapter.supports_dry_run())

    def test_observer_invariant_does_not_block_mutator(self):
        res = _assert_observer_invariant(self, self.adapter, _make_ctx())
        self.assertNotEqual(res.state_delta, {})
        self.assertGreater(len(res.side_effects), 0)

    def test_does_not_falsely_declare_observer(self):
        self.assertFalse(self.adapter.is_observer)

    def test_invalid_inputs_default_with_warning(self):
        res = self.adapter.tick(_make_ctx(inputs={
            "memory_usage": "not-a-float",
            "fear_signal": "not-a-decimal",
        }))
        self.assertIn("invalid_memory_usage_defaulted", res.warnings)
        self.assertIn("invalid_fear_signal_defaulted", res.warnings)

    def test_consecutive_ticks_advance_counter(self):
        before = self.trinity.tick_count
        self.adapter.tick(_make_ctx())
        self.adapter.tick(_make_ctx())
        self.adapter.tick(_make_ctx())
        self.assertEqual(self.trinity.tick_count, before + 3)

    def test_branch_events_does_not_use_recursive_branches(self):
        """
        Garantía: NO se introdujo `branches: List[TickResult]` en el
        TickResult (eso fue rechazado en §C1.1-C-C; se eligió opción 2).
        """
        res = self.adapter.tick(_make_ctx(inputs={"memory_usage": 0.97}))
        self.assertFalse(hasattr(res, "branches"))

    def test_current_phase_returns_banach_phase(self):
        phase = self.adapter.current_phase()
        valid = {"unified", "saturating", "resonant", "dividing", "bifurcated"}
        self.assertIn(phase, valid)


class TestTrinityFugaAdapterDefaultSingleton(unittest.TestCase):
    """Cobertura del path lazy: adapter sin trinity → resuelve singleton."""

    def setUp(self):
        from core.physics.trinity_fuga import get_trinity_fuga
        self._t = get_trinity_fuga()
        # Snapshot defensivo del singleton
        self._snap = {
            "tick_count": self._t.tick_count,
            "current_base": self._t.current_base,
            "dirac_registry": dict(self._t.dirac.process_registry),
            "dirac_energy_pool": self._t.dirac.energy_pool,
            "dirac_sacrifices": list(self._t.dirac.sacrifices),
            "dirac_total_lost": self._t.dirac.total_opportunity_lost,
            "groky_fear": self._t.groky.global_fear,
            "groky_stasis_active": self._t.groky.stasis_active,
            "groky_stasis_cycles": self._t.groky.stasis_cycles,
            "groky_history": list(self._t.groky.fear_history),
            "groky_warnings": list(self._t.groky.apathy_warnings),
            "banach_phase": self._t.banach.phase,
            "banach_saturation": self._t.banach.saturation,
            "banach_spheres": list(self._t.banach.spheres),
            "banach_capacity": self._t.banach.total_memory_capacity,
            "banach_divisions": self._t.banach.divisions_count,
            "banach_resonance": list(self._t.banach.resonance_field),
            "shadow_processes": dict(self._t.shadow.shadow_processes),
            "shadow_history": list(self._t.shadow.fuga_history),
        }

    def tearDown(self):
        t, s = self._t, self._snap
        t.tick_count = s["tick_count"]
        t.current_base = s["current_base"]
        t.dirac.process_registry = dict(s["dirac_registry"])
        t.dirac.energy_pool = s["dirac_energy_pool"]
        t.dirac.sacrifices = list(s["dirac_sacrifices"])
        t.dirac.total_opportunity_lost = s["dirac_total_lost"]
        t.groky.global_fear = s["groky_fear"]
        t.groky.stasis_active = s["groky_stasis_active"]
        t.groky.stasis_cycles = s["groky_stasis_cycles"]
        t.groky.fear_history = list(s["groky_history"])
        t.groky.apathy_warnings = list(s["groky_warnings"])
        t.banach.phase = s["banach_phase"]
        t.banach.saturation = s["banach_saturation"]
        t.banach.spheres = list(s["banach_spheres"])
        t.banach.total_memory_capacity = s["banach_capacity"]
        t.banach.divisions_count = s["banach_divisions"]
        t.banach.resonance_field = list(s["banach_resonance"])
        t.shadow.shadow_processes = dict(s["shadow_processes"])
        t.shadow.fuga_history = list(s["shadow_history"])

    def test_default_constructor_resolves_singleton(self):
        adapter = TrinityFugaTickAdapter()
        before = self._t.tick_count
        res = adapter.tick(_make_ctx())
        self.assertEqual(res.source, "trinity-fuga")
        self.assertEqual(self._t.tick_count, before + 1)


if __name__ == "__main__":
    unittest.main()
