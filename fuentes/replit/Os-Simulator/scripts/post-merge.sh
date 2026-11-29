#!/bin/bash
# Reconciliacion post-merge para AETH3R-OS.
# Se ejecuta automaticamente tras mergear una task. Debe ser idempotente,
# no-interactivo y rapido (corre mientras el usuario espera).
set -e

echo "[post-merge] npm install (deps Node: frontend React/Vite + servidor Express)..."
npm install --no-audit --no-fund

# Python: NO se corre `uv sync` a proposito.
# El python3 de este entorno es el de Nix (sys.executable en /nix/store, SIN .venv).
# Las deps Python las provee el entorno Nix/Replit, no un venv de uv. Verificado con
# `uv sync --dry-run`: intentaria instalar TODO desde cero (incl. torch cpu, cientos
# de MB) en un .venv que python3 ni siquiera usaria -> lento (timeout) e inutil.
# Si en el futuro un merge anade una dep Python, gestionarla via el package manager
# de Replit, no desde aqui.
echo "[post-merge] Python: gestionado por el entorno Nix/Replit (uv sync omitido a proposito)."

# Instalar (o actualizar) el hook pre-merge-commit para el backup automatico.
# Idempotente: si ya está instalado y actualizado, no hace nada.
echo "[post-merge] Instalando/actualizando hook pre-merge-commit..."
bash "$(dirname "$0")/install_pre_merge_hook.sh"

echo "[post-merge] OK."
