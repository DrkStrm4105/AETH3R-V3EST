#!/usr/bin/env bash
# install_pre_merge_hook.sh — Instala el hook pre-merge-commit en el repositorio.
#
# Idempotente: si el hook ya está instalado y apunta al script correcto, no hace nada.
# Fail-closed: aborta si no puede escribir en .git/hooks/.
#
# Uso:
#   bash scripts/install_pre_merge_hook.sh
#
# Qué instala:
#   .git/hooks/pre-merge-commit → ejecuta scripts/pre_merge_backup.sh
#
# Esto hace que `git merge` ejecute el backup automáticamente antes de crear
# cualquier merge commit. Si el backup falla, el merge es abortado por git.
#
# Nota: los fast-forward merges no crean un merge commit y por tanto no
# disparan pre-merge-commit. Para forzar merge commit siempre: git merge --no-ff.
# El runbook documenta --no-ff como práctica recomendada para merges importantes.
#
# Runbook: docs/RUNBOOK_BLACKOUT_BACKUP.md §9
set -euo pipefail

REPO_DIR="$(git rev-parse --show-toplevel 2>/dev/null)" \
    || { echo "[install-hook] ERROR: no se encontró el repositorio git." >&2; exit 1; }

HOOKS_DIR="${REPO_DIR}/.git/hooks"
HOOK_FILE="${HOOKS_DIR}/pre-merge-commit"
HOOK_SOURCE="${REPO_DIR}/scripts/hooks/pre-merge-commit"

echo "[install-hook] Repositorio: ${REPO_DIR}"
echo "[install-hook] Instalando: ${HOOK_FILE}"

# Verificar que el script fuente existe
if [[ ! -f "${HOOK_SOURCE}" ]]; then
    echo "[install-hook] ERROR: script fuente no encontrado: ${HOOK_SOURCE}" >&2
    exit 1
fi

# Si ya existe y ya apunta al mismo contenido, no hacer nada
if [[ -f "${HOOK_FILE}" ]]; then
    if diff -q "${HOOK_FILE}" "${HOOK_SOURCE}" > /dev/null 2>&1; then
        echo "[install-hook] Hook ya instalado y actualizado. No se requiere accion."
        exit 0
    fi
    echo "[install-hook] Hook existente difiere del fuente — actualizando..."
fi

# Copiar e instalar
cp "${HOOK_SOURCE}" "${HOOK_FILE}"
chmod +x "${HOOK_FILE}"

echo "[install-hook] Hook instalado correctamente: ${HOOK_FILE}"
echo "[install-hook] Verificacion: git merge creará un backup antes de cada merge commit."
echo "[install-hook] Para merges importantes usar: git merge --no-ff <rama>"
