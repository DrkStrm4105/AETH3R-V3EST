"""
Módulo de meta-protocolos (meta-protocols): Ω-META 1, 2, 3, 4, 5.

Definiciones corregidas según BR0 §7:
    Ω-META-1 — Evaluación: recibe un VectorMetricas ya poblado y clasifica A/B/C/D.
               No fabrica el vector internamente con constantes hardcodeadas.
    Ω-META-2 — Inversión: compara la RIQUEZA ESTRUCTURAL (entropía de Shannon de la
               distribución de tamaños + nº de tamaños distintos) entre el resultado
               directo y el invertido. Sharpiza si la inversa es estructuralmente más rica.
    Ω-META-3 — Generatividad: ¿el protocolo sugirió protocolos derivados?
    Ω-META-4 — Recuperabilidad: ¿se recorrería el mismo camino con los datos disponibles?
    Ω-META-5 — Auditoría de compresión: al comprimir el corpus en un informe, ¿qué se
               conservó, qué desapareció, y qué se agregó (proyección retroactiva, riesgo M1)?

Castellano primero; términos técnicos en inglés entre paréntesis.
"""

from __future__ import annotations

import math
from typing import Any, Dict, List

from lab_aetheria.metricas import VectorMetricas


# ─────────────────────────────────────────────────────────────────
# Ω-META-1 — Evaluación de un protocolo (recibe el vector ya poblado)
# ─────────────────────────────────────────────────────────────────

def omega_meta_1(protocolo: str, vector: VectorMetricas) -> Dict[str, Any]:
    """Ω-META-1 — Evalúa un protocolo a partir de un vector de métricas ya poblado.

    La responsabilidad de medir y poblar el vector es del llamador (mediante
    instrumentación real o mediante ``mapear_uso_a_vector`` declarado exploratorio).
    Ω-META-1 solo clasifica; no inventa valores.

    Args:
        protocolo: Nombre o descripción del protocolo evaluado.
        vector: VectorMetricas con las 18 métricas en [0,1].

    Returns:
        Diccionario con protocolo, vector, clasificacion, media, minimo.

    Ejemplos:
        >>> v = VectorMetricas(**dict.fromkeys(VectorMetricas.__dataclass_fields__, 0.0))
        >>> r = omega_meta_1("Π", v)
        >>> r['protocolo']
        'Π'
        >>> r['vector'] is v
        True
        >>> 'clasificacion' in r
        True
    """
    return {
        "protocolo": protocolo,
        "vector": vector,
        "clasificacion": vector.clasificar(),
        "media": vector.media(),
        "minimo": vector.minimo(),
    }


