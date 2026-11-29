"""
Test del módulo Kaprekar (P_K) — 5 falsadores preregistrados + guardas de dominio.

F_K-1  Determinismo: la órbita coincide con trayectorias GOLDEN preregistradas
       (calculadas a mano, verdad externa) — falsable si step() cambia.
F_K-2  mod:l captura TODO no-convergente (repdigits + ciclos k>1) y NADA más.
F_K-3  Cota: n nunca excede n_máx CONOCIDO (preregistrado externo) y ese n_máx
       es tight (alcanzado) — falsable si la dinámica cambia.
F_K-4  Régimen TERNARIO: punto_fijo (1 cuenca, 1-gon) / ciclo_unico (1 cuenca,
       polígono k>1) / multicuenca (>1 cuenca). No es dicotomía binaria.
F_K-5  NOT CRYPTOGRAPHICALLY SECURE como postura por defecto (no decoración).
"""

import inspect
import unittest

import aeth3r_core.kaprekar as kap
from aeth3r_core.kaprekar import (
    CRYPTOGRAPHICALLY_SECURE,
    KaprekarError,
    NodeCoordinate,
    classify,
    coordinate,
    normalize,
    route,
    security_note,
    step,
    survey,
)

CLAIMS_POSITIVOS_PROHIBIDOS = [
    "is cryptographically secure",
    "es criptográficamente seguro",
    "provides confidentiality",
    "proporciona confidencialidad",
    "garantiza secreto",
    "es un cifrado",
    "is encryption",
    "es seguro",
]

PUNTO_FIJO = [(3, 10, 495), (4, 10, 6174), (3, 8, 252)]
CICLO_UNICO = [(2, 10)]
MULTICUENCA = [(5, 10), (2, 8), (4, 8)]

GOLDEN_TRAYECTORIAS = {
    (123, 3, 10): (123, 198, 792, 693, 594, 495),
    (1234, 4, 10): (1234, 3087, 8352, 6174),
}

N_MAX_CONOCIDO = {(3, 10): 6, (4, 10): 7, (3, 8): 5}


class TestFK1Determinismo(unittest.TestCase):
    def test_orbita_contra_golden(self):
        for (x, d, base), esperado in GOLDEN_TRAYECTORIAS.items():
            c = coordinate(x, d, base)
            self.assertIsInstance(c, NodeCoordinate)
            self.assertEqual(c.trayectoria, esperado, f"órbita de {x} divergió del golden")
            self.assertEqual(c.atractor, (esperado[-1],))
            self.assertEqual(c.n, len(esperado) - 1)

    def test_step_reproduce_cada_paso_golden(self):
        for (_, d, base), tray in GOLDEN_TRAYECTORIAS.items():
            for i in range(len(tray) - 1):
                self.assertEqual(step(tray[i], d, base), tray[i + 1])


class TestFK2ModL(unittest.TestCase):
    def test_repdigits_son_mod_l(self):
        for r in range(1, 10):
            x = int(str(r) * 4)
            mod, _, _ = classify(x, 4, 10)
            self.assertEqual(mod, "mod:l", f"repdigit {x} debería ser mod:l")

    def test_reloj_z_no_produce_mod_l_salvo_repdigit(self):
        for x in range(10000):
            if len(set(f"{x:04d}")) == 1:
                continue
            mod, _, _ = classify(x, 4, 10)
            self.assertNotEqual(mod, "mod:l", f"{x:04d} no debería ser mod:l en RELOJ-Z (10,4)")

    def test_miembros_de_ciclo_son_mod_l(self):
        miembros = [53955, 59994, 61974, 63954, 75933, 82962, 62964, 71973, 74943, 83952]
        for x in miembros:
            mod, _, _ = classify(x, 5, 10)
            self.assertEqual(mod, "mod:l", f"miembro de ciclo {x} debería ser mod:l")


