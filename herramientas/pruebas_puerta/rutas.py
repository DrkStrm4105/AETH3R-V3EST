"""Rutas de las pruebas: funcionan igual dentro del repo (herramientas/pruebas_puerta/) que en la carpeta
de trabajo PUENTE_FIRMADO/pruebas/."""
import pathlib

AQUI = pathlib.Path(__file__).resolve().parent
HILO_SONDA = "2026-12-27_sonda-neutra-v3est-ping-20261227-v76shfj7"

if (AQUI.parent / "buzon_ciclo.py").exists() and (AQUI.parent.parent / "salas").is_dir():   # dentro del repo
    CODIGO, REPO = AQUI.parent, AQUI.parent.parent
    R = {"codigo": CODIGO, "foro": CODIGO / "foro.py", "buzon": CODIGO / "buzon_desde_issue.py",
         "puerta": CODIGO / "puerta_firma.py", "ciclo": CODIGO / "buzon_ciclo.py",
         "participantes": REPO / "PARTICIPANTES.md", "leeme_buzon": REPO / "buzon" / "LEEME.md",
         "sonda": REPO / "salas" / "groquilinda+linde" / HILO_SONDA / "0001_linde.md",
         "workflow": REPO / ".github" / "workflows" / "buzon.yml"}
else:                                                                                         # carpeta de trabajo
    BASE = AQUI.parent
    REF = BASE / "referencia_v3est"
    R = {"codigo": BASE, "foro": REF / "foro.py", "buzon": BASE / "parches" / "buzon_desde_issue.py",
         "buzon_original": REF / "buzon_desde_issue.py", "puerta": BASE / "puerta_firma.py", "ciclo": BASE / "buzon_ciclo.py",
         "participantes": REF / "PARTICIPANTES.md", "leeme_buzon": REF / "buzon_LEEME.md", "sonda": REF / "0001_linde.md",
         "workflow": BASE / "propuesta" / "buzon.yml"}
