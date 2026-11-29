"""
Álgebra Radical Hipercompleja A_∅ — Base Radical 0₀
====================================================

Implementación canónica de la Versión 1.0 del documento "Álgebra Radical
Hipercompleja", con tres correcciones respecto al borrador original:

1. La tabla de multiplicación se codifica LITERALMENTE como diccionario
   {(basis_left, basis_right): (sign, basis_target_or_'0')}. El producto
   se deriva por bilinealidad: tabla y código no pueden divergir.

2. El producto incluye los términos cruzados e1·e3 y e3·e1 que el código
   Python del borrador omitía. Verificable con (1+e1)*(1+e3): tabla
   predice 1 + e1 + 2*e3, el borrador devolvía 1 + e1 + e3.

3. El asociador se devuelve como Radikal (objeto), no como escalar L1.
   La torsión coordenada se ofrece como helper separado, etiquetado como
   NO INVARIANTE para no engañar al lector.

Estructura algebraica (NO es álgebra de composición, NO es asociativa):
    1·1   = 1     e1·e1 = +1   (split-complex)
    e2·e2 = -1    (compleja)   e3·e3 =  0   (nilpotente / dual)
    e1·e2 =  e3   e2·e1 = -e3
    e1·e3 =  e3   e3·e1 = -e3  (anticonmuta)
    e2·e3 =  0    e3·e2 =  0   (e3 aniquila e2)

Ver tests/test_radikal_algebra.py para las propiedades verificadas.
"""
from __future__ import annotations
from dataclasses import dataclass
from typing import Dict, Tuple, List

# Orden canónico de la base. NO cambiar sin actualizar IDX y la tabla.
BASIS: Tuple[str, ...] = ("1", "e1", "e2", "e3")
IDX: Dict[str, int] = {b: i for i, b in enumerate(BASIS)}

# Tabla de multiplicación literal: filas (izq) × columnas (der).
# Valor: (signo, basis_destino). Signo 0 con destino '0' significa producto nulo.
# Esta tabla es la ÚNICA fuente de verdad. El producto bilineal se construye
# automáticamente; no hay fórmulas hardcodeadas en `__mul__`.
MULTIPLICATION_TABLE: Dict[Tuple[str, str], Tuple[int, str]] = {
    ("1",  "1"):  (+1, "1"),  ("1",  "e1"): (+1, "e1"), ("1",  "e2"): (+1, "e2"), ("1",  "e3"): (+1, "e3"),
    ("e1", "1"):  (+1, "e1"), ("e1", "e1"): (+1, "1"),  ("e1", "e2"): (+1, "e3"), ("e1", "e3"): (+1, "e3"),
    ("e2", "1"):  (+1, "e2"), ("e2", "e1"): (-1, "e3"), ("e2", "e2"): (-1, "1"),  ("e2", "e3"): ( 0, "0"),
    ("e3", "1"):  (+1, "e3"), ("e3", "e1"): (-1, "e3"), ("e3", "e2"): ( 0, "0"),  ("e3", "e3"): ( 0, "0"),
}


