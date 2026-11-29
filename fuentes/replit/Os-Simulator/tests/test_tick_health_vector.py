"""
tests/test_tick_health_vector.py — UnifiedTick C2.2.3
=====================================================

Health vector module: vector de 7 componentes en [0,1], anti-Goodhart
total. Sin escalar único, sin promedios, sin colapso.
"""

from __future__ import annotations

import ast
import copy
import math
import sys
import unittest
from typing import Any, Dict

from aeth3r_core.tick.health import (
    COMPONENT_ATTRS,
    FORBIDDEN_AGGREGATION_HELPERS,
    LOAD_COMPONENTS,
    RANGE_MAX,
    RANGE_MIN,
    HealthVector,
    HealthVectorValidationReport,
    available_components,
    is_complete_health_vector,
    missing_components,
    validate_health_vector,
)
from aeth3r_core.tick.measurement import HEALTH_VECTOR_KEYS


def _full_kwargs(**overrides):
    base = {
        "stability": 0.9,
        "resilience": 0.8,
        "recovery": 0.85,
        "stress": 0.2,
        "damage_reduction": 0.7,
        "functional_improvement": 0.6,
        "maintenance_cost": 0.3,
    }
    base.update(overrides)
    return base


def _full_measurement(**overrides):
    kwargs = _full_kwargs(**overrides)
    return {f"health_{k}": v for k, v in kwargs.items()}


# ─── §1 Import hygiene ──────────────────────────────────────────────


class TestImportHygiene(unittest.TestCase):
    def test_module_does_not_pull_runtime_deps(self):
        for mod_name in list(sys.modules):
            if mod_name == "aeth3r_core.tick.health":
                del sys.modules[mod_name]
        before = set(sys.modules)
        import aeth3r_core.tick.health  # noqa: F401
        after = set(sys.modules)
        new = after - before
        forbidden = {"flask", "sqlalchemy", "psycopg2", "psycopg",
                     "socketio", "flask_socketio", "numpy"}
        leaked = forbidden & {m.split(".")[0] for m in new}
        self.assertEqual(leaked, set(),
                         f"health.py debe ser puro; leaked={leaked}")

    def test_module_ast_only_allowed_imports(self):
        import aeth3r_core.tick.health as mod
        with open(mod.__file__) as f:
            tree = ast.parse(f.read())
        allowed = (
            "math", "numbers", "dataclasses", "typing", "__future__",
            "aeth3r_core.tick.measurement",
        )
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    self.assertTrue(
                        alias.name.startswith(allowed),
                        f"forbidden import: {alias.name}"
                    )
            elif isinstance(node, ast.ImportFrom):
                m = node.module or ""
                self.assertTrue(
                    m.startswith(allowed),
                    f"forbidden import-from: {m}"
                )


# ─── §2 HealthVector frozen ─────────────────────────────────────────


class TestHealthVectorFrozen(unittest.TestCase):
    def test_vector_is_frozen(self):
        v = HealthVector(**_full_kwargs())
        with self.assertRaises(Exception):
            v.stability = 0.0  # type: ignore[misc]

    def test_vector_does_not_mutate(self):
        v = HealthVector(**_full_kwargs())
        before = (v.stability, v.resilience, v.recovery, v.stress,
                  v.damage_reduction, v.functional_improvement,
                  v.maintenance_cost)
        v.to_measurement()
        after = (v.stability, v.resilience, v.recovery, v.stress,
                 v.damage_reduction, v.functional_improvement,
                 v.maintenance_cost)
        self.assertEqual(before, after)

    def test_report_is_frozen(self):
        r = HealthVectorValidationReport(valid=True)
        with self.assertRaises(Exception):
            r.valid = False  # type: ignore[misc]


# ─── §3 to_measurement / from_measurement round-trip ────────────────


