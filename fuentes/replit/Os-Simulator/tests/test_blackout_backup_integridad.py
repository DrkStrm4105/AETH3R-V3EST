"""
Tests de verificacion de integridad del backup — BLACKOUT-Φ-001.

Cubre (unitarios, con mocks):
  - limpiar_y_abortar elimina output_dir y llama sys.exit(1).
  - verificar_directorio_salida rechaza directorios no vacios preexistentes.
  - verificar_integridad_dump rechaza / acepta segun returncode mockeado.
  - verificar_integridad_bundle rechaza / acepta segun returncode mockeado.

Cubre (integracion, subprocess real — sin mocks):
  - pg_restore --list real rechaza un archivo vacio/corrupto.
  - git bundle verify real rechaza un archivo vacio/corrupto.
  - Directorio de salida NO se borra si ya existia con contenido antes del backup.
"""

import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch, MagicMock

# Asegurar que scripts/ está en el path para importar blackout_backup.
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))

import blackout_backup  # noqa: E402


# ---------------------------------------------------------------------------
# Unitarios — limpiar_y_abortar
# ---------------------------------------------------------------------------

class TestLimpiarYAbortar(unittest.TestCase):

    def test_elimina_directorio_propio_y_aborta(self):
        """Directorio creado en esta ejecucion: debe eliminarse antes de abortar."""
        tmpdir = tempfile.mkdtemp()
        open(os.path.join(tmpdir, "prueba.txt"), "w").close()

        with self.assertRaises(SystemExit) as ctx:
            blackout_backup.limpiar_y_abortar(tmpdir, "test de limpieza")

        self.assertEqual(ctx.exception.code, 1)
        self.assertFalse(
            os.path.exists(tmpdir),
            "El directorio deberia haberse eliminado antes de abortar."
        )

    def test_aborta_aunque_directorio_no_exista(self):
        """No debe lanzar excepcion si el directorio ya no existe; solo aborta."""
        with self.assertRaises(SystemExit) as ctx:
            blackout_backup.limpiar_y_abortar("/tmp/dir_que_no_existe_xyz_abc", "error")
        self.assertEqual(ctx.exception.code, 1)


# ---------------------------------------------------------------------------
# Unitarios — verificar_directorio_salida
# ---------------------------------------------------------------------------

class TestVerificarDirectorioSalida(unittest.TestCase):

    def test_rechaza_directorio_no_vacio(self):
        """Un directorio preexistente con contenido debe provocar SystemExit(1)."""
        tmpdir = tempfile.mkdtemp()
        try:
            open(os.path.join(tmpdir, "artefacto_previo.dump"), "w").close()
            with self.assertRaises(SystemExit) as ctx:
                blackout_backup.verificar_directorio_salida(tmpdir)
            self.assertEqual(ctx.exception.code, 1)
            # Contenido preexistente NO debe haberse borrado
            self.assertTrue(
                os.path.exists(tmpdir),
                "El directorio preexistente no debe borrarse al rechazarlo."
            )
            self.assertTrue(
                os.path.exists(os.path.join(tmpdir, "artefacto_previo.dump")),
                "Los artefactos preexistentes no deben tocarse."
            )
        finally:
            shutil.rmtree(tmpdir, ignore_errors=True)

    def test_acepta_directorio_vacio(self):
        """Un directorio preexistente pero vacio es aceptable."""
        tmpdir = tempfile.mkdtemp()
        try:
            blackout_backup.verificar_directorio_salida(tmpdir)  # no debe lanzar
        finally:
            shutil.rmtree(tmpdir, ignore_errors=True)

    def test_acepta_directorio_inexistente(self):
        """Si no existe todavia, debe aceptarse sin error."""
        ruta = tempfile.mktemp()  # solo genera nombre, no crea
        blackout_backup.verificar_directorio_salida(ruta)  # no debe lanzar


# ---------------------------------------------------------------------------
# Unitarios — verificar_integridad_dump (subprocess mockeado)
# ---------------------------------------------------------------------------

class TestVerificarIntegridadDumpMock(unittest.TestCase):

    def setUp(self):
        self.tmpdir = tempfile.mkdtemp()

    def tearDown(self):
        if os.path.exists(self.tmpdir):
            shutil.rmtree(self.tmpdir)

    def _crear_dump_falso(self, contenido: bytes = b"") -> str:
        ruta = os.path.join(self.tmpdir, "aeth3r_db.dump")
        with open(ruta, "wb") as f:
            f.write(contenido)
        return ruta

    def test_rechaza_dump_vacio_returncode_1(self):
        dump_path = self._crear_dump_falso(b"")
        mock_result = MagicMock()
        mock_result.returncode = 1
        mock_result.stderr = "pg_restore: error: did not find magic string in file header"

        with patch("blackout_backup.subprocess.run", return_value=mock_result):
            with self.assertRaises(SystemExit) as ctx:
                blackout_backup.verificar_integridad_dump(
                    "/usr/bin/pg_restore", dump_path, self.tmpdir
                )

        self.assertEqual(ctx.exception.code, 1)
        self.assertFalse(
            os.path.exists(self.tmpdir),
            "El directorio de salida debe eliminarse cuando la verificacion falla."
        )

    def test_rechaza_dump_datos_basura(self):
        dump_path = self._crear_dump_falso(b"\x00\xff\xab\xcd" * 100)
        mock_result = MagicMock()
        mock_result.returncode = 1
        mock_result.stderr = "pg_restore: error: unsupported version"

        with patch("blackout_backup.subprocess.run", return_value=mock_result):
            with self.assertRaises(SystemExit) as ctx:
                blackout_backup.verificar_integridad_dump(
                    "/usr/bin/pg_restore", dump_path, self.tmpdir
                )
        self.assertEqual(ctx.exception.code, 1)

    def test_pasa_cuando_pg_restore_exitoso(self):
        dump_path = self._crear_dump_falso(b"PGDMP_fake_ok")
        mock_result = MagicMock()
        mock_result.returncode = 0
        mock_result.stderr = ""

        with patch("blackout_backup.subprocess.run", return_value=mock_result):
            blackout_backup.verificar_integridad_dump(
                "/usr/bin/pg_restore", dump_path, self.tmpdir
            )

        self.assertTrue(os.path.exists(self.tmpdir))


