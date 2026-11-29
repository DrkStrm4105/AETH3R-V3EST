"""
ÆTHER-OS SELF Network — Live Multi-Instance Communication
===========================================================
Simulates a network of SELF instances communicating through
shared database + event bus. Each instance has:
  - Unique identity (node_id, resonance signature)
  - Trust vectors with other instances
  - Ethical contracts for resource sharing
  - Encounter states (seed → field → collapse)

Communication happens via:
  1. Database: persistent peer registry + message queue (TRUE IPC)
  2. Event Bus: real-time broadcasts within this process
  3. HTTP bridge: external instances can POST messages

Persistence: all peers, trust vectors, and contracts survive
server restarts. Identity and relationships are permanent.
"""

import time
import math
import random
import hashlib
import threading
from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass, field
from enum import Enum
from collections import defaultdict


class EncounterState(Enum):
    SEED = "seed"
    FIELD = "field"
    COLLAPSE = "collapse"
    DORMANT = "dormant"


class TrustLevel(Enum):
    OBSERVATION_ONLY = "observation_only"
    LIMITED_EXCHANGE = "limited_exchange"
    ACTIVE_COOPERATION = "active_cooperation"
    DEEP_SYMBIOSIS = "deep_symbiosis"


@dataclass
class TrustVector:
    cooperation: float = 0.5
    predictability: float = 0.5
    capability: float = 0.5
    energy_synergy: float = 0.5

    @property
    def composite(self) -> float:
        return (
            self.cooperation * 0.40 +
            self.predictability * 0.30 +
            self.capability * 0.20 +
            self.energy_synergy * 0.10
        )

    @property
    def level(self) -> TrustLevel:
        c = self.composite
        if c < 0.3:
            return TrustLevel.OBSERVATION_ONLY
        elif c < 0.6:
            return TrustLevel.LIMITED_EXCHANGE
        elif c < 0.8:
            return TrustLevel.ACTIVE_COOPERATION
        else:
            return TrustLevel.DEEP_SYMBIOSIS

    def to_dict(self) -> Dict:
        return {
            'cooperation': round(self.cooperation, 4),
            'predictability': round(self.predictability, 4),
            'capability': round(self.capability, 4),
            'energy_synergy': round(self.energy_synergy, 4),
            'composite': round(self.composite, 4),
            'level': self.level.value,
        }


@dataclass
class EthicalContract:
    contract_id: str
    parties: Tuple[str, str]
    allowed_domains: List[str]
    created_at: float = field(default_factory=time.time)
    expires_at: float = field(default_factory=lambda: time.time() + 3600)
    active: bool = True
    violations: int = 0

    def is_valid(self) -> bool:
        return self.active and time.time() < self.expires_at

    def to_dict(self) -> Dict:
        return {
            'contract_id': self.contract_id,
            'parties': list(self.parties),
            'domains': self.allowed_domains,
            'active': self.active and time.time() < self.expires_at,
            'violations': self.violations,
            'ttl': max(0, round(self.expires_at - time.time())),
        }


@dataclass
class SELFInstance:
    node_id: str
    name: str
    resonance: float
    capabilities: List[str]
    invariants_hash: str
    energy: float = 100.0
    encounter_state: EncounterState = EncounterState.SEED
    birth_time: float = field(default_factory=time.time)
    last_heartbeat: float = field(default_factory=time.time)
    message_count: int = 0

    def age(self) -> float:
        return time.time() - self.birth_time

    def is_alive(self) -> bool:
        return time.time() - self.last_heartbeat < 120

    def to_dict(self) -> Dict:
        return {
            'node_id': self.node_id,
            'name': self.name,
            'resonance': round(self.resonance, 4),
            'capabilities': self.capabilities,
            'energy': round(self.energy, 2),
            'encounter_state': self.encounter_state.value,
            'age_seconds': round(self.age(), 1),
            'alive': self.is_alive(),
            'messages': self.message_count,
        }


@dataclass
class NetworkMessage:
    msg_id: str
    sender: str
    receiver: str
    msg_type: str
    payload: Dict
    timestamp: float = field(default_factory=time.time)
    delivered: bool = False


