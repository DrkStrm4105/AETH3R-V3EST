"""
Tests funcionales del IntellectualPortfolio L7 (post-fase A1, post-retiro shim).

Cubre:
  - Endpoint /api/quantum-market/assets serializa números JSON (no Decimal raw).
  - Endpoint /api/quantum-market/portfolio expone los 11 activos QM-XXX.
  - REGRESIÓN NEGATIVA: el path legacy `aeth3r_core.L7_state.quantum_market`
    YA NO existe (shim eliminado en fase C, sesión 2026-05-06).
    Garantiza retiro intencional y evita reintroducción accidental.
"""
import importlib
import json
import unittest


class IntellectualPortfolioAPITests(unittest.TestCase):
    """Endpoints L7 narrativo (in-memory, 11 activos QM-XXX)."""

    def test_assets_endpoint_serializes_total_value_as_number(self):
        """`total_value` y `projected_value` deben ser float/int, no Decimal."""
        from app import app
        client = app.test_client()
        resp = client.get('/api/quantum-market/assets')
        self.assertEqual(resp.status_code, 200)
        payload = json.loads(resp.data)
        self.assertTrue(payload.get('success'))
        self.assertIsInstance(payload['total_value'], (int, float),
                              f"total_value debe ser numérico, no {type(payload['total_value'])}")
        self.assertIsInstance(payload['projected_value'], (int, float),
                              f"projected_value debe ser numérico, no {type(payload['projected_value'])}")
        self.assertGreater(payload['total_value'], 0)
        self.assertGreater(payload['projected_value'], payload['total_value'])

    def test_portfolio_endpoint_returns_11_assets(self):
        """Smoke: /portfolio expone los 11 activos QM-XXX narrativos."""
        from app import app
        client = app.test_client()
        resp = client.get('/api/quantum-market/portfolio')
        self.assertEqual(resp.status_code, 200)
        payload = json.loads(resp.data)
        self.assertTrue(payload.get('success'))
        self.assertEqual(payload.get('total_assets'), 11)
        self.assertIsInstance(payload.get('total_current_value_usd'), (int, float))


class LegacyShimRemovalTests(unittest.TestCase):
    """Regresión negativa: el path viejo ya no debe ser importable.

    El shim `aeth3r_core.L7_state.quantum_market` se eliminó en la fase C
    (sesión 2026-05-06) tras auditoría que confirmó 0 consumidores activos.
    Este test impide reintroducción accidental del path legacy."""

    def test_legacy_shim_path_is_no_longer_importable(self):
        """Importar el path viejo debe fallar con ModuleNotFoundError."""
        with self.assertRaises(ModuleNotFoundError) as ctx:
            importlib.import_module('aeth3r_core.L7_state.quantum_market')
        self.assertIn('quantum_market', str(ctx.exception))

    def test_new_canonical_path_remains_importable(self):
        """El path nuevo `intellectual_portfolio` SÍ debe seguir importable."""
        mod = importlib.import_module('aeth3r_core.L7_state.intellectual_portfolio')
        self.assertTrue(hasattr(mod, 'IntellectualPortfolio'))
        self.assertTrue(hasattr(mod, 'get_intellectual_portfolio'))
        self.assertTrue(callable(mod.get_intellectual_portfolio))


if __name__ == '__main__':
    unittest.main()