def mapear_uso_a_vector(datos_uso: Dict[str, Any]) -> VectorMetricas:
    """Mapea datos de uso crudos a un VectorMetricas.

    REGLA #0 — EXPLORATORIO (lápiz tenue):
        NOT A PRODUCTION ESTIMATOR.
        Las fórmulas de normalización de abajo (e.g. n_bases/3, tiempo/60) son
        heurísticas arbitrarias de primera iteración, SIN base empírica. Sirven
        para prototipar Ω-META-1, no para producir métricas confiables. Cada
        constante es revisable bajo Λ. Toda métrica resultante queda en [0,1].
        Exigir entradas completas no valida su procedencia: P2 y P4 siguen siendo
        constantes heurísticas, no mediciones. No cambiar los umbrales hasta
        disponer de un corpus validado y un protocolo de calibración firmado.

    Args:
        datos_uso: Diccionario con todos los campos obligatorios (sin conversiones):
            - n_bases_probadas (int), n_demociones (int), n_laterales (int)
            - reproducible (bool): corrida con seed declarada
            - tiempo_segundos (float), n_verificaciones (int)
            - tiene_falsadores (bool), transferible (bool)
            - sorpresa (float 0-1), cobertura_ambito (float 0-1)

    Returns:
        VectorMetricas con valores normalizados a [0,1].

    Raises:
        ValueError: evidencia incompleta, campos desconocidos o valores inválidos.
        TypeError: tipos ambiguos (incluidos booleanos como texto y conteos decimales).

    Ejemplos:
        >>> v = mapear_uso_a_vector({
        ...     "n_bases_probadas": 3, "n_demociones": 0, "n_laterales": 0,
        ...     "reproducible": True, "tiempo_segundos": 1.0, "n_verificaciones": 2,
        ...     "tiene_falsadores": True, "transferible": False,
        ...     "sorpresa": 0.0, "cobertura_ambito": 1.0})
        >>> 0.0 <= v.minimo() <= v.media() <= 1.0
        True
        >>> v.F
        1.0
    """
    conteos = {"n_bases_probadas", "n_demociones", "n_laterales", "n_verificaciones"}
    booleanos = {"reproducible", "tiene_falsadores", "transferible"}
    numericos = {"tiempo_segundos", "sorpresa", "cobertura_ambito"}
    campos = conteos | booleanos | numericos
    if not isinstance(datos_uso, dict):
        raise TypeError("datos_uso: se requiere un diccionario")
    faltantes = campos - datos_uso.keys()
    if faltantes:
        raise ValueError(f"Evidencia incompleta; faltan: {', '.join(sorted(faltantes))}")
    if datos_uso.keys() - campos:
        raise ValueError("datos_uso: campos desconocidos")
    for campo in sorted(campos):
        valor = datos_uso[campo]
        tipos = (bool,) if campo in booleanos else (int,) if campo in conteos else (int, float)
        if type(valor) not in tipos:
            raise TypeError(f"{campo}: tipo inválido {type(valor).__name__}")
        if campo in booleanos:
            continue
        if valor < 0 or (type(valor) is float and not math.isfinite(valor)):
            raise ValueError(f"{campo}: se requiere un valor finito no negativo")
        if campo in {"sorpresa", "cobertura_ambito"} and valor > 1:
            raise ValueError(f"{campo}: se requiere un valor en [0,1]")

    nb = datos_uso["n_bases_probadas"]
    nd = datos_uso["n_demociones"]
    nl = datos_uso["n_laterales"]
    reproducible = datos_uso["reproducible"]
    t = datos_uso["tiempo_segundos"]
    nv = datos_uso["n_verificaciones"]
    falsadores = datos_uso["tiene_falsadores"]
    transferible = datos_uso["transferible"]
    sorpresa = datos_uso["sorpresa"]
    cob = datos_uso["cobertura_ambito"]

    return VectorMetricas(
        R1=_clamp(nb / 3.0),                 # heurística exploratoria
        R2=_clamp(nd / 2.0),                 # heurística exploratoria
        R3=_clamp(nl / 3.0),                 # heurística exploratoria
        R4=1.0 if transferible else 0.0,
        R5=1.0 if reproducible else 0.0,
        S1=_clamp(1.0 - t / 60.0),           # heurística exploratoria
        S2=_clamp(1.0 - nv / 10.0),          # heurística exploratoria
        S3=_clamp(nv / 5.0),                 # heurística exploratoria
        P1=1.0 if reproducible else 0.5,
        P2=0.5,
        P3=_clamp(nv / 5.0),                 # heurística exploratoria
        P4=1.0,
        M1=1.0 if reproducible else 0.5,
        M2=cob,
        M3=_clamp(1.0 - nv / 20.0),          # heurística exploratoria
        ISP=sorpresa,
        T1=1.0 if transferible else 0.2,     # ahora en [0,1] (antes rompía la escala)
        F=1.0 if falsadores else 0.0,
    )


def _clamp(x: float, lo: float = 0.0, hi: float = 1.0) -> float:
    return max(lo, min(hi, x))


# ─────────────────────────────────────────────────────────────────
# Ω-META-2 — Inversión: comparación de riqueza estructural
# ─────────────────────────────────────────────────────────────────

def _riqueza_estructural(distribucion: Dict[int, int]) -> Dict[str, float]:
    """Riqueza estructural de una distribución de tamaños de clase.

    Devuelve la entropía de Shannon (en bits) de la distribución de tamaños y el
    número de tamaños distintos. Más entropía y más tamaños distintos = estructura
    más rica (menos colapsada).

    Args:
        distribucion: {tamaño_de_clase: nº de clases con ese tamaño}.

    Returns:
        {"entropia": float, "n_tamanos": int}.

    Ejemplos:
        >>> r = _riqueza_estructural({1: 1, 2: 665})
        >>> r['n_tamanos']
        2
        >>> r['entropia'] > 0
        True
        >>> _riqueza_estructural({2: 100})['entropia']
        0.0
    """
    total = sum(distribucion.values())
    if total == 0:
        return {"entropia": 0.0, "n_tamanos": 0}
    entropia = 0.0
    for conteo in distribucion.values():
        if conteo <= 0:
            continue
        p = conteo / total
        entropia -= p * math.log2(p)
    return {"entropia": entropia, "n_tamanos": len(distribucion)}


