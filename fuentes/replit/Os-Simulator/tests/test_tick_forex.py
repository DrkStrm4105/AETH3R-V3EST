"""
tests/test_tick_forex.py — UnifiedTick C2.2.X
=============================================

Forex BRICS+ con simulation_mode=True.
"""

from __future__ import annotations

import ast
import math
import sys
import unittest
from dataclasses import FrozenInstanceError

import aeth3r_core.tick.forex as forex_mod
from aeth3r_core.tick.forex import (
    DIGITAL_CURRENCY_REFERENCES,
    MONETARY_POLES,
    REVERSIBILITY_TOLERANCE,
    SIMULATION_DISCLAIMER,
    SIMULATION_MODE,
    SUPPORTED_CURRENCIES,
    SYMBOLIC_RATES_TO_USD,
    ForexConversion,
    convert,
    currency_metadata,
    digital_currency_references,
    is_supported_currency,
    supported_currencies,
)
from aeth3r_core.tick import forex as _forex_internal  # for metadata access


# ─── §1 Import hygiene ──────────────────────────────────────────────


class TestImportHygiene(unittest.TestCase):
    def test_module_does_not_pull_network_deps(self):
        # CUIDADO: si borramos `aeth3r_core.tick.forex` de sys.modules
        # y re-importamos, la nueva instancia divergerá de `forex_mod`
        # importado al top del test file. Eso rompe los tests de
        # SIMULATION_MODE (`convert()` lee `sys.modules[__name__]`,
        # obteniendo la NUEVA instancia con SIMULATION_MODE=True,
        # mientras los otros tests mutan la VIEJA).
        # Solución: restaurar la instancia original a sys.modules tras
        # el chequeo. Garantiza identidad de módulo en toda la suite.
        original = sys.modules.get("aeth3r_core.tick.forex")
        try:
            if "aeth3r_core.tick.forex" in sys.modules:
                del sys.modules["aeth3r_core.tick.forex"]
            before = set(sys.modules)
            import aeth3r_core.tick.forex  # noqa: F401
            after = set(sys.modules)
            new = after - before
            forbidden = {"requests", "urllib3", "httpx", "aiohttp",
                         "pandas", "pandas_datareader", "yfinance",
                         "flask", "sqlalchemy", "psycopg2", "psycopg",
                         "socketio", "flask_socketio", "numpy"}
            leaked = forbidden & {m.split(".")[0] for m in new}
            self.assertEqual(leaked, set(),
                             f"módulo debe ser puro; leaked={leaked}")
        finally:
            if original is not None:
                sys.modules["aeth3r_core.tick.forex"] = original

    def test_module_ast_only_allowed_imports(self):
        with open(forex_mod.__file__) as f:
            tree = ast.parse(f.read())
        allowed = ("math", "dataclasses", "typing", "__future__", "sys")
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

    def test_no_network_calls_in_ast(self):
        # Auditoría AST: ningún `import requests/urllib/httpx/...` ni
        # llamada a esos namespaces. Más estricto y sin falsos positivos
        # del docstring (que MENCIONA esos nombres como "prohibidos").
        with open(forex_mod.__file__) as f:
            tree = ast.parse(f.read())
        forbidden_names = {"requests", "urllib", "urllib2", "urllib3",
                           "httpx", "aiohttp", "yfinance",
                           "pandas_datareader", "pandas"}
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    root = alias.name.split(".")[0]
                    self.assertNotIn(root, forbidden_names,
                                     f"forbidden import: {alias.name}")
            elif isinstance(node, ast.ImportFrom):
                m = node.module or ""
                root = m.split(".")[0]
                self.assertNotIn(root, forbidden_names,
                                 f"forbidden import-from: {m}")
            elif isinstance(node, ast.Call):
                # Detectar llamadas tipo `requests.get(...)`.
                func = node.func
                if isinstance(func, ast.Attribute) and isinstance(func.value, ast.Name):
                    self.assertNotIn(
                        func.value.id, forbidden_names,
                        f"forbidden call: {func.value.id}.{func.attr}"
                    )


# ─── §2 simulation_mode obligatorio ─────────────────────────────────


