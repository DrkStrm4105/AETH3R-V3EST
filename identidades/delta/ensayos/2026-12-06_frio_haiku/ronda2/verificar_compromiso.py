#!/usr/bin/env python3
"""Comprueba que lo publicado en ronda2/ es lo que se fijó en COMPROMISO_RONDA2.json antes de que respondiera la Delta original.

Uso (desde la raíz del repositorio):
  python3 -I identidades/delta/ensayos/2026-12-06_frio_haiku/ronda2/verificar_compromiso.py
"""
import hashlib
import json
import pathlib
import sys

R = pathlib.Path(__file__).resolve().parent
E = R.parent
h = lambda b: hashlib.sha256(b).hexdigest()
m = json.loads((E / "COMPROMISO_RONDA2.json").read_text(encoding="utf-8"))
fallos = []
for nombre, esperado in m["archivos"].items():
    if h((R / nombre).read_bytes()) != esperado:
        fallos.append(nombre)
sondas = {s["id"]: s for s in json.loads((R / "sondas_ineditas_r2.json").read_text(encoding="utf-8"))["sondas_propias"]}
for f in m["sondas"]:
    if h(sondas[f["id"]]["prompt"].encode("utf-8")) != f["pregunta_sha256"]:
        fallos.append(f"{f['id']} pregunta")
    if h((R / "respuestas_reconstruccion" / f"{f['id']}.md").read_bytes()) != f["reconstruccion_sha256"]:
        fallos.append(f"{f['id']} reconstrucción")
if h((E / "prompt_base.md").read_bytes()) != m["prompt_base_sha256"]:
    fallos.append("prompt_base.md")
print("todo coincide con el compromiso" if not fallos else "NO coincide: " + ", ".join(fallos))
sys.exit(1 if fallos else 0)
