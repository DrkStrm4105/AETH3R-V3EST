"""Regresión D3 (sesión 2026-05-06): POST /api/heartbeat debe estar gateado.

Sin esto, la cadena execute_heartbeat → _pulse_ssb_orchestrator → advance_vortex
→ _attempt_real_patent_registration → qm.register_patent permite que cualquier
cliente sin token mute patentes reales (mismo gap que H4/D2, indirecto).
"""
import os
import unittest


class HeartbeatAuthGateTests(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        if not os.environ.get('DATABASE_URL'):
            raise unittest.SkipTest("DATABASE_URL no configurado")
        from app import app
        cls.app = app
        cls.client = app.test_client()
        if not getattr(app, 'master_token', None):
            raise unittest.SkipTest("Auth no inicializado en este entorno")

    def test_post_heartbeat_without_token_returns_401(self):
        """POST /api/heartbeat sin Authorization debe devolver 401."""
        resp = self.client.post('/api/heartbeat', json={})
        self.assertEqual(
            resp.status_code, 401,
            f"Bypass D3: POST /api/heartbeat sin token devolvió {resp.status_code}, "
            f"esperado 401. Response: {resp.get_data(as_text=True)[:200]}"
        )

    def test_post_vortex_advance_without_token_returns_401(self):
        """Regresión D2: POST /api/vortex/advance sin token sigue gateado."""
        resp = self.client.post('/api/vortex/advance', json={})
        self.assertEqual(resp.status_code, 401)

    def test_get_vortex_status_without_token_returns_200(self):
        """GET /api/vortex/status (lectura) NO debe estar gateado."""
        resp = self.client.get('/api/vortex/status')
        self.assertEqual(resp.status_code, 200)


if __name__ == '__main__':
    unittest.main()
