"""
ÆTH3R HLC v0.4 — Hybrid Logical Clock with Tamper-Evident Event Chain
=======================================================================

Implementación destilada y minimalista del HLC v0.4 para ÆTHER-OS.

INVARIANTES (formalizadas):
  INV-1: Monotonía estricta por productor — seq estrictamente creciente.
  INV-2: Continuidad causal — prev_core_hash debe coincidir con hash del evento previo.
  INV-3: Unicidad fuerte de event_id — mismo id + distinto hash → equivocation.
  INV-4: Cadena de integridad del log — line_hash encadena event_hashes.
  INV-5: Determinismo de replay — orden total + monotonicidad → mismo estado.

TRES TIEMPOS SEPARADOS:
  - timestamp (ms wall clock) — tiempo físico
  - counter (u16) — contador lógico para resolver colisiones del ms
  - seq (u64) — contador determinista por productor (no físico)

CANONICALIZACIÓN: CBOR determinístico (RFC 8949 §4.2.1) sin floats, sin metadata extra.
HASH: BLAKE3 (32 bytes).
MAC opcional: HMAC-SHA256 con session_key.
"""

import hmac
import hashlib
import os
import time
import uuid
import threading
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Any, Tuple

import cbor2
import blake3


# Ventanas de validación según spec formal Æth3R HLC v0.4 §A3
W_FUTURE_MS = 1_800_000  # 30 min — rechaza eventos del futuro lejano (future_poison)
W_PAST_MS   = 300_000    # 5 min — eventos más antiguos: accept-with-mark (past_gap)
MAX_COUNTER = 65_535     # u16 max para counter dentro de un mismo ms

# Aliases retro-compatibles (deprecated)
FUTURE_POISON_MS = W_FUTURE_MS
PAST_POISON_MS = W_PAST_MS


# ──────────────────────────────────────────────────────────────────
# ESTRUCTURAS
# ──────────────────────────────────────────────────────────────────

@dataclass
class HLC:
    """Reloj lógico híbrido: timestamp físico + contador lógico."""
    timestamp: int  # u64 ms desde epoch
    counter: int    # u16

    def to_tuple(self) -> Tuple[int, int]:
        return (self.timestamp, self.counter)

    def __lt__(self, other: 'HLC') -> bool:
        return self.to_tuple() < other.to_tuple()

    def __le__(self, other: 'HLC') -> bool:
        return self.to_tuple() <= other.to_tuple()

    def to_dict(self) -> Dict[str, int]:
        return {'timestamp': self.timestamp, 'counter': self.counter}

    @classmethod
    def from_dict(cls, d: Dict[str, int]) -> 'HLC':
        return cls(timestamp=int(d['timestamp']), counter=int(d['counter']))


@dataclass
class Event:
    """Evento atómico del HLC. Inmutable una vez emitido."""
    producer_id: bytes      # 32 bytes
    seq: int                # u64 estrictamente creciente por producer
    hlc: HLC
    event_id: bytes         # 16 bytes (UUID4 raw)
    kind: str               # tipo de evento (ej: "wallet.tx", "tour.reward")
    payload: bytes          # contenido serializado
    prev_core_hash: bytes   # 32 bytes — hash del evento previo del mismo producer

    def event_id_hex(self) -> str:
        return self.event_id.hex()

    def producer_id_hex(self) -> str:
        return self.producer_id.hex()


# ──────────────────────────────────────────────────────────────────
# CANONICALIZACIÓN, HASH Y MAC
# ──────────────────────────────────────────────────────────────────

def canonical_encode(ev: Event) -> bytes:
    """
    Canonicalización determinista vía CBOR (RFC 8949 §4.2.1).

    Orden FIJO de campos:
      [producer_id, seq, ts, counter, event_id, kind, payload, prev_core_hash]

    cbor2.dumps con canonical=True garantiza: enteros mínimos, sin floats,
    map keys ordenadas, sin tags innecesarios → reproducible byte-a-byte.
    """
    fields = [
        ev.producer_id,           # bytes[32]
        ev.seq,                   # u64
        ev.hlc.timestamp,         # u64 ms
        ev.hlc.counter,           # u16
        ev.event_id,              # bytes[16]
        ev.kind,                  # str
        ev.payload,               # bytes
        ev.prev_core_hash,        # bytes[32]
    ]
    return cbor2.dumps(fields, canonical=True)


