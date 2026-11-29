"""
FractalTape — Cinta Fractal Experimental (FIT-GML)
====================================================

Estructura recursiva donde cada celda puede contener una sub-cinta completa.
Mantiene compatibilidad con el log lineal: cada append() también escribe
en linear_log para no romper consumidores existentes.

NO sustituye memoria lineal. NO tiene claims cuánticos. Es estructura clásica
con hash de Merkle determinístico.

Concepto matemático:
- Una FractalCell es una raíz que contiene un payload + N hijas (cada hija = otra cinta).
- merkle_hash(cell) = SHA256(payload_bytes || sorted(child_hashes) || timestamp_iso)
- flatten() devuelve los payloads en orden DFS preorder (raíz antes que hijos).

Reversibilidad: la cinta es serializable a JSON puro y reconstruible.
"""

from __future__ import annotations

import hashlib
import json
import threading
import time
import uuid
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional


def _stable_json(obj: Any) -> bytes:
    """Serialización JSON canónica (claves ordenadas, sin espacios) para hashing estable."""
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")


@dataclass
class FractalCell:
    """Una celda fractal: payload + hijos recursivos."""

    cell_id: str
    payload: Any
    timestamp_iso: str
    children: List["FractalCell"] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "cell_id": self.cell_id,
            "payload": self.payload,
            "timestamp_iso": self.timestamp_iso,
            "children": [c.to_dict() for c in self.children],
        }

    @classmethod
    def from_dict(cls, d: Dict[str, Any]) -> "FractalCell":
        return cls(
            cell_id=d["cell_id"],
            payload=d["payload"],
            timestamp_iso=d["timestamp_iso"],
            children=[cls.from_dict(c) for c in d.get("children", [])],
        )

    def merkle_hash(self) -> str:
        """
        SHA-256 determinístico del subárbol incluyendo timestamp e ORDEN de hijos.
        Sensible al orden por diseño (append-only): reordenar hijos cambia el hash.
        Incluye timestamp_iso → mismo árbol en otro proceso/momento NO reproduce
        el hash; el hash representa una historia, no contenido. Para hash
        cross-process estable usá content_hash().
        """
        # Orden preservado: hashear cada hijo en su posición tal cual fue agregado.
        child_hashes = [c.merkle_hash() for c in self.children]
        h = hashlib.sha256()
        h.update(_stable_json(self.payload))
        h.update(b"|")
        h.update(_stable_json(child_hashes))
        h.update(b"|")
        h.update(self.timestamp_iso.encode("utf-8"))
        return h.hexdigest()

    def content_hash(self) -> str:
        """
        Hash estable cross-process: SHA-256 sobre (payload || content_hashes hijos
        en orden), SIN timestamp. Dos cintas con el mismo árbol de payloads
        producen el mismo content_hash, independiente de cuándo se construyeron.
        """
        child_hashes = [c.content_hash() for c in self.children]
        h = hashlib.sha256()
        h.update(_stable_json(self.payload))
        h.update(b"|")
        h.update(_stable_json(child_hashes))
        return h.hexdigest()

    def flatten(self) -> List[Any]:
        """DFS preorder: raíz, luego cada hijo recursivamente."""
        result = [self.payload]
        for c in self.children:
            result.extend(c.flatten())
        return result

    def find(self, cell_id: str) -> Optional["FractalCell"]:
        if self.cell_id == cell_id:
            return self
        for c in self.children:
            r = c.find(cell_id)
            if r is not None:
                return r
        return None

    def depth(self) -> int:
        if not self.children:
            return 1
        return 1 + max(c.depth() for c in self.children)

    def total_cells(self) -> int:
        return 1 + sum(c.total_cells() for c in self.children)