class TestSimulationMode(unittest.TestCase):
    def test_simulation_mode_is_true(self):
        self.assertIs(SIMULATION_MODE, True)
        self.assertIs(forex_mod.SIMULATION_MODE, True)

    def test_disclaimer_constant_canonical(self):
        self.assertEqual(SIMULATION_DISCLAIMER, "NO REAL — SIMULATION ONLY")

    def test_convert_fails_if_simulation_mode_disabled(self):
        # Patch temporal del módulo. Restaurar al final.
        original = forex_mod.SIMULATION_MODE
        try:
            forex_mod.SIMULATION_MODE = False  # type: ignore[misc]
            with self.assertRaises(ValueError) as ctx:
                convert(100.0, "USD", "EUR")
            self.assertIn("simulation_mode_disabled", str(ctx.exception))
        finally:
            forex_mod.SIMULATION_MODE = original  # type: ignore[misc]

    def test_convert_fails_if_simulation_mode_truthy_but_not_True(self):
        # Solo `True` exacto debe permitir. `1`, `"True"`, etc no.
        original = forex_mod.SIMULATION_MODE
        try:
            forex_mod.SIMULATION_MODE = 1  # type: ignore[misc]
            with self.assertRaises(ValueError):
                convert(100.0, "USD", "EUR")
        finally:
            forex_mod.SIMULATION_MODE = original  # type: ignore[misc]


# ─── §3 Currencies y orden ──────────────────────────────────────────


class TestSupportedCurrencies(unittest.TestCase):
    def test_currencies_count_exactly_9(self):
        self.assertEqual(len(SUPPORTED_CURRENCIES), 9)

    def test_currencies_exact_order(self):
        self.assertEqual(
            SUPPORTED_CURRENCIES,
            ("USD", "EUR", "CNY", "RUB", "INR", "ZAR", "BRL", "JPY", "GBP"),
        )

    def test_brics_subset_present(self):
        for c in ("CNY", "RUB", "INR", "ZAR", "BRL"):
            self.assertIn(c, SUPPORTED_CURRENCIES,
                          f"BRICS {c} debe estar presente")

    def test_supported_currencies_helper_returns_tuple(self):
        result = supported_currencies()
        self.assertIsInstance(result, tuple)
        self.assertEqual(result, SUPPORTED_CURRENCIES)

    def test_rates_cover_all_currencies(self):
        for c in SUPPORTED_CURRENCIES:
            self.assertIn(c, SYMBOLIC_RATES_TO_USD)
            self.assertIsInstance(SYMBOLIC_RATES_TO_USD[c], float)
            self.assertGreater(SYMBOLIC_RATES_TO_USD[c], 0.0)

    def test_usd_rate_is_unit(self):
        self.assertEqual(SYMBOLIC_RATES_TO_USD["USD"], 1.0)


# ─── §4 Metadata ────────────────────────────────────────────────────


class TestMetadata(unittest.TestCase):
    REQUIRED_FIELDS = (
        "code", "name", "jurisdiction", "monetary_pole",
        "is_brics", "is_simulated",
    )

    def test_metadata_complete_for_all_currencies(self):
        for c in SUPPORTED_CURRENCIES:
            md = currency_metadata(c)
            for f in self.REQUIRED_FIELDS:
                self.assertIn(f, md, f"{c} falta campo {f}")
            self.assertEqual(md["code"], c)
            self.assertTrue(md["is_simulated"],
                            f"{c} debe declararse simulated")

    def test_brics_flag_correct(self):
        brics_codes = {"CNY", "RUB", "INR", "ZAR", "BRL"}
        for c in SUPPORTED_CURRENCIES:
            md = currency_metadata(c)
            expected = c in brics_codes
            self.assertEqual(
                md["is_brics"], expected,
                f"{c}: is_brics esperado {expected}, got {md['is_brics']}"
            )

    def test_metadata_unknown_currency_raises(self):
        with self.assertRaises(ValueError) as ctx:
            currency_metadata("XXX")
        self.assertIn("currency_not_supported", str(ctx.exception))

    def test_currency_metadata_returns_copy_not_reference(self):
        md = currency_metadata("USD")
        md["code"] = "MUTATED"
        # Llamada subsiguiente devuelve dato original.
        self.assertEqual(currency_metadata("USD")["code"], "USD")


# ─── §5 is_supported_currency ───────────────────────────────────────


