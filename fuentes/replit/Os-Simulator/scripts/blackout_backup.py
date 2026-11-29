#!/usr/bin/env python3
"""
blackout_backup.py — Script de backup ante blackout masivo (BLACKOUT-Φ-001).

Genera en un directorio de salida:
  1. dump PostgreSQL completo (pg_dump).
  2. bundle git con historia completa (git bundle).
  3. manifiesto de secretos: SOLO nombres y propósito — NUNCA valores.

Disciplina fail-closed: el script aborta explícito si falta pg_dump,
DATABASE_URL o el repositorio git. No hay fallbacks silenciosos.

Uso:
    python3 scripts/blackout_backup.py [--output-dir DIRECTORIO]

Por defecto el directorio de salida es: ./backup_blackout_<timestamp>

Runbook completo: docs/RUNBOOK_BLACKOUT_BACKUP.md
"""

import argparse
import datetime
import hashlib
import os
import shutil
import subprocess
import sys
import json

# ---------------------------------------------------------------------------
# Manifiesto de secretos/variables de entorno — SOLO nombres y propósito.
# Añadir aquí cualquier variable nueva que sea imprescindible para operar.
# NUNCA incluir valores: este archivo puede versionarse sin riesgo.
# ---------------------------------------------------------------------------
SECRETS_MANIFEST = [
    {
        "nombre": "DATABASE_URL",
        "proposito": (
            "Cadena de conexión PostgreSQL principal. "
            "Necesaria para iniciar el backend Flask y para este mismo script de backup."
        ),
        "obligatoria": True,
    },
    {
        "nombre": "SESSION_SECRET",
        "proposito": (
            "Clave de firmado de sesiones HTTP (Express/Flask). "
            "Sin ella las sesiones de usuario son inválidas tras el restore."
        ),
        "obligatoria": True,
    },
    {
        "nombre": "AI_INTEGRATIONS_OPENAI_API_KEY",
        "proposito": (
            "API key de OpenAI (GPT-4o). "
            "Requerida para el gateway Multi-AI (GENESIS-LM)."
        ),
        "obligatoria": False,
    },
    {
        "nombre": "AI_INTEGRATIONS_OPENAI_BASE_URL",
        "proposito": (
            "URL base de la API OpenAI (override de endpoint). "
            "Necesaria si se usa un proxy o endpoint alternativo."
        ),
        "obligatoria": False,
    },
    {
        "nombre": "AI_INTEGRATIONS_GEMINI_API_KEY",
        "proposito": (
            "API key de Google Gemini (2.0 Flash). "
            "Requerida para el gateway Multi-AI (GENESIS-LM)."
        ),
        "obligatoria": False,
    },
    {
        "nombre": "AI_INTEGRATIONS_GEMINI_BASE_URL",
        "proposito": (
            "URL base de la API Gemini (override de endpoint)."
        ),
        "obligatoria": False,
    },
    {
        "nombre": "AI_INTEGRATIONS_OPENROUTER_API_KEY",
        "proposito": (
            "API key de OpenRouter (DeepSeek V3, Grok-3). "
            "Requerida para el gateway Multi-AI (GENESIS-LM)."
        ),
        "obligatoria": False,
    },
    {
        "nombre": "AI_INTEGRATIONS_OPENROUTER_BASE_URL",
        "proposito": (
            "URL base de la API OpenRouter (override de endpoint)."
        ),
        "obligatoria": False,
    },
]


def die(msg: str) -> None:
    """Aborta de forma explícita con un mensaje de error claro."""
    print(f"\n[BLACKOUT-BACKUP] ERROR FATAL: {msg}", file=sys.stderr)
    print("[BLACKOUT-BACKUP] Backup ABORTADO. No se generaron artefactos parciales.", file=sys.stderr)
    sys.exit(1)


def log(msg: str) -> None:
    print(f"[BLACKOUT-BACKUP] {msg}")


# ---------------------------------------------------------------------------
# Verificaciones previas (fail-closed)
# ---------------------------------------------------------------------------

