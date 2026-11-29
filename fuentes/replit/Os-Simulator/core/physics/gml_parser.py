"""
GMLParser — Geometric Music Language (experimental)
====================================================

Convierte eventos del sistema en formas geométricas serializables.
NO es un estándar publicado. Es una representación experimental que mapea:

- evento atómico       → point        (1 coordenada)
- evento direccional   → line         (2 coordenadas)
- evento estado/región → polygon      (N coordenadas)
- referencia a memoria → sphere_ref   (id + radio)

Y un componente rítmico:
- to_periodic_mask(tick, period, density) → bitmask cíclica

Salida siempre JSON-serializable. Determinístico para mismo input.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field, asdict
from typing import Any, Dict, List, Optional


GMLKind = str  # "point" | "line" | "polygon" | "sphere_ref"


@dataclass
class GMLObject:
    kind: GMLKind
    coords: List[List[float]]  # lista de [x, y, z]
    attrs: Dict[str, Any] = field(default_factory=dict)
    periodic_mask: Optional[List[int]] = None  # bitmask cíclica opcional

    def to_dict(self) -> Dict[str, Any]:
        d = asdict(self)
        if d.get("periodic_mask") is None:
            d.pop("periodic_mask", None)
        return d


class GMLParser:
    """
    Reglas de mapping declarativas. Cada evento debe ser un dict con al menos:
      - 'type': str (categoría)
      - resto de campos opcionales
    """

    # Mapping tipo evento → kind GML
    TYPE_RULES: Dict[str, GMLKind] = {
        # eventos atómicos / pulsos
        "tick": "point",
        "heartbeat": "point",
        "bing": "point",
        # eventos direccionales / transiciones
        "transition": "line",
        "edge": "line",
        "trajectory": "line",
        # eventos de estado / regiones
        "state": "polygon",
        "phase": "polygon",
        "region": "polygon",
        # referencias a memoria/cristales
        "memory_ref": "sphere_ref",
        "crystal": "sphere_ref",
        "akashic": "sphere_ref",
    }

    def __init__(self, default_kind: GMLKind = "point"):
        self.default_kind = default_kind

    def parse_event(self, event: Dict[str, Any]) -> GMLObject:
        """Convierte un evento dict en GMLObject. Determinístico."""
        if not isinstance(event, dict):
            raise TypeError(f"event must be dict, got {type(event).__name__}")
        ev_type = str(event.get("type", "")).lower()
        kind = self.TYPE_RULES.get(ev_type, self.default_kind)

        coords = self._coords_for(kind, event)
        attrs = {
            "event_type": ev_type,
            "source": event.get("source", "unknown"),
        }
        # Atributos opcionales que se preservan si vienen en el evento
        for opt_key in ("intensity", "phase", "tick", "label", "ref_id"):
            if opt_key in event:
                attrs[opt_key] = event[opt_key]

        mask = None
        if "tick" in event and "period" in event:
            mask = self.to_periodic_mask(
                tick=int(event["tick"]),
                period=int(event["period"]),
                density=float(event.get("density", 0.5)),
            )

        return GMLObject(kind=kind, coords=coords, attrs=attrs, periodic_mask=mask)

    def _coords_for(self, kind: GMLKind, event: Dict[str, Any]) -> List[List[float]]:
        """Genera coordenadas determinísticas según el tipo geométrico."""
        # Si el evento ya provee coords explícitas, usarlas (validando shape)
        if "coords" in event:
            raw = event["coords"]
            if isinstance(raw, list) and all(isinstance(p, (list, tuple)) for p in raw):
                return [[float(x) for x in p[:3]] + [0.0] * max(0, 3 - len(p)) for p in raw]

        # Generación determinística desde campos numéricos del evento
        intensity = float(event.get("intensity", 1.0))
        phase = float(event.get("phase", 0.0))
        tick = float(event.get("tick", 0))

        if kind == "point":
            x = math.cos(phase) * intensity
            y = math.sin(phase) * intensity
            z = (tick % 360) / 360.0
            return [[x, y, z]]

        if kind == "line":
            x0 = math.cos(phase) * intensity
            y0 = math.sin(phase) * intensity
            x1 = math.cos(phase + math.pi / 4) * intensity * 1.5
            y1 = math.sin(phase + math.pi / 4) * intensity * 1.5
            return [[x0, y0, 0.0], [x1, y1, 0.0]]

        if kind == "polygon":
            sides = max(3, int(event.get("sides", 5)))
            return [
                [
                    math.cos(phase + 2 * math.pi * i / sides) * intensity,
                    math.sin(phase + 2 * math.pi * i / sides) * intensity,
                    0.0,
                ]
                for i in range(sides)
            ]

        if kind == "sphere_ref":
            radius = max(0.1, float(event.get("radius", intensity)))
            cx = float(event.get("cx", math.cos(phase)))
            cy = float(event.get("cy", math.sin(phase)))
            cz = float(event.get("cz", 0.0))
            return [[cx, cy, cz], [radius, 0.0, 0.0]]  # centro + [radio,0,0] como segundo punto

        # Fallback
        return [[0.0, 0.0, 0.0]]

    @staticmethod
    def to_periodic_mask(tick: int, period: int, density: float = 0.5) -> List[int]:
        """
        Bitmask cíclica determinística de longitud `period`. Encendidos uniformemente
        distribuidos según `density` (0..1) y desfasados por `tick`.
        """
        if period <= 0:
            raise ValueError("period must be > 0")
        density = max(0.0, min(1.0, density))
        on_count = max(0, min(period, int(round(period * density))))
        if on_count == 0:
            return [0] * period
        if on_count == period:
            return [1] * period
        # Distribución uniforme: marcamos cada step ≈ period/on_count, desfasada por tick
        step = period / on_count
        mask = [0] * period
        offset = tick % period
        for i in range(on_count):
            idx = int((i * step + offset)) % period
            mask[idx] = 1
        return mask