class TestIsSupported(unittest.TestCase):
    def test_supported_returns_true(self):
        for c in SUPPORTED_CURRENCIES:
            self.assertTrue(is_supported_currency(c))

    def test_unsupported_returns_false(self):
        for c in ("XXX", "BTC", "USDT", "e-CNY", "", "usd"):
            self.assertFalse(is_supported_currency(c),
                             f"{c!r} no debe estar soportada")

    def test_non_string_returns_false(self):
        for v in (None, 42, 1.5, True, [], {}):
            self.assertFalse(is_supported_currency(v))


# ─── §6 convert() ───────────────────────────────────────────────────


class TestConvert(unittest.TestCase):
    def test_convert_returns_forex_conversion(self):
        result = convert(100.0, "USD", "EUR")
        self.assertIsInstance(result, ForexConversion)

    def test_disclaimer_present_in_result(self):
        result = convert(100.0, "USD", "EUR")
        self.assertEqual(result.disclaimer, SIMULATION_DISCLAIMER)
        self.assertIn("SIMULATION", result.disclaimer)

    def test_simulation_mode_true_in_result(self):
        result = convert(100.0, "USD", "EUR")
        self.assertIs(result.simulation_mode, True)

    def test_identity_conversion_usd_to_usd(self):
        result = convert(123.45, "USD", "USD")
        self.assertEqual(result.converted_amount, 123.45)
        self.assertEqual(result.rate, 1.0)

    def test_identity_conversion_for_each_currency(self):
        for c in SUPPORTED_CURRENCIES:
            result = convert(50.0, c, c)
            self.assertAlmostEqual(result.converted_amount, 50.0,
                                   places=9)
            self.assertAlmostEqual(result.rate, 1.0, places=9)

    def test_zero_amount_allowed(self):
        result = convert(0.0, "USD", "EUR")
        self.assertEqual(result.converted_amount, 0.0)

    def test_int_amount_accepted(self):
        result = convert(100, "USD", "EUR")  # int, no float
        self.assertIsInstance(result.amount, float)

    def test_amount_negative_fails(self):
        with self.assertRaises(ValueError) as ctx:
            convert(-1.0, "USD", "EUR")
        self.assertIn("amount_negative", str(ctx.exception))

    def test_amount_not_numeric_string_fails(self):
        with self.assertRaises(ValueError) as ctx:
            convert("100", "USD", "EUR")  # type: ignore[arg-type]
        self.assertIn("amount_not_numeric", str(ctx.exception))

    def test_amount_not_numeric_none_fails(self):
        with self.assertRaises(ValueError):
            convert(None, "USD", "EUR")  # type: ignore[arg-type]

    def test_amount_bool_rejected(self):
        # bool es subclase de int en Python; NO aceptarlo como cantidad.
        with self.assertRaises(ValueError) as ctx:
            convert(True, "USD", "EUR")  # type: ignore[arg-type]
        self.assertIn("amount_not_numeric", str(ctx.exception))

    def test_amount_nan_fails(self):
        with self.assertRaises(ValueError):
            convert(float("nan"), "USD", "EUR")

    def test_amount_inf_fails(self):
        with self.assertRaises(ValueError):
            convert(float("inf"), "USD", "EUR")

    def test_unsupported_from_currency_fails(self):
        with self.assertRaises(ValueError) as ctx:
            convert(100.0, "XXX", "USD")
        self.assertIn("currency_not_supported", str(ctx.exception))

    def test_unsupported_to_currency_fails(self):
        with self.assertRaises(ValueError) as ctx:
            convert(100.0, "USD", "XXX")
        self.assertIn("currency_not_supported", str(ctx.exception))

    def test_cbdc_is_not_convertible(self):
        # CBDCs declaradas en DIGITAL_CURRENCY_REFERENCES no son
        # divisas spot; convert() debe rechazarlas.
        for cbdc in ("e-CNY", "digital_ruble", "digital_rupee", "Drex"):
            with self.assertRaises(ValueError) as ctx:
                convert(100.0, cbdc, "USD")
            self.assertIn("currency_not_supported", str(ctx.exception),
                          f"CBDC {cbdc} debe rechazarse")


# ─── §7 Reversibilidad A → B → A ────────────────────────────────────