class TestSerialization(unittest.TestCase):
    def test_to_measurement_emits_seven_canonical_keys(self):
        v = HealthVector(**_full_kwargs())
        m = v.to_measurement()
        self.assertEqual(set(m.keys()), set(HEALTH_VECTOR_KEYS))
        self.assertEqual(len(m), 7)
        # Todas las claves arrancan con health_
        for k in m:
            self.assertTrue(k.startswith("health_"))
        # Todos los valores son float
        for val in m.values():
            self.assertIsInstance(val, float)

    def test_from_measurement_round_trip(self):
        original = HealthVector(**_full_kwargs())
        m = original.to_measurement()
        rebuilt = HealthVector.from_measurement(m)
        self.assertEqual(original, rebuilt)

    def test_from_measurement_requires_all_seven(self):
        m = _full_measurement()
        v = HealthVector.from_measurement(m)
        # Sanity: construcción exitosa con dict completo.
        self.assertIsInstance(v, HealthVector)

    def test_from_measurement_fails_on_missing_component(self):
        m = _full_measurement()
        del m["health_recovery"]
        with self.assertRaises(ValueError) as ctx:
            HealthVector.from_measurement(m)
        self.assertIn("missing_health_components", str(ctx.exception))
        self.assertIn("health_recovery", str(ctx.exception))

    def test_from_measurement_fails_on_non_numeric(self):
        m = _full_measurement()
        m["health_stability"] = "high"  # type: ignore[assignment]
        with self.assertRaises(ValueError) as ctx:
            HealthVector.from_measurement(m)
        self.assertIn("component_not_numeric", str(ctx.exception))

    def test_from_measurement_fails_on_out_of_range(self):
        m = _full_measurement()
        m["health_stability"] = 1.5
        with self.assertRaises(ValueError) as ctx:
            HealthVector.from_measurement(m)
        self.assertIn("component_out_of_range", str(ctx.exception))

    def test_from_measurement_fails_on_negative(self):
        m = _full_measurement()
        m["health_stress"] = -0.1
        with self.assertRaises(ValueError) as ctx:
            HealthVector.from_measurement(m)
        self.assertIn("component_out_of_range", str(ctx.exception))

    def test_from_measurement_rejects_health_metric_scalar(self):
        m = _full_measurement()
        m["health_metric"] = 0.95
        with self.assertRaises(ValueError) as ctx:
            HealthVector.from_measurement(m)
        self.assertIn("forbidden_scalar_health_metric", str(ctx.exception))

    def test_from_measurement_rejects_non_mapping(self):
        with self.assertRaises(TypeError):
            HealthVector.from_measurement([0.9] * 7)  # type: ignore[arg-type]

    def test_from_measurement_rejects_bool_components(self):
        m = _full_measurement()
        m["health_stability"] = True  # type: ignore[assignment]
        with self.assertRaises(ValueError) as ctx:
            HealthVector.from_measurement(m)
        self.assertIn("component_not_numeric", str(ctx.exception))

    def test_constructor_rejects_out_of_range_directly(self):
        with self.assertRaises(ValueError):
            HealthVector(**_full_kwargs(stability=2.0))

    def test_load_components_preserved_not_inverted(self):
        # `stress` y `maintenance_cost` se almacenan tal cual, NO se invierten.
        v = HealthVector(**_full_kwargs(stress=0.9, maintenance_cost=0.95))
        self.assertEqual(v.stress, 0.9)
        self.assertEqual(v.maintenance_cost, 0.95)
        m = v.to_measurement()
        self.assertEqual(m["health_stress"], 0.9)
        self.assertEqual(m["health_maintenance_cost"], 0.95)


# ─── §4 validate_health_vector strict / non-strict ──────────────────


