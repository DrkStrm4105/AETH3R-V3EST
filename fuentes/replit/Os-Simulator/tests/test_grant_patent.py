"""
Tests para QuantumMarket.grant_patent — endpoint PATENT_GRANTED.

Verifica:
  1. Happy path: PENDING → GRANTED activa multiplicador ×1.5.
  2. Idempotencia: re-grant de la misma office devuelve conflict.
  3. Validación de inputs: asset_id inválido / office inválida → not_found.
  4. Pre-condición: no se puede grant sin haber registrado primero.
  5. Multi-office: cada office se concede de forma independiente.
  6. Snapshot+rollback: si la persistencia falla, memoria revierte intacta.
  7. asset.patent_status pasa a PATENT_GRANTED cuando AL MENOS una office concede.
"""
from __future__ import annotations

import unittest
from unittest.mock import MagicMock

from aeth3r_core.L4_swarm.quantum_market import (
    QuantumMarket,
    LicenseType,
)


def _fresh_qm() -> QuantumMarket:
    """QuantumMarket sin persistencia (in-memory) para tests deterministas."""
    qm = QuantumMarket()
    qm._persistence_enabled = False
    qm._qmp = None
    return qm


class GrantPatentHappyPathTests(unittest.TestCase):

    def setUp(self):
        self.qm = _fresh_qm()
        self.asset_id = next(iter(self.qm.assets.keys()))
        reg_result = self.qm.register_patent(self.asset_id, 'USPTO')
        self.assertTrue(reg_result['success'], reg_result)

    def test_grant_changes_status_to_granted(self):
        result = self.qm.grant_patent(self.asset_id, 'USPTO')
        self.assertTrue(result['success'], result)
        self.assertEqual(result['registration']['status'], 'GRANTED')
        self.assertIn('granted_timestamp', result['registration'])

    def test_grant_activates_asset_patent_status(self):
        self.assertEqual(
            self.qm.assets[self.asset_id].patent_status,
            LicenseType.PATENT_PENDING
        )
        self.qm.grant_patent(self.asset_id, 'USPTO')
        self.assertEqual(
            self.qm.assets[self.asset_id].patent_status,
            LicenseType.PATENT_GRANTED
        )

    def test_grant_returns_royalty_multiplier(self):
        result = self.qm.grant_patent(self.asset_id, 'USPTO')
        self.assertEqual(result['royalty_multiplier'], 1.5)

    def test_grant_returns_granted_offices_list(self):
        result = self.qm.grant_patent(self.asset_id, 'USPTO')
        self.assertEqual(result['granted_offices'], ['USPTO'])
        self.assertEqual(result['total_granted'], 1)


class GrantPatentIdempotenceTests(unittest.TestCase):

    def setUp(self):
        self.qm = _fresh_qm()
        self.asset_id = next(iter(self.qm.assets.keys()))
        self.qm.register_patent(self.asset_id, 'EPO')
        self.qm.grant_patent(self.asset_id, 'EPO')

    def test_double_grant_returns_conflict(self):
        result = self.qm.grant_patent(self.asset_id, 'EPO')
        self.assertFalse(result['success'])
        self.assertEqual(result['error_kind'], 'conflict')

    def test_idempotent_state_unchanged_after_double_grant(self):
        granted_count_before = sum(
            1 for r in self.qm.patent_registrations
            if r.get('status') == 'GRANTED'
        )
        self.qm.grant_patent(self.asset_id, 'EPO')
        granted_count_after = sum(
            1 for r in self.qm.patent_registrations
            if r.get('status') == 'GRANTED'
        )
        self.assertEqual(granted_count_before, granted_count_after)


