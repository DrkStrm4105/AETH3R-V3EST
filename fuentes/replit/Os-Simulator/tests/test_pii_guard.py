"""
Falsadores del PII guard basico (F_HOLO-5).

Verdad externa: el guardia detecta PII EVIDENTE (email/telefono/tarjeta/DNI/SSN/IPv4)
y deja pasar texto limpio. Es HEURISTICO: pasar scan() NO garantiza ausencia de PII
(no se testea como garantia, sino como deteccion de patrones comunes). Los hallazgos
se devuelven REDACTADOS (no re-emiten PII cruda).
"""

import unittest

from aeth3r_core import pii_guard as P


class TestDeteccionPII(unittest.TestCase):
    def test_email_detectado(self):
        self.assertTrue(P.contains_pii("contacto: david@example.com por favor"))

    def test_ssn_detectado(self):
        self.assertTrue(P.contains_pii("SSN 123-45-6789"))

    def test_tarjeta_detectada(self):
        self.assertTrue(P.contains_pii("pago 4111 1111 1111 1111"))

    def test_dni_detectado(self):
        self.assertTrue(P.contains_pii("DNI 12345678Z"))

    def test_ipv4_detectada(self):
        self.assertTrue(P.contains_pii("origen 192.168.1.42"))

    def test_pii_en_estructura_anidada(self):
        """Verdad externa: la PII oculta en un dict/list tambien se detecta."""
        payload = {"nota": "ok", "datos": ["limpio", {"correo": "a@b.co"}]}
        self.assertTrue(P.contains_pii(payload))


class TestTextoLimpio(unittest.TestCase):
    def test_texto_sin_pii_pasa(self):
        self.assertFalse(P.contains_pii("axioma: el clima nunca miente"))

    def test_numero_corto_no_es_tarjeta(self):
        """Verdad externa: 'basico' debe bajar falsos positivos triviales."""
        self.assertFalse(P.contains_pii("pedido numero 42"))

    def test_estructura_limpia_pasa(self):
        self.assertFalse(P.contains_pii({"a": "hola", "b": [1, 2, 3]}))


class TestRedaccion(unittest.TestCase):
    def test_hallazgo_no_reemite_pii_cruda(self):
        """Verdad externa: un guardia de PII no debe re-emitir la PII en claro."""
        hallazgos = P.scan("email david@example.com")
        self.assertTrue(hallazgos)
        for h in hallazgos:
            self.assertNotIn("david@example.com", h["muestra_redactada"])
            self.assertIn("*", h["muestra_redactada"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
