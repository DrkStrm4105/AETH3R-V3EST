"""
Módulo de plantillas (templates) — generador y validador de encabezados declarados.

Un encabezado declarado es el contrato epistémico del experimento: declara qué se
busca, qué lo falsificaría, en qué ámbito (scope) opera, y bajo qué Regla #0.

Castellano primero; términos técnicos en inglés entre paréntesis.
"""

from __future__ import annotations

import re
from pathlib import Path
from typing import List, Optional, Tuple

from lab_aetheria.ambito import Ambito


def generar_encabezado(
    test_id: str,
    pregunta: str,
    hipotesis: List[str],
    falsadores: List[str],
    ambito: Ambito,
    riesgos: List[str],
    regla_0: Optional[str] = None,
) -> str:
    """Genera el bloque docstring obligatorio de un encabezado declarado.

    Args:
        test_id: Identificador único del experimento (e.g. "Γ-7β").
        pregunta: La pregunta de investigación.
        hipotesis: Lista de hipótesis activas.
        falsadores: Condiciones que falsificarían cada hipótesis.
        ambito: Ámbito declarado (scope).
        riesgos: Posibles errores silenciosos (silent errors) a vigilar.
        regla_0: Declaración de Regla #0 aplicable a este experimento.

    Returns:
        String con el encabezado en formato docstring.

    Ejemplos:
        >>> from lab_aetheria.ambito import Ambito
        >>> a = Ambito(operadores=["M"], bases=[11], dimension=3)
        >>> h = generar_encabezado("T-01", "¿Cuántas clases?", ["H: p^3+1/2"], ["n≠fórmula"], a, [])
        >>> "TEST_ID" in h
        True
        >>> "REGLA #0" in h
        True
    """
    hipotesis_str = "\n".join(f"   H{i + 1}: {h}" for i, h in enumerate(hipotesis))
    falsadores_str = "\n".join(f"   F{i + 1}: {f}" for i, f in enumerate(falsadores))
    riesgos_str = "\n".join(f"   R{i + 1}: {r}" for i, r in enumerate(riesgos))
    fuera_str = "\n".join(f"   - {f}" for f in ambito.fuera_de_ambito) or "   — (nada declarado)"
    regla = regla_0 or (
        "Resultados exploratorios; sin cifra empírica externa, no se promueven fuera del lab."
    )

    return f'''"""
TEST_ID: {test_id}

REGLA #0:
   {regla}

PREGUNTA:
   {pregunta}

HIPÓTESIS (hypotheses):
{hipotesis_str}

FALSADORES (falsifiers):
{falsadores_str}

ÁMBITO (scope):
   Operadores (operators): {ambito.operadores}
   Bases (fields): {ambito.bases}
   Dimensión (dimension): {ambito.dimension}
   Resolución (resolution): {ambito.resolucion or "— no declarada"}
   Observador (observer): {ambito.observador or "— no declarado"}
   Protocolo descubrimiento: {ambito.protocolo_descubrimiento or "— no declarado"}
   Fuera de ámbito (out of scope):
{fuera_str}

RIESGOS (risks / silent errors):
{riesgos_str if riesgos_str else "   — (ninguno declarado)"}
"""
'''


_CAMPOS_REQUERIDOS = [
    "TEST_ID",
    "REGLA #0",
    "PREGUNTA",
    "HIPÓTESIS",
    "FALSADORES",
    "ÁMBITO",
]


def validar_encabezado(script_path: str) -> Tuple[bool, List[str]]:
    """Verifica que un script Python tenga un encabezado completo.

    Args:
        script_path: Ruta al script Python a validar.

    Returns:
        Tupla (es_válido, lista_de_faltantes).

    Ejemplos:
        >>> validar_encabezado("/ruta/que/no/existe.py")
        (False, ['Archivo no encontrado: /ruta/que/no/existe.py'])
    """
    ruta = Path(script_path)
    if not ruta.exists():
        return False, [f"Archivo no encontrado: {script_path}"]

    contenido = ruta.read_text(encoding="utf-8")
    faltantes = [
        campo
        for campo in _CAMPOS_REQUERIDOS
        if not re.search(re.escape(campo), contenido)
    ]
    return len(faltantes) == 0, faltantes
