"""Tests para `SelfNetworkTickAdapter` (UnifiedTick C1.1-C-4D).

Cubre:
  - Auditoría viva del path real (endpoint blueprint + módulo + función).
  - Import limpio (no arrastra Flask/SocketIO/psycopg2 al cargar el adapter).
  - Contrato del Protocol (isinstance, name/dimension/deterministic/observer).
  - tick(): mutaciones reales declaradas con evidencia paralela (patrón C-4C).
  - dry_run honesto.
  - Persistencia condicional (PERSIST_EVERY_N_TICKS).
  - Pruning de contratos expirados.
  - Snapshot/restore del singleton para aislar tests.
"""

from __future__ import annotations

import os
import sys
import time
import unittest
import uuid
from datetime import datetime, timezone

from aeth3r_core.tick.protocol import (
    TickContext,
    TickResult,
    TickSource,
)
from aeth3r_core.tick.adapters.self_network import (
    SelfNetworkTickAdapter,
)


def _make_ctx(dry_run: bool = False) -> TickContext:
    return TickContext(
        tick_id=uuid.uuid4().hex,
        timestamp=datetime.now(timezone.utc),
        source="self_network",
        correlation_id="test-corr-self-network",
        dry_run=dry_run,
        inputs={},
    )


# ─── Auditoría viva del path real ──────────────────────────────────────


class TestSelfNetworkAuditoria(unittest.TestCase):
    """El path real debe seguir siendo lo que asumimos."""

    def test_endpoint_blueprint_exists(self):
        from server.blueprints import modules_bp
        rules = [
            r.rule for r in modules_bp.bp.url_map.iter_rules()
        ] if hasattr(modules_bp.bp, "url_map") else []
        # Fallback: buscar en deferred_functions o en código fuente.
        import inspect
        src = inspect.getsource(modules_bp)
        self.assertIn(
            "/api/self-network/tick", src,
            "El endpoint /api/self-network/tick debe seguir registrado"
        )
        self.assertIn(
            "self_network_tick", src,
            "La función self_network_tick debe existir"
        )
        self.assertIn(
            "net.tick()", src,
            "El handler debe seguir invocando net.tick()"
        )

    def test_module_function_exists(self):
        from server.self_network_live import (
            get_self_network,
            SELFNetwork,
        )
        self.assertTrue(callable(get_self_network))
        self.assertTrue(hasattr(SELFNetwork, "tick"))
        self.assertTrue(hasattr(SELFNetwork, "PERSIST_EVERY_N_TICKS"))
        # _tick_counter es instance attr, no class attr.
        net = get_self_network()
        self.assertTrue(hasattr(net, "_tick_counter"))

    def test_tick_really_mutates(self):
        """Auditoría viva: tick() debe seguir incrementando _tick_counter."""
        from server.self_network_live import get_self_network
        net = get_self_network()
        before = net._tick_counter
        net.tick()
        self.assertEqual(net._tick_counter, before + 1)


# ─── Import limpio ─────────────────────────────────────────────────────


class TestImportPurity(unittest.TestCase):
    def test_no_heavy_deps_pulled_by_adapter_module(self):
        """Importar el adapter NO debe arrastrar Flask, SocketIO, psycopg2.
        El adapter solo importa lazy desde server.self_network_live cuando
        se invoca _resolve(), no en import-time.
        """
        # Si ya están en sys.modules por el contexto de la suite, este
        # test no puede aislar. Lo reportamos como skip en ese caso.
        already_loaded = any(
            mod in sys.modules
            for mod in ("flask", "flask_socketio", "psycopg2")
        )
        if already_loaded:
            self.skipTest(
                "Heavy deps already loaded by suite context"
            )
        # Reimporta el módulo del adapter en aislamiento.
        mod_name = "aeth3r_core.tick.adapters.self_network"
        if mod_name in sys.modules:
            del sys.modules[mod_name]
        import importlib
        importlib.import_module(mod_name)
        for heavy in ("flask", "flask_socketio", "psycopg2"):
            self.assertNotIn(
                heavy, sys.modules,
                f"Adapter module no debería importar {heavy} en import-time"
            )


# ─── Snapshot/restore del singleton ────────────────────────────────────


class _NetSnapshot:
    """Snapshot mínimo del SELFNetwork singleton para aislar tests."""

    def __init__(self) -> None:
        from server.self_network_live import get_self_network
        self.net = get_self_network()
        self.tick_counter = self.net._tick_counter
        # Copia superficial de los buses (los tests mutan campos
        # internos pero no la identidad de los dicts).
        import copy
        self.peers_state = {
            pid: (p.energy, p.resonance, p.encounter_state)
            for pid, p in self.net.peers.items()
        }
        self.trust_state = {
            pid: (tv.predictability, tv.cooperation, tv.capability,
                  tv.energy_synergy)
            for pid, tv in self.net.trust_vectors.items()
        }
        self.contracts_keys = set(self.net.contracts.keys())
        self.contracts_backup = copy.copy(self.net.contracts)

    def restore(self) -> None:
        self.net._tick_counter = self.tick_counter
        for pid, (e, r, st) in self.peers_state.items():
            if pid in self.net.peers:
                self.net.peers[pid].energy = e
                self.net.peers[pid].resonance = r
                self.net.peers[pid].encounter_state = st
        for pid, (p, c, cap, es) in self.trust_state.items():
            if pid in self.net.trust_vectors:
                tv = self.net.trust_vectors[pid]
                tv.predictability = p
                tv.cooperation = c
                tv.capability = cap
                tv.energy_synergy = es
        # Restaurar contratos completo (puede haber prunes en los tests).
        self.net.contracts.clear()
        self.net.contracts.update(self.contracts_backup)


