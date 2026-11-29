"""Tests del módulo auditoria.py (API v0.2)."""

import pytest
from lab_aetheria.ambito import Ambito
from lab_aetheria.auditoria import auditar_sello, auditoria_retroactiva_completa
from lab_aetheria.sellado import NivelSellado, Sello


def _sello_firme() -> Sello:
    a = Ambito(operadores=["M"], bases=[11, 13], dimension=3)
    return Sello(
        "S-F", "H firme", nivel=NivelSellado.TINTA_FIRME, ambito=a,
        seed="rng-42", tiene_falsador_preregistrado=True, persist=False,
    )


def _sello_lapiz() -> Sello:
    a = Ambito(operadores=["M"], bases=[11], dimension=3)
    return Sello("S-L", "H lápiz", ambito=a, persist=False)


def _sello_demotado() -> Sello:
    a = Ambito(operadores=["M"], bases=[11], dimension=3)
    return Sello(
        "S-D", "H demotada", nivel=NivelSellado.DEMOTADO, ambito=a,
        falsador_disparado=True, persist=False,
    )


# ─── auditar_sello ───

def test_auditar_sello_firme_correcto():
    r = auditar_sello(_sello_firme())
    assert r["nivel_correcto"] is True
    assert r["sello_id"] == "S-F"
    assert r["revisable_bajo"] == "Ξ"


def test_auditar_sello_lapiz_correcto():
    r = auditar_sello(_sello_lapiz())
    assert r["nivel_correcto"] is True
    assert r["seed_declarada"] is False


def test_auditar_sello_demotado():
    r = auditar_sello(_sello_demotado())
    assert r["nivel_actual"] == "demotado al cementerio"


def test_auditar_provisional_sin_seed_inconsistente():
    a = Ambito(operadores=["M"], bases=[11], dimension=3)
    s = Sello("S-P", "H", nivel=NivelSellado.TINTA_PROVISIONAL, ambito=a, persist=False)
    r = auditar_sello(s)
    assert r["nivel_correcto"] is False
    assert "seed" in r["razon_nivel"]


def test_auditar_firme_sin_falsador_inconsistente():
    a = Ambito(operadores=["M"], bases=[11], dimension=3)
    s = Sello(
        "S-X", "H", nivel=NivelSellado.TINTA_FIRME, ambito=a,
        seed="rng-42", tiene_falsador_preregistrado=False, persist=False,
    )
    r = auditar_sello(s)
    assert r["nivel_correcto"] is False


def test_auditar_sello_campos_requeridos():
    r = auditar_sello(_sello_lapiz())
    for campo in [
        "sello_id", "nivel_actual", "nivel_correcto", "ambito_validez",
        "protocolo_descubrimiento", "reapareceria_protocolo_actual",
        "seed_declarada", "tiene_falsador_preregistrado", "falsador_disparado",
        "revisable_bajo",
    ]:
        assert campo in r


# ─── auditoria_retroactiva_completa ───

def test_auditoria_retroactiva_lista_vacia():
    assert auditoria_retroactiva_completa([])["n_total"] == 0


def test_auditoria_retroactiva_con_sellos():
    r = auditoria_retroactiva_completa([_sello_firme(), _sello_lapiz(), _sello_demotado()])
    assert r["n_total"] == 3
    assert len(r["matriz"]["Demotado"]) == 1


def test_auditoria_retroactiva_veredicto():
    r = auditoria_retroactiva_completa([_sello_firme(), _sello_lapiz()])
    assert len(r["veredicto_omega_meta_4"]) > 0
