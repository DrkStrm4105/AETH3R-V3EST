"""
tests/test_tick_validator.py — UnifiedTick C2.1
================================================

Cubre las 9 invariantes del validator + meta-invariantes del manifiesto
C2.X (no muta, no ejecuta, puro) + sanity con 3 adapters reales C1.
"""

from __future__ import annotations

import unittest
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional
from unittest.mock import patch

from aeth3r_core.tick.protocol import (
    TickContext,
    TickResult,
    TickSource,
)
from aeth3r_core.tick.validator import (
    CANONICAL_SIDE_EFFECT_VERBS,
    ValidationReport,
    validate_tick_result,
)


# ─── Helpers de test ────────────────────────────────────────────────


class _FakeSource:
    """Mínimo TickSource para tests aislados."""

    def __init__(
        self,
        name: str = "fake",
        dimension: str = "test_dim",
        deterministic: bool = False,
        is_observer: bool = False,
    ) -> None:
        self.name = name
        self.dimension = dimension
        self.deterministic = deterministic
        self.is_observer = is_observer

    def tick(self, ctx: TickContext) -> TickResult:
        return _make_result(self.name)

    def current_phase(self) -> Optional[str]:
        return None

    def supports_dry_run(self) -> bool:
        return True


def _make_result(
    source: str = "fake",
    state_delta: Optional[Dict[str, Any]] = None,
    side_effects: Optional[List[str]] = None,
    measurement: Optional[Dict[str, float]] = None,
    warnings: Optional[List[str]] = None,
    errors: Optional[List[str]] = None,
    events: Optional[List[Dict]] = None,
    tick_id: str = "tk_001",
    duration_ms: float = 1.0,
    correlation_id: Optional[str] = None,
    deterministic: bool = False,
    phase_before: Optional[str] = None,
    phase_after: Optional[str] = None,
) -> TickResult:
    return TickResult(
        source=source,
        phase_before=phase_before,
        phase_after=phase_after,
        state_delta=state_delta if state_delta is not None else {},
        events=events if events is not None else [],
        warnings=warnings if warnings is not None else [],
        errors=errors if errors is not None else [],
        duration_ms=duration_ms,
        deterministic=deterministic,
        tick_id=tick_id,
        correlation_id=correlation_id,
        side_effects=side_effects if side_effects is not None else [],
        measurement=measurement if measurement is not None else {},
    )


# ─── §1 ValidationReport contract ───────────────────────────────────


class TestValidationReport(unittest.TestCase):
    def test_report_is_frozen(self):
        r = ValidationReport(valid=True)
        with self.assertRaises(Exception):
            r.valid = False  # type: ignore[misc]

    def test_report_truthy_when_valid(self):
        self.assertTrue(bool(ValidationReport(valid=True)))
        self.assertFalse(bool(ValidationReport(valid=False, errors=("x",))))

    def test_canonical_verbs_constant(self):
        self.assertIn("mutated", CANONICAL_SIDE_EFFECT_VERBS)
        self.assertIn("appended", CANONICAL_SIDE_EFFECT_VERBS)
        self.assertIn("read", CANONICAL_SIDE_EFFECT_VERBS)
        # Frozen — no se puede mutar.
        with self.assertRaises(AttributeError):
            CANONICAL_SIDE_EFFECT_VERBS.add("invented")  # type: ignore


# ─── #1 Source identity ─────────────────────────────────────────────


class TestSourceIdentity(unittest.TestCase):
    def test_matching_source_passes(self):
        src = _FakeSource("alpha")
        res = _make_result(source="alpha")
        self.assertTrue(validate_tick_result(src, res).valid)

    def test_source_mismatch_fails(self):
        src = _FakeSource("alpha")
        res = _make_result(source="beta")
        rep = validate_tick_result(src, res)
        self.assertFalse(rep.valid)
        self.assertTrue(any("source_identity_mismatch" in e
                            for e in rep.errors))


# ─── #2 Observer invariant ──────────────────────────────────────────


