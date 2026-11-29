"""
tests/test_tick_value_mapping.py — UnifiedTick C2.2.4
=====================================================

Fiat/Crypto/DeFi value mapping con 8 dimensiones canónicas.
"""

from __future__ import annotations

import ast
import sys
import unittest
from dataclasses import FrozenInstanceError

from aeth3r_core.tick.value_mapping import (
    VALUE_MAPPING_DIMENSIONS,
    VALUE_MAPPING_KEY,
    VALUE_MAPPING_VOCABULARY,
    ValueMapping,
    ValueMappingReport,
    from_structured_value_mapping,
    invalid_value_mapping_values,
    is_valid_value_mapping,
    to_structured_value_mapping,
    unknown_value_mapping_dimensions,
    validate_value_mapping,
)


# ─── Fixtures internos (NO exportados como constantes oficiales) ────


def _fiat_like_fixture() -> dict:
    return {
        "settlement_finality": "deferred",
        "reversibility": "disputable",
        "collateralization": "central_bank_liability",
        "counterparty_risk": "low",
        "liquidity_model": "bank_intermediated",
        "permissioning": "permissioned",
        "policy_constraint": "aml_kyc",
        "auditability": "regulator_only",
    }


def _crypto_like_fixture() -> dict:
    return {
        "settlement_finality": "probabilistic",
        "reversibility": "forkable",
        "collateralization": "crypto_native",
        "counterparty_risk": "none",
        "liquidity_model": "market_based",
        "permissioning": "permissionless",
        "policy_constraint": "protocol_rules",
        "auditability": "public_ledger",
    }


def _stablecoin_like_fixture() -> dict:
    return {
        "settlement_finality": "instant",
        "reversibility": "irreversible",
        "collateralization": "asset_backed",
        "counterparty_risk": "medium",
        "liquidity_model": "market_based",
        "permissioning": "hybrid",
        "policy_constraint": "smart_contract",
        "auditability": "permissioned_audit",
    }


def _defi_like_fixture() -> dict:
    return {
        "settlement_finality": "instant",
        "reversibility": "irreversible",
        "collateralization": "crypto_native",
        "counterparty_risk": "high",
        "liquidity_model": "amm_pool",
        "permissioning": "permissionless",
        "policy_constraint": "smart_contract",
        "auditability": "public_ledger",
    }


# ─── §1 Import hygiene ──────────────────────────────────────────────


class TestImportHygiene(unittest.TestCase):
    def test_module_does_not_pull_runtime_deps(self):
        for mod_name in list(sys.modules):
            if mod_name == "aeth3r_core.tick.value_mapping":
                del sys.modules[mod_name]
        before = set(sys.modules)
        import aeth3r_core.tick.value_mapping  # noqa: F401
        after = set(sys.modules)
        new = after - before
        forbidden = {"flask", "sqlalchemy", "psycopg2", "psycopg",
                     "socketio", "flask_socketio", "numpy"}
        leaked = forbidden & {m.split(".")[0] for m in new}
        self.assertEqual(leaked, set(),
                         f"módulo debe ser puro; leaked={leaked}")

    def test_module_ast_only_allowed_imports(self):
        import aeth3r_core.tick.value_mapping as mod
        with open(mod.__file__) as f:
            tree = ast.parse(f.read())
        allowed = ("dataclasses", "typing", "__future__")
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


# ─── §2 Constants & dataclass ───────────────────────────────────────


class TestConstants(unittest.TestCase):
    def test_canonical_key(self):
        self.assertEqual(VALUE_MAPPING_KEY, "value_mapping")

    def test_dimensions_count_exactly_8(self):
        self.assertEqual(len(VALUE_MAPPING_DIMENSIONS), 8)

    def test_dimensions_exact_set(self):
        self.assertEqual(
            set(VALUE_MAPPING_DIMENSIONS),
            {
                "settlement_finality",
                "reversibility",
                "collateralization",
                "counterparty_risk",
                "liquidity_model",
                "permissioning",
                "policy_constraint",
                "auditability",
            },
        )

    def test_vocabulary_covers_all_dimensions(self):
        for d in VALUE_MAPPING_DIMENSIONS:
            self.assertIn(d, VALUE_MAPPING_VOCABULARY)
            self.assertGreater(len(VALUE_MAPPING_VOCABULARY[d]), 0)

    def test_every_vocabulary_includes_unknown(self):
        for d, vocab in VALUE_MAPPING_VOCABULARY.items():
            self.assertIn("unknown", vocab,
                          f"vocab[{d}] debe incluir 'unknown'")

    def test_dataclass_is_frozen(self):
        vm = ValueMapping(**_fiat_like_fixture())
        with self.assertRaises(FrozenInstanceError):
            vm.settlement_finality = "instant"  # type: ignore[misc]

    def test_report_is_frozen(self):
        r = ValueMappingReport(valid=True)
        with self.assertRaises(Exception):
            r.valid = False  # type: ignore[misc]