def verificar_pg_dump() -> str:
    """Devuelve la ruta de pg_dump o aborta."""
    ruta = shutil.which("pg_dump")
    if ruta is None:
        die(
            "pg_dump no encontrado en PATH. "
            "Instala postgresql-client antes de ejecutar este script."
        )
    log(f"pg_dump encontrado en: {ruta}")
    return ruta


def verificar_pg_restore() -> str:
    """
    Devuelve la ruta de pg_restore o aborta.

    pg_restore es obligatorio: sin él no podemos verificar la integridad del
    dump recién generado (pg_restore --list). No se genera ningún artefacto
    si no está disponible.
    """
    ruta = shutil.which("pg_restore")
    if ruta is None:
        die(
            "pg_restore no encontrado en PATH. "
            "Instala postgresql-client antes de ejecutar este script. "
            "pg_restore es necesario para verificar la integridad del dump tras la generacion."
        )
    log(f"pg_restore encontrado en: {ruta}")
    return ruta


def verificar_directorio_salida(output_dir: str) -> None:
    """
    Garantiza que output_dir no existe o está completamente vacío.

    Previene que limpiar_y_abortar elimine datos preexistentes en caso de fallo:
    si el directorio ya tiene contenido antes de esta ejecucion, ese contenido
    no pertenece a este script y no debe borrarse.
    """
    if os.path.exists(output_dir):
        contenido = os.listdir(output_dir)
        if contenido:
            die(
                f"El directorio de salida '{output_dir}' ya existe y no esta vacio "
                f"({len(contenido)} entrada(s) encontradas). "
                "Especifica un directorio nuevo o vacio para evitar mezclar o borrar "
                "artefactos preexistentes. "
                "Sugerencia: omite --output-dir para usar el nombre con timestamp automatico."
            )
        log(f"Directorio de salida ya existe y esta vacio; se usara: {output_dir}")


def verificar_database_url() -> str:
    """Devuelve DATABASE_URL o aborta."""
    url = os.environ.get("DATABASE_URL", "").strip()
    if not url:
        die(
            "La variable de entorno DATABASE_URL no está definida o está vacía. "
            "Sin ella no es posible generar el dump de PostgreSQL."
        )
    # No loguear el valor nunca.
    log("DATABASE_URL presente (valor oculto por seguridad).")
    return url


def verificar_repo_git(repo_dir: str) -> None:
    """Verifica que el directorio es un repositorio git válido o aborta."""
    resultado = subprocess.run(
        ["git", "-C", repo_dir, "rev-parse", "--is-inside-work-tree"],
        capture_output=True,
        text=True,
    )
    if resultado.returncode != 0:
        die(
            f"El directorio '{repo_dir}' no es un repositorio git válido. "
            "El bundle no puede generarse."
        )
    log(f"Repositorio git verificado en: {repo_dir}")


# ---------------------------------------------------------------------------
# Pasos de backup
# ---------------------------------------------------------------------------

def backup_postgres(pg_dump_bin: str, database_url: str, output_dir: str) -> str:
    """Ejecuta pg_dump y guarda el dump en output_dir. Devuelve la ruta del archivo."""
    archivo = os.path.join(output_dir, "aeth3r_db.dump")
    log("Iniciando dump de PostgreSQL (formato custom, comprimido)...")
    resultado = subprocess.run(
        [pg_dump_bin, "--format=custom", "--no-password", f"--file={archivo}", database_url],
        capture_output=True,
        text=True,
    )
    if resultado.returncode != 0:
        # pg_dump puede emitir warnings a stderr aunque tenga éxito; usamos returncode.
        die(
            f"pg_dump terminó con código {resultado.returncode}.\n"
            f"Stderr: {resultado.stderr.strip()}"
        )
    size_kb = os.path.getsize(archivo) // 1024
    log(f"Dump PostgreSQL generado: {archivo} ({size_kb} KB)")
    return archivo


