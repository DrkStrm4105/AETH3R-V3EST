"""
NodePacket — unidad de circulación entre capas del meta-kernel.

Antes (replit.md aspiracional): "all data circulates as a NodePacket".
Realidad: no existía como tipo concreto. Esta es la implementación mínima
que vuelve real esa promesa para los flujos de B (FIT-GML→HLC, MPQC→Hermes).

Diseño:
  - Inmutable conceptualmente (frozen dataclass) para que los suscriptores
    puedan compartirlo sin riesgo de mutación cruzada.
  - Auto-asigna timestamp_iso UTC. El packet_id es determinístico por
    CONTENIDO LÓGICO (BLAKE2b 16-byte sobre layer + source_module +
    payload + correlation_id). Dos packets con mismo contenido y distinto
    timestamp comparten el mismo packet_id (idempotencia entre procesos).
    Para diferenciar instancias en el tiempo, usar timestamp_iso por separado.
  - to_dict() es JSON-safe.
  - Layers usan los nombres del modelo ontológico L0..L7.
"""

from __future__ import annotations

import hashlib
import json
import time
from dataclasses import dataclass, field, asdict
from datetime import datetime, timezone
from typing import Any, Dict, Literal, Optional


Layer = Literal[
    "L0_ASSETS",
    "L1_STYLE",
    "L2_PAGES",
    "L3_COMPONENTS",
    "L4_STATE",
    "L5_API",
    "L6_BACKEND",
    "L7_METAKERNEL",
]


def _stable_payload_hash(payload: Any) -> str:
    raw = json.dumps(payload, sort_keys=True, separators=(",", ":"), default=str).encode("utf-8")
    return hashlib.blake2b(raw, digest_size=16).hexdigest()


def _now_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%fZ")