def event_hash(ev: Event) -> bytes:
    """BLAKE3-256 del canonical encoding. Estable y reproducible."""
    return blake3.blake3(canonical_encode(ev)).digest()


def compute_mac(ev: Event, session_key: bytes) -> bytes:
    """HMAC-SHA256 opcional para autenticación de origen."""
    return hmac.new(session_key, canonical_encode(ev), hashlib.sha256).digest()


def line_hash(prev_line_hash: bytes, ev_hash: bytes) -> bytes:
    """
    INV-4: cadena de integridad del FlashLog.
      line_hash(r_i) = BLAKE3(line_hash(r_{i-1}) || event_hash(r_i))

    Con prev_line_hash = b'\\x00'*32 para el primer registro (génesis).
    """
    return blake3.blake3(prev_line_hash + ev_hash).digest()


# ──────────────────────────────────────────────────────────────────
# NODO HLC — generación + merge
# ──────────────────────────────────────────────────────────────────

class NodeHLC:
    """
    Reloj de un nodo. Genera HLCs estrictamente monótonos y mergea
    HLCs remotas avanzando el reloj local sin violar la causalidad.
    """

    def __init__(self):
        self._L: int = 0  # último timestamp ms emitido
        self._C: int = 0  # contador dentro de _L
        self._lock = threading.Lock()

    @staticmethod
    def _wall_ms() -> int:
        return int(time.time() * 1000)

    def generate(self) -> HLC:
        """
        Genera una HLC estrictamente mayor que cualquier HLC previa de este nodo.

        Si counter desborda u16 dentro de un ms, espera hasta el siguiente ms.
        """
        with self._lock:
            now = self._wall_ms()
            if now > self._L:
                self._L = now
                self._C = 0
            else:
                self._C += 1
                if self._C > MAX_COUNTER:
                    # Bloqueo mínimo hasta siguiente ms
                    while self._wall_ms() <= self._L:
                        time.sleep(0.001)
                    self._L = self._wall_ms()
                    self._C = 0
            return HLC(self._L, self._C)

    def merge(self, remote: HLC) -> Tuple[bool, Optional[str]]:
        """
        Avanza el reloj local con base en una HLC remota observada.

        Devuelve (alarma, motivo). alarma=True si la HLC remota cae fuera
        de la ventana FUTURE (rechazo). Si cae fuera de la ventana PAST
        emite "past_gap" como alarma soft pero igualmente avanza el reloj
        (accept-with-mark según spec §A3).
        """
        with self._lock:
            now = self._wall_ms()

            if remote.timestamp > now + W_FUTURE_MS:
                return True, "future_poison"
            past_gap_mark = remote.timestamp < now - W_PAST_MS

            new_L = max(self._L, remote.timestamp, now)
            if new_L == self._L and new_L == remote.timestamp:
                self._C = max(self._C, remote.counter) + 1
            elif new_L == remote.timestamp:
                self._C = remote.counter + 1
            elif new_L == self._L:
                self._C += 1
            else:
                self._C = 0

            self._L = new_L

            if self._C > MAX_COUNTER:
                while self._wall_ms() <= self._L:
                    time.sleep(0.001)
                self._L = self._wall_ms()
                self._C = 0

            # Past gap es soft-alarm: ya avanzamos el reloj, solo marcamos.
            if past_gap_mark:
                return False, "past_gap"
            return False, None

    def state(self) -> Dict[str, int]:
        return {'L': self._L, 'C': self._C}

    def restore(self, L: int, C: int):
        """Restaura estado tras reinicio (desde persistencia)."""
        with self._lock:
            self._L = max(self._L, int(L))
            self._C = max(self._C, int(C))


# ──────────────────────────────────────────────────────────────────
# CADENA POR PRODUCTOR — fork detection + dedup
# ──────────────────────────────────────────────────────────────────

ZERO_HASH = b'\x00' * 32


