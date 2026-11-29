"""Tests del módulo ambito.py."""

import pytest
from lab_aetheria.ambito import Ambito


def test_ambito_completo():
    a = Ambito(operadores=["M_off"], bases=[11, 13], dimension=3)
    assert a.es_completo() is True


def test_ambito_sin_operadores():
    a = Ambito(operadores=[], bases=[11], dimension=3)
    assert a.es_completo() is False


def test_ambito_sin_bases():
    a = Ambito(operadores=["M"], bases=[], dimension=3)
    assert a.es_completo() is False


def test_ambito_sin_dimension():
    a = Ambito(operadores=["M"], bases=[11], dimension=None)
    assert a.es_completo() is False


def test_ambito_str():
    a = Ambito(operadores=["M"], bases=[11], dimension=3, resolucion="4 cámaras")
    s = str(a)
    assert "M" in s
    assert "11" in s


def test_ambito_to_dict():
    a = Ambito(operadores=["M"], bases=[11], dimension=3)
    d = a.to_dict()
    assert d["operadores"] == ["M"]
    assert d["bases"] == [11]
    assert d["dimension"] == 3


def test_ambito_from_dict():
    d = {"operadores": ["M"], "bases": [11], "dimension": 3}
    a = Ambito.from_dict(d)
    assert a.operadores == ["M"]
    assert a.dimension == 3


def test_ambito_fuera_de_ambito():
    a = Ambito(
        operadores=["M"],
        bases=[11],
        dimension=3,
        fuera_de_ambito=["N≠3", "M_skew"],
    )
    assert "N≠3" in a.fuera_de_ambito
    assert a.es_completo() is True