class GrantPatentValidationTests(unittest.TestCase):

    def setUp(self):
        self.qm = _fresh_qm()
        self.valid_asset_id = next(iter(self.qm.assets.keys()))

    def test_unknown_asset_returns_not_found(self):
        result = self.qm.grant_patent('NONEXISTENT_ASSET_XXX', 'USPTO')
        self.assertFalse(result['success'])
        self.assertEqual(result['error_kind'], 'not_found')

    def test_unknown_office_returns_not_found(self):
        result = self.qm.grant_patent(self.valid_asset_id, 'FAKE_OFFICE_ZZZ')
        self.assertFalse(result['success'])
        self.assertEqual(result['error_kind'], 'not_found')

    def test_grant_without_register_returns_not_found(self):
        """Pre-condición: debe existir una registration antes de grant."""
        result = self.qm.grant_patent(self.valid_asset_id, 'WIPO')
        self.assertFalse(result['success'])
        self.assertEqual(result['error_kind'], 'not_found')
        self.assertIn('No patent application found', result['error'])

    def test_office_normalization_lowercase(self):
        """Office se normaliza a uppercase antes de buscar."""
        self.qm.register_patent(self.valid_asset_id, 'JPO')
        result = self.qm.grant_patent(self.valid_asset_id, 'jpo')
        self.assertTrue(result['success'], result)


class GrantPatentMultiOfficeTests(unittest.TestCase):

    def setUp(self):
        self.qm = _fresh_qm()
        self.asset_id = next(iter(self.qm.assets.keys()))
        for office in ['USPTO', 'EPO', 'JPO']:
            self.qm.register_patent(self.asset_id, office)

    def test_grant_one_office_does_not_grant_others(self):
        self.qm.grant_patent(self.asset_id, 'USPTO')
        for reg in self.qm.patent_registrations:
            if reg.get('asset_id') == self.asset_id:
                if reg['office'] == 'USPTO':
                    self.assertEqual(reg['status'], 'GRANTED')
                else:
                    self.assertEqual(reg['status'], 'PENDING')

    def test_grant_multiple_offices_independently(self):
        self.qm.grant_patent(self.asset_id, 'USPTO')
        self.qm.grant_patent(self.asset_id, 'EPO')
        result = self.qm.grant_patent(self.asset_id, 'JPO')
        self.assertTrue(result['success'])
        self.assertEqual(set(result['granted_offices']), {'USPTO', 'EPO', 'JPO'})
        self.assertEqual(result['total_granted'], 3)


class GrantPatentRollbackTests(unittest.TestCase):
    """Verifica el patrón snapshot+rollback cuando la persistencia falla."""

    def setUp(self):
        self.qm = _fresh_qm()
        self.asset_id = next(iter(self.qm.assets.keys()))
        self.qm.register_patent(self.asset_id, 'USPTO')

        # Habilita persistencia mockeada que SIEMPRE falla
        self.qm._persistence_enabled = True
        mock_qmp = MagicMock()
        mock_qmp.update_patent_grant_atomic.side_effect = RuntimeError("DB down")
        self.qm._qmp = mock_qmp

    def test_persistence_failure_returns_persistence_error(self):
        result = self.qm.grant_patent(self.asset_id, 'USPTO')
        self.assertFalse(result['success'])
        self.assertEqual(result['error_kind'], 'persistence_error')

    def test_persistence_failure_reverts_registration_status(self):
        self.qm.grant_patent(self.asset_id, 'USPTO')
        target_reg = next(
            r for r in self.qm.patent_registrations
            if r.get('asset_id') == self.asset_id and r.get('office') == 'USPTO'
        )
        self.assertEqual(target_reg['status'], 'PENDING')
        self.assertNotIn('granted_timestamp', target_reg)

    def test_persistence_failure_reverts_asset_status(self):
        status_before = self.qm.assets[self.asset_id].patent_status
        self.qm.grant_patent(self.asset_id, 'USPTO')
        status_after = self.qm.assets[self.asset_id].patent_status
        self.assertEqual(status_before, status_after)
        self.assertEqual(status_after, LicenseType.PATENT_PENDING)


class GrantPatentMultiWorkerRaceTests(unittest.TestCase):
    """Verifica blindaje multi-worker: si DB rechaza por status<>GRANTED
    (otro proceso ya ganó), el core debe devolver conflict, NO persistence_error."""

    def setUp(self):
        self.qm = _fresh_qm()
        self.asset_id = next(iter(self.qm.assets.keys()))
        self.qm.register_patent(self.asset_id, 'CNIPA')

        from server.persistence import PatentAlreadyGrantedError
        self.qm._persistence_enabled = True
        mock_qmp = MagicMock()
        mock_qmp.update_patent_grant_atomic.side_effect = PatentAlreadyGrantedError(
            "lost race"
        )
        self.qm._qmp = mock_qmp

    def test_race_lost_returns_conflict_not_persistence_error(self):
        result = self.qm.grant_patent(self.asset_id, 'CNIPA')
        self.assertFalse(result['success'])
        self.assertEqual(result['error_kind'], 'conflict')
        self.assertIn('multi-worker race', result['error'])

    def test_race_lost_still_reverts_memory_state(self):
        self.qm.grant_patent(self.asset_id, 'CNIPA')
        target_reg = next(
            r for r in self.qm.patent_registrations
            if r.get('asset_id') == self.asset_id and r.get('office') == 'CNIPA'
        )
        self.assertEqual(target_reg['status'], 'PENDING')
        self.assertEqual(
            self.qm.assets[self.asset_id].patent_status,
            LicenseType.PATENT_PENDING
        )