def omega_meta_2(
    distribucion_directa: Dict[int, int],
    distribucion_inversa: Dict[int, int],
) -> Dict[str, Any]:
    """Ω-META-2 — Inversión: ¿la inversión sharpiza, equivale o degrada?

    Compara la riqueza estructural (entropía de Shannon + nº de tamaños distintos)
    de la distribución de tamaños de clase del resultado directo vs el invertido.
    No usa un escalar simple ``<``: una distribución con más tamaños distintos o
    mayor entropía revela más estructura (sharpiza).

    Criterio:
        SHARPIZA    — la inversa es estrictamente más rica (más tamaños distintos,
                      o igual nº de tamaños pero mayor entropía).
        DEGRADA     — la inversa es estrictamente más pobre.
        EQUIVALENTE — misma riqueza estructural.

    Args:
        distribucion_directa: {tamaño: nº de clases} del resultado directo.
        distribucion_inversa: {tamaño: nº de clases} del resultado invertido.

    Returns:
        Diccionario con riqueza_directa, riqueza_inversa, interpretacion, leccion.

    Ejemplos:
        >>> r = omega_meta_2({2: 100}, {1: 1, 2: 99, 3: 1})
        >>> r['interpretacion'].startswith('SHARPIZA')
        True
        >>> r2 = omega_meta_2({1: 1, 2: 99}, {1: 1, 2: 99})
        >>> r2['interpretacion'].startswith('EQUIVALENTE')
        True
    """
    rd = _riqueza_estructural(distribucion_directa)
    ri = _riqueza_estructural(distribucion_inversa)

    mas_rica = (
        ri["n_tamanos"] > rd["n_tamanos"]
        or (ri["n_tamanos"] == rd["n_tamanos"] and ri["entropia"] > rd["entropia"] + 1e-9)
    )
    mas_pobre = (
        ri["n_tamanos"] < rd["n_tamanos"]
        or (ri["n_tamanos"] == rd["n_tamanos"] and ri["entropia"] < rd["entropia"] - 1e-9)
    )

    if mas_rica:
        interpretacion = (
            "SHARPIZA — la inversión revela estructura alternativa más rica "
            "(más tamaños distintos / mayor entropía de la distribución)"
        )
        leccion = (
            "Π no es 'maximizar firma'. Es 'variar resolución'. Cada nivel revela "
            "un cociente (quotient) distinto; el invertido expone estructura que el "
            "directo había colapsado."
        )
    elif mas_pobre:
        interpretacion = "DEGRADA — la inversión colapsa estructura sin revelar cocientes nuevos"
        leccion = "La inversión pierde tamaños distintos: reduce información estructural."
    else:
        interpretacion = "EQUIVALENTE — misma riqueza estructural; el protocolo era poco especial"
        leccion = "La invariante ya estaba presente en ambas resoluciones."

    return {
        "riqueza_directa": rd,
        "riqueza_inversa": ri,
        "interpretacion": interpretacion,
        "leccion": leccion,
    }


# ─────────────────────────────────────────────────────────────────
# Ω-META-3 — Generatividad
# ─────────────────────────────────────────────────────────────────

def omega_meta_3(
    protocolo: str,
    historial_uso: List[Dict[str, Any]],
) -> Dict[str, Any]:
    """Ω-META-3 — Generatividad: ¿el protocolo genera otros protocolos?

    Args:
        protocolo: Nombre del protocolo analizado.
        historial_uso: Lista de usos, cada uno con campo opcional "nuevo_protocolo".

    Returns:
        Diccionario con es_generativo, n_derivados, derivados, veredicto.

    Ejemplos:
        >>> r = omega_meta_3("Π", [{"nuevo_protocolo": "Π-firma"}, {}])
        >>> r['es_generativo']
        True
        >>> r['n_derivados']
        1
    """
    derivados = [
        uso["nuevo_protocolo"]
        for uso in historial_uso
        if uso.get("nuevo_protocolo")
    ]
    es_generativo = len(derivados) > 0
    return {
        "protocolo": protocolo,
        "es_generativo": es_generativo,
        "n_derivados": len(derivados),
        "derivados": derivados,
        "veredicto": (
            f"GENERATIVO — produjo {len(derivados)} protocolos derivados"
            if es_generativo
            else "NO GENERATIVO — el protocolo no sugirió extensiones"
        ),
    }


# ─────────────────────────────────────────────────────────────────
# Ω-META-4 — Recuperabilidad
# ─────────────────────────────────────────────────────────────────

