"""
Æth3R HLC v0.4-alpha — Implementación de referencia mínima (~140 líneas).

⚠ ESTO ES UN DOCUMENTO PEDAGÓGICO, NO EL RUNTIME DE PRODUCCIÓN.

El runtime real, conforme a la spec formal Æth3R HLC v0.4 (reglas A0-A4 + §2
Checkpoints), vive en:

    aeth3r_core/hlc.py             — HLC, Event, NodeHLC, HLCValidator
                                     (CBOR canónico RFC 8949, BLAKE3, MAC HMAC-SHA256,
                                     Ed25519 opcional, alarmas exactas, accept-with-mark)
    aeth3r_core/fractal_wallet.py  — record_hlc_event con MAC obligatorio + persistencia
    server/persistence.py          — PostgreSQL: wallet_state / wallet_transactions
                                     / wallet_checkpoints, backfill MAC, advisory lock
    app.py                         — endpoints /api/wallet/{chain,transactions,checkpoint}

Diferencias frente a este alpha:
  - § A2 MAC HMAC-SHA256 obligatorio (aquí: ausente)
  - § A2 Ed25519 sig opcional (aquí: ausente)
  - § A3 past_gap = accept-with-mark (aquí: rechaza)
  - § A4 INV-3 detección de event_id reusado con payload distinto (aquí: ausente)
  - § A4 prev_hash check en saltos de seq (aquí: sólo en seq+1)
  - § A4 genesis check prev_core_hash == ZERO_HASH (aquí: ausente)
  - § 2  FlashLog line_hash chain (aquí: ausente)
  - § 2  Checkpoints atómicos con merkle_root (aquí: ausente)
  - Persistencia PostgreSQL (aquí: in-memory list)
  - Thread safety (aquí: recursión en counter overflow)

Este archivo se conserva como referencia conceptual del esqueleto mínimo de la idea.
Para entender el runtime real, leer en orden: hlc.py → fractal_wallet.py → persistence.py.
"""
import time
import struct
import hashlib
import uuid
from dataclasses import dataclass
from typing import Dict


@dataclass
class HLC:
    timestamp: int
    counter: int


@dataclass
class Event:
    producer_id: bytes
    seq: int
    hlc: HLC
    event_id: bytes
    kind: str
    payload: bytes
    prev_core_hash: bytes

    def canonical_bytes(self) -> bytes:
        b = bytearray()
        b.extend(self.producer_id)
        b.extend(struct.pack(">Q", self.seq))
        b.extend(struct.pack(">Q", self.hlc.timestamp))
        b.extend(struct.pack(">H", self.hlc.counter))
        b.extend(self.event_id)

        kind_bytes = self.kind.encode("utf-8")
        b.extend(struct.pack(">I", len(kind_bytes)))
        b.extend(kind_bytes)

        b.extend(struct.pack(">I", len(self.payload)))
        b.extend(self.payload)
        b.extend(self.prev_core_hash)
        return bytes(b)

    def event_hash(self) -> bytes:
        return hashlib.blake2s(self.canonical_bytes(), digest_size=32).digest()


class AetherNode:
    def __init__(self, producer_id: bytes):
        assert len(producer_id) == 32
        self.producer_id = producer_id
        self.L = 0
        self.C = 0
        self.seq = 0
        self.last_core_hash = b"\x00" * 32
        self.log: list[Event] = []
        self.peer_last: Dict[bytes, tuple[int, bytes]] = {}

    def wall_ms(self) -> int:
        return int(time.time() * 1000)

    def generate_event(self, kind: str, payload: bytes) -> Event:
        now = self.wall_ms()

        if now > self.L:
            self.L = now
            self.C = 0
        else:
            self.C += 1
            if self.C >= 65536:
                while self.wall_ms() <= self.L:
                    time.sleep(0.001)
                return self.generate_event(kind, payload)

        self.seq += 1

        ev = Event(
            producer_id=self.producer_id,
            seq=self.seq,
            hlc=HLC(self.L, self.C),
            event_id=uuid.uuid4().bytes,
            kind=kind,
            payload=payload,
            prev_core_hash=self.last_core_hash,
        )

        self.last_core_hash = ev.event_hash()
        self.log.append(ev)
        return ev

    def accept_event(self, ev: Event) -> str:
        now = self.wall_ms()

        if ev.hlc.timestamp > now + 1_800_000:
            return "FUTURE_POISON"

        if ev.hlc.timestamp < now - 300_000:
            return "PAST_GAP"

        key = ev.producer_id
        ev_hash = ev.event_hash()

        if key in self.peer_last:
            last_seq, last_hash = self.peer_last[key]

            if ev.seq < last_seq:
                return "SEQ_VIOLATION"

            if ev.seq == last_seq:
                if ev_hash == last_hash:
                    return "DUPLICATE_OK"
                return "FORK_EQUIVOCATION"

            if ev.seq == last_seq + 1 and ev.prev_core_hash != last_hash:
                return "PREV_HASH_MISMATCH"

        self.peer_last[key] = (ev.seq, ev_hash)
        return "OK"


def run_alpha():
    """Demo conceptual: 30 ticks consecutivos en un solo nodo."""
    node = AetherNode(producer_id=hashlib.sha256(b"nodeA").digest())

    print("Æth3R Alpha v0.4 - Respirando...\n")

    for i in range(30):
        ev = node.generate_event("tick", b"")
        status = node.accept_event(ev)

        print(
            f"[{i:02d}] seq={ev.seq} | "
            f"HLC={ev.hlc.timestamp}.{ev.hlc.counter} | "
            f"status={status} | "
            f"hash={ev.event_hash()[:8].hex()}"
        )

        time.sleep(0.3)

    print("\nAlpha finalizada. Log contiene", len(node.log), "eventos.")


if __name__ == "__main__":
    run_alpha()