class TestReversibility(unittest.TestCase):
    def test_reversibility_for_all_pairs(self):
        for a in SUPPORTED_CURRENCIES:
            for b in SUPPORTED_CURRENCIES:
                amount = 1000.0
                step1 = convert(amount, a, b)
                step2 = convert(step1.converted_amount, b, a)
                self.assertTrue(
                    math.isclose(step2.converted_amount, amount,
                                 rel_tol=REVERSIBILITY_TOLERANCE,
                                 abs_tol=REVERSIBILITY_TOLERANCE),
                    f"reversibilidad falla para {a}→{b}→{a}: "
                    f"{amount} vs {step2.converted_amount}"
                )

    def test_brics_internal_reversibility(self):
        brics = ("CNY", "RUB", "INR", "ZAR", "BRL")
        for a in brics:
            for b in brics:
                step1 = convert(500.0, a, b)
                step2 = convert(step1.converted_amount, b, a)
                self.assertAlmostEqual(step2.converted_amount, 500.0,
                                       places=6)


# ─── §8 ForexConversion frozen ──────────────────────────────────────


class TestForexConversionFrozen(unittest.TestCase):
    def test_dataclass_is_frozen(self):
        fc = convert(100.0, "USD", "EUR")
        with self.assertRaises(FrozenInstanceError):
            fc.converted_amount = 999.0  # type: ignore[misc]

    def test_dataclass_fields_canonical(self):
        fc = convert(100.0, "USD", "EUR")
        for field_name in ("amount", "from_currency", "to_currency",
                           "converted_amount", "rate", "simulation_mode",
                           "disclaimer"):
            self.assertTrue(hasattr(fc, field_name),
                            f"falta field {field_name}")


# ─── §9 Digital currency references (CBDCs) ─────────────────────────


class TestDigitalCurrencyReferences(unittest.TestCase):
    def test_digital_refs_exist(self):
        refs = digital_currency_references()
        self.assertIsInstance(refs, dict)
        self.assertGreater(len(refs), 0)

    def test_required_cbdcs_present(self):
        refs = digital_currency_references()
        for cbdc in ("e-CNY", "digital_ruble", "digital_rupee", "Drex"):
            self.assertIn(cbdc, refs, f"CBDC {cbdc} debe estar registrada")

    def test_cbdcs_marked_not_convertible(self):
        for cbdc, md in DIGITAL_CURRENCY_REFERENCES.items():
            self.assertFalse(md["convertible_in_forex_table"],
                             f"{cbdc} NO debe ser convertible")
            self.assertEqual(md["category"], "digital_currency_reference")

    def test_cbdcs_not_in_supported_currencies(self):
        for cbdc in DIGITAL_CURRENCY_REFERENCES:
            self.assertNotIn(cbdc, SUPPORTED_CURRENCIES,
                             f"CBDC {cbdc} NO debe estar en spot table")

    def test_cbdcs_have_issuer(self):
        for cbdc, md in DIGITAL_CURRENCY_REFERENCES.items():
            self.assertIn("issuer", md, f"{cbdc} falta issuer")
            self.assertTrue(md["issuer"], f"{cbdc} issuer vacío")

    def test_cbdcs_marked_simulated(self):
        for cbdc, md in DIGITAL_CURRENCY_REFERENCES.items():
            self.assertTrue(md["is_simulated"],
                            f"{cbdc} debe declararse simulated")

    def test_digital_refs_returns_copy(self):
        refs = digital_currency_references()
        refs["e-CNY"]["code"] = "MUTATED"
        # Llamada subsiguiente devuelve dato original.
        self.assertEqual(
            digital_currency_references()["e-CNY"]["code"], "e-CNY"
        )


# ─── §10 No live data / no timestamps ───────────────────────────────


class TestNoLiveData(unittest.TestCase):
    """Auditoría defensiva: el módulo NO debe contener referencias a
    datos en tiempo real, timestamps de mercado, ni APIs externas."""

    def test_no_market_timestamp_field_in_result(self):
        fc = convert(100.0, "USD", "EUR")
        forbidden = {"timestamp", "market_time", "fetched_at",
                     "source_url", "api_endpoint", "live"}
        for attr in forbidden:
            self.assertFalse(hasattr(fc, attr),
                             f"ForexConversion NO debe exponer {attr}")

    def test_no_market_data_keywords_in_metadata(self):
        for c in SUPPORTED_CURRENCIES:
            md = currency_metadata(c)
            forbidden_keys = {"timestamp", "market_time", "live_rate",
                              "source", "fetched_at"}
            leaked = set(md) & forbidden_keys
            self.assertEqual(
                leaked, set(),
                f"{c} metadata NO debe incluir {leaked}"
            )


