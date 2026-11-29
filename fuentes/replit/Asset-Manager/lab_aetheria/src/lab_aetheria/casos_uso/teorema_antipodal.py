"""
Caso de uso: Teorema Antipodal.

Implementa la verificación del teorema:
    |Atlas(F_p^N, M_off, firma enriquecida 4 cámaras)| = (p^N + 1) / 2

Resultados de referencia (reference results):
    B11: 666  clases = 1 singleton + 665 pares antipodales
    B13: 1099 clases = 1 singleton + 1098 pares antipodales
    B17: 2457 clases = 1 singleton + 2456 pares antipodales

TEST_ID: Γ-7β

PREGUNTA:
   ¿Es |Atlas(F_p^3, M_off, firma enriquecida 4 cámaras)| = (p^3 + 1) / 2?

HIPÓTESIS:
   H_a: Las clases bajo firma enriquecida son exactamente (p^3+1)/2:
        1 singleton (el origen) + (p^3-1)/2 pares antipodales.

FALSADORES:
   F1: conteo de clases ≠ (p^N+1)/2 en cualquier base p.
   F2: singleton ≠ (0, 0, 0).
   F3: aparecen tamaños distintos de 1 y 2.

ÁMBITO:
   Operadores: M_off
   Bases: 11, 13 (17 en prueba lenta)
   Dimensión: N=3
   Fuera de ámbito: M_lower, M_skew, M_cyc no testeados; N≠3 no testeado
"""

from __future__ import annotations

import time
from collections import Counter, defaultdict
from itertools import product
from typing import Any, Dict, List

import numpy as np


# ─────────────────────────────────────────────────────────────────
# Utilidades de cizalla (shear utilities)
# ─────────────────────────────────────────────────────────────────

def cizalla(i: int, j: int, c: int = 1) -> np.ndarray:
    """Matriz de cizalla (shear matrix) elemental en dimensión 3.

    Args:
        i: Fila objetivo.
        j: Columna fuente.
        c: Coeficiente de cizalla.

    Returns:
        Matriz 3×3 entera con cizalla en posición (i,j).

    Ejemplos:
        >>> m = cizalla(0, 1, 1)
        >>> int(m[0, 1])
        1
        >>> int(m[0, 0])
        1
    """
    M = np.eye(3, dtype=np.int64)
    M[i, j] = c
    return M


def construir_camaras(n: int) -> List[np.ndarray]:
    """Construye n cámaras (cameras): identidad + cizallas + composiciones.

    Args:
        n: Número de cámaras a construir (máximo 4).

    Returns:
        Lista de matrices 3×3 enteras.

    Ejemplos:
        >>> cams = construir_camaras(4)
        >>> len(cams)
        4
    """
    candidatos = [
        np.eye(3, dtype=np.int64),
        cizalla(0, 1, 1),
        cizalla(0, 2, 1),
        cizalla(0, 1, 1) @ cizalla(1, 2, 1),
    ]
    return candidatos[:n]


# ─────────────────────────────────────────────────────────────────
# Distribución de roles bajo una cámara
# ─────────────────────────────────────────────────────────────────

