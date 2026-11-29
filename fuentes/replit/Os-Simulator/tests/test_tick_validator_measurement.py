"""
tests/test_tick_validator_measurement.py — UnifiedTick C2.2.5
=============================================================

Validator scalar enforcement: extiende `aeth3r_core.tick.validator`
para consumir el catálogo canónico de `aeth3r_core.tick.measurement`
(C2.2.1) sin duplicar lógica.

Cubre:
  - Warnings por claves no canónicas.
  - Warning por falta de `physical_cost_*`.
  - ERROR por `health_metric` escalar (anti-Goodhart C2.2.3).
  - Warning por componente health no canónico.
  - Validación de `state_delta["__measurement_structured__"]`.
  - Pureza: validator no muta, no importa Flask/DB/sockets.
  - Sanity con 3 adapters reales C1 (wallet/kronos/trinity_fuga).
"""

from __future__ import annotations

import copy
import sys
import unittest
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional

from aeth3r_core.tick.protocol import TickContext, TickResult, TickSource
from aeth3r_core.tick.validator import validate_tick_result
from aeth3r_core.tick import measurement as measurement_mod


def _real_ctx(source: str, **inputs) -> TickContext:
    return TickContext(
        tick_id=f"tk_{source}_001",
        timestamp=datetime.now(timezone.utc),
        source=source,
        phase=None,
        dry_run=False,
        inputs=inputs or {},
    )


# ─── Helpers (alineados con tests/test_tick_validator.py) ───────────


class _FakeSource:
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
        raise NotImplementedError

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
    deterministic: bool = False,
) -> TickResult:
    return TickResult(
        source=source,
        phase_before=None,
        phase_after=None,
        state_delta=state_delta if state_delta is not None else {},
        events=events if events is not None else [],
        warnings=warnings if warnings is not None else [],
        errors=errors if errors is not None else [],
        duration_ms=duration_ms,
        deterministic=deterministic,
        tick_id=tick_id,
        correlation_id=None,
        side_effects=side_effects if side_effects is not None else [],
        measurement=measurement if measurement is not None else {},
    )


# ─── §1 Validator consume catalog (no duplica) ──────────────────────


class TestCatalogConsumption(unittest.TestCase):
    """Test 1: validator importa measurement catalog."""

    def test_validator_imports_measurement_module(self):
        import aeth3r_core.tick.validator as v
        # Debe haber importado los símbolos del catálogo (no redefinidos).
        self.assertIs(v.HEALTH_VECTOR_KEYS, measurement_mod.HEALTH_VECTOR_KEYS)
        self.assertIs(
            v.unknown_measurement_keys, measurement_mod.unknown_measurement_keys
        )
        self.assertIs(
            v.is_canonical_measurement_key,
            measurement_mod.is_canonical_measurement_key,
        )

    def test_validator_does_not_redefine_canonical_keys(self):
        """validator.py no debe declarar su propio set de claves."""
        import aeth3r_core.tick.validator as v
        # No hay constantes locales tipo "MEASUREMENT_CANONICAL_KEYS"
        # que dupliquen ALL_CANONICAL_KEYS.
        forbidden = ["MEASUREMENT_CANONICAL_KEYS", "CANONICAL_KEYS"]
        for name in forbidden:
            self.assertFalse(
                hasattr(v, name),
                f"validator.py NO debe declarar '{name}' (usar catálogo)"
            )


# ─── §2-5 Reglas escalares ──────────────────────────────────────────