@dataclass(frozen=True)
class Radikal:
    """Elemento de A_∅: X = a·1 + b·e1 + c·e2 + d·e3."""

    a: float = 0.0
    b: float = 0.0
    c: float = 0.0
    d: float = 0.0

    # ─── Constructores de conveniencia ──────────────────────────────────
    @classmethod
    def basis(cls, name: str) -> "Radikal":
        """Devuelve el elemento básico correspondiente a `name` (1, e1, e2, e3)."""
        if name not in IDX:
            raise ValueError(f"basis name desconocido: {name!r}; usar uno de {BASIS}")
        coords = [0.0, 0.0, 0.0, 0.0]
        coords[IDX[name]] = 1.0
        return cls(*coords)

    @classmethod
    def from_coords(cls, coords) -> "Radikal":
        a, b, c, d = coords
        return cls(float(a), float(b), float(c), float(d))

    def coords(self) -> List[float]:
        return [self.a, self.b, self.c, self.d]

    # ─── Aritmética ─────────────────────────────────────────────────────
    def __add__(self, other: "Radikal") -> "Radikal":
        return Radikal(self.a + other.a, self.b + other.b,
                       self.c + other.c, self.d + other.d)

    def __sub__(self, other: "Radikal") -> "Radikal":
        return Radikal(self.a - other.a, self.b - other.b,
                       self.c - other.c, self.d - other.d)

    def __neg__(self) -> "Radikal":
        return Radikal(-self.a, -self.b, -self.c, -self.d)

    def __mul__(self, other: "Radikal") -> "Radikal":
        """Producto bilineal derivado de MULTIPLICATION_TABLE.

        No hardcodea fórmulas: itera sobre las 16 combinaciones de basis
        y acumula coordenadas. Esto garantiza que el código nunca diverge
        de la tabla — si alguien edita la tabla, el producto se actualiza.
        """
        u = self.coords()
        v = other.coords()
        out = [0.0, 0.0, 0.0, 0.0]
        for i, bi in enumerate(BASIS):
            ui = u[i]
            if ui == 0.0:
                continue
            for j, bj in enumerate(BASIS):
                vj = v[j]
                if vj == 0.0:
                    continue
                sign, target = MULTIPLICATION_TABLE[(bi, bj)]
                if sign == 0:
                    continue
                out[IDX[target]] += sign * ui * vj
        return Radikal(*out)

    def __rmul__(self, scalar) -> "Radikal":
        # Permite escalar * Radikal cuando scalar es int/float
        if isinstance(scalar, (int, float)):
            return Radikal(scalar * self.a, scalar * self.b,
                           scalar * self.c, scalar * self.d)
        return NotImplemented

    def __eq__(self, other) -> bool:
        if not isinstance(other, Radikal):
            return NotImplemented
        return (self.a == other.a and self.b == other.b
                and self.c == other.c and self.d == other.d)

    def is_close(self, other: "Radikal", tol: float = 1e-9) -> bool:
        """Igualdad numérica con tolerancia (para evitar floats engañosos en tests)."""
        return all(abs(self.coords()[i] - other.coords()[i]) <= tol for i in range(4))

    def __hash__(self) -> int:
        return hash((self.a, self.b, self.c, self.d))

    def __repr__(self) -> str:
        return (f"⟨{self.a:.3f} + {self.b:.3f}·e1 "
                f"+ {self.c:.3f}·e2 + {self.d:.3f}·e3⟩")

    # ─── Métricas y operadores derivados ─────────────────────────────────
    def manifest_norm_sq(self) -> float:
        """M(X)² = a² + b² − c². Pseudo-norma de signatura (++−) sobre la
        parte observable. NO es álgebra de composición: M(XY)² ≠ M(X)²·M(Y)²
        en general (verificado en tests)."""
        return self.a * self.a + self.b * self.b - self.c * self.c

    def latent_charge(self) -> float:
        """L(X) = |d|. Componente nilpotente (memoria/potencial)."""
        return abs(self.d)

    # ─── Conjugación (Camino A: signatura − − −) ────────────────────────
    # Elegida empíricamente (200/200) por cumplir las cuatro propiedades:
    #   anti-automorfismo  conj(X·Y) = conj(Y)·conj(X)
    #   X·X̄ y X̄·X reales (en el span de 1)
    #   involución         conj(conj(X)) = X
    # Las variantes (− − +) del borrador del .md, (+ − −) y (+ − +) fallan
    # las primeras tres propiedades en los 200 casos probados.
    def conj(self) -> "Radikal":
        """X̄ = a − b·e1 − c·e2 − d·e3.

        Anti-automorfismo involutivo. Para detalles ver docstring del módulo
        y la suite de tests."""
        return Radikal(self.a, -self.b, -self.c, -self.d)

    def quadratic_form(self) -> float:
        """Q(X) = a² − b² + c². Es la componente real de X·X̄ (verificado
        en tests). Signatura (+ − +) sobre el subespacio (a, b, c).

        AVISO IMPORTANTE: Q NO es multiplicativa: Q(X·Y) ≠ Q(X)·Q(Y) en
        general (verificado en 500/500 muestras random). Por lo tanto
        A_∅ NO es álgebra de composición; Q es solo la forma cuadrática
        asociada a la conjugación, no una norma con propiedades de Cayley.

        Observa además que Q es ciega al componente nilpotente d (porque
        d·d → e3² = 0 y los términos cruzados se cancelan en X·X̄).
        Para capturar contribuciones nilpotentes usar `latent_charge()`."""
        return self.a * self.a - self.b * self.b + self.c * self.c

    # ─── Asociador y torsión ────────────────────────────────────────────
    def associator(self, y: "Radikal", z: "Radikal") -> "Radikal":
        """A(X, Y, Z) = (X·Y)·Z − X·(Y·Z). Vive en el álgebra; mide
        cuánto falla la asociatividad. Cero ⇔ asociativo en esa terna."""
        return ((self * y) * z) - (self * (y * z))

    def torsion_l1(self, y: "Radikal", z: "Radikal") -> float:
        """T_L1(X,Y,Z) = ‖A(X,Y,Z)‖₁ en coordenadas de la base canónica.

        AVISO: NO es invariante por cambios de base. Sirve solo como
        proxy escalar de orden de magnitud. Para una medida con base en
        la conjugación, usar `torsion_components()` o `torsion_magnitude()`."""
        a = self.associator(y, z)
        return abs(a.a) + abs(a.b) + abs(a.c) + abs(a.d)

    def torsion_components(self, y: "Radikal", z: "Radikal") -> Tuple[float, float]:
        """Pareja (Q(A), L(A)) donde A = associator(X, Y, Z).

        Estructura:
        - Q(A) = parte real de A·Ā ∈ ℝ. Captura la parte del asociador
          en el subespacio observable (1, e1, e2). Puede ser positiva
          o negativa (la signatura de Q es mixta: + − +).
        - L(A) = |d_A| ≥ 0. Captura la componente nilpotente del asociador
          (proyección sobre e3), que Q no ve.

        Distribución real sobre las 6 ternas canónicas (verificada en tests):
          (e1,e2,e2), (e2,e2,e1) → Q=±1, L=0   (asociador puro en plano)
          (e1,e1,e2), (e2,e1,e1) → Q=±1, L=1   (asociador mixto)
          (e2,e2,e3), (e3,e2,e2) → Q=0,  L=1   (asociador puro nilpotente)
        Por eso Q sola pierde 2 violaciones (las puramente nilpotentes) y
        L sola pierde 2 violaciones (las puramente del plano). Ambas son
        necesarias para cubrir las 6. Esta es la lección honesta del .md
        técnico de v1.0: no existe una única torsión escalar invariante
        que las detecte todas."""
        a = self.associator(y, z)
        return (a.quadratic_form(), abs(a.d))

    def torsion_magnitude(self, y: "Radikal", z: "Radikal") -> float:
        """Magnitud escalar combinada: √(|Q(A)| + L(A)²).

        No pretende ser una norma genuina (Q no es multiplicativa, así que
        esto NO es invariante por automorfismos del álgebra en general).
        Sirve para detectar presencia de torsión: vale 0 ⇔ A = 0 ⇔ la
        terna asocia. Útil como predicado, no como invariante geométrico.

        Para análisis estructural fino, preferir `torsion_components()`."""
        from math import sqrt
        q, ell = self.torsion_components(y, z)
        return sqrt(abs(q) + ell * ell)

    # ─── Inverso multiplicativo ─────────────────────────────────────────
    # HALLAZGOS EMPÍRICOS (contraintuitivos en álgebras no asociativas):
    #
    # (1) Aunque A_∅ no es asociativa, el inverso bilateral X⁻¹ = X̄/Q(X)
    #     funciona en 500/500 muestras random cuando Q(X) ≠ 0. Razón:
    #     X·X̄ = Q(X)·1 (verificado), y la multiplicación por escalar
    #     siempre distribuye, así que X·(X̄/Q) = (X·X̄)/Q = 1 sin
    #     necesidad de asociatividad.
    #
    # (2) A_∅ NO es alternativa (ni izq ni der), pero SÍ es FLEXIBLE.
    #     La flexibilidad X·(Y·X) = (X·Y)·X está PROBADA (no solo medida)
    #     vía el test determinista que verifica los 64 triples básicos
    #     A(eᵢ,eⱼ,eₖ) + A(eₖ,eⱼ,eᵢ) = 0; combinado con la trilinealidad
    #     del asociador, se extiende a todo X,Y por bilinealidad. Esto
    #     sitúa a A_∅ en la familia de las álgebras flexibles (junto con
    #     Lie, Jordan), fuera de la familia alternativa (cuaterniones,
    #     octoniones).
    #
    # (3) El conjunto singular es exactamente {X : a² + c² = b²} (cono
    #     en el subespacio observable; el componente d es libre).
    def is_invertible(self, tol: float = 1e-12) -> bool:
        """True si Q(X) ≠ 0. El conjunto singular es el cono a²+c² = b²
        (el componente d es libre). Incluye 0, 1±e1, e3, e1+e2."""
        return abs(self.quadratic_form()) > tol

    def inverse(self, tol: float = 1e-12) -> "Radikal":
        """Inverso bilateral X⁻¹ = X̄ / Q(X).

        Verificado bilateral exacto en 500/500 muestras random aunque el
        álgebra es no asociativa (gracias a que X·X̄ = Q·1 es real).

        Lanza ValueError si X es singular (Q(X) ≈ 0). Casos singulares
        canónicos: 0, 1±e1, e3, e1+e2, cualquier X con a²+c² = b²
        (independiente del valor de d)."""
        q = self.quadratic_form()
        if abs(q) <= tol:
            raise ValueError(
                f"Radikal singular: Q(X) = {q} ≈ 0; no invertible. "
                f"Conjunto singular: {{X : a² + c² = b²}}."
            )
        inv_q = 1.0 / q
        c = self.conj()
        return Radikal(c.a * inv_q, c.b * inv_q, c.c * inv_q, c.d * inv_q)


# ─── Helpers a nivel de módulo ──────────────────────────────────────────
def multiply_basis(left: str, right: str) -> Radikal:
    """Multiplica dos basis vectors por nombre. Útil para inspección y tests."""
    sign, target = MULTIPLICATION_TABLE[(left, right)]
    if sign == 0:
        return Radikal()  # cero
    return sign * Radikal.basis(target)


def find_associativity_violations() -> List[Tuple[str, str, str]]:
    """Barre las 64 ternas (i,j,k) de basis y devuelve aquellas donde
    (e_i · e_j) · e_k ≠ e_i · (e_j · e_k). Útil para regresión: la lista
    debe ser estable a lo largo de versiones."""
    out = []
    for i in BASIS:
        for j in BASIS:
            for k in BASIS:
                xi, xj, xk = Radikal.basis(i), Radikal.basis(j), Radikal.basis(k)
                if not ((xi * xj) * xk).is_close(xi * (xj * xk)):
                    out.append((i, j, k))
    return out
