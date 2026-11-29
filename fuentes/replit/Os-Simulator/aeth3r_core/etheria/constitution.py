"""
Etheria — constitucion (modulo del paquete etheria).

QUE ES (y que NO es):
    Etheria es un CONTRATO constitucional: un conjunto de axiomas que un sistema
    DECLARA cumplir, mas un validador que comprueba esa DECLARACION. NO es un
    auditor forense. `validar_sistema()` NO verifica cumplimiento REAL: solo
    constata que el sistema DECLARA cumplir cada axioma. El sello lo dice sin
    ambiguedad: "declarativo_no_forense". Convertirlo en auditor real exigiria
    contrato explicito (directiva, Regla 8) y queda fuera de v1.0.

POSTURA CRIPTOGRAFICA (Regla #0):
    CRYPTOGRAPHICALLY_SECURE = False. No hay "hash inmutable", firma ni anclaje.
    Un identificador de version de la constitucion NO es una garantia criptografica.
    "Etheria 1.0" es un contrato declarativo, NO un sistema verificado de extremo
    a extremo: declararlo "real" o "validado 100%" estaria prohibido por la directiva.

Importa `calcular_calidad_evidencia` desde el modulo hermano `evidence` (misma
capa Etheria) para no duplicar la formula (anti-duplicacion). Sigue siendo hoja:
no importa otros modulos del kernel.
"""

from __future__ import annotations

from typing import Any, Dict, List

from aeth3r_core.etheria.evidence import calcular_calidad_evidencia

CRYPTOGRAPHICALLY_SECURE: bool = False
CONSTITUTION_VERSION: str = "1.0"
SELLO_DECLARATIVO: str = "declarativo_no_forense"

# Los 9 axiomas (Articulos 0-8). Constantes, fuente de verdad de la capa Etheria.
AXIOMAS: tuple = (
    "CLIMA_NUNCA_MIENTE",                  # Art 0  — incertidumbre honesta vs evidencia
    "TODA_AFIRMACION_PUEDE_SER_REVISADA",  # Art 1  — revisable=True por defecto
    "TODA_REPUTACION_PUEDE_DISMINUIR",     # Art 2  — score nunca es final
    "TODA_MODIFICACION_DEJA_TRAZABILIDAD", # Art 3  — hash_anterior + timestamp + firmante
    "NINGUN_ACTOR_PUEDE_COMPRAR_AUTORIDAD",# Art 4  — pago no compra autoridad
    "PUBLICIDAD_MODIFICA_SOLO_VISIBILIDAD",# Art 5  — boost de visibilidad != score
    "TODA_EVIDENCIA_DEBE_REPRODUCIRSE",    # Art 6  — reproducibilidad exigible
    "INCERTIDUMBRE_ES_INFORMACION_SAGRADA",# Art 7  — la incertidumbre no se oculta
    "FORK_PERMITIDO_SI_RESPETA_0_7",       # Art 8  — fork-friendly bajo axiomas 0-7
)

_NOTA_DECLARATIVA: str = (
    "Validacion DECLARATIVA: comprueba que el sistema DECLARA cumplir cada axioma, "
    "NO que lo cumpla de verdad. No es auditoria forense (Regla 8). "
    "NOT CRYPTOGRAPHICALLY SECURE."
)


def validar_sistema(config: Dict[str, Any]) -> Dict[str, Any]:
    """Valida la DECLARACION de un sistema frente a los axiomas Etheria.

    `config` es un dict {axioma: bool} con la AUTODECLARACION del sistema. Esta
    funcion NO inspecciona el comportamiento real del sistema: confia en lo
    declarado y lo marca como tal (`sello=declarativo_no_forense`). Forensic-honesty:
    el verde aqui significa "declaro cumplir", nunca "se demostro que cumple".

    Devuelve: estado, violaciones (lista de axiomas no declarados), calidad
    (escalar declarativo), sello, crypto_secure y nota.
    """
    violaciones: List[str] = [a for a in AXIOMAS if not bool(config.get(a, False))]
    # Escalar declarativo (NO el health vector del tick): alto si no hay violaciones.
    calidad: float = calcular_calidad_evidencia(
        reproducibilidad=1.0 if not violaciones else 0.3,
        trazabilidad=0.9,
        verificacion_externa=0.8,
        claridad_logica=1.0,
    )
    estado: str = "ETHEREA_DECLARADA" if not violaciones else "RECHAZADO_DECLARATIVO"
    return {
        "estado": estado,
        "violaciones": violaciones,
        "calidad": calidad,
        "sello": SELLO_DECLARATIVO,
        "crypto_secure": CRYPTOGRAPHICALLY_SECURE,
        "nota": _NOTA_DECLARATIVA,
    }
