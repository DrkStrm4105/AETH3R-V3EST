"""
tests/test_upload_backup_to_gcs.py — Tests unitarios para upload_backup_to_gcs.py.

Cubre los caminos principales con google.cloud.storage completamente mockeado:
- Credencial ausente → sys.exit(1)
- Credencial malformada (JSON inválido) → sys.exit(1)
- Credencial con JSON válido pero mal formado para SA → sys.exit(1)
- Directorio de backup inexistente → sys.exit(1)
- Artefacto obligatorio ausente → sys.exit(1)
- Fallo en la subida de un objeto → sys.exit(1)
- Happy path (todos los artefactos presentes, subida ok) → lista de URIs

Ningún test hace llamadas reales de red.
"""

import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import MagicMock, patch, call

# Asegurar que scripts/ está en el path de importación
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))

import upload_backup_to_gcs as mod  # noqa: E402
import blackout_backup  # noqa: E402


# ---------------------------------------------------------------------------
# Utilidades de test
# ---------------------------------------------------------------------------

FAKE_SA_INFO = {
    "type": "service_account",
    "project_id": "aetheria-core-500100",
    "private_key_id": "abc123",
    "private_key": (
        "-----BEGIN RSA PRIVATE KEY-----\n"
        "MIIEowIBAAKCAQEA2a2rwplBQLzHPZe5TNJT\n"
        "-----END RSA PRIVATE KEY-----\n"
    ),
    "client_email": "hermes-pt@aetheria-core-500100.iam.gserviceaccount.com",
    "client_id": "123456789",
    "auth_uri": "https://accounts.google.com/o/oauth2/auth",
    "token_uri": "https://oauth2.googleapis.com/token",
}

REQUIRED = mod.REQUIRED_ARTEFACTS


def make_backup_dir(tmp: str, artefactos: list[str] | None = None) -> str:
    """Crea un directorio de backup temporal con los artefactos indicados."""
    bdir = os.path.join(tmp, "backup_blackout_20260815T120000Z")
    os.makedirs(bdir)
    for nombre in (artefactos if artefactos is not None else REQUIRED):
        with open(os.path.join(bdir, nombre), "wb") as f:
            f.write(b"dummy content for " + nombre.encode())
    return bdir


# ---------------------------------------------------------------------------
# Tests de cargar_credenciales
# ---------------------------------------------------------------------------

class TestCargarCredenciales(unittest.TestCase):
    """Tests de la función cargar_credenciales()."""

    def test_variable_ausente_aborta(self):
        """Sin GOOGLE_APPLICATION_CREDENTIALS_JSON → die() → sys.exit(1)."""
        env = {k: v for k, v in os.environ.items()
               if k != "GOOGLE_APPLICATION_CREDENTIALS_JSON"}
        with patch.dict(os.environ, env, clear=True):
            with self.assertRaises(SystemExit) as ctx:
                mod.cargar_credenciales()
        self.assertEqual(ctx.exception.code, 1)

    def test_variable_vacia_aborta(self):
        """GOOGLE_APPLICATION_CREDENTIALS_JSON='' → die()."""
        with patch.dict(os.environ, {"GOOGLE_APPLICATION_CREDENTIALS_JSON": ""}):
            with self.assertRaises(SystemExit) as ctx:
                mod.cargar_credenciales()
        self.assertEqual(ctx.exception.code, 1)

    def test_json_malformado_aborta(self):
        """JSON inválido → die()."""
        with patch.dict(os.environ,
                        {"GOOGLE_APPLICATION_CREDENTIALS_JSON": "{not valid json"}):
            with self.assertRaises(SystemExit) as ctx:
                mod.cargar_credenciales()
        self.assertEqual(ctx.exception.code, 1)

    def test_json_valido_pero_sa_malformada_aborta(self):
        """JSON válido pero sin campos requeridos de SA → die()."""
        bad = json.dumps({"type": "service_account", "project_id": "x"})
        with patch.dict(os.environ,
                        {"GOOGLE_APPLICATION_CREDENTIALS_JSON": bad}):
            with self.assertRaises(SystemExit) as ctx:
                mod.cargar_credenciales()
        self.assertEqual(ctx.exception.code, 1)

    @patch("upload_backup_to_gcs.service_account.Credentials.from_service_account_info")
    def test_credencial_valida_devuelve_objeto(self, mock_from_info):
        """JSON de SA válido → devuelve objeto Credentials."""
        fake_creds = MagicMock()
        mock_from_info.return_value = fake_creds
        creds_json = json.dumps(FAKE_SA_INFO)
        with patch.dict(os.environ,
                        {"GOOGLE_APPLICATION_CREDENTIALS_JSON": creds_json}):
            result = mod.cargar_credenciales()
        self.assertIs(result, fake_creds)
        mock_from_info.assert_called_once()


