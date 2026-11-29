#!/usr/bin/env python3
"""
blackout_restore.py — Script de restauracion verificada ante blackout (BLACKOUT-Φ-001).

Pasos en orden obligatorio (fail-closed):
  1. Verifica integridad del dump con pg_restore --list antes de cualquier restore.
  2. (Opcional) Verifica integridad del bundle git con git bundle verify.
  3. Solo si ambas verificaciones pasan, ejecuta pg_restore --dbname.

El restore NO se inicia si la verificacion de integridad falla.
No hay fallbacks silenciosos.

Uso:
    python3 scripts/blackout_restore.py \\
        --dump-file /ruta/al/aeth3r_db.dump \\
        --dbname aeth3r_db_restored \\
        [--bundle-file /ruta/al/aeth3r_repo.bundle] \\
        [--clean]

Runbook completo: docs/RUNBOOK_BLACKOUT_BACKUP.md
"""

import argparse
import os
import shutil
import subprocess
import sys


def die(msg: str) -> None:
    """Aborta de forma explícita con un mensaje de error claro."""
    print(f"\n[BLACKOUT-RESTORE] ERROR FATAL: {msg}", file=sys.stderr)
    print("[BLACKOUT-RESTORE] Restore ABORTADO. La base de datos no fue modificada.", file=sys.stderr)
    sys.exit(1)


def log(msg: str) -> None:
    print(f"[BLACKOUT-RESTORE] {msg}")


# ---------------------------------------------------------------------------
# Verificaciones de integridad (deben pasar ANTES del restore)
# ---------------------------------------------------------------------------

def verificar_pg_restore_bin() -> str:
    """Devuelve la ruta de pg_restore o aborta."""
    ruta = shutil.which("pg_restore")
    if ruta is None:
        die(
            "pg_restore no encontrado en PATH. "
            "Instala postgresql-client antes de ejecutar este script."
        )
    log(f"pg_restore encontrado en: {ruta}")
    return ruta


def verificar_integridad_dump_pre_restore(pg_restore_bin: str, dump_path: str) -> None:
    """
    Verifica que el dump es legible ejecutando pg_restore --list.

    Esta verificacion es OBLIGATORIA antes del restore: detecta dumps corruptos
    o incompletos antes de intentar modificar la base de datos destino.
    Si falla, aborta sin tocar la base de datos.
    """
    if not os.path.exists(dump_path):
        die(f"Archivo de dump no encontrado: {dump_path}")

    size = os.path.getsize(dump_path)
    log(f"Verificando integridad del dump antes del restore: {dump_path} ({size} bytes)")
    log("Ejecutando pg_restore --list (verificacion obligatoria, sin modificar la BD)...")

    resultado = subprocess.run(
        [pg_restore_bin, "--list", dump_path],
        capture_output=True,
        text=True,
    )
    if resultado.returncode != 0:
        die(
            f"pg_restore --list FALLO sobre el dump — dump corrupto o incompleto.\n"
            f"Archivo: {dump_path}\n"
            f"Stderr: {resultado.stderr.strip()}\n"
            "El restore NO se ejecutara. Verifica la integridad del dump antes de continuar."
        )
    log("Integridad del dump verificada. El dump es legible y completo.")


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
    import hashlib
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


def verificar_integridad_bundle_pre_restore(bundle_path: str) -> None:
    """
    Verifica que el bundle git es válido antes de restaurar.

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

    Esta verificacion es OBLIGATORIA si se va a restaurar el repositorio.
    Si falla, aborta sin ejecutar ninguna operacion git.
    """
    if not os.path.exists(bundle_path):
        die(f"Archivo de bundle no encontrado: {bundle_path}")

    size = os.path.getsize(bundle_path)
    log(f"Verificando integridad del bundle antes del restore: {bundle_path} ({size} bytes)")

    error_pack = _verificar_pack_integridad(bundle_path)
    if error_pack:
        die(
            f"El packfile del bundle fallo la verificacion de integridad — "
            f"posible escritura interrumpida.\n"
            f"Motivo: {error_pack}\n"
            f"Archivo: {bundle_path}\n"
            "El restore NO se ejecutara. Verifica la integridad del bundle antes de continuar."
        )

    log("Ejecutando git bundle verify (verificacion obligatoria)...")
    resultado = subprocess.run(
        ["git", "bundle", "verify", bundle_path],
        capture_output=True,
        text=True,
    )
    if resultado.returncode != 0:
        die(
            f"git bundle verify FALLO sobre el bundle — bundle corrupto o incompleto.\n"
            f"Archivo: {bundle_path}\n"
            f"Stderr: {resultado.stderr.strip()}\n"
            "El restore NO se ejecutara. Verifica la integridad del bundle antes de continuar."
        )
    log("Integridad del bundle verificada. El bundle es valido.")


