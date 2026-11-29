"""
Módulo de auditoría (audit) — auditoría retroactiva de sellos.

Castellano primero; términos técnicos en inglés entre paréntesis.
"""

from __future__ import annotations

from typing import Any, Dict, List

from lab_aetheria.sellado import NivelSellado, Sello


def auditar_sello(sello: Sello) -> Dict[str, Any]:
    """Audita un sello en 4 niveles epistémicos.

    1. ¿Es correcto el nivel actual según los criterios BR0 §6?
    2. ¿En qué ámbito (scope) es válido?
    3. ¿Bajo qué protocolo fue descubierto?
    4. ¿Seguiría apareciendo bajo el protocolo actual?

    Criterios de nivel (BR0 §6):
        - tinta provisional requiere seed declarada.
        - tinta firme requiere falsador preregistrado y no disparado.

    Args:
        sello: El sello a auditar.

    Returns:
        Diccionario con los 4 niveles de auditoría y un veredicto.

    Ejemplos:
        >>> s = Sello("S-1", "H", persist=False)
        >>> r = auditar_sello(s)
        >>> r['nivel_correcto']
        True
        >>> s2 = Sello("S-2", "H", nivel=NivelSellado.TINTA_PROVISIONAL, persist=False)
        >>> auditar_sello(s2)['nivel_correcto']
        False
    """
    nivel_ok = True
    razon_nivel = "consistente"

    if sello.nivel == NivelSellado.TINTA_PROVISIONAL:
        if sello.seed is None:
            nivel_ok = False
            razon_nivel = "provisional requiere seed declarada (corrida reproducible)"
    elif sello.nivel == NivelSellado.TINTA_FIRME:
        if sello.seed is None:
            nivel_ok = False
            razon_nivel = "firme requiere seed declarada"
        elif not sello.tiene_falsador_preregistrado:
            nivel_ok = False
            razon_nivel = "firme requiere falsador preregistrado"
        elif sello.falsador_disparado:
            nivel_ok = False
            razon_nivel = "firme con falsador disparado debería estar demotado"

    ambito_validez = str(sello.ambito)
    protocolo = sello.ambito.protocolo_descubrimiento or "— no declarado"

    # ¿Seguiría apareciendo? Si tiene falsador no disparado y no fue demotado.
    reapareceria = (
        sello.nivel != NivelSellado.DEMOTADO
        and sello.tiene_falsador_preregistrado
        and not sello.falsador_disparado
    )

    return {
        "sello_id": sello.id,
        "nivel_actual": sello.nivel.value,
        "nivel_correcto": nivel_ok,
        "razon_nivel": razon_nivel,
        "ambito_validez": ambito_validez,
        "protocolo_descubrimiento": protocolo,
        "reapareceria_protocolo_actual": reapareceria,
        "seed_declarada": sello.seed is not None,
        "tiene_falsador_preregistrado": sello.tiene_falsador_preregistrado,
        "falsador_disparado": sello.falsador_disparado,
        "revisable_bajo": sello.revisable_bajo,
    }


def auditoria_retroactiva_completa(sellos: List[Sello]) -> Dict[str, Any]:
    """Auditoría retroactiva de una lista de sellos.

    Genera la matriz de estados:
        - Igual (unchanged): nivel consistente y ámbito completo.
        - Cambio Ámbito (scope change): consistente pero ámbito incompleto.
        - Reformulado (reformulated): nivel inconsistente con sus criterios.
        - Demotado (demoted): sello al cementerio.

    Args:
        sellos: Lista de sellos a auditar.

    Returns:
        Diccionario con porcentajes por categoría y veredicto Ω-META-4.

    Ejemplos:
        >>> s = Sello("S-1", "H", persist=False)
        >>> r = auditoria_retroactiva_completa([s])
        >>> 'porcentajes' in r
        True
    """
    if not sellos:
        return {
            "n_total": 0,
            "matriz": {},
            "porcentajes": {},
            "veredicto_omega_meta_4": "Sin sellos que auditar.",
        }

    categorias: Dict[str, List[str]] = {
        "Igual": [],
        "Cambio Ámbito": [],
        "Reformulado": [],
        "Demotado": [],
    }

    for sello in sellos:
        resultado = auditar_sello(sello)
        if sello.nivel == NivelSellado.DEMOTADO:
            categorias["Demotado"].append(sello.id)
        elif not resultado["nivel_correcto"]:
            categorias["Reformulado"].append(sello.id)
        elif not sello.ambito.es_completo():
            categorias["Cambio Ámbito"].append(sello.id)
        else:
            categorias["Igual"].append(sello.id)

    n = len(sellos)
    porcentajes = {cat: len(ids) / n * 100 for cat, ids in categorias.items()}
    pct_igual = porcentajes["Igual"]

    if pct_igual >= 90:
        veredicto = "REPLICABLE — el 90%+ de los sellos se mantendrían igual."
    elif pct_igual >= 60:
        veredicto = (
            f"PARCIALMENTE REPLICABLE — {pct_igual:.0f}% igual; "
            "algunos sellos requieren revisión de ámbito."
        )
    else:
        veredicto = (
            f"REVISIÓN NECESARIA — solo {pct_igual:.0f}% se mantendría igual. "
            "Considerar reformulación del ámbito general."
        )

    return {
        "n_total": n,
        "matriz": categorias,
        "porcentajes": porcentajes,
        "veredicto_omega_meta_4": veredicto,
    }