class TestObserverInvariant(unittest.TestCase):
    def test_observer_clean_passes(self):
        src = _FakeSource("obs", is_observer=True)
        res = _make_result(source="obs")
        self.assertTrue(validate_tick_result(src, res).valid)

    def test_observer_with_state_delta_fails(self):
        src = _FakeSource("obs", is_observer=True)
        res = _make_result(source="obs", state_delta={"k": 1})
        rep = validate_tick_result(src, res)
        self.assertFalse(rep.valid)
        self.assertTrue(any("observer_invariant_violated" in e
                            for e in rep.errors))

    def test_observer_with_side_effects_fails(self):
        src = _FakeSource("obs", is_observer=True)
        res = _make_result(
            source="obs", side_effects=["mutated: x.y"])
        rep = validate_tick_result(src, res)
        self.assertFalse(rep.valid)
        self.assertTrue(any("observer_invariant_violated" in e
                            for e in rep.errors))


# ─── #3 Mutator honesty ─────────────────────────────────────────────


class TestMutatorHonesty(unittest.TestCase):
    def test_mutator_silent_emits_warning(self):
        src = _FakeSource("mut", is_observer=False)
        res = _make_result(source="mut")  # nada de nada
        rep = validate_tick_result(src, res)
        self.assertTrue(rep.valid)  # warning, no error
        self.assertTrue(any(
            "mutator_without_delta_side_effect_or_warning" in w
            for w in rep.warnings))

    def test_mutator_with_delta_no_warning(self):
        src = _FakeSource("mut", is_observer=False)
        res = _make_result(source="mut", state_delta={"k": 1},
                           side_effects=["mutated: x.y"])
        rep = validate_tick_result(src, res)
        self.assertFalse(any(
            "mutator_without" in w for w in rep.warnings))

    def test_mutator_with_explicit_warning_no_silent_warning(self):
        src = _FakeSource("mut", is_observer=False)
        res = _make_result(source="mut", warnings=["dry_run_skipped"])
        rep = validate_tick_result(src, res)
        self.assertFalse(any(
            "mutator_without" in w for w in rep.warnings))


# ─── #4 Canonical side-effect verbs ─────────────────────────────────


class TestSideEffectsVerbs(unittest.TestCase):
    def test_canonical_verbs_pass(self):
        src = _FakeSource("s")
        res = _make_result(source="s", side_effects=[
            "mutated: wallet.balance",
            "appended: crystal_log.entries",
            "triggered: klein.spillover",
            "emitted: bus.event",
            "persisted: db.row",
            "redistributed: nexus.energy",
            "invoked: heartbeat.organ",
            "pruned: cache.old",
            "read: ledger.snapshot",
        ])
        rep = validate_tick_result(src, res)
        self.assertTrue(rep.valid, msg=str(rep.errors))

    def test_unknown_verb_fails(self):
        src = _FakeSource("s")
        res = _make_result(source="s",
                           side_effects=["fabricated: x.y"])
        rep = validate_tick_result(src, res)
        self.assertFalse(rep.valid)
        self.assertTrue(any("unknown_verb" in e for e in rep.errors))

    def test_format_no_colon_fails(self):
        src = _FakeSource("s")
        res = _make_result(source="s",
                           side_effects=["just_a_word"])
        rep = validate_tick_result(src, res)
        self.assertFalse(rep.valid)
        self.assertTrue(any("format_invalid" in e for e in rep.errors))

    def test_empty_target_fails(self):
        src = _FakeSource("s")
        res = _make_result(source="s", side_effects=["mutated: "])
        rep = validate_tick_result(src, res)
        self.assertFalse(rep.valid)
        self.assertTrue(any("empty_target" in e for e in rep.errors))

    def test_empty_verb_fails(self):
        src = _FakeSource("s")
        res = _make_result(source="s", side_effects=[": x.y"])
        rep = validate_tick_result(src, res)
        self.assertFalse(rep.valid)
        self.assertTrue(any("empty_verb" in e for e in rep.errors))

    def test_non_namespaced_target_warns_not_errors(self):
        """Decisión C2.1: 'klein_spillover' (sin punto) → warning, no error."""
        src = _FakeSource("s")
        res = _make_result(source="s",
                           side_effects=["triggered: klein_spillover"])
        rep = validate_tick_result(src, res)
        self.assertTrue(rep.valid)  # warning, no error
        self.assertTrue(any("non_namespaced_target" in w
                            for w in rep.warnings))

    def test_side_effects_not_list_fails(self):
        src = _FakeSource("s")
        # Hay que usar object.__setattr__ porque TickResult es frozen.
        res = _make_result(source="s")
        object.__setattr__(res, "side_effects", "not a list")
        rep = validate_tick_result(src, res)
        self.assertFalse(rep.valid)
        self.assertTrue(any("side_effects_not_list" in e
                            for e in rep.errors))

    def test_side_effect_non_string_fails(self):
        src = _FakeSource("s")
        res = _make_result(source="s", side_effects=[123])  # type: ignore
        rep = validate_tick_result(src, res)
        self.assertFalse(rep.valid)


