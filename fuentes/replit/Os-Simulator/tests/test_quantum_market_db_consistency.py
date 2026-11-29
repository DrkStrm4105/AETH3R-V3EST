"""
Tests de integración con DB para el hallazgo MEDIUM (sesión 2026-05-06, fase D2).

Bug: `register_patent` derivaba `already_has_granted` SOLO de memoria local.
En despliegue multi-worker (gunicorn workers > 1) un worker con memoria stale
podía persistir `patent_status='PATENT_PENDING'` sobre un asset cuya tabla
DB ya tenía ≥1 GRANTED, rompiendo el invariante `PATENT_GRANTED ⟺ ≥1 GRANTED`
a nivel persistente.

Fix: `has_granted_registration_for_asset(asset_id)` consulta DB directamente
en cada `register_patent` cuando persistencia está habilitada.

Estos tests skip si no hay `DATABASE_URL` (CI sin DB / dev sin Postgres).
"""
from __future__ import annotations

import os
import time
import unittest

from aeth3r_core.L4_swarm.quantum_market import QuantumMarket, LicenseType


@unittest.skipUnless(
    os.environ.get('DATABASE_URL'),
    "Requiere DATABASE_URL configurado (test de integración Postgres)"
)
class MultiWorkerConsistencyTests(unittest.TestCase):
    """Simula divergencia memoria/DB que ocurre en multi-worker rolling deploy."""

    def setUp(self):
        from server.persistence import QuantumMarketPersistence, get_conn
        self.qmp = QuantumMarketPersistence
        self.get_conn = get_conn
        # Asset_id sintético para no contaminar el catálogo real
        self.test_asset_id = f"D2_TEST_ASSET_{int(time.time() * 1000)}"
        self._cleanup()

    def tearDown(self):
        self._cleanup()

    def _cleanup(self):
        with self.get_conn() as conn:
            cur = conn.cursor()
            cur.execute(
                "DELETE FROM qm_patent_registrations WHERE asset_id = %s",
                (self.test_asset_id,)
            )
            cur.execute(
                "DELETE FROM qm_asset_state WHERE asset_id = %s",
                (self.test_asset_id,)
            )
            conn.commit()

    def test_has_granted_registration_returns_false_for_unknown_asset(self):
        self.assertFalse(
            self.qmp.has_granted_registration_for_asset("NONEXISTENT_ASSET_XYZ")
        )

    def test_has_granted_registration_returns_false_for_only_pending(self):
        with self.get_conn() as conn:
            cur = conn.cursor()
            cur.execute("""
                INSERT INTO qm_patent_registrations
                (application_number, asset_id, office, currency,
                 registration_fee, annual_maintenance, status, timestamp)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
            """, (
                f"USPTO-D2TEST-{self.test_asset_id[:8]}",
                self.test_asset_id, 'USPTO', 'USD',
                500.0, 100.0, 'PENDING', time.time()
            ))
            conn.commit()
        self.assertFalse(
            self.qmp.has_granted_registration_for_asset(self.test_asset_id),
            "Sin GRANTED en DB debe devolver False"
        )

    def test_has_granted_registration_returns_true_when_granted_exists(self):
        with self.get_conn() as conn:
            cur = conn.cursor()
            cur.execute("""
                INSERT INTO qm_patent_registrations
                (application_number, asset_id, office, currency,
                 registration_fee, annual_maintenance, status, timestamp,
                 granted_timestamp)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
            """, (
                f"USPTO-D2TEST-{self.test_asset_id[:8]}",
                self.test_asset_id, 'USPTO', 'USD',
                500.0, 100.0, 'GRANTED', time.time(), time.time()
            ))
            conn.commit()
        self.assertTrue(
            self.qmp.has_granted_registration_for_asset(self.test_asset_id),
            "Con GRANTED en DB debe devolver True"
        )

    def test_register_patent_uses_db_when_memory_is_stale(self):
        """Simula worker stale: GRANTED en DB pero NO en memoria local del proceso.

        Pre-fix D2: el worker leía memoria vacía → degradaba a PENDING.
        Post-fix D2: el worker pregunta DB → ve GRANTED → mantiene PATENT_GRANTED.
        """
        # 1) Setup: insertar GRANTED en DB SIN reflejarlo en memoria del qm
        from aeth3r_core.L4_swarm.quantum_market import PatentableAsset
        with self.get_conn() as conn:
            cur = conn.cursor()
            cur.execute("""
                INSERT INTO qm_patent_registrations
                (application_number, asset_id, office, currency,
                 registration_fee, annual_maintenance, status, timestamp,
                 granted_timestamp)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
            """, (
                f"USPTO-D2STALE-{self.test_asset_id[:8]}",
                self.test_asset_id, 'USPTO', 'USD',
                500.0, 100.0, 'GRANTED', time.time(), time.time()
            ))
            conn.commit()

        # 2) Crear qm "fresh worker" con persistencia, inyectar asset sintético.
        # Constructor detecta DATABASE_URL y activa _persistence_enabled + _qmp,
        # lo que es necesario para que el chequeo D2 use la rama DB-aware.
        from decimal import Decimal
        qm = QuantumMarket()
        qm.hydrate_from_persistence()  # activa _persistence_enabled + _qmp
        self.assertTrue(
            qm._persistence_enabled and qm._qmp is not None,
            "Pre-condición: persistencia DEBE estar activa para validar el path D2"
        )
        # Ahora simulamos worker stale: vaciamos patent_registrations en memoria
        # PERO la fila GRANTED sigue en DB. Sin el fix D2, el chequeo de memoria
        # devolvería False y el status iría a PENDING.
        qm.patent_registrations = [
            r for r in qm.patent_registrations
            if r.get('asset_id') != self.test_asset_id
        ]
        qm.assets[self.test_asset_id] = PatentableAsset(
            id=self.test_asset_id,
            name="D2 stale-memory test asset",
            version="1.0",
            category="FOUNDATIONAL_MATH",
            description="synthetic for D2 multi-worker test",
            intrinsic_value_usd=Decimal('1000.0'),
            complexity_index=Decimal('5'),
            utility_score=Decimal('5'),
            creation_date=time.time(),
            patent_status=LicenseType.PATENT_PENDING,
            registered_offices=[],
            hash_signature="d2test" * 10,
        )
        # Memoria de patent_registrations VACÍA (stale): no tiene la GRANTED
        # que sí está en DB. El fix D2 debe mirar DB y devolver True.

        # 3) Register EPO desde este worker stale
        result = qm.register_patent(self.test_asset_id, 'EPO')
        self.assertTrue(result['success'], result)

        # 4) Verificar: status DEBE ser PATENT_GRANTED (DB tenía USPTO GRANTED)
        self.assertEqual(
            qm.assets[self.test_asset_id].patent_status,
            LicenseType.PATENT_GRANTED,
            "Worker stale degradó status pese a GRANTED en DB. "
            "Fix D2 (DB-aware check) NO está activo o falló."
        )


if __name__ == '__main__':
    unittest.main()