@dataclass(frozen=True)
class NodePacket:
    """
    Unidad de transporte entre capas. NO es un tipo de mensaje del Event Bus
    (eso es Event); es un wrapper de datos que viaja DENTRO del campo `data`
    del Event para que múltiples suscriptores puedan validar y enrutar
    coherentemente.
    """

    layer: Layer
    payload: Dict[str, Any]
    source_module: str
    packet_id: str = field(default="")
    timestamp_iso: str = field(default_factory=_now_iso)
    correlation_id: Optional[str] = None  # opcional: agrupa packets relacionados

    def __post_init__(self):
        # frozen → object.__setattr__ para inicializar packet_id si vino vacío
        if not self.packet_id:
            # IMPORTANTE: timestamp_iso NO entra en el hash → packet_id es
            # determinista por CONTENIDO. Dos packets idénticos en distintos
            # momentos comparten el mismo packet_id (idempotencia).
            digest = _stable_payload_hash({
                "layer": self.layer,
                "src": self.source_module,
                "payload": self.payload,
                "corr": self.correlation_id,
            })
            object.__setattr__(self, "packet_id", digest)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "packet_id": self.packet_id,
            "layer": self.layer,
            "source_module": self.source_module,
            "timestamp_iso": self.timestamp_iso,
            "correlation_id": self.correlation_id,
            "payload": self.payload,
        }

    @classmethod
    def from_dict(cls, d: Dict[str, Any]) -> "NodePacket":
        return cls(
            layer=d["layer"],
            payload=d.get("payload", {}),
            source_module=d.get("source_module", "unknown"),
            packet_id=d.get("packet_id", ""),
            timestamp_iso=d.get("timestamp_iso", _now_iso()),
            correlation_id=d.get("correlation_id"),
        )

    # ──────────────────────────────────────────────────────────────────
    # Proyección al Álgebra Radical Hipercompleja A_∅ (Camino 2a, P2).
    #
    # Mapeo "triadic flow" del NodePacket al Radikal canónico:
    #     a = índice de la capa ontológica (0..7) — eje vertical OBSERVABLE
    #     b = polaridad +1 del payload          — flujo positivo (e₁²=+1)
    #     c = polaridad −1 del payload          — flujo negativo (e₂²=−1)
    #     d = polaridad  0 del payload          — carga LATENTE (e₃²=0)
    #
    # CONTRATO DE EXTRACCIÓN — POR SLOT, no por payload completo:
    #
    #   Cada slot (b, c, d) se resuelve INDEPENDIENTEMENTE así:
    #
    #   (1) Precedencia: clave canónica (`polarity_pos`/`polarity_neg`/
    #       `polarity_lat`) gana sobre alias (`+1`/`-1`/`0`). Si AMBAS
    #       están presentes con valores distintos, la canónica es la
    #       fuente de verdad (silenciosa por diseño).
    #
    #   (2) Tolerancia: si el valor explícito de UN slot no es coercible
    #       a float, SOLO ese slot cae a derived. Los demás slots
    #       conservan su valor explícito. NUNCA se descartan datos
    #       explícitos válidos por culpa de un slot vecino inválido.
    #
    #   (3) Derivación determinista (para los slots ausentes o caídos):
    #       lectura del `packet_id` (BLAKE2b 16 bytes), pares de bytes
    #       mapeados a floats:
    #             b ∈ [-1, 1]  ←  bytes 0-1
    #             c ∈ [-1, 1]  ←  bytes 2-3
    #             d ∈ [-1, 1]  ←  bytes 4-5
    #       Es una proyección algorítmica fija (no inventa semántica
    #       más allá de la huella criptográfica del packet). Robusta a
    #       packet_id corto o malformado: se rellena con ceros.
    #
    # ACOPLAMIENTO: `radikal_algebra` se importa DENTRO de los métodos
    # (lazy). El grafo de imports de NodePacket a tiempo de import
    # NO depende de A_∅; sí depende en runtime, exclusivamente cuando
    # se invocan to_radikal / radical_signature / is_singular. Si el
    # módulo del álgebra desaparece, NodePacket sigue importándose y
    # construyéndose; solo falla quien invoque los tres métodos.
    # Una regresión AST en tests/test_node_packet_radikal.py vigila
    # que esto no se filtre (cubre top-level, class-body e importlib).
    #
    # USOS PREVISTOS:
    #   - radical_signature() devuelve (Q, L) como huella geométrica
    #     complementaria al packet_id criptográfico.
    #   - is_singular() detecta packets que caen en el cono singular
    #     {a²+c² = b²} de A_∅: candidatos naturales a "Pesadilla/Olvido"
    #     en el Inverted Veil L7.
    # ──────────────────────────────────────────────────────────────────

    @staticmethod
    def _layer_to_index(layer: str) -> int:
        idx = {
            "L0_ASSETS": 0, "L1_STYLE": 1, "L2_PAGES": 2, "L3_COMPONENTS": 3,
            "L4_STATE": 4, "L5_API": 5, "L6_BACKEND": 6, "L7_METAKERNEL": 7,
        }
        return idx.get(layer, 0)

    def _extract_triadic(self) -> tuple:
        """
        Devuelve (b, c, d, source) según el CONTRATO POR-SLOT documentado
        en el bloque de comentarios de arriba.

        source ∈ {"explicit", "derived", "mixed"}:
          - "explicit": los 3 slots vinieron del payload válidos
          - "derived":  los 3 slots vinieron del hash (payload sin claves)
          - "mixed":    al menos uno explícito y al menos uno derivado
        """
        p = self.payload or {}

        def _slot(canonical_key: str, alias_key: str):
            """Resuelve un slot. Devuelve (valor_float|None, es_explícito_bool)."""
            v = p.get(canonical_key)
            if v is None:
                v = p.get(alias_key)
            if v is None:
                return (None, False)
            try:
                return (float(v), True)
            except (TypeError, ValueError):
                # Explícito pero no coercible → tratar como ausente,
                # SOLO este slot cae a derived (no contamina a los vecinos).
                return (None, False)

        b_val, b_exp = _slot("polarity_pos", "+1")
        c_val, c_exp = _slot("polarity_neg", "-1")
        d_val, d_exp = _slot("polarity_lat", "0")

        # Si falta algún slot, leer el hash una sola vez para rellenarlos.
        if (b_val is None) or (c_val is None) or (d_val is None):
            try:
                h = bytes.fromhex(self.packet_id)
            except (ValueError, TypeError):
                h = b"\x00" * 16
            if len(h) < 6:
                h = h + b"\x00" * (6 - len(h))

            def _to_signed_unit(b0: int, b1: int) -> float:
                return (((b0 << 8) | b1) / 65535.0) * 2.0 - 1.0

            if b_val is None:
                b_val = _to_signed_unit(h[0], h[1])
            if c_val is None:
                c_val = _to_signed_unit(h[2], h[3])
            if d_val is None:
                d_val = _to_signed_unit(h[4], h[5])

        explicits = int(b_exp) + int(c_exp) + int(d_exp)
        if explicits == 3:
            source = "explicit"
        elif explicits == 0:
            source = "derived"
        else:
            source = "mixed"
        return (b_val, c_val, d_val, source)

    def to_radikal(self):
        """
        Proyecta el packet a un elemento de A_∅ usando la proyección P2
        (triadic flow). Lazy import de `aeth3r_core.radikal_algebra` para
        preservar el desacoplamiento del kernel.
        """
        from aeth3r_core.radikal_algebra import Radikal  # lazy import
        a = float(self._layer_to_index(self.layer))
        b, c, d, _ = self._extract_triadic()
        return Radikal(a=a, b=b, c=c, d=d)

    def radical_signature(self) -> tuple:
        """
        Devuelve (Q, L) — huella geométrica del packet en A_∅:
            Q = a² − b² + c²    (forma cuadrática del Radikal asociado)
            L = |d|             (carga latente / nilpotente)

        Complementaria al `packet_id`: dos packets pueden coincidir en
        cualquiera de las dos firmas y diferir en la otra.
        """
        R = self.to_radikal()
        return (R.quadratic_form(), abs(R.d))

    def is_singular(self, tol: float = 1e-9) -> bool:
        """
        True sii el Radikal asociado cae en el cono singular de A_∅:
            {X : a² + c² = b²}
        Estos packets son los que NO admiten inverso bilateral en el
        álgebra y son los candidatos estructurales a estados "Pesadilla"
        / "Olvido" del Inverted Veil L7.
        """
        return not self.to_radikal().is_invertible(tol=tol)