class TestCanonicalKeyWarnings(unittest.TestCase):
    """Tests 2-3: claves canónicas pasan; no canónicas → warning."""

    def test_canonical_measurement_no_key_warnings(self):
        src = _FakeSource("alpha", deterministic=False)
        res = _make_result(
            source="alpha",
            measurement={
                "physical_cost_kwh": 0.001,
                "health_stability": 0.9,
                "tick": 5.0,
            },
            side_effects=["mutated: alpha.state"],
            state_delta={"x": 1},
        )
        rep = validate_tick_result(src, res)
        self.assertTrue(rep.valid, f"errors: {rep.errors}")
        # No warning de non_canonical_measurement_key
        bad = [w for w in rep.warnings if "non_canonical_measurement_key" in w]
        self.assertEqual(bad, [])

    def test_unknown_key_emits_warning_not_error(self):
        src = _FakeSource("alpha")
        res = _make_result(
            source="alpha",
            measurement={
                "physical_cost_kwh": 0.001,
                "wallet_klein_spillover": 0.1,  # no canónica
            },
            side_effects=["mutated: alpha.state"],
            state_delta={"x": 1},
        )
        rep = validate_tick_result(src, res)
        self.assertTrue(rep.valid, f"errors: {rep.errors}")
        self.assertTrue(
            any("non_canonical_measurement_key:wallet_klein_spillover" in w
                for w in rep.warnings),
            f"expected non_canonical_measurement_key warning, got {rep.warnings}"
        )


class TestPhysicalCostRule(unittest.TestCase):
    """Tests 4-5: physical_cost_* presence."""

    def test_missing_physical_cost_emits_warning(self):
        src = _FakeSource("alpha")
        res = _make_result(
            source="alpha",
            measurement={"tick": 5.0, "health_stability": 0.9},
            side_effects=["mutated: alpha.state"],
            state_delta={"x": 1},
        )
        rep = validate_tick_result(src, res)
        self.assertTrue(rep.valid, f"errors: {rep.errors}")
        self.assertIn(
            "missing_physical_cost_measurement "
            "(every computation has physical cost; C1 adapters tolerated)",
            rep.warnings,
        )

    def test_physical_cost_kwh_satisfies_rule(self):
        src = _FakeSource("alpha")
        res = _make_result(
            source="alpha",
            measurement={"physical_cost_kwh": 0.001},
            side_effects=["mutated: alpha.state"],
            state_delta={"x": 1},
        )
        rep = validate_tick_result(src, res)
        self.assertTrue(rep.valid)
        self.assertNotIn(
            "missing_physical_cost_measurement "
            "(every computation has physical cost; C1 adapters tolerated)",
            rep.warnings,
        )

    def test_any_physical_cost_variant_satisfies_rule(self):
        for key in ("physical_cost_compute_ms", "physical_cost_memory_mb",
                    "physical_cost_io_ops"):
            with self.subTest(key=key):
                src = _FakeSource("alpha")
                res = _make_result(
                    source="alpha",
                    measurement={key: 1.0},
                    side_effects=["mutated: alpha.state"],
                    state_delta={"x": 1},
                )
                rep = validate_tick_result(src, res)
                missing = [w for w in rep.warnings
                           if w.startswith("missing_physical_cost_measurement")]
                self.assertEqual(missing, [])


class TestHealthRules(unittest.TestCase):
    """Tests 6-8: health_metric scalar prohibido + components."""

    def test_health_metric_scalar_is_error(self):
        src = _FakeSource("alpha")
        res = _make_result(
            source="alpha",
            measurement={
                "physical_cost_kwh": 0.001,
                "health_metric": 0.95,  # ¡prohibido!
            },
            side_effects=["mutated: alpha.state"],
            state_delta={"x": 1},
        )
        rep = validate_tick_result(src, res)
        self.assertFalse(rep.valid)
        self.assertTrue(
            any("forbidden_scalar_health_metric" in e for e in rep.errors),
            f"expected forbidden_scalar_health_metric, got {rep.errors}"
        )

    def test_health_stability_passes(self):
        src = _FakeSource("alpha")
        res = _make_result(
            source="alpha",
            measurement={
                "physical_cost_kwh": 0.001,
                "health_stability": 0.9,
            },
            side_effects=["mutated: alpha.state"],
            state_delta={"x": 1},
        )
        rep = validate_tick_result(src, res)
        self.assertTrue(rep.valid, f"errors: {rep.errors}")

    def test_unknown_health_component_emits_specific_warning(self):
        src = _FakeSource("alpha")
        res = _make_result(
            source="alpha",
            measurement={
                "physical_cost_kwh": 0.001,
                "health_fake_component": 0.5,
            },
            side_effects=["mutated: alpha.state"],
            state_delta={"x": 1},
        )
        rep = validate_tick_result(src, res)
        self.assertTrue(rep.valid, f"errors: {rep.errors}")
        self.assertTrue(
            any("non_canonical_health_component:health_fake_component" in w
                for w in rep.warnings),
            f"expected non_canonical_health_component warning, got {rep.warnings}"
        )
        # Y NO debe emitirse el warning genérico para esa misma clave
        self.assertFalse(
            any("non_canonical_measurement_key:health_fake_component" in w
                for w in rep.warnings),
            "duplicate generic warning for health_* key"
        )


