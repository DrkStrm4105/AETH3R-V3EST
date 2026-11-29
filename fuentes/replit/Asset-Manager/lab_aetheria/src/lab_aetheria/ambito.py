"""
Módulo de ámbito (scope) — declaración formal del alcance de un sello.

Castellano primero; términos técnicos en inglés entre paréntesis.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import List, Optional


@dataclass
class Ambito:
    """Declaración de ámbito (scope) de un sello (seal).

    Un ámbito completo es requisito para promover un sello a tinta firme.

    Ejemplos:
        >>> a = Ambito(operadores=["M_off"], bases=[11, 13], dimension=3)
        >>> a.es_completo()
        True
        >>> a2 = Ambito(operadores=[], bases=[], dimension=None)
        >>> a2.es_completo()
        False
    """

    operadores: List[str] = field(default_factory=list)
    bases: List[int] = field(default_factory=list)
    dimension: Optional[int] = None
    resolucion: Optional[str] = None
    observador: Optional[str] = None
    protocolo_descubrimiento: Optional[str] = None
    fuera_de_ambito: List[str] = field(default_factory=list)

    def es_completo(self) -> bool:
        """Verifica si el ámbito tiene los campos mínimos declarados.

        Mínimo requerido: operadores no vacíos, bases no vacías, dimensión declarada.

        Returns:
            True si el ámbito es suficiente para promover a tinta firme.

        Ejemplos:
            >>> Ambito(operadores=["M"], bases=[7], dimension=2).es_completo()
            True
            >>> Ambito(operadores=["M"], bases=[], dimension=2).es_completo()
            False
        """
        return (
            len(self.operadores) > 0
            and len(self.bases) > 0
            and self.dimension is not None
        )

    def __str__(self) -> str:
        return (
            f"Operadores (operators): {self.operadores}, "
            f"Bases: {self.bases}, "
            f"N={self.dimension}, "
            f"Resolución (resolution): {self.resolucion}, "
            f"Observador (observer): {self.observador}"
        )

    def to_dict(self) -> dict:
        """Serializa el ámbito a un diccionario."""
        return {
            "operadores": self.operadores,
            "bases": self.bases,
            "dimension": self.dimension,
            "resolucion": self.resolucion,
            "observador": self.observador,
            "protocolo_descubrimiento": self.protocolo_descubrimiento,
            "fuera_de_ambito": self.fuera_de_ambito,
        }

    @classmethod
    def from_dict(cls, d: dict) -> "Ambito":
        """Crea un ámbito desde un diccionario."""
        return cls(
            operadores=d.get("operadores", []),
            bases=d.get("bases", []),
            dimension=d.get("dimension"),
            resolucion=d.get("resolucion"),
            observador=d.get("observador"),
            protocolo_descubrimiento=d.get("protocolo_descubrimiento"),
            fuera_de_ambito=d.get("fuera_de_ambito", []),
        )