# ─── §11 Hardening (post code review) ───────────────────────────────


class TestMetadataSchemaInvariants(unittest.TestCase):
    """Hardening C2.2.X: enforcement de vocabulario y schema."""

    def test_metadata_keys_exactly_match_supported(self):
        # `_CURRENCY_METADATA` debe cubrir EXACTAMENTE las divisas
        # soportadas (ni más ni menos). Bloquea drift entre constantes.
        meta_keys = set(_forex_internal._CURRENCY_METADATA.keys())
        supported = set(SUPPORTED_CURRENCIES)
        self.assertEqual(meta_keys, supported,
                         f"metadata vs supported divergen: "
                         f"only_in_meta={meta_keys - supported}, "
                         f"only_in_supported={supported - meta_keys}")

    def test_rates_keys_exactly_match_supported(self):
        rate_keys = set(SYMBOLIC_RATES_TO_USD.keys())
        supported = set(SUPPORTED_CURRENCIES)
        self.assertEqual(rate_keys, supported,
                         f"rates vs supported divergen: "
                         f"only_in_rates={rate_keys - supported}, "
                         f"only_in_supported={supported - rate_keys}")

    def test_monetary_pole_vocabulary_closed(self):
        # Anti-Goodhart: `monetary_pole` debe pertenecer al vocab cerrado
        # `MONETARY_POLES`. Cualquier valor nuevo requiere actualizar el
        # set explícitamente.
        for c in SUPPORTED_CURRENCIES:
            md = currency_metadata(c)
            self.assertIn(md["monetary_pole"], MONETARY_POLES,
                          f"{c}: monetary_pole={md['monetary_pole']!r} "
                          f"fuera del vocabulario cerrado {MONETARY_POLES}")

    def test_monetary_poles_constant_is_frozenset(self):
        # Inmutabilidad: nadie puede `.add()` un polo nuevo en runtime.
        self.assertIsInstance(MONETARY_POLES, frozenset)


class TestSimulationModeGuardDefensive(unittest.TestCase):
    """Hardening: si `sys.modules[__name__]` desaparece (corrupción
    de namespace, import roto), `convert()` debe degradar a error
    tipificado, no KeyError."""

    def test_convert_handles_missing_sys_modules_entry(self):
        original = sys.modules.pop("aeth3r_core.tick.forex", None)
        try:
            with self.assertRaises(ValueError) as ctx:
                convert(100.0, "USD", "EUR")
            self.assertIn("simulation_mode_disabled", str(ctx.exception))
        finally:
            if original is not None:
                sys.modules["aeth3r_core.tick.forex"] = original


class TestNumericalBoundaryRobustness(unittest.TestCase):
    """Hardening: documentar comportamiento en montos extremos para
    informar el diseño del vault schema C2.2.Y."""

    def test_very_large_amount_does_not_overflow(self):
        # 1e15 USD → cualquier divisa, no debe ser inf.
        for c in SUPPORTED_CURRENCIES:
            r = convert(1e15, "USD", c)
            self.assertTrue(math.isfinite(r.converted_amount),
                            f"USD→{c} con 1e15 produjo {r.converted_amount}")

    def test_very_small_amount_preserves_zero_or_subnormal(self):
        # 1e-15 USD → debe mantenerse finito y >= 0.
        for c in SUPPORTED_CURRENCIES:
            r = convert(1e-15, "USD", c)
            self.assertTrue(math.isfinite(r.converted_amount))
            self.assertGreaterEqual(r.converted_amount, 0.0)

    def test_extreme_pair_reversibility_within_tolerance(self):
        # Par "patológico": divisas con tasas muy distintas (RUB↔GBP).
        # Verificar reversibilidad incluso con montos en extremos.
        for amount in (1e-9, 1.0, 1e9):
            r1 = convert(amount, "RUB", "GBP")
            r2 = convert(r1.converted_amount, "GBP", "RUB")
            self.assertTrue(
                math.isclose(r2.converted_amount, amount,
                             rel_tol=1e-9, abs_tol=1e-12),
                f"RUB→GBP→RUB falla con amount={amount}: "
                f"got {r2.converted_amount}"
            )


if __name__ == "__main__":
    unittest.main()