# ─── §6 measurement_structured experimental ─────────────────────────


class TestMeasurementStructured(unittest.TestCase):
    """Tests 9-15: __measurement_structured__ shape."""

    def _src(self):
        return _FakeSource("alpha")

    def _base_state_delta_with_ms(self, ms_value):
        return {"x": 1, "__measurement_structured__": ms_value}

    def test_valid_structured_dict_passes(self):
        # C2.2.2: subkey debe estar en STRUCTURED_SUBKEYS
        # (health_metric / transformation_evidence / transition_semantics).
        # `economic_value` ya NO es subkey valida; usamos transformation_evidence.
        res = _make_result(
            source="alpha",
            measurement={"physical_cost_kwh": 0.001},
            side_effects=["mutated: alpha.state"],
            state_delta=self._base_state_delta_with_ms({
                "transformation_evidence": {"capacity_delta": 0.1},
            }),
        )
        rep = validate_tick_result(self._src(), res)
        self.assertTrue(rep.valid, f"errors: {rep.errors}")

    def test_structured_not_dict_is_error(self):
        res = _make_result(
            source="alpha",
            measurement={"physical_cost_kwh": 0.001},
            side_effects=["mutated: alpha.state"],
            state_delta=self._base_state_delta_with_ms("not a dict"),
        )
        rep = validate_tick_result(self._src(), res)
        self.assertFalse(rep.valid)
        self.assertTrue(
            any("measurement_structured_not_dict" in e for e in rep.errors),
            f"errors: {rep.errors}"
        )

    def test_structured_empty_is_error(self):
        res = _make_result(
            source="alpha",
            measurement={"physical_cost_kwh": 0.001},
            side_effects=["mutated: alpha.state"],
            state_delta=self._base_state_delta_with_ms({}),
        )
        rep = validate_tick_result(self._src(), res)
        self.assertFalse(rep.valid)
        self.assertTrue(
            any("measurement_structured_empty" in e for e in rep.errors),
            f"errors: {rep.errors}"
        )

    def test_transformation_evidence_not_dict_is_error(self):
        res = _make_result(
            source="alpha",
            measurement={"physical_cost_kwh": 0.001},
            side_effects=["mutated: alpha.state"],
            state_delta=self._base_state_delta_with_ms({
                "transformation_evidence": "should be dict",
            }),
        )
        rep = validate_tick_result(self._src(), res)
        self.assertFalse(rep.valid)
        self.assertTrue(
            any("transformation_evidence_not_dict" in e for e in rep.errors),
            f"errors: {rep.errors}"
        )

    def test_structured_health_metric_numeric_is_error(self):
        res = _make_result(
            source="alpha",
            measurement={"physical_cost_kwh": 0.001},
            side_effects=["mutated: alpha.state"],
            state_delta=self._base_state_delta_with_ms({
                "health_metric": 0.95,  # número en vez de dict
            }),
        )
        rep = validate_tick_result(self._src(), res)
        self.assertFalse(rep.valid)
        self.assertTrue(
            any("health_metric_structured_not_dict" in e for e in rep.errors),
            f"errors: {rep.errors}"
        )

    def test_structured_health_metric_dict_valid_passes(self):
        res = _make_result(
            source="alpha",
            measurement={"physical_cost_kwh": 0.001},
            side_effects=["mutated: alpha.state"],
            state_delta=self._base_state_delta_with_ms({
                "health_metric": {
                    "health_stability": 0.9,
                    "health_resilience": 0.8,
                },
            }),
        )
        rep = validate_tick_result(self._src(), res)
        self.assertTrue(rep.valid, f"errors: {rep.errors}")

    def test_structured_health_unknown_component_warning(self):
        res = _make_result(
            source="alpha",
            measurement={"physical_cost_kwh": 0.001},
            side_effects=["mutated: alpha.state"],
            state_delta=self._base_state_delta_with_ms({
                "health_metric": {
                    "health_stability": 0.9,
                    "health_imaginary_axis": 0.5,
                },
            }),
        )
        rep = validate_tick_result(self._src(), res)
        self.assertTrue(rep.valid, f"errors: {rep.errors}")
        self.assertTrue(
            any("structured_health_unknown_component:health_imaginary_axis" in w
                for w in rep.warnings),
            f"warnings: {rep.warnings}"
        )