def backup_git_bundle(repo_dir: str, output_dir: str) -> str:
    """Genera un bundle git con TODA la historia. Devuelve la ruta del archivo."""
    archivo = os.path.join(output_dir, "aeth3r_repo.bundle")
    log("Generando bundle git con historia completa...")
    resultado = subprocess.run(
        ["git", "-C", repo_dir, "bundle", "create", archivo, "--all"],
        capture_output=True,
        text=True,
    )
    if resultado.returncode != 0:
        die(
            f"git bundle terminó con código {resultado.returncode}.\n"
            f"Stderr: {resultado.stderr.strip()}"
        )
    size_mb = os.path.getsize(archivo) // (1024 * 1024)
    log(f"Bundle git generado: {archivo} ({size_mb} MB)")
    return archivo


def backup_secrets_manifest(output_dir: str) -> str:
    """
    Escribe el manifiesto de secretos (solo nombres y propósito) en JSON y en texto.
    NUNCA escribe valores. Devuelve la ruta del archivo de texto.
    """
    archivo_json = os.path.join(output_dir, "secrets_manifest.json")
    archivo_txt = os.path.join(output_dir, "secrets_manifest.txt")

    # JSON (legible por herramientas)
    with open(archivo_json, "w", encoding="utf-8") as f:
        json.dump(
            {
                "advertencia": (
                    "Este archivo contiene SOLO nombres y propositos. "
                    "NUNCA contiene valores de secretos. "
                    "Consultar el runbook: docs/RUNBOOK_BLACKOUT_BACKUP.md"
                ),
                "secretos": SECRETS_MANIFEST,
            },
            f,
            ensure_ascii=False,
            indent=2,
        )

    # Texto plano (legible por humanos sin herramientas)
    with open(archivo_txt, "w", encoding="utf-8") as f:
        f.write("MANIFIESTO DE SECRETOS — AETH3R-OS\n")
        f.write("ADVERTENCIA: solo nombres y proposito. Ningun valor.\n")
        f.write("Runbook: docs/RUNBOOK_BLACKOUT_BACKUP.md\n")
        f.write("=" * 60 + "\n\n")
        for s in SECRETS_MANIFEST:
            obligatoria = "OBLIGATORIA" if s["obligatoria"] else "opcional"
            f.write(f"Nombre    : {s['nombre']}\n")
            f.write(f"Proposito : {s['proposito']}\n")
            f.write(f"Estado    : {obligatoria}\n")
            f.write("-" * 40 + "\n")

    log(f"Manifiesto de secretos generado: {archivo_txt}")
    return archivo_txt


def limpiar_y_abortar(output_dir: str, msg: str) -> None:
    """Elimina el directorio de salida incompleto y aborta con error explícito."""
    log(f"Eliminando directorio de salida incompleto: {output_dir}")
    try:
        shutil.rmtree(output_dir)
        log("Directorio eliminado correctamente.")
    except Exception as exc:
        log(f"Advertencia: no se pudo eliminar '{output_dir}': {exc}")
    die(msg)


def verificar_integridad_dump(pg_restore_bin: str, dump_path: str, output_dir: str) -> None:
    """
    Verifica que el dump PostgreSQL recién generado es legible ejecutando
    pg_restore --list sobre él.

    pg_restore_bin se obtiene de la verificacion previa en main() (siempre
    disponible cuando se llega aqui). Si falla, limpia output_dir y aborta.
    """
    log("Verificando integridad del dump con pg_restore --list...")
    resultado = subprocess.run(
        [pg_restore_bin, "--list", dump_path],
        capture_output=True,
        text=True,
    )
    if resultado.returncode != 0:
        limpiar_y_abortar(
            output_dir,
            f"pg_restore --list fallo sobre el dump generado — el dump puede estar corrupto.\n"
            f"Archivo: {dump_path}\n"
            f"Stderr: {resultado.stderr.strip()}"
        )
    log("Integridad del dump PostgreSQL verificada correctamente.")


