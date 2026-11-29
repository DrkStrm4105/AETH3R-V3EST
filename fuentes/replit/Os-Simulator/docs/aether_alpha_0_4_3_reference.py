"""
Æth3R HLC v0.4.3 — Implementación de referencia con WAL + Replay Estricto (~217 líneas).

⚠ DOCUMENTO PEDAGÓGICO. NO ES EL RUNTIME DE PRODUCCIÓN.

Esta versión es la evolución conceptual de `aether_alpha_reference.py` (v0.4):
añade persistencia en archivo binario append-only y replay estricto al arrancar
con verificación de continuidad causal (INV-2). Sirve para entender cómo se
salta de "in-memory" a "estado durable" sin cargar todavía con MAC, checkpoints
ni Postgres.

Qué AÑADE frente al alpha v0.4:
  - WAL binario (`ether.log.bin`) con records [length BE32 || canonical_bytes]
  - Parser inverso `event_from_canonical` con check `TRAILING_BYTES`
  - `_apply_replayed_event` que enforce REPLAY_FIRST_SEQ_NOT_ONE,
    REPLAY_FIRST_PREV_NOT_ZERO, REPLAY_SEQ_BROKEN, REPLAY_HASHCHAIN_BROKEN
  - Estado local (L, C, seq, last_core_hash) reconstruido desde el log

Qué SIGUE FALTANDO frente al runtime real (aeth3r_core/hlc.py + persistence.py):
  - § A2 MAC HMAC-SHA256 obligatorio
  - § A2 Ed25519 sig opcional
  - § A3 past_gap = accept-with-mark (aquí: rechaza)
  - § A4 INV-3 detección de event_id reusado con payload distinto
  - § A4 prev_hash check en saltos de seq (aquí: sólo seq+1)
  - § A4 genesis check en `accept_event` en vivo (aquí: sólo en replay)
  - § 2  FlashLog line_hash chain
  - § 2  Checkpoints atómicos con merkle_root
  - Encoding CBOR canónico RFC 8949 (aquí: struct.pack ad-hoc)
  - Hash BLAKE3 (aquí: blake2s)
  - Persistencia transaccional Postgres (aquí: archivo plano sin fsync)
  - Thread safety (aquí: append sin lock)
  - Replay con MAC verification (aquí: confianza ciega en el log)
  - Verificación completa de la cadena (aquí: `break` silencioso al primer error)

Riesgos específicos de esta versión que el runtime real no tiene:
  1. Sin fsync → crash del kernel pierde los últimos eventos
  2. Replay corrupto silencioso (break + WARNING) en lugar de error duro
  3. Log abre/cierra por cada evento → lento bajo carga
  4. Si alguien edita ether.log.bin con un evento bien formateado, se acepta
     en replay (no hay MAC que valide autenticidad)

El runtime real vive en:
    aeth3r_core/hlc.py             — HLC, Event, NodeHLC, HLCValidator (CBOR + BLAKE3 + MAC)
    aeth3r_core/fractal_wallet.py  — record_hlc_event con MAC obligatorio + checkpoints
    server/persistence.py          — PostgreSQL: tablas + backfill + advisory lock
    app.py                         — endpoints /api/wallet/{chain,transactions,checkpoint}
"""
import time
import struct
import hashlib
import uuid
import os
from dataclasses import dataclass
from typing import List, Dict, Tuple

