"""
Kaprekar — P_K, pivote de CONVERGENCIA (módulo hoja).

Tercer pivote del marco de tres conservaciones:
    P_T = NodePacket          (transporte: conserva contenido lógico)
    P_R = firma radical A_∅   (valor/orientación: conserva con pérdida)
    P_K = atractor Kaprekar   (convergencia: conserva la cuenca de atracción)

Tesis rectora (verificada por ejecución, no asumida):
    El atractor de Kaprekar NO es universal. Es una familia de relojes por
    dominio (base, d):
      - donde existe una sola cuenca con punto fijo → RELOJ-Z (1-gon):
        d=3 base10 → 495 ; d=4 base10 → 6174 ; d=3 base8 → 252.
      - donde hay múltiples cuencas / ciclos de orden k>1 → régimen FRACTAL
        (mosaico de relojes Z/kZ, polígonos regulares de k vértices).
      - repdigits (todas las cifras iguales) → colapsan a 0 → mod:l.

Coordenada de nodo (descentralización de responsabilidad):
    Nodo := (estado, n, trayectoria, atractor)
    mod:0  ya estabilizado (en el atractor)
    mod:1  a 1 paso
    mod:n  a n pasos
    mod:l  límite / excepción / no converge a punto (repdigit o ciclo k>1)
    mod:x  reservado: no clasificado (no lo produce el cómputo determinista;
           existe como estado de red, no como salida de classify()).

`n` (pasos hasta el atractor) es una pseudo-valuación ACOTADA: n ∈ [0, n_máx].
Es el análogo operativo del "inverso de mod" / reloj p-ádico: distancia al
orden, con límite superior e inferior. NO es la valuación p-ádica genuina.

POSTURA CRIPTOGRÁFICA (axioma vinculante):
    CRYPTOGRAPHICALLY_SECURE = False, por defecto y sin excepción aquí.
    "Cryptographic security is never presumed. It must be demonstrated."
    Kaprekar es determinista, sin clave y sin dureza computacional. Habilita
    partición / clasificación por nivel / ofuscación estructural /
    descentralización de responsabilidad — NUNCA confidencialidad.

Dominio acotado y declarado: d >= 2, base >= 2, 0 <= x < base**d.
Fuera de dominio → KaprekarError (fail-loud, no silencioso).

Módulo HOJA: solo stdlib. No importa otros módulos del kernel.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List, Tuple

CRYPTOGRAPHICALLY_SECURE: bool = False

_SECURITY_NOTE: str = (
    "NOT CRYPTOGRAPHICALLY SECURE. Kaprekar es determinista, sin clave y sin "
    "dureza computacional. Usos legítimos: partición, clasificación por nivel, "
    "ofuscación estructural, descentralización de responsabilidad. NUNCA "
    "confidencialidad. La seguridad no se presume: debe demostrarse."
)


class KaprekarError(Exception):
    """Error tipificado de dominio para el módulo Kaprekar."""


def security_note() -> str:
    """Devuelve la postura criptográfica declarada (postura, no decoración)."""
    return _SECURITY_NOTE


def _validate(x: int, d: int, base: int) -> None:
    if isinstance(x, bool) or not isinstance(x, int):
        raise KaprekarError(f"x debe ser int, recibido {type(x).__name__}")
    if not isinstance(d, int) or d < 2:
        raise KaprekarError(f"d debe ser int >= 2 (Kaprekar requiere >=2 cifras), recibido {d!r}")
    if not isinstance(base, int) or base < 2:
        raise KaprekarError(f"base debe ser int >= 2, recibido {base!r}")
    if not (0 <= x < base ** d):
        raise KaprekarError(f"x={x} fuera de dominio [0, {base ** d}) para (base={base}, d={d})")


def normalize(x: int, d: int, base: int = 10) -> int:
    """Valida (x, d, base) y devuelve x dentro de dominio [0, base**d).

    Superficie pública del contrato P_K (G6GEM-KAP-Φ-001 §2). NO envuelve en
    silencio: fuera de rango → KaprekarError (fail-loud, no módulo implícito).
    """
    _validate(x, d, base)
    return x


def _digits(x: int, d: int, base: int) -> List[int]:
    return [(x // base ** i) % base for i in range(d)]


def _from_digits(digs_msb_first: List[int], base: int) -> int:
    n = 0
    for v in digs_msb_first:
        n = n * base + v
    return n


def step(x: int, d: int, base: int = 10) -> int:
    """Una iteración de Kaprekar: (cifras desc) - (cifras asc) en (base, d)."""
    _validate(x, d, base)
    digs = _digits(x, d, base)
    return _from_digits(sorted(digs, reverse=True), base) - _from_digits(sorted(digs), base)


def _walk(x: int, d: int, base: int) -> Tuple[List[int], int]:
    """Recorre la órbita hasta el primer valor repetido.

    Devuelve (trayectoria, idx_entrada_al_ciclo). La trayectoria es la memoria
    operacional: estados visitados desde x hasta entrar al ciclo terminal.
    """
    _validate(x, d, base)
    seen: List[int] = []
    cur = x
    while cur not in seen:
        seen.append(cur)
        cur = step(cur, d, base)
    return seen, seen.index(cur)


def route(x: int, d: int, base: int = 10) -> Tuple[Tuple[int, ...], int]:
    """Devuelve (ciclo_terminal_canónico, n).

    El ciclo se canonicaliza por rotación al mínimo, de modo que dos estados
    de la misma cuenca devuelven el mismo ciclo (clave de cuenca estable).
    n = pasos hasta entrar al ciclo (la pseudo-valuación acotada).
    """
    seen, idx = _walk(x, d, base)
    raw = seen[idx:]
    m = raw.index(min(raw))
    cycle = tuple(raw[m:] + raw[:m])
    return cycle, idx


def classify(x: int, d: int, base: int = 10) -> Tuple[str, int, Tuple[int, ...]]:
    """Clasifica x en (mod, n, atractor) según el esquema declarado arriba."""
    _validate(x, d, base)
    cycle, n = route(x, d, base)
    if len(set(_digits(x, d, base))) == 1:
        return ("mod:l", n, cycle)
    if len(cycle) > 1:
        return ("mod:l", n, cycle)
    if n == 0:
        return ("mod:0", 0, cycle)
    if n == 1:
        return ("mod:1", 1, cycle)
    return (f"mod:{n}", n, cycle)


@dataclass(frozen=True)
class NodeCoordinate:
    """Coordenada de nodo: Nodo := (estado, n, trayectoria, atractor) + mod.

    Frozen: una coordenada calculada es evidencia inmutable. El nodo se
    autoclasifica con (base, d) sin autoridad central (descentralización).
    """

    estado: int
    n: int
    trayectoria: Tuple[int, ...]
    atractor: Tuple[int, ...]
    mod: str
    d: int
    base: int


def coordinate(x: int, d: int, base: int = 10) -> NodeCoordinate:
    """Construye la coordenada completa del nodo para x en (base, d)."""
    seen, _ = _walk(x, d, base)
    mod, n, atractor = classify(x, d, base)
    return NodeCoordinate(
        estado=x,
        n=n,
        trayectoria=tuple(seen),
        atractor=atractor,
        mod=mod,
        d=d,
        base=base,
    )


def survey(d: int, base: int = 10) -> Dict[str, object]:
    """Barre todo el dominio (base, d) y reporta su topología de relojes.

    Devuelve cuencas, órdenes de polígono (longitudes de ciclo), constantes
    únicas, n_máx (cota superior empírica), degenerados (repdigits) y si el
    dominio es un RELOJ-Z (una sola cuenca con punto fijo).
    """
    _validate(0, d, base)
    basins: Dict[Tuple[int, ...], int] = {}
    n_max = 0
    degenerados = 0
    for x in range(base ** d):
        if len(set(_digits(x, d, base))) == 1:
            degenerados += 1
            continue
        cycle, n = route(x, d, base)
        basins[cycle] = basins.get(cycle, 0) + 1
        if n > n_max:
            n_max = n
    poligonos = sorted({len(c) for c in basins})
    constantes = sorted(c[0] for c in basins if len(c) == 1)
    n_basins = len(basins)
    if n_basins == 1 and poligonos == [1]:
        regimen = "punto_fijo"
    elif n_basins == 1:
        regimen = "ciclo_unico"
    else:
        regimen = "multicuenca"
    return {
        "base": base,
        "d": d,
        "basins": n_basins,
        "poligonos": poligonos,
        "constantes_unicas": constantes,
        "n_max": n_max,
        "degenerados": degenerados,
        "regimen": regimen,
        "reloj_z": (regimen == "punto_fijo"),
    }