# ─── #5 Phase domain ────────────────────────────────────────────────


class TestPhaseDomain(unittest.TestCase):
    def test_both_none_passes(self):
        src = _FakeSource("s")
        res = _make_result(source="s")
        self.assertTrue(validate_tick_result(src, res).valid)

    def test_both_str_passes(self):
        src = _FakeSource("s")
        res = _make_result(source="s",
                           phase_before="A", phase_after="B")
        self.assertTrue(validate_tick_result(src, res).valid)

    def test_mixed_none_str_warns(self):
        src = _FakeSource("s")
        res = _make_result(source="s",
                           phase_before=None, phase_after="B")
        rep = validate_tick_result(src, res)
        self.assertTrue(rep.valid)
        self.assertTrue(any("phase_domain_mixed" in w
                            for w in rep.warnings))

    def test_invalid_type_fails(self):
        src = _FakeSource("s")
        res = _make_result(source="s")
        object.__setattr__(res, "phase_before", 42)
        rep = validate_tick_result(src, res)
        self.assertFalse(rep.valid)
        self.assertTrue(any("phase_domain_invalid" in e
                            for e in rep.errors))


# ─── #6 Branch events experimental ──────────────────────────────────


class TestBranchEvents(unittest.TestCase):
    def test_valid_branch_events_passes(self):
        src = _FakeSource("s", is_observer=False)
        res = _make_result(
            source="s",
            state_delta={"__branch_events__": [
                {"type": "BIFURCATION", "branch_id": "b1", "selected": True},
                {"type": "MERGE", "branch_id": "b2"},
            ]},
        )
        self.assertTrue(validate_tick_result(src, res).valid)

    def test_empty_branch_events_passes(self):
        src = _FakeSource("s", is_observer=False)
        res = _make_result(source="s",
                           state_delta={"__branch_events__": []})
        self.assertTrue(validate_tick_result(src, res).valid)

    def test_branch_events_not_list_fails(self):
        src = _FakeSource("s", is_observer=False)
        res = _make_result(source="s",
                           state_delta={"__branch_events__": "nope"})
        rep = validate_tick_result(src, res)
        self.assertFalse(rep.valid)
        self.assertTrue(any("branch_events_not_list" in e
                            for e in rep.errors))

    def test_branch_events_item_not_dict_fails(self):
        src = _FakeSource("s", is_observer=False)
        res = _make_result(source="s",
                           state_delta={"__branch_events__": ["bad"]})
        rep = validate_tick_result(src, res)
        self.assertFalse(rep.valid)
        self.assertTrue(any("not_dict" in e for e in rep.errors))

    def test_branch_events_non_json_payload_documented_as_passing(self):
        """Code review C2.1 §3: validación profunda de JSON-serialization
        está DIFERIDA a C2.4 causal trace. Hoy un payload con tipos no
        serializables (ej: set, datetime, función) PASA la validación
        estructural. Este test documenta explícitamente ese
        comportamiento esperado para que el día que cambie sea visible.
        """
        import datetime as _dt
        src = _FakeSource("s", is_observer=False)
        res = _make_result(
            source="s",
            state_delta={"__branch_events__": [
                {"type": "BIFURCATION", "ts": _dt.datetime.now(),
                 "labels": {"a", "b"}},
            ]},
        )
        rep = validate_tick_result(src, res)
        self.assertTrue(rep.valid,
                        msg="C2.1 NO valida JSON-serialization profunda; "
                            "si esto cambia, mover el test a "
                            "TestBranchEventsDeep en C2.4")

    def test_branch_events_callable_payload_documented_as_passing(self):
        """Code review C2.1 §3: callable como valor TAMBIÉN pasa hoy.
        Documentado para revisión en C2.4."""
        src = _FakeSource("s", is_observer=False)
        res = _make_result(
            source="s",
            state_delta={"__branch_events__": [
                {"type": "MERGE", "callback": lambda x: x},
            ]},
        )
        rep = validate_tick_result(src, res)
        self.assertTrue(rep.valid,
                        msg="C2.1 NO valida JSON-serialization; "
                            "endurecer en C2.4")

    def test_branch_events_missing_type_fails(self):
        src = _FakeSource("s", is_observer=False)
        res = _make_result(
            source="s",
            state_delta={"__branch_events__": [{"branch_id": "x"}]},
        )
        rep = validate_tick_result(src, res)
        self.assertFalse(rep.valid)
        self.assertTrue(any("missing_type" in e for e in rep.errors))