# ─── Contrato del Protocol ─────────────────────────────────────────────


class TestSelfNetworkContract(unittest.TestCase):
    def test_isinstance_protocol(self):
        adapter = SelfNetworkTickAdapter()
        self.assertIsInstance(adapter, TickSource)

    def test_declarations(self):
        a = SelfNetworkTickAdapter()
        self.assertEqual(a.name, "self_network")
        self.assertEqual(a.dimension, "self_protocol_progress")
        self.assertFalse(a.deterministic)
        self.assertFalse(a.is_observer)

    def test_current_phase_none(self):
        a = SelfNetworkTickAdapter()
        self.assertIsNone(a.current_phase())


# ─── Tick base ─────────────────────────────────────────────────────────


class TestSelfNetworkTickBase(unittest.TestCase):
    def setUp(self):
        self.snap = _NetSnapshot()
        self.adapter = SelfNetworkTickAdapter(net=self.snap.net)

    def tearDown(self):
        self.snap.restore()

    def test_tick_returns_tickresult(self):
        res = self.adapter.tick(_make_ctx())
        self.assertIsInstance(res, TickResult)
        self.assertEqual(res.source, "self_network")
        self.assertFalse(res.deterministic)

    def test_traceability_preserved(self):
        ctx = _make_ctx()
        res = self.adapter.tick(ctx)
        self.assertEqual(res.tick_id, ctx.tick_id)
        self.assertEqual(res.correlation_id, ctx.correlation_id)

    def test_phase_before_after_none(self):
        res = self.adapter.tick(_make_ctx())
        self.assertIsNone(res.phase_before)
        self.assertIsNone(res.phase_after)

    def test_measurement_keys(self):
        res = self.adapter.tick(_make_ctx())
        for k in (
            "tick_counter",
            "peer_count",
            "contract_count",
            "network_health_score",
            "avg_trust",
            "diversity",
            "cohesion",
            "persistence_active",
        ):
            self.assertIn(k, res.measurement, f"falta {k}")

    def test_state_delta_records_tick_counter(self):
        pre_tc = self.snap.net._tick_counter
        res = self.adapter.tick(_make_ctx())
        self.assertEqual(
            res.state_delta.get("tick_counter_before"), pre_tc
        )
        self.assertEqual(
            res.state_delta.get("tick_counter_after"), pre_tc + 1
        )

    def test_side_effects_declared_with_evidence(self):
        res = self.adapter.tick(_make_ctx())
        self.assertIn(
            "mutated: self_network.tick_counter", res.side_effects
        )
        # Si hay peers, energy SIEMPRE crece (uniform(0.1, 0.5) > 0)
        # y resonance casi siempre cambia (uniform(-0.01, 0.01)).
        if self.snap.net.peers:
            self.assertIn(
                "mutated: self_network.peers", res.side_effects,
                "con peers, tick() siempre debe declarar peers mutated"
            )

    def test_errors_empty_for_nominal(self):
        res = self.adapter.tick(_make_ctx())
        self.assertEqual(res.errors, [])

    def test_consecutive_ticks_advance(self):
        pre = self.snap.net._tick_counter
        for _ in range(3):
            self.adapter.tick(_make_ctx())
        self.assertEqual(self.snap.net._tick_counter, pre + 3)


# ─── dry_run ────────────────────────────────────────────────────────────


class TestSelfNetworkDryRun(unittest.TestCase):
    def setUp(self):
        self.snap = _NetSnapshot()
        self.adapter = SelfNetworkTickAdapter(net=self.snap.net)

    def tearDown(self):
        self.snap.restore()

    def test_dry_run_does_not_mutate(self):
        pre_tc = self.snap.net._tick_counter
        peers_e_pre = {
            pid: p.energy for pid, p in self.snap.net.peers.items()
        }
        res = self.adapter.tick(_make_ctx(dry_run=True))
        self.assertEqual(self.snap.net._tick_counter, pre_tc)
        for pid, e in peers_e_pre.items():
            self.assertEqual(self.snap.net.peers[pid].energy, e)
        self.assertEqual(res.state_delta, {})
        self.assertEqual(res.side_effects, [])
        self.assertIn("dry_run_not_supported_yet", res.warnings)

    def test_dry_run_partial_measurement(self):
        res = self.adapter.tick(_make_ctx(dry_run=True))
        # measurement parcial accesible por snapshot read-only.
        self.assertIn("tick_counter", res.measurement)
        self.assertIn("peer_count", res.measurement)