class TestValidateHealthVector(unittest.TestCase):
    def test_complete_vector_strict_passes(self):
        rep = validate_health_vector(_full_measurement(), strict=True)
        self.assertTrue(rep.valid, f"errors={rep.errors}")
        self.assertEqual(rep.warnings, ())

    def test_complete_vector_non_strict_passes(self):
        rep = validate_health_vector(_full_measurement(), strict=False)
        self.assertTrue(rep.valid)
        self.assertEqual(rep.warnings, ())

    def test_partial_vector_non_strict_warns_not_errors(self):
        m = _full_measurement()
        del m["health_recovery"]
        del m["health_stress"]
        rep = validate_health_vector(m, strict=False)
        self.assertTrue(rep.valid, f"errors={rep.errors}")
        self.assertTrue(
            any("incomplete_health_vector:health_recovery" in w
                for w in rep.warnings),
            f"warnings={rep.warnings}"
        )
        self.assertTrue(
            any("incomplete_health_vector:health_stress" in w
                for w in rep.warnings),
            f"warnings={rep.warnings}"
        )

    def test_partial_vector_strict_errors(self):
        m = _full_measurement()
        del m["health_recovery"]
        rep = validate_health_vector(m, strict=True)
        self.assertFalse(rep.valid)
        self.assertTrue(
            any("missing_health_component:health_recovery" in e
                for e in rep.errors),
            f"errors={rep.errors}"
        )

    def test_health_metric_scalar_always_errors(self):
        for strict in (True, False):
            with self.subTest(strict=strict):
                m = _full_measurement()
                m["health_metric"] = 0.5
                rep = validate_health_vector(m, strict=strict)
                self.assertFalse(rep.valid)
                self.assertTrue(
                    any("forbidden_scalar_health_metric" in e
                        for e in rep.errors),
                    f"errors={rep.errors}"
                )

    def test_out_of_range_value_errors(self):
        m = _full_measurement()
        m["health_stability"] = 1.5
        rep = validate_health_vector(m, strict=False)
        self.assertFalse(rep.valid)
        self.assertTrue(
            any("component_out_of_range:health_stability" in e
                for e in rep.errors),
            f"errors={rep.errors}"
        )

    def test_non_numeric_value_errors(self):
        m = _full_measurement()
        m["health_resilience"] = "high"  # type: ignore[assignment]
        rep = validate_health_vector(m, strict=False)
        self.assertFalse(rep.valid)
        self.assertTrue(
            any("component_not_numeric:health_resilience" in e
                for e in rep.errors),
            f"errors={rep.errors}"
        )

    def test_unknown_health_component_warns(self):
        m = _full_measurement()
        m["health_imaginary_axis"] = 0.5
        rep = validate_health_vector(m, strict=False)
        self.assertTrue(rep.valid, f"errors={rep.errors}")
        self.assertTrue(
            any("non_canonical_health_component:health_imaginary_axis" in w
                for w in rep.warnings),
            f"warnings={rep.warnings}"
        )

    def test_non_mapping_input_errors(self):
        rep = validate_health_vector([0.9] * 7)  # type: ignore[arg-type]
        self.assertFalse(rep.valid)
        self.assertTrue(
            any("measurement_not_mapping" in e for e in rep.errors)
        )

    def test_validate_does_not_mutate_input(self):
        m = _full_measurement()
        m["health_imaginary_axis"] = 0.5
        snapshot = copy.deepcopy(m)
        validate_health_vector(m, strict=True)
        self.assertEqual(m, snapshot)


# ─── §5 Helpers funcionales ─────────────────────────────────────────


class TestHelperFunctions(unittest.TestCase):
    def test_available_components_complete(self):
        m = _full_measurement()
        self.assertEqual(available_components(m), HEALTH_VECTOR_KEYS)

    def test_available_components_partial(self):
        m = {"health_stability": 0.9, "health_recovery": 0.8,
             "unrelated_key": 1.0}
        self.assertEqual(
            available_components(m),
            ("health_stability", "health_recovery"),
        )

    def test_available_components_canonical_order(self):
        # Aunque el dict declare las claves en otro orden, el helper
        # devuelve en orden canónico.
        m = {
            "health_maintenance_cost": 0.3,
            "health_stability": 0.9,
            "health_stress": 0.2,
        }
        result = available_components(m)
        self.assertEqual(
            result,
            ("health_stability", "health_stress", "health_maintenance_cost"),
        )

    def test_available_components_non_mapping(self):
        self.assertEqual(available_components(None), ())  # type: ignore[arg-type]

    def test_missing_components_complete(self):
        self.assertEqual(missing_components(_full_measurement()), ())

    def test_missing_components_partial(self):
        m = {"health_stability": 0.9}
        missing = missing_components(m)
        self.assertEqual(set(missing), set(HEALTH_VECTOR_KEYS) - {"health_stability"})

    def test_missing_components_non_mapping(self):
        self.assertEqual(missing_components(None), HEALTH_VECTOR_KEYS)  # type: ignore[arg-type]

    def test_is_complete_health_vector_true(self):
        self.assertTrue(is_complete_health_vector(_full_measurement()))

    def test_is_complete_health_vector_false(self):
        m = _full_measurement()
        del m["health_stability"]
        self.assertFalse(is_complete_health_vector(m))

    def test_is_complete_ignores_health_metric_scalar(self):
        # Un dict con health_metric pero sin las 7 canónicas NO es completo.
        self.assertFalse(is_complete_health_vector({"health_metric": 0.95}))