class GrantPatentDBPersistenceTests(unittest.TestCase):
    """Regresión del bug detectado en drill B (Sesión 2026-05-06):
    granted_timestamp se devolvía por la API pero NO se persistía en DB.
    Tras restart, la registration GRANTED quedaba sin timestamp de concesión.

    Estos tests requieren DATABASE_URL real. Verifican que:
      1. update_patent_grant_atomic escribe granted_timestamp en DB.
      2. load_patent_registrations lo recupera para registrations GRANTED.
      3. Para PENDING, granted_timestamp NO aparece (simetría con memoria).
    """

    @classmethod
    def setUpClass(cls):
        import os
        if not os.environ.get('DATABASE_URL'):
            raise unittest.SkipTest("DATABASE_URL no disponible")
        from server.persistence import QuantumMarketPersistence, get_conn
        cls.QMP = QuantumMarketPersistence
        cls.get_conn = staticmethod(get_conn)
        cls.QMP.ensure_tables()

    def setUp(self):
        import time, uuid
        # Sufijo uuid para eliminar riesgo residual de colisión en DB compartida
        # (sugerencia auditor architect_1, sesión 2026-05-06).
        self.asset_id = f"_TEST_GRANT_TS_{int(time.time()*1000)}_{uuid.uuid4().hex[:12]}"
        self.app_num = f"TEST-{self.asset_id}-USPTO"
        self.reg = {
            'application_number': self.app_num,
            'asset_id': self.asset_id,
            'office': 'USPTO',
            'currency': 'USD',
            'registration_fee': 1600,
            'annual_maintenance': 400,
            'status': 'PENDING',
            'timestamp': time.time(),
        }
        self.QMP.save_patent_atomic(
            self.reg, self.asset_id, ['USPTO'], 'PATENT_PENDING', 0, 0.0
        )

    def tearDown(self):
        with self.get_conn() as conn:
            cur = conn.cursor()
            cur.execute(
                "DELETE FROM qm_patent_registrations WHERE asset_id = %s",
                (self.asset_id,)
            )
            cur.execute(
                "DELETE FROM qm_asset_state WHERE asset_id = %s",
                (self.asset_id,)
            )

    def test_pending_registration_has_no_granted_timestamp(self):
        rows = self.QMP.load_patent_registrations()
        target = next(r for r in rows if r['application_number'] == self.app_num)
        self.assertEqual(target['status'], 'PENDING')
        self.assertNotIn('granted_timestamp', target)

    def test_guard_rejects_none_timestamp(self):
        with self.assertRaises(ValueError):
            self.QMP.update_patent_grant_atomic(
                self.app_num, None, self.asset_id, ['USPTO'],
                'PATENT_GRANTED', 0, 0.0
            )

    def test_guard_rejects_zero_timestamp(self):
        with self.assertRaises(ValueError):
            self.QMP.update_patent_grant_atomic(
                self.app_num, 0, self.asset_id, ['USPTO'],
                'PATENT_GRANTED', 0, 0.0
            )

    def test_grant_persists_timestamp_to_db(self):
        import time
        gt = time.time()
        self.QMP.update_patent_grant_atomic(
            self.app_num, gt, self.asset_id, ['USPTO'],
            'PATENT_GRANTED', 0, 0.0
        )
        rows = self.QMP.load_patent_registrations()
        target = next(r for r in rows if r['application_number'] == self.app_num)
        self.assertEqual(target['status'], 'GRANTED')
        self.assertIn('granted_timestamp', target)
        self.assertAlmostEqual(target['granted_timestamp'], gt, places=3)


if __name__ == '__main__':
    unittest.main()
