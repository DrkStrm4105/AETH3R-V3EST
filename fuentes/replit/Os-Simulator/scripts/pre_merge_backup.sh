#!/usr/bin/env bash
# pre_merge_backup.sh — Backup automatico pre-merge para AETH3R-OS.
#
# Ejecuta blackout_backup.py (fail-closed) y, si GOOGLE_APPLICATION_CREDENTIALS_JSON
# está definido, sube los artefactos a GCS con upload_backup_to_gcs.py.
#
# Disciplina fail-closed: cualquier fallo aborta con exit 1.
# No hay fallbacks silenciosos. Un merge no debe continuar si el backup falla.
#
# Uso directo:
#   bash scripts/pre_merge_backup.sh [--keep-local N]
#
# Uso desde CI o pre-merge hook:
#   bash scripts/pre_merge_backup.sh && git merge <rama>
#
# Variables de entorno relevantes:
#   DATABASE_URL                        — obligatoria para pg_dump
#   GOOGLE_APPLICATION_CREDENTIALS_JSON — opcional; si está, activa la subida a GCS
#   BLACKOUT_BUCKET                     — nombre del bucket GCS (por defecto: aetheria-core-500100-backups)
#   BLACKOUT_PREFIX                     — prefijo en el bucket     (por defecto: blackout/)
#   BLACKOUT_KEEP_LOCAL                 — cuántos directorios locales retener tras subida a GCS (por defecto: 2)
#                                         0 = conservar todos; solo aplica tras subida GCS exitosa.
#
# Runbook completo: docs/RUNBOOK_BLACKOUT_BACKUP.md
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_DIR="$(cd "${SCRIPT_DIR}/.." && pwd)"

# ---------------------------------------------------------------------------
# Funciones de log
# ---------------------------------------------------------------------------

log()  { echo "[PRE-MERGE-BACKUP] $*"; }
die()  { echo "[PRE-MERGE-BACKUP] ERROR FATAL: $*" >&2; exit 1; }

# ---------------------------------------------------------------------------
# 0. Parseo de argumentos
# ---------------------------------------------------------------------------

# BLACKOUT_KEEP_LOCAL: cuántos directorios locales backup_blackout_* conservar
# tras una subida GCS exitosa. 0 = no limpiar nada. Por defecto: 2.
KEEP_LOCAL="${BLACKOUT_KEEP_LOCAL:-2}"

while [[ $# -gt 0 ]]; do
    case "$1" in
        --keep-local)
            [[ -n "${2:-}" ]] || die "--keep-local requiere un argumento numérico."
            KEEP_LOCAL="$2"
            shift 2
            ;;
        --keep-local=*)
            KEEP_LOCAL="${1#*=}"
            shift
            ;;
        *)
            die "Argumento desconocido: $1. Uso: $0 [--keep-local N]"
            ;;
    esac
done

# Validar que KEEP_LOCAL es un entero no negativo
if ! [[ "${KEEP_LOCAL}" =~ ^[0-9]+$ ]]; then
    die "--keep-local / BLACKOUT_KEEP_LOCAL debe ser un entero no negativo (recibido: '${KEEP_LOCAL}')."
fi

# ---------------------------------------------------------------------------
# 1. Verificar que DATABASE_URL está presente (fail-closed temprano)
# ---------------------------------------------------------------------------

if [[ -z "${DATABASE_URL:-}" ]]; then
    die "DATABASE_URL no está definida. El backup de PostgreSQL no puede ejecutarse."
fi

# ---------------------------------------------------------------------------
# 2. Generar el backup local
# ---------------------------------------------------------------------------

TIMESTAMP="$(date -u +"%Y%m%dT%H%M%SZ")"
BACKUP_DIR="${REPO_DIR}/backup_blackout_${TIMESTAMP}"

log "Iniciando backup pre-merge — ${TIMESTAMP}"
log "Directorio de salida: ${BACKUP_DIR}"

python3 "${SCRIPT_DIR}/blackout_backup.py" --output-dir "${BACKUP_DIR}" \
    || die "blackout_backup.py terminó con error. Backup ABORTADO."

log "Backup local completado: ${BACKUP_DIR}"

# ---------------------------------------------------------------------------
# 3. Subir a GCS (opcional; solo si la credencial está disponible)
# ---------------------------------------------------------------------------

if [[ -z "${GOOGLE_APPLICATION_CREDENTIALS_JSON:-}" ]]; then
    log ""
    log "AVISO: GOOGLE_APPLICATION_CREDENTIALS_JSON no está definida."
    log "La subida a GCS se omite. Los artefactos están SOLO en el entorno local."
    log "Para activar la subida remota, configura el Secret en Replit."
    log "Ver docs/RUNBOOK_BLACKOUT_BACKUP.md §9 (Automatización pre-merge)."
    log ""
    log "Backup local listo. Artefactos en: ${BACKUP_DIR}"
    exit 0
fi

BUCKET="${BLACKOUT_BUCKET:-aetheria-core-500100-backups}"
PREFIX="${BLACKOUT_PREFIX:-blackout/}"

log "GOOGLE_APPLICATION_CREDENTIALS_JSON detectada — iniciando subida a GCS..."
log "Destino: gs://${BUCKET}/${PREFIX}"

python3 "${SCRIPT_DIR}/upload_backup_to_gcs.py" \
    --backup-dir "${BACKUP_DIR}" \
    --bucket     "${BUCKET}" \
    --prefix     "${PREFIX}" \
    || die "upload_backup_to_gcs.py terminó con error. Backup en GCS ABORTADO."

log ""
log "Backup pre-merge completado con exito."
log "  Local : ${BACKUP_DIR}"
log "  Remoto: gs://${BUCKET}/${PREFIX}$(basename "${BACKUP_DIR}")/"
log ""

# ---------------------------------------------------------------------------
# 4. Limpieza de directorios locales antiguos (solo tras GCS exitosa)
# ---------------------------------------------------------------------------
# KEEP_LOCAL=0 significa "conservar todos, sin limpiar".

if [[ "${KEEP_LOCAL}" -eq 0 ]]; then
    log "BLACKOUT_KEEP_LOCAL=0 — se conservan todos los directorios locales."
else
    # Listar directorios backup_blackout_* ordenados de más antiguo a más reciente.
    # mapfile requiere bash 4+; usamos un array con process substitution (compatible bash 3+).
    backup_dirs=()
    while IFS= read -r d; do
        backup_dirs+=("$d")
    done < <(find "${REPO_DIR}" -maxdepth 1 -type d -name 'backup_blackout_*' | sort)

    total="${#backup_dirs[@]}"
    to_delete=$(( total - KEEP_LOCAL ))

    if [[ "${to_delete}" -le 0 ]]; then
        log "Retención local: ${total} directorio(s) encontrado(s) — por debajo del límite de ${KEEP_LOCAL}. Nada que borrar."
    else
        log "Retención local: ${total} directorio(s) encontrado(s) — eliminando los ${to_delete} más antiguo(s) (keep-local=${KEEP_LOCAL})."
        for (( i=0; i<to_delete; i++ )); do
            old_dir="${backup_dirs[$i]}"
            log "  Eliminando: ${old_dir}"
            rm -rf "${old_dir}"
        done
        log "Limpieza completada. Directorios locales restantes: ${KEEP_LOCAL}."
    fi
fi

log "El merge puede continuar."