# ====================== CORE ======================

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
    def __init__(self, producer_id: bytes, log_path: str = "ether.log.bin"):
        assert len(producer_id) == 32
        self.producer_id = producer_id
        self.log_path = log_path

        self.L = 0
        self.C = 0
        self.seq = 0
        self.last_core_hash = b"\x00" * 32
        self.log: List[Event] = []
        self.peer_last: Dict[bytes, Tuple[int, bytes]] = {}

        self._load_log()  # Replay completo y estricto

    def wall_ms(self) -> int:
        return int(time.time() * 1000)

    # ====================== PARSER ======================
    @staticmethod
    def event_from_canonical(data: bytes) -> Event:
        pos = 0
        producer_id = data[pos:pos+32]; pos += 32
        seq = struct.unpack(">Q", data[pos:pos+8])[0]; pos += 8
        timestamp = struct.unpack(">Q", data[pos:pos+8])[0]; pos += 8
        counter = struct.unpack(">H", data[pos:pos+2])[0]; pos += 2
        event_id = data[pos:pos+16]; pos += 16

        kind_len = struct.unpack(">I", data[pos:pos+4])[0]; pos += 4
        kind = data[pos:pos+kind_len].decode("utf-8"); pos += kind_len

        payload_len = struct.unpack(">I", data[pos:pos+4])[0]; pos += 4
        payload = data[pos:pos+payload_len]; pos += payload_len

        prev_core_hash = data[pos:pos+32]; pos += 32

        if pos != len(data):
            raise ValueError("TRAILING_BYTES")

        return Event(producer_id, seq, HLC(timestamp, counter), event_id, kind, payload, prev_core_hash)

    # ====================== REPLAY ESTRICTO ======================
    def _apply_replayed_event(self, ev: Event):
        ev_hash = ev.event_hash()

        if ev.producer_id in self.peer_last:
            last_seq, last_hash = self.peer_last[ev.producer_id]
            if ev.seq != last_seq + 1:
                raise ValueError(f"REPLAY_SEQ_BROKEN (seq={ev.seq}, expected={last_seq+1})")
            if ev.prev_core_hash != last_hash:
                raise ValueError("REPLAY_HASHCHAIN_BROKEN")
        else:
            if ev.seq != 1:
                raise ValueError("REPLAY_FIRST_SEQ_NOT_ONE")
            if ev.prev_core_hash != b"\x00" * 32:
                raise ValueError("REPLAY_FIRST_PREV_NOT_ZERO")

        self.peer_last[ev.producer_id] = (ev.seq, ev_hash)
        self.log.append(ev)

        # Actualizar estado local si es propio
        if ev.producer_id == self.producer_id:
            self.seq = ev.seq
            self.last_core_hash = ev_hash
            self.L = max(self.L, ev.hlc.timestamp)
            self.C = max(self.C, ev.hlc.counter)

    def _load_log(self):
        if not os.path.exists(self.log_path):
            return
        with open(self.log_path, "rb") as f:
            data = f.read()

        pos = 0
        while pos + 4 <= len(data):
            length = struct.unpack(">I", data[pos:pos+4])[0]
            pos += 4
            if pos + length > len(data):
                break

            record_data = data[pos:pos + length]
            pos += length

            try:
                ev = self.event_from_canonical(record_data)
                self._apply_replayed_event(ev)
            except Exception as e:
                print(f"WARNING: Replay truncado en offset {pos} -> {e}")
                break

    # ====================== GENERACIÓN ======================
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

        status = self.accept_event(ev)
        if status not in ("OK", "DUPLICATE_OK"):
            raise ValueError(f"Evento propio inválido: {status}")

        self.last_core_hash = ev.event_hash()
        self._append_to_log(ev)
        self.log.append(ev)
        return ev

    def _append_to_log(self, ev: Event):
        canonical = ev.canonical_bytes()
        with open(self.log_path, "ab") as f:
            f.write(struct.pack(">I", len(canonical)))
            f.write(canonical)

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
                return "DUPLICATE_OK" if ev_hash == last_hash else "FORK_EQUIVOCATION"
            if ev.seq == last_seq + 1 and ev.prev_core_hash != last_hash:
                return "PREV_HASH_MISMATCH"

        self.peer_last[key] = (ev.seq, ev_hash)
        return "OK"


# ====================== ALPHA ======================
def run_alpha():
    """Demo conceptual: 20 ticks con persistencia. Re-ejecutar continúa la cadena."""
    node = AetherNode(producer_id=hashlib.sha256(b"nodeA").digest())

    print("Æth3R Alpha v0.4.3 - Persistencia + Replay Estricto\n")

    for i in range(20):
        ev = node.generate_event("tick", f"evento_{i}".encode())
        print(f"[{i:02d}] seq={ev.seq:3d} | HLC={ev.hlc.timestamp % 100000}.{ev.hlc.counter:02d} | hash={ev.event_hash()[:8].hex()}")

        time.sleep(0.2)

    print(f"\nAlpha finalizada. Log contiene {len(node.log)} eventos.")
    print(f"Archivo: {node.log_path} ({os.path.getsize(node.log_path)} bytes)")

if __name__ == "__main__":
    run_alpha()
