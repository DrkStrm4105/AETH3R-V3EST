"""
Módulo de sellado (sealing) — sistema epistémico de trazabilidad de hipótesis.

REGLA #0:
    Los sellos son instrumentos de disciplina metodológica interna del laboratorio.
    No son certificaciones externas ni garantías de verdad. Una hipótesis en tinta
    firme es: correctamente instrumentada + reproducible (seed declarada) + con
    falsador preregistrado no disparado. No es: verdadera, segura, ni universal.

Niveles de sellado (BR0 §6) — criterio basado en seed, no en conteo de verificaciones:
    lápiz tenue       — exploratorio; sin corrida reproducible.
    tinta provisional — ≥1 corrida con seed declarada; falsador no agotado.
                        Revisable bajo Λ (localización de régimen).
    tinta firme       — corrida con seed + falsador preregistrado no disparado.
                        Revisable bajo Ξ (cambio de objeto).
    demotado          — falsado; archivado en el cementerio con su falsador.

Castellano primero; términos técnicos en inglés entre paréntesis.
"""

from __future__ import annotations

import datetime
import warnings
from dataclasses import dataclass, field
from enum import Enum
from pathlib import Path
from typing import List, Optional

from lab_aetheria.ambito import Ambito

_ARCHIVOS_LAB = Path(__file__).parent.parent.parent / "archivos_lab"


class NivelSellado(Enum):
    """Niveles del sistema de sellado (sealing levels).

    Ejemplos:
        >>> NivelSellado.LAPIZ_TENUE.value
        'lápiz tenue'
        >>> NivelSellado.TINTA_FIRME.value
        'tinta firme'
    """

    LAPIZ_TENUE = "lápiz tenue"
    TINTA_PROVISIONAL = "tinta provisional"
    TINTA_FIRME = "tinta firme"
    DEMOTADO = "demotado al cementerio"


