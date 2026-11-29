"""
tests/test_tick_measurement_structured.py — UnifiedTick C2.2.2
==============================================================

Convención experimental `state_delta["__measurement_structured__"]`
con 3 subkeys: health_metric, transformation_evidence, transition_semantics.
"""

from __future__ import annotations

import ast
import copy
import sys
import unittest
from typing import Any, Dict

from aeth3r_core.tick.measurement_structured import (
    MEASUREMENT_STRUCTURED_KEY,
    STRUCTURED_SUBKEYS,
    TRANSITION_SEMANTICS_KNOWN_KEYS,
    StructuredMeasurementReport,
    embed_structured,
    extract_structured,
    validate_structured,
)
from aeth3r_core.tick.measurement import HEALTH_VECTOR_KEYS


def _full_health_dict():
    return {
        "health_stability": 0.9,
        "health_resilience": 0.8,
        "health_recovery": 0.85,
        "health_stress": 0.2,
        "health_damage_reduction": 0.7,
        "health_functional_improvement": 0.6,
        "health_maintenance_cost": 0.3,
    }


# ─── §1 Import hygiene ──────────────────────────────────────────────


class TestImportHygiene(unittest.TestCase):
    def test_module_does_not_pull_runtime_deps(self):
        for mod_name in list(sys.modules):
            if mod_name == "aeth3r_core.tick.measurement_structured":
                del sys.modules[mod_name]
        before = set(sys.modules)
        import aeth3r_core.tick.measurement_structured  # noqa: F401
        after = set(sys.modules)
        new = after - before
        forbidden = {"flask", "sqlalchemy", "psycopg2", "psycopg",
                     "socketio", "flask_socketio", "numpy"}
        leaked = forbidden & {m.split(".")[0] for m in new}
        self.assertEqual(leaked, set(),
                         f"módulo debe ser puro; leaked={leaked}")

    def test_module_ast_only_allowed_imports(self):
        import aeth3r_core.tick.measurement_structured as mod
        with open(mod.__file__) as f:
            tree = ast.parse(f.read())
        allowed = (
            "numbers", "dataclasses", "typing", "__future__",
            "aeth3r_core.tick.measurement",
            "aeth3r_core.tick.health",
            "aeth3r_core.tick.value_mapping",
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


# ─── §2 Constants ───────────────────────────────────────────────────


class TestConstants(unittest.TestCase):
    def test_canonical_key(self):
        self.assertEqual(MEASUREMENT_STRUCTURED_KEY, "__measurement_structured__")

    def test_structured_subkeys_exact(self):
        # C2.2.4: añadida 4ª subkey `value_mapping`.
        self.assertEqual(
            STRUCTURED_SUBKEYS,
            ("health_metric", "transformation_evidence",
             "transition_semantics", "value_mapping"),
        )

    def test_transition_semantics_keys(self):
        for k in ("finality", "reversibility", "permissioning",
                  "settlement_layer", "policy_constraint", "auditability"):
            self.assertIn(k, TRANSITION_SEMANTICS_KNOWN_KEYS)

    def test_report_is_frozen(self):
        r = StructuredMeasurementReport(valid=True)
        with self.assertRaises(Exception):
            r.valid = False  # type: ignore[misc]


# ─── §3 extract_structured ──────────────────────────────────────────


class TestExtractStructured(unittest.TestCase):
    def test_no_key_returns_none(self):
        self.assertIsNone(extract_structured({"x": 1}))

    def test_present_dict_returned(self):
        sd = {"x": 1, MEASUREMENT_STRUCTURED_KEY: {"health_metric": {}}}
        out = extract_structured(sd)
        self.assertEqual(out, {"health_metric": {}})

    def test_present_non_dict_returned_raw(self):
        sd = {MEASUREMENT_STRUCTURED_KEY: "garbage"}
        # extract devuelve el valor crudo para que validator lo detecte.
        self.assertEqual(extract_structured(sd), "garbage")

    def test_non_mapping_state_delta_returns_none(self):
        self.assertIsNone(extract_structured("not a dict"))
        self.assertIsNone(extract_structured(None))

    def test_extract_does_not_mutate(self):
        sd = {MEASUREMENT_STRUCTURED_KEY: {"health_metric": _full_health_dict()}}
        snap = copy.deepcopy(sd)
        extract_structured(sd)
        self.assertEqual(sd, snap)


# ─── §4 embed_structured ────────────────────────────────────────────


class TestEmbedStructured(unittest.TestCase):
    def test_embed_does_not_mutate_input(self):
        sd = {"x": 1}
        snap = copy.deepcopy(sd)
        out = embed_structured(sd, health_metric=_full_health_dict())
        self.assertEqual(sd, snap)
        self.assertIsNot(out, sd)

    def test_embed_adds_canonical_key(self):
        sd = {"x": 1}
        out = embed_structured(sd, transition_semantics={"finality": "soft"})
        self.assertIn(MEASUREMENT_STRUCTURED_KEY, out)
        self.assertEqual(
            out[MEASUREMENT_STRUCTURED_KEY],
            {"transition_semantics": {"finality": "soft"}},
        )

    def test_embed_rejects_unknown_subkey(self):
        with self.assertRaises(ValueError) as ctx:
            embed_structured({}, mystery=42)  # type: ignore[arg-type]
        self.assertIn("unknown_structured_subkey", str(ctx.exception))

    def test_embed_rejects_non_mapping(self):
        with self.assertRaises(TypeError):
            embed_structured("nope", health_metric={})  # type: ignore[arg-type]

    def test_embed_merges_with_existing(self):
        sd = {MEASUREMENT_STRUCTURED_KEY: {"health_metric": _full_health_dict()}}
        out = embed_structured(sd, transition_semantics={"finality": "hard"})
        self.assertIn("health_metric", out[MEASUREMENT_STRUCTURED_KEY])
        self.assertIn("transition_semantics", out[MEASUREMENT_STRUCTURED_KEY])

    def test_embed_overwrites_subkey_on_collision(self):
        sd = {MEASUREMENT_STRUCTURED_KEY: {
            "transition_semantics": {"finality": "old"}
        }}
        out = embed_structured(sd, transition_semantics={"finality": "new"})
        self.assertEqual(
            out[MEASUREMENT_STRUCTURED_KEY]["transition_semantics"],
            {"finality": "new"},
        )

    def test_embed_no_subkeys_returns_copy(self):
        sd = {"x": 1}
        out = embed_structured(sd)
        self.assertEqual(out, sd)
        self.assertIsNot(out, sd)


# ─── §5 validate_structured: top-level ──────────────────────────────


class TestValidateStructuredTopLevel(unittest.TestCase):
    def test_valid_minimal(self):
        rep = validate_structured({"health_metric": _full_health_dict()})
        self.assertTrue(rep.valid, f"errors={rep.errors}")

    def test_not_dict_fails(self):
        rep = validate_structured("garbage")
        self.assertFalse(rep.valid)
        self.assertTrue(
            any("measurement_structured_not_dict" in e for e in rep.errors)
        )

    def test_empty_fails(self):
        rep = validate_structured({})
        self.assertFalse(rep.valid)
        self.assertTrue(
            any("measurement_structured_empty" in e for e in rep.errors)
        )

    def test_unknown_subkey_is_error(self):
        rep = validate_structured({"mystery_subkey": {}})
        self.assertFalse(rep.valid)
        self.assertTrue(
            any("unknown_structured_subkey:mystery_subkey" in e
                for e in rep.errors),
            f"errors={rep.errors}"
        )

    def test_non_string_subkey_is_error(self):
        rep = validate_structured({1: "x"})
        self.assertFalse(rep.valid)
        self.assertTrue(
            any("structured_subkey_not_string" in e for e in rep.errors)
        )

    def test_validate_does_not_mutate(self):
        s = {"health_metric": _full_health_dict(),
             "transformation_evidence": {"capacity_delta": 0.1}}
        snap = copy.deepcopy(s)
        validate_structured(s)
        self.assertEqual(s, snap)


# ─── §6 validate_structured: health_metric subkey ───────────────────


class TestValidateHealthMetricSubkey(unittest.TestCase):
    def test_health_not_dict_fails(self):
        rep = validate_structured({"health_metric": 0.95})
        self.assertFalse(rep.valid)
        self.assertTrue(
            any("health_metric_structured_not_dict" in e for e in rep.errors)
        )

    def test_partial_health_dict_valid_with_warning(self):
        partial = {"health_stability": 0.9, "health_recovery": 0.8}
        rep = validate_structured({"health_metric": partial})
        # Strict=False: incompleto es warning, no error.
        self.assertTrue(rep.valid, f"errors={rep.errors}")
        self.assertTrue(
            any("incomplete_health_vector" in w for w in rep.warnings),
            f"warnings={rep.warnings}"
        )

    def test_complete_health_dict_no_warnings(self):
        rep = validate_structured({"health_metric": _full_health_dict()})
        self.assertTrue(rep.valid)
        # No warnings de incomplete.
        self.assertFalse(
            any("incomplete_health_vector" in w for w in rep.warnings),
            f"warnings={rep.warnings}"
        )

    def test_health_with_inner_health_metric_scalar_fails(self):
        # health_metric DENTRO del structured["health_metric"] dict
        # (nivel 2): el health validator lo prohíbe.
        bad = dict(_full_health_dict())
        bad["health_metric"] = 0.5
        rep = validate_structured({"health_metric": bad})
        self.assertFalse(rep.valid)
        self.assertTrue(
            any("forbidden_scalar_health_metric" in e for e in rep.errors),
            f"errors={rep.errors}"
        )

    def test_health_with_nan_fails(self):
        bad = dict(_full_health_dict())
        bad["health_stability"] = float("nan")
        rep = validate_structured({"health_metric": bad})
        self.assertFalse(rep.valid)
        self.assertTrue(
            any("component_not_finite" in e for e in rep.errors),
            f"errors={rep.errors}"
        )

    def test_health_with_inf_fails(self):
        bad = dict(_full_health_dict())
        bad["health_stress"] = float("inf")
        rep = validate_structured({"health_metric": bad})
        self.assertFalse(rep.valid)
        self.assertTrue(
            any("component_not_finite" in e for e in rep.errors)
        )

    def test_health_with_unknown_health_component_warns(self):
        bad = dict(_full_health_dict())
        bad["health_imaginary_axis"] = 0.5
        rep = validate_structured({"health_metric": bad})
        self.assertTrue(rep.valid, f"errors={rep.errors}")
        self.assertTrue(
            any("structured_health_unknown_component:health_imaginary_axis" in w
                for w in rep.warnings),
            f"warnings={rep.warnings}"
        )

    def test_health_with_non_string_key_errors(self):
        bad: Dict[Any, float] = dict(_full_health_dict())
        bad[42] = 0.5  # type: ignore[index]
        rep = validate_structured({"health_metric": bad})
        self.assertFalse(rep.valid)
        self.assertTrue(
            any("structured_health_key_not_string" in e for e in rep.errors)
        )


# ─── §7 validate_structured: transformation_evidence subkey ─────────


class TestValidateTransformationEvidence(unittest.TestCase):
    def test_te_not_dict_fails(self):
        rep = validate_structured({"transformation_evidence": "evidence"})
        self.assertFalse(rep.valid)
        self.assertTrue(
            any("transformation_evidence_not_dict" in e for e in rep.errors)
        )

    def test_te_empty_fails(self):
        rep = validate_structured({"transformation_evidence": {}})
        self.assertFalse(rep.valid)
        self.assertTrue(
            any("transformation_evidence_empty" in e for e in rep.errors)
        )

    def test_te_non_string_key_fails(self):
        rep = validate_structured({"transformation_evidence": {42: "x"}})
        self.assertFalse(rep.valid)
        self.assertTrue(
            any("transformation_evidence_key_not_string" in e
                for e in rep.errors)
        )

    def test_te_json_like_values_pass(self):
        ev = {
            "capacity_delta": 0.5,
            "marker": "irreversible",
            "metadata": {"nested": [1, 2, "three", None]},
            "active": True,
            "weights": [0.1, 0.2, 0.3],
        }
        rep = validate_structured({"transformation_evidence": ev})
        self.assertTrue(rep.valid, f"errors={rep.errors}")

    def test_te_non_json_like_value_fails(self):
        rep = validate_structured({
            "transformation_evidence": {"obj": object()}
        })
        self.assertFalse(rep.valid)
        self.assertTrue(
            any("transformation_evidence_value_not_json_like" in e
                for e in rep.errors)
        )

    def test_te_set_value_fails(self):
        # set NO es JSON-like.
        rep = validate_structured({
            "transformation_evidence": {"items": {1, 2, 3}}
        })
        self.assertFalse(rep.valid)
        self.assertTrue(
            any("transformation_evidence_value_not_json_like" in e
                for e in rep.errors)
        )


# ─── §8 validate_structured: transition_semantics subkey ────────────


class TestValidateTransitionSemantics(unittest.TestCase):
    def test_ts_not_dict_fails(self):
        rep = validate_structured({"transition_semantics": "soft"})
        self.assertFalse(rep.valid)
        self.assertTrue(
            any("transition_semantics_not_dict" in e for e in rep.errors)
        )

    def test_ts_empty_fails(self):
        rep = validate_structured({"transition_semantics": {}})
        self.assertFalse(rep.valid)
        self.assertTrue(
            any("transition_semantics_empty" in e for e in rep.errors)
        )

    def test_ts_partial_known_keys_valid(self):
        rep = validate_structured({
            "transition_semantics": {"finality": "soft"}
        })
        self.assertTrue(rep.valid, f"errors={rep.errors}")
        self.assertEqual(rep.warnings, ())

    def test_ts_all_known_keys_valid(self):
        ts = {k: "value" for k in TRANSITION_SEMANTICS_KNOWN_KEYS}
        rep = validate_structured({"transition_semantics": ts})
        self.assertTrue(rep.valid)
        self.assertEqual(rep.warnings, ())

    def test_ts_unknown_key_warns(self):
        rep = validate_structured({
            "transition_semantics": {"finality": "soft", "exotic": "ok"}
        })
        self.assertTrue(rep.valid, f"errors={rep.errors}")
        self.assertTrue(
            any("transition_semantics_unknown_key:exotic" in w
                for w in rep.warnings),
            f"warnings={rep.warnings}"
        )

    def test_ts_non_json_like_value_fails(self):
        rep = validate_structured({
            "transition_semantics": {"finality": object()}
        })
        self.assertFalse(rep.valid)
        self.assertTrue(
            any("transition_semantics_value_not_json_like" in e
                for e in rep.errors)
        )


# ─── §9 Integración real: combinaciones ─────────────────────────────


class TestIntegration(unittest.TestCase):
    def test_full_combo_valid(self):
        s = {
            "health_metric": _full_health_dict(),
            "transformation_evidence": {
                "capacity_delta": 0.3,
                "irreversibility": True,
                "physical_cost_kwh": 0.001,
            },
            "transition_semantics": {
                "finality": "soft",
                "reversibility": "reversible",
                "auditability": "public_ledger",
            },
        }
        rep = validate_structured(s)
        self.assertTrue(rep.valid, f"errors={rep.errors}")
        self.assertEqual(rep.warnings, ())

    def test_extract_then_validate_roundtrip(self):
        sd = embed_structured(
            {"x": 1},
            health_metric=_full_health_dict(),
            transition_semantics={"finality": "hard"},
        )
        extracted = extract_structured(sd)
        self.assertIsNotNone(extracted)
        rep = validate_structured(extracted)
        self.assertTrue(rep.valid, f"errors={rep.errors}")

    def test_validator_pure_no_protocol_import(self):
        # Sanity: el módulo NO importa protocol.py ni adapters via AST.
        # (chequeo de docstring sería false-positive porque mencionamos
        # "Protocol C1" en la prosa.) La verificación real está en
        # `TestImportHygiene.test_module_ast_only_allowed_imports`.
        import aeth3r_core.tick.measurement_structured as mod
        with open(mod.__file__) as f:
            tree = ast.parse(f.read())
        imported_modules = []
        for node in ast.walk(tree):
            if isinstance(node, ast.ImportFrom):
                imported_modules.append(node.module or "")
            elif isinstance(node, ast.Import):
                for alias in node.names:
                    imported_modules.append(alias.name)
        for m in imported_modules:
            self.assertNotIn("protocol", m,
                             f"forbidden Protocol import: {m}")
            self.assertNotIn("adapter", m,
                             f"forbidden adapter import: {m}")
            self.assertNotIn("registry", m,
                             f"forbidden registry import: {m}")


# ─── §9.5 value_mapping subkey (C2.2.4 integration) ────────────────


class TestValueMappingSubkey(unittest.TestCase):
    """Tests 19-22: integración de la 4ª subkey `value_mapping`
    añadida en C2.2.4."""

    def _full_vm(self):
        return {
            "settlement_finality": "instant",
            "reversibility": "irreversible",
            "collateralization": "asset_backed",
            "counterparty_risk": "low",
            "liquidity_model": "market_based",
            "permissioning": "hybrid",
            "policy_constraint": "smart_contract",
            "auditability": "public_ledger",
        }

    def test_value_mapping_subkey_accepted(self):
        # 19: la 4ª subkey existe en STRUCTURED_SUBKEYS.
        self.assertIn("value_mapping", STRUCTURED_SUBKEYS)

    def test_value_mapping_valid_passes(self):
        # 22: mapping válido pasa.
        rep = validate_structured({"value_mapping": self._full_vm()})
        self.assertTrue(rep.valid, f"errors={rep.errors}")

    def test_value_mapping_not_dict_fails(self):
        # 20: no-dict propaga error con prefijo `structured_value_mapping:`.
        rep = validate_structured({"value_mapping": "garbage"})
        self.assertFalse(rep.valid)
        self.assertTrue(
            any("structured_value_mapping:value_mapping_not_dict" in e
                for e in rep.errors),
            f"errors={rep.errors}"
        )

    def test_value_mapping_invalid_propagates(self):
        # 21: mapping inválido (dimensión faltante) propaga error con prefijo.
        bad = self._full_vm()
        del bad["auditability"]
        rep = validate_structured({"value_mapping": bad})
        self.assertFalse(rep.valid)
        self.assertTrue(
            any("structured_value_mapping:value_mapping_missing_dimension:auditability" in e
                for e in rep.errors),
            f"errors={rep.errors}"
        )

    def test_value_mapping_combined_with_other_subkeys(self):
        # Combo realista: health_metric + value_mapping en mismo structured.
        s = {
            "health_metric": _full_health_dict(),
            "value_mapping": self._full_vm(),
            "transition_semantics": {"finality": "soft"},
        }
        rep = validate_structured(s)
        self.assertTrue(rep.valid, f"errors={rep.errors}")


# ─── §10 Hardening JSON-like (post code review) ─────────────────────


class TestJsonLikeHardening(unittest.TestCase):
    """Hardening añadido por architect review: cycle detection real
    con `seen_ids` + profundidad ampliada a 16."""

    def test_self_referential_dict_rejected(self):
        bad: Dict[str, Any] = {"x": 1}
        bad["self"] = bad  # ciclo
        rep = validate_structured({
            "transformation_evidence": {"cyclic": bad}
        })
        self.assertFalse(rep.valid)
        self.assertTrue(
            any("transformation_evidence_value_not_json_like" in e
                for e in rep.errors),
            f"errors={rep.errors}"
        )

    def test_self_referential_list_rejected(self):
        bad_list: list = [1, 2]
        bad_list.append(bad_list)  # ciclo
        rep = validate_structured({
            "transformation_evidence": {"cyclic_list": bad_list}
        })
        self.assertFalse(rep.valid)

    def test_deep_legitimate_nesting_accepted(self):
        # 12 niveles de anidamiento, todos JSON-like. Pre-hardening
        # era rechazado (límite 6); ahora es aceptado (límite 16).
        nested: Any = "leaf"
        for _ in range(12):
            nested = {"next": nested}
        rep = validate_structured({
            "transformation_evidence": {"deep": nested}
        })
        self.assertTrue(rep.valid, f"errors={rep.errors}")

    def test_extremely_deep_nesting_rejected(self):
        # 20 niveles excede el límite 16: rechazado.
        nested: Any = "leaf"
        for _ in range(20):
            nested = {"next": nested}
        rep = validate_structured({
            "transformation_evidence": {"too_deep": nested}
        })
        self.assertFalse(rep.valid)


if __name__ == "__main__":
    unittest.main()
