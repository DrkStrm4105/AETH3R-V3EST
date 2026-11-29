"""
Tests del caso de uso: Teorema Antipodal.

TEST_ID: Γ-7β-tests

PREGUNTA:
   ¿Reproduce el módulo los resultados verificados del teorema antipodal?

HIPÓTESIS:
   H_a: Las clases bajo firma enriquecida son (p^3+1)/2 para p=11,13.

FALSADORES:
   F1: n_clases_total ≠ (p^3+1)/2
   F2: singleton ≠ (0,0,0)
   F3: tamaños distintos de 1 y 2 en firma enriquecida

ÁMBITO:
   Operadores: M_off
   Bases: 11, 13 (B17 en prueba lenta)
   Dimensión: N=3
"""

import pytest
import numpy as np

from lab_aetheria.casos_uso.teorema_antipodal import (
    ejecutar_con_firma_reducida,
    ejecutar_teorema_antipodal,
)

M_off = np.array([[0, 1, 1], [1, 0, 1], [1, 1, 0]], dtype=np.int64)

def test_b2_formula_no_aplicable_y_estados_visibles():
    r = ejecutar_teorema_antipodal(p=2, M=M_off, exportar_estados=True)
    assert r["comparacion"]["formula_aplicable"] is False
    assert r["comparacion"]["esperado_formula_p3_mas_1_entre_2"] is None
    assert r["comparacion"]["delta_vs_H_a"] is None
    assert r["crudo"]["distribucion_tamanos"] == {8: 1}
    states = r["crudo"]["estados"]
    assert len(states) == 8
    assert len({tuple(s[:3]) for s in states}) == 8
    assert {s[3] for s in states} == {0}
    assert all([(-x) % 2 for x in s[:3]] == s[:3] for s in states)


@pytest.mark.parametrize("p", [3, 5])
def test_exportacion_clases_corresponde_a_distribucion(p):
    from collections import Counter

    r = ejecutar_teorema_antipodal(p=p, M=M_off, exportar_estados=True)
    states = r["crudo"]["estados"]
    counts = Counter(s[3] for s in states)
    assert len(states) == p ** 3
    assert len({tuple(s[:3]) for s in states}) == p ** 3
    assert len(counts) == r["crudo"]["n_clases_total"]
    assert dict(Counter(counts.values())) == r["crudo"]["distribucion_tamanos"]
    assert r["comparacion"]["formula_aplicable"] is True


# ─── Tests principales ───

@pytest.mark.parametrize("p,expected", [(11, 666), (13, 1099)])
def test_antipodal_escala(p, expected):
    r = ejecutar_teorema_antipodal(p=p, M=M_off, N=3)
    assert r["crudo"]["n_clases_total"] == expected
    assert r["crudo"]["singleton_es_origen"] is True
    assert r["crudo"]["pares_antipodales"] == r["crudo"]["pares_total"]
    assert not r["crudo"]["tamanos_inesperados"]
    assert r["comparacion"]["H_a_confirmada"] is True


@pytest.mark.slow
def test_antipodal_B17():
    r = ejecutar_teorema_antipodal(p=17, M=M_off, N=3)
    assert r["crudo"]["n_clases_total"] == 2457
    assert r["crudo"]["pares_antipodales"] == 2456


# ─── Test inversión Π (Ω-META-2) ───

def test_inversion_pi_B13():
    """Ω-META-2 sobre Π — firma reducida revela estructura distinta."""
    r = ejecutar_con_firma_reducida(p=13, M=M_off, N=3, n_camaras=1)
    assert r["n_clases_total"] == 221
    # Verificar: 1×1 + 6×2 + 78×6 + 131×12 + 3×24 + 2×36 == 2197
    tot = sum(sz * cnt for sz, cnt in r["distribucion_tamanos"].items())
    assert tot == 2197


# ─── Tests auxiliares ───

def test_retorna_tiempo():
    r = ejecutar_teorema_antipodal(p=11, M=M_off, N=3)
    assert r["tiempo_s"] >= 0.0


def test_retorna_n_camaras():
    r = ejecutar_teorema_antipodal(p=11, M=M_off, N=3, n_camaras=4)
    assert r["n_camaras"] == 4


def test_distribucion_solo_tamanos_1_y_2_en_B11():
    r = ejecutar_teorema_antipodal(p=11, M=M_off, N=3)
    tamanos = set(r["crudo"]["distribucion_tamanos"].keys())
    assert tamanos == {1, 2}


def test_distribucion_solo_tamanos_1_y_2_en_B13():
    r = ejecutar_teorema_antipodal(p=13, M=M_off, N=3)
    tamanos = set(r["crudo"]["distribucion_tamanos"].keys())
    assert tamanos == {1, 2}


def test_formula_delta_cero():
    r = ejecutar_teorema_antipodal(p=11, M=M_off, N=3)
    assert r["comparacion"]["delta_vs_H_a"] == 0


def test_firma_reducida_B11_menos_clases_que_enriquecida():
    r_enriq = ejecutar_teorema_antipodal(p=11, M=M_off, N=3, n_camaras=4)
    r_red = ejecutar_con_firma_reducida(p=11, M=M_off, N=3, n_camaras=1)
    # La firma reducida produce menos clases (o igual) que la enriquecida
    assert r_red["n_clases_total"] <= r_enriq["crudo"]["n_clases_total"]