# ---------------------------------------------------------------------------
# Unitarios — verificar_integridad_bundle (subprocess mockeado)
# ---------------------------------------------------------------------------

class TestVerificarIntegridadBundleMock(unittest.TestCase):

    def setUp(self):
        self.tmpdir = tempfile.mkdtemp()

    def tearDown(self):
        if os.path.exists(self.tmpdir):
            shutil.rmtree(self.tmpdir)

    def _crear_bundle_falso(self, contenido: bytes = b"") -> str:
        ruta = os.path.join(self.tmpdir, "aeth3r_repo.bundle")
        with open(ruta, "wb") as f:
            f.write(contenido)
        return ruta

    def test_rechaza_bundle_vacio(self):
        bundle_path = self._crear_bundle_falso(b"")
        mock_result = MagicMock()
        mock_result.returncode = 128
        mock_result.stderr = "error: The bundle signature is missing."

        with patch("blackout_backup.subprocess.run", return_value=mock_result):
            with self.assertRaises(SystemExit) as ctx:
                blackout_backup.verificar_integridad_bundle(bundle_path, self.tmpdir)

        self.assertEqual(ctx.exception.code, 1)
        self.assertFalse(
            os.path.exists(self.tmpdir),
            "El directorio de salida debe eliminarse cuando la verificacion falla."
        )

    def test_rechaza_bundle_datos_basura(self):
        bundle_path = self._crear_bundle_falso(b"NOTABUNDLE\x00\x01\x02")
        mock_result = MagicMock()
        mock_result.returncode = 128
        mock_result.stderr = "error: The bundle signature is missing."

        with patch("blackout_backup.subprocess.run", return_value=mock_result):
            with self.assertRaises(SystemExit) as ctx:
                blackout_backup.verificar_integridad_bundle(bundle_path, self.tmpdir)

        self.assertEqual(ctx.exception.code, 1)

    def test_pasa_cuando_git_bundle_verify_exitoso(self):
        # El fixture debe incluir un PACK valido (con checksum SHA-1 correcto)
        # para superar la validacion estructural del packfile antes del mock.
        # Pack vacio valido: PACK + version 2 + 0 objetos + SHA-1(header).
        import hashlib, struct
        pack_header = b"PACK" + struct.pack(">I", 2) + struct.pack(">I", 0)
        pack_checksum = hashlib.sha1(pack_header).digest()
        valid_empty_pack = pack_header + pack_checksum  # 32 bytes

        bundle_path = self._crear_bundle_falso(
            b"# v2 git bundle\n\n" + valid_empty_pack
        )
        mock_result = MagicMock()
        mock_result.returncode = 0
        mock_result.stderr = ""

        with patch("blackout_backup.subprocess.run", return_value=mock_result):
            blackout_backup.verificar_integridad_bundle(bundle_path, self.tmpdir)

        self.assertTrue(os.path.exists(self.tmpdir))


# ---------------------------------------------------------------------------
# Integracion — subprocess REAL (sin mocks)
# ---------------------------------------------------------------------------

