"""
Axiomas operativos del laboratorio Æth3RÍA.

No son declaraciones decorativas: son condiciones de régimen.
Todo componente del laboratorio opera bajo estos cuatro axiomas
o declara explícitamente cuál suspende y por qué.

Castellano primero; términos técnicos en inglés entre paréntesis.
"""

from __future__ import annotations

from typing import Dict


# ─────────────────────────────────────────────────────────────────
# F.1–F.4 — Cuatro axiomas operativos
# ─────────────────────────────────────────────────────────────────

F1: str = (
    "Régimen (regime): todo resultado va acompañado de su rango de validez declarado. "
    "Una afirmación sin régimen declarado no es universalmente válida: es localmente válida "
    "en un régimen desconocido — que es peor."
)

F2: str = (
    "Ablación (ablation): toda metáfora que no sobrevive a su ablación "
    "debe retirarse o reetiquetarse como didáctica. "
    "Una metáfora que solo funciona como ornamento aporta ruido, no estructura."
)

F3: str = (
    "Conservación (conservation): conservar posibilidades hasta que los datos "
    "fuercen su colapso. El colapso prematuro no es eficiencia: "
    "es pérdida de información disfrazada de decisión."
)

F4: str = (
    "Fundación (foundation): sin memoria previa, el laboratorio no improvisa memoria; "
    "la funda. El vacío no es punto de partida neutral: es estado de fundación con "
    "dirección definida. Ejecutar Protocolo de Autocontención (fundacion.py)."
)

AXIOMAS: Dict[str, str] = {"F1": F1, "F2": F2, "F3": F3, "F4": F4}


# ─────────────────────────────────────────────────────────────────
# Regla #0 — condición de régimen global
# ─────────────────────────────────────────────────────────────────

REGLA_0: str = (
    "Toda afirmación del laboratorio que pueda interpretarse como garantía operativa "
    "(de seguridad, salud, finanzas, integridad, autenticación, eficacia clínica, "
    "validez legal, o cualquier dominio donde el error tenga consecuencias para un tercero) "
    "debe ir acompañada de la cifra empírica que la justifica. "
    "Si no hay cifra empírica, la afirmación queda sellada como exploratoria (lápiz tenue) "
    "y no se promueve fuera del lab."
)

REGLA_0_LAB_AETHERIA: str = (
    "NOT A PRODUCTION SYSTEM. "
    "lab_aetheria es un laboratorio de investigación epistemológica. "
    "Sus clasificaciones A/B/C/D son heurísticas exploratorias (lápiz tenue): "
    "umbrales sin base empírica validada sobre corpus real. "
    "Sus sellos son instrumentos de disciplina metodológica interna, "
    "no certificaciones externas de verdad. "
    "No emite garantías de seguridad, salud, finanzas ni validez legal."
)


# ─────────────────────────────────────────────────────────────────
# Utilidades
# ─────────────────────────────────────────────────────────────────

def verificar_axiomas() -> Dict[str, bool]:
    """Verifica que los cuatro axiomas están correctamente definidos.

    Returns:
        Diccionario {axioma: bool} confirmando presencia y contenido mínimo.

    Ejemplos:
        >>> r = verificar_axiomas()
        >>> all(r.values())
        True
        >>> set(r.keys()) == {"F1", "F2", "F3", "F4"}
        True
    """
    return {
        "F1": bool(F1) and "régimen" in F1.lower(),
        "F2": bool(F2) and "ablación" in F2.lower(),
        "F3": bool(F3) and "conservar" in F3.lower(),
        "F4": bool(F4) and "funda" in F4.lower(),
    }


def axioma(clave: str) -> str:
    """Retorna el texto de un axioma por clave.

    Args:
        clave: "F1", "F2", "F3" o "F4".

    Returns:
        Texto del axioma.

    Raises:
        KeyError: Si la clave no existe.

    Ejemplos:
        >>> "conservar" in axioma("F3").lower()
        True
        >>> "ablación" in axioma("F2").lower()
        True
    """
    return AXIOMAS[clave]