# ---------------------------------------------------------------------------
# Tests de subir_directorio
# ---------------------------------------------------------------------------

class TestSubirDirectorio(unittest.TestCase):
    """Tests de la función subir_directorio()."""

    def _fake_creds(self):
        return MagicMock()

    @patch("upload_backup_to_gcs.storage.Client")
    def test_sin_sha256sums_aborta_antes_de_conectar(self, client):
        """El manifiesto debe ser obligatorio, no omitirse silenciosamente."""
        with tempfile.TemporaryDirectory() as tmp:
            bdir = make_backup_dir(tmp)
            os.remove(os.path.join(bdir, "SHA256SUMS"))
            with self.assertRaises(SystemExit) as ctx:
                mod.subir_directorio(bdir, "simulado", "blackout/", self._fake_creds())
        self.assertEqual(ctx.exception.code, 1)
        client.assert_not_called()

    @unittest.skipUnless(shutil.which("sha256sum"), "sha256sum no disponible")
    @patch("upload_backup_to_gcs.storage.Client")
    def test_checksums_tras_transferencia_simulada_detectan_alteracion(self, client):
        """Verifica bytes transferidos con el manifiesto generado por backup."""
        with tempfile.TemporaryDirectory() as tmp:
            bdir = make_backup_dir(tmp)
            blackout_backup.escribir_sha256sums(
                bdir,
                os.path.join(bdir, "aeth3r_db.dump"),
                os.path.join(bdir, "aeth3r_repo.bundle"),
            )
            remote = os.path.join(tmp, "remote")

            def blob_for(name):
                blob = MagicMock()

                def upload(path, *, if_generation_match):
                    self.assertEqual(if_generation_match, 0)
                    dest = os.path.join(remote, name)
                    os.makedirs(os.path.dirname(dest), exist_ok=True)
                    with open(path, "rb") as src, open(dest, "xb") as dst:
                        shutil.copyfileobj(src, dst)

                blob.upload_from_filename.side_effect = upload
                return blob

            client.return_value.bucket.return_value.blob.side_effect = blob_for
            uris = mod.subir_directorio(
                bdir, "simulado", "blackout/", self._fake_creds()
            )
            self.assertTrue(any(uri.endswith("/SHA256SUMS") for uri in uris))
            received = os.path.join(remote, "blackout", os.path.basename(bdir))
            # Eliminar el origen evita verificar accidentalmente la copia local.
            shutil.rmtree(bdir)

            def verify():
                return subprocess.run(
                    ["sha256sum", "-c", "SHA256SUMS"],
                    cwd=received, capture_output=True, text=True,
                )

            result = verify()
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertIn("aeth3r_db.dump: OK", result.stdout)
            self.assertIn("aeth3r_repo.bundle: OK", result.stdout)
            for name in ("aeth3r_db.dump", "aeth3r_repo.bundle"):
                with self.subTest(artefacto=name):
                    path = os.path.join(received, name)
                    with open(path, "rb") as f:
                        original = f.read()
                    with open(path, "ab") as f:
                        f.write(b"corruption")
                    self.assertNotEqual(verify().returncode, 0)
                    with open(path, "wb") as f:
                        f.write(original)

    def test_directorio_inexistente_aborta(self):
        """Si el backup_dir no existe → die()."""
        with self.assertRaises(SystemExit) as ctx:
            mod.subir_directorio("/no/existe", "mi-bucket", "blackout/",
                                 self._fake_creds())
        self.assertEqual(ctx.exception.code, 1)

    def test_artefacto_ausente_aborta(self):
        """Si falta un artefacto obligatorio antes de cualquier subida → die()."""
        with tempfile.TemporaryDirectory() as tmp:
            # Crear directorio con todos menos el primero
            bdir = make_backup_dir(tmp, REQUIRED[1:])
            with self.assertRaises(SystemExit) as ctx:
                mod.subir_directorio(bdir, "mi-bucket", "blackout/",
                                     self._fake_creds())
        self.assertEqual(ctx.exception.code, 1)

    @patch("upload_backup_to_gcs.storage.Client")
    def test_fallo_en_subida_aborta(self, mock_client_cls):
        """Si un blob.upload_from_filename lanza excepción → die()."""
        mock_blob = MagicMock()
        mock_blob.upload_from_filename.side_effect = Exception("403 Forbidden")
        mock_bucket = MagicMock()
        mock_bucket.blob.return_value = mock_blob
        mock_client = MagicMock()
        mock_client.bucket.return_value = mock_bucket
        mock_client_cls.return_value = mock_client

        with tempfile.TemporaryDirectory() as tmp:
            bdir = make_backup_dir(tmp)
            with self.assertRaises(SystemExit) as ctx:
                mod.subir_directorio(bdir, "mi-bucket", "blackout/",
                                     self._fake_creds())
        self.assertEqual(ctx.exception.code, 1)

    @patch("upload_backup_to_gcs.storage.Client")
    def test_fallo_al_crear_cliente_aborta(self, mock_client_cls):
        """Si storage.Client() lanza excepción → die()."""
        mock_client_cls.side_effect = Exception("bad credentials")
        with tempfile.TemporaryDirectory() as tmp:
            bdir = make_backup_dir(tmp)
            with self.assertRaises(SystemExit) as ctx:
                mod.subir_directorio(bdir, "mi-bucket", "blackout/",
                                     self._fake_creds())
        self.assertEqual(ctx.exception.code, 1)

    @patch("upload_backup_to_gcs.storage.Client")
    def test_happy_path_devuelve_uris(self, mock_client_cls):
        """Todos los artefactos presentes + bucket accesible → lista de URIs."""
        mock_blob = MagicMock()
        mock_blob.upload_from_filename.return_value = None
        mock_bucket = MagicMock()
        mock_bucket.blob.return_value = mock_blob
        mock_client = MagicMock()
        mock_client.bucket.return_value = mock_bucket
        mock_client_cls.return_value = mock_client

        with tempfile.TemporaryDirectory() as tmp:
            bdir = make_backup_dir(tmp)
            uris = mod.subir_directorio(bdir, "mi-bucket", "blackout/",
                                        self._fake_creds())

        self.assertEqual(len(uris), len(REQUIRED))
        for uri in uris:
            self.assertTrue(uri.startswith("gs://mi-bucket/blackout/"))
        self.assertEqual(
            mock_blob.upload_from_filename.call_count,
            len(REQUIRED),
        )
        for llamada in mock_blob.upload_from_filename.call_args_list:
            self.assertEqual(
                llamada.kwargs.get("if_generation_match"),
                0,
                "Cada objeto debe subirse con precondición create-only.",
            )

    @patch("upload_backup_to_gcs.storage.Client")
    def test_colision_de_objeto_aborta_sin_sobrescribir(self, mock_client_cls):
        """Un objeto existente produce 412 y debe abortar, nunca reemplazarlo."""
        precondition_failed = Exception("generation precondition failed")
        precondition_failed.code = 412
        mock_blob = MagicMock()
        mock_blob.upload_from_filename.side_effect = precondition_failed
        mock_bucket = MagicMock()
        mock_bucket.blob.return_value = mock_blob
        mock_client = MagicMock()
        mock_client.bucket.return_value = mock_bucket
        mock_client_cls.return_value = mock_client

        with tempfile.TemporaryDirectory() as tmp:
            bdir = make_backup_dir(tmp)
            ruta_local = os.path.join(bdir, REQUIRED[0])
            with self.assertRaises(SystemExit) as ctx:
                mod.subir_directorio(
                    bdir, "mi-bucket", "blackout/", self._fake_creds()
                )

        self.assertEqual(ctx.exception.code, 1)
        mock_blob.upload_from_filename.assert_called_once_with(
            ruta_local,
            if_generation_match=0,
        )
        self.assertEqual(mock_bucket.blob.call_count, 1)

    @patch("upload_backup_to_gcs.storage.Client")
    def test_happy_path_no_llama_reload_ni_create_bucket(self, mock_client_cls):
        """
        No debe llamar bucket.reload() ni client.create_bucket().
        Solo requiere storage.objectCreator, no storage.admin.
        """
        mock_blob = MagicMock()
        mock_blob.upload_from_filename.return_value = None
        mock_bucket = MagicMock()
        mock_bucket.blob.return_value = mock_blob
        mock_client = MagicMock()
        mock_client.bucket.return_value = mock_bucket
        mock_client_cls.return_value = mock_client

        with tempfile.TemporaryDirectory() as tmp:
            bdir = make_backup_dir(tmp)
            mod.subir_directorio(bdir, "mi-bucket", "blackout/",
                                 self._fake_creds())

        mock_bucket.reload.assert_not_called()
        mock_client.create_bucket.assert_not_called()

    @patch("upload_backup_to_gcs.storage.Client")
    def test_blob_names_incluyen_timestamp_dir(self, mock_client_cls):
        """Los nombres de blob deben incluir el nombre del directorio timestamp."""
        nombres_blob = []

        def capture_blob(name):
            nombres_blob.append(name)
            b = MagicMock()
            b.upload_from_filename.return_value = None
            return b

        mock_bucket = MagicMock()
        mock_bucket.blob.side_effect = capture_blob
        mock_client = MagicMock()
        mock_client.bucket.return_value = mock_bucket
        mock_client_cls.return_value = mock_client

        with tempfile.TemporaryDirectory() as tmp:
            bdir = make_backup_dir(tmp)
            ts_dir = os.path.basename(bdir)
            mod.subir_directorio(bdir, "mi-bucket", "blackout/",
                                 self._fake_creds())

        for nombre_blob in nombres_blob:
            self.assertIn(ts_dir, nombre_blob)