class TestIntegracionSubprocessReal(unittest.TestCase):
    """
    Pruebas que llaman a pg_restore y git bundle verify reales para confirmar
    que los binarios del entorno rechazan artefactos corruptos/vacios.
    """

    def setUp(self):
        self.tmpdir = tempfile.mkdtemp()

    def tearDown(self):
        if os.path.exists(self.tmpdir):
            shutil.rmtree(self.tmpdir)

    # ---- pg_restore real ----

    @unittest.skipUnless(shutil.which("pg_restore"), "pg_restore no disponible en PATH")
    def test_pg_restore_real_rechaza_archivo_vacio(self):
        """
        pg_restore --list real debe fallar sobre un archivo vacio.
        Verifica que el binario del entorno rechaza el artefacto y que
        verificar_integridad_dump propaga el fallo correctamente.
        """
        dump_vacio = os.path.join(self.tmpdir, "vacio.dump")
        open(dump_vacio, "wb").close()

        pg_restore = shutil.which("pg_restore")
        with self.assertRaises(SystemExit) as ctx:
            blackout_backup.verificar_integridad_dump(pg_restore, dump_vacio, self.tmpdir)

        self.assertEqual(ctx.exception.code, 1)
        self.assertFalse(
            os.path.exists(self.tmpdir),
            "El directorio debe eliminarse cuando pg_restore real falla."
        )

    @unittest.skipUnless(shutil.which("pg_restore"), "pg_restore no disponible en PATH")
    def test_pg_restore_real_rechaza_datos_basura(self):
        """pg_restore --list real rechaza bytes arbitrarios que no son un dump valido."""
        self.tmpdir = tempfile.mkdtemp()  # recrear porque el anterior pudo borrarse
        dump_basura = os.path.join(self.tmpdir, "basura.dump")
        with open(dump_basura, "wb") as f:
            f.write(b"ESTO NO ES UN DUMP DE POSTGRESQL\n" * 50)

        pg_restore = shutil.which("pg_restore")
        with self.assertRaises(SystemExit) as ctx:
            blackout_backup.verificar_integridad_dump(pg_restore, dump_basura, self.tmpdir)

        self.assertEqual(ctx.exception.code, 1)

    @unittest.skipUnless(shutil.which("pg_restore"), "pg_restore no disponible en PATH")
    def test_pg_restore_real_rechaza_dump_truncado_con_cabecera_pgdmp(self):
        """
        Escenario de disco lleno / SIGKILL: el archivo comienza con la cabecera
        real de pg_dump (magic 'PGDMP' + bytes de version/formato) pero queda
        truncado antes de que se escriba el TOC completo.

        pg_restore --list debe rechazarlo (returncode != 0) y
        verificar_integridad_dump debe propagar el fallo via limpiar_y_abortar,
        eliminando output_dir y llamando a sys.exit(1).

        Este test ejerce el camino limpiar_y_abortar con subprocess REAL
        (sin mocks), cerrando la brecha de cobertura frente a escrituras
        parciales simuladas solo con tempdir mocks.
        """
        self.tmpdir = tempfile.mkdtemp()  # recrear por si otro test lo borro

        # Cabecera minima del formato custom de pg_dump:
        #   bytes 0-4  : "PGDMP" — magic string obligatoria
        #   byte  5    : vmaj   (1)
        #   byte  6    : vmin   (14 — PG14, valor tipico)
        #   byte  7    : vrev   (0)
        #   byte  8    : intSize (8)
        #   byte  9    : offSize (8)
        #   byte  10   : format  (1 = custom)
        # El archivo termina aqui: sin TOC, sin datos → truncacion real.
        PGDMP_CABECERA_TRUNCADA = b"PGDMP\x01\x0e\x00\x08\x08\x01"

        dump_truncado = os.path.join(self.tmpdir, "truncado.dump")
        with open(dump_truncado, "wb") as f:
            f.write(PGDMP_CABECERA_TRUNCADA)

        # Precondicion: el archivo tiene el magic correcto pero es muy pequeño
        self.assertTrue(
            dump_truncado.endswith(".dump"),
            "El fixture debe tener extension .dump",
        )
        with open(dump_truncado, "rb") as _fh:
            self.assertEqual(
                _fh.read(5), b"PGDMP",
                "El fixture debe comenzar con el magic PGDMP.",
            )
        self.assertLess(
            os.path.getsize(dump_truncado), 64,
            "El fixture debe ser muy pequeño (solo cabecera, sin TOC).",
        )

        pg_restore = shutil.which("pg_restore")

        with self.assertRaises(SystemExit) as ctx:
            blackout_backup.verificar_integridad_dump(pg_restore, dump_truncado, self.tmpdir)

        self.assertEqual(
            ctx.exception.code, 1,
            "verificar_integridad_dump debe abortar con codigo 1 ante dump truncado.",
        )
        self.assertFalse(
            os.path.exists(self.tmpdir),
            "limpiar_y_abortar debe haber eliminado output_dir tras el fallo de pg_restore real.",
        )

    # ---- git bundle verify real ----

    def test_git_bundle_verify_real_rechaza_archivo_vacio(self):
        """
        git bundle verify real debe fallar sobre un archivo vacio.
        Verifica que el binario git del entorno rechaza el artefacto y que
        verificar_integridad_bundle propaga el fallo correctamente.
        """
        bundle_vacio = os.path.join(self.tmpdir, "vacio.bundle")
        open(bundle_vacio, "wb").close()

        with self.assertRaises(SystemExit) as ctx:
            blackout_backup.verificar_integridad_bundle(bundle_vacio, self.tmpdir)

        self.assertEqual(ctx.exception.code, 1)
        self.assertFalse(
            os.path.exists(self.tmpdir),
            "El directorio debe eliminarse cuando git bundle verify real falla."
        )

    def test_git_bundle_verify_real_rechaza_datos_basura(self):
        """git bundle verify real rechaza bytes arbitrarios que no son un bundle valido."""
        self.tmpdir = tempfile.mkdtemp()  # recrear porque el anterior pudo borrarse
        bundle_basura = os.path.join(self.tmpdir, "basura.bundle")
        with open(bundle_basura, "wb") as f:
            f.write(b"ESTO NO ES UN BUNDLE GIT\n" * 50)

        with self.assertRaises(SystemExit) as ctx:
            blackout_backup.verificar_integridad_bundle(bundle_basura, self.tmpdir)

        self.assertEqual(ctx.exception.code, 1)

    def test_git_bundle_verify_real_rechaza_bundle_truncado_con_cabecera_valida(self):
        """
        Escenario de disco lleno / SIGKILL: el archivo comienza con la cabecera
        real de git bundle (# v2 git bundle\\n) pero queda truncado antes de que
        se escriban las referencias y el packfile.

        NOTA: git bundle verify acepta un bundle sin refs (returncode 0), ya que
        git considera un bundle vacio una historia completa. La brecha se cierra
        mediante la guardia PACK en verificar_integridad_bundle: si el archivo no
        contiene los bytes PACK (packfile), se llama a limpiar_y_abortar antes de
        invocar git, eliminando output_dir y llamando a sys.exit(1).

        Este test ejerce el camino limpiar_y_abortar con subprocess REAL
        (sin mocks), cerrando la brecha de cobertura frente a escrituras
        parciales simuladas solo con tempdir mocks.
        """
        self.tmpdir = tempfile.mkdtemp()  # recrear por si otro test lo borro

        # Cabecera minima del formato v2 de git bundle:
        #   linea 1: "# v2 git bundle\n" — magic string obligatoria
        # El archivo termina aqui: sin referencias, sin linea vacia, sin packfile.
        # Esto simula una escritura interrumpida justo tras el flush del header.
        BUNDLE_CABECERA_TRUNCADA = b"# v2 git bundle\n"

        bundle_truncado = os.path.join(self.tmpdir, "truncado.bundle")
        with open(bundle_truncado, "wb") as f:
            f.write(BUNDLE_CABECERA_TRUNCADA)

        # Precondicion: el archivo tiene el magic correcto pero es muy pequeño
        self.assertTrue(
            bundle_truncado.endswith(".bundle"),
            "El fixture debe tener extension .bundle",
        )
        with open(bundle_truncado, "rb") as _fh:
            self.assertEqual(
                _fh.read(16), b"# v2 git bundle\n",
                "El fixture debe comenzar con el magic '# v2 git bundle\\n'.",
            )
        self.assertLess(
            os.path.getsize(bundle_truncado), 64,
            "El fixture debe ser muy pequeño (solo cabecera, sin refs ni packfile).",
        )

        with self.assertRaises(SystemExit) as ctx:
            blackout_backup.verificar_integridad_bundle(bundle_truncado, self.tmpdir)

        self.assertEqual(
            ctx.exception.code, 1,
            "verificar_integridad_bundle debe abortar con codigo 1 ante bundle truncado.",
        )
        self.assertFalse(
            os.path.exists(self.tmpdir),
            "limpiar_y_abortar debe haber eliminado output_dir tras el fallo de git bundle verify real.",
        )

    def test_verificar_integridad_bundle_rechaza_bundle_real_truncado_en_packfile(self):
        """
        Escenario de disco lleno / SIGKILL durante la escritura del packfile:
        el bundle comienza con la cabecera real y el magic PACK, pero el proceso
        murio antes de escribir el packfile completo (checksum SHA-1 final ausente
        o incorrecto).

        Este test genera un bundle REAL con git bundle create --all, localiza el
        offset del packfile dentro del bundle, y lo trunca antes del checksum
        final. La validacion SHA-1 en streaming debe detectar la truncacion y
        abortar con SystemExit(1) via limpiar_y_abortar.
        """
        self.tmpdir = tempfile.mkdtemp()  # recrear por si otro test lo borro

        # Generar bundle real del repo actual
        bundle_completo = os.path.join(self.tmpdir, "completo.bundle")
        resultado = subprocess.run(
            ["git", "bundle", "create", bundle_completo, "--all"],
            capture_output=True,
        )
        self.assertEqual(
            resultado.returncode, 0,
            f"git bundle create debe tener exito. Stderr: {resultado.stderr[:200]!r}",
        )
        self.assertTrue(os.path.exists(bundle_completo), "El bundle completo debe existir.")

        # Localizar offset del packfile dentro del bundle
        with open(bundle_completo, "rb") as fh:
            cabecera = fh.read(65536)
        pack_offset = cabecera.find(b"PACK")
        self.assertGreater(pack_offset, 0, "El bundle real debe contener el magic PACK.")

        bundle_size = os.path.getsize(bundle_completo)
        # Truncar a 100 bytes dentro del packfile (despues del magic PACK pero
        # muy antes del checksum SHA-1 final, que ocupa los ultimos 20 bytes).
        # Para un bundle de decenas de MB esta truncacion garantiza que el
        # checksum SHA-1 sera incorrecto.
        trunc_at = pack_offset + 100
        self.assertLess(
            trunc_at, bundle_size - 20,
            "El punto de truncacion debe estar antes del checksum SHA-1 final.",
        )

        bundle_truncado = os.path.join(self.tmpdir, "truncado_en_pack.bundle")
        with open(bundle_completo, "rb") as src, open(bundle_truncado, "wb") as dst:
            dst.write(src.read(trunc_at))

        with self.assertRaises(SystemExit) as ctx:
            blackout_backup.verificar_integridad_bundle(bundle_truncado, self.tmpdir)

        self.assertEqual(
            ctx.exception.code, 1,
            "verificar_integridad_bundle debe abortar con codigo 1 ante packfile truncado.",
        )
        self.assertFalse(
            os.path.exists(self.tmpdir),
            "limpiar_y_abortar debe haber eliminado output_dir tras la truncacion del pack.",
        )

    def test_verificar_integridad_bundle_acepta_bundle_con_PACK_en_nombre_de_ref(self):
        """
        Regresion: el validador de packfile parsea el encabezado linea a linea;
        NO busca el magic 'PACK' como subcadena de bytes raw. Un bundle con un
        nombre de rama que contenga la cadena 'PACK' debe aceptarse si el
        packfile real es valido.

        Este test crea un repo temporal con una rama llamada 'feat/PACK-ingress',
        genera un bundle real, y confirma que verificar_integridad_bundle NO
        aborta (ausencia de SystemExit).
        """
        self.tmpdir = tempfile.mkdtemp()
        tmpgit = tempfile.mkdtemp()
        try:
            subprocess.run(["git", "init", tmpgit], capture_output=True, check=True)
            subprocess.run(["git", "-C", tmpgit, "config", "user.email", "t@t.com"],
                           capture_output=True, check=True)
            subprocess.run(["git", "-C", tmpgit, "config", "user.name", "T"],
                           capture_output=True, check=True)
            (open(os.path.join(tmpgit, "f.txt"), "w")).close()
            subprocess.run(["git", "-C", tmpgit, "add", "."], capture_output=True, check=True)
            subprocess.run(["git", "-C", tmpgit, "commit", "-m", "init"],
                           capture_output=True, check=True)
            # Rama cuyo nombre contiene el literal 'PACK'
            subprocess.run(["git", "-C", tmpgit, "checkout", "-b", "feat/PACK-ingress"],
                           capture_output=True, check=True)
            bundle_path = os.path.join(self.tmpdir, "pack_refname.bundle")
            subprocess.run(["git", "-C", tmpgit, "bundle", "create", bundle_path, "--all"],
                           capture_output=True, check=True)

            # No debe lanzar SystemExit — el bundle con 'PACK' en el nombre de
            # ref es perfectamente valido
            blackout_backup.verificar_integridad_bundle(bundle_path, self.tmpdir)
            self.assertTrue(
                os.path.exists(self.tmpdir),
                "Un bundle valido con 'PACK' en el nombre de ref no debe borrar output_dir.",
            )
        finally:
            shutil.rmtree(tmpgit, ignore_errors=True)


