"""
Falsadores de la evidencia/clima de Etheria (ETHERIA-Φ-001).

El escalar de calidad es DECLARATIVO y NO el health_metric vector del tick (C2.2.3,
anti-Goodhart). El clima usa labels ASCII (sin emojis) por preferencia del proyecto.
"""

import unittest

from aeth3r_core.etheria import evidence as E


class TestCalidadEvidencia(unittest.TestCase):
    def test_calidad_david_0925(self):
        """Verdad externa: caso 'david' (1.0, 0.9, 0.8, 1.0) = 0.925 exacto."""
        q = E.calcular_calidad_evidencia(1.0, 0.9, 0.8, 1.0)
        self.assertEqual(q, 0.925)

    def test_pesos_suman_uno(self):
        """Verdad externa: una media ponderada honesta debe sumar 1.0."""
        self.assertAlmostEqual(sum(E.PESOS_CALIDAD.values()), 1.0, places=9)

    def test_todo_cero_es_cero(self):
        self.assertEqual(E.calcular_calidad_evidencia(), 0.0)


class TestClima(unittest.TestCase):
    """Umbrales: >=0.85 SOL, >=0.60 PARCIAL, resto TORMENTA."""

    def test_sol(self):
        self.assertEqual(E.clima(0.925), E.CLIMA_SOL)
        self.assertEqual(E.clima(0.85), E.CLIMA_SOL)  # frontera inclusiva

    def test_parcial(self):
        self.assertEqual(E.clima(0.70), E.CLIMA_PARCIAL)
        self.assertEqual(E.clima(0.60), E.CLIMA_PARCIAL)  # frontera inclusiva

    def test_tormenta(self):
        self.assertEqual(E.clima(0.59), E.CLIMA_TORMENTA)
        self.assertEqual(E.clima(0.0), E.CLIMA_TORMENTA)

    def test_clima_sin_emojis(self):
        """Verdad externa: preferencia del proyecto = sin emojis. Solo ASCII."""
        for label in (E.CLIMA_SOL, E.CLIMA_PARCIAL, E.CLIMA_TORMENTA):
            self.assertTrue(label.isascii(), f"label con no-ASCII: {label!r}")


class TestPublicidadNoModificaScore(unittest.TestCase):
    """Axioma PUBLICIDAD_MODIFICA_SOLO_VISIBILIDAD."""

    def test_score_intacto(self):
        """Verdad externa: la publicidad jamas altera el score de evidencia."""
        r = E.aplicar_publicidad(score_evidencia=0.5, visibility_boost=100.0)
        self.assertEqual(r["score_evidencia"], 0.5)
        self.assertEqual(r["visibility_boost"], 100.0)
        self.assertIs(r["score_modificado"], False)


if __name__ == "__main__":
    unittest.main(verbosity=2)
