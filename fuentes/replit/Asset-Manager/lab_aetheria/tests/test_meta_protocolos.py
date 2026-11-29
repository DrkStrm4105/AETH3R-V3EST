"""Tests del módulo meta_protocolos.py (API v0.2)."""

import pytest
from lab_aetheria.meta_protocolos import (
    mapear_uso_a_vector,
    omega_meta_1,
    omega_meta_2,
    omega_meta_3,
    omega_meta_4,
    omega_meta_5,
)
from lab_aetheria.metricas import VectorMetricas


def _uso(**cambios):
    return {
        "n_bases_probadas": 3, "n_demociones": 0, "n_laterales": 0,
        "reproducible": True, "tiempo_segundos": 1.0, "n_verificaciones": 2,
        "tiene_falsadores": True, "transferible": False,
        "sorpresa": 0.0, "cobertura_ambito": 1.0,
    } | cambios


# ─── Ω-META-1 (recibe vector) ───

def test_omega_meta_1_recibe_vector():
    v = mapear_uso_a_vector(_uso())
    r = omega_meta_1("Π", v)
    assert r["protocolo"] == "Π"
    assert r["vector"] is v
    assert "clasificacion" in r
    assert "media" in r and "minimo" in r


def test_omega_meta_1_clasifica_vector_alto():
    v = VectorMetricas(
        R1=0.9, R2=0.8, R3=0.7, R4=0.8, R5=1.0,
        S1=0.9, S2=0.8, S3=0.7,
        P1=0.8, P2=0.7, P3=0.9, P4=0.8,
        M1=0.9, M2=0.8, M3=0.7,
        ISP=0.5, T1=0.8, F=1.0,
    )
    assert omega_meta_1("Π", v)["clasificacion"].startswith("A")


# ─── mapear_uso_a_vector (exploratorio) ───

def test_mapear_uso_respeta_rango_0_1():
    v = mapear_uso_a_vector(_uso(**{
        "n_bases_probadas": 99, "tiempo_segundos": 0, "n_verificaciones": 0,
        "transferible": True, "tiene_falsadores": True, "reproducible": True,
        "sorpresa": 1.0, "cobertura_ambito": 1.0,
    }))
    for x in v.to_dict().values():
        assert 0.0 <= x <= 1.0


def test_mapear_uso_t1_en_rango():
    v = mapear_uso_a_vector(_uso(transferible=True))
    assert v.T1 == 1.0
    v2 = mapear_uso_a_vector(_uso(transferible=False))
    assert v2.T1 == 0.2


@pytest.mark.parametrize("campo", _uso())
def test_mapeo_rechaza_cualquier_omision(campo):
    datos = _uso()
    del datos[campo]
    with pytest.raises(ValueError, match=campo):
        omega_meta_1("Π", mapear_uso_a_vector(datos))


def test_mapeo_vacio_no_clasifica():
    with pytest.raises(ValueError, match="Evidencia incompleta"):
        mapear_uso_a_vector({})


@pytest.mark.parametrize("campo", ["reproducible", "transferible", "tiene_falsadores"])
@pytest.mark.parametrize("valor", ["False", "True", 0, 1, None])
def test_booleanos_estrictos(campo, valor):
    with pytest.raises(TypeError, match=campo):
        mapear_uso_a_vector(_uso(**{campo: valor}))


@pytest.mark.parametrize("campo", [
    "n_bases_probadas", "n_demociones", "n_laterales", "n_verificaciones",
])
@pytest.mark.parametrize("valor", [1.5, 2.0, "2", True, None, float("nan"), float("inf")])
def test_conteos_enteros_estrictos(campo, valor):
    with pytest.raises(TypeError, match=campo):
        mapear_uso_a_vector(_uso(**{campo: valor}))


@pytest.mark.parametrize("campo", [
    "n_bases_probadas", "n_demociones", "n_laterales", "n_verificaciones",
    "tiempo_segundos", "sorpresa", "cobertura_ambito",
])
def test_numeros_negativos(campo):
    with pytest.raises(ValueError, match=campo):
        mapear_uso_a_vector(_uso(**{campo: -1}))


