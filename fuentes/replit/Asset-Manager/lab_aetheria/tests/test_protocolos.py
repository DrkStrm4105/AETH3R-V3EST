"""Tests del módulo protocolos.py (API v0.2)."""

import pytest
from lab_aetheria.protocolos import (
    ActaSucesion,
    CementerioHipotesis,
    LocalizacionRegimen,
    Posibilidad,
    protocolo_pi,
    protocolo_pi_firma,
    protocolo_xi,
)


# ─── Π general (no-colapso) ───

def _posibilidades_par_impar():
    return [
        Posibilidad("par", "el número es par", lambda: 4),
        Posibilidad("impar", "el número es impar", lambda: 3),
    ]


def test_pi_colapso_disciplinado():
    r = protocolo_pi(_posibilidades_par_impar(), lambda x: x % 2 == 0)
    assert r["sobrevivientes"] == ["par"]
    assert r["estado"] == "COLAPSO DISCIPLINADO"


def test_pi_no_colapso_varias_vivas():
    r = protocolo_pi(_posibilidades_par_impar(), lambda x: x > 0)
    assert r["n_sobrevivientes"] == 2
    assert r["estado"] == "NO-COLAPSO"


def test_pi_colapso_total():
    r = protocolo_pi(_posibilidades_par_impar(), lambda x: x > 100)
    assert r["n_sobrevivientes"] == 0
    assert r["estado"] == "COLAPSO TOTAL"


def test_pi_requiere_dos_posibilidades():
    with pytest.raises(ValueError):
        protocolo_pi([Posibilidad("una", "sola", lambda: 1)], lambda x: True)


# ─── Π-firma (enriquecimiento) ───

def test_pi_firma_invariante():
    r = protocolo_pi_firma(lambda *a: 42, (1,), (1, 2, 3))
    assert r["sobrevive"] is True
    assert "INVARIANTE" in r["diagnostico"]


def test_pi_firma_proyeccion():
    r = protocolo_pi_firma(lambda *a: len(a), (1,), (1, 2, 3))
    assert r["sobrevive"] is False
    assert "PROYECCIÓN" in r["diagnostico"]


# ─── Σ Cementerio ───

def test_cementerio_archivar_retorna_id():
    c = CementerioHipotesis(persist=False)
    assert c.archivar("H1", "prueba D") == "D001"
    assert c.archivar("H2", "prueba D2") == "D002"


def test_cementerio_revisar_solape_lexico_real():
    c = CementerioHipotesis(persist=False)
    c.archivar("H_sin_rescate", "demotada", firma_rescate=None)
    c.archivar("H_rel", "demotada", firma_rescate="firma enriquecida cuatro camaras")
    c.archivar("H_irrel", "demotada", firma_rescate="operador M_skew distinto")
    candidatas = c.revisar_bajo_firma_nueva("ahora hay firma enriquecida con camaras")
    assert candidatas[0]["enunciado"] == "H_rel"
    assert candidatas[0]["relevancia"] > 0
    nombres = [c["enunciado"] for c in candidatas]
    assert "H_irrel" not in nombres
    assert "H_sin_rescate" not in nombres


def test_cementerio_persistencia_aislada(tmp_path):
    c = CementerioHipotesis(persist=True, archivos_lab=tmp_path)
    c.archivar("H", "D")
    assert (tmp_path / "CEMENTERIO_HIPOTESIS_aetheria.md").exists()


def test_cementerio_imprimir(capsys):
    c = CementerioHipotesis(persist=False)
    c.archivar("H", "D", leccion="lección X")
    c.imprimir_cementerio()
    salida = capsys.readouterr().out
    assert "CEMENTERIO" in salida
    assert "lección X" in salida


# ─── Λ Localización de régimen ───

def test_localizacion_regimen_cotas():
    loc = LocalizacionRegimen("|Atlas| = (p^3+1)/2", parametro="p")
    loc.observar(11, True)
    loc.observar(13, True)
    loc.observar(2, False)
    reg = loc.regimen_valido()
    assert reg["cota_inferior"] == 11
    assert reg["cota_superior"] == 13
    assert reg["regimen_contiguo"] is True


def test_localizacion_es_valida_en():
    loc = LocalizacionRegimen("afirmación", parametro="N")
    loc.observar(3, True)
    loc.observar(5, True)
    loc.observar(2, False)
    assert loc.es_valida_en(3) is True   # observado
    assert loc.es_valida_en(4) is True   # extrapolado dentro de cotas
    assert loc.es_valida_en(2) is False  # observado inválido
    assert loc.es_valida_en(99) is False # fuera de cotas


def test_localizacion_sin_validos():
    loc = LocalizacionRegimen("nunca válida", parametro="p")
    loc.observar(2, False)
    reg = loc.regimen_valido()
    assert reg["cota_inferior"] is None
    assert loc.es_valida_en(2) is False


# ─── Ξ Cambio de objeto ───

def test_xi_genera_acta():
    acta = protocolo_xi(
        "atlas-antipodal",
        "¿cuántas clases bajo M_off?",
        "¿qué operadores preservan la estructura antipodal?",
        "el conteo quedó cerrado; la pregunta viva es sobre operadores",
        herencia=["S-001 en tinta firme"],
    )
    assert isinstance(acta, ActaSucesion)
    assert acta.proyecto_sucesor == "atlas-antipodal-v2"
    assert "Ξ" in acta.texto()
    assert "S-001" in acta.texto()


def test_xi_rechaza_pregunta_identica():
    with pytest.raises(ValueError):
        protocolo_xi("p", "misma pregunta", "misma pregunta", "razón")


def test_xi_sucesor_explicito():
    acta = protocolo_xi(
        "p1", "preg a", "preg b", "razón", proyecto_sucesor="proyecto-nuevo"
    )
    assert acta.proyecto_sucesor == "proyecto-nuevo"