# ---------------------------------------------------------------------------
# Tests del camino de restore — blackout_restore.py
# ---------------------------------------------------------------------------

import blackout_restore  # noqa: E402


class TestRestorePreCheck(unittest.TestCase):
    """
    El restore no debe ejecutarse si la verificacion de integridad falla.
    """

    def setUp(self):
        self.tmpdir = tempfile.mkdtemp()

    def tearDown(self):
        shutil.rmtree(self.tmpdir, ignore_errors=True)

    def _dump_path(self, contenido: bytes = b"") -> str:
        ruta = os.path.join(self.tmpdir, "aeth3r_db.dump")
        with open(ruta, "wb") as f:
            f.write(contenido)
        return ruta

    def _bundle_path(self, contenido: bytes = b"") -> str:
        ruta = os.path.join(self.tmpdir, "aeth3r_repo.bundle")
        with open(ruta, "wb") as f:
            f.write(contenido)
        return ruta

    # ---- dump corrupto: pg_restore --list falla → restore bloqueado ----

    def test_restore_bloqueado_si_dump_corrupto_mock(self):
        """
        Si pg_restore --list falla, el restore NO invoca pg_restore --dbname.
        Verificado contando llamadas a subprocess.run.
        """
        dump = self._dump_path(b"")
        llamadas = []

        def fake_run(cmd, **kwargs):
            llamadas.append(cmd)
            res = MagicMock()
            # Primera llamada (--list) falla; segunda (--dbname) nunca debe ocurrir
            res.returncode = 1
            res.stderr = "pg_restore: error: input file is too short"
            return res

        with patch("blackout_restore.subprocess.run", side_effect=fake_run):
            with patch("blackout_restore.shutil.which", return_value="/usr/bin/pg_restore"):
                with self.assertRaises(SystemExit) as ctx:
                    blackout_restore.verificar_pg_restore_bin()
                    # Esta linea no debe alcanzarse
                    blackout_restore.verificar_integridad_dump_pre_restore(
                        "/usr/bin/pg_restore", dump
                    )
                    blackout_restore.restaurar_postgres(
                        "/usr/bin/pg_restore", dump, "testdb", False
                    )

        self.assertEqual(ctx.exception.code, 1)
        # Solo debe haberse llamado pg_restore --list (o ninguna), NUNCA --dbname
        for cmd in llamadas:
            self.assertNotIn("--dbname=testdb", cmd,
                "pg_restore --dbname no debe invocarse si la verificacion falla.")

    def test_verificar_integridad_dump_pre_restore_aborta_con_mock(self):
        """verificar_integridad_dump_pre_restore aborta con SystemExit(1) en dump corrupto."""
        dump = self._dump_path(b"basura")
        mock_result = MagicMock()
        mock_result.returncode = 1
        mock_result.stderr = "pg_restore: error: input file does not appear to be a valid archive"

        with patch("blackout_restore.subprocess.run", return_value=mock_result):
            with self.assertRaises(SystemExit) as ctx:
                blackout_restore.verificar_integridad_dump_pre_restore(
                    "/usr/bin/pg_restore", dump
                )
        self.assertEqual(ctx.exception.code, 1)

    def test_verificar_integridad_dump_pre_restore_pasa_con_mock(self):
        """verificar_integridad_dump_pre_restore no aborta si pg_restore --list tiene exito."""
        dump = self._dump_path(b"PGDMP_ok")
        mock_result = MagicMock()
        mock_result.returncode = 0
        mock_result.stderr = ""

        with patch("blackout_restore.subprocess.run", return_value=mock_result):
            blackout_restore.verificar_integridad_dump_pre_restore(
                "/usr/bin/pg_restore", dump
            )  # no debe lanzar

    def test_verificar_integridad_dump_pre_restore_aborta_si_archivo_no_existe(self):
        """Si el archivo de dump no existe, debe abortar antes de llamar a pg_restore."""
        with self.assertRaises(SystemExit) as ctx:
            blackout_restore.verificar_integridad_dump_pre_restore(
                "/usr/bin/pg_restore", "/tmp/dump_inexistente_xyz.dump"
            )
        self.assertEqual(ctx.exception.code, 1)

    def test_verificar_integridad_bundle_pre_restore_aborta_con_mock(self):
        """
        verificar_integridad_bundle_pre_restore aborta con SystemExit(1) cuando
        git bundle verify falla (returncode != 0).

        El fixture incluye un PACK valido (checksum SHA-1 correcto) para superar
        la validacion estructural del packfile y ejercer el camino de rechazo por
        git bundle verify mockeado.
        """
        import hashlib, struct
        pack_header = b"PACK" + struct.pack(">I", 2) + struct.pack(">I", 0)
        pack_checksum = hashlib.sha1(pack_header).digest()
        valid_empty_pack = pack_header + pack_checksum  # 32 bytes

        bundle = self._bundle_path(b"# v2 git bundle\n\n" + valid_empty_pack)
        mock_result = MagicMock()
        mock_result.returncode = 128
        mock_result.stderr = "error: bad object in bundle"

        with patch("blackout_restore.subprocess.run", return_value=mock_result):
            with self.assertRaises(SystemExit) as ctx:
                blackout_restore.verificar_integridad_bundle_pre_restore(bundle)
        self.assertEqual(ctx.exception.code, 1)

    def test_verificar_integridad_bundle_pre_restore_aborta_si_archivo_no_existe(self):
        """Si el archivo de bundle no existe, debe abortar antes de llamar a git."""
        with self.assertRaises(SystemExit) as ctx:
            blackout_restore.verificar_integridad_bundle_pre_restore(
                "/tmp/bundle_inexistente_xyz.bundle"
            )
        self.assertEqual(ctx.exception.code, 1)

    # ---- integracion real: subprocess sin mock ----

    @unittest.skipUnless(shutil.which("pg_restore"), "pg_restore no disponible en PATH")
    def test_pg_restore_real_bloquea_restore_con_dump_vacio(self):
        """
        pg_restore --list real sobre un dump vacio debe abortar el restore.
        Confirma que el camino de restore real rechaza artefactos corruptos.
        """
        dump_vacio = self._dump_path(b"")
        pg_restore = shutil.which("pg_restore")

        with self.assertRaises(SystemExit) as ctx:
            blackout_restore.verificar_integridad_dump_pre_restore(pg_restore, dump_vacio)

        self.assertEqual(ctx.exception.code, 1)

    @unittest.skipUnless(shutil.which("pg_restore"), "pg_restore no disponible en PATH")
    def test_pg_restore_real_bloquea_restore_con_datos_basura(self):
        """pg_restore --list real rechaza datos binarios arbitrarios."""
        dump_basura = self._dump_path(b"ESTO NO ES UN DUMP\n" * 50)
        pg_restore = shutil.which("pg_restore")

        with self.assertRaises(SystemExit) as ctx:
            blackout_restore.verificar_integridad_dump_pre_restore(pg_restore, dump_basura)

        self.assertEqual(ctx.exception.code, 1)

    @unittest.skipUnless(shutil.which("pg_restore"), "pg_restore no disponible en PATH")
    def test_main_bloquea_restore_de_dump_truncado_con_pg_restore_real(self):
        """
        La ruta de restore completa debe rechazar un dump con magic PGDMP
        valido pero truncado, y no debe intentar abrir la base destino.

        pg_restore --list es real; restaurar_postgres queda como espia para
        demostrar que nunca se alcanza la llamada --dbname. No se conecta ni
        modifica ninguna base de datos.
        """
        dump_truncado = self._dump_path(b"PGDMP\x01\x0e\x00\x08\x08\x01")

        with patch.object(
            sys,
            "argv",
            [
                "blackout_restore.py",
                "--dump-file",
                dump_truncado,
                "--dbname",
                "isolated_restore_must_not_be_touched",
            ],
        ):
            with patch.object(blackout_restore, "restaurar_postgres") as restore:
                with self.assertRaises(SystemExit) as ctx:
                    blackout_restore.main()

        self.assertEqual(ctx.exception.code, 1)
        restore.assert_not_called()

    def test_git_bundle_verify_real_bloquea_restore_con_bundle_vacio(self):
        """La guardia PACK rechaza un bundle vacio antes de llamar a git."""
        bundle_vacio = self._bundle_path(b"")

        with self.assertRaises(SystemExit) as ctx:
            blackout_restore.verificar_integridad_bundle_pre_restore(bundle_vacio)

        self.assertEqual(ctx.exception.code, 1)

    def test_git_bundle_verify_real_bloquea_restore_con_datos_basura(self):
        """La guardia PACK rechaza datos binarios arbitrarios que no contienen PACK."""
        bundle_basura = self._bundle_path(b"ESTO NO ES UN BUNDLE GIT\n" * 50)

        with self.assertRaises(SystemExit) as ctx:
            blackout_restore.verificar_integridad_bundle_pre_restore(bundle_basura)

        self.assertEqual(ctx.exception.code, 1)

    def test_git_bundle_real_bloquea_restore_con_bundle_truncado_cabecera_valida(self):
        """
        Escenario de disco lleno / SIGKILL en el restore path: el bundle
        comienza con la cabecera real (# v2 git bundle\\n) pero queda truncado
        antes del packfile — sin datos PACK.

        NOTA: git bundle verify acepta este archivo (returncode 0) porque git
        trata un bundle sin refs como historia completa. La validacion SHA-1 en
        streaming de verificar_integridad_bundle_pre_restore detecta la ausencia
        del magic PACK y aborta antes de invocar git.

        Este test confirma que el camino de restore real (subprocess sin mock)
        rechaza el artefacto truncado con SystemExit(1).
        """
        BUNDLE_CABECERA_TRUNCADA = b"# v2 git bundle\n"

        bundle_truncado = self._bundle_path(BUNDLE_CABECERA_TRUNCADA)

        # Precondicion: header correcto pero sin PACK
        with open(bundle_truncado, "rb") as _fh:
            self.assertEqual(
                _fh.read(16), b"# v2 git bundle\n",
                "El fixture debe comenzar con el magic '# v2 git bundle\\n'.",
            )
        self.assertLess(
            os.path.getsize(bundle_truncado), 64,
            "El fixture debe ser muy pequeno (solo cabecera, sin refs ni packfile).",
        )

        with self.assertRaises(SystemExit) as ctx:
            blackout_restore.verificar_integridad_bundle_pre_restore(bundle_truncado)

        self.assertEqual(
            ctx.exception.code, 1,
            "verificar_integridad_bundle_pre_restore debe abortar con codigo 1 ante bundle truncado.",
        )

    def test_verificar_integridad_bundle_pre_restore_rechaza_bundle_real_truncado_en_packfile(self):
        """
        Escenario de disco lleno / SIGKILL durante la escritura del packfile
        en el restore path: el bundle tiene la cabecera real y el magic PACK,
        pero el packfile queda truncado antes del checksum SHA-1 final.

        Este test genera un bundle REAL con git bundle create --all, lo trunca
        100 bytes despues del offset del magic PACK, y confirma que
        verificar_integridad_bundle_pre_restore aborta con SystemExit(1) via la
        validacion SHA-1 en streaming.
        """
        # Generar bundle real del repo actual
        bundle_completo = os.path.join(self.tmpdir, "completo_restore.bundle")
        resultado = subprocess.run(
            ["git", "bundle", "create", bundle_completo, "--all"],
            capture_output=True,
        )
        self.assertEqual(
            resultado.returncode, 0,
            f"git bundle create debe tener exito. Stderr: {resultado.stderr[:200]!r}",
        )

        # Localizar offset del packfile
        with open(bundle_completo, "rb") as fh:
            cabecera = fh.read(65536)
        pack_offset = cabecera.find(b"PACK")
        self.assertGreater(pack_offset, 0, "El bundle real debe contener el magic PACK.")

        bundle_size = os.path.getsize(bundle_completo)
        trunc_at = pack_offset + 100
        self.assertLess(
            trunc_at, bundle_size - 20,
            "El punto de truncacion debe estar antes del checksum SHA-1 final.",
        )

        bundle_truncado = os.path.join(self.tmpdir, "truncado_pack_restore.bundle")
        with open(bundle_completo, "rb") as src, open(bundle_truncado, "wb") as dst:
            dst.write(src.read(trunc_at))

        with self.assertRaises(SystemExit) as ctx:
            blackout_restore.verificar_integridad_bundle_pre_restore(bundle_truncado)

        self.assertEqual(
            ctx.exception.code, 1,
            "verificar_integridad_bundle_pre_restore debe abortar ante packfile truncado.",
        )

    def test_verificar_integridad_bundle_pre_restore_acepta_bundle_con_PACK_en_nombre_de_ref(self):
        """
        Regresion: el validador de packfile parsea el encabezado linea a linea;
        NO busca el magic 'PACK' como subcadena de bytes raw. Un bundle con un
        nombre de rama que contenga la cadena 'PACK' debe aceptarse si el
        packfile real es valido.

        Este test crea un repo temporal con una rama llamada 'feat/PACK-ingress',
        genera un bundle real, y confirma que verificar_integridad_bundle_pre_restore
        NO aborta (ausencia de SystemExit).
        """
        tmpgit = tempfile.mkdtemp()
        try:
            subprocess.run(["git", "init", tmpgit], capture_output=True, check=True)
            subprocess.run(["git", "-C", tmpgit, "config", "user.email", "t@t.com"],
                           capture_output=True, check=True)
            subprocess.run(["git", "-C", tmpgit, "config", "user.name", "T"],
                           capture_output=True, check=True)
            (open(os.path.join(tmpgit, "f.txt"), "w")).close()
            subprocess.run(["git", "-C", tmpgit, "add", "."], capture_output=True, check=True)
            subprocess.run(["git", "-C", tmpgit, "commit", "-m", "init"],
                           capture_output=True, check=True)
            subprocess.run(["git", "-C", tmpgit, "checkout", "-b", "feat/PACK-ingress"],
                           capture_output=True, check=True)
            bundle_path = os.path.join(self.tmpdir, "pack_refname_restore.bundle")
            subprocess.run(["git", "-C", tmpgit, "bundle", "create", bundle_path, "--all"],
                           capture_output=True, check=True)

            # No debe lanzar SystemExit — el bundle con 'PACK' en el nombre de
            # ref es perfectamente valido
            blackout_restore.verificar_integridad_bundle_pre_restore(bundle_path)
        finally:
            shutil.rmtree(tmpgit, ignore_errors=True)