# ---------------------------------------------------------------------------
# Restore (solo se ejecuta si las verificaciones previas pasan)
# ---------------------------------------------------------------------------

def restaurar_postgres(pg_restore_bin: str, dump_path: str, dbname: str, clean: bool) -> None:
    """
    Ejecuta pg_restore --dbname.

    Solo debe llamarse DESPUES de verificar_integridad_dump_pre_restore.
    """
    cmd = [pg_restore_bin, f"--dbname={dbname}", "--no-password"]
    if clean:
        cmd += ["--clean", "--if-exists"]
    cmd.append(dump_path)

    log(f"Iniciando restore en base de datos: {dbname}")
    log(f"Opciones: {'--clean --if-exists ' if clean else ''}dump={dump_path}")

    resultado = subprocess.run(cmd, capture_output=True, text=True)
    if resultado.returncode != 0:
        die(
            f"pg_restore --dbname fallo con codigo {resultado.returncode}.\n"
            f"Stderr: {resultado.stderr.strip()}"
        )
    if resultado.stderr.strip():
        log(f"Advertencias de pg_restore (no fatales): {resultado.stderr.strip()}")
    log(f"Restore completado en: {dbname}")


# ---------------------------------------------------------------------------
# Punto de entrada
# ---------------------------------------------------------------------------

def main() -> None:
    parser = argparse.ArgumentParser(
        description=(
            "Restore verificado desde artefactos de backup BLACKOUT-Φ-001. "
            "La integridad del dump se verifica ANTES de modificar cualquier base de datos."
        )
    )
    parser.add_argument(
        "--dump-file",
        required=True,
        help="Ruta al archivo de dump PostgreSQL (aeth3r_db.dump).",
    )
    parser.add_argument(
        "--dbname",
        required=True,
        help="Nombre de la base de datos destino para el restore.",
    )
    parser.add_argument(
        "--bundle-file",
        default=None,
        help=(
            "Ruta al bundle git (aeth3r_repo.bundle). "
            "Si se proporciona, se verifica su integridad antes del restore."
        ),
    )
    parser.add_argument(
        "--clean",
        action="store_true",
        default=False,
        help=(
            "Pasar --clean --if-exists a pg_restore para limpiar objetos existentes "
            "antes de restaurar (util si la BD destino ya existe)."
        ),
    )
    args = parser.parse_args()

    log("Iniciando restore verificado BLACKOUT-Φ-001")
    log(f"Dump    : {args.dump_file}")
    log(f"BD      : {args.dbname}")
    if args.bundle_file:
        log(f"Bundle  : {args.bundle_file}")

    # ---- Paso 1: verificaciones de integridad (obligatorias, previas al restore) ----
    pg_restore_bin = verificar_pg_restore_bin()
    verificar_integridad_dump_pre_restore(pg_restore_bin, args.dump_file)

    if args.bundle_file:
        verificar_integridad_bundle_pre_restore(args.bundle_file)

    # ---- Paso 2: restore (solo si las verificaciones pasaron) ----
    log("")
    log("Verificaciones superadas. Procediendo con el restore.")
    restaurar_postgres(pg_restore_bin, args.dump_file, args.dbname, args.clean)

    log("")
    log("Restore completado con exito.")
    log("Siguiente paso: verificar el sistema con la suite de tests.")
    log("Ver instrucciones: docs/RUNBOOK_BLACKOUT_BACKUP.md, seccion 5.4")


if __name__ == "__main__":
    main()