def _encontrar_offset_packfile(fh) -> "int | None":
    """
    Parsea el encabezado de texto de un bundle git linea a linea y devuelve
    el offset de bytes donde comienza el packfile.

    Formato del encabezado de un bundle:
        # v2 git bundle\\n   o   # v3 git bundle\\n   (linea de firma)
        @capability\\n                                (solo v3, opcional)
        -<sha1> <comentario>\\n                       (prerequisitos, opcional)
        <sha1> <nombre_ref>\\n                        (referencias)
        \\n                                           (linea en blanco: fin del encabezado)
        <packfile binario>                            (comienza aqui)

    El offset correcto es el byte inmediatamente posterior a la linea en blanco.
    Parsear linea a linea evita falsos positivos: los nombres de ref pueden
    contener la cadena 'PACK', y una busqueda de bytes encontraria esa subcadena
    dentro de una linea de ref en lugar del verdadero inicio del packfile.

    Devuelve None si el archivo termina sin encontrar el terminador del encabezado
    (archivo truncado antes del packfile).
    """
    # Linea de firma obligatoria
    sig = fh.readline()
    if not sig.startswith(b"# v"):
        return None

    # Leer lineas hasta la linea en blanco que cierra el encabezado
    while True:
        line = fh.readline()
        if not line:
            # EOF sin encontrar el terminador: archivo truncado
            return None
        if line == b"\n":
            # El packfile comienza en la posicion actual del cursor
            return fh.tell()


def _verificar_pack_integridad(bundle_path: str) -> "str | None":
    """
    Valida estructuralmente el packfile embebido en un bundle git.

    Pasos:
    1. Parsea el encabezado de texto linea a linea para localizar con precision
       el offset del packfile (byte inmediatamente tras la linea en blanco
       terminadora). No busca bytes raw: evita falsos positivos con nombres de
       ref que contengan la cadena 'PACK'.
    2. Verifica que el packfile empiece con el magic 'PACK' y una version valida
       (2 o 3).
    3. Verifica el checksum SHA-1 de cierre en streaming (chunks de 64 KB):
       el digest del cuerpo del pack debe coincidir con los ultimos 20 bytes.

    Casos detectados:
    - Encabezado truncado (EOF antes de la linea en blanco terminadora).
    - Packfile ausente o demasiado corto (magic sin checksum).
    - Version de packfile no reconocida.
    - Packfile truncado en cualquier punto (checksum SHA-1 incorrecto).

    La validacion es en streaming: nunca carga el bundle completo en memoria.

    Devuelve None si el pack es valido, o un string con el motivo del error.
    """
    import struct

    CHUNK = 65536
    # Minimo valido: 4 magic + 4 version + 4 num_obj + 20 SHA1 = 32 bytes
    MIN_PACK_BYTES = 32

    try:
        with open(bundle_path, "rb") as fh:
            pack_offset = _encontrar_offset_packfile(fh)
            if pack_offset is None:
                return (
                    "encabezado del bundle truncado — "
                    "no se encontro el terminador de encabezado (linea en blanco)"
                )

            # Leer el inicio del packfile para validar magic y version
            pack_header = fh.read(8)  # magic(4) + version(4)
            if len(pack_header) < 8:
                return (
                    f"packfile demasiado corto (solo {len(pack_header)} bytes tras el "
                    f"encabezado, minimo {MIN_PACK_BYTES}) — escritura interrumpida"
                )

            if pack_header[:4] != b"PACK":
                return (
                    f"magic de packfile incorrecto: {pack_header[:4]!r} "
                    "(se esperaba b'PACK') — posible corrupcion"
                )

            pack_version = struct.unpack(">I", pack_header[4:8])[0]
            if pack_version not in (2, 3):
                return (
                    f"version de packfile no reconocida: {pack_version} "
                    "(se esperaba 2 o 3)"
                )

            # Tamanio del packfile
            fh.seek(0, 2)
            file_size = fh.tell()
            pack_size = file_size - pack_offset

            if pack_size < MIN_PACK_BYTES:
                return (
                    f"packfile demasiado corto ({pack_size} bytes < {MIN_PACK_BYTES} minimo) "
                    "— escritura interrumpida"
                )

            # Verificar checksum SHA-1 en streaming.
            # El checksum son los ultimos 20 bytes; el cuerpo son todos los bytes
            # del pack excepto esos 20.
            fh.seek(pack_offset)
            h = hashlib.sha1()
            bytes_to_hash = pack_size - 20
            remaining = bytes_to_hash
            while remaining > 0:
                chunk = fh.read(min(CHUNK, remaining))
                if not chunk:
                    return "packfile truncado — EOF prematuro antes del checksum SHA-1"
                h.update(chunk)
                remaining -= len(chunk)

            trailing_sha1 = fh.read(20)
            if len(trailing_sha1) != 20:
                return "packfile truncado — faltan bytes del checksum SHA-1 final"

            if h.digest() != trailing_sha1:
                return (
                    f"checksum SHA-1 del packfile no coincide — "
                    f"esperado {h.hexdigest()}, encontrado {trailing_sha1.hex()} "
                    "(escritura interrumpida o corrupcion de datos)"
                )

    except OSError as exc:
        return f"error de lectura al verificar el pack del bundle: {exc}"

    return None  # pack valido