# ─── §5b Hardening: NaN / inf no pueden burlar el rango ────────────


class TestNonFiniteHardening(unittest.TestCase):
    """Code review C2.2.3: `nan < 0 or nan > 1` evalua False, asi que
    sin filtro de finitud explicito un NaN pasaba como valido. La
    promesa "componentes en [0, 1]" debe ser sound."""

    def test_constructor_rejects_nan(self):
        with self.assertRaises(ValueError) as ctx:
            HealthVector(**_full_kwargs(stability=float("nan")))
        self.assertIn("component_not_finite", str(ctx.exception))

    def test_constructor_rejects_positive_inf(self):
        with self.assertRaises(ValueError) as ctx:
            HealthVector(**_full_kwargs(stress=float("inf")))
        self.assertIn("component_not_finite", str(ctx.exception))

    def test_constructor_rejects_negative_inf(self):
        with self.assertRaises(ValueError) as ctx:
            HealthVector(**_full_kwargs(maintenance_cost=float("-inf")))
        self.assertIn("component_not_finite", str(ctx.exception))

    def test_from_measurement_rejects_nan(self):
        m = _full_measurement()
        m["health_recovery"] = float("nan")
        with self.assertRaises(ValueError) as ctx:
            HealthVector.from_measurement(m)
        self.assertIn("component_not_finite", str(ctx.exception))

    def test_validate_rejects_nan_in_strict(self):
        m = _full_measurement()
        m["health_stability"] = float("nan")
        rep = validate_health_vector(m, strict=True)
        self.assertFalse(rep.valid)
        self.assertTrue(
            any("component_not_finite:health_stability" in e
                for e in rep.errors),
            f"errors={rep.errors}"
        )

    def test_validate_rejects_inf_in_non_strict(self):
        m = _full_measurement()
        m["health_resilience"] = float("inf")
        rep = validate_health_vector(m, strict=False)
        self.assertFalse(rep.valid)
        self.assertTrue(
            any("component_not_finite:health_resilience" in e
                for e in rep.errors),
            f"errors={rep.errors}"
        )

    def test_zero_and_one_boundary_accepted(self):
        # Sanity: el fix de finitud NO rompe los bordes legitimos.
        v = HealthVector(
            stability=0.0,
            resilience=1.0,
            recovery=0.5,
            stress=0.0,
            damage_reduction=1.0,
            functional_improvement=0.5,
            maintenance_cost=0.0,
        )
        self.assertEqual(v.stability, 0.0)
        self.assertEqual(v.resilience, 1.0)


# ─── §6 Anti-Goodhart guard: NO existe colapso a escalar ────────────


class TestAntiGoodhartGuard(unittest.TestCase):
    """El módulo NO debe ofrecer NINGÚN helper que agregue el vector
    a un único número. Si alguien añade uno, este test rompe."""

    def test_no_aggregation_helpers_exist(self):
        import aeth3r_core.tick.health as mod
        for forbidden in FORBIDDEN_AGGREGATION_HELPERS:
            self.assertFalse(
                hasattr(mod, forbidden),
                f"health.py NO debe exponer '{forbidden}' (anti-Goodhart)"
            )

    def test_health_vector_has_no_aggregation_methods(self):
        v = HealthVector(**_full_kwargs())
        for forbidden in FORBIDDEN_AGGREGATION_HELPERS + (
            "mean", "sum", "aggregate", "score", "scalar",
        ):
            self.assertFalse(
                hasattr(v, forbidden),
                f"HealthVector NO debe tener método '{forbidden}'"
            )

    def test_constants_align_with_catalog(self):
        # COMPONENT_ATTRS son los 7 short names del catálogo.
        canonical_short = tuple(k[len("health_"):] for k in HEALTH_VECTOR_KEYS)
        self.assertEqual(COMPONENT_ATTRS, canonical_short)

    def test_load_components_marked(self):
        self.assertEqual(LOAD_COMPONENTS, frozenset({"stress", "maintenance_cost"}))

    def test_range_constants(self):
        self.assertEqual(RANGE_MIN, 0.0)
        self.assertEqual(RANGE_MAX, 1.0)


if __name__ == "__main__":
    unittest.main()
