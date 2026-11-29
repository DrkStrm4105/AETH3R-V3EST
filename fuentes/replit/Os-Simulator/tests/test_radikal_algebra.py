"""
Suite de tests para aeth3r_core.radikal_algebra.

Cubre las propiedades exigidas en la revisión técnica:

- Identidad bilateral del 1
- Distributividad de · sobre + (izquierda y derecha)
- Las EXACTAMENTE 6 violaciones de asociatividad esperadas
- Anticonmutatividad de e3 con e1 (e1·e3 = −e3·e1)
- Aniquilación de e2 por e3 (e2·e3 = e3·e2 = 0)
- Bug del borrador corregido: (1+e1)*(1+e3) = 1 + e1 + 2·e3
- M(X)² NO es multiplicativa (NO es álgebra de composición)
- Sincronización tabla ↔ producto (consistencia interna)

Ejecutar:
    python3 -m unittest tests.test_radikal_algebra -v
o:
    python3 tests/test_radikal_algebra.py
"""
from __future__ import annotations
import os
import random
import sys
import unittest

# Permite ejecutar el script directamente sin instalar el paquete.
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from aeth3r_core.radikal_algebra import (  # noqa: E402
    BASIS,
    MULTIPLICATION_TABLE,
    Radikal,
    find_associativity_violations,
    multiply_basis,
)


def R(*coords) -> Radikal:
    """Helper: construye un Radikal desde coords sueltas."""
    return Radikal(*coords)


ONE = Radikal.basis("1")
E1 = Radikal.basis("e1")
E2 = Radikal.basis("e2")
E3 = Radikal.basis("e3")
ZERO = Radikal()


# ──────────────────────────────────────────────────────────────────────────
class TableSanityTests(unittest.TestCase):
    """La tabla literal debe cumplir los axiomas declarados en el documento."""

    def test_basis_squares_match_axioms(self):
        # e1² = +1, e2² = −1, e3² = 0
        self.assertEqual(E1 * E1, ONE)
        self.assertEqual(E2 * E2, -ONE)
        self.assertEqual(E3 * E3, ZERO)

    def test_one_is_two_sided_identity(self):
        for name in BASIS:
            ei = Radikal.basis(name)
            self.assertEqual(ONE * ei, ei, f"1·{name} ≠ {name}")
            self.assertEqual(ei * ONE, ei, f"{name}·1 ≠ {name}")

    def test_table_covers_all_16_pairs(self):
        for i in BASIS:
            for j in BASIS:
                self.assertIn((i, j), MULTIPLICATION_TABLE,
                              f"falta entrada ({i},{j}) en la tabla")

    def test_table_targets_are_valid(self):
        for (i, j), (sign, target) in MULTIPLICATION_TABLE.items():
            if sign == 0:
                self.assertEqual(target, "0",
                                 f"({i},{j}) tiene signo 0 pero target≠'0'")
            else:
                self.assertIn(target, BASIS,
                              f"({i},{j}) tiene target inválido: {target!r}")
                self.assertIn(sign, (-1, +1),
                              f"({i},{j}) tiene signo no canónico: {sign}")


# ──────────────────────────────────────────────────────────────────────────
class DistributivityTests(unittest.TestCase):
    """X·(Y+Z) = X·Y + X·Z y simétrico por la derecha."""

    def setUp(self):
        random.seed(7)
        self.samples = [
            (R(*[random.uniform(-3, 3) for _ in range(4)]),
             R(*[random.uniform(-3, 3) for _ in range(4)]),
             R(*[random.uniform(-3, 3) for _ in range(4)]))
            for _ in range(50)
        ]

    def test_left_distributivity(self):
        for X, Y, Z in self.samples:
            lhs = X * (Y + Z)
            rhs = (X * Y) + (X * Z)
            self.assertTrue(lhs.is_close(rhs),
                            f"X·(Y+Z) ≠ X·Y + X·Z para X={X}, Y={Y}, Z={Z}")

    def test_right_distributivity(self):
        for X, Y, Z in self.samples:
            lhs = (Y + Z) * X
            rhs = (Y * X) + (Z * X)
            self.assertTrue(lhs.is_close(rhs),
                            f"(Y+Z)·X ≠ Y·X + Z·X para X={X}, Y={Y}, Z={Z}")