# ─── §3 validate_value_mapping ──────────────────────────────────────


class TestValidate(unittest.TestCase):
    def test_complete_valid_mapping_passes(self):
        rep = validate_value_mapping(_fiat_like_fixture())
        self.assertTrue(rep.valid, f"errors={rep.errors}")
        self.assertEqual(rep.warnings, ())

    def test_not_dict_fails(self):
        rep = validate_value_mapping("nope")
        self.assertFalse(rep.valid)
        self.assertTrue(any("value_mapping_not_dict" in e for e in rep.errors))

    def test_empty_fails(self):
        rep = validate_value_mapping({})
        self.assertFalse(rep.valid)
        self.assertTrue(any("value_mapping_empty" in e for e in rep.errors))

    def test_missing_dimension_fails(self):
        bad = _fiat_like_fixture()
        del bad["auditability"]
        rep = validate_value_mapping(bad)
        self.assertFalse(rep.valid)
        self.assertTrue(
            any("value_mapping_missing_dimension:auditability" in e
                for e in rep.errors),
            f"errors={rep.errors}"
        )

    def test_extra_dimension_fails(self):
        bad = _fiat_like_fixture()
        bad["privacy_model"] = "private"  # no canonical en C2.2.4
        rep = validate_value_mapping(bad)
        self.assertFalse(rep.valid)
        self.assertTrue(
            any("value_mapping_unknown_dimension:privacy_model" in e
                for e in rep.errors),
            f"errors={rep.errors}"
        )

    def test_invalid_value_fails(self):
        bad = _fiat_like_fixture()
        bad["settlement_finality"] = "lightspeed"
        rep = validate_value_mapping(bad)
        self.assertFalse(rep.valid)
        self.assertTrue(
            any("value_mapping_invalid_value:settlement_finality" in e
                for e in rep.errors),
            f"errors={rep.errors}"
        )

    def test_non_string_value_fails(self):
        bad = _fiat_like_fixture()
        bad["counterparty_risk"] = 0.5  # type: ignore[assignment]
        rep = validate_value_mapping(bad)
        self.assertFalse(rep.valid)
        self.assertTrue(
            any("value_mapping_invalid_value:counterparty_risk" in e
                for e in rep.errors)
        )

    def test_non_string_key_fails(self):
        bad = dict(_fiat_like_fixture())
        bad[42] = "x"  # type: ignore[index]
        rep = validate_value_mapping(bad)
        self.assertFalse(rep.valid)
        self.assertTrue(
            any("value_mapping_key_not_string" in e for e in rep.errors)
        )

    def test_each_dimension_accepts_unknown(self):
        # Cada dimensión por separado puede declararse 'unknown' y el
        # mapping completo debe seguir siendo válido.
        for dim in VALUE_MAPPING_DIMENSIONS:
            base = _fiat_like_fixture()
            base[dim] = "unknown"
            rep = validate_value_mapping(base)
            self.assertTrue(rep.valid,
                            f"dim={dim} con 'unknown' debe ser válido; "
                            f"errors={rep.errors}")

    def test_all_unknown_mapping_passes(self):
        # Mapping completo de "unknowns": clasificación honesta.
        m = {d: "unknown" for d in VALUE_MAPPING_DIMENSIONS}
        rep = validate_value_mapping(m)
        self.assertTrue(rep.valid, f"errors={rep.errors}")
        self.assertEqual(rep.warnings, ())  # 'unknown' NO genera warning

    def test_validate_does_not_mutate(self):
        import copy
        m = _fiat_like_fixture()
        snap = copy.deepcopy(m)
        validate_value_mapping(m)
        self.assertEqual(m, snap)


# ─── §4 Helpers ─────────────────────────────────────────────────────