def omega_meta_4(trayectoria: List[Dict[str, Any]]) -> Dict[str, Any]:
    """Ω-META-4 — Recuperabilidad: ¿se replicaría el mismo camino?

    Args:
        trayectoria: Lista de pasos. Cada paso puede tener:
            - tipo: "promocion" | "democion" | "detour" | "inversion"
            - descripcion: str
            - fue_esperado: bool

    Returns:
        Diccionario con n_pasos, replicable, porcentaje_esperado, detours,
        demociones, veredicto.

    Ejemplos:
        >>> t = [{"tipo": "promocion", "fue_esperado": True}]
        >>> r = omega_meta_4(t)
        >>> r['n_pasos']
        1
    """
    n = len(trayectoria)
    if n == 0:
        return {
            "n_pasos": 0,
            "replicable": True,
            "porcentaje_esperado": 1.0,
            "detours": 0,
            "demociones": 0,
            "veredicto": "TRAYECTORIA VACÍA — nada que evaluar",
        }

    esperados = sum(1 for p in trayectoria if p.get("fue_esperado", True))
    detours = sum(1 for p in trayectoria if p.get("tipo") == "detour")
    demociones = sum(1 for p in trayectoria if p.get("tipo") == "democion")
    pct = esperados / n
    replicable = pct >= 0.7

    if replicable and detours == 0:
        veredicto = "REPLICABLE — trayectoria directa, sin sorpresas"
    elif replicable:
        veredicto = (
            f"REPLICABLE CON DETOURS — {detours} detour(s) no esperado(s), "
            "pero la dirección general se mantendría"
        )
    else:
        veredicto = (
            f"NO REPLICABLE — solo el {pct:.0%} del camino era predecible. "
            "Los detours fueron cartografía epistémica (epistemic cartography) necesaria."
        )

    return {
        "n_pasos": n,
        "replicable": replicable,
        "porcentaje_esperado": pct,
        "detours": detours,
        "demociones": demociones,
        "veredicto": veredicto,
    }


# ─────────────────────────────────────────────────────────────────
# Ω-META-5 — Auditoría de compresión (compression audit)
# ─────────────────────────────────────────────────────────────────

def omega_meta_5(
    corpus_original: List[str],
    informe: List[str],
) -> Dict[str, Any]:
    """Ω-META-5 — Audita la compresión del corpus en un informe.

    Al comprimir un corpus de hallazgos en un informe final se pierde información.
    Ω-META-5 mide qué se conservó, qué desapareció, y — crítico — qué APARECIÓ en
    el informe sin estar en el corpus (proyección retroactiva: afirmaciones
    fabricadas en la síntesis, riesgo contra M1 solidez retroactiva).

    Args:
        corpus_original: Ítems (hallazgos, sellos, lecciones) del corpus completo.
        informe: Ítems que sobrevivieron en el informe final.

    Returns:
        Diccionario con:
            - conservadas: ítems en corpus ∩ informe
            - desaparecidas: ítems en corpus \\ informe (pérdida por compresión)
            - agregadas: ítems en informe \\ corpus (proyección retroactiva, alerta)
            - ratio_conservacion: |conservadas| / |corpus|
            - ratio_compresion: |informe| / |corpus|
            - alerta_proyeccion: True si hay ítems agregados
            - veredicto: descripción

    Ejemplos:
        >>> r = omega_meta_5(["a", "b", "c"], ["a", "b"])
        >>> r['desaparecidas']
        ['c']
        >>> r['alerta_proyeccion']
        False
        >>> r2 = omega_meta_5(["a", "b"], ["a", "z"])
        >>> r2['agregadas']
        ['z']
        >>> r2['alerta_proyeccion']
        True
    """
    original = list(dict.fromkeys(corpus_original))  # preserva orden, sin duplicados
    final = list(dict.fromkeys(informe))
    set_original = set(original)
    set_final = set(final)

    conservadas = [x for x in original if x in set_final]
    desaparecidas = [x for x in original if x not in set_final]
    agregadas = [x for x in final if x not in set_original]

    n_orig = len(original)
    ratio_conservacion = len(conservadas) / n_orig if n_orig else 1.0
    ratio_compresion = len(final) / n_orig if n_orig else 1.0
    alerta = len(agregadas) > 0

    if alerta:
        veredicto = (
            f"ALERTA — el informe contiene {len(agregadas)} ítem(s) ausente(s) del "
            "corpus: posible proyección retroactiva (viola M1). Verificar su origen."
        )
    elif ratio_conservacion >= 0.8:
        veredicto = (
            f"COMPRESIÓN SANA — conserva el {ratio_conservacion:.0%} del corpus "
            "sin fabricar ítems nuevos."
        )
    else:
        veredicto = (
            f"COMPRESIÓN AGRESIVA — solo conserva el {ratio_conservacion:.0%} del "
            "corpus. Verificar que lo desaparecido era prescindible."
        )

    return {
        "conservadas": conservadas,
        "desaparecidas": desaparecidas,
        "agregadas": agregadas,
        "ratio_conservacion": ratio_conservacion,
        "ratio_compresion": ratio_compresion,
        "alerta_proyeccion": alerta,
        "veredicto": veredicto,
    }