# ---------------------------------------------------------------------------
# Tests de pre_merge_backup.sh (orquestador)
# ---------------------------------------------------------------------------

class TestPreMergeBackupShell(unittest.TestCase):
    """
    Tests de caja negra para scripts/pre_merge_backup.sh via subprocess.
    Solo cubre los caminos que no requieren pg_dump ni git bundle reales.
    """

    def _run_script(self, env: dict) -> "subprocess.CompletedProcess":
        import subprocess
        script = os.path.join(
            os.path.dirname(__file__), "..", "scripts", "pre_merge_backup.sh"
        )
        return subprocess.run(
            ["bash", script],
            env=env,
            capture_output=True,
            text=True,
        )

    def test_sin_database_url_aborta(self):
        """Sin DATABASE_URL → exit 1 inmediato (fallo antes de ejecutar pg_dump)."""
        env = {k: v for k, v in os.environ.items() if k != "DATABASE_URL"}
        env.pop("DATABASE_URL", None)
        result = self._run_script(env)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("DATABASE_URL", result.stderr)

    def test_sin_gcs_creds_backup_falla_por_falta_pg_dump_env(self):
        """
        Sin DATABASE_URL pero con GOOGLE_APPLICATION_CREDENTIALS_JSON ausente,
        el script aborta en la verificación de DATABASE_URL antes de intentar GCS.
        Confirma que la lógica de guarda temprana funciona.
        """
        env = {k: v for k, v in os.environ.items()}
        env.pop("DATABASE_URL", None)
        env.pop("GOOGLE_APPLICATION_CREDENTIALS_JSON", None)
        result = self._run_script(env)
        self.assertNotEqual(result.returncode, 0)

    def test_sin_credenciales_gcs_completa_backup_local_y_omite_subida(self):
        """
        Con backup local simulado y GCS ausente/vacío, el orquestador debe
        terminar con éxito, conservar el directorio local y no invocar uploader.
        Se ejecuta una copia del script dentro de un repo temporal: no crea
        artefactos en el workspace ni requiere DATABASE_URL real.
        """
        source_script = os.path.join(
            os.path.dirname(__file__), "..", "scripts", "pre_merge_backup.sh"
        )

        for gcs_value in (None, ""):
            with self.subTest(gcs_value="unset" if gcs_value is None else "empty"):
                with tempfile.TemporaryDirectory() as tmp:
                    repo = os.path.join(tmp, "repo")
                    scripts_dir = os.path.join(repo, "scripts")
                    fake_bin = os.path.join(tmp, "bin")
                    os.makedirs(scripts_dir)
                    os.makedirs(fake_bin)
                    copied_script = os.path.join(scripts_dir, "pre_merge_backup.sh")
                    shutil.copy2(source_script, copied_script)

                    call_log = os.path.join(tmp, "python-calls.log")
                    fake_python = os.path.join(fake_bin, "python3")
                    with open(fake_python, "w", encoding="utf-8") as f:
                        f.write(
                            "#!/usr/bin/env bash\n"
                            "set -eu\n"
                            "printf '%s\\n' \"$*\" >> \"$FAKE_PYTHON_CALL_LOG\"\n"
                            "case \"$(basename \"$1\")\" in\n"
                            "  blackout_backup.py)\n"
                            "    shift\n"
                            "    while [[ $# -gt 0 ]]; do\n"
                            "      if [[ \"$1\" == '--output-dir' ]]; then\n"
                            "        mkdir -p \"$2\"\n"
                            "        exit 0\n"
                            "      fi\n"
                            "      shift\n"
                            "    done\n"
                            "    exit 90\n"
                            "    ;;\n"
                            "  upload_backup_to_gcs.py)\n"
                            "    echo 'unexpected GCS upload invocation' >&2\n"
                            "    exit 91\n"
                            "    ;;\n"
                            "  *) exit 92 ;;\n"
                            "esac\n"
                        )
                    os.chmod(fake_python, 0o755)

                    env = os.environ.copy()
                    env.pop("GOOGLE_APPLICATION_CREDENTIALS_JSON", None)
                    if gcs_value is not None:
                        env["GOOGLE_APPLICATION_CREDENTIALS_JSON"] = gcs_value
                    env["DATABASE_URL"] = "postgresql:///isolated_test_only"
                    env["FAKE_PYTHON_CALL_LOG"] = call_log
                    env["PATH"] = fake_bin + os.pathsep + env.get("PATH", "")

                    result = subprocess.run(
                        ["bash", copied_script],
                        env=env,
                        capture_output=True,
                        text=True,
                    )

                    self.assertEqual(
                        result.returncode,
                        0,
                        f"El camino sin GCS debe terminar bien. stderr={result.stderr}",
                    )
                    self.assertIn("La subida a GCS se omite", result.stdout)
                    self.assertIn("SOLO en el entorno local", result.stdout)
                    backup_dirs = [
                        nombre
                        for nombre in os.listdir(repo)
                        if nombre.startswith("backup_blackout_")
                    ]
                    self.assertEqual(len(backup_dirs), 1)

                    with open(call_log, encoding="utf-8") as f:
                        python_calls = f.read().splitlines()
                    self.assertEqual(len(python_calls), 1)
                    self.assertIn("blackout_backup.py", python_calls[0])
                    self.assertNotIn("upload_backup_to_gcs.py", python_calls[0])


