"""
tests/test_tick_measurement_catalog.py — C2.2.1 catálogo de claves canónicas

Verifica el módulo PURO `aeth3r_core/tick/measurement.py`:
- import limpio (sin numpy, flask, DB, adapters)
- catálogo bien formado
- helpers correctos
- anti-Goodhart: health_metric escalar NO es canónico
- HEALTH_VECTOR_KEYS tiene exactamente 7 componentes
"""

from __future__ import annotations

import re
import sys
import unittest


class TestMeasurementCatalogImport(unittest.TestCase):
    """§Test 1: import limpio."""

    def test_import_does_not_pull_runtime_deps(self):
        # Limpiar el módulo si ya está cargado para forzar fresh import
        for mod_name in list(sys.modules):
            if mod_name == "aeth3r_core.tick.measurement":
                del sys.modules[mod_name]

        # Verificar que numpy/flask/sqlalchemy/psycopg2 NO se cargan al importar
        before = set(sys.modules)
        import aeth3r_core.tick.measurement  # noqa: F401
        after = set(sys.modules)
        new_modules = after - before

        forbidden = {"numpy", "flask", "sqlalchemy", "psycopg2", "psycopg"}
        leaked = forbidden & {m.split(".")[0] for m in new_modules}
        self.assertEqual(
            leaked, set(),
            f"measurement.py debe ser puro; importó deps prohibidas: {leaked}"
        )


class TestCanonicalKeysPresence(unittest.TestCase):
    """§Tests 2-4: claves canónicas, desconocidas, grupos."""

    def setUp(self):
        from aeth3r_core.tick import measurement as m
        self.m = m

    def test_all_known_keys_pass_canonical_check(self):
        for key in self.m.ALL_CANONICAL_KEYS:
            with self.subTest(key=key):
                self.assertTrue(
                    self.m.is_canonical_measurement_key(key),
                    f"clave canónica '{key}' debe pasar is_canonical_measurement_key"
                )

    def test_unknown_keys_dont_pass(self):
        bogus_keys = [
            "foo",
            "bar_baz",
            "physical",                    # prefijo solo, no canónica
            "health_metric",               # ¡el escalar prohibido!
            "wallet_klein_spillover",      # local de adapter
            "PhysicalCostKwh",             # CamelCase, no snake_case
            "",                            # vacío
        ]
        for key in bogus_keys:
            with self.subTest(key=key):
                self.assertFalse(
                    self.m.is_canonical_measurement_key(key),
                    f"clave no-canónica '{key}' NO debe pasar"
                )

    def test_each_key_belongs_to_its_group(self):
        expected_groups = {
            "physical": self.m.PHYSICAL_KEYS,
            "economic": self.m.ECONOMIC_KEYS,
            "health": self.m.HEALTH_KEYS,
            "transformation": self.m.TRANSFORMATION_KEYS,
            "transition": self.m.TRANSITION_KEYS,
            "network": self.m.NETWORK_KEYS,
        }
        for group_name, group_keys in expected_groups.items():
            for key in group_keys:
                with self.subTest(group=group_name, key=key):
                    self.assertEqual(
                        self.m.measurement_group(key),
                        group_name,
                        f"clave '{key}' debe pertenecer al grupo '{group_name}'"
                    )

    def test_unknown_key_returns_none_group(self):
        self.assertIsNone(self.m.measurement_group("foo"))
        self.assertIsNone(self.m.measurement_group("health_metric"))


class TestHealthVectorAntiGoodhart(unittest.TestCase):
    """§Tests 5-6: health_metric escalar NO canónico, HEALTH_VECTOR_KEYS exactamente 7."""

    def setUp(self):
        from aeth3r_core.tick import measurement as m
        self.m = m

    def test_health_metric_scalar_is_not_canonical(self):
        """Anti-Goodhart: nadie puede declarar health_metric escalar único."""
        self.assertFalse(
            self.m.is_canonical_measurement_key("health_metric"),
            "health_metric escalar único NO debe ser canónica (anti-Goodhart C2.2.3)"
        )
        self.assertNotIn("health_metric", self.m.ALL_CANONICAL_KEYS)
        self.assertNotIn("health_metric", self.m.HEALTH_KEYS)

    def test_health_vector_has_exactly_seven_components(self):
        self.assertEqual(
            len(self.m.HEALTH_VECTOR_KEYS), 7,
            "HEALTH_VECTOR_KEYS debe tener exactamente 7 componentes (C2.2.3)"
        )

    def test_health_vector_keys_match_health_group(self):
        """Los 7 componentes del vector deben coincidir con el grupo health."""
        self.assertEqual(
            set(self.m.HEALTH_VECTOR_KEYS), self.m.HEALTH_KEYS,
            "HEALTH_VECTOR_KEYS y HEALTH_KEYS deben coincidir uno-a-uno"
        )

    def test_health_vector_keys_is_tuple_immutable(self):
        """Garantía de inmutabilidad: tuple, no list."""
        self.assertIsInstance(self.m.HEALTH_VECTOR_KEYS, tuple)