def verificar_integridad_bundle(bundle_path: str, output_dir: str) -> None:
    """
    Verifica que el bundle git recién generado es válido.

    Realiza dos niveles de comprobacion:
    1. Validacion estructural del packfile embebido: magic PACK, version,
       y checksum SHA-1 final (streaming, sin cargar el bundle completo
       en memoria). Detecta truncaciones en cualquier punto — incluyendo
       el caso en que el proceso murio tras escribir solo el encabezado
       de texto, o tras comenzar a escribir el packfile pero antes de
       completar el checksum.
       git bundle verify acepta bundles sin refs (0 objetos) como historia
       completa; esta guardia cierra ese hueco.
    2. git bundle verify: valida la estructura de refs del bundle.

    Si cualquiera falla, limpia output_dir y aborta.
    """
    error_pack = _verificar_pack_integridad(bundle_path)
    if error_pack:
        limpiar_y_abortar(
            output_dir,
            f"El packfile del bundle fallo la verificacion de integridad — "
            f"posible escritura interrumpida.\n"
            f"Motivo: {error_pack}\n"
            f"Archivo: {bundle_path}"
        )

    log("Verificando integridad del bundle git con git bundle verify...")
    resultado = subprocess.run(
        ["git", "bundle", "verify", bundle_path],
        capture_output=True,
        text=True,
    )
    if resultado.returncode != 0:
        limpiar_y_abortar(
            output_dir,
            f"git bundle verify fallo sobre el bundle generado — el bundle puede estar corrupto o incompleto.\n"
            f"Archivo: {bundle_path}\n"
            f"Stderr: {resultado.stderr.strip()}"
        )
    log("Integridad del bundle git verificada correctamente.")


def sha256_archivo(ruta: str) -> str:
    """Devuelve el digest SHA-256 hexadecimal del archivo indicado."""
    h = hashlib.sha256()
    with open(ruta, "rb") as f:
        for bloque in iter(lambda: f.read(65536), b""):
            h.update(bloque)
    return h.hexdigest()


def escribir_sha256sums(output_dir: str, dump_path: str, bundle_path: str) -> str:
    """
    Escribe un archivo SHA256SUMS con los checksums de los dos artefactos
    principales: aeth3r_db.dump y aeth3r_repo.bundle.

    Formato compatible con sha256sum -c (GNU coreutils):
        <hexdigest>  <nombre_archivo>

    Solo se incluyen los artefactos cuya integridad tiene sentido verificar
    tras una transferencia; los manifiestos y el indice son texto plano y
    no requieren verificacion de checksum separada.

    Devuelve la ruta del archivo SHA256SUMS generado.
    """
    archivo = os.path.join(output_dir, "SHA256SUMS")
    log("Calculando checksums SHA-256 de los artefactos...")

    entradas = [
        (os.path.basename(dump_path), sha256_archivo(dump_path)),
        (os.path.basename(bundle_path), sha256_archivo(bundle_path)),
    ]

    with open(archivo, "w", encoding="utf-8") as f:
        for nombre, digest in entradas:
            # Dos espacios: convencion de sha256sum (modo texto).
            f.write(f"{digest}  {nombre}\n")
            log(f"  {digest}  {nombre}")

    log(f"SHA256SUMS escrito: {archivo}")
    log("Verificar tras transferencia: cd <backup_dir> && sha256sum -c SHA256SUMS")
    return archivo