# ─── #7 Measurement ─────────────────────────────────────────────────


class TestMeasurement(unittest.TestCase):
    def test_numeric_passes(self):
        src = _FakeSource("s")
        res = _make_result(source="s", measurement={"x": 1.0, "y": 42})
        self.assertTrue(validate_tick_result(src, res).valid)

    def test_bool_accepted_as_numeric(self):
        src = _FakeSource("s")
        res = _make_result(source="s", measurement={"flag": True})  # type: ignore
        rep = validate_tick_result(src, res)
        self.assertTrue(rep.valid)
        self.assertFalse(any("non_numeric" in w for w in rep.warnings))

    def test_non_numeric_warns(self):
        src = _FakeSource("s")
        res = _make_result(source="s", measurement={"x": "string"})  # type: ignore
        rep = validate_tick_result(src, res)
        self.assertTrue(rep.valid)  # warning, no error
        self.assertTrue(any("non_numeric" in w for w in rep.warnings))

    def test_complex_warns(self):
        src = _FakeSource("s")
        res = _make_result(source="s", measurement={"z": complex(1, 2)})  # type: ignore
        rep = validate_tick_result(src, res)
        self.assertTrue(any("non_numeric" in w for w in rep.warnings))

    def test_not_dict_fails(self):
        src = _FakeSource("s")
        res = _make_result(source="s")
        object.__setattr__(res, "measurement", [1, 2, 3])
        rep = validate_tick_result(src, res)
        self.assertFalse(rep.valid)
        self.assertTrue(any("measurement_not_dict" in e
                            for e in rep.errors))


# ─── #8 Determinism ─────────────────────────────────────────────────


class TestDeterminism(unittest.TestCase):
    def test_det_source_det_result_passes(self):
        src = _FakeSource("s", deterministic=True)
        res = _make_result(source="s", deterministic=True)
        self.assertTrue(validate_tick_result(src, res).valid)

    def test_det_source_nondet_result_fails(self):
        src = _FakeSource("s", deterministic=True)
        res = _make_result(source="s", deterministic=False)
        rep = validate_tick_result(src, res)
        self.assertFalse(rep.valid)
        self.assertTrue(any("determinism_contradiction" in e
                            for e in rep.errors))

    def test_nondet_source_det_result_fails(self):
        src = _FakeSource("s", deterministic=False)
        res = _make_result(source="s", deterministic=True)
        rep = validate_tick_result(src, res)
        self.assertFalse(rep.valid)
        self.assertTrue(any("determinism_overclaim" in e
                            for e in rep.errors))

    def test_det_source_with_random_warning_fails(self):
        src = _FakeSource("s", deterministic=True)
        res = _make_result(source="s", deterministic=True,
                           warnings=["used random.uniform"])
        rep = validate_tick_result(src, res)
        self.assertFalse(rep.valid)

    def test_det_source_with_timestamp_dep_warning_fails(self):
        src = _FakeSource("s", deterministic=True)
        res = _make_result(source="s", deterministic=True,
                           warnings=["timestamp_dependency detected"])
        rep = validate_tick_result(src, res)
        self.assertFalse(rep.valid)

    def test_det_source_with_innocuous_time_substring_passes(self):
        """Code review C2.1 §1: 'tick_time_recorded' NO debe disparar
        falso positivo de no-determinismo (substring 'time' sin word
        boundary). Antes del fix con regex \\b, esto rompía.
        """
        src = _FakeSource("s", deterministic=True)
        res = _make_result(source="s", deterministic=True,
                           warnings=["tick_time_recorded",
                                     "phase_time_metric=12"])
        rep = validate_tick_result(src, res)
        self.assertTrue(rep.valid,
                        msg=f"falso positivo: {rep.errors}")

    def test_det_source_with_explicit_random_word_fails(self):
        src = _FakeSource("s", deterministic=True)
        res = _make_result(source="s", deterministic=True,
                           warnings=["used random.uniform sampling"])
        rep = validate_tick_result(src, res)
        self.assertFalse(rep.valid)