# ─── §16-17 Validator no muta ───────────────────────────────────────


class TestValidatorPurity(unittest.TestCase):
    """Tests 16-17: validator es puro, no muta input."""

    def test_validator_does_not_mutate_measurement(self):
        src = _FakeSource("alpha")
        original_meas = {
            "physical_cost_kwh": 0.001,
            "wallet_klein_spillover": 0.1,
            "health_stability": 0.9,
        }
        snapshot = copy.deepcopy(original_meas)
        res = _make_result(
            source="alpha",
            measurement=original_meas,
            side_effects=["mutated: alpha.state"],
            state_delta={"x": 1},
        )
        validate_tick_result(src, res)
        self.assertEqual(original_meas, snapshot,
                         "validator NO debe mutar measurement")

    def test_validator_does_not_mutate_state_delta(self):
        src = _FakeSource("alpha")
        sd = {
            "x": 1,
            "__measurement_structured__": {
                "health_metric": {"health_stability": 0.9},
                "transformation_evidence": {"evidence_type": "test_pass"},
            },
        }
        snapshot = copy.deepcopy(sd)
        res = _make_result(
            source="alpha",
            measurement={"physical_cost_kwh": 0.001},
            side_effects=["mutated: alpha.state"],
            state_delta=sd,
        )
        validate_tick_result(src, res)
        self.assertEqual(sd, snapshot,
                         "validator NO debe mutar state_delta")


# ─── §18-21 Sanity con adapters reales C1 ───────────────────────────


class TestRealAdaptersStillValid(unittest.TestCase):
    """Tests 18-21: regression check con adapters reales."""

    def test_c1_adapter_without_physical_cost_warns_not_errors(self):
        """Test 18: adapter C1 que no declara physical_cost solo recibe warning."""
        src = _FakeSource("legacy_adapter", deterministic=False)
        res = _make_result(
            source="legacy_adapter",
            measurement={"tick": 5.0, "phase_progress": 0.5},
            side_effects=["mutated: legacy.state"],
            state_delta={"x": 1},
        )
        rep = validate_tick_result(src, res)
        self.assertTrue(rep.valid,
                        f"adapter legacy NO debe romper, got errors: {rep.errors}")
        self.assertTrue(
            any("missing_physical_cost_measurement" in w for w in rep.warnings),
            f"esperado warning, got {rep.warnings}"
        )

    def test_wallet_adapter_still_valid(self):
        """Test 19: WalletTickAdapter sigue validando."""
        from aeth3r_core.tick.adapters.wallet import WalletTickAdapter
        from aeth3r_core.fractal_wallet import FractalWallet

        wallet = FractalWallet()
        adapter = WalletTickAdapter(wallet)
        result = adapter.tick(_real_ctx("wallet"))
        rep = validate_tick_result(adapter, result)
        self.assertTrue(
            rep.valid,
            f"WalletTickAdapter rompió validator C2.2.5: errors={rep.errors}"
        )

    def test_kronos_adapter_still_valid(self):
        """Test 20: KronosTickAdapter sigue validando."""
        from aeth3r_core.tick.adapters.kronos import KronosTickAdapter

        adapter = KronosTickAdapter()
        result = adapter.tick(_real_ctx("kronos"))
        rep = validate_tick_result(adapter, result)
        self.assertTrue(
            rep.valid,
            f"KronosTickAdapter rompió validator C2.2.5: errors={rep.errors}"
        )

    def test_trinity_fuga_adapter_with_branch_events_still_valid(self):
        """Test 21: TrinityFugaTickAdapter con __branch_events__ sigue validando."""
        from aeth3r_core.tick.adapters.trinity_fuga import TrinityFugaTickAdapter

        adapter = TrinityFugaTickAdapter()
        result = adapter.tick(_real_ctx("trinity-fuga", memory_usage=0.6))
        rep = validate_tick_result(adapter, result)
        self.assertTrue(
            rep.valid,
            f"TrinityFugaTickAdapter rompió validator C2.2.5: "
            f"errors={rep.errors} warnings={rep.warnings}"
        )
        # __branch_events__ debe seguir siendo válido (no toca C2.2.5).
        self.assertIn("__branch_events__", result.state_delta)