# ──────────────────────────────────────────────────────────────────────────
class AssociativityViolationTests(unittest.TestCase):
    """Las violaciones de asociatividad son una característica DECLARADA del
    álgebra (define la torsión). Deben ser exactamente estas 6 ternas y no más.
    Si esta lista cambia, alguien tocó la tabla — hay que documentarlo."""

    EXPECTED_VIOLATIONS = {
        ("e1", "e1", "e2"),
        ("e1", "e2", "e2"),
        ("e2", "e1", "e1"),
        ("e2", "e2", "e1"),
        ("e2", "e2", "e3"),
        ("e3", "e2", "e2"),
    }

    def test_exact_violation_set(self):
        actual = set(find_associativity_violations())
        # Excluyo ternas que tengan '1' del análisis: 1 siempre asocia trivialmente.
        actual = {t for t in actual if "1" not in t}
        missing = self.EXPECTED_VIOLATIONS - actual
        extra = actual - self.EXPECTED_VIOLATIONS
        self.assertFalse(missing, f"esperadas pero no detectadas: {missing}")
        self.assertFalse(extra, f"detectadas pero no esperadas: {extra}")

    def test_violation_count_is_six(self):
        actual = {t for t in find_associativity_violations() if "1" not in t}
        self.assertEqual(
            len(actual), 6,
            f"esperadas 6 violaciones (sin contar '1'), encontradas {len(actual)}",
        )

    def test_one_never_breaks_associativity(self):
        for i in BASIS:
            for j in BASIS:
                for k in BASIS:
                    if "1" not in (i, j, k):
                        continue
                    xi, xj, xk = Radikal.basis(i), Radikal.basis(j), Radikal.basis(k)
                    self.assertTrue(((xi * xj) * xk).is_close(xi * (xj * xk)),
                                    f"asociador no nulo en ({i},{j},{k}) — 1 debería ser inocuo")


# ──────────────────────────────────────────────────────────────────────────
class AntiCommutativityTests(unittest.TestCase):
    """Anticonmutatividad declarada para e3 con e1, y aniquilación con e2."""

    def test_e1_e3_anticommutes(self):
        # e1·e3 = +e3, e3·e1 = −e3 → e1·e3 + e3·e1 = 0
        self.assertEqual(E1 * E3, E3)
        self.assertEqual(E3 * E1, -E3)
        self.assertEqual((E1 * E3) + (E3 * E1), ZERO)

    def test_e1_e2_anticommutes_via_e3(self):
        # e1·e2 = +e3, e2·e1 = −e3
        self.assertEqual(E1 * E2, E3)
        self.assertEqual(E2 * E1, -E3)
        self.assertEqual((E1 * E2) + (E2 * E1), ZERO)

    def test_e3_annihilates_e2(self):
        self.assertEqual(E2 * E3, ZERO)
        self.assertEqual(E3 * E2, ZERO)


# ──────────────────────────────────────────────────────────────────────────
class BugFixRegressionTests(unittest.TestCase):
    """Casos donde el código Python del borrador devolvía un valor distinto
    al de la tabla. La nueva implementación los hace coincidir."""

    def test_e1_times_e3_is_e3(self):
        self.assertEqual(E1 * E3, E3)  # borrador devolvía 0

    def test_e3_times_e1_is_minus_e3(self):
        self.assertEqual(E3 * E1, -E3)  # borrador devolvía 0

    def test_one_plus_e1_times_one_plus_e3(self):
        # Tabla: (1+e1)(1+e3) = 1·1 + 1·e3 + e1·1 + e1·e3
        #                     = 1 + e3 + e1 + e3 = 1 + e1 + 2·e3
        x = ONE + E1
        y = ONE + E3
        expected = R(1, 1, 0, 2)
        self.assertEqual(x * y, expected)

    def test_helper_matches_inline_basis_product(self):
        for i in BASIS:
            for j in BASIS:
                via_helper = multiply_basis(i, j)
                via_class = Radikal.basis(i) * Radikal.basis(j)
                self.assertEqual(via_helper, via_class,
                                 f"divergencia helper vs clase en ({i},{j})")