class TestFK3Cota(unittest.TestCase):
    def test_n_no_excede_cota_conocida(self):
        for (d, base), n_max in N_MAX_CONOCIDO.items():
            for x in range(base ** d):
                _, n = route(x, d, base)
                self.assertGreaterEqual(n, 0)
                self.assertLessEqual(n, n_max, f"n={n} excede cota conocida {n_max} en x={x} (base={base}, d={d})")

    def test_cota_conocida_es_tight(self):
        for (d, base), n_max in N_MAX_CONOCIDO.items():
            self.assertEqual(survey(d, base)["n_max"], n_max, f"n_max derivado divergió del conocido (base={base}, d={d})")


class TestFK4Regimenes(unittest.TestCase):
    def test_punto_fijo_una_cuenca_constante_unica(self):
        for d, base, k in PUNTO_FIJO:
            s = survey(d, base)
            self.assertEqual(s["regimen"], "punto_fijo", f"(base={base}, d={d})")
            self.assertTrue(s["reloj_z"])
            self.assertEqual(s["basins"], 1)
            self.assertEqual(s["poligonos"], [1])
            self.assertEqual(s["constantes_unicas"], [k])

    def test_ciclo_unico_una_cuenca_poligono_abierto(self):
        for d, base in CICLO_UNICO:
            s = survey(d, base)
            self.assertEqual(s["regimen"], "ciclo_unico", f"(base={base}, d={d})")
            self.assertFalse(s["reloj_z"])
            self.assertEqual(s["basins"], 1)
            self.assertTrue(all(k > 1 for k in s["poligonos"]))

    def test_multicuenca_regimen_fractal(self):
        for d, base in MULTICUENCA:
            s = survey(d, base)
            self.assertEqual(s["regimen"], "multicuenca", f"(base={base}, d={d})")
            self.assertFalse(s["reloj_z"])
            self.assertGreater(s["basins"], 1)


class TestFK5NoCryptoSecure(unittest.TestCase):
    def test_flag_es_false_por_defecto(self):
        self.assertIs(CRYPTOGRAPHICALLY_SECURE, False)

    def test_nota_declara_postura(self):
        nota = security_note()
        self.assertIn("NOT CRYPTOGRAPHICALLY SECURE", nota)
        self.assertIn("debe demostrarse", nota)

    def test_ningun_claim_criptografico_positivo(self):
        src = inspect.getsource(kap).lower()
        for claim in CLAIMS_POSITIVOS_PROHIBIDOS:
            self.assertNotIn(claim, src, f"claim criptográfico positivo en el módulo: {claim!r}")

    def test_monkeypatch_no_habilita_ruta_de_secreto(self):
        original = kap.CRYPTOGRAPHICALLY_SECURE
        try:
            kap.CRYPTOGRAPHICALLY_SECURE = True
            prohibidos = ("encrypt", "decrypt", "cipher", "secret", "seal", "sign")
            for nombre in dir(kap):
                if nombre.startswith("_"):
                    continue
                bajo = nombre.lower()
                self.assertFalse(
                    any(p in bajo for p in prohibidos),
                    f"API pública sospechosa de secreto pese a flag True: {nombre}",
                )
        finally:
            kap.CRYPTOGRAPHICALLY_SECURE = original


class TestNormalize(unittest.TestCase):
    def test_normalize_devuelve_x_en_dominio(self):
        self.assertEqual(normalize(6174, 4, 10), 6174)
        self.assertEqual(normalize(0, 4, 10), 0)
        self.assertEqual(normalize(63, 2, 8), 63)

    def test_normalize_rechaza_fuera_de_dominio(self):
        with self.assertRaises(KaprekarError):
            normalize(10000, 4, 10)
        with self.assertRaises(KaprekarError):
            normalize(-1, 4, 10)


class TestGuardasDominio(unittest.TestCase):
    def test_x_fuera_de_dominio(self):
        with self.assertRaises(KaprekarError):
            step(10000, 4, 10)
        with self.assertRaises(KaprekarError):
            route(-1, 4, 10)

    def test_d_invalido(self):
        with self.assertRaises(KaprekarError):
            step(5, 1, 10)

    def test_base_invalida(self):
        with self.assertRaises(KaprekarError):
            step(5, 4, 1)

    def test_bool_rechazado(self):
        with self.assertRaises(KaprekarError):
            step(True, 4, 10)


if __name__ == "__main__":
    unittest.main()
