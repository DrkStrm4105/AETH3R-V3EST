"""
Glosario bilingüe del laboratorio Æth3RÍA.

Existe para trazabilidad terminológica (terminological traceability), no como
ornamento. Cada par castellano/inglés tiene una justificación de uso.

Castellano primero; términos técnicos en inglés entre paréntesis.
"""

from __future__ import annotations

from typing import Dict, Tuple

# (castellano, inglés, justificación)
_ENTRADAS: list[Tuple[str, str, str]] = [
    # Axiomas
    ("régimen",              "regime",            "F.1: rango de validez declarado de una afirmación"),
    ("ablación",             "ablation",          "F.2: eliminación de la metáfora para probar su necesidad"),
    ("conservación",         "conservation",      "F.3: no colapsar posibilidades antes de que los datos lo exijan"),
    ("fundación",            "foundation",        "F.4: crear memoria en lugar de improvisar cuando no hay memoria previa"),
    # Sellado
    ("sello",                "seal",              "instrumento de trazabilidad epistémica de una hipótesis"),
    ("lápiz tenue",          "light pencil",      "nivel exploratorio; sin corrida; no citable externamente"),
    ("tinta provisional",    "provisional ink",   "≥1 corrida con seed; falsador no agotado; citable con caveat"),
    ("tinta firme",          "firm ink",          "corrida + falsador preregistrado no disparado; citable"),
    ("demotado",             "demoted",           "falsado y archivado en el cementerio con su falsador"),
    ("seed",                 "seed",              "semilla de la corrida reproducible que habilitó la promoción"),
    ("falsador",             "falsifier",         "condición preregistrada que, si se dispara, demota la hipótesis"),
    # Protocolos
    ("colapso",              "collapse",          "reducción de posibilidades a una sola respuesta"),
    ("colapso prematuro",    "premature collapse","antipatrón: cerrar posibilidades antes de que los datos lo exijan"),
    ("colapso disciplinado", "disciplined collapse","cierre correcto: una posibilidad sobrevive al criterio Π"),
    ("firma",                "signature",         "vector de observaciones que identifica un elemento del atlas"),
    ("firma básica",         "basic signature",   "observaciones con resolución reducida (pocas cámaras)"),
    ("firma enriquecida",    "enriched signature","observaciones con resolución aumentada (más cámaras)"),
    ("invariante",           "invariant",         "resultado que no cambia al enriquecer la firma"),
    ("proyección",           "projection",        "resultado que cambia al enriquecer; dependía de la resolución"),
    ("sharpiza",             "sharpens",          "la inversión revela estructura algebraica alternativa más rica"),
    ("cementerio",           "cemetery",          "archivo de hipótesis falsadas con su falsador; protocolo Σ"),
    ("localización",         "localization",      "acotación de una afirmación a su régimen válido con cotas; protocolo Λ"),
    ("cambio de objeto",     "object change",     "apertura de proyecto sucesor cuando la pregunta central cambia; protocolo Ξ"),
    # Atlas
    ("clase",                "class",             "conjunto de puntos con la misma firma bajo el operador"),
    ("atlas",                "atlas",             "partición del espacio en clases de equivalencia"),
    ("cámara",               "camera",            "transformación lineal usada para generar la firma"),
    ("cizalla",              "shear",             "operador elemental: identidad con coeficiente fuera de la diagonal"),
    ("antípoda",             "antipode",          "-y mod p; único punto a distancia máxima de y en F_p^N"),
    ("par antipodal",        "antipodal pair",    "clase de exactamente 2 elementos: {y, -y mod p}, y ≠ 0"),
    ("singleton",            "singleton",         "clase de exactamente 1 elemento; el origen es el único singleton"),
    # Meta-protocolos
    ("auditoría",            "audit",             "Ω-META: evaluación retroactiva de sellos, protocolos o informes"),
    ("compresión",           "compression",       "Ω-META-5: reducción del corpus; declarar qué se conservó/perdió/desapareció"),
    ("generatividad",        "generativity",      "Ω-META-3: capacidad de un protocolo de sugerir protocolos derivados"),
    ("recuperabilidad",      "recoverability",    "Ω-META-4: ¿se recorrería el mismo camino con los datos disponibles?"),
    ("detour",               "detour",            "paso inesperado; cartografía epistémica necesaria, no ineficiencia"),
    # Métricas
    ("vector de métricas",   "metrics vector",    "18 indicadores [0,1] que caracterizan la calidad de un protocolo"),
    ("robustez",             "robustness",        "R1: el resultado sobrevive a sustratos o bases distintas"),
    ("reproducibilidad",     "reproducibility",   "R5: la corrida produce el mismo resultado bajo la misma seed"),
    ("falsabilidad",         "falsifiability",    "F: la hipótesis tiene al menos un falsador preregistrado"),
    ("transferibilidad",     "transferability",   "T1: el protocolo aplica fuera de su dominio original"),
    # BR0
    ("autocontención",       "self-containment",  "protocolo §5 BR0: crear los 5 archivos mínimos sin memoria previa"),
    ("hand-off",             "hand-off",          "acta de cierre de sesión que permite continuidad sin depender del asistente"),
    ("informe vivo",         "live report",       "estado actualizable del corpus; no es informe final"),
    ("hipótesis zombi",      "zombie hypothesis", "antipatrón A.2: hipótesis falsada sin entrada en el cementerio"),
]

GLOSARIO: Dict[str, Dict[str, str]] = {
    castellano: {"ingles": ingles, "justificacion": justificacion}
    for castellano, ingles, justificacion in _ENTRADAS
}

GLOSARIO_INVERSO: Dict[str, str] = {
    ingles: castellano
    for castellano, ingles, _ in _ENTRADAS
}


def buscar(termino: str) -> Dict[str, str]:
    """Busca un término en el glosario (castellano o inglés).

    Args:
        termino: Término a buscar (insensible a mayúsculas).

    Returns:
        Diccionario con la entrada del glosario, o vacío si no se encuentra.

    Ejemplos:
        >>> r = buscar("sello")
        >>> "ingles" in r
        True
        >>> buscar("seal")["castellano"]
        'sello'
        >>> buscar("termino_inexistente")
        {}
    """
    t = termino.lower().strip()
    if t in GLOSARIO:
        return {**GLOSARIO[t], "castellano": t}
    if t in GLOSARIO_INVERSO:
        c = GLOSARIO_INVERSO[t]
        return {**GLOSARIO[c], "castellano": c}
    return {}


def listar_axiomas() -> Dict[str, str]:
    """Retorna las entradas del glosario correspondientes a los axiomas F.1–F.4.

    Ejemplos:
        >>> ax = listar_axiomas()
        >>> "régimen" in ax
        True
        >>> len(ax)
        4
    """
    claves = {"régimen", "ablación", "conservación", "fundación"}
    return {c: GLOSARIO[c]["justificacion"] for c in claves if c in GLOSARIO}
