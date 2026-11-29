#!/usr/bin/env python3
"""
upload_backup_to_gcs.py — Sube los artefactos de backup a Google Cloud Storage.

Lee la credencial de service account desde la variable de entorno
GOOGLE_APPLICATION_CREDENTIALS_JSON (JSON completo, nunca en archivo).
Si la variable no está definida, aborta con error explícito.

El bucket de destino debe existir previamente. Este script NO intenta crearlo:
si el bucket no es accesible (no existe, sin permisos) aborta con error claro.
Solo requiere roles/storage.objectCreator sobre el bucket configurado.

Disciplina fail-closed: cualquier fallo de autenticación o subida aborta
con sys.exit(1). No hay reintentos silenciosos.

Uso:
    python3 scripts/upload_backup_to_gcs.py --backup-dir ./backup_blackout_<ts> \
        [--bucket NOMBRE_BUCKET] [--prefix PREFIJO/]

Por defecto el bucket es: aetheria-core-500100-backups
Por defecto el prefijo es: blackout/

Prerrequisito: el bucket debe existir y la SA debe tener
roles/storage.objectCreator (o superior) sobre él.
Ver docs/L0_GCS_BRIDGE.md §5 para configurar el permiso mínimo.
"""

import argparse
import json
import os
import sys

from google.cloud import storage
from google.oauth2 import service_account

# ---------------------------------------------------------------------------
# Configuración
# ---------------------------------------------------------------------------

DEFAULT_BUCKET = "aetheria-core-500100-backups"
DEFAULT_PREFIX = "blackout/"

# Artefactos que deben subirse
REQUIRED_ARTEFACTS = [
    "aeth3r_db.dump",
    "aeth3r_repo.bundle",
    "secrets_manifest.json",
    "secrets_manifest.txt",
    "SHA256SUMS",
    "INDICE_BACKUP.txt",
]


def die(msg: str) -> None:
    print(f"\n[GCS-UPLOAD] ERROR FATAL: {msg}", file=sys.stderr)
    sys.exit(1)


def log(msg: str) -> None:
    print(f"[GCS-UPLOAD] {msg}")


# ---------------------------------------------------------------------------
# Autenticación
# ---------------------------------------------------------------------------

def cargar_credenciales() -> service_account.Credentials:
    """
    Carga la service account desde GOOGLE_APPLICATION_CREDENTIALS_JSON.
    Aborta si la variable está ausente, vacía o no es JSON válido.
    """
    creds_json = os.environ.get("GOOGLE_APPLICATION_CREDENTIALS_JSON", "").strip()
    if not creds_json:
        die(
            "GOOGLE_APPLICATION_CREDENTIALS_JSON no está definida o está vacía.\n"
            "Configura el Secret en Replit con el JSON completo de la service account.\n"
            "Ver docs/L0_GCS_BRIDGE.md para instrucciones de configuración."
        )
    try:
        info = json.loads(creds_json)
    except json.JSONDecodeError as exc:
        die(
            f"GOOGLE_APPLICATION_CREDENTIALS_JSON no es JSON válido: {exc}\n"
            "Verificar que el valor del Secret no está truncado ni corrupto."
        )

    # Scope mínimo: solo lectura/escritura de objetos, no gestión de buckets.
    # Compatible con roles/storage.objectCreator sobre el bucket de destino.
    scopes = ["https://www.googleapis.com/auth/devstorage.read_write"]
    try:
        creds = service_account.Credentials.from_service_account_info(info, scopes=scopes)
    except Exception as exc:  # noqa: BLE001
        die(f"No se pudo construir la service account desde el JSON: {exc}")

    log(f"Credencial cargada: {info.get('client_email', 'desconocido')}")
    return creds


# ---------------------------------------------------------------------------
# Subida
# ---------------------------------------------------------------------------