# ─── #9 Required trace fields ───────────────────────────────────────


class TestRequiredTraceFields(unittest.TestCase):
    def test_empty_tick_id_fails(self):
        src = _FakeSource("s")
        res = _make_result(source="s", tick_id="")
        rep = validate_tick_result(src, res)
        self.assertFalse(rep.valid)
        self.assertTrue(any("tick_id_invalid" in e for e in rep.errors))

    def test_negative_duration_fails(self):
        src = _FakeSource("s")
        res = _make_result(source="s", duration_ms=-1.0)
        rep = validate_tick_result(src, res)
        self.assertFalse(rep.valid)
        self.assertTrue(any("duration_ms_negative" in e
                            for e in rep.errors))

    def test_correlation_id_none_passes(self):
        src = _FakeSource("s")
        res = _make_result(source="s", correlation_id=None)
        self.assertTrue(validate_tick_result(src, res).valid)

    def test_correlation_id_non_string_fails(self):
        src = _FakeSource("s")
        res = _make_result(source="s")
        object.__setattr__(res, "correlation_id", 123)
        rep = validate_tick_result(src, res)
        self.assertFalse(rep.valid)
        self.assertTrue(any("correlation_id_invalid" in e
                            for e in rep.errors))

    def test_events_not_list_fails(self):
        src = _FakeSource("s")
        res = _make_result(source="s")
        object.__setattr__(res, "events", "nope")
        rep = validate_tick_result(src, res)
        self.assertFalse(rep.valid)
        self.assertTrue(any("events_not_list" in e for e in rep.errors))

    def test_warnings_non_string_fails(self):
        src = _FakeSource("s")
        res = _make_result(source="s")
        object.__setattr__(res, "warnings", [1, 2])
        rep = validate_tick_result(src, res)
        self.assertFalse(rep.valid)
        self.assertTrue(any("warnings[" in e for e in rep.errors))

    def test_errors_non_string_fails(self):
        src = _FakeSource("s")
        res = _make_result(source="s")
        object.__setattr__(res, "errors", [1, 2])
        rep = validate_tick_result(src, res)
        self.assertFalse(rep.valid)
        self.assertTrue(any("errors[" in e for e in rep.errors))


# ─── Meta-invariantes (manifiesto C2.X) ─────────────────────────────


class TestValidatorPurity(unittest.TestCase):
    """El validator NO ejecuta tick(), NO muta result, NO muta source."""

    def test_validator_does_not_call_source_tick(self):
        src = _FakeSource("s")
        with patch.object(_FakeSource, "tick", autospec=True) as mock_tick:
            res = _make_result(source="s")
            validate_tick_result(src, res)
            mock_tick.assert_not_called()

    def test_validator_does_not_mutate_result(self):
        src = _FakeSource("s")
        res = _make_result(
            source="s", state_delta={"k": 1},
            side_effects=["mutated: x.y"], measurement={"m": 1.0},
            warnings=["w"], events=[{"e": 1}],
        )
        snapshot_state = dict(res.state_delta)
        snapshot_se = list(res.side_effects)
        snapshot_meas = dict(res.measurement)
        snapshot_warn = list(res.warnings)
        snapshot_events = [dict(e) for e in res.events]
        validate_tick_result(src, res)
        self.assertEqual(res.state_delta, snapshot_state)
        self.assertEqual(list(res.side_effects), snapshot_se)
        self.assertEqual(dict(res.measurement), snapshot_meas)
        self.assertEqual(list(res.warnings), snapshot_warn)
        self.assertEqual([dict(e) for e in res.events], snapshot_events)

    def test_validator_does_not_mutate_source(self):
        src = _FakeSource("s", deterministic=True, is_observer=False)
        snapshot = (src.name, src.dimension, src.deterministic,
                    src.is_observer)
        res = _make_result(source="s", deterministic=True)
        validate_tick_result(src, res)
        self.assertEqual(
            (src.name, src.dimension, src.deterministic,
             src.is_observer),
            snapshot,
        )

    def test_validator_is_pure_same_input_same_output(self):
        src = _FakeSource("s")
        res = _make_result(source="s",
                           side_effects=["mutated: x.y"])
        r1 = validate_tick_result(src, res)
        r2 = validate_tick_result(src, res)
        self.assertEqual(r1.valid, r2.valid)
        self.assertEqual(r1.errors, r2.errors)
        self.assertEqual(r1.warnings, r2.warnings)


