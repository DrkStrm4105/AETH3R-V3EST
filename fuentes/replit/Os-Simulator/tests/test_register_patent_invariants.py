"""
Tests de regresión para H1 (bug detectado por architect, sesión 2026-05-06).

Bug original: `register_patent` forzaba `asset.patent_status = PATENT_PENDING`
incondicional, degradando indebidamente el contrato `PATENT_GRANTED ⟺ ≥1 GRANTED`
cuando se registraba una nueva office en un asset que ya tenía otra office GRANTED.

Reproducción del bug pre-patch:
  register USPTO → PATENT_PENDING (OK)
  grant USPTO    → PATENT_GRANTED (OK)
  register EPO   → PATENT_PENDING (BUG — debería seguir PATENT_GRANTED)

Estos tests garantizan que el contrato se mantiene en escenarios multi-office.
"""
from __future__ import annotations

import unittest

from aeth3r_core.L4_swarm.quantum_market import QuantumMarket, LicenseType


def _fresh_qm() -> QuantumMarket:
    qm = QuantumMarket()
    qm._persistence_enabled = False
    qm._qmp = None
    return qm


def _granted_count(qm: QuantumMarket, asset_id: str) -> int:
    return sum(
        1 for r in qm.patent_registrations
        if r.get('asset_id') == asset_id and r.get('status') == 'GRANTED'
    )


def _contract_holds(qm: QuantumMarket, asset_id: str) -> bool:
    """PATENT_GRANTED ⟺ ≥1 GRANTED."""
    has_granted = _granted_count(qm, asset_id) >= 1
    is_granted_status = (
        qm.assets[asset_id].patent_status == LicenseType.PATENT_GRANTED
    )
    return has_granted == is_granted_status


class RegisterPatentPreservesGrantedTests(unittest.TestCase):
    """H1 regresión: register_patent NO debe degradar status si ya hay GRANTED."""

    def setUp(self):
        self.qm = _fresh_qm()
        self.asset_id = next(iter(self.qm.assets.keys()))

    def test_register_after_grant_keeps_patent_granted(self):
        """grant USPTO + register EPO ⇒ asset sigue PATENT_GRANTED."""
        self.qm.register_patent(self.asset_id, 'USPTO')
        self.qm.grant_patent(self.asset_id, 'USPTO')
        self.assertEqual(
            self.qm.assets[self.asset_id].patent_status,
            LicenseType.PATENT_GRANTED,
            "Pre-condición: tras grant USPTO el status debe ser PATENT_GRANTED"
        )

        result = self.qm.register_patent(self.asset_id, 'EPO')
        self.assertTrue(result['success'], result)

        self.assertEqual(
            self.qm.assets[self.asset_id].patent_status,
            LicenseType.PATENT_GRANTED,
            "BUG H1: register EPO degradó indebidamente PATENT_GRANTED → PATENT_PENDING"
        )
        self.assertTrue(_contract_holds(self.qm, self.asset_id))

    def test_register_three_offices_after_grant_preserves_invariant(self):
        """grant USPTO + register EPO + register JPO ⇒ siempre PATENT_GRANTED."""
        self.qm.register_patent(self.asset_id, 'USPTO')
        self.qm.grant_patent(self.asset_id, 'USPTO')

        self.qm.register_patent(self.asset_id, 'EPO')
        self.assertEqual(
            self.qm.assets[self.asset_id].patent_status,
            LicenseType.PATENT_GRANTED
        )

        self.qm.register_patent(self.asset_id, 'JPO')
        self.assertEqual(
            self.qm.assets[self.asset_id].patent_status,
            LicenseType.PATENT_GRANTED
        )
        self.assertTrue(_contract_holds(self.qm, self.asset_id))

    def test_first_register_still_sets_pending(self):
        """Sin GRANTED previo, register debe poner PATENT_PENDING (comportamiento normal)."""
        result = self.qm.register_patent(self.asset_id, 'USPTO')
        self.assertTrue(result['success'])
        self.assertEqual(
            self.qm.assets[self.asset_id].patent_status,
            LicenseType.PATENT_PENDING,
            "Sin GRANTED previo, debe ser PATENT_PENDING"
        )

    def test_register_second_office_without_grant_stays_pending(self):
        """Dos offices PENDING, ninguna GRANTED ⇒ status PATENT_PENDING."""
        self.qm.register_patent(self.asset_id, 'USPTO')
        self.qm.register_patent(self.asset_id, 'EPO')
        self.assertEqual(
            self.qm.assets[self.asset_id].patent_status,
            LicenseType.PATENT_PENDING
        )
        self.assertTrue(_contract_holds(self.qm, self.asset_id))


class FullSequenceContractTests(unittest.TestCase):
    """Validación del contrato `PATENT_GRANTED ⟺ ≥1 GRANTED` en secuencias largas."""

    def test_full_lifecycle_three_offices(self):
        qm = _fresh_qm()
        asset_id = next(iter(qm.assets.keys()))

        sequence = [
            ('register', 'USPTO'),
            ('register', 'EPO'),
            ('grant',    'USPTO'),
            ('register', 'JPO'),
            ('grant',    'EPO'),
            ('grant',    'JPO'),
        ]
        for op, office in sequence:
            if op == 'register':
                r = qm.register_patent(asset_id, office)
            else:
                r = qm.grant_patent(asset_id, office)
            self.assertTrue(r['success'], (op, office, r))
            self.assertTrue(
                _contract_holds(qm, asset_id),
                f"Contrato roto tras {op} {office}: status={qm.assets[asset_id].patent_status.value}, "
                f"granted_count={_granted_count(qm, asset_id)}"
            )


if __name__ == '__main__':
    unittest.main()