def distribucion_para_ref(
    ref: np.ndarray,
    states: np.ndarray,
    MX: np.ndarray,
    camera: np.ndarray,
    p: int,
) -> tuple[int, int, int, int, int]:
    """Distribución de roles (PF, SCP, CT, IT, TP) bajo (ref, camera).

    Args:
        ref: Vector de referencia (reference vector).
        states: Todos los vectores del espacio F_p^N.
        MX: Imagen de M aplicada a cada estado.
        camera: Matriz de cámara (camera matrix).
        p: Primo (prime) base del campo.

    Returns:
        Tupla (PF, SCP, CT, IT, TP) con los conteos de cada rol.
    """
    y = (states @ camera.T) % p
    My = (MX @ camera.T) % p
    ci = (y - ref) % p
    ci = np.where(ci > p // 2, ci - p, ci)
    co = (My - ref) % p
    co = np.where(co > p // 2, co - p, co)
    si = np.sign(ci)
    so = np.sign(co)

    is_PF = np.all(y == My, axis=1)
    nz = np.all(si != 0, axis=1)
    is_IT = (~is_PF) & nz & np.all(so == -si, axis=1)
    is_SCP = (~is_PF) & (~is_IT) & np.all(si == so, axis=1)
    is_CT = (~is_PF) & (~is_IT) & (~is_SCP) & np.all(si != so, axis=1)
    is_TP = ~(is_PF | is_IT | is_SCP | is_CT)

    return (
        int(is_PF.sum()), int(is_SCP.sum()), int(is_CT.sum()),
        int(is_IT.sum()), int(is_TP.sum()),
    )


def antipoda(y: tuple[int, ...], p: int) -> tuple[int, ...]:
    """Antípoda (antipode) algebraica: −y mod p.

    Args:
        y: Vector en F_p^N.
        p: Primo base del campo.

    Returns:
        Vector antípoda.

    Ejemplos:
        >>> antipoda((1, 2, 3), 5)
        (4, 3, 2)
        >>> antipoda((0, 0, 0), 7)
        (0, 0, 0)
    """
    return tuple((p - v) % p for v in y)


# ─────────────────────────────────────────────────────────────────
# Función principal
# ─────────────────────────────────────────────────────────────────

def ejecutar_teorema_antipodal(
    p: int,
    M: np.ndarray,
    N: int = 3,
    n_camaras: int = 4,
    exportar_estados: bool = False,
) -> Dict[str, Any]:
    """Ejecuta el teorema antipodal con la metodología completa.

    Implementa el encabezado declarado, instrumentación (instrumentation),
    y separación crudo (raw) / comparación (comparison).

    Args:
        p: Número primo (prime) base del campo F_p.
        M: Matriz de operador (operator matrix) N×N entera.
        N: Dimensión del espacio (actualmente solo N=3 testeado).
        n_camaras: Número de cámaras para la firma (1 = reducida, 4 = enriquecida).

    Returns:
        Diccionario con:
            - p, n_camaras, tiempo_s
            - crudo: resultados sin comparar con la fórmula
            - comparacion: comparación con la hipótesis H_a

    Ejemplos:
        >>> import numpy as np
        >>> M = np.array([[0,1,1],[1,0,1],[1,1,0]], dtype=np.int64)
        >>> r = ejecutar_teorema_antipodal(p=11, M=M, N=3)
        >>> r['crudo']['n_clases_total']
        666
        >>> r['comparacion']['H_a_confirmada']
        True
    """
    t0 = time.time()
    cameras = construir_camaras(n_camaras)
    states = np.array(list(product(range(p), repeat=N)), dtype=np.int64)
    MX = (states @ M.T) % p

    # Construir firma (signature) por referencia
    ref_sig: Dict[tuple, Any] = {}
    for ref in states:
        ref_t = tuple(ref.tolist())
        ref_sig[ref_t] = tuple(
            distribucion_para_ref(ref, states, MX, cam, p)
            for cam in cameras
        )

    # Agrupar en clases (classes)
    classes: Dict[Any, List[tuple]] = defaultdict(list)
    for ref, sig in ref_sig.items():
        classes[sig].append(ref)

    # ─── Reporte crudo (raw report) ───
    n_total = len(classes)
    size_dist = dict(Counter(len(refs) for refs in classes.values()))

    singletons = [refs for refs in classes.values() if len(refs) == 1]
    pairs = [refs for refs in classes.values() if len(refs) == 2]

    sing_is_origen = (
        len(singletons) == 1 and singletons[0][0] == tuple([0] * N)
    )
    antipodal_count = sum(
        1 for refs in pairs if refs[1] == antipoda(refs[0], p)
    )
    other_sizes = {sz: cnt for sz, cnt in size_dist.items() if sz not in (1, 2)}
    elapsed = time.time() - t0

    # ─── Comparación con hipótesis (separated from raw) ───
    # En característica 2 todos los puntos son fijos bajo negación.
    # La fórmula de primos impares no tiene predicción entera aplicable.
    expected = (p ** N + 1) // 2 if p != 2 else None
    H_a = (
        n_total == expected
        and sing_is_origen
        and antipodal_count == len(pairs)
        and not other_sizes
    )

    return {
        "p": p,
        "N": N,
        "n_camaras": n_camaras,
        "tiempo_s": elapsed,
        "crudo": {
            "n_clases_total": n_total,
            "distribucion_tamanos": size_dist,
            "n_singletons": len(singletons),
            "singleton_es_origen": sing_is_origen,
            "n_pares": len(pairs),
            "pares_total": len(pairs),
            "pares_antipodales": antipodal_count,
            "tamanos_inesperados": other_sizes,
            **({"estados": [
                [*ref, class_id]
                for class_id, refs in enumerate(classes.values())
                for ref in refs
            ]} if exportar_estados else {}),
        },
        "comparacion": {
            "esperado_formula_p3_mas_1_entre_2": expected,
            "H_a_confirmada": H_a,
            "delta_vs_H_a": n_total - expected if expected is not None else None,
            "formula_aplicable": p != 2,
        },
    }


def ejecutar_con_firma_reducida(
    p: int,
    M: np.ndarray,
    N: int = 3,
    n_camaras: int = 1,
) -> Dict[str, Any]:
    """Ejecuta el teorema con firma reducida (para Ω-META-2).

    Retorna el diccionario crudo directamente (sin envoltorio), para
    facilitar la comparación en la inversión de Π.

    Args:
        p: Número primo base del campo.
        M: Matriz de operador.
        N: Dimensión del espacio.
        n_camaras: Número de cámaras (por defecto 1 = firma reducida).

    Returns:
        Diccionario crudo con n_clases_total, distribucion_tamanos, etc.

    Ejemplos:
        >>> import numpy as np
        >>> M = np.array([[0,1,1],[1,0,1],[1,1,0]], dtype=np.int64)
        >>> r = ejecutar_con_firma_reducida(p=13, M=M, N=3, n_camaras=1)
        >>> r['n_clases_total']
        221
    """
    resultado = ejecutar_teorema_antipodal(p=p, M=M, N=N, n_camaras=n_camaras)
    return resultado["crudo"]