def escribir_indice(output_dir: str, artefactos: list[str], timestamp: str) -> None:
    """Escribe un archivo indice legible con la lista de artefactos generados."""
    archivo = os.path.join(output_dir, "INDICE_BACKUP.txt")
    with open(archivo, "w", encoding="utf-8") as f:
        f.write("BACKUP BLACKOUT — AETH3R-OS\n")
        f.write(f"Timestamp : {timestamp}\n")
        f.write(f"Directorio: {output_dir}\n")
        f.write("Runbook   : docs/RUNBOOK_BLACKOUT_BACKUP.md\n")
        f.write("=" * 60 + "\n\n")
        f.write("Artefactos generados:\n")
        for a in artefactos:
            nombre = os.path.basename(a)
            size = os.path.getsize(a)
            f.write(f"  - {nombre}  ({size} bytes)\n")
        f.write("\nInstrucciones rapidas de restauracion:\n")
        f.write("  Ver docs/RUNBOOK_BLACKOUT_BACKUP.md, seccion 'Restauracion'.\n")
    log(f"Indice del backup escrito: {archivo}")


# ---------------------------------------------------------------------------
# Punto de entrada
# ---------------------------------------------------------------------------

def main() -> None:
    parser = argparse.ArgumentParser(
        description="Backup ante blackout: BD + repo + manifiesto de secretos."
    )
    parser.add_argument(
        "--output-dir",
        default=None,
        help=(
            "Directorio de salida para los artefactos. "
            "Por defecto: ./backup_blackout_<timestamp>"
        ),
    )
    args = parser.parse_args()

    timestamp = datetime.datetime.utcnow().strftime("%Y%m%dT%H%M%SZ")
    output_dir = args.output_dir or f"backup_blackout_{timestamp}"

    log(f"Iniciando backup BLACKOUT-Φ-001 — {timestamp}")
    log(f"Directorio de salida: {output_dir}")

    # ---- Verificaciones previas (fail-closed) ----
    pg_dump_bin = verificar_pg_dump()
    pg_restore_bin = verificar_pg_restore()
    database_url = verificar_database_url()

    repo_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    verificar_repo_git(repo_dir)

    # Rechaza directorios preexistentes con contenido para no arriesgar
    # su borrado si la verificacion de integridad falla despues.
    verificar_directorio_salida(output_dir)

    # ---- Crear directorio de salida ----
    os.makedirs(output_dir, exist_ok=True)

    # ---- Ejecutar los tres pasos ----
    artefactos = []

    ruta_dump = backup_postgres(pg_dump_bin, database_url, output_dir)
    artefactos.append(ruta_dump)

    ruta_bundle = backup_git_bundle(repo_dir, output_dir)
    artefactos.append(ruta_bundle)

    ruta_manifest = backup_secrets_manifest(output_dir)
    artefactos.append(ruta_manifest)
    artefactos.append(os.path.join(output_dir, "secrets_manifest.json"))

    # ---- Verificacion de integridad (fail-closed) ----
    verificar_integridad_dump(pg_restore_bin, ruta_dump, output_dir)
    verificar_integridad_bundle(ruta_bundle, output_dir)

    # ---- Checksum manifest (para verificar transferencias externas) ----
    ruta_sha256sums = escribir_sha256sums(output_dir, ruta_dump, ruta_bundle)
    artefactos.append(ruta_sha256sums)

    # ---- Indice final ----
    escribir_indice(output_dir, artefactos, timestamp)

    log("")
    log("Backup completado con exito.")
    log(f"Artefactos en: {os.path.abspath(output_dir)}")
    log("ADVERTENCIA: mueve estos artefactos a almacenamiento EXTERNO a Replit.")
    log("Ver instrucciones: docs/RUNBOOK_BLACKOUT_BACKUP.md")


if __name__ == "__main__":
    main()
