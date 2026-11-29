"""
Regresión D3 (congelar aeth3r_os/): el GenesisArchitect ("capacidad divina"
expuesta en GOD MODE sin auth vía /api/architect/write y /api/architect/delete)
es el ÚNICO entrypoint restante capaz de sobrescribir/borrar el sustrato real
dentro de aeth3r_os/. Misma política que bootstrap (--force) y boot (--run):
tocar el sustrato exige flag explícito `allow_substrate=True`.

Garantías congeladas en la suite:

  G1. write_file dentro de aeth3r_os/ SIN flag → bloqueado (error D3),
      el archivo NO se crea.
  G2. delete_file dentro de aeth3r_os/ SIN flag → bloqueado (error D3),
      el archivo existente NO se borra.
  G3. write/delete FUERA del sustrato siguen funcionando sin flag.
  G4. write_file con allow_substrate=True SÍ escribe en el sustrato
      (override consciente disponible).

Todo se ejecuta contra un root temporal para no ensuciar el repo.
"""

import os
import tempfile
import unittest
from pathlib import Path

from aeth3r_os.GENESIS.architect import GenesisArchitect


class TestArchitectSubstrateGuard(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="architect_guard_")
        substrate = Path(self.tmp) / "aeth3r_os"
        substrate.mkdir(parents=True)
        # Archivo de sustrato preexistente (simula código rico versionado).
        self.existing = substrate / "boot.py"
        self.existing.write_text("# rich substrate\nVALUE = 42\n", encoding="utf-8")
        self.arch = GenesisArchitect(self.tmp)

    def tearDown(self):
        import shutil
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_g1_write_substrate_blocked_without_flag(self):
        target = "aeth3r_os/nuevo_modulo.py"
        result = self.arch.write_file(target, "# generado")
        self.assertIn("error", result)
        self.assertIn("D3", result["error"])
        self.assertFalse((Path(self.tmp) / target).exists())

    def test_g1b_overwrite_existing_substrate_blocked(self):
        before = self.existing.read_bytes()
        result = self.arch.write_file("aeth3r_os/boot.py", "# PISADO")
        self.assertIn("error", result)
        self.assertEqual(self.existing.read_bytes(), before)

    def test_g2_delete_substrate_blocked_without_flag(self):
        result = self.arch.delete_file("aeth3r_os/boot.py")
        self.assertIn("error", result)
        self.assertIn("D3", result["error"])
        self.assertTrue(self.existing.exists())

    def test_g3_write_outside_substrate_allowed(self):
        result = self.arch.write_file("core/extensions/foo.py", "# ok")
        self.assertTrue(result.get("success"))
        self.assertTrue((Path(self.tmp) / "core/extensions/foo.py").exists())

    def test_g3b_delete_outside_substrate_allowed(self):
        outside = Path(self.tmp) / "scratch.txt"
        outside.write_text("x", encoding="utf-8")
        result = self.arch.delete_file("scratch.txt")
        self.assertTrue(result.get("success"))
        self.assertFalse(outside.exists())

    def test_g4_write_substrate_allowed_with_flag(self):
        result = self.arch.write_file(
            "aeth3r_os/nuevo_modulo.py", "# consciente", allow_substrate=True
        )
        self.assertTrue(result.get("success"))
        self.assertTrue((Path(self.tmp) / "aeth3r_os/nuevo_modulo.py").exists())

    def test_g4b_delete_substrate_allowed_with_flag(self):
        result = self.arch.delete_file("aeth3r_os/boot.py", allow_substrate=True)
        self.assertTrue(result.get("success"))
        self.assertFalse(self.existing.exists())


if __name__ == "__main__":
    unittest.main()
