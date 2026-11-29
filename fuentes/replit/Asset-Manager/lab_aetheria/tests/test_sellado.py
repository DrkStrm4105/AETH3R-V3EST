"""Tests del módulo sellado.py (API v0.2 — basada en seed y falsador)."""

import pytest
from lab_aetheria.ambito import Ambito
from lab_aetheria.sellado import NivelSellado, Sello, persistir_sello_inicial


def _ambito_completo() -> Ambito:
    return Ambito(operadores=["M_off"], bases=[11, 13], dimension=3)


def _sello(nivel=NivelSellado.LAPIZ_TENUE, **kw) -> Sello:
    return Sello("S", "H", nivel=nivel, ambito=_ambito_completo(), persist=False, **kw)


# ─── NivelSellado ───

def test_nivel_sellado_valores():
    assert NivelSellado.LAPIZ_TENUE.value == "lápiz tenue"
    assert NivelSellado.TINTA_PROVISIONAL.value == "tinta provisional"
    assert NivelSellado.TINTA_FIRME.value == "tinta firme"
    assert NivelSellado.DEMOTADO.value == "demotado al cementerio"


# ─── Sello: creación ───

def test_sello_creacion_defaults():
    s = Sello(id="S-001", enunciado="Hipótesis de prueba", persist=False)
    assert s.id == "S-001"
    assert s.nivel == NivelSellado.LAPIZ_TENUE
    assert s.seed is None
    assert s.tiene_falsador_preregistrado is False
    assert s.falsador_disparado is False
    assert s.verificaciones == []


# ─── Promoción lápiz → provisional: requiere seed ───

def test_promover_lapiz_sin_seed_falla():
    s = _sello()
    assert s.promover() is False
    assert s.nivel == NivelSellado.LAPIZ_TENUE


def test_promover_lapiz_con_seed_ok():
    s = _sello(seed="rng-42")
    assert s.promover() is True
    assert s.nivel == NivelSellado.TINTA_PROVISIONAL


# ─── Promoción provisional → firme: requiere falsador preregistrado no disparado ───

def test_promover_provisional_a_firme_ok():
    s = _sello(
        nivel=NivelSellado.TINTA_PROVISIONAL,
        seed="rng-42",
        tiene_falsador_preregistrado=True,
    )
    assert s.promover() is True
    assert s.nivel == NivelSellado.TINTA_FIRME


def test_promover_provisional_sin_falsador_falla():
    s = _sello(nivel=NivelSellado.TINTA_PROVISIONAL, seed="rng-42")
    assert s.promover() is False
    assert s.nivel == NivelSellado.TINTA_PROVISIONAL


def test_promover_provisional_con_falsador_disparado_falla():
    s = _sello(
        nivel=NivelSellado.TINTA_PROVISIONAL,
        seed="rng-42",
        tiene_falsador_preregistrado=True,
        falsador_disparado=True,
    )
    assert s.promover() is False


def test_promover_provisional_sin_seed_no_llega_a_firme():
    # Regresión: un sello firme SIEMPRE debe tener seed (consistencia con auditoría).
    s = _sello(
        nivel=NivelSellado.TINTA_PROVISIONAL,
        tiene_falsador_preregistrado=True,
    )
    assert s.seed is None
    assert s.promover() is False
    assert s.nivel == NivelSellado.TINTA_PROVISIONAL


# ─── revisable_bajo ───

def test_revisable_bajo_lapiz_es_none():
    assert _sello().revisable_bajo is None


def test_revisable_bajo_provisional_es_lambda():
    assert _sello(nivel=NivelSellado.TINTA_PROVISIONAL).revisable_bajo == "Λ"


def test_revisable_bajo_firme_es_xi():
    assert _sello(nivel=NivelSellado.TINTA_FIRME).revisable_bajo == "Ξ"


# ─── Democión ───

def test_demotar_dispara_falsador():
    s = _sello(seed="rng-42")
    s.demotar("contraejemplo encontrado")
    assert s.nivel == NivelSellado.DEMOTADO
    assert s.falsador_disparado is True
    assert any("DEMOTADO" in v for v in s.verificaciones)


def test_demotar_desde_firme():
    s = _sello(
        nivel=NivelSellado.TINTA_FIRME,
        seed="rng-42",
        tiene_falsador_preregistrado=True,
    )
    s.demotar("nuevo contraejemplo")
    assert s.nivel == NivelSellado.DEMOTADO
    assert s.falsador_disparado is True


# ─── Historial ───

def test_historial_registra_cambios():
    s = _sello(seed="rng-42")
    s.promover()
    assert len(s.historial) == 1
    assert "tinta provisional" in s.historial[0]


# ─── Persistencia aislada (tmp_path) ───

def test_persistencia_aislada(tmp_path):
    s = Sello("S-P", "H", seed="rng-42", persist=True, archivos_lab=tmp_path)
    s.promover()
    mural = tmp_path / "mural_sellos.md"
    assert mural.exists()
    assert "S-P" in mural.read_text(encoding="utf-8")


def test_persistir_sello_inicial(tmp_path):
    s = Sello("S-I", "H", persist=True, archivos_lab=tmp_path)
    persistir_sello_inicial(s)
    assert (tmp_path / "mural_sellos.md").exists()