@pytest.mark.parametrize("campo", ["tiempo_segundos", "sorpresa", "cobertura_ambito"])
@pytest.mark.parametrize("valor,error", [
    (float("nan"), ValueError), (float("inf"), ValueError),
    (-float("inf"), ValueError), (None, TypeError), (True, TypeError),
    ("0.5", TypeError),
])
def test_numeros_finitos_sin_conversion(campo, valor, error):
    with pytest.raises(error, match=campo):
        mapear_uso_a_vector(_uso(**{campo: valor}))


@pytest.mark.parametrize("campo", ["sorpresa", "cobertura_ambito"])
def test_fracciones_fuera_de_rango_no_se_recortan(campo):
    with pytest.raises(ValueError, match=campo):
        mapear_uso_a_vector(_uso(**{campo: 1.01}))


def test_mapeo_rechaza_campos_desconocidos():
    with pytest.raises(ValueError, match="desconocidos"):
        mapear_uso_a_vector(_uso(reproducibles=True))


def test_ceros_y_falsos_explicitos_son_evidencia():
    datos = {k: False if type(v) is bool else 0 for k, v in _uso().items()}
    v = mapear_uso_a_vector(datos)
    assert v.R1 == v.R2 == v.R3 == v.R5 == v.F == 0
    assert omega_meta_1("demo", v)["clasificacion"].startswith(("A", "B", "C", "D"))


# ─── Ω-META-2 (riqueza estructural) ───

def test_omega_meta_2_sharpiza_mas_tamanos():
    r = omega_meta_2({2: 100}, {1: 1, 2: 99, 3: 1})
    assert r["interpretacion"].startswith("SHARPIZA")
    assert "leccion" in r


def test_omega_meta_2_degrada_menos_tamanos():
    r = omega_meta_2({1: 1, 2: 99, 3: 1}, {2: 100})
    assert r["interpretacion"].startswith("DEGRADA")


def test_omega_meta_2_equivalente():
    r = omega_meta_2({1: 1, 2: 99}, {1: 1, 2: 99})
    assert r["interpretacion"].startswith("EQUIVALENTE")


# ─── Ω-META-3 ───

def test_omega_meta_3_generativo():
    r = omega_meta_3("Π", [{"nuevo_protocolo": "Π-firma"}, {"nuevo_protocolo": "Π-red"}, {}])
    assert r["es_generativo"] is True
    assert r["n_derivados"] == 2


def test_omega_meta_3_no_generativo():
    r = omega_meta_3("Π", [{}, {}])
    assert r["es_generativo"] is False


# ─── Ω-META-4 ───

def test_omega_meta_4_replicable():
    t = [
        {"tipo": "promocion", "fue_esperado": True},
        {"tipo": "promocion", "fue_esperado": True},
        {"tipo": "inversion", "fue_esperado": True},
    ]
    r = omega_meta_4(t)
    assert r["replicable"] is True
    assert r["n_pasos"] == 3


def test_omega_meta_4_no_replicable():
    t = [
        {"tipo": "detour", "fue_esperado": False},
        {"tipo": "detour", "fue_esperado": False},
        {"tipo": "promocion", "fue_esperado": True},
    ]
    r = omega_meta_4(t)
    assert r["replicable"] is False
    assert r["detours"] == 2


def test_omega_meta_4_vacia():
    r = omega_meta_4([])
    assert r["n_pasos"] == 0
    assert r["replicable"] is True


# ─── Ω-META-5 (auditoría de compresión) ───

def test_omega_meta_5_desaparecidas():
    r = omega_meta_5(["a", "b", "c"], ["a", "b"])
    assert r["desaparecidas"] == ["c"]
    assert r["conservadas"] == ["a", "b"]
    assert r["alerta_proyeccion"] is False


def test_omega_meta_5_alerta_proyeccion():
    r = omega_meta_5(["a", "b"], ["a", "z"])
    assert r["agregadas"] == ["z"]
    assert r["alerta_proyeccion"] is True
    assert "ALERTA" in r["veredicto"]


def test_omega_meta_5_compresion_sana():
    r = omega_meta_5(["a", "b", "c", "d", "e"], ["a", "b", "c", "d"])
    assert r["ratio_conservacion"] == pytest.approx(0.8)
    assert "SANA" in r["veredicto"]