class ProducerChain:
    """
    Estado por producer_id necesario para validar INV-1, INV-2, INV-3.

    Mantiene:
      - last_seq: último seq aceptado
      - last_hash: hash del último evento (para INV-2: prev_core_hash)
      - seen_event_ids: dict event_id -> event_hash (para INV-3)
    """

    def __init__(self):
        self.last_seq: int = -1
        self.last_hash: bytes = ZERO_HASH
        self.seen_event_ids: Dict[bytes, bytes] = {}

    def restore(self, last_seq: int, last_hash: bytes):
        self.last_seq = max(self.last_seq, int(last_seq))
        if last_hash and len(last_hash) == 32:
            self.last_hash = last_hash


class HLCValidator:
    """
    Aceptador de eventos con todas las validaciones A2-A4.

    Mantiene una ProducerChain por producer_id.
    Devuelve un dict con {ok, reason, alarm} por cada accept_event.
    """

    def __init__(self, node_hlc: Optional[NodeHLC] = None,
                 session_key: Optional[bytes] = None):
        self.node_hlc = node_hlc or NodeHLC()
        self.session_key = session_key
        self.chains: Dict[bytes, ProducerChain] = {}

    def _chain(self, producer_id: bytes) -> ProducerChain:
        if producer_id not in self.chains:
            self.chains[producer_id] = ProducerChain()
        return self.chains[producer_id]

    def accept_event(self, ev: Event, mac: Optional[bytes] = None,
                     sig: Optional[bytes] = None,
                     pub_key: Optional[bytes] = None) -> Dict[str, Any]:
        """
        Aplica las reglas A2–A4 de la spec formal Æth3R HLC v0.4.

        Devuelve dict con:
          {ok, reason, alarm, event_hash, past_gap_mark}

        A2 — Validación criptográfica (integridad):
          - MAC obligatorio si session_key está configurada (mac_fail).
          - Ed25519 sig opcional si sig + pub_key proporcionados (sig_fail).
        A3 — Ventanas anti-time-poisoning:
          - W_FUTURE = 30 min → future_poison + rechazo.
          - W_PAST = 5 min → past_gap + ACEPTAR CON MARCA.
        A4 — Deduplicación y anti-fork (núcleo fuerte):
          - event_id duplicado + mismo hash → DUPLICATE_IDEMPOTENT (silencioso).
          - event_id duplicado + hash distinto → duplicate_id_conflict.
          - (producer_id, seq) duplicado con hash distinto → fork_equivocation.
          - seq ≤ last_seq → seq_violation.
          - seq == last_seq+1 con prev_core_hash != last_hash → prev_hash_mismatch.
        """
        # ── A2: MAC obligatorio si hay session_key ──────────────────────
        if self.session_key is not None:
            if mac is None or len(mac) != 32:
                return {'ok': False, 'reason': 'MAC_REQUIRED',
                        'alarm': 'mac_fail', 'event_hash': None,
                        'past_gap_mark': False}
            expected = compute_mac(ev, self.session_key)
            if not hmac.compare_digest(expected, mac):
                return {'ok': False, 'reason': 'MAC_FAIL', 'alarm': 'mac_fail',
                        'event_hash': None, 'past_gap_mark': False}

        # ── A2: Ed25519 sig opcional ────────────────────────────────────
        if sig is not None and pub_key is not None:
            try:
                from cryptography.hazmat.primitives.asymmetric.ed25519 import (
                    Ed25519PublicKey
                )
                Ed25519PublicKey.from_public_bytes(pub_key).verify(
                    sig, canonical_encode(ev)
                )
            except Exception:
                return {'ok': False, 'reason': 'SIG_FAIL', 'alarm': 'sig_fail',
                        'event_hash': None, 'past_gap_mark': False}

        # ── A3: ventanas temporales ─────────────────────────────────────
        now_ms = int(time.time() * 1000)
        past_gap_mark = False
        if ev.hlc.timestamp > now_ms + W_FUTURE_MS:
            return {'ok': False, 'reason': 'FUTURE_POISON',
                    'alarm': 'future_poison', 'event_hash': None,
                    'past_gap_mark': False}
        if ev.hlc.timestamp < now_ms - W_PAST_MS:
            # Spec §A3: aceptar con marca, NO rechazar.
            past_gap_mark = True

        # Calculamos el hash una sola vez
        h = event_hash(ev)
        chain = self._chain(ev.producer_id)

        # ── A4: INV-3 unicidad de event_id ──────────────────────────────
        if ev.event_id in chain.seen_event_ids:
            existing = chain.seen_event_ids[ev.event_id]
            if existing == h:
                # Mismo evento exactamente → idempotente, dedup silenciosa
                return {'ok': False, 'reason': 'DUPLICATE_IDEMPOTENT',
                        'alarm': None, 'event_hash': h,
                        'past_gap_mark': past_gap_mark}
            else:
                return {'ok': False, 'reason': 'DUPLICATE_ID_CONFLICT',
                        'alarm': 'duplicate_id_conflict', 'event_hash': h,
                        'past_gap_mark': past_gap_mark}

        # ── A4: INV-1 monotonía de seq ──────────────────────────────────
        if ev.seq <= chain.last_seq:
            # Si seq ya existe (==) podría ser fork_equivocation; si es <
            # es una violación pura del orden monótono.
            if ev.seq == chain.last_seq and h != chain.last_hash:
                return {'ok': False, 'reason': 'FORK_EQUIVOCATION',
                        'alarm': 'fork_equivocation', 'event_hash': h,
                        'past_gap_mark': past_gap_mark}
            return {'ok': False, 'reason': 'SEQ_VIOLATION',
                    'alarm': 'seq_violation', 'event_hash': h,
                    'past_gap_mark': past_gap_mark}

        # ── A4: INV-2 continuidad causal ────────────────────────────────
        if chain.last_seq >= 0:
            if ev.prev_core_hash != chain.last_hash:
                # Spec §A4: cuando seq == last_seq+1 pero prev_core_hash
                # no coincide → prev_hash_mismatch (fork por reescritura).
                if ev.seq == chain.last_seq + 1:
                    return {'ok': False, 'reason': 'PREV_HASH_MISMATCH',
                            'alarm': 'prev_hash_mismatch', 'event_hash': h,
                            'past_gap_mark': past_gap_mark}
                # Salto de seq con prev incorrecto → fork
                return {'ok': False, 'reason': 'FORK_EQUIVOCATION',
                        'alarm': 'fork_equivocation', 'event_hash': h,
                        'past_gap_mark': past_gap_mark}
        else:
            # Primer evento del productor → prev_core_hash debe ser ZERO_HASH
            if ev.prev_core_hash != ZERO_HASH:
                return {'ok': False, 'reason': 'PREV_HASH_MISMATCH',
                        'alarm': 'prev_hash_mismatch', 'event_hash': h,
                        'past_gap_mark': past_gap_mark}

        # Mergeamos la HLC al reloj local (puede levantar past_gap soft)
        alarm_merge, reason_merge = self.node_hlc.merge(ev.hlc)

        # Aceptado: actualizamos cadena
        chain.last_seq = ev.seq
        chain.last_hash = h
        chain.seen_event_ids[ev.event_id] = h

        # past_gap puede venir tanto de A3 directo como del merge
        final_alarm = reason_merge if alarm_merge or reason_merge == 'past_gap' else None
        if past_gap_mark and final_alarm is None:
            final_alarm = 'past_gap'

        return {
            'ok': True,
            'reason': None,
            'alarm': final_alarm,
            'event_hash': h,
            'past_gap_mark': past_gap_mark or (reason_merge == 'past_gap'),
        }


