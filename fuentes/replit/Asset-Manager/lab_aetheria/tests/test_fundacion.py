"""Tests del módulo fundacion.py (Protocolo de Autocontención BR0 §5)."""

import pytest
from lab_aetheria.fundacion import fundar_lab, nombre_handoff, verificar_lab


def test_nombre_handoff():
    assert nombre_handoff("2026-06-04") == "HANDOFF_SESION_2026-06-04.md"


def test_fundar_crea_cinco_archivos(tmp_path):
    archivos = fundar_lab(tmp_path, fecha="2026-06-04")
    assert len(archivos) == 5
    assert all(p.exists() for p in archivos.values())


def test_verificar_lab_recien_fundado(tmp_path):
    fundar_lab(tmp_path, fecha="2026-06-04")
    r = verificar_lab(tmp_path)
    assert r["fundado"] is True
    assert r["faltantes"] == []
    assert r["secciones_faltantes"] == {}
    assert "HANDOFF_SESION_2026-06-04.md" in r["handoffs"]


def test_verificar_lab_vacio(tmp_path):
    r = verificar_lab(tmp_path)
    assert r["fundado"] is False
    assert len(r["faltantes"]) > 0


def test_fundar_no_sobrescribe_por_defecto(tmp_path):
    fundar_lab(tmp_path, fecha="2026-06-04")
    specs = tmp_path / "SPECS_aetheria.md"
    specs.write_text("CONTENIDO PERSONALIZADO", encoding="utf-8")
    fundar_lab(tmp_path, fecha="2026-06-04")
    assert specs.read_text(encoding="utf-8") == "CONTENIDO PERSONALIZADO"


def test_fundar_sobrescribe_si_se_pide(tmp_path):
    fundar_lab(tmp_path, fecha="2026-06-04")
    specs = tmp_path / "SPECS_aetheria.md"
    specs.write_text("VIEJO", encoding="utf-8")
    fundar_lab(tmp_path, fecha="2026-06-04", sobrescribir=True)
    assert specs.read_text(encoding="utf-8") != "VIEJO"


def test_specs_contiene_axiomas(tmp_path):
    fundar_lab(tmp_path, fecha="2026-06-04")
    specs = (tmp_path / "SPECS_aetheria.md").read_text(encoding="utf-8")
    assert "F.1" in specs and "F.4" in specs
    assert "Regla #0" in specs