class TestUnknownKeysHelper(unittest.TestCase):
    """§Test 7: helper unknown_measurement_keys."""

    def setUp(self):
        from aeth3r_core.tick import measurement as m
        self.m = m

    def test_empty_measurement_returns_empty_tuple(self):
        self.assertEqual(self.m.unknown_measurement_keys({}), ())

    def test_all_canonical_returns_empty(self):
        measurement = {
            "physical_cost_kwh": 1.0,
            "health_stability": 0.9,
            "tick": 5.0,
        }
        self.assertEqual(self.m.unknown_measurement_keys(measurement), ())

    def test_returns_only_unknown_sorted(self):
        measurement = {
            "physical_cost_kwh": 1.0,           # canónica
            "wallet_klein_spillover": 0.1,      # NO canónica
            "health_metric": 0.95,              # NO canónica (anti-Goodhart)
            "foo_bar": 42.0,                    # NO canónica
            "health_stability": 0.9,            # canónica
        }
        result = self.m.unknown_measurement_keys(measurement)
        self.assertEqual(
            result,
            ("foo_bar", "health_metric", "wallet_klein_spillover"),
            "debe devolver tupla ordenada alfabéticamente con SOLO las no-canónicas"
        )

    def test_result_is_tuple(self):
        result = self.m.unknown_measurement_keys({"x": 1.0})
        self.assertIsInstance(result, tuple)


class TestHasHealthVectorComponent(unittest.TestCase):
    """§Test 8: helper has_health_vector_component."""

    def setUp(self):
        from aeth3r_core.tick import measurement as m
        self.m = m

    def test_empty_measurement_false(self):
        self.assertFalse(self.m.has_health_vector_component({}))

    def test_only_non_health_keys_false(self):
        self.assertFalse(self.m.has_health_vector_component({
            "physical_cost_kwh": 1.0,
            "tick": 5.0,
        }))

    def test_at_least_one_health_component_true(self):
        for key in self.m.HEALTH_VECTOR_KEYS:
            with self.subTest(key=key):
                self.assertTrue(self.m.has_health_vector_component({key: 0.5}))

    def test_health_metric_scalar_alone_false(self):
        """health_metric escalar único NO cuenta como componente del vector."""
        self.assertFalse(
            self.m.has_health_vector_component({"health_metric": 0.95}),
            "health_metric escalar NO debe contar como componente del vector (anti-Goodhart)"
        )

    def test_partial_vector_true(self):
        """Bastan algunos componentes para devolver True."""
        self.assertTrue(self.m.has_health_vector_component({
            "health_stability": 0.9,
            "health_resilience": 0.8,
            "physical_cost_kwh": 1.0,
        }))


class TestCatalogIntegrity(unittest.TestCase):
    """§Tests 9-10: no duplicados entre grupos, snake_case obligatorio."""

    def setUp(self):
        from aeth3r_core.tick import measurement as m
        self.m = m

    def test_no_duplicate_keys_across_groups(self):
        seen: dict[str, str] = {}
        for group_name, group_keys in self.m.CANONICAL_GROUPS.items():
            for key in group_keys:
                if key in seen:
                    self.fail(
                        f"clave '{key}' duplicada entre grupos "
                        f"'{seen[key]}' y '{group_name}'"
                    )
                seen[key] = group_name

    def test_all_keys_snake_case(self):
        snake_re = re.compile(r"^[a-z][a-z0-9]*(_[a-z0-9]+)*$")
        for key in self.m.ALL_CANONICAL_KEYS:
            with self.subTest(key=key):
                self.assertRegex(
                    key, snake_re,
                    f"clave '{key}' debe ser snake_case válido"
                )

    def test_canonical_groups_is_immutable_view(self):
        """CANONICAL_GROUPS debe ser MappingProxy, no dict mutable."""
        with self.assertRaises(TypeError):
            self.m.CANONICAL_GROUPS["evil_new_group"] = frozenset({"x"})  # type: ignore[index]
        with self.assertRaises(TypeError):
            del self.m.CANONICAL_GROUPS["physical"]  # type: ignore[attr-defined]

    def test_all_canonical_keys_count(self):
        """Total esperado por spec C2.2.1: 4+4+7+4+4+6 = 29."""
        expected_total = (
            len(self.m.PHYSICAL_KEYS)
            + len(self.m.ECONOMIC_KEYS)
            + len(self.m.HEALTH_KEYS)
            + len(self.m.TRANSFORMATION_KEYS)
            + len(self.m.TRANSITION_KEYS)
            + len(self.m.NETWORK_KEYS)
        )
        self.assertEqual(
            len(self.m.ALL_CANONICAL_KEYS), expected_total,
            "ALL_CANONICAL_KEYS = unión disjunta de los 6 grupos"
        )
        self.assertEqual(expected_total, 29)


class TestProtocolUntouched(unittest.TestCase):
    """§Test 11 (extra): garantizar que el módulo NO toca Protocol/adapters."""

    def test_protocol_unchanged(self):
        """measurement.py NO importa ni modifica protocol.py."""
        import aeth3r_core.tick.measurement as m
        # Verificar que el módulo no tiene referencias a TickResult/TickSource
        forbidden_names = ["TickResult", "TickSource", "TickContext"]
        for name in forbidden_names:
            self.assertFalse(
                hasattr(m, name),
                f"measurement.py NO debe exponer ni redefinir '{name}'"
            )


if __name__ == "__main__":
    unittest.main()