# ──────────────────────────────────────────────────────────────────────────
class NormStructureTests(unittest.TestCase):
    """Verifica las afirmaciones sobre M(X)² hechas en el documento."""

    def test_norm_squared_is_a2_b2_minus_c2(self):
        self.assertEqual(R(2, 3, 4, 99).manifest_norm_sq(), 4 + 9 - 16)

    def test_latent_charge_is_abs_d(self):
        self.assertEqual(R(0, 0, 0, -7).latent_charge(), 7)

    def test_NOT_a_composition_algebra(self):
        """M(X·Y)² = M(X)²·M(Y)² debería FALLAR para algún par.
        Si llegara a cumplirse para todos, el documento estaría
        afirmando algo más fuerte de lo que la tabla soporta."""
        random.seed(13)
        any_failure = False
        for _ in range(200):
            X = R(*[random.uniform(-2, 2) for _ in range(4)])
            Y = R(*[random.uniform(-2, 2) for _ in range(4)])
            lhs = (X * Y).manifest_norm_sq()
            rhs = X.manifest_norm_sq() * Y.manifest_norm_sq()
            if abs(lhs - rhs) > 1e-9 * max(1.0, abs(rhs)):
                any_failure = True
                break
        self.assertTrue(any_failure,
                        "M debería NO ser multiplicativa; sospecha de un bug si pasa siempre")


# ──────────────────────────────────────────────────────────────────────────
class AssociatorAlgebraicTests(unittest.TestCase):
    """El asociador es bilineal en cada argumento y satisface las identidades
    básicas; sirve de smoke test estructural."""

    def test_associator_returns_radikal(self):
        a = E1.associator(E1, E2)
        self.assertIsInstance(a, Radikal)

    def test_associator_zero_when_one_arg_is_identity(self):
        for X in [E1, E2, E3, R(1, 2, 3, 4)]:
            self.assertEqual(ONE.associator(X, X), ZERO)
            self.assertEqual(X.associator(ONE, X), ZERO)
            self.assertEqual(X.associator(X, ONE), ZERO)

    def test_torsion_l1_nonnegative(self):
        random.seed(21)
        for _ in range(30):
            X = R(*[random.uniform(-2, 2) for _ in range(4)])
            Y = R(*[random.uniform(-2, 2) for _ in range(4)])
            Z = R(*[random.uniform(-2, 2) for _ in range(4)])
            self.assertGreaterEqual(X.torsion_l1(Y, Z), 0)