# ─── §Hardening: claves no-string no rompen validator ──────────────


class TestNonStringKeysHardening(unittest.TestCase):
    """Code review C2.2.5: validator no debe crashear con claves
    de tipo no-string en `measurement` (ya marcadas como error por
    `_check_measurement`; los nuevos checks deben tolerarlas)."""

    def test_mixed_type_keys_do_not_crash_validator(self):
        src = _FakeSource("alpha")
        # type: ignore[dict-item] — intencionalmente inválido.
        bad_meas: Dict[Any, float] = {
            1: 2.0,
            "physical_cost_kwh": 0.001,
            "wallet_klein_spillover": 0.1,
        }
        res = _make_result(
            source="alpha",
            measurement=bad_meas,  # type: ignore[arg-type]
            side_effects=["mutated: alpha.state"],
            state_delta={"x": 1},
        )
        # Debe devolver ValidationReport, NO lanzar excepción.
        rep = validate_tick_result(src, res)
        # measurement_key_not_string es un error de _check_measurement.
        self.assertFalse(rep.valid)
        self.assertTrue(
            any("measurement_key_not_string" in e for e in rep.errors),
            f"esperado measurement_key_not_string en errors, got {rep.errors}"
        )
        # Pero el warning de no-canónica para la clave string sigue saliendo.
        self.assertTrue(
            any("non_canonical_measurement_key:wallet_klein_spillover" in w
                for w in rep.warnings),
            f"warnings: {rep.warnings}"
        )

    def test_only_non_string_keys_does_not_explode_physical_cost_check(self):
        src = _FakeSource("alpha")
        # Solo claves no-string. _check_measurement marca error;
        # _check_measurement_canon NO debe crashear en startswith().
        bad_meas: Dict[Any, float] = {1: 2.0, 2: 3.0}
        res = _make_result(
            source="alpha",
            measurement=bad_meas,  # type: ignore[arg-type]
            side_effects=["mutated: alpha.state"],
            state_delta={"x": 1},
        )
        rep = validate_tick_result(src, res)  # NO debe lanzar.
        self.assertFalse(rep.valid)
        # Y debe haber detectado la falta de physical_cost (warning).
        self.assertTrue(
            any("missing_physical_cost_measurement" in w for w in rep.warnings),
            f"warnings: {rep.warnings}"
        )


# ─── §22 Pureza de imports ──────────────────────────────────────────


class TestValidatorImportPurity(unittest.TestCase):
    """Test 22: validator NO importa Flask/DB/sockets."""

    def test_validator_does_not_pull_runtime_deps(self):
        for mod_name in list(sys.modules):
            if mod_name == "aeth3r_core.tick.validator":
                del sys.modules[mod_name]
        before = set(sys.modules)
        import aeth3r_core.tick.validator  # noqa: F401
        after = set(sys.modules)
        new_modules = after - before

        forbidden = {"flask", "sqlalchemy", "psycopg2", "psycopg",
                     "socketio", "flask_socketio", "numpy"}
        leaked = forbidden & {m.split(".")[0] for m in new_modules}
        self.assertEqual(
            leaked, set(),
            f"validator.py debe ser puro; importó deps prohibidas: {leaked}"
        )


if __name__ == "__main__":
    unittest.main()