def subir_directorio(backup_dir: str, bucket_name: str, prefix: str,
                     creds: service_account.Credentials) -> list[str]:
    """
    Sube todos los artefactos del directorio de backup a un bucket GCS
    pre-existente. Aborta si el directorio o algún artefacto no existe,
    o si cualquier subida falla.

    No intenta crear ni listar el bucket: solo escribe objetos.
    Requiere roles/storage.objectCreator sobre el bucket.

    Devuelve la lista de URIs gs:// subidas.
    """
    # Verificar que el directorio de backup existe
    if not os.path.isdir(backup_dir):
        die(f"El directorio de backup '{backup_dir}' no existe.")

    # Verificar que todos los artefactos obligatorios están presentes antes
    # de iniciar cualquier subida (fallo temprano, sin artefactos parciales en GCS)
    for nombre in REQUIRED_ARTEFACTS:
        ruta = os.path.join(backup_dir, nombre)
        if not os.path.isfile(ruta):
            die(
                f"Artefacto obligatorio ausente: {ruta}\n"
                "Ejecuta primero scripts/blackout_backup.py para generar el backup."
            )

    # Cliente GCS con las credenciales mínimas
    try:
        client = storage.Client(credentials=creds, project=None)
    except Exception as exc:  # noqa: BLE001
        die(f"No se pudo crear el cliente GCS: {exc}")

    # Referencia local al bucket — no hace llamadas de red en este punto.
    # Si el bucket no existe o los permisos son insuficientes, el error
    # se produce en la primera subida de objeto (comportamiento intencional:
    # no requerimos storage.buckets.get, solo storage.objects.create).
    bucket = client.bucket(bucket_name)

    # Subir cada artefacto
    uris_subidas = []
    timestamp_dir = os.path.basename(backup_dir.rstrip("/"))

    for nombre in REQUIRED_ARTEFACTS:
        ruta_local = os.path.join(backup_dir, nombre)
        blob_name = f"{prefix.rstrip('/')}/{timestamp_dir}/{nombre}"
        size_bytes = os.path.getsize(ruta_local)
        log(f"Subiendo: {nombre} ({size_bytes} bytes) → gs://{bucket_name}/{blob_name}")
        try:
            blob = bucket.blob(blob_name)
            # Generation-match zero means "create only": GCS rejects the write
            # atomically if this object name already exists, preventing a
            # timestamp collision or retry from silently replacing a backup.
            blob.upload_from_filename(ruta_local, if_generation_match=0)
            uri = f"gs://{bucket_name}/{blob_name}"
            log(f"  OK: {uri}")
            uris_subidas.append(uri)
        except Exception as exc:  # noqa: BLE001
            if getattr(exc, "code", None) == 412:
                die(
                    f"El objeto de destino ya existe: gs://{bucket_name}/{blob_name}. "
                    "No se sobrescribió. Usa un nombre de backup o prefijo nuevo."
                )
            die(
                f"Fallo al subir '{nombre}' a gs://{bucket_name}/{blob_name}: {exc}\n"
                "Posibles causas: bucket no existe, permisos insuficientes, "
                "credencial inválida o error de red.\n"
                "Ver docs/L0_GCS_BRIDGE.md §5 para configurar roles/storage.objectCreator."
            )

    return uris_subidas


# ---------------------------------------------------------------------------
# Punto de entrada
# ---------------------------------------------------------------------------

def main() -> None:
    parser = argparse.ArgumentParser(
        description="Sube artefactos de backup a un bucket GCS pre-existente."
    )
    parser.add_argument(
        "--backup-dir",
        required=True,
        help="Directorio local con los artefactos generados por blackout_backup.py",
    )
    parser.add_argument(
        "--bucket",
        default=DEFAULT_BUCKET,
        help=(
            f"Nombre del bucket GCS de destino (por defecto: {DEFAULT_BUCKET}). "
            "El bucket debe existir previamente."
        ),
    )
    parser.add_argument(
        "--prefix",
        default=DEFAULT_PREFIX,
        help=f"Prefijo de ruta dentro del bucket (por defecto: {DEFAULT_PREFIX})",
    )
    args = parser.parse_args()

    log("Iniciando subida de artefactos de backup a GCS...")
    log(f"Directorio local: {args.backup_dir}")
    log(f"Destino: gs://{args.bucket}/{args.prefix.rstrip('/')}/...")

    creds = cargar_credenciales()
    uris = subir_directorio(args.backup_dir, args.bucket, args.prefix, creds)

    log("")
    log(f"Subida completada: {len(uris)} artefactos subidos.")
    for uri in uris:
        log(f"  {uri}")
    log("")
    log("ADVERTENCIA: los artefactos contienen datos sensibles.")
    log("Verificar que el bucket tiene cifrado en reposo y acceso restringido.")
    log("Ver docs/L0_GCS_BRIDGE.md §5 (recomendación de seguridad).")


if __name__ == "__main__":
    main()