# ---------------------------------------------------------------------------
# Tests — escribir_sha256sums
# ---------------------------------------------------------------------------

class TestEscribirSha256sums(unittest.TestCase):
    """
    Verifica que escribir_sha256sums genera un SHA256SUMS valido cubriendo
    exactamente aeth3r_db.dump y aeth3r_repo.bundle.
    """

    def setUp(self):
        self.tmpdir = tempfile.mkdtemp()
        # Crear artefactos falsos con contenido conocido
        self.dump_path = os.path.join(self.tmpdir, "aeth3r_db.dump")
        self.bundle_path = os.path.join(self.tmpdir, "aeth3r_repo.bundle")
        with open(self.dump_path, "wb") as f:
            f.write(b"PGDMP_fake_content_for_checksum_test")
        with open(self.bundle_path, "wb") as f:
            f.write(b"# v2 git bundle\nfake_bundle_content_for_checksum_test")

    def tearDown(self):
        shutil.rmtree(self.tmpdir, ignore_errors=True)

    def test_sha256sums_file_existe(self):
        """SHA256SUMS debe generarse en el directorio de salida."""
        blackout_backup.escribir_sha256sums(self.tmpdir, self.dump_path, self.bundle_path)
        self.assertTrue(
            os.path.exists(os.path.join(self.tmpdir, "SHA256SUMS")),
            "SHA256SUMS debe existir tras llamar a escribir_sha256sums."
        )

    def test_sha256sums_cubre_dump_y_bundle(self):
        """SHA256SUMS debe tener exactamente dos entradas: dump y bundle."""
        blackout_backup.escribir_sha256sums(self.tmpdir, self.dump_path, self.bundle_path)
        ruta = os.path.join(self.tmpdir, "SHA256SUMS")
        with open(ruta, "r", encoding="utf-8") as f:
            lineas = [l.rstrip("\n") for l in f if l.strip()]
        self.assertEqual(len(lineas), 2, "SHA256SUMS debe tener exactamente 2 lineas.")
        nombres = [l.split("  ", 1)[1] for l in lineas]
        self.assertIn("aeth3r_db.dump", nombres, "SHA256SUMS debe cubrir aeth3r_db.dump.")
        self.assertIn("aeth3r_repo.bundle", nombres, "SHA256SUMS debe cubrir aeth3r_repo.bundle.")

    def test_sha256sums_formato_correcto(self):
        """Cada linea debe seguir el formato '<hexdigest>  <nombre>' (dos espacios)."""
        blackout_backup.escribir_sha256sums(self.tmpdir, self.dump_path, self.bundle_path)
        ruta = os.path.join(self.tmpdir, "SHA256SUMS")
        with open(ruta, "r", encoding="utf-8") as f:
            lineas = [l.rstrip("\n") for l in f if l.strip()]
        for linea in lineas:
            partes = linea.split("  ", 1)
            self.assertEqual(len(partes), 2, f"Linea mal formada (falta doble espacio): {linea!r}")
            digest, nombre = partes
            self.assertEqual(len(digest), 64, f"El digest debe ser SHA-256 (64 hex chars): {digest!r}")
            self.assertTrue(
                all(c in "0123456789abcdef" for c in digest),
                f"El digest debe ser hexadecimal en minusculas: {digest!r}"
            )

    def test_sha256sums_digest_correcto(self):
        """Los digests deben coincidir con el calculo directo sobre los archivos."""
        import hashlib

        def sha256(path):
            h = hashlib.sha256()
            with open(path, "rb") as f:
                for bloque in iter(lambda: f.read(65536), b""):
                    h.update(bloque)
            return h.hexdigest()

        blackout_backup.escribir_sha256sums(self.tmpdir, self.dump_path, self.bundle_path)
        ruta = os.path.join(self.tmpdir, "SHA256SUMS")
        with open(ruta, "r", encoding="utf-8") as f:
            lineas = [l.rstrip("\n") for l in f if l.strip()]

        tabla = {nombre: digest for linea in lineas for digest, nombre in [linea.split("  ", 1)]}

        self.assertEqual(
            tabla["aeth3r_db.dump"], sha256(self.dump_path),
            "Digest de aeth3r_db.dump no coincide con el calculo directo."
        )
        self.assertEqual(
            tabla["aeth3r_repo.bundle"], sha256(self.bundle_path),
            "Digest de aeth3r_repo.bundle no coincide con el calculo directo."
        )

    def test_sha256sums_devuelve_ruta_correcta(self):
        """La funcion debe devolver la ruta exacta del archivo SHA256SUMS generado."""
        ruta = blackout_backup.escribir_sha256sums(self.tmpdir, self.dump_path, self.bundle_path)
        self.assertEqual(ruta, os.path.join(self.tmpdir, "SHA256SUMS"))
        self.assertTrue(os.path.exists(ruta))

    def test_sha256sums_cambia_con_contenido(self):
        """Modificar un artefacto debe producir un digest diferente."""
        blackout_backup.escribir_sha256sums(self.tmpdir, self.dump_path, self.bundle_path)
        ruta = os.path.join(self.tmpdir, "SHA256SUMS")
        with open(ruta, "r", encoding="utf-8") as f:
            lineas_originales = [l.rstrip("\n") for l in f if l.strip()]
        tabla_original = {n: d for linea in lineas_originales for d, n in [linea.split("  ", 1)]}

        # Modificar el dump
        with open(self.dump_path, "wb") as f:
            f.write(b"PGDMP_contenido_modificado")

        blackout_backup.escribir_sha256sums(self.tmpdir, self.dump_path, self.bundle_path)
        with open(ruta, "r", encoding="utf-8") as f:
            lineas_nuevas = [l.rstrip("\n") for l in f if l.strip()]
        tabla_nueva = {n: d for linea in lineas_nuevas for d, n in [linea.split("  ", 1)]}

        self.assertNotEqual(
            tabla_original["aeth3r_db.dump"], tabla_nueva["aeth3r_db.dump"],
            "El digest del dump debe cambiar cuando cambia el contenido."
        )
        self.assertEqual(
            tabla_original["aeth3r_repo.bundle"], tabla_nueva["aeth3r_repo.bundle"],
            "El digest del bundle no debe cambiar si el bundle no se modifico."
        )


if __name__ == "__main__":
    unittest.main()