class TestHelpers(unittest.TestCase):
    def test_is_valid_predicate(self):
        self.assertTrue(is_valid_value_mapping(_crypto_like_fixture()))
        self.assertFalse(is_valid_value_mapping({}))
        self.assertFalse(is_valid_value_mapping("garbage"))

    def test_unknown_dimensions_helper(self):
        bad = _fiat_like_fixture()
        bad["bridge_dependency"] = "low"
        bad["regulatory_status"] = "regulated"
        u = unknown_value_mapping_dimensions(bad)
        self.assertIn("bridge_dependency", u)
        self.assertIn("regulatory_status", u)
        # Devuelto ordenado.
        self.assertEqual(u, tuple(sorted(u)))

    def test_unknown_dimensions_on_non_mapping(self):
        self.assertEqual(unknown_value_mapping_dimensions("nope"), ())

    def test_invalid_values_helper(self):
        bad = _fiat_like_fixture()
        bad["settlement_finality"] = "lightspeed"
        bad["reversibility"] = 0.5  # type: ignore[assignment]
        inv = invalid_value_mapping_values(bad)
        self.assertIn("settlement_finality", inv)
        self.assertIn("reversibility", inv)


# ─── §5 Roundtrip to/from structured ────────────────────────────────


class TestRoundtrip(unittest.TestCase):
    def test_to_structured_returns_canonical_dict(self):
        vm = ValueMapping(**_fiat_like_fixture())
        d = to_structured_value_mapping(vm)
        self.assertEqual(set(d.keys()), set(VALUE_MAPPING_DIMENSIONS))
        # Orden canónico preservado.
        self.assertEqual(list(d.keys()), list(VALUE_MAPPING_DIMENSIONS))

    def test_to_structured_rejects_non_value_mapping(self):
        with self.assertRaises(TypeError):
            to_structured_value_mapping(_fiat_like_fixture())  # type: ignore[arg-type]

    def test_from_structured_strict_complete(self):
        vm = from_structured_value_mapping(_crypto_like_fixture())
        self.assertEqual(vm.settlement_finality, "probabilistic")
        self.assertEqual(vm.auditability, "public_ledger")

    def test_from_structured_rejects_invalid(self):
        with self.assertRaises(ValueError):
            from_structured_value_mapping({"x": 1})

    def test_from_structured_rejects_non_mapping(self):
        with self.assertRaises(TypeError):
            from_structured_value_mapping("nope")  # type: ignore[arg-type]

    def test_full_roundtrip_preserves_data(self):
        original = _stablecoin_like_fixture()
        vm = from_structured_value_mapping(original)
        out = to_structured_value_mapping(vm)
        self.assertEqual(out, original)


# ─── §6 No exported monetary catalog ────────────────────────────────


class TestNoHardcodedCatalog(unittest.TestCase):
    """Anti-deriva: el módulo NO debe exportar USD/BTC/USDC ni similar
    como constantes oficiales (queda para C2.2.X / C2.Y / monetary_corpus
    real). Solo las 8 dimensiones + vocabularios + dataclass + helpers."""

    def test_no_hardcoded_currency_constants_exported(self):
        import aeth3r_core.tick.value_mapping as mod
        forbidden = {"USD", "EUR", "BTC", "ETH", "USDC", "USDT", "DAI",
                     "CNY", "RUB", "INR", "ZAR", "BRL", "JPY", "GBP",
                     "FIAT_USD", "CRYPTO_BTC", "STABLECOIN_USDC",
                     "DEFI_DAI"}
        exported = set(getattr(mod, "__all__", dir(mod)))
        leaked = exported & forbidden
        self.assertEqual(leaked, set(),
                         f"NO exportar catálogo monetario; leaked={leaked}")

    def test_module_source_does_not_define_usd_btc_constants(self):
        import aeth3r_core.tick.value_mapping as mod
        with open(mod.__file__) as f:
            src = f.read()
        # El módulo NO debe asignar a USD/BTC/USDC como nombres top-level.
        # (mención en docstrings/comentarios no cuenta porque NO crea
        # binding ejecutable.)
        tree = ast.parse(src)
        for node in ast.walk(tree):
            if isinstance(node, ast.Assign):
                for tgt in node.targets:
                    if isinstance(tgt, ast.Name):
                        self.assertNotIn(
                            tgt.id,
                            {"USD", "BTC", "USDC", "DAI", "USDT",
                             "FIAT_USD", "CRYPTO_BTC"},
                            f"prohibido binding top-level: {tgt.id}"
                        )