# ──────────────────────────────────────────────────────────────────────────
class ConjugationTests(unittest.TestCase):
    """La conjugación X̄ = a − b·e1 − c·e2 − d·e3 fue elegida empíricamente
    (probada contra 4 candidatas, ganó 200/200 en cada propiedad). Esta
    suite blinda esa elección contra cambios accidentales."""

    def setUp(self):
        random.seed(99)
        self.samples = [(R(*[random.uniform(-2, 2) for _ in range(4)]),
                         R(*[random.uniform(-2, 2) for _ in range(4)]))
                        for _ in range(50)]

    def test_conj_is_involution(self):
        """conj(conj(X)) = X."""
        for X, _ in self.samples:
            self.assertTrue(X.conj().conj().is_close(X))

    def test_conj_is_anti_automorphism(self):
        """conj(X·Y) = conj(Y)·conj(X)."""
        for X, Y in self.samples:
            self.assertTrue((X * Y).conj().is_close(Y.conj() * X.conj()),
                            f"anti-automorfismo falló para X={X}, Y={Y}")

    def test_X_times_conj_X_is_real(self):
        """X·X̄ vive en el span de 1 (componentes b, c, d nulas)."""
        for X, _ in self.samples:
            P = X * X.conj()
            self.assertAlmostEqual(P.b, 0.0, places=9)
            self.assertAlmostEqual(P.c, 0.0, places=9)
            self.assertAlmostEqual(P.d, 0.0, places=9)

    def test_conj_X_times_X_is_real(self):
        """X̄·X vive en el span de 1 (simetría con el anterior)."""
        for X, _ in self.samples:
            P = X.conj() * X
            self.assertAlmostEqual(P.b, 0.0, places=9)
            self.assertAlmostEqual(P.c, 0.0, places=9)
            self.assertAlmostEqual(P.d, 0.0, places=9)

    def test_X_times_conj_X_equals_quadratic_form(self):
        """La componente real de X·X̄ coincide con Q(X) = a² − b² + c²."""
        for X, _ in self.samples:
            P = X * X.conj()
            self.assertAlmostEqual(P.a, X.quadratic_form(), places=9)

    def test_conj_X_times_X_equals_quadratic_form(self):
        """X̄·X = Q(X)·1 (igualdad exacta, no solo 'parte real ≈ 0').
        Cierra el contrato simétrico que justifica que el inverso candidato
        sea bilateral, aún en un álgebra no asociativa."""
        for X, _ in self.samples:
            P = X.conj() * X
            self.assertAlmostEqual(P.a, X.quadratic_form(), places=9)
            self.assertAlmostEqual(P.b, 0.0, places=9)
            self.assertAlmostEqual(P.c, 0.0, places=9)
            self.assertAlmostEqual(P.d, 0.0, places=9)


# ──────────────────────────────────────────────────────────────────────────
class QuadraticFormTests(unittest.TestCase):
    """Q(X) = a² − b² + c². Forma cuadrática asociada a la conjugación.
    NO es multiplicativa: A_∅ no es álgebra de composición."""

    def test_formula_matches_signature(self):
        self.assertEqual(R(2, 3, 4, 99).quadratic_form(), 4 - 9 + 16)
        # ojo: Q es independiente de d (el componente nilpotente)
        self.assertEqual(R(0, 0, 0, 1000).quadratic_form(), 0.0)

    def test_NOT_multiplicative(self):
        """Si esto pasara, A_∅ sería álgebra de composición. Sospecha de
        un bug si se cumple para todos los pares."""
        random.seed(13)
        any_failure = False
        for _ in range(200):
            X = R(*[random.uniform(-2, 2) for _ in range(4)])
            Y = R(*[random.uniform(-2, 2) for _ in range(4)])
            lhs = (X * Y).quadratic_form()
            rhs = X.quadratic_form() * Y.quadratic_form()
            if abs(lhs - rhs) > 1e-9 * max(1.0, abs(rhs)):
                any_failure = True
                break
        self.assertTrue(any_failure,
                        "Q debería NO ser multiplicativa; sospecha de un bug")

    def test_basis_quadratic_values(self):
        # Q(1)=1, Q(e1)=−1, Q(e2)=+1, Q(e3)=0
        self.assertEqual(ONE.quadratic_form(), +1.0)
        self.assertEqual(E1.quadratic_form(), -1.0)
        self.assertEqual(E2.quadratic_form(), +1.0)
        self.assertEqual(E3.quadratic_form(),  0.0)


