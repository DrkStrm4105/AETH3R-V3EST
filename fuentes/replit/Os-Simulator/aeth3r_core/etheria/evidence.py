"""
Etheria — evidencia y clima (modulo hoja del paquete etheria).

Define la CALIDAD DE EVIDENCIA constitucional y su lectura ("clima"). Es la cara
declarativa de Etheria: una heuristica para comunicar cuanta confianza merece una
afirmacion segun cuatro ejes (reproducibilidad, trazabilidad, verificacion externa,
claridad logica).

ANTI-GOODHART (frontera dura con el UnifiedTick):
    `calcular_calidad_evidencia` devuelve un ESCALAR. Ese escalar es DECLARATIVO y
    vive SOLO en la capa constitucional Etheria, para comunicar confianza humana.
    NO es —ni sustituye, ni se promociona a— el `health_metric` del UnifiedTick,
    que es un VECTOR de 7 componentes y donde el escalar unico esta PROHIBIDO
    (C2.2.3). No mezclar los dos ejes: colapsar el health del tick a un escalar
    seria deriva Goodhart; el escalar de Etheria no toca el tick.

CLIMA SIN EMOJIS:
    El clima usa labels ASCII (no emojis) por preferencia estetica del proyecto
    (terminal verde sobre negro). La semantica es identica a la version con iconos.

Modulo HOJA: solo stdlib.
"""

from __future__ import annotations

from typing import Dict

# Pesos del escalar declarativo de calidad de evidencia (suman 1.0).
PESOS_CALIDAD: Dict[str, float] = {
    "reproducibilidad": 0.35,
    "trazabilidad": 0.25,
    "verificacion_externa": 0.25,
    "claridad_logica": 0.15,
}

# Umbrales y labels de clima (ASCII, sin emojis — preferencia del proyecto).
UMBRAL_SOL: float = 0.85
UMBRAL_PARCIAL: float = 0.60
CLIMA_SOL: str = "SOL_ACEPTADO"
CLIMA_PARCIAL: str = "PARCIAL"
CLIMA_TORMENTA: str = "TORMENTA_REVISAR"


def calcular_calidad_evidencia(
    reproducibilidad: float = 0.0,
    trazabilidad: float = 0.0,
    verificacion_externa: float = 0.0,
    claridad_logica: float = 0.0,
) -> float:
    """Escalar DECLARATIVO de calidad de evidencia (0.0-1.0), redondeado a 4 dec.

    Suma ponderada de cuatro ejes. NO es el health_metric del tick (ver docstring
    del modulo, anti-Goodhart). Es una lente de comunicacion, no un arbitro de valor.
    """
    return round(
        reproducibilidad * PESOS_CALIDAD["reproducibilidad"]
        + trazabilidad * PESOS_CALIDAD["trazabilidad"]
        + verificacion_externa * PESOS_CALIDAD["verificacion_externa"]
        + claridad_logica * PESOS_CALIDAD["claridad_logica"],
        4,
    )


def clima(quality: float) -> str:
    """Traduce un escalar de calidad a un clima ASCII (axioma CLIMA_NUNCA_MIENTE).

    >= UMBRAL_SOL      -> SOL_ACEPTADO
    >= UMBRAL_PARCIAL  -> PARCIAL
    resto              -> TORMENTA_REVISAR  (incertidumbre honesta, no se oculta)
    """
    if quality >= UMBRAL_SOL:
        return CLIMA_SOL
    if quality >= UMBRAL_PARCIAL:
        return CLIMA_PARCIAL
    return CLIMA_TORMENTA


def aplicar_publicidad(score_evidencia: float, visibility_boost: float) -> Dict[str, object]:
    """Axioma PUBLICIDAD_MODIFICA_SOLO_VISIBILIDAD.

    La publicidad NUNCA altera el score de evidencia; solo aumenta la visibilidad.
    Devuelve el score intacto + el boost por separado, y declara que no hubo
    modificacion del score (`score_modificado=False`). Si alguna vez esta funcion
    cambiara el score, romperia el axioma 5 y el test lo revelaria.
    """
    return {
        "score_evidencia": score_evidencia,  # invariante: la publicidad no lo toca
        "visibility_boost": visibility_boost,
        "score_modificado": False,
    }
