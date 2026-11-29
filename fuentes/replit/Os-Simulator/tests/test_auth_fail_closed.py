"""Regresión D4 (sesión 2026-05-06): auth gate debe ser fail-CLOSED.

Pre-fix: cualquier excepción dentro de check_auth_before_request o require_auth
caía a `return None` / `return f(*args, **kwargs)`, dejando pasar la request a
endpoints protegidos sin token válido. Convertía fallo transitorio de DB en
bypass auth.

Post-fix: la excepción devuelve 503 con error explícito. No bypass.
"""
import os
import unittest
from unittest.mock import patch


class AuthFailClosedTests(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        if not os.environ.get('DATABASE_URL'):
            raise unittest.SkipTest("DATABASE_URL no configurado")
        from app import app
        cls.app = app
        cls.client = app.test_client()
        if not getattr(app, 'master_token', None):
            raise unittest.SkipTest("Auth no inicializado en este entorno")

    def test_check_auth_before_request_returns_503_on_validate_exception(self):
        """Si validate_token lanza excepción, gate devuelve 503, no 200."""
        db_persist = getattr(self.app, '_db_persist', None)
        self.assertIsNotNone(db_persist)

        with patch.object(db_persist, 'validate_token',
                          side_effect=RuntimeError("simulated DB outage")):
            resp = self.client.post(
                '/api/quantum-market/register-patent',
                json={'asset_id': 'X', 'office': 'USPTO'},
                headers={'Authorization': 'Bearer fake_token_doesnt_matter'}
            )
        self.assertEqual(
            resp.status_code, 503,
            f"Auth fail-OPEN regresión: esperado 503, obtenido {resp.status_code}. "
            f"Body: {resp.get_data(as_text=True)[:200]}"
        )

    def test_auth_gate_wrapper_fails_closed_on_outer_exception(self):
        """Regresión D5: si _is_protected_path lanza excepción ANTES del try
        interno de check_auth_before_request, el wrapper en app.py debe
        devolver 503, no dejar pasar la request."""
        with patch('server.auth._is_protected_path',
                   side_effect=RuntimeError("simulated outer auth error")):
            resp = self.client.post(
                '/api/quantum-market/register-patent',
                json={'asset_id': 'X', 'office': 'USPTO'}
            )
        self.assertEqual(
            resp.status_code, 503,
            f"D5 wrapper fail-OPEN regresión: esperado 503, obtenido "
            f"{resp.status_code}. Body: {resp.get_data(as_text=True)[:200]}"
        )


if __name__ == '__main__':
    unittest.main()
