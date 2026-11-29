"""Tests del módulo axiomas.py."""

import pytest
from lab_aetheria import axiomas


def test_verificar_axiomas_todos_ok():
    r = axiomas.verificar_axiomas()
    assert set(r.keys()) == {"F1", "F2", "F3", "F4"}
    assert all(r.values())


def test_axioma_por_clave():
    assert "conservar" in axiomas.axioma("F3").lower()
    assert "ablación" in axiomas.axioma("F2").lower()


def test_axioma_clave_invalida():
    with pytest.raises(KeyError):
        axiomas.axioma("F9")


def test_diccionario_axiomas_completo():
    assert set(axiomas.AXIOMAS.keys()) == {"F1", "F2", "F3", "F4"}


def test_regla_0_presente():
    assert axiomas.REGLA_0
    assert "cifra empírica" in axiomas.REGLA_0


def test_regla_0_lab_aetheria_no_es_produccion():
    assert "NOT A PRODUCTION SYSTEM" in axiomas.REGLA_0_LAB_AETHERIA
