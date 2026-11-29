"""
ÆTHER-OS Persistence Layer
===========================
Durable state storage for the living system.
Uses PostgreSQL for kernel state, oscillator snapshots, crystal ticks,
DATAKAI events, and emergence logs.
"""

import os
import json
import time
import psycopg2
import psycopg2.extras
from contextlib import contextmanager
from typing import Dict, List, Any, Optional, Tuple


DATABASE_URL = os.environ.get("DATABASE_URL", "")


@contextmanager
def get_conn():
    conn = psycopg2.connect(DATABASE_URL)
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


class AetherPersistence:
    
    @staticmethod
    def save_ecosystem_snapshot(tick: int, global_phi: float, global_energy: float,
                                triadic_phase: str, oscillator_data: Dict, 
                                resonance_matrix: Dict) -> int:
        with get_conn() as conn:
            cur = conn.cursor()
            cur.execute("""
                INSERT INTO ecosystem_snapshots 
                (tick, global_phi, global_energy, triadic_phase, oscillator_data, resonance_matrix)
                VALUES (%s, %s, %s, %s, %s, %s) RETURNING id
            """, (
                tick,
                str(global_phi),
                str(global_energy),
                triadic_phase,
                json.dumps(oscillator_data),
                json.dumps(resonance_matrix)
            ))
            return cur.fetchone()[0]

    @staticmethod
    def get_latest_snapshot() -> Optional[Dict]:
        with get_conn() as conn:
            cur = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
            cur.execute("""
                SELECT * FROM ecosystem_snapshots 
                ORDER BY id DESC LIMIT 1
            """)
            row = cur.fetchone()
            if row:
                row = dict(row)
                row['oscillator_data'] = json.loads(row['oscillator_data'])
                row['resonance_matrix'] = json.loads(row['resonance_matrix'])
            return row

    @staticmethod
    def save_crystal_tick(tick: int, phases: Dict, composite_phase: float,
                          harmonic_hz: float, event_level: str = None,
                          event_message: str = None) -> int:
        with get_conn() as conn:
            cur = conn.cursor()
            cur.execute("""
                INSERT INTO crystal_ticks 
                (tick, phase_mind, phase_earth, phase_spirit, phase_master, 
                 composite_phase, harmonic_hz, event_level, event_message)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s) RETURNING id
            """, (
                tick,
                str(phases.get('MIND', 0)),
                str(phases.get('EARTH', 0)),
                str(phases.get('SPIRIT', 0)),
                str(phases.get('MASTER', 0)),
                str(composite_phase),
                str(harmonic_hz),
                event_level,
                event_message
            ))
            return cur.fetchone()[0]

    @staticmethod
    def get_crystal_history(limit: int = 50) -> List[Dict]:
        with get_conn() as conn:
            cur = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
            cur.execute("""
                SELECT * FROM crystal_ticks 
                ORDER BY id DESC LIMIT %s
            """, (limit,))
            return [dict(r) for r in cur.fetchall()]

    @staticmethod
    def get_crystal_events(limit: int = 20) -> List[Dict]:
        with get_conn() as conn:
            cur = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
            cur.execute("""
                SELECT * FROM crystal_ticks 
                WHERE event_level IS NOT NULL 
                ORDER BY id DESC LIMIT %s
            """, (limit,))
            return [dict(r) for r in cur.fetchall()]

    @staticmethod
    def get_last_crystal_tick() -> Optional[int]:
        with get_conn() as conn:
            cur = conn.cursor()
            cur.execute("SELECT MAX(tick) FROM crystal_ticks")
            result = cur.fetchone()
            return result[0] if result and result[0] is not None else None

    @staticmethod
    def save_datakai_event(request_path: str, request_method: str,
                           pipeline_stage: str, action: str,
                           risk_score: float, contract_id: str = None,
                           metadata: Dict = None) -> int:
        with get_conn() as conn:
            cur = conn.cursor()
            cur.execute("""
                INSERT INTO datakai_events 
                (request_path, request_method, pipeline_stage, action, 
                 risk_score, contract_id, metadata)
                VALUES (%s, %s, %s, %s, %s, %s, %s) RETURNING id
            """, (
                request_path,
                request_method,
                pipeline_stage,
                action,
                str(risk_score),
                contract_id,
                json.dumps(metadata) if metadata else None
            ))
            return cur.fetchone()[0]

    @staticmethod
    def get_datakai_stats() -> Dict:
        with get_conn() as conn:
            cur = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
            cur.execute("""
                SELECT 
                    COUNT(*) as total_processed,
                    COUNT(CASE WHEN action = 'BLOCKED' THEN 1 END) as blocked,
                    COUNT(CASE WHEN action = 'ALLOWED' THEN 1 END) as allowed,
                    COUNT(CASE WHEN contract_id IS NOT NULL THEN 1 END) as contracts,
                    COUNT(DISTINCT request_path) as unique_paths
                FROM datakai_events
            """)
            return dict(cur.fetchone())

    @staticmethod
    def save_kernel_state(tick: int, entropy: float, phase: str,
                          bus_state: List, process_count: int) -> int:
        with get_conn() as conn:
            cur = conn.cursor()
            cur.execute("""
                INSERT INTO kernel_state_log 
                (tick, entropy, phase, bus_state, process_count)
                VALUES (%s, %s, %s, %s, %s) RETURNING id
            """, (
                tick,
                str(entropy),
                phase,
                json.dumps(bus_state),
                process_count
            ))
            return cur.fetchone()[0]

    @staticmethod
    def get_latest_kernel_state() -> Optional[Dict]:
        with get_conn() as conn:
            cur = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
            cur.execute("""
                SELECT * FROM kernel_state_log 
                ORDER BY id DESC LIMIT 1
            """)
            row = cur.fetchone()
            if row:
                row = dict(row)
                row['bus_state'] = json.loads(row['bus_state'])
            return row

    @staticmethod
    def save_emergence_event(tick: int, event_type: str, source: str,
                             description: str, phi: float, energy: float,
                             metadata: Dict = None) -> int:
        with get_conn() as conn:
            cur = conn.cursor()
            cur.execute("""
                INSERT INTO emergence_events 
                (tick, event_type, source, description, phi, energy, metadata)
                VALUES (%s, %s, %s, %s, %s, %s, %s) RETURNING id
            """, (
                tick,
                event_type,
                source,
                description,
                str(phi),
                str(energy),
                json.dumps(metadata) if metadata else None
            ))
            return cur.fetchone()[0]

    @staticmethod
    def get_emergence_history(limit: int = 30) -> List[Dict]:
        with get_conn() as conn:
            cur = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
            cur.execute("""
                SELECT * FROM emergence_events 
                ORDER BY id DESC LIMIT %s
            """, (limit,))
            rows = [dict(r) for r in cur.fetchall()]
            for r in rows:
                if r.get('metadata'):
                    r['metadata'] = json.loads(r['metadata'])
            return rows

    @staticmethod
    def create_auth_token(token: str, label: str, permissions: str = "read") -> int:
        with get_conn() as conn:
            cur = conn.cursor()
            cur.execute("""
                INSERT INTO system_auth_tokens (token, label, permissions)
                VALUES (%s, %s, %s) RETURNING id
            """, (token, label, permissions))
            return cur.fetchone()[0]

    @staticmethod
    def validate_token(token: str) -> Optional[Dict]:
        with get_conn() as conn:
            cur = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
            cur.execute("""
                SELECT * FROM system_auth_tokens 
                WHERE token = %s AND active = 1
            """, (token,))
            row = cur.fetchone()
            return dict(row) if row else None

    @staticmethod
    def get_system_stats() -> Dict:
        with get_conn() as conn:
            cur = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
            stats = {}
            cur.execute("SELECT COUNT(*) as count FROM ecosystem_snapshots")
            stats['ecosystem_snapshots'] = cur.fetchone()['count']
            cur.execute("SELECT COUNT(*) as count FROM crystal_ticks")
            stats['crystal_ticks'] = cur.fetchone()['count']
            cur.execute("SELECT COUNT(*) as count FROM datakai_events")
            stats['datakai_events'] = cur.fetchone()['count']
            cur.execute("SELECT COUNT(*) as count FROM kernel_state_log")
            stats['kernel_state_logs'] = cur.fetchone()['count']
            cur.execute("SELECT COUNT(*) as count FROM emergence_events")
            stats['emergence_events'] = cur.fetchone()['count']
            cur.execute("SELECT MAX(tick) as last_tick FROM kernel_state_log")
            result = cur.fetchone()
            stats['last_kernel_tick'] = result['last_tick'] if result else 0
            return stats


