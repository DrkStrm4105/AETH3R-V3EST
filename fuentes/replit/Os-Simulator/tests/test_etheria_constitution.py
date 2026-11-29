"""
Falsadores de la capa constitucional Etheria (ETHERIA-Φ-001).

Verdad externa de cada test anclada en el docstring. Etheria es DECLARATIVA: el
verde aqui significa "el sistema DECLARA cumplir", nunca "se demostro que cumple"
(Regla 8 + sello declarativo_no_forense). NOT CRYPTOGRAPHICALLY SECURE.
"""

import unittest

from aeth3r_core.etheria import constitution as C


class TestPosturaEtheria(unittest.TestCase):
    def test_crypto_secure_false(self):
        """Verdad externa: Regla #0. La constitucion no presume seguridad cripto."""
        self.assertIs(C.CRYPTOGRAPHICALLY_SECURE, False)

    def test_nueve_axiomas(self):
        """Verdad externa: Articulos 0-8 = 9 axiomas, ni mas ni menos."""
        self.assertEqual(len(C.AXIOMAS), 9)
        self.assertIn("PUBLICIDAD_MODIFICA_SOLO_VISIBILIDAD", C.AXIOMAS)


class TestValidacionDeclarativa(unittest.TestCase):
    """El validador comprueba DECLARACION, no cumplimiento real."""

    def test_sistema_completo_pasa(self):
        """Verdad externa: declarar todos los axiomas => sin violaciones."""
        config = {a: True for a in C.AXIOMAS}
        r = C.validar_sistema(config)
        self.assertEqual(r["violaciones"], [])
        self.assertEqual(r["estado"], "ETHEREA_DECLARADA")

    def test_sistema_completo_calidad_0925(self):
        """Verdad externa: con todo declarado, el escalar declarativo es 0.925
        (1.0*0.35 + 0.9*0.25 + 0.8*0.25 + 1.0*0.15)."""
        r = C.validar_sistema({a: True for a in C.AXIOMAS})
        self.assertEqual(r["calidad"], 0.925)

    def test_sistema_incompleto_falla(self):
        """Verdad externa: declarar solo un axioma => el resto son violaciones."""
        r = C.validar_sistema({"CLIMA_NUNCA_MIENTE": True})
        self.assertNotEqual(r["violaciones"], [])
        self.assertEqual(r["estado"], "RECHAZADO_DECLARATIVO")
        self.assertEqual(len(r["violaciones"]), len(C.AXIOMAS) - 1)

    def test_config_vacia_viola_todo(self):
        """Verdad externa: no declarar nada => todos los axiomas violados."""
        r = C.validar_sistema({})
        self.assertEqual(len(r["violaciones"]), len(C.AXIOMAS))

    def test_sello_es_declarativo_no_forense(self):
        """Verdad externa: el sello debe declarar honestamente que NO es forense."""
        r = C.validar_sistema({a: True for a in C.AXIOMAS})
        self.assertEqual(r["sello"], "declarativo_no_forense")
        self.assertIs(r["crypto_secure"], False)


if __name__ == "__main__":
    unittest.main(verbosity=2)