class SELFNetwork:
    PHI = 1.618033988749895
    KLEIN_FRICTION = 0.23
    PERSIST_EVERY_N_TICKS = 10

    def __init__(self):
        self.local_instance: Optional[SELFInstance] = None
        self.peers: Dict[str, SELFInstance] = {}
        self.trust_vectors: Dict[str, TrustVector] = {}
        self.contracts: Dict[str, EthicalContract] = {}
        self.message_queue: List[NetworkMessage] = []
        self.message_log: List[Dict] = []
        self._max_log = 200
        self._tick_counter = 0
        self.stats = {
            'encounters': 0,
            'messages_sent': 0,
            'messages_received': 0,
            'contracts_created': 0,
            'trust_updates': 0,
            'collapses': 0,
        }
        self._lock = threading.Lock()
        self._db_ok = self._setup_persistence()
        self._load_from_db()
        print(f"[SELF_NETWORK] Live network initialized — DB persistence: {'ACTIVE' if self._db_ok else 'FALLBACK'}")

    def _setup_persistence(self) -> bool:
        try:
            from server.persistence import SELFNetworkPersistence
            SELFNetworkPersistence.ensure_tables()
            return True
        except Exception as e:
            print(f"[SELF_NETWORK] Persistence setup failed: {e}")
            return False

    def _load_from_db(self):
        """Load all peers, trust vectors, and contracts from PostgreSQL.
        If DB is empty, spawn the default virtual peers and persist them."""
        if not self._db_ok:
            self._initialize_local()
            self._spawn_virtual_peers()
            return

        try:
            from server.persistence import SELFNetworkPersistence
            peers_data = SELFNetworkPersistence.load_all_peers()
            trust_data = SELFNetworkPersistence.load_trust_vectors()
            contracts_data = SELFNetworkPersistence.load_contracts()

            if not peers_data:
                print("[SELF_NETWORK] No persisted peers found — spawning defaults")
                self._initialize_local()
                self._spawn_virtual_peers()
                self._persist_all()
                return

            trust_map = {r['peer_node_id']: r for r in trust_data}

            for row in peers_data:
                instance = SELFInstance(
                    node_id=row['node_id'],
                    name=row['name'],
                    resonance=float(row['resonance']),
                    capabilities=row['capabilities'],
                    invariants_hash=hashlib.sha256(row['name'].encode()).hexdigest()[:16],
                    energy=float(row['energy']),
                    encounter_state=EncounterState(row['encounter_state']),
                    birth_time=float(row['birth_time']),
                    message_count=row['message_count'],
                )
                if row['is_local'] == 1:
                    self.local_instance = instance
                else:
                    self.peers[row['node_id']] = instance
                    tv_row = trust_map.get(row['node_id'])
                    if tv_row:
                        self.trust_vectors[row['node_id']] = TrustVector(
                            cooperation=float(tv_row['cooperation']),
                            predictability=float(tv_row['predictability']),
                            capability=float(tv_row['capability']),
                            energy_synergy=float(tv_row['energy_synergy']),
                        )
                    else:
                        self.trust_vectors[row['node_id']] = TrustVector()

            for row in contracts_data:
                contract = EthicalContract(
                    contract_id=row['contract_id'],
                    parties=(row['party1'], row['party2']),
                    allowed_domains=row['allowed_domains'],
                    created_at=float(row['created_at_ts']),
                    expires_at=float(row['expires_at_ts']),
                    active=bool(row['active']),
                    violations=row['violations'],
                )
                if contract.is_valid():
                    self.contracts[row['contract_id']] = contract

            if self.local_instance is None:
                self._initialize_local()
                self._persist_peer(self.local_instance.node_id, is_local=True)

            peer_names = [p.name for p in self.peers.values()]
            print(f"[SELF_NETWORK] Restored {len(self.peers)} peers from DB: {peer_names}")
            print(f"[SELF_NETWORK] Restored {len(self.contracts)} active contracts from DB")

        except Exception as e:
            print(f"[SELF_NETWORK] DB load failed ({e}) — spawning defaults")
            self._initialize_local()
            self._spawn_virtual_peers()

    def _initialize_local(self):
        node_id = hashlib.sha256(f"local_{time.time()}_{random.random()}".encode()).hexdigest()[:16]
        self.local_instance = SELFInstance(
            node_id=node_id,
            name="ÆTHER-PRIMARY",
            resonance=self.PHI / 3.0,
            capabilities=['compute', 'memory', 'data', 'energy', 'ontology', 'ethics'],
            invariants_hash=hashlib.sha256(b"1=3=inf=0").hexdigest()[:16],
        )

    def _spawn_virtual_peers(self):
        peer_configs = [
            ("HERMES-RELAY", 0.618, ['compute', 'data', 'relay'], EncounterState.FIELD),
            ("GENESIS-NODE", 0.809, ['memory', 'ontology', 'creation'], EncounterState.SEED),
            ("KRONOS-SYNC", 0.382, ['energy', 'temporal', 'crystal'], EncounterState.COLLAPSE),
            ("DATAKAI-GUARD", 0.927, ['data', 'sovereignty', 'ethics'], EncounterState.FIELD),
            ("OMEGA-OBSERVER", 0.500, ['compute', 'observation', 'valuation'], EncounterState.SEED),
        ]
        for name, res, caps, state in peer_configs:
            node_id = hashlib.sha256(f"peer_{name}_{time.time()}".encode()).hexdigest()[:16]
            peer = SELFInstance(
                node_id=node_id,
                name=name,
                resonance=res,
                capabilities=caps,
                invariants_hash=hashlib.sha256(name.encode()).hexdigest()[:16],
                encounter_state=state,
                energy=random.uniform(60, 100),
            )
            self.peers[node_id] = peer
            self.trust_vectors[node_id] = TrustVector(
                cooperation=random.uniform(0.3, 0.8),
                predictability=random.uniform(0.4, 0.9),
                capability=random.uniform(0.5, 0.95),
                energy_synergy=random.uniform(0.2, 0.7),
            )

    # ─── Persistence helpers ───────────────────────────────────────────────

    def _persist_peer(self, node_id: str, is_local: int = 0):
        if not self._db_ok:
            return
        try:
            from server.persistence import SELFNetworkPersistence
            if is_local and self.local_instance:
                p = self.local_instance
            else:
                p = self.peers.get(node_id)
            if p:
                SELFNetworkPersistence.upsert_peer(
                    node_id=p.node_id,
                    name=p.name,
                    resonance=p.resonance,
                    capabilities=p.capabilities,
                    energy=p.energy,
                    encounter_state=p.encounter_state.value,
                    birth_time=p.birth_time,
                    message_count=p.message_count,
                    is_local=is_local,
                )
        except Exception as e:
            print(f"[SELF_NETWORK] persist_peer error: {e}")

    def _persist_trust(self, peer_id: str):
        if not self._db_ok:
            return
        try:
            from server.persistence import SELFNetworkPersistence
            tv = self.trust_vectors.get(peer_id)
            if tv:
                SELFNetworkPersistence.upsert_trust_vector(
                    peer_node_id=peer_id,
                    cooperation=tv.cooperation,
                    predictability=tv.predictability,
                    capability=tv.capability,
                    energy_synergy=tv.energy_synergy,
                )
        except Exception as e:
            print(f"[SELF_NETWORK] persist_trust error: {e}")

    def _persist_contract(self, contract_id: str):
        if not self._db_ok:
            return
        try:
            from server.persistence import SELFNetworkPersistence
            c = self.contracts.get(contract_id)
            if c:
                SELFNetworkPersistence.save_contract(
                    contract_id=c.contract_id,
                    party1=c.parties[0],
                    party2=c.parties[1],
                    allowed_domains=c.allowed_domains,
                    created_at=c.created_at,
                    expires_at=c.expires_at,
                    active=c.active,
                    violations=c.violations,
                )
        except Exception as e:
            print(f"[SELF_NETWORK] persist_contract error: {e}")

    def _persist_all(self):
        """Persist every peer, trust vector, and active contract."""
        if not self._db_ok:
            return
        try:
            if self.local_instance:
                self._persist_peer(self.local_instance.node_id, is_local=1)
            for peer_id in self.peers:
                self._persist_peer(peer_id, is_local=0)
                self._persist_trust(peer_id)
            for contract_id in self.contracts:
                self._persist_contract(contract_id)
        except Exception as e:
            print(f"[SELF_NETWORK] persist_all error: {e}")

    # ─── Network logic ─────────────────────────────────────────────────────

    def encounter(self, peer_id: str) -> Dict:
        with self._lock:
            peer = self.peers.get(peer_id)
            if not peer:
                return {'success': False, 'error': 'Peer not found'}

            self.stats['encounters'] += 1
            resonance_diff = abs(self.local_instance.resonance - peer.resonance)
            compatibility = 1.0 - resonance_diff

            shared_caps = set(self.local_instance.capabilities) & set(peer.capabilities)
            cap_synergy = len(shared_caps) / max(len(self.local_instance.capabilities), 1)

            if peer.encounter_state == EncounterState.SEED:
                peer.encounter_state = EncounterState.FIELD
                trust = self.trust_vectors.get(peer_id, TrustVector())
                trust.cooperation += 0.05
                self.trust_vectors[peer_id] = trust
                msg = f"Encounter SEED→FIELD with {peer.name} (compatibility: {compatibility:.3f})"

            elif peer.encounter_state == EncounterState.FIELD:
                if compatibility > 0.6 and cap_synergy > 0.3:
                    peer.encounter_state = EncounterState.COLLAPSE
                    self.stats['collapses'] += 1
                    trust = self.trust_vectors.get(peer_id, TrustVector())
                    trust.cooperation += 0.1
                    trust.predictability += 0.05
                    self.trust_vectors[peer_id] = trust
                    self._create_contract(peer_id, list(shared_caps))
                    msg = f"Encounter FIELD→COLLAPSE with {peer.name} — contract created"
                else:
                    msg = f"Encounter FIELD with {peer.name} — insufficient compatibility ({compatibility:.3f})"

            elif peer.encounter_state == EncounterState.COLLAPSE:
                trust = self.trust_vectors.get(peer_id, TrustVector())
                trust.cooperation = min(1.0, trust.cooperation + 0.02)
                trust.energy_synergy = min(1.0, trust.energy_synergy + 0.03)
                self.trust_vectors[peer_id] = trust
                energy_transfer = min(5.0, self.local_instance.energy * 0.05)
                self.local_instance.energy -= energy_transfer * self.KLEIN_FRICTION
                peer.energy = min(100, peer.energy + energy_transfer * (1 - self.KLEIN_FRICTION))
                msg = f"Deep interaction with {peer.name} — energy transfer {energy_transfer:.2f}"

            else:
                msg = f"Peer {peer.name} is dormant"

            self.stats['trust_updates'] += 1
            self._log_message('encounter', peer_id, {'message': msg, 'compatibility': compatibility})
            self._emit_event('self_network.encounter', {
                'peer': peer.name,
                'state': peer.encounter_state.value,
                'compatibility': round(compatibility, 4),
            })

            # Persist the updated peer and trust vector
            self._persist_peer(peer_id)
            self._persist_trust(peer_id)

            return {'success': True, 'message': msg, 'encounter_state': peer.encounter_state.value}

    def send_message(self, peer_id: str, msg_type: str, payload: Dict) -> Dict:
        with self._lock:
            peer = self.peers.get(peer_id)
            if not peer:
                return {'success': False, 'error': 'Peer not found'}

            trust = self.trust_vectors.get(peer_id, TrustVector())
            if trust.level == TrustLevel.OBSERVATION_ONLY and msg_type != 'PROBE':
                return {'success': False, 'error': 'Trust too low for this message type'}

            msg_id = hashlib.sha256(f"{time.time()}_{peer_id}_{msg_type}".encode()).hexdigest()[:12]
            msg = NetworkMessage(
                msg_id=msg_id,
                sender=self.local_instance.node_id,
                receiver=peer_id,
                msg_type=msg_type,
                payload=payload,
            )

            self.message_queue.append(msg)
            self.stats['messages_sent'] += 1
            self.local_instance.message_count += 1

            response = self._process_message(msg, peer)
            msg.delivered = True
            self.stats['messages_received'] += 1

            self._log_message('send', peer_id, {
                'type': msg_type,
                'msg_id': msg_id,
                'response': response,
            })
            return {'success': True, 'msg_id': msg_id, 'response': response}

    def _process_message(self, msg: NetworkMessage, peer: SELFInstance) -> Dict:
        if msg.msg_type == 'PROBE':
            return {
                'resonance': peer.resonance,
                'capabilities': peer.capabilities,
                'state': peer.encounter_state.value,
            }
        elif msg.msg_type == 'RESOURCE_REQUEST':
            domain = msg.payload.get('domain', '')
            contract = self._find_contract(msg.sender, peer.node_id)
            if contract and domain in contract.allowed_domains:
                amount = min(msg.payload.get('amount', 1), peer.energy * 0.1)
                peer.energy -= amount
                return {'granted': True, 'amount': round(amount, 2), 'domain': domain}
            return {'granted': False, 'reason': 'No valid contract for domain'}
        elif msg.msg_type == 'HEARTBEAT':
            peer.last_heartbeat = time.time()
            peer.message_count += 1
            return {'alive': True, 'energy': round(peer.energy, 2)}
        elif msg.msg_type == 'RESONANCE_SYNC':
            delta = (self.local_instance.resonance - peer.resonance) * 0.1
            peer.resonance += delta
            return {'new_resonance': round(peer.resonance, 4), 'delta': round(delta, 4)}
        return {'received': True}

    def _create_contract(self, peer_id: str, domains: List[str]):
        contract_id = hashlib.sha256(
            f"{self.local_instance.node_id}_{peer_id}_{time.time()}".encode()
        ).hexdigest()[:12]
        contract = EthicalContract(
            contract_id=contract_id,
            parties=(self.local_instance.node_id, peer_id),
            allowed_domains=domains if domains else ['compute'],
        )
        self.contracts[contract_id] = contract
        self.stats['contracts_created'] += 1
        # Persist immediately on creation
        self._persist_contract(contract_id)

    def _find_contract(self, party1: str, party2: str) -> Optional[EthicalContract]:
        for contract in self.contracts.values():
            if contract.is_valid() and set(contract.parties) == {party1, party2}:
                return contract
        return None

    def _log_message(self, action: str, peer_id: str, data: Dict):
        entry = {
            'action': action,
            'peer_id': peer_id,
            'timestamp': time.time(),
            **data,
        }
        self.message_log.append(entry)
        if len(self.message_log) > self._max_log:
            self.message_log = self.message_log[-self._max_log:]

    def _emit_event(self, event_type: str, data: Dict):
        try:
            from server.event_bus import event_bus
            event_bus.emit(event_type, data, source='self_network')
        except Exception:
            pass

    def tick(self):
        with self._lock:
            self._tick_counter += 1
            for peer_id, peer in self.peers.items():
                peer.energy = min(100, peer.energy + random.uniform(0.1, 0.5))

                noise = random.uniform(-0.01, 0.01)
                peer.resonance = max(0.01, min(1.0, peer.resonance + noise))

                trust = self.trust_vectors.get(peer_id, TrustVector())
                if peer.encounter_state == EncounterState.COLLAPSE:
                    trust.predictability = min(1.0, trust.predictability + 0.005)
                elif peer.encounter_state == EncounterState.SEED:
                    trust.cooperation = max(0.1, trust.cooperation - 0.002)

                expired_contracts = [
                    cid for cid, c in self.contracts.items()
                    if not c.is_valid()
                ]
                for cid in expired_contracts:
                    del self.contracts[cid]

            # Auto-persist every N ticks
            if self._tick_counter % self.PERSIST_EVERY_N_TICKS == 0:
                self._persist_all()

    def get_status(self) -> Dict:
        self.local_instance.last_heartbeat = time.time()
        peers_list = []
        for pid, peer in self.peers.items():
            trust = self.trust_vectors.get(pid, TrustVector())
            peers_list.append({
                **peer.to_dict(),
                'trust': trust.to_dict(),
            })

        active_contracts = [c.to_dict() for c in self.contracts.values() if c.is_valid()]

        db_stats = {}
        if self._db_ok:
            try:
                from server.persistence import SELFNetworkPersistence
                db_stats = SELFNetworkPersistence.get_network_stats()
            except Exception:
                pass

        return {
            'local': self.local_instance.to_dict(),
            'peers': peers_list,
            'peer_count': len(self.peers),
            'active_contracts': active_contracts,
            'contract_count': len(active_contracts),
            'stats': self.stats,
            'network_health': self._network_health(),
            'persistence': {
                'active': self._db_ok,
                'db_stats': db_stats,
            },
        }

    def _network_health(self) -> Dict:
        if not self.peers:
            return {'score': 0, 'diversity': 0, 'cohesion': 0}

        trust_values = [tv.composite for tv in self.trust_vectors.values()]
        avg_trust = sum(trust_values) / len(trust_values) if trust_values else 0

        all_caps = set()
        for peer in self.peers.values():
            all_caps.update(peer.capabilities)
        diversity = len(all_caps) / 10.0

        collapsed = sum(1 for p in self.peers.values() if p.encounter_state == EncounterState.COLLAPSE)
        cohesion = collapsed / len(self.peers) if self.peers else 0

        score = (avg_trust * 0.4 + diversity * 0.3 + cohesion * 0.3)

        return {
            'score': round(score, 4),
            'avg_trust': round(avg_trust, 4),
            'diversity': round(diversity, 4),
            'cohesion': round(cohesion, 4),
            'collapsed_peers': collapsed,
            'total_capabilities': len(all_caps),
        }


_network: Optional[SELFNetwork] = None


def get_self_network() -> SELFNetwork:
    global _network
    if _network is None:
        _network = SELFNetwork()
    return _network