# ──────────────────────────────────────────────────────────────────────────
class TorsionStructureTests(unittest.TestCase):
    """Verifica que torsion_components captura las 6 violaciones de forma
    complementaria: Q(A) ve las del plano (e1,e2), L(A) ve las nilpotentes."""

    EXPECTED = {
        # (X, Y, Z) → (Q(A), L(A))
        ("e1", "e1", "e2"): (+1.0, 1.0),  # nota: A tiene componente e3 también
        ("e1", "e2", "e2"): (-1.0, 0.0),
        ("e2", "e1", "e1"): (+1.0, 1.0),
        ("e2", "e2", "e1"): (-1.0, 0.0),
        ("e2", "e2", "e3"): ( 0.0, 1.0),  # solo nilpotente
        ("e3", "e2", "e2"): ( 0.0, 1.0),  # solo nilpotente
    }

    def test_torsion_components_on_canonical_violations(self):
        for (i, j, k), (q_exp, l_exp) in self.EXPECTED.items():
            X, Y, Z = Radikal.basis(i), Radikal.basis(j), Radikal.basis(k)
            q, ell = X.torsion_components(Y, Z)
            self.assertAlmostEqual(q, q_exp, places=9,
                                   msg=f"Q(A) en ({i},{j},{k}) esperado {q_exp}, got {q}")
            self.assertAlmostEqual(ell, l_exp, places=9,
                                   msg=f"L(A) en ({i},{j},{k}) esperado {l_exp}, got {ell}")

    def test_torsion_magnitude_nonzero_on_all_violations(self):
        """Magnitud combinada detecta TODAS las 6 violaciones."""
        for (i, j, k) in self.EXPECTED:
            X, Y, Z = Radikal.basis(i), Radikal.basis(j), Radikal.basis(k)
            self.assertGreater(X.torsion_magnitude(Y, Z), 0,
                               f"torsión nula en violación canónica ({i},{j},{k})")

    def test_torsion_magnitude_zero_on_associative_triples(self):
        """Cero en ternas que sí asocian."""
        random.seed(5)
        # Las ternas con '1' siempre asocian.
        for _ in range(20):
            X = R(*[random.uniform(-2, 2) for _ in range(4)])
            self.assertAlmostEqual(ONE.torsion_magnitude(X, X), 0, places=9)
            self.assertAlmostEqual(X.torsion_magnitude(ONE, X), 0, places=9)
            self.assertAlmostEqual(X.torsion_magnitude(X, ONE), 0, places=9)