# ---------------------------------------------------------------------------
# Tests de install_pre_merge_hook.sh
# ---------------------------------------------------------------------------

class TestInstallPreMergeHook(unittest.TestCase):
    """
    Verifica que install_pre_merge_hook.sh instala el hook correctamente
    y que el hook instalado es ejecutable y contiene la referencia correcta.
    """

    def test_hook_source_existe_y_es_ejecutable(self):
        """scripts/hooks/pre-merge-commit debe existir y ser ejecutable."""
        hook_src = os.path.join(
            os.path.dirname(__file__), "..", "scripts", "hooks", "pre-merge-commit"
        )
        self.assertTrue(os.path.isfile(hook_src),
                        f"No encontrado: {hook_src}")
        self.assertTrue(os.access(hook_src, os.X_OK),
                        f"No ejecutable: {hook_src}")

    def test_hook_source_referencia_pre_merge_backup(self):
        """El hook fuente debe invocar pre_merge_backup.sh."""
        hook_src = os.path.join(
            os.path.dirname(__file__), "..", "scripts", "hooks", "pre-merge-commit"
        )
        with open(hook_src) as f:
            contenido = f.read()
        self.assertIn("pre_merge_backup.sh", contenido)

    def test_install_script_existe(self):
        """scripts/install_pre_merge_hook.sh debe existir."""
        installer = os.path.join(
            os.path.dirname(__file__), "..", "scripts", "install_pre_merge_hook.sh"
        )
        self.assertTrue(os.path.isfile(installer))


if __name__ == "__main__":
    unittest.main()