class SELFNetworkPersistence:
    """Persistence layer for the SELF Network — peers, trust vectors, and ethical contracts."""

    @staticmethod
    def ensure_tables():
        with get_conn() as conn:
            cur = conn.cursor()
            cur.execute("""
                CREATE TABLE IF NOT EXISTS self_network_peers (
                    id SERIAL PRIMARY KEY,
                    node_id TEXT NOT NULL UNIQUE,
                    name TEXT NOT NULL,
                    resonance TEXT NOT NULL,
                    capabilities TEXT NOT NULL,
                    energy TEXT NOT NULL,
                    encounter_state TEXT NOT NULL DEFAULT 'seed',
                    birth_time TEXT NOT NULL,
                    message_count INTEGER NOT NULL DEFAULT 0,
                    is_local INTEGER NOT NULL DEFAULT 0,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            cur.execute("""
                CREATE TABLE IF NOT EXISTS self_trust_vectors (
                    id SERIAL PRIMARY KEY,
                    peer_node_id TEXT NOT NULL UNIQUE,
                    cooperation TEXT NOT NULL,
                    predictability TEXT NOT NULL,
                    capability TEXT NOT NULL,
                    energy_synergy TEXT NOT NULL,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            cur.execute("""
                CREATE TABLE IF NOT EXISTS self_ethical_contracts (
                    id SERIAL PRIMARY KEY,
                    contract_id TEXT NOT NULL UNIQUE,
                    party1 TEXT NOT NULL,
                    party2 TEXT NOT NULL,
                    allowed_domains TEXT NOT NULL,
                    created_at_ts TEXT NOT NULL,
                    expires_at_ts TEXT NOT NULL,
                    active INTEGER NOT NULL DEFAULT 1,
                    violations INTEGER NOT NULL DEFAULT 0,
                    saved_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)

    @staticmethod
    def upsert_peer(node_id: str, name: str, resonance: float, capabilities: List[str],
                    energy: float, encounter_state: str, birth_time: float,
                    message_count: int, is_local: int = 0):
        with get_conn() as conn:
            cur = conn.cursor()
            cur.execute("""
                INSERT INTO self_network_peers
                    (node_id, name, resonance, capabilities, energy,
                     encounter_state, birth_time, message_count, is_local, updated_at)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, NOW())
                ON CONFLICT (node_id) DO UPDATE SET
                    name = EXCLUDED.name,
                    resonance = EXCLUDED.resonance,
                    capabilities = EXCLUDED.capabilities,
                    energy = EXCLUDED.energy,
                    encounter_state = EXCLUDED.encounter_state,
                    message_count = EXCLUDED.message_count,
                    updated_at = NOW()
            """, (
                node_id, name, str(resonance), json.dumps(capabilities),
                str(energy), encounter_state, str(birth_time), message_count, is_local
            ))

    @staticmethod
    def upsert_trust_vector(peer_node_id: str, cooperation: float, predictability: float,
                            capability: float, energy_synergy: float):
        with get_conn() as conn:
            cur = conn.cursor()
            cur.execute("""
                INSERT INTO self_trust_vectors
                    (peer_node_id, cooperation, predictability, capability, energy_synergy, updated_at)
                VALUES (%s, %s, %s, %s, %s, NOW())
                ON CONFLICT (peer_node_id) DO UPDATE SET
                    cooperation = EXCLUDED.cooperation,
                    predictability = EXCLUDED.predictability,
                    capability = EXCLUDED.capability,
                    energy_synergy = EXCLUDED.energy_synergy,
                    updated_at = NOW()
            """, (
                peer_node_id, str(cooperation), str(predictability),
                str(capability), str(energy_synergy)
            ))

    @staticmethod
    def save_contract(contract_id: str, party1: str, party2: str,
                      allowed_domains: List[str], created_at: float,
                      expires_at: float, active: bool = True, violations: int = 0):
        with get_conn() as conn:
            cur = conn.cursor()
            cur.execute("""
                INSERT INTO self_ethical_contracts
                    (contract_id, party1, party2, allowed_domains,
                     created_at_ts, expires_at_ts, active, violations)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                ON CONFLICT (contract_id) DO UPDATE SET
                    active = EXCLUDED.active,
                    violations = EXCLUDED.violations,
                    saved_at = NOW()
            """, (
                contract_id, party1, party2, json.dumps(allowed_domains),
                str(created_at), str(expires_at), 1 if active else 0, violations
            ))

    @staticmethod
    def update_contract_status(contract_id: str, active: bool, violations: int):
        with get_conn() as conn:
            cur = conn.cursor()
            cur.execute("""
                UPDATE self_ethical_contracts
                SET active = %s, violations = %s, saved_at = NOW()
                WHERE contract_id = %s
            """, (1 if active else 0, violations, contract_id))

    @staticmethod
    def load_all_peers() -> List[Dict]:
        with get_conn() as conn:
            cur = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
            cur.execute("SELECT * FROM self_network_peers ORDER BY is_local DESC, updated_at DESC")
            rows = [dict(r) for r in cur.fetchall()]
            for r in rows:
                r['capabilities'] = json.loads(r['capabilities'])
            return rows

    @staticmethod
    def load_trust_vectors() -> List[Dict]:
        with get_conn() as conn:
            cur = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
            cur.execute("SELECT * FROM self_trust_vectors")
            return [dict(r) for r in cur.fetchall()]

    @staticmethod
    def load_contracts() -> List[Dict]:
        with get_conn() as conn:
            cur = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
            cur.execute("""
                SELECT * FROM self_ethical_contracts
                WHERE active = 1 AND expires_at_ts::float > EXTRACT(EPOCH FROM NOW())
                ORDER BY saved_at DESC
            """)
            rows = [dict(r) for r in cur.fetchall()]
            for r in rows:
                r['allowed_domains'] = json.loads(r['allowed_domains'])
            return rows

    @staticmethod
    def get_network_stats() -> Dict:
        with get_conn() as conn:
            cur = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
            stats = {}
            cur.execute("SELECT COUNT(*) as count FROM self_network_peers WHERE is_local = 0")
            stats['total_peers'] = cur.fetchone()['count']
            cur.execute("SELECT COUNT(*) as count FROM self_trust_vectors")
            stats['trust_records'] = cur.fetchone()['count']
            cur.execute("SELECT COUNT(*) as count FROM self_ethical_contracts WHERE active = 1")
            stats['active_contracts'] = cur.fetchone()['count']
            cur.execute("SELECT COUNT(*) as count FROM self_ethical_contracts")
            stats['total_contracts'] = cur.fetchone()['count']
            cur.execute("SELECT AVG(cooperation::float) as avg_coop FROM self_trust_vectors")
            result = cur.fetchone()
            stats['avg_cooperation'] = round(float(result['avg_coop'] or 0), 4)
            return stats


class WalletPersistence:
    """
    Persistencia del FractalWallet + cadena HLC v0.4.

    Tablas:
      - wallet_state: singleton (1 row) con balances + producer_id + last_seq + last_hash
      - wallet_transactions: append-only log con event_hash + line_hash (tamper-evident)
      - wallet_claimed_rewards: anti-doble-claim de tours
    """

    @staticmethod
    def ensure_tables():
        with get_conn() as conn:
            cur = conn.cursor()
            cur.execute("""
                CREATE TABLE IF NOT EXISTS wallet_state (
                    id INTEGER PRIMARY KEY DEFAULT 1,
                    wallet_id TEXT NOT NULL,
                    producer_id TEXT NOT NULL,
                    air TEXT NOT NULL DEFAULT '0',
                    pulse TEXT NOT NULL DEFAULT '100',
                    glow TEXT NOT NULL DEFAULT '0',
                    klein TEXT NOT NULL DEFAULT '0',
                    root TEXT NOT NULL DEFAULT '0',
                    link TEXT NOT NULL DEFAULT '0',
                    karma TEXT NOT NULL DEFAULT '0.5',
                    sovereignty_index TEXT NOT NULL DEFAULT '0',
                    statistics TEXT NOT NULL DEFAULT '{}',
                    last_seq BIGINT NOT NULL DEFAULT -1,
                    last_event_hash TEXT NOT NULL DEFAULT '0000000000000000000000000000000000000000000000000000000000000000',
                    last_line_hash TEXT NOT NULL DEFAULT '0000000000000000000000000000000000000000000000000000000000000000',
                    hlc_l BIGINT NOT NULL DEFAULT 0,
                    hlc_c INTEGER NOT NULL DEFAULT 0,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    CONSTRAINT wallet_state_singleton CHECK (id = 1)
                )
            """)
            cur.execute("""
                CREATE TABLE IF NOT EXISTS wallet_transactions (
                    id BIGSERIAL PRIMARY KEY,
                    producer_id TEXT NOT NULL,
                    seq BIGINT NOT NULL,
                    hlc_timestamp BIGINT NOT NULL,
                    hlc_counter INTEGER NOT NULL,
                    event_id TEXT NOT NULL,
                    kind TEXT NOT NULL,
                    payload BYTEA NOT NULL,
                    prev_core_hash TEXT NOT NULL,
                    event_hash TEXT NOT NULL UNIQUE,
                    line_hash TEXT NOT NULL,
                    tx_type TEXT,
                    currency TEXT,
                    amount TEXT,
                    from_address TEXT,
                    to_address TEXT,
                    metadata TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    UNIQUE (producer_id, seq)
                )
            """)
            # Spec Æth3R HLC v0.4 §A2/§A3: MAC, sig opcional, past_gap_mark
            cur.execute("ALTER TABLE wallet_transactions ADD COLUMN IF NOT EXISTS mac TEXT")
            cur.execute("ALTER TABLE wallet_transactions ADD COLUMN IF NOT EXISTS sig TEXT")
            cur.execute("ALTER TABLE wallet_transactions ADD COLUMN IF NOT EXISTS past_gap_mark BOOLEAN DEFAULT FALSE")
            cur.execute("""
                CREATE INDEX IF NOT EXISTS idx_wtx_kind ON wallet_transactions(kind)
            """)
            cur.execute("""
                CREATE INDEX IF NOT EXISTS idx_wtx_created ON wallet_transactions(created_at DESC)
            """)
            cur.execute("""
                CREATE TABLE IF NOT EXISTS wallet_claimed_rewards (
                    id SERIAL PRIMARY KEY,
                    claim_key TEXT NOT NULL UNIQUE,
                    tour_id TEXT NOT NULL,
                    event_hash TEXT,
                    claimed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            # Spec Æth3R HLC v0.4 §2: Checkpoints atómicos cada 1024 eventos.
            # merkle_root = BLAKE3(concat(event_hashes)) sobre el bloque [start, end].
            cur.execute("""
                CREATE TABLE IF NOT EXISTS wallet_checkpoints (
                    id BIGSERIAL PRIMARY KEY,
                    block_offset BIGINT NOT NULL,
                    block_start_seq BIGINT NOT NULL,
                    block_end_seq BIGINT NOT NULL,
                    merkle_root TEXT NOT NULL,
                    producer_heads TEXT NOT NULL,
                    last_line_hash TEXT NOT NULL,
                    event_count INTEGER NOT NULL,
                    signature TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    UNIQUE (block_offset)
                )
            """)
            cur.execute("""
                CREATE INDEX IF NOT EXISTS idx_chk_offset ON wallet_checkpoints(block_offset DESC)
            """)

    @staticmethod
    def load_state() -> Optional[Dict]:
        """Carga el estado del wallet (None si no existe → cold start)."""
        with get_conn() as conn:
            cur = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
            cur.execute("SELECT * FROM wallet_state WHERE id = 1")
            row = cur.fetchone()
            if not row:
                return None
            row = dict(row)
            row['statistics'] = json.loads(row['statistics']) if row['statistics'] else {}
            return row

    @staticmethod
    def save_state(wallet_id: str, producer_id_hex: str, balances: Dict,
                   statistics: Dict, last_seq: int,
                   last_event_hash_hex: str, last_line_hash_hex: str,
                   hlc_l: int, hlc_c: int):
        """Upsert del estado del wallet (singleton id=1)."""
        with get_conn() as conn:
            cur = conn.cursor()
            cur.execute("""
                INSERT INTO wallet_state
                    (id, wallet_id, producer_id, air, pulse, glow, klein, root, link,
                     karma, sovereignty_index, statistics, last_seq,
                     last_event_hash, last_line_hash, hlc_l, hlc_c, updated_at)
                VALUES
                    (1, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, NOW())
                ON CONFLICT (id) DO UPDATE SET
                    wallet_id = EXCLUDED.wallet_id,
                    producer_id = EXCLUDED.producer_id,
                    air = EXCLUDED.air,
                    pulse = EXCLUDED.pulse,
                    glow = EXCLUDED.glow,
                    klein = EXCLUDED.klein,
                    root = EXCLUDED.root,
                    link = EXCLUDED.link,
                    karma = EXCLUDED.karma,
                    sovereignty_index = EXCLUDED.sovereignty_index,
                    statistics = EXCLUDED.statistics,
                    last_seq = EXCLUDED.last_seq,
                    last_event_hash = EXCLUDED.last_event_hash,
                    last_line_hash = EXCLUDED.last_line_hash,
                    hlc_l = EXCLUDED.hlc_l,
                    hlc_c = EXCLUDED.hlc_c,
                    updated_at = NOW()
            """, (
                wallet_id, producer_id_hex,
                str(balances.get('air', '0')),
                str(balances.get('pulse', '0')),
                str(balances.get('glow', '0')),
                str(balances.get('klein', '0')),
                str(balances.get('root', '0')),
                str(balances.get('link', '0')),
                str(balances.get('karma', '0')),
                str(balances.get('sovereignty_index', '0')),
                json.dumps(statistics),
                int(last_seq),
                last_event_hash_hex,
                last_line_hash_hex,
                int(hlc_l),
                int(hlc_c),
            ))

    @staticmethod
    def append_transaction(event_row: Dict, tx_meta: Dict):
        """
        Inserta un evento HLC + metadata económica del wallet.
        event_row: dict producido por hlc.event_to_db_row() — incluye
                   mac, sig, past_gap_mark según spec §A2/§A3.
        tx_meta: {tx_type, currency, amount, from_address, to_address, metadata}
        """
        with get_conn() as conn:
            cur = conn.cursor()
            cur.execute("""
                INSERT INTO wallet_transactions
                    (producer_id, seq, hlc_timestamp, hlc_counter, event_id, kind,
                     payload, prev_core_hash, event_hash, line_hash,
                     mac, sig, past_gap_mark,
                     tx_type, currency, amount, from_address, to_address, metadata)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s,
                        %s, %s, %s,
                        %s, %s, %s, %s, %s, %s)
                ON CONFLICT (event_hash) DO NOTHING
            """, (
                event_row['producer_id'],
                event_row['seq'],
                event_row['hlc_timestamp'],
                event_row['hlc_counter'],
                event_row['event_id'],
                event_row['kind'],
                psycopg2.Binary(event_row['payload']),
                event_row['prev_core_hash'],
                event_row['event_hash'],
                event_row['line_hash'],
                event_row.get('mac'),
                event_row.get('sig'),
                bool(event_row.get('past_gap_mark', False)),
                tx_meta.get('tx_type'),
                tx_meta.get('currency'),
                str(tx_meta.get('amount', '0')),
                tx_meta.get('from_address'),
                tx_meta.get('to_address'),
                json.dumps(tx_meta.get('metadata') or {}),
            ))

    @staticmethod
    def load_transactions(limit: int = 100) -> List[Dict]:
        with get_conn() as conn:
            cur = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
            cur.execute("""
                SELECT * FROM wallet_transactions
                ORDER BY id DESC
                LIMIT %s
            """, (limit,))
            rows = []
            for r in cur.fetchall():
                d = dict(r)
                if d.get('metadata'):
                    try:
                        d['metadata'] = json.loads(d['metadata'])
                    except Exception:
                        pass
                if isinstance(d.get('payload'), memoryview):
                    d['payload'] = bytes(d['payload'])
                rows.append(d)
            return rows

    @staticmethod
    def is_reward_claimed(claim_key: str) -> bool:
        with get_conn() as conn:
            cur = conn.cursor()
            cur.execute("SELECT 1 FROM wallet_claimed_rewards WHERE claim_key = %s",
                        (claim_key,))
            return cur.fetchone() is not None

    @staticmethod
    def mark_reward_claimed(claim_key: str, tour_id: str, event_hash_hex: str = None):
        with get_conn() as conn:
            cur = conn.cursor()
            cur.execute("""
                INSERT INTO wallet_claimed_rewards (claim_key, tour_id, event_hash)
                VALUES (%s, %s, %s)
                ON CONFLICT (claim_key) DO NOTHING
            """, (claim_key, tour_id, event_hash_hex))

    @staticmethod
    def get_claimed_rewards() -> List[str]:
        with get_conn() as conn:
            cur = conn.cursor()
            cur.execute("SELECT claim_key FROM wallet_claimed_rewards")
            return [r[0] for r in cur.fetchall()]

    @staticmethod
    def get_chain_stats() -> Dict:
        """Estadísticas de la cadena HLC del wallet."""
        with get_conn() as conn:
            cur = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
            stats = {}
            cur.execute("SELECT COUNT(*) as n FROM wallet_transactions")
            stats['total_events'] = cur.fetchone()['n']
            cur.execute("SELECT COUNT(DISTINCT producer_id) as n FROM wallet_transactions")
            stats['unique_producers'] = cur.fetchone()['n']
            cur.execute("SELECT MAX(seq) as max_seq FROM wallet_transactions")
            stats['max_seq'] = cur.fetchone()['max_seq']
            cur.execute("SELECT COUNT(*) as n FROM wallet_claimed_rewards")
            stats['claimed_rewards'] = cur.fetchone()['n']
            return stats

    @staticmethod
    def load_event_ids(producer_id_hex: str, limit: int = 100000) -> List[Tuple[str, str]]:
        """
        Devuelve [(event_id_hex, event_hash_hex)] para reabastecer
        `seen_event_ids` del HLCValidator tras un restart (INV-3).
        """
        with get_conn() as conn:
            cur = conn.cursor()
            cur.execute("""
                SELECT event_id, event_hash FROM wallet_transactions
                WHERE producer_id = %s
                ORDER BY id ASC
                LIMIT %s
            """, (producer_id_hex, limit))
            return [(r[0], r[1]) for r in cur.fetchall()]

    @staticmethod
    def verify_chain(limit: Optional[int] = None) -> Dict:
        """
        INV-4: verifica integridad de line_hash recalculando la cadena
        DESDE GÉNESIS (orden de inserción). Si se pasa `limit`, sigue
        empezando desde génesis y se detiene tras `limit` eventos —
        nunca se inicia en mitad de la cadena, lo que provocaría falsos
        positivos al asumir prev=ZERO_HASH.
        """
        from aeth3r_core.hlc import line_hash as compute_line_hash, ZERO_HASH

        with get_conn() as conn:
            cur = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
            if limit is None:
                cur.execute("""
                    SELECT event_hash, line_hash FROM wallet_transactions
                    ORDER BY id ASC
                """)
            else:
                cur.execute("""
                    SELECT event_hash, line_hash FROM wallet_transactions
                    ORDER BY id ASC
                    LIMIT %s
                """, (limit,))
            rows = cur.fetchall()

        if not rows:
            return {'ok': True, 'checked': 0, 'message': 'No events to verify'}

        prev = ZERO_HASH
        broken_at = None
        for i, r in enumerate(rows):
            ev_h = bytes.fromhex(r['event_hash'])
            stored_line = bytes.fromhex(r['line_hash'])
            recomputed = compute_line_hash(prev, ev_h)
            if recomputed != stored_line:
                broken_at = i
                break
            prev = stored_line

        if broken_at is None:
            return {'ok': True, 'checked': len(rows), 'last_line_hash': prev.hex()}
        else:
            return {
                'ok': False,
                'checked': len(rows),
                'broken_at': broken_at,
                'message': f'INV-4 violated at position {broken_at} (event {broken_at+1} of {len(rows)})',
            }

    # ────────────────────────────────────────────────────────────────
    # CHECKPOINTS — Spec Æth3R HLC v0.4 §2
    # ────────────────────────────────────────────────────────────────

    @staticmethod
    def write_checkpoint() -> Dict:
        """
        Crea un checkpoint atómico sobre TODOS los eventos sin checkpointear.

        Spec §2: cada 1024 eventos (o on-demand) computar:
          merkle_root = BLAKE3( concat(event_hash[i] por id ASC) )
          producer_heads = { producer_id: {seq, core_hash} } al cierre del bloque

        Devuelve metadata del checkpoint creado o {'ok': False, 'reason'} si no hay nada nuevo.
        """
        import blake3 as _blake3

        with get_conn() as conn:
            cur = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)

            # Atomicidad: pg_advisory_xact_lock serializa concurrent
            # write_checkpoint() — el lock se libera al COMMIT/ROLLBACK
            # implícito del context manager. Múltiples writers en paralelo
            # ya no pueden producir checkpoints solapados o inconsistentes.
            # Lock id arbitrario pero único para esta operación.
            cur.execute("SELECT pg_advisory_xact_lock(%s)", (0x7AE7C8C7_E57AE7C5,))

            # Último checkpoint para saber dónde empezar.
            # block_offset = id del último evento incluido en el checkpoint.
            cur.execute("""
                SELECT block_offset FROM wallet_checkpoints
                ORDER BY block_offset DESC LIMIT 1
            """)
            last = cur.fetchone()
            start_id = int(last['block_offset']) if last else 0

            # Eventos nuevos (id > start_id)
            cur.execute("""
                SELECT id, producer_id, seq, event_hash, line_hash
                FROM wallet_transactions
                WHERE id > %s
                ORDER BY id ASC
            """, (start_id,))
            rows = cur.fetchall()

            if not rows:
                return {'ok': False, 'reason': 'no_new_events',
                        'last_offset': start_id}

            # Merkle root: BLAKE3 sobre concatenación canónica de event_hashes
            hasher = _blake3.blake3()
            for r in rows:
                hasher.update(bytes.fromhex(r['event_hash']))
            merkle_root = hasher.digest().hex()

            # producer_heads al cierre del bloque
            heads: Dict[str, Dict[str, Any]] = {}
            for r in rows:
                pid = r['producer_id']
                # último (seq, core_hash) por producer en el bloque
                if pid not in heads or int(r['seq']) > heads[pid]['seq']:
                    heads[pid] = {
                        'seq': int(r['seq']),
                        'core_hash': r['event_hash'],
                    }

            block_start_seq = int(min(r['seq'] for r in rows))
            block_end_seq   = int(max(r['seq'] for r in rows))
            new_offset      = int(rows[-1]['id'])  # último id incluido
            last_line_hash  = rows[-1]['line_hash']
            event_count     = len(rows)

            cur.execute("""
                INSERT INTO wallet_checkpoints
                    (block_offset, block_start_seq, block_end_seq,
                     merkle_root, producer_heads, last_line_hash,
                     event_count, signature)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                ON CONFLICT (block_offset) DO NOTHING
            """, (
                new_offset, block_start_seq, block_end_seq,
                merkle_root, json.dumps(heads), last_line_hash,
                event_count, None,
            ))

            return {
                'ok': True,
                'block_offset': new_offset,
                'block_start_seq': block_start_seq,
                'block_end_seq': block_end_seq,
                'merkle_root': merkle_root,
                'producer_heads': heads,
                'last_line_hash': last_line_hash,
                'event_count': event_count,
            }

    @staticmethod
    def get_latest_checkpoint() -> Optional[Dict]:
        """Devuelve el último checkpoint creado, o None si aún no hay ninguno."""
        with get_conn() as conn:
            cur = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
            cur.execute("""
                SELECT * FROM wallet_checkpoints
                ORDER BY block_offset DESC
                LIMIT 1
            """)
            row = cur.fetchone()
            if not row:
                return None
            d = dict(row)
            try:
                d['producer_heads'] = json.loads(d['producer_heads'])
            except Exception:
                pass
            if d.get('created_at') is not None:
                d['created_at'] = d['created_at'].isoformat() if hasattr(d['created_at'], 'isoformat') else str(d['created_at'])
            return d

    @staticmethod
    def list_checkpoints(limit: int = 50) -> List[Dict]:
        with get_conn() as conn:
            cur = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
            cur.execute("""
                SELECT block_offset, block_start_seq, block_end_seq,
                       merkle_root, last_line_hash, event_count, created_at
                FROM wallet_checkpoints
                ORDER BY block_offset DESC
                LIMIT %s
            """, (limit,))
            out = []
            for r in cur.fetchall():
                d = dict(r)
                if d.get('created_at') is not None:
                    d['created_at'] = d['created_at'].isoformat() if hasattr(d['created_at'], 'isoformat') else str(d['created_at'])
                out.append(d)
            return out

    @staticmethod
    def get_pending_event_count() -> int:
        """Cuenta los eventos no incluidos en ningún checkpoint todavía."""
        with get_conn() as conn:
            cur = conn.cursor()
            cur.execute("SELECT COALESCE(MAX(block_offset), 0) FROM wallet_checkpoints")
            last_offset = int(cur.fetchone()[0])
            cur.execute("SELECT COUNT(*) FROM wallet_transactions WHERE id > %s", (last_offset,))
            return int(cur.fetchone()[0])

    @staticmethod
    def backfill_legacy_macs(session_key: bytes) -> Dict:
        """
        Spec §A2: garantiza que TODOS los eventos persistidos tengan MAC.

        Para cada row con mac IS NULL:
          1. Reconstruye Event canónico desde columnas (orden fijo, RFC 8949).
          2. Recomputa event_hash = BLAKE3(canonical_bytes).
          3. Si difiere del event_hash almacenado → row corrupta/tampered → STOP
             y reporta. NO se hace backfill (preservar evidencia forense).
          4. Computa MAC = HMAC-SHA256(session_key, canonical_bytes) y UPDATE.

        Retorna {ok, backfilled, tampered, tampered_seqs, total_legacy}.
        Es idempotente: corre cada arranque pero solo afecta rows con mac=NULL.
        """
        from aeth3r_core.hlc import (
            Event, HLC, canonical_encode, event_hash as compute_event_hash,
            compute_mac
        )

        with get_conn() as conn:
            cur = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
            cur.execute("""
                SELECT id, producer_id, seq, hlc_timestamp, hlc_counter,
                       event_id, kind, payload, prev_core_hash, event_hash
                FROM wallet_transactions
                WHERE mac IS NULL
                ORDER BY id ASC
            """)
            rows = cur.fetchall()

            if not rows:
                return {'ok': True, 'backfilled': 0, 'tampered': 0,
                        'tampered_seqs': [], 'total_legacy': 0}

            backfilled = 0
            tampered_seqs: List[int] = []
            update_cur = conn.cursor()

            for r in rows:
                payload_bytes = bytes(r['payload']) if isinstance(r['payload'], (memoryview, bytearray)) else r['payload']
                ev = Event(
                    producer_id=bytes.fromhex(r['producer_id']),
                    seq=int(r['seq']),
                    hlc=HLC(timestamp=int(r['hlc_timestamp']),
                            counter=int(r['hlc_counter'])),
                    event_id=bytes.fromhex(r['event_id']),
                    kind=r['kind'],
                    payload=payload_bytes,
                    prev_core_hash=bytes.fromhex(r['prev_core_hash']),
                )
                recomputed_hash = compute_event_hash(ev)
                stored_hash = bytes.fromhex(r['event_hash'])
                if recomputed_hash != stored_hash:
                    # Row corrupta o tamper. NO autenticar, NO backfill.
                    tampered_seqs.append(int(r['seq']))
                    continue

                mac_bytes = compute_mac(ev, session_key)
                update_cur.execute(
                    "UPDATE wallet_transactions SET mac = %s WHERE id = %s",
                    (mac_bytes.hex(), int(r['id']))
                )
                backfilled += 1

            return {
                'ok': len(tampered_seqs) == 0,
                'backfilled': backfilled,
                'tampered': len(tampered_seqs),
                'tampered_seqs': tampered_seqs,
                'total_legacy': len(rows),
            }


class PatentAlreadyGrantedError(RuntimeError):
    """Carrera multi-worker perdida: otro proceso ya marcó esta application_number
    como GRANTED en DB. El core debe revertir su mutación de memoria y devolver
    error_kind='conflict' al cliente (idempotencia entre procesos)."""
    pass


class QuantumMarketPersistence:
    """Persistencia L4 QuantumMarket: muta solo lo que cambia
    (registered_offices, patent_status, total_licenses_sold, total_royalties_earned)
    + appends de patent_registrations / external_licenses / technology_exchanges."""

    @staticmethod
    def ensure_tables():
        with get_conn() as conn:
            cur = conn.cursor()
            cur.execute("""
                CREATE TABLE IF NOT EXISTS qm_asset_state (
                    asset_id TEXT PRIMARY KEY,
                    registered_offices JSONB NOT NULL DEFAULT '[]'::jsonb,
                    patent_status TEXT NOT NULL DEFAULT 'INTERNAL',
                    total_licenses_sold INTEGER NOT NULL DEFAULT 0,
                    total_royalties_earned NUMERIC NOT NULL DEFAULT 0,
                    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
                )
            """)
            cur.execute("""
                -- INVARIANTE DE DOMINIO (append-only):
                -- Filas en qm_patent_registrations NUNCA se borran en runtime.
                -- Solo se INSERTan (vía save_patent_atomic) o se mutan vía
                -- transición monotónica PENDING→GRANTED (vía update_patent_grant_atomic).
                -- Esta garantía cierra la carrera teórica entre el UPDATE condicional
                -- y el SELECT discriminador en update_patent_grant_atomic: si la fila
                -- existía antes del UPDATE, sigue existiendo en el SELECT post-fact.
                -- Cualquier DELETE manual rompe la invariante de idempotencia inter-proceso.
                CREATE TABLE IF NOT EXISTS qm_patent_registrations (
                    id BIGSERIAL PRIMARY KEY,
                    application_number TEXT UNIQUE NOT NULL,
                    asset_id TEXT NOT NULL,
                    office TEXT NOT NULL,
                    currency TEXT NOT NULL,
                    registration_fee NUMERIC NOT NULL,
                    annual_maintenance NUMERIC NOT NULL DEFAULT 0,
                    status TEXT NOT NULL DEFAULT 'PENDING',
                    timestamp DOUBLE PRECISION NOT NULL
                )
            """)
            # Defensa multi-proceso: aunque el lock de proceso (asyncio + thread)
            # previene duplicados (asset_id, office) dentro de UNA instancia,
            # nada protege contra dos workers Flask. Este UNIQUE garantiza
            # invariante a nivel DB. Si se dispara, register_patent revierte
            # la mutación de memoria y devuelve persistence_error.
            cur.execute("""
                DO $$ BEGIN
                    IF NOT EXISTS (
                        SELECT 1 FROM pg_constraint
                        WHERE conname = 'qm_patent_unique_asset_office'
                    ) THEN
                        ALTER TABLE qm_patent_registrations
                        ADD CONSTRAINT qm_patent_unique_asset_office
                        UNIQUE (asset_id, office);
                    END IF;
                END $$;
            """)
            # Migración aditiva idempotente (Sesión 2026-05-06, drill B):
            # granted_timestamp vivía solo en memoria; tras restart se perdía.
            # Divergencia memoria/DB silenciosa que rompía la garantía declarada
            # en register_patent ("la memoria NO diverja de la DB"). NULL para
            # registrations en PENDING; se setea en update_patent_grant_atomic.
            cur.execute("""
                ALTER TABLE qm_patent_registrations
                ADD COLUMN IF NOT EXISTS granted_timestamp DOUBLE PRECISION
            """)
            cur.execute("""
                CREATE TABLE IF NOT EXISTS qm_external_licenses (
                    id BIGSERIAL PRIMARY KEY,
                    license_id TEXT UNIQUE NOT NULL,
                    asset_id TEXT NOT NULL,
                    asset_name TEXT NOT NULL,
                    buyer TEXT NOT NULL,
                    license_type TEXT NOT NULL,
                    license_fee_usd NUMERIC NOT NULL,
                    royalty_rate NUMERIC NOT NULL,
                    rights_retained TEXT,
                    terms TEXT,
                    timestamp DOUBLE PRECISION NOT NULL
                )
            """)
            cur.execute("""
                CREATE TABLE IF NOT EXISTS qm_technology_exchanges (
                    id BIGSERIAL PRIMARY KEY,
                    exchange_id TEXT UNIQUE NOT NULL,
                    our_asset_id TEXT NOT NULL,
                    our_asset_name TEXT NOT NULL,
                    our_value_usd NUMERIC NOT NULL,
                    their_technology TEXT NOT NULL,
                    their_value_usd NUMERIC NOT NULL,
                    counterparty TEXT NOT NULL,
                    value_differential NUMERIC NOT NULL,
                    our_rights TEXT,
                    their_rights_granted TEXT,
                    terms TEXT,
                    timestamp DOUBLE PRECISION NOT NULL
                )
            """)

    @staticmethod
    def _upsert_asset_state_cur(cur, asset_id: str, registered_offices: List[str],
                                patent_status: str, total_licenses_sold: int,
                                total_royalties_earned: float):
        cur.execute("""
            INSERT INTO qm_asset_state
                (asset_id, registered_offices, patent_status,
                 total_licenses_sold, total_royalties_earned, updated_at)
            VALUES (%s, %s::jsonb, %s, %s, %s, NOW())
            ON CONFLICT (asset_id) DO UPDATE SET
                registered_offices = EXCLUDED.registered_offices,
                patent_status = EXCLUDED.patent_status,
                total_licenses_sold = EXCLUDED.total_licenses_sold,
                total_royalties_earned = EXCLUDED.total_royalties_earned,
                updated_at = NOW()
        """, (asset_id, json.dumps(registered_offices), patent_status,
              total_licenses_sold, str(total_royalties_earned)))

    @staticmethod
    def upsert_asset_state(asset_id: str, registered_offices: List[str],
                           patent_status: str, total_licenses_sold: int,
                           total_royalties_earned: float):
        with get_conn() as conn:
            QuantumMarketPersistence._upsert_asset_state_cur(
                conn.cursor(), asset_id, registered_offices, patent_status,
                total_licenses_sold, total_royalties_earned)

    @staticmethod
    def save_patent_atomic(reg: Dict, asset_id: str, registered_offices: List[str],
                           patent_status: str, total_licenses_sold: int,
                           total_royalties_earned: float):
        """Inserta registro + actualiza asset_state en UNA transacción.
        Si falla cualquier paso, se hace rollback de ambos."""
        with get_conn() as conn:
            cur = conn.cursor()
            cur.execute("""
                INSERT INTO qm_patent_registrations
                    (application_number, asset_id, office, currency,
                     registration_fee, annual_maintenance, status, timestamp)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                ON CONFLICT (application_number) DO NOTHING
            """, (reg['application_number'], reg['asset_id'], reg['office'],
                  reg['currency'], str(reg['registration_fee']),
                  str(reg.get('annual_maintenance', 0)),
                  reg.get('status', 'PENDING'), reg['timestamp']))
            QuantumMarketPersistence._upsert_asset_state_cur(
                cur, asset_id, registered_offices, patent_status,
                total_licenses_sold, total_royalties_earned)

    @staticmethod
    def update_patent_grant_atomic(application_number: str, granted_timestamp: float,
                                   asset_id: str, registered_offices: List[str],
                                   patent_status: str, total_licenses_sold: int,
                                   total_royalties_earned: float):
        """Actualiza status de una registration a GRANTED + asset_state en UNA transacción.

        **Idempotencia multi-worker**: el UPDATE incluye `AND status <> 'GRANTED'`
        para que solo UN worker pueda ganar la transición PENDING→GRANTED, incluso
        bajo carrera entre procesos. Si row is None (perdimos la carrera o la
        registration no existe), distinguimos vía SELECT y lanzamos:
          - PatentAlreadyGrantedError si ya estaba GRANTED en DB → core mapea a conflict
          - RuntimeError genérico si no existe la application_number → core mapea a persistence_error

        Mismo patrón snapshot+rollback que save_patent_atomic.

        **Guard defensiva**: granted_timestamp DEBE ser float positivo. Caller
        que pase None reintroduciría el bug pre-patch (columna NULL). Failfast
        explícito en lugar de divergencia silenciosa."""
        if (granted_timestamp is None
                or not isinstance(granted_timestamp, (int, float))
                or granted_timestamp <= 0):
            raise ValueError(
                f"granted_timestamp must be positive float, got {granted_timestamp!r}"
            )
        with get_conn() as conn:
            cur = conn.cursor()
            cur.execute("""
                UPDATE qm_patent_registrations
                SET status = 'GRANTED', granted_timestamp = %s
                WHERE application_number = %s AND status <> 'GRANTED'
                RETURNING id
            """, (granted_timestamp, application_number))
            row = cur.fetchone()
            if row is None:
                cur.execute("""
                    SELECT status FROM qm_patent_registrations
                    WHERE application_number = %s
                """, (application_number,))
                existing = cur.fetchone()
                if existing is None:
                    raise RuntimeError(
                        f"application_number not found in DB: {application_number}"
                    )
                raise PatentAlreadyGrantedError(
                    f"application_number already GRANTED in DB (multi-worker race lost): {application_number}"
                )
            QuantumMarketPersistence._upsert_asset_state_cur(
                cur, asset_id, registered_offices, patent_status,
                total_licenses_sold, total_royalties_earned)

    @staticmethod
    def save_license_atomic(lic: Dict, asset_id: str, registered_offices: List[str],
                            patent_status: str, total_licenses_sold: int,
                            total_royalties_earned: float):
        """Inserta licencia + actualiza asset_state en UNA transacción."""
        with get_conn() as conn:
            cur = conn.cursor()
            cur.execute("""
                INSERT INTO qm_external_licenses
                    (license_id, asset_id, asset_name, buyer, license_type,
                     license_fee_usd, royalty_rate, rights_retained, terms, timestamp)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                ON CONFLICT (license_id) DO NOTHING
            """, (lic['license_id'], lic['asset_id'], lic['asset_name'],
                  lic['buyer'], lic['license_type'], str(lic['license_fee_usd']),
                  str(lic['royalty_rate']), lic.get('rights_retained'),
                  lic.get('terms'), lic['timestamp']))
            QuantumMarketPersistence._upsert_asset_state_cur(
                cur, asset_id, registered_offices, patent_status,
                total_licenses_sold, total_royalties_earned)

    @staticmethod
    def insert_patent_registration(reg: Dict):
        with get_conn() as conn:
            cur = conn.cursor()
            cur.execute("""
                INSERT INTO qm_patent_registrations
                    (application_number, asset_id, office, currency,
                     registration_fee, annual_maintenance, status, timestamp)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                ON CONFLICT (application_number) DO NOTHING
            """, (reg['application_number'], reg['asset_id'], reg['office'],
                  reg['currency'], str(reg['registration_fee']),
                  str(reg.get('annual_maintenance', 0)),
                  reg.get('status', 'PENDING'), reg['timestamp']))

    @staticmethod
    def insert_external_license(lic: Dict):
        with get_conn() as conn:
            cur = conn.cursor()
            cur.execute("""
                INSERT INTO qm_external_licenses
                    (license_id, asset_id, asset_name, buyer, license_type,
                     license_fee_usd, royalty_rate, rights_retained, terms, timestamp)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                ON CONFLICT (license_id) DO NOTHING
            """, (lic['license_id'], lic['asset_id'], lic['asset_name'],
                  lic['buyer'], lic['license_type'], str(lic['license_fee_usd']),
                  str(lic['royalty_rate']), lic.get('rights_retained'),
                  lic.get('terms'), lic['timestamp']))

    @staticmethod
    def insert_technology_exchange(ex: Dict):
        with get_conn() as conn:
            cur = conn.cursor()
            cur.execute("""
                INSERT INTO qm_technology_exchanges
                    (exchange_id, our_asset_id, our_asset_name, our_value_usd,
                     their_technology, their_value_usd, counterparty,
                     value_differential, our_rights, their_rights_granted, terms, timestamp)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                ON CONFLICT (exchange_id) DO NOTHING
            """, (ex['exchange_id'], ex['our_asset_id'], ex['our_asset_name'],
                  str(ex['our_value_usd']), ex['their_technology'],
                  str(ex['their_value_usd']), ex['counterparty'],
                  str(ex['value_differential']), ex.get('our_rights'),
                  ex.get('their_rights_granted'), ex.get('terms'), ex['timestamp']))

    @staticmethod
    def load_asset_states() -> Dict[str, Dict]:
        with get_conn() as conn:
            cur = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
            cur.execute("SELECT * FROM qm_asset_state")
            out = {}
            for r in cur.fetchall():
                d = dict(r)
                offices = d['registered_offices']
                if isinstance(offices, str):
                    offices = json.loads(offices)
                out[d['asset_id']] = {
                    'registered_offices': offices or [],
                    'patent_status': d['patent_status'],
                    'total_licenses_sold': int(d['total_licenses_sold']),
                    'total_royalties_earned': float(d['total_royalties_earned']),
                }
            return out

    @staticmethod
    def has_granted_registration_for_asset(asset_id: str) -> bool:
        """Source of truth para el contrato `PATENT_GRANTED ⟺ ≥1 GRANTED`
        cuando la persistencia está habilitada (multi-worker safe).

        Patch D2 (sesión 2026-05-06, hallazgo MEDIUM): `register_patent`
        derivaba `already_has_granted` SOLO de `self.patent_registrations`
        en memoria. En despliegue multi-worker (gunicorn workers > 1) los
        in-memory states divergen entre workers; un worker desincronizado
        podía persistir `patent_status='PATENT_PENDING'` sobre un asset
        cuya tabla `qm_patent_registrations` ya tenía ≥1 GRANTED escrita
        por OTRO worker, rompiendo el invariante a nivel DB.

        Esta consulta SQL pregunta a la única fuente compartida (Postgres)
        en cada `register_patent`, eliminando la divergencia inter-worker.
        """
        with get_conn() as conn:
            cur = conn.cursor()
            cur.execute(
                "SELECT 1 FROM qm_patent_registrations "
                "WHERE asset_id = %s AND status = 'GRANTED' LIMIT 1",
                (asset_id,)
            )
            return cur.fetchone() is not None

    @staticmethod
    def load_patent_registrations() -> List[Dict]:
        with get_conn() as conn:
            cur = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
            cur.execute("SELECT * FROM qm_patent_registrations ORDER BY id ASC")
            rows = []
            for r in cur.fetchall():
                d = dict(r)
                row = {
                    'application_number': d['application_number'],
                    'asset_id': d['asset_id'],
                    'office': d['office'],
                    'currency': d['currency'],
                    'registration_fee': float(d['registration_fee']),
                    'annual_maintenance': float(d['annual_maintenance']),
                    'status': d['status'],
                    'timestamp': float(d['timestamp']),
                }
                # granted_timestamp solo presente para registrations GRANTED.
                # Mantener simetría con la rama in-memory (donde la clave existe
                # solo después de grant_patent) para que el snapshot tras restart
                # sea indistinguible del snapshot pre-restart.
                gt = d.get('granted_timestamp')
                if gt is not None:
                    row['granted_timestamp'] = float(gt)
                rows.append(row)
            return rows

    @staticmethod
    def load_external_licenses() -> List[Dict]:
        with get_conn() as conn:
            cur = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
            cur.execute("SELECT * FROM qm_external_licenses ORDER BY id ASC")
            rows = []
            for r in cur.fetchall():
                d = dict(r)
                rows.append({
                    'license_id': d['license_id'],
                    'asset_id': d['asset_id'],
                    'asset_name': d['asset_name'],
                    'buyer': d['buyer'],
                    'license_type': d['license_type'],
                    'license_fee_usd': float(d['license_fee_usd']),
                    'royalty_rate': float(d['royalty_rate']),
                    'rights_retained': d['rights_retained'],
                    'terms': d['terms'],
                    'timestamp': float(d['timestamp']),
                })
            return rows

    @staticmethod
    def load_technology_exchanges() -> List[Dict]:
        with get_conn() as conn:
            cur = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
            cur.execute("SELECT * FROM qm_technology_exchanges ORDER BY id ASC")
            rows = []
            for r in cur.fetchall():
                d = dict(r)
                rows.append({
                    'exchange_id': d['exchange_id'],
                    'our_asset_id': d['our_asset_id'],
                    'our_asset_name': d['our_asset_name'],
                    'our_value_usd': float(d['our_value_usd']),
                    'their_technology': d['their_technology'],
                    'their_value_usd': float(d['their_value_usd']),
                    'counterparty': d['counterparty'],
                    'value_differential': float(d['value_differential']),
                    'our_rights': d['our_rights'],
                    'their_rights_granted': d['their_rights_granted'],
                    'terms': d['terms'],
                    'timestamp': float(d['timestamp']),
                })
            return rows


class WalletInventoryPersistence:
    """Persistencia de InventoryItem del FractalWallet en PostgreSQL."""

    @staticmethod
    def ensure_tables():
        with get_conn() as conn:
            cur = conn.cursor()
            cur.execute("""
                CREATE TABLE IF NOT EXISTS wallet_inventory_items (
                    item_id TEXT PRIMARY KEY,
                    wallet_id TEXT NOT NULL,
                    name TEXT NOT NULL,
                    mantra_key TEXT NOT NULL,
                    category TEXT NOT NULL,
                    value_air NUMERIC NOT NULL DEFAULT 0,
                    frequencies JSONB NOT NULL DEFAULT '[]'::jsonb,
                    crystallized BOOLEAN NOT NULL DEFAULT FALSE,
                    akashic_hash TEXT NOT NULL DEFAULT '',
                    metadata JSONB NOT NULL DEFAULT '{}'::jsonb,
                    acquired_at DOUBLE PRECISION NOT NULL
                )
            """)
            cur.execute("""
                CREATE INDEX IF NOT EXISTS idx_wallet_inventory_wallet_id
                ON wallet_inventory_items(wallet_id)
            """)

    @staticmethod
    def upsert_item(wallet_id: str, item_id: str, name: str, mantra_key: str,
                    category: str, value_air: float, frequencies: List[float],
                    crystallized: bool, akashic_hash: str, metadata: Dict,
                    acquired_at: float):
        with get_conn() as conn:
            cur = conn.cursor()
            cur.execute("""
                INSERT INTO wallet_inventory_items
                    (item_id, wallet_id, name, mantra_key, category, value_air,
                     frequencies, crystallized, akashic_hash, metadata, acquired_at)
                VALUES (%s, %s, %s, %s, %s, %s, %s::jsonb, %s, %s, %s::jsonb, %s)
                ON CONFLICT (item_id) DO UPDATE SET
                    name = EXCLUDED.name,
                    mantra_key = EXCLUDED.mantra_key,
                    category = EXCLUDED.category,
                    value_air = EXCLUDED.value_air,
                    frequencies = EXCLUDED.frequencies,
                    crystallized = EXCLUDED.crystallized,
                    akashic_hash = EXCLUDED.akashic_hash,
                    metadata = EXCLUDED.metadata
            """, (item_id, wallet_id, name, mantra_key, category, str(value_air),
                  json.dumps(frequencies), crystallized, akashic_hash,
                  json.dumps(metadata or {}), acquired_at))

    @staticmethod
    def load_items_for_wallet(wallet_id: str) -> List[Dict]:
        with get_conn() as conn:
            cur = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
            cur.execute("""
                SELECT * FROM wallet_inventory_items
                WHERE wallet_id = %s
                ORDER BY acquired_at ASC
            """, (wallet_id,))
            rows = []
            for r in cur.fetchall():
                d = dict(r)
                freqs = d['frequencies']
                if isinstance(freqs, str):
                    freqs = json.loads(freqs)
                meta = d['metadata']
                if isinstance(meta, str):
                    meta = json.loads(meta)
                rows.append({
                    'item_id': d['item_id'],
                    'name': d['name'],
                    'mantra_key': d['mantra_key'],
                    'category': d['category'],
                    'value_air': float(d['value_air']),
                    'frequencies': freqs or [],
                    'crystallized': bool(d['crystallized']),
                    'akashic_hash': d['akashic_hash'] or '',
                    'metadata': meta or {},
                    'acquired_at': float(d['acquired_at']),
                })
            return rows


wallet_persistence = WalletPersistence()
self_persistence = SELFNetworkPersistence()
persistence = AetherPersistence()
qm_persistence = QuantumMarketPersistence()
wallet_inventory_persistence = WalletInventoryPersistence()