# ──────────────────────────────────────────────────────────────────
# HELPERS — generación de eventos y serialización para persistencia
# ──────────────────────────────────────────────────────────────────

def make_event(producer_id: bytes, kind: str, payload: bytes,
               seq: int, hlc: HLC, prev_core_hash: bytes,
               event_id: Optional[bytes] = None) -> Event:
    """Constructor de eventos con event_id auto-generado si se omite."""
    if event_id is None:
        event_id = uuid.uuid4().bytes
    return Event(
        producer_id=producer_id,
        seq=seq,
        hlc=hlc,
        event_id=event_id,
        kind=kind,
        payload=payload,
        prev_core_hash=prev_core_hash,
    )


def derive_session_key(secret: str, salt: str = "aeth3r-hlc-v0.4") -> bytes:
    """Deriva una session_key de 32 bytes vía BLAKE3."""
    return blake3.blake3((salt + ":" + secret).encode()).digest()


def event_to_db_row(ev: Event, ev_hash: bytes, line_h: bytes,
                    mac: Optional[bytes] = None,
                    sig: Optional[bytes] = None,
                    past_gap_mark: bool = False) -> Dict[str, Any]:
    """Serializa un Event para almacenamiento en PostgreSQL.

    Spec Æth3R HLC v0.4 §A2: incluye MAC HMAC-SHA256 (32B) y opcionalmente
    Ed25519 sig (64B). past_gap_mark del §A3 si el evento llegó tarde.
    """
    return {
        'producer_id': ev.producer_id_hex(),
        'seq': ev.seq,
        'hlc_timestamp': ev.hlc.timestamp,
        'hlc_counter': ev.hlc.counter,
        'event_id': ev.event_id_hex(),
        'kind': ev.kind,
        'payload': ev.payload,
        'prev_core_hash': ev.prev_core_hash.hex(),
        'event_hash': ev_hash.hex(),
        'line_hash': line_h.hex(),
        'mac': mac.hex() if mac else None,
        'sig': sig.hex() if sig else None,
        'past_gap_mark': past_gap_mark,
    }