class FractalTape:
    """
    Cinta fractal con raíz lógica (cell_id='root') y log lineal paralelo.

    - append(data): agrega celda como hija directa de la raíz
    - nest(parent_id, child_data): agrega celda anidada bajo un padre específico
    - flatten(): devuelve todos los payloads en orden DFS preorder
    - merkle_hash(): hash del árbol completo
    - linear_log: lista paralela append-only de (cell_id, payload, timestamp_iso)
    """

    def __init__(self, root_payload: Any = None):
        self._lock = threading.RLock()
        ts = self._now_iso()
        self.root = FractalCell(
            cell_id="root",
            payload=root_payload if root_payload is not None else {"kind": "tape_root"},
            timestamp_iso=ts,
            children=[],
        )
        # Compatibilidad: log lineal paralelo append-only
        self.linear_log: List[Dict[str, Any]] = [
            {"cell_id": "root", "payload": self.root.payload, "timestamp_iso": ts}
        ]

    @staticmethod
    def _now_iso() -> str:
        # ISO-8601 con microsegundos para orden estable
        t = time.time()
        s = time.strftime("%Y-%m-%dT%H:%M:%S", time.gmtime(t))
        us = int((t - int(t)) * 1_000_000)
        return f"{s}.{us:06d}Z"

    @staticmethod
    def _new_id() -> str:
        return uuid.uuid4().hex[:16]

    def append(self, payload: Any) -> str:
        """Agrega celda como hija directa de la raíz."""
        with self._lock:
            cid = self._new_id()
            ts = self._now_iso()
            cell = FractalCell(cell_id=cid, payload=payload, timestamp_iso=ts, children=[])
            self.root.children.append(cell)
            self.linear_log.append({"cell_id": cid, "payload": payload, "timestamp_iso": ts})
            return cid

    def nest(self, parent_id: str, payload: Any) -> str:
        """Agrega celda anidada bajo el padre indicado. Lanza KeyError si no existe."""
        with self._lock:
            parent = self.root.find(parent_id)
            if parent is None:
                raise KeyError(f"parent cell_id not found: {parent_id}")
            cid = self._new_id()
            ts = self._now_iso()
            cell = FractalCell(cell_id=cid, payload=payload, timestamp_iso=ts, children=[])
            parent.children.append(cell)
            self.linear_log.append({"cell_id": cid, "payload": payload, "timestamp_iso": ts, "parent": parent_id})
            return cid

    def flatten(self) -> List[Any]:
        with self._lock:
            return self.root.flatten()

    def merkle_hash(self) -> str:
        with self._lock:
            return self.root.merkle_hash()

    def content_hash(self) -> str:
        with self._lock:
            return self.root.content_hash()

    def to_dict(self) -> Dict[str, Any]:
        with self._lock:
            return {
                "root": self.root.to_dict(),
                "linear_log": list(self.linear_log),
                "stats": {
                    "total_cells": self.root.total_cells(),
                    "depth": self.root.depth(),
                    "linear_log_size": len(self.linear_log),
                    "merkle_hash": self.root.merkle_hash(),
                    "content_hash": self.root.content_hash(),
                },
            }

    @classmethod
    def from_dict(cls, d: Dict[str, Any]) -> "FractalTape":
        tape = cls.__new__(cls)
        tape._lock = threading.RLock()
        tape.root = FractalCell.from_dict(d["root"])
        tape.linear_log = list(d.get("linear_log", []))
        return tape


# Singleton de instancia experimental (lazy)
_TAPE_SINGLETON: Optional[FractalTape] = None
_TAPE_LOCK = threading.Lock()


def get_fractal_tape() -> FractalTape:
    """Devuelve la cinta singleton del proceso (creación lazy)."""
    global _TAPE_SINGLETON
    if _TAPE_SINGLETON is None:
        with _TAPE_LOCK:
            if _TAPE_SINGLETON is None:
                _TAPE_SINGLETON = FractalTape(root_payload={"kind": "fit_gml_tape", "version": "0.1"})
    return _TAPE_SINGLETON


def reset_fractal_tape() -> None:
    """Solo para tests: limpia la cinta singleton."""
    global _TAPE_SINGLETON
    with _TAPE_LOCK:
        _TAPE_SINGLETON = None
