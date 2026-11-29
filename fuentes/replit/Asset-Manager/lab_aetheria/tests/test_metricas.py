"""Tests del módulo metricas.py (escala [0,1] en las 18 métricas)."""

import pytest
from lab_aetheria.metricas import VectorMetricas


def _datos(valor=0.0):
    return dict.fromkeys(VectorMetricas.__dataclass_fields__, valor)


def _vector_alto() -> VectorMetricas:
    return VectorMetricas(
        R1=0.9, R2=0.8, R3=0.7, R4=0.8, R5=1.0,
        S1=0.9, S2=0.8, S3=0.7,
        P1=0.8, P2=0.7, P3=0.9, P4=0.8,
        M1=0.9, M2=0.8, M3=0.7,
        ISP=0.5, T1=0.8, F=1.0,
    )


def test_clasificacion_A():
    assert _vector_alto().clasificar().startswith("A")


def test_clasificacion_D():
    assert VectorMetricas(**_datos()).clasificar().startswith("D")


def test_clasificacion_A_requiere_piso_minimo():
    # Media alta pero una métrica en colapso (<0.30) impide la A.
    v = _vector_alto()
    v.F = 0.0
    assert not v.clasificar().startswith("A")


def test_todas_las_metricas_en_rango():
    v = _vector_alto()
    valores = v.to_dict().values()
    assert all(0.0 <= x <= 1.0 for x in valores)


def test_media_y_minimo():
    v = VectorMetricas(**(_datos() | {"R1": 1.0}))
    assert v.minimo() == 0.0
    assert 0.0 < v.media() < 1.0


def test_to_dict_contiene_18_campos():
    assert len(VectorMetricas(**_datos()).to_dict()) == 18


def test_from_dict_round_trip():
    v = VectorMetricas(**(_datos() | {"R1": 0.9, "F": 1.0, "T1": 0.8}))
    v2 = VectorMetricas.from_dict(v.to_dict())
    assert v2.R1 == pytest.approx(0.9)
    assert v2.F == pytest.approx(1.0)
    assert v2.T1 == pytest.approx(0.8)


def test_sin_evidencia_no_es_cero():
    with pytest.raises(TypeError):
        VectorMetricas()


def test_imprimir_no_lanza_excepcion(capsys):
    VectorMetricas(**(_datos() | {"R1": 0.5, "F": 1.0})).imprimir()
    assert "CLASIFICACIÓN" in capsys.readouterr().out


@pytest.mark.parametrize("campo", VectorMetricas.__dataclass_fields__)
def test_cada_metrica_es_obligatoria(campo):
    datos = _datos()
    del datos[campo]
    with pytest.raises(TypeError):
        VectorMetricas.from_dict(datos)


@pytest.mark.parametrize("campo", VectorMetricas.__dataclass_fields__)
@pytest.mark.parametrize("valor,error", [
    (-0.01, ValueError), (1.01, ValueError), (float("nan"), ValueError),
    (float("inf"), ValueError), (-float("inf"), ValueError),
    (True, TypeError), ("0.5", TypeError), (None, TypeError),
])
def test_rechaza_metricas_invalidas_incluso_al_mutar(campo, valor, error):
    with pytest.raises(error, match=campo):
        VectorMetricas.from_dict(_datos() | {campo: valor})
    v = _vector_alto()
    with pytest.raises(error, match=campo):
        setattr(v, campo, valor)


def test_claves_desconocidas_no_se_ignoran():
    with pytest.raises(TypeError):
        VectorMetricas.from_dict(_datos() | {"r1": 0.5})


@pytest.mark.parametrize("valor,clase", [
    (0, "D"), (0.249, "D"), (0.25, "C"), (0.399, "C"),
    (0.40, "B"), (0.649, "B"), (0.65, "A"), (1, "A"),
])
def test_umbrales_exploratorios_sin_cambios(valor, clase):
    assert VectorMetricas(**_datos(valor)).clasificar().startswith(clase)