# ─── §7 Fixtures clasificatorias válidas ────────────────────────────


class TestFixturesValid(unittest.TestCase):
    """Las 4 fixtures internas son clasificaciones honestas, no
    recomendaciones. Validan que el vocabulario soporta describir el
    panorama real sin colarse a juicio de valor."""

    def test_fiat_like_passes(self):
        rep = validate_value_mapping(_fiat_like_fixture())
        self.assertTrue(rep.valid, f"errors={rep.errors}")

    def test_crypto_like_passes(self):
        rep = validate_value_mapping(_crypto_like_fixture())
        self.assertTrue(rep.valid, f"errors={rep.errors}")

    def test_stablecoin_like_passes(self):
        rep = validate_value_mapping(_stablecoin_like_fixture())
        self.assertTrue(rep.valid, f"errors={rep.errors}")

    def test_defi_like_passes(self):
        rep = validate_value_mapping(_defi_like_fixture())
        self.assertTrue(rep.valid, f"errors={rep.errors}")


# ─── §8 Anti-Goodhart: clasificación ≠ aprobación ───────────────────


class TestClassificationNotApproval(unittest.TestCase):
    """C2.2 no decide valor; describe categorías. `algorithmic` y
    `opaque` son CLASIFICACIONES válidas, NO recomendaciones."""

    def test_algorithmic_collateralization_is_valid_classification(self):
        m = _stablecoin_like_fixture()
        m["collateralization"] = "algorithmic"
        rep = validate_value_mapping(m)
        # El validator NO advierte ni rechaza por riesgo histórico
        # (TerraUSD, etc.). Eso lo decide otra capa (vault, policy).
        self.assertTrue(rep.valid, f"errors={rep.errors}")
        self.assertEqual(rep.warnings, ())

    def test_opaque_auditability_is_valid_classification(self):
        m = _fiat_like_fixture()
        m["auditability"] = "opaque"
        rep = validate_value_mapping(m)
        self.assertTrue(rep.valid, f"errors={rep.errors}")
        self.assertEqual(rep.warnings, ())

    def test_uncollateralized_is_valid_classification(self):
        m = _crypto_like_fixture()
        m["collateralization"] = "uncollateralized"
        m["counterparty_risk"] = "systemic"
        rep = validate_value_mapping(m)
        self.assertTrue(rep.valid, f"errors={rep.errors}")


# ─── §9 JSON-like compat ────────────────────────────────────────────


class TestJsonLikeCompat(unittest.TestCase):
    """El dict de `value_mapping` es trivialmente JSON-like (str→str)."""

    def test_to_dict_is_pure_str_str(self):
        vm = ValueMapping(**_defi_like_fixture())
        d = vm.to_dict()
        for k, v in d.items():
            self.assertIsInstance(k, str)
            self.assertIsInstance(v, str)


# ─── §10 Hardening keys mezcladas (post code review) ────────────────


class TestMixedKeyHardening(unittest.TestCase):
    """Hardening añadido por architect review: `sorted()` sobre claves
    str+int mezcladas lanzaba TypeError. Validator debe devolver
    siempre `ValueMappingReport`, NUNCA excepcionar."""

    def test_validate_with_mixed_str_and_int_keys_does_not_raise(self):
        bad = dict(_fiat_like_fixture())
        bad[42] = "x"  # int key
        bad["zzz_extra"] = "y"  # string extra que activaría sort
        # Antes del fix: TypeError por sorted(str vs int).
        rep = validate_value_mapping(bad)
        self.assertIsInstance(rep, ValueMappingReport)
        self.assertFalse(rep.valid)
        # Ambos tipos de error reportados:
        self.assertTrue(
            any("value_mapping_key_not_string" in e for e in rep.errors),
            f"errors={rep.errors}"
        )
        self.assertTrue(
            any("value_mapping_unknown_dimension:zzz_extra" in e
                for e in rep.errors),
            f"errors={rep.errors}"
        )

    def test_unknown_dimensions_helper_with_mixed_keys_does_not_raise(self):
        bad: dict = dict(_fiat_like_fixture())
        bad[1] = "a"
        bad[2] = "b"
        bad["aaa_extra"] = "c"
        # Helper no debe excepcionar; debe filtrar a strings.
        result = unknown_value_mapping_dimensions(bad)
        self.assertEqual(result, ("aaa_extra",))


if __name__ == "__main__":
    unittest.main()