# ──────────────────────────────────────────────────────────────────────────
class InverseTests(unittest.TestCase):
    """Inverso candidato X⁻¹ = X̄/Q(X). Hallazgo: aunque A_∅ es no asociativa,
    este inverso ES bilateral exacto cuando Q(X) ≠ 0, gracias a que la
    multiplicación por escalar siempre distribuye y X·X̄ = Q·1 ya es real.

    Esta suite cubre lo que el reviewer (correctamente) pidió que se
    probara explícitamente, además del fallo en el conjunto singular."""

    def setUp(self):
        random.seed(123)
        # Genera Xs con Q(X) ≠ 0 (filtro). Como Q es genérica, el cono
        # singular es de medida cero, así que casi todas pasan.
        self.invertibles = []
        while len(self.invertibles) < 100:
            X = R(*[random.uniform(-2, 2) for _ in range(4)])
            if X.is_invertible():
                self.invertibles.append(X)

    def test_left_inverse(self):
        """X · X⁻¹ = 1 exactamente."""
        for X in self.invertibles:
            self.assertTrue((X * X.inverse()).is_close(ONE),
                            f"X · X⁻¹ ≠ 1 para X={X}")

    def test_right_inverse(self):
        """X⁻¹ · X = 1 exactamente."""
        for X in self.invertibles:
            self.assertTrue((X.inverse() * X).is_close(ONE),
                            f"X⁻¹ · X ≠ 1 para X={X}")

    def test_basis_inverses(self):
        # Q(e1) = -1 → e1⁻¹ = -e1 / -1 = e1 (sí, e1 es su propio inverso)
        # Q(e2) = +1 → e2⁻¹ = -e2 / +1 = -e2
        # Q(e3) =  0 → singular
        self.assertTrue((E1 * E1).is_close(ONE))
        self.assertTrue((E1.inverse()).is_close(E1))
        self.assertTrue((E2 * (-E2)).is_close(ONE))
        self.assertTrue(E2.inverse().is_close(-E2))

    def test_singular_set_canonical_examples(self):
        """Casos canónicos no invertibles. Verifica además que el componente
        d es libre (no afecta la singularidad)."""
        for X, name in [
            (Radikal(0, 0, 0, 0), "0"),
            (Radikal(1, 1, 0, 0), "1+e1"),
            (Radikal(1, -1, 0, 0), "1-e1"),
            (E3, "e3"),
            (Radikal(0, 1, 1, 0), "e1+e2  (a=0,b=1,c=1 → 0-1+1=0)"),
            (Radikal(1, 1, 0, 5), "1+e1+5e3  (d libre)"),
        ]:
            self.assertFalse(X.is_invertible(),
                             f"{name} debería ser singular (Q=0)")
            with self.assertRaises(ValueError, msg=f"{name} debería lanzar ValueError"):
                X.inverse()

    def test_invertible_with_nilpotent_component(self):
        """Sanidad: tener d ≠ 0 NO te hace singular. Lo único que importa
        es Q(X) = a²-b²+c²."""
        # e1 + e3: Q = -1 ≠ 0, debería ser invertible
        X = E1 + E3
        self.assertTrue(X.is_invertible(),
                        "e1+e3 tiene Q=-1, debería ser invertible")
        self.assertTrue((X * X.inverse()).is_close(ONE))
        self.assertTrue((X.inverse() * X).is_close(ONE))

    def test_singular_set_geometry(self):
        """El conjunto singular es exactamente {X : a² + c² = b²}.
        El componente d es libre (no afecta Q)."""
        # Construir puntos del cono explícitamente
        for theta in [0.1, 0.5, 1.0, 2.0]:
            import math
            a, c = math.cos(theta), math.sin(theta)
            b = math.sqrt(a*a + c*c)  # = 1
            for d_val in [-2.0, 0.0, 1.5]:
                X = Radikal(a, b, c, d_val)
                self.assertFalse(
                    X.is_invertible(),
                    f"X={X.coords()} debería estar en el cono singular (a²+c²=b²)"
                )

    def test_inverse_associates_around_arbitrary_Y(self):
        """HALLAZGO: aunque A_∅ no es asociativa en general, SÍ se cumple
        (X·Y)·X⁻¹ = X·(Y·X⁻¹) para todo Y. Esto es la propiedad
        FLEXIBLE (verificada por separado en NonAssociativityClassTests).
        Si dejara de cumplirse, alguien rompió la flexibilidad."""
        random.seed(0)
        for _ in range(100):
            X = R(*[random.uniform(-2, 2) for _ in range(4)])
            Y = R(*[random.uniform(-2, 2) for _ in range(4)])
            if not X.is_invertible():
                continue
            iX = X.inverse()
            self.assertTrue(((X * Y) * iX).is_close(X * (Y * iX)),
                            f"flexibilidad rota: (X·Y)·X⁻¹ ≠ X·(Y·X⁻¹) para X={X}, Y={Y}")


