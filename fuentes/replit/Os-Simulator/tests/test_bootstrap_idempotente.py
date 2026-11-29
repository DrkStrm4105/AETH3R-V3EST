"""
Regresión D3 (congelar aeth3r_os/): la salvaguarda anti-borrado de código real
debe quedar congelada en la suite, no verificada solo a mano.

Dos garantías que ya costaron una pérdida real (13 archivos pisados + 7 stubs
vacíos, ver replit.md Gotchas → "Entrypoints generadores / destructivos"):

  G1. `Aeth3RBootstrap(force=False).create_universe()` es IDEMPOTENTE:
      sobre un `aeth3r_os/` con archivos existentes NO cambia su contenido
      (md5/bytes) y NUNCA vacía un `__init__.py` existente. Solo crea lo
      AUSENTE. Sobrescribir exige `--force` explícito.

  G2. `aeth3r_os/boot.py` SIN `--run` sale limpio (exit 0) sin arrancar el
      daemon `heartbeat` ni sus efectos colaterales.

El bootstrap se ejecuta SIEMPRE contra un directorio temporal (override de
`bootstrap.root`) para no ensuciar el repo.
"""

import hashlib
import importlib
import os
import shutil
import subprocess
import sys
import tempfile
import unittest


REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _md5(path):
    with open(path, "rb") as f:
        return hashlib.md5(f.read()).hexdigest()


class BootstrapIdempotenteTests(unittest.TestCase):
    """G1: el bootstrap sin --force jamás pisa ni vacía sustrato existente."""

    def setUp(self):
        if REPO_ROOT not in sys.path:
            sys.path.insert(0, REPO_ROOT)
        self.bootstrap_mod = importlib.import_module("bootstrap_aeth3r")
        self.tmp = tempfile.mkdtemp(prefix="aeth3r_bootstrap_test_")
        # Sustrato "rico" preexistente que NO debe ser tocado por force=False.
        self.kernel_dir = os.path.join(self.tmp, "OS_KERNEL")
        os.makedirs(self.kernel_dir)
        self.rich_file = os.path.join(self.kernel_dir, "ontology.py")
        self.rich_content = (
            "# SUSTRATO RICO VERSIONADO - NO PISAR\n"
            "class TriviticEngine:\n"
            "    SECRET = 'esto-no-debe-desaparecer'\n"
        )
        with open(self.rich_file, "w", encoding="utf-8") as f:
            f.write(self.rich_content)
        # __init__.py existente CON contenido (no debe quedar vacío).
        self.init_file = os.path.join(self.kernel_dir, "__init__.py")
        self.init_content = "# init con contenido vivo\nVERSION = '2.0-rico'\n"
        with open(self.init_file, "w", encoding="utf-8") as f:
            f.write(self.init_content)

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def _run_bootstrap(self, force):
        boot = self.bootstrap_mod.Aeth3RBootstrap(force=force)
        boot.root = self.tmp  # nunca tocar el aeth3r_os/ real
        # silenciar el ruido de prints del Big Bang
        import io
        from contextlib import redirect_stdout

        with redirect_stdout(io.StringIO()):
            boot.create_universe()
        return boot

    def test_force_false_no_pisa_archivo_existente(self):
        """El contenido (md5) de un archivo existente NO cambia con force=False."""
        before = _md5(self.rich_file)
        self._run_bootstrap(force=False)
        after = _md5(self.rich_file)
        self.assertEqual(before, after, "force=False pisó un archivo existente")
        with open(self.rich_file, encoding="utf-8") as f:
            self.assertEqual(f.read(), self.rich_content)

    def test_force_false_no_vacia_init_existente(self):
        """Un `__init__.py` con contenido NO queda vacío tras force=False."""
        before = _md5(self.init_file)
        self._run_bootstrap(force=False)
        after = _md5(self.init_file)
        self.assertEqual(before, after, "force=False vació un __init__.py existente")
        self.assertGreater(
            os.path.getsize(self.init_file), 0, "__init__.py existente quedó vacío"
        )

    def test_force_false_crea_lo_ausente(self):
        """Idempotente no significa inerte: SÍ crea archivos que faltan."""
        boot = self._run_bootstrap(force=False)
        # heartbeat.py no existía → debe haberse creado.
        created = os.path.join(self.kernel_dir, "heartbeat.py")
        self.assertTrue(os.path.exists(created), "no creó archivo ausente esperado")
        # y registró el archivo existente como conservado (no pisado).
        self.assertIn("OS_KERNEL/ontology.py", boot.skipped)

    def test_force_true_si_sobrescribe(self):
        """La vía destructiva sigue disponible SOLO con force=True explícito."""
        before = _md5(self.rich_file)
        self._run_bootstrap(force=True)
        after = _md5(self.rich_file)
        self.assertNotEqual(
            before, after, "force=True debería haber regenerado el archivo"
        )


class BootEntrypointCongeladoTests(unittest.TestCase):
    """G2: boot.py sin --run no arranca nada."""

    def test_boot_sin_run_sale_limpio(self):
        boot_py = os.path.join(REPO_ROOT, "aeth3r_os", "boot.py")
        env = dict(os.environ)
        # numpy del sustrato requiere libstdc++ (ver replit.md Gotchas).
        try:
            libdir = subprocess.check_output(
                ["gcc", "--print-file-name=libstdc++.so.6"], text=True
            ).strip()
            libdir = os.path.dirname(libdir)
            existing = env.get("LD_LIBRARY_PATH", "")
            env["LD_LIBRARY_PATH"] = (
                f"{libdir}:{existing}" if existing else libdir
            )
        except Exception:
            pass
        proc = subprocess.run(
            [sys.executable, boot_py],
            cwd=REPO_ROOT,
            env=env,
            capture_output=True,
            text=True,
            timeout=60,
        )
        self.assertEqual(
            proc.returncode, 0, f"boot.py sin --run no salió 0: {proc.stderr}"
        )
        self.assertIn("CONGELADO", proc.stdout)
        # No debe haber arrancado el sistema (ese print vive tras --run).
        self.assertNotIn("SISTEMA CRONO-ONTOLÓGICO ACTIVO", proc.stdout)


if __name__ == "__main__":
    unittest.main()