@dataclass
class Sello:
    """Un sello (seal) representa el estado epistémico de una hipótesis (hypothesis).

    Args:
        id: Identificador único del sello.
        enunciado: La hipótesis o resultado sellado.
        nivel: Nivel actual de sellado (por defecto lápiz tenue).
        seed: Semilla de la corrida reproducible. Requisito para tinta provisional.
        tiene_falsador_preregistrado: Si existe ≥1 falsador declarado antes de la corrida.
        falsador_disparado: Si algún falsador preregistrado se activó (→ democión).
        falsador_descripcion: Texto del falsador preregistrado.
        ambito: Ámbito (scope) declarado — informativo, no condiciona la promoción.
        verificaciones: Registro de verificaciones aplicadas (traza, no criterio).
        fecha_creacion: Fecha de creación del sello.
        historial: Registro de cambios de nivel.
        persist: Si True, persiste el sello en disco al cambiar de nivel.
        archivos_lab: Directorio de persistencia (para aislar tests con tmp_path).

    Ejemplos:
        >>> s = Sello(id="S-001", enunciado="Hipótesis x", persist=False)
        >>> s.nivel == NivelSellado.LAPIZ_TENUE
        True
        >>> s.seed is None
        True
    """

    id: str
    enunciado: str
    nivel: NivelSellado = NivelSellado.LAPIZ_TENUE
    seed: Optional[str] = None
    tiene_falsador_preregistrado: bool = False
    falsador_disparado: bool = False
    falsador_descripcion: Optional[str] = None
    ambito: Ambito = field(default_factory=Ambito)
    verificaciones: List[str] = field(default_factory=list)
    fecha_creacion: str = field(
        default_factory=lambda: datetime.datetime.now().isoformat(timespec="seconds")
    )
    historial: List[str] = field(default_factory=list)
    persist: bool = True
    archivos_lab: Optional[Path] = None

    @property
    def revisable_bajo(self) -> Optional[str]:
        """Protocolo bajo el cual el sello es revisable.

        - tinta provisional → "Λ" (localización de régimen)
        - tinta firme       → "Ξ" (cambio de objeto)
        - otros niveles     → None

        Ejemplos:
            >>> s = Sello("S", "H", persist=False)
            >>> s.revisable_bajo is None
            True
            >>> s.nivel = NivelSellado.TINTA_PROVISIONAL
            >>> s.revisable_bajo
            'Λ'
            >>> s.nivel = NivelSellado.TINTA_FIRME
            >>> s.revisable_bajo
            'Ξ'
        """
        if self.nivel == NivelSellado.TINTA_PROVISIONAL:
            return "Λ"
        if self.nivel == NivelSellado.TINTA_FIRME:
            return "Ξ"
        return None

    def promover(self) -> bool:
        """Intenta promover el sello al siguiente nivel (BR0 §6).

        Condiciones:
            - lápiz tenue → tinta provisional: seed declarada (corrida reproducible).
            - tinta provisional → tinta firme: seed declarada + falsador preregistrado
              y NO disparado. (La seed es invariante: un sello firme siempre la conserva,
              en consistencia con ``auditoria.auditar_sello``.)

        Returns:
            True si la promoción tuvo éxito, False en caso contrario.

        Ejemplos:
            >>> s = Sello("S-1", "H", persist=False)
            >>> s.promover()
            False
            >>> s.seed = "rng-seed-42"
            >>> s.promover()
            True
            >>> s.nivel == NivelSellado.TINTA_PROVISIONAL
            True
            >>> s.promover()
            False
            >>> s.tiene_falsador_preregistrado = True
            >>> s.promover()
            True
            >>> s.nivel == NivelSellado.TINTA_FIRME
            True
        """
        if self.nivel == NivelSellado.LAPIZ_TENUE:
            if self.seed is not None:
                self._cambiar_nivel(NivelSellado.TINTA_PROVISIONAL)
                return True
            return False

        if self.nivel == NivelSellado.TINTA_PROVISIONAL:
            if (
                self.seed is not None
                and self.tiene_falsador_preregistrado
                and not self.falsador_disparado
            ):
                self._cambiar_nivel(NivelSellado.TINTA_FIRME)
                return True
            return False

        return False

    def demotar(self, razon: str) -> None:
        """Demota el sello al cementerio: marca el falsador como disparado.

        Args:
            razon: Descripción de la falsación (falsification) que motiva la democión.
        """
        self.falsador_disparado = True
        self.verificaciones.append(f"DEMOTADO: {razon}")
        self._cambiar_nivel(NivelSellado.DEMOTADO)

    def _cambiar_nivel(self, nuevo: NivelSellado) -> None:
        ts = datetime.datetime.now().isoformat(timespec="seconds")
        entrada = f"[{ts}] {self.nivel.value} → {nuevo.value}"
        self.historial.append(entrada)
        self.nivel = nuevo
        if self.persist:
            self._persistir()

    def _dir(self) -> Path:
        return self.archivos_lab if self.archivos_lab is not None else _ARCHIVOS_LAB

    def _persistir(self) -> None:
        """Persiste el sello en <archivos_lab>/mural_sellos.md."""
        try:
            base = self._dir()
            base.mkdir(parents=True, exist_ok=True)
            mural = base / "mural_sellos.md"
            bloque = self._formato_md()
            contenido = mural.read_text(encoding="utf-8") if mural.exists() else ""
            marcador = f"<!-- sello:{self.id} -->"
            if marcador in contenido:
                inicio = contenido.index(marcador)
                fin = contenido.find("\n<!-- sello:", inicio + 1)
                if fin == -1:
                    contenido = contenido[:inicio] + bloque
                else:
                    contenido = contenido[:inicio] + bloque + "\n" + contenido[fin:]
            else:
                contenido = contenido + bloque
            mural.write_text(contenido, encoding="utf-8")
        except OSError as exc:
            warnings.warn(
                f"No se pudo persistir el sello {self.id} en el mural "
                f"(traza BR0 incompleta): {exc}",
                RuntimeWarning,
                stacklevel=2,
            )

    def _formato_md(self) -> str:
        ts = datetime.datetime.now().isoformat(timespec="seconds")
        marcador = f"<!-- sello:{self.id} -->"
        verifs = "\n".join(f"  - {v}" for v in self.verificaciones) or "  - (ninguna)"
        hist = "\n".join(f"  - {h}" for h in self.historial) or "  - (sin cambios)"
        rev = self.revisable_bajo or "—"
        return (
            f"{marcador}\n"
            f"## {self.id} | {self.nivel.value}\n\n"
            f"**Enunciado:** {self.enunciado}\n\n"
            f"**Ámbito:** {self.ambito}\n\n"
            f"**Seed:** {self.seed or '—'}\n\n"
            f"**Falsador preregistrado:** "
            f"{self.falsador_descripcion or ('Sí' if self.tiene_falsador_preregistrado else '—')}\n\n"
            f"**Falsador disparado:** {'Sí' if self.falsador_disparado else 'No'}\n\n"
            f"**Revisable bajo:** {rev}\n\n"
            f"**Verificaciones:**\n{verifs}\n\n"
            f"**Historial:**\n{hist}\n\n"
            f"**Última actualización:** {ts}\n\n"
            f"---\n\n"
        )


def persistir_sello_inicial(sello: Sello) -> None:
    """Persiste un sello en el mural sin cambiar su nivel."""
    sello._persistir()
