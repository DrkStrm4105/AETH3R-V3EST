"""
Módulo de métricas (metrics) — vector de 18 campos para evaluar protocolos.

REGLA #0 — EXPLORATORIO (lápiz tenue):
    NOT A PRODUCTION SYSTEM.
    Las 18 métricas y sus umbrales de clasificación son heurísticas sin base
    empírica validada sobre corpus real. No usar como garantía operativa hasta
    corpus validado y protocolo de calibración firmado.
    Umbrales exploratorios declarados: A≥0.65, B≥0.40, C≥0.25, piso≥0.30.
    Sin base empírica. Revisables bajo Λ (localización algebraica).

Convención de escala: todas las métricas ∈ [0.0, 1.0] donde 1.0 = mejor.
El llamador es responsable de poblar los valores con esta convención.

Castellano primero; términos técnicos en inglés entre paréntesis.
"""

from __future__ import annotations

from dataclasses import dataclass
import math


@dataclass
class VectorMetricas:
    """Vector de 18 métricas para evaluar un protocolo (protocol).

    Convención: todas en [0, 1] donde 1.0 = mejor resultado posible.
    El dataclass almacena y clasifica; no computa ni infiere valores.
    Las 18 mediciones son obligatorias: una omisión o None no equivale a cero.
    Tipos inválidos producen TypeError; valores fuera de rango, ValueError.

    Grupos:
        Primarias (R1-R5)   : robustez, democión, laterales, objeto, reproducibilidad
        Secundarias (S1-S3) : eficiencia computacional, cognitiva, semántica
        Codificación (P1-P4): confianza semántica, agilidad, instrumentación, vectorización
        Adicionales (M1-M3) : solidez retroactiva, cobertura, coherencia con intuición
        Especiales          : sorpresa (ISP), transferibilidad (T1), falsabilidad (F)

    Ejemplos:
        >>> v = VectorMetricas.from_dict(dict.fromkeys(VectorMetricas.__dataclass_fields__, 0.0))
        >>> isinstance(v.clasificar(), str)
        True
        >>> v.clasificar()
        'D — coste sin beneficio'
    """

    # Primarias
    R1: float  # robustez (robustness): sobrevive a sustratos distintos
    R2: float  # poder de democión (demotion power): detecta y archiva falsaciones
    R3: float  # laterales (laterals): genera resultados colaterales útiles
    R4: float  # cambio de objeto (object change): fuerza variación de sustrato
    R5: float  # reproducibilidad (reproducibility): mismo resultado con seed declarada

    # Secundarias
    S1: float  # eficiencia computacional (computational efficiency): 1 = bajo coste
    S2: float  # eficiencia cognitiva (cognitive efficiency): 1 = bajo coste cognitivo
    S3: float  # conservación semántica (semantic preservation): estructura no colapsada

    # Codificación
    P1: float  # confianza semántica (semantic confidence): 1 = sin defectos silenciosos
    P2: float  # agilidad de pivotaje (pivot agility): 1 = bajo coste de cambio
    P3: float  # instrumentación (instrumentation): cobertura de medición declarada
    P4: float  # vectorización (vectorization): operaciones vectorizables disponibles

    # Adicionales
    M1: float  # solidez retroactiva (retrospective solidity): 1 = sin proyección retro
    M2: float  # cobertura de ámbito (scope coverage): fracción del ámbito explorada
    M3: float  # coherencia con intuición (intuition coherence): 1 = sin deriva

    # Especiales
    ISP: float  # índice de sorpresa (surprise index): información inesperada capturada
    T1: float   # transferibilidad (transferability): aplica fuera del dominio original
    F: float    # falsabilidad (falsifiability): hipótesis con falsador preregistrado

    def __setattr__(self, nombre: str, valor: float) -> None:
        # Validar también las modificaciones posteriores a la construcción.
        if nombre in self.__dataclass_fields__:
            if type(valor) not in (int, float):
                raise TypeError(f"{nombre}: se requiere un número, no {type(valor).__name__}")
            if not 0 <= valor <= 1 or not math.isfinite(valor):
                raise ValueError(f"{nombre}: se requiere un valor finito en [0,1]")
        super().__setattr__(nombre, valor)

    def _valores(self) -> list[float]:
        return [
            self.R1, self.R2, self.R3, self.R4, self.R5,
            self.S1, self.S2, self.S3,
            self.P1, self.P2, self.P3, self.P4,
            self.M1, self.M2, self.M3,
            self.ISP, self.T1, self.F,
        ]

    def media(self) -> float:
        """Media aritmética de las 18 métricas.

        Ejemplos:
            >>> datos = dict.fromkeys(VectorMetricas.__dataclass_fields__, 0.0)
            >>> round(VectorMetricas(**(datos | {"R1": 1.0})).media(), 4)
            0.0556
        """
        v = self._valores()
        return sum(v) / len(v)

    def minimo(self) -> float:
        """Valor mínimo entre las 18 métricas.

        Ejemplos:
            >>> datos = dict.fromkeys(VectorMetricas.__dataclass_fields__, 0.0)
            >>> VectorMetricas(**(datos | {"R1": 0.5})).minimo()
            0.0
        """
        return min(self._valores())

    def clasificar(self) -> str:
        """Clasifica el protocolo en A/B/C/D usando las 18 métricas.

        Criterio (media global sobre las 18 métricas):
            A — media ≥ 0.65 y mínimo ≥ 0.30 (ninguna en colapso individual)
            B — media ≥ 0.40
            C — media ≥ 0.25
            D — media < 0.25

        REGLA #0 — EXPLORATORIO (lápiz tenue):
            Umbrales 0.65 / 0.40 / 0.25 y piso 0.30 son heurísticas de primera
            iteración sin base empírica validada. Revisables bajo Λ.

        Returns:
            String con la clasificación y descripción.

        Ejemplos:
            >>> VectorMetricas(
            ...     R1=0.9, R2=0.8, R3=0.7, R4=0.8, R5=1.0,
            ...     S1=0.9, S2=0.8, S3=0.7,
            ...     P1=0.8, P2=0.7, P3=0.9, P4=0.8,
            ...     M1=0.9, M2=0.8, M3=0.7,
            ...     ISP=0.5, T1=0.8, F=1.0,
            ... ).clasificar()
            'A — mejora clara'
            >>> VectorMetricas(**dict.fromkeys(VectorMetricas.__dataclass_fields__, 0.0)).clasificar()
            'D — coste sin beneficio'
        """
        m = self.media()
        mn = self.minimo()
        if m >= 0.65 and mn >= 0.30:
            return "A — mejora clara"
        elif m >= 0.40:
            return "B — mejora parcial"
        elif m >= 0.25:
            return "C — equivalente"
        else:
            return "D — coste sin beneficio"

    def to_dict(self) -> dict[str, float]:
        """Serializa el vector a un diccionario."""
        return {
            "R1": self.R1, "R2": self.R2, "R3": self.R3,
            "R4": self.R4, "R5": self.R5,
            "S1": self.S1, "S2": self.S2, "S3": self.S3,
            "P1": self.P1, "P2": self.P2, "P3": self.P3, "P4": self.P4,
            "M1": self.M1, "M2": self.M2, "M3": self.M3,
            "ISP": self.ISP, "T1": self.T1, "F": self.F,
        }

    @classmethod
    def from_dict(cls, d: dict[str, float]) -> "VectorMetricas":
        """Exige las 18 mediciones; rechaza omisiones y claves desconocidas."""
        return cls(**d)

    def imprimir(self) -> None:
        """Imprime el vector de métricas formateado."""
        print("\nVector de métricas:")
        print(
            f"  Primarias:    R1={self.R1:.2f} R2={self.R2:.2f} "
            f"R3={self.R3:.2f} R4={self.R4:.2f} R5={self.R5:.2f}"
        )
        print(f"  Secundarias:  S1={self.S1:.2f} S2={self.S2:.2f} S3={self.S3:.2f}")
        print(
            f"  Codificación: P1={self.P1:.2f} P2={self.P2:.2f} "
            f"P3={self.P3:.2f} P4={self.P4:.2f}"
        )
        print(f"  Adicionales:  M1={self.M1:.2f} M2={self.M2:.2f} M3={self.M3:.2f}")
        print(f"  Especiales:   ISP={self.ISP:.2f} T1={self.T1:.2f} F={self.F:.2f}")
        print(f"  Media: {self.media():.3f} | Mínimo: {self.minimo():.3f}")
        print(f"  CLASIFICACIÓN: {self.clasificar()}")