def event_from_db_row(row: Dict[str, Any]) -> Tuple[Event, bytes, bytes]:
    """Deserializa una row de PostgreSQL → (Event, event_hash, line_hash)."""
    ev = Event(
        producer_id=bytes.fromhex(row['producer_id']),
        seq=int(row['seq']),
        hlc=HLC(timestamp=int(row['hlc_timestamp']), counter=int(row['hlc_counter'])),
        event_id=bytes.fromhex(row['event_id']),
        kind=row['kind'],
        payload=bytes(row['payload']) if not isinstance(row['payload'], bytes) else row['payload'],
        prev_core_hash=bytes.fromhex(row['prev_core_hash']),
    )
    return ev, bytes.fromhex(row['event_hash']), bytes.fromhex(row['line_hash'])


# ──────────────────────────────────────────────────────────────────
# SINGLETONS GLOBALES — un nodo HLC por proceso ÆTHER
# ──────────────────────────────────────────────────────────────────

_global_node_hlc: Optional[NodeHLC] = None
_global_validator: Optional[HLCValidator] = None
_global_producer_id: Optional[bytes] = None


def get_node_hlc() -> NodeHLC:
    global _global_node_hlc
    if _global_node_hlc is None:
        _global_node_hlc = NodeHLC()
    return _global_node_hlc


def get_validator() -> HLCValidator:
    global _global_validator
    if _global_validator is None:
        secret = os.environ.get("AETHER_HLC_SECRET", "aeth3r-default-development-key")
        session_key = derive_session_key(secret)
        _global_validator = HLCValidator(node_hlc=get_node_hlc(), session_key=session_key)
    return _global_validator


def get_local_producer_id() -> bytes:
    """
    producer_id estable por proceso. Persistido en PostgreSQL la primera vez.
    Por defecto deriva uno determinista del hostname + un secreto.
    """
    global _global_producer_id
    if _global_producer_id is not None:
        return _global_producer_id

    seed = os.environ.get("AETHER_PRODUCER_SEED")
    if seed:
        _global_producer_id = blake3.blake3(seed.encode()).digest()
    else:
        import socket
        hostname = socket.gethostname()
        secret = os.environ.get("AETHER_HLC_SECRET", "aeth3r-default-development-key")
        _global_producer_id = blake3.blake3(f"{hostname}:{secret}".encode()).digest()

    return _global_producer_id


def set_local_producer_id(producer_id: bytes):
    """Permite que la persistencia inyecte un producer_id cargado de DB."""
    global _global_producer_id
    if len(producer_id) != 32:
        raise ValueError("producer_id debe ser 32 bytes")
    _global_producer_id = producer_id