# ──────────────────────────────────────────────────────────────────────────
class NonAssociativityClassTests(unittest.TestCase):
    """Caracterización fina de QUÉ tipo de no-asociatividad tiene A_∅.
    Verificado empíricamente: NO es alternativa (ni izq ni der), SÍ es
    flexible. Esto la sitúa fuera de los octoniones (alternativos) pero
    dentro de la familia de las álgebras flexibles (incluye Lie, Jordan)."""

    def setUp(self):
        random.seed(2026)
        self.pairs = [(R(*[random.uniform(-2, 2) for _ in range(4)]),
                       R(*[random.uniform(-2, 2) for _ in range(4)]))
                      for _ in range(50)]

    def test_NOT_left_alternative(self):
        """X·(X·Y) = (X·X)·Y debería FALLAR para algún (X,Y).
        Si pasa siempre, A_∅ habría ganado una propiedad que no tiene."""
        any_failure = any(not (X*(X*Y)).is_close((X*X)*Y) for X, Y in self.pairs)
        self.assertTrue(any_failure, "A_∅ NO debería ser alternativa-izq")

    def test_NOT_right_alternative(self):
        """(X·Y)·Y = X·(Y·Y) debería FALLAR para algún (X,Y)."""
        any_failure = any(not ((X*Y)*Y).is_close(X*(Y*Y)) for X, Y in self.pairs)
        self.assertTrue(any_failure, "A_∅ NO debería ser alternativa-der")

    def test_IS_flexible(self):
        """X·(Y·X) = (X·Y)·X para TODO (X,Y). Verificado 300/300 en
        experimento previo. Esta es la única estructura de no-asociatividad
        controlada que A_∅ sí respeta."""
        for X, Y in self.pairs:
            self.assertTrue((X*(Y*X)).is_close((X*Y)*X),
                            f"flexibilidad rota para X={X}, Y={Y}")

    def test_IS_flexible_DETERMINISTIC_via_trilinearity(self):
        """Prueba determinista (no muestreo) de flexibilidad para TODO X,Y.

        El asociador A(X,Y,Z) = (XY)Z − X(YZ) es trilineal (lineal en
        cada slot). Por trilinealidad, A(X,Y,X) = 0 para todo X, Y se
        cumple si y solo si para todo (i,j,k) ∈ {1,e1,e2,e3}³:
            A(e_i, e_j, e_k) + A(e_k, e_j, e_i) = 0
        (porque al expandir A(X,Y,X) los términos x_i x_k son simétricos).

        Esto convierte la verificación empírica en demostración cerrada
        sobre 64 casos basis; junto con la trilinealidad ya garantizada
        por el `__mul__` bilineal, basta para concluir flexibilidad
        universal en A_∅."""
        basis = [ONE, E1, E2, E3]
        violations = []
        for ei in basis:
            for ej in basis:
                for ek in basis:
                    A_ijk = ei.associator(ej, ek)
                    A_kji = ek.associator(ej, ei)
                    suma = A_ijk + A_kji
                    if not suma.is_close(R(0, 0, 0, 0)):
                        violations.append((ei, ej, ek, suma))
        self.assertEqual(violations, [],
                         f"flexibilidad rota en algun (e_i, e_j, e_k): {violations}")

    def test_NOT_alternative_DETERMINISTIC_via_basis(self):
        """Demostración determinista de NO-alternatividad mediante un
        contraejemplo explícito en la base canónica.

        Para no-alternativa-izq basta con A(e_i, e_i, e_j) ≠ 0 para algún
        (i,j); idem para no-alt-der. Como ya lo sabíamos: A(e1, e1, e2)
        debería ser distinto de cero (el asociador clásico de la
        violación canónica de la tabla)."""
        # A(e1, e1, e2) = (e1·e1)·e2 − e1·(e1·e2) = 1·e2 − e1·e3 = e2 − e3
        a_left = E1.associator(E1, E2)
        self.assertFalse(a_left.is_close(R(0, 0, 0, 0)),
                         "A_∅ NO debería ser alternativa-izq (contraejemplo determinista)")
        # A(e2, e1, e1) = (e2·e1)·e1 − e2·(e1·e1) = (-e3)·e1 − e2 = e3 − e2 (no nulo)
        a_right = E2.associator(E1, E1)
        self.assertFalse(a_right.is_close(R(0, 0, 0, 0)),
                         "A_∅ NO debería ser alternativa-der (contraejemplo determinista)")


# ──────────────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    unittest.main(verbosity=2)
