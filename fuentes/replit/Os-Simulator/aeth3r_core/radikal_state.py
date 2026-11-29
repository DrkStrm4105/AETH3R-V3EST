"""
RadikalState — wrapper de aplicación sobre A_∅
==============================================

Capa thin por encima de `aeth3r_core.radikal_algebra.Radikal` que mantiene
un historial acotado de torsión a lo largo de transiciones de estado, expone
una métrica escalar de `coherencia()` y un predicado `colapso_inminente()`.

Esta clase NO modifica el kernel algebraico (commit b1165157, congelado).
Sólo COMPONE con su API pública (`torsion_magnitude`, igualdad, repr).

Origen: idea de `RadikalState` propuesta en el documento "ANÁLISIS Y
VALIDACIÓN DEL ÁLGEBRA RADICAL HIPERCOMPLEJA A_∅" (X4 + Grok), implementada
aquí con dos divergencias intencionadas y documentadas respecto al original
(ver `docs/responses/RESPUESTA_X4_GROK_BORRADOR_BUG.md`):

  1. La torsión se calcula con `torsion_magnitude(prev, new, Z)` usando un
     tercer argumento Z NO trivial (default: `e3`, parametrizable). La
     propuesta original usaba `NULL = Radikal(0,0,0,0)` como Z, lo que
     producía siempre asociador cero y `coherencia()` constantemente igual
     a 1.0 — el mecanismo no funcionaba con su propio código.

  2. La normalización de la coherencia es parametrizable (`scale`, default
     1.0) en lugar del factor mágico `/10` del documento. Permite ajustar
     la sensibilidad sin tocar la fórmula.

Convenciones:
  - `state` siempre es un `Radikal` (frozen dataclass: nunca se muta in-place).
  - `historial_torsion` está acotado a `max_history` (default 100) por FIFO.
  - `coherencia() ∈ [0, 1]`: 1.0 cuando no hay historial o la torsión media es 0.
  - `colapso_inminente(umbral)` mira SÓLO el último valor del historial; usar
    `coherencia()` para señales agregadas.
"""
from __future__ import annotations
from dataclasses import dataclass, field
from typing import List, Optional

from aeth3r_core.radikal_algebra import Radikal


# Z canónico para el cálculo de torsión: el "vacío activo" e3.
# Nilpotente (e3·e3 = 0), anticonmuta con e1 (e1·e3 = +e3, e3·e1 = -e3),
# y aniquila e2 (e2·e3 = e3·e2 = 0). Es el canal natural para proyectar
# transiciones de estado sobre la componente latente.
_E3: Radikal = Radikal(0.0, 0.0, 0.0, 1.0)


@dataclass
class RadikalState:
    """Estado ontológico de una entidad SELF representado vía A_∅.

    Atributos:
      state: Radikal actual del SELF.
      etiqueta: nombre humano opcional (debug/observatorio).
      max_history: cap del historial FIFO de torsión.
      coherence_scale: divisor de la torsión media en `coherencia()`.
                       Mayor scale → coherencia menos sensible a la torsión.
      torsion_z: tercer argumento del asociador para medir cada transición.
                 Default e3 (justificado en el docstring del módulo).

    Estado interno:
      historial_torsion: lista de magnitudes de torsión, una por `actualizar()`.
    """
    state: Radikal = field(default_factory=Radikal)
    etiqueta: str = ""
    max_history: int = 100
    coherence_scale: float = 1.0
    torsion_z: Radikal = field(default_factory=lambda: _E3)
    historial_torsion: List[float] = field(default_factory=list)

    def __post_init__(self) -> None:
        if self.max_history <= 0:
            raise ValueError(f"max_history debe ser >0, recibido {self.max_history}")
        if self.coherence_scale <= 0:
            raise ValueError(f"coherence_scale debe ser >0, recibido {self.coherence_scale}")
        # Endurecimiento: torsion_z debe ser Radikal (no NULL implícito por
        # confusión de tipos). El default `_E3` ya lo garantiza, pero un
        # caller podría pasar None / int / list por error.
        if not isinstance(self.torsion_z, Radikal):
            raise TypeError(
                f"torsion_z debe ser Radikal, recibido {type(self.torsion_z).__name__}"
            )
        if not isinstance(self.state, Radikal):
            raise TypeError(
                f"state debe ser Radikal, recibido {type(self.state).__name__}"
            )

    def actualizar(self, nuevo_state: Radikal) -> float:
        """Reemplaza `state` por `nuevo_state` y registra la torsión de la transición.

        La torsión se mide como `torsion_magnitude(state_prev, nuevo, Z)` donde
        Z es `self.torsion_z` (default e3). Devuelve la torsión registrada para
        que el caller pueda inspeccionarla.

        **Heurística de bootstrap (decisión de dominio, NO de matemática)**: si
        el estado previo es exactamente `Radikal()` (vector cero, sin
        información), la transición se considera un "alta" y NO se registra en
        `historial_torsion`. Justificación: medir la torsión contra el cero da
        siempre asociador trivial (`(0·Y)·Z = 0 = 0·(Y·Z)` para todo Y, Z) y
        contaminaría el historial con un 0.0 que no refleja coherencia real.
        Si el caso de uso exige medir desde cero (modo estricto), inicializar
        `state` con cualquier no-cero (p.ej. `ONE`).
        """
        if not isinstance(nuevo_state, Radikal):
            raise TypeError(f"nuevo_state debe ser Radikal, recibido {type(nuevo_state).__name__}")

        prev = self.state
        # Heurística: prev == 0 (estado inicial vacío) → no medimos torsión todavía.
        prev_is_void = (prev.a == 0.0 and prev.b == 0.0 and prev.c == 0.0 and prev.d == 0.0)

        torsion: float
        if prev_is_void:
            torsion = 0.0
        else:
            torsion = prev.torsion_magnitude(nuevo_state, self.torsion_z)
            self.historial_torsion.append(torsion)
            if len(self.historial_torsion) > self.max_history:
                # FIFO drop del más antiguo; preserva las últimas N transiciones.
                del self.historial_torsion[0]

        self.state = nuevo_state
        return torsion

    def coherencia(self) -> float:
        """Métrica escalar en [0,1]: 1.0 = perfectamente coherente, 0.0 = caos.

        Fórmula: `coherencia = max(0, 1 - mean(historial)/coherence_scale)`.
        Sin historial devuelve 1.0 (no hay información en contra).
        """
        if not self.historial_torsion:
            return 1.0
        torsion_media = sum(self.historial_torsion) / len(self.historial_torsion)
        return max(0.0, min(1.0, 1.0 - torsion_media / self.coherence_scale))

    def colapso_inminente(self, umbral: float = 2.0) -> bool:
        """True si la última torsión registrada supera `umbral`.

        Mira sólo el último valor (señal local, "se acaba de tensionar"). Para
        señales agregadas usar `coherencia()`. Sin historial devuelve False.
        """
        if not self.historial_torsion:
            return False
        return self.historial_torsion[-1] > umbral

    def torsion_media(self) -> Optional[float]:
        """Promedio del historial, o None si está vacío. Útil para telemetría."""
        if not self.historial_torsion:
            return None
        return sum(self.historial_torsion) / len(self.historial_torsion)

    def reset(self) -> None:
        """Limpia el historial de torsión sin tocar `state`. Útil tras un colapso."""
        self.historial_torsion.clear()

    def __repr__(self) -> str:
        tag = f"{self.etiqueta!r} " if self.etiqueta else ""
        return (f"RadikalState({tag}state={self.state}, "
                f"|hist|={len(self.historial_torsion)}, "
                f"coherencia={self.coherencia():.3f})")