# ─── Persistencia condicional ──────────────────────────────────────────


class TestSelfNetworkPersistence(unittest.TestCase):
    def setUp(self):
        self.snap = _NetSnapshot()
        self.adapter = SelfNetworkTickAdapter(net=self.snap.net)

    def tearDown(self):
        self.snap.restore()

    def test_persistence_declared_at_threshold(self):
        """Si _db_ok=True y tick_counter%10==0 post-tick → declarar.

        Hardening C-4D del code review: monkeypatch _persist_all para
        evitar escritura REAL a PostgreSQL durante el test (riesgo de
        side-effect en DB no efímera).
        """
        net = self.snap.net
        original_persist = net._persist_all
        persist_calls = {"n": 0}
        def _no_op_persist():
            persist_calls["n"] += 1
        net._persist_all = _no_op_persist
        try:
            # Forzar tick_counter a 9 → siguiente tick (10) gatilla.
            net._tick_counter = 9
            # Forzar _db_ok=True para validar la rama declarativa
            # independiente de si el entorno de tests tiene DB.
            original_db_ok = net._db_ok
            net._db_ok = True
            try:
                res = self.adapter.tick(_make_ctx())
            finally:
                net._db_ok = original_db_ok
        finally:
            net._persist_all = original_persist

        # tick() debió llamar _persist_all (monkeypatched, no DB write).
        self.assertEqual(persist_calls["n"], 1)
        # Adapter debió declarar persistencia + emitir evento.
        self.assertIn("persisted: db.self_network", res.side_effects)
        evt_types = [e.get("type") for e in res.events]
        self.assertIn("SELF_NETWORK_PERSISTED", evt_types)

    def test_persistence_NOT_declared_off_threshold(self):
        """Si tick_counter%10 != 0 post-tick → NO declarar persistencia."""
        # Forzar tick_counter a 0 → post-tick será 1 (no múltiplo de 10).
        self.snap.net._tick_counter = 0
        res = self.adapter.tick(_make_ctx())
        self.assertNotIn(
            "persisted: db.self_network", res.side_effects
        )


# ─── Pruning de contratos ──────────────────────────────────────────────


class TestSelfNetworkContractPruning(unittest.TestCase):
    def setUp(self):
        self.snap = _NetSnapshot()
        self.adapter = SelfNetworkTickAdapter(net=self.snap.net)

    def tearDown(self):
        self.snap.restore()

    def test_expired_contract_pruned_and_event_emitted(self):
        """Inserta contrato expirado, valida CONTRACTS_PRUNED + side_effect."""
        from server.self_network_live import EthicalContract
        # Contrato ya expirado (expires_at en el pasado).
        expired = EthicalContract(
            contract_id="test-expired-contract-xyz",
            parties=("a", "b"),
            allowed_domains=["test"],
            created_at=time.time() - 1000,
            expires_at=time.time() - 1,
            active=True,
            violations=0,
        )
        self.snap.net.contracts["test-expired-contract-xyz"] = expired
        pre_count = len(self.snap.net.contracts)

        res = self.adapter.tick(_make_ctx())

        # El contrato expirado debe haber sido pruneado.
        self.assertNotIn(
            "test-expired-contract-xyz", self.snap.net.contracts
        )
        self.assertEqual(
            len(self.snap.net.contracts), pre_count - 1
        )
        # side_effect declarado.
        self.assertIn(
            "pruned: self_network.contracts", res.side_effects
        )
        # Evento CONTRACTS_PRUNED emitido con count correcto.
        prune_events = [
            e for e in res.events
            if e.get("type") == "CONTRACTS_PRUNED"
        ]
        self.assertEqual(len(prune_events), 1)
        self.assertGreaterEqual(prune_events[0]["count"], 1)


# ─── Evidencia paralela: peers ─────────────────────────────────────────


class TestSelfNetworkParallelEvidence(unittest.TestCase):
    """El patrón C-4C: si la suma de energy se cancela por casualidad,
    las evidencias de resonance y state_signature deben mantener la
    detección de mutación."""

    def setUp(self):
        self.snap = _NetSnapshot()
        self.adapter = SelfNetworkTickAdapter(net=self.snap.net)

    def tearDown(self):
        self.snap.restore()

    def test_peers_mutation_detected_via_resonance_when_energy_saturated(self):
        """Si todos los peers tienen energy=100 (saturado al clamp),
        la suma de energy NO cambia. La detección debe venir de
        resonance_sum (que sigue cambiando por uniform(-0.01, 0.01))."""
        if not self.snap.net.peers:
            self.skipTest("no peers en la red para este test")
        # Saturar energy de todos los peers a 100.
        for p in self.snap.net.peers.values():
            p.energy = 100.0
        res = self.adapter.tick(_make_ctx())
        # Aunque energy_sum quede igual (clamp), peers debe declararse
        # mutated por evidencia de resonance.
        self.assertIn(
            "mutated: self_network.peers", res.side_effects,
            "evidencia paralela debe detectar mutación aun con energy saturado"
        )


if __name__ == "__main__":
    unittest.main()