class TestImportHygiene(unittest.TestCase):
    """Validator NO debe arrastrar Flask/DB/sockets/numpy/adapters."""

    def test_validator_module_source_only_imports_protocol_and_stdlib(self):
        import ast
        import aeth3r_core.tick.validator as val_mod
        with open(val_mod.__file__) as f:
            tree = ast.parse(f.read())
        allowed_prefixes = (
            "numbers",
            "re",
            "dataclasses",
            "typing",
            "aeth3r_core.tick.protocol",
            "aeth3r_core.tick.measurement",  # C2.2.5: catálogo puro consumido por validator.
            "__future__",
        )
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    self.assertTrue(
                        alias.name.startswith(allowed_prefixes),
                        f"validator.py imports forbidden module: "
                        f"{alias.name}"
                    )
            elif isinstance(node, ast.ImportFrom):
                mod = node.module or ""
                self.assertTrue(
                    mod.startswith(allowed_prefixes),
                    f"validator.py imports from forbidden: {mod}"
                )

    def test_validator_module_no_top_level_heavy_refs(self):
        import aeth3r_core.tick.validator as val_mod
        for name in ["flask", "Flask", "SocketIO", "psycopg2", "numpy"]:
            self.assertFalse(
                hasattr(val_mod, name),
                f"validator.py leaked top-level reference to {name}",
            )


# ─── Sanity con adapters reales C1 ──────────────────────────────────


class TestRealAdapters(unittest.TestCase):
    """Validar TickResult de 3 adapters reales sin modificarlos."""

    def _ctx(self, source: str) -> TickContext:
        return TickContext(
            tick_id=f"tk_{source}_001",
            timestamp=datetime.now(timezone.utc),
            source=source,
            phase=None,
            dry_run=False,
        )

    def test_validate_wallet_adapter_result(self):
        from aeth3r_core.tick.adapters.wallet import WalletTickAdapter
        from aeth3r_core.fractal_wallet import FractalWallet

        wallet = FractalWallet()
        adapter = WalletTickAdapter(wallet)
        ctx = self._ctx("wallet")
        res = adapter.tick(ctx)
        rep = validate_tick_result(adapter, res)
        self.assertTrue(rep.valid,
                        msg=f"errors={rep.errors} warnings={rep.warnings}")

    def test_validate_kronos_adapter_result(self):
        from aeth3r_core.tick.adapters.kronos import KronosTickAdapter
        adapter = KronosTickAdapter()
        # is_observer=False (anomalía documentada).
        self.assertFalse(adapter.is_observer)
        ctx = self._ctx("kronos")
        res = adapter.tick(ctx)
        rep = validate_tick_result(adapter, res)
        self.assertTrue(rep.valid,
                        msg=f"errors={rep.errors} warnings={rep.warnings}")

    def test_validate_trinity_fuga_with_branch_events(self):
        from aeth3r_core.tick.adapters.trinity_fuga import (
            TrinityFugaTickAdapter,
        )
        adapter = TrinityFugaTickAdapter()
        ctx = TickContext(
            tick_id="tk_trinity_001",
            timestamp=datetime.now(timezone.utc),
            source="trinity-fuga",
            phase=None,
            dry_run=False,
            inputs={"memory_usage": 0.6},
        )
        res = adapter.tick(ctx)
        rep = validate_tick_result(adapter, res)
        # Debe contener __branch_events__ (la lista puede ser vacía
        # según el path, lo importante es que la VALIDACIÓN pase).
        self.assertIn("__branch_events__", res.state_delta)
        self.assertTrue(rep.valid,
                        msg=f"errors={rep.errors} warnings={rep.warnings}")


if __name__ == "__main__":
    unittest.main()
