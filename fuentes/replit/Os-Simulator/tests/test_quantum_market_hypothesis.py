"""
Property-based tests (Hypothesis) sobre el invariante crítico de QuantumMarket L4:

    asset.patent_status == PATENT_GRANTED  ⟺  ∃ registration con status='GRANTED'

Recomendado por architect (sesión 2026-05-06, fase C/H2) tras detectar el bug
H1 que la suite por casos canónicos no cubría. Hypothesis genera secuencias
aleatorias de operaciones (register/grant) sobre 1..N offices y verifica que
el invariante se mantiene en CADA paso intermedio.
"""
from __future__ import annotations

import unittest

from hypothesis import given, settings, strategies as st, HealthCheck

from aeth3r_core.L4_swarm.quantum_market import QuantumMarket, LicenseType


VALID_OFFICES = ['IPI', 'USPTO', 'EPO', 'WIPO', 'OEPM', 'JPO', 'CNIPA']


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


def _invariant_holds(qm: QuantumMarket, asset_id: str) -> bool:
    """PATENT_GRANTED ⟺ ≥1 GRANTED."""
    has_granted = _granted_count(qm, asset_id) >= 1
    is_granted_status = (
        qm.assets[asset_id].patent_status == LicenseType.PATENT_GRANTED
    )
    return has_granted == is_granted_status


# Estrategia: tuplas (op, office) donde op ∈ {register, grant}
op_strategy = st.tuples(
    st.sampled_from(['register', 'grant']),
    st.sampled_from(VALID_OFFICES),
)


class QuantumMarketContractInvariantTests(unittest.TestCase):

    @settings(
        max_examples=200,
        deadline=None,
        suppress_health_check=[HealthCheck.too_slow, HealthCheck.function_scoped_fixture],
    )
    @given(operations=st.lists(op_strategy, min_size=1, max_size=15))
    def test_contract_holds_after_any_sequence(self, operations):
        """Para CUALQUIER secuencia válida de register/grant, el contrato se mantiene."""
        qm = _fresh_qm()
        asset_id = next(iter(qm.assets.keys()))

        for op, office in operations:
            if op == 'register':
                qm.register_patent(asset_id, office)
            else:
                qm.grant_patent(asset_id, office)
            # Invariante DEBE mantenerse en cada paso, sin importar si la op
            # tuvo success o no (errores no deben mutar estado de forma
            # que rompa el contrato).
            self.assertTrue(
                _invariant_holds(qm, asset_id),
                f"Contrato roto tras {op} {office}. "
                f"status={qm.assets[asset_id].patent_status.value}, "
                f"granted_count={_granted_count(qm, asset_id)}, "
                f"ops_so_far={operations[:operations.index((op, office))+1]}"
            )

    @settings(max_examples=100, deadline=None,
              suppress_health_check=[HealthCheck.too_slow])
    @given(offices=st.lists(st.sampled_from(VALID_OFFICES), min_size=2, max_size=5, unique=True))
    def test_grant_then_register_preserves_granted(self, offices):
        """Patrón H1: grant primera office + register resto ⇒ siempre PATENT_GRANTED."""
        qm = _fresh_qm()
        asset_id = next(iter(qm.assets.keys()))
        first, *rest = offices

        r1 = qm.register_patent(asset_id, first)
        self.assertTrue(r1['success'])
        r2 = qm.grant_patent(asset_id, first)
        self.assertTrue(r2['success'])
        self.assertEqual(
            qm.assets[asset_id].patent_status, LicenseType.PATENT_GRANTED
        )

        for office in rest:
            qm.register_patent(asset_id, office)
            self.assertEqual(
                qm.assets[asset_id].patent_status,
                LicenseType.PATENT_GRANTED,
                f"register {office} degradó PATENT_GRANTED tras grant previo"
            )

    @settings(max_examples=100, deadline=None,
              suppress_health_check=[HealthCheck.too_slow])
    @given(office_count=st.integers(min_value=1, max_value=5))
    def test_no_grants_means_pending_or_internal(self, office_count):
        """Sin ningún grant, patent_status NUNCA debe ser PATENT_GRANTED."""
        qm = _fresh_qm()
        asset_id = next(iter(qm.assets.keys()))

        for office in VALID_OFFICES[:office_count]:
            qm.register_patent(asset_id, office)

        self.assertNotEqual(
            qm.assets[asset_id].patent_status,
            LicenseType.PATENT_GRANTED,
            "Sin grants, status no puede ser PATENT_GRANTED"
        )


if __name__ == '__main__':
    unittest.main()
