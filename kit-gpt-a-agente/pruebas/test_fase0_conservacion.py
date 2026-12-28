"""Regresiones de Fase 0 por CLI: solo se usan tarjetas y datos sintéticos."""

import pathlib
import re
import subprocess
import sys
import tempfile
import unittest


KIT = pathlib.Path(__file__).resolve().parents[1]


class ConservacionFase0(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.base = pathlib.Path(tmp.name) / "PRUEBA"
        self.cli("hoja", "--id", "AGT-PRUEBA", "--nombre", "Prueba de conservación")

    def cli(self, accion, *args):
        p = subprocess.run(
            [sys.executable, "-I", str(KIT / "herramientas" / "fase0.py"),
             accion, str(self.base), *map(str, args)],
            cwd=KIT, text=True, capture_output=True,
        )
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        return p.stdout

    def test_importaciones_no_pisan_y_repetir_no_duplica(self):
        retorno = self.base / "entrada.md"
        for revision in ("primera", "segunda", "tercera", "segunda"):
            retorno.write_text(
                f"<<<INSTRUCCIONES\nInstrucción {revision}.\nINSTRUCCIONES>>>\n"
                f"<<<S01\nRespuesta {revision}.\nS01>>>\n", encoding="utf-8")
            self.cli("importar", retorno)

        instrucciones = next(self.base.glob("fuentes/instrucciones.editor.md")).parent
        esperadas = {
            "instrucciones.md": "Instrucción primera.\n",
            "instrucciones.editor.md": "Instrucción segunda.\n",
            "instrucciones.editor.2.md": "Instrucción tercera.\n",
        }
        self.assertEqual(
            {p.name: p.read_bytes() for p in instrucciones.glob("instrucciones*.md")},
            {nombre: valor.encode("utf-8") for nombre, valor in esperadas.items()},
        )

        respuestas = self.base / "respuestas" / "gpt"
        alternativas = [p for p in respuestas.glob("S01.*.md")
                        if re.fullmatch(r"S01\.\d{4}-\d{2}-\d{2}\.md", p.name)]
        self.assertEqual(len(alternativas), 1)
        segunda, = alternativas
        tercera = segunda.with_name(f"{segunda.stem}.2.md")
        self.assertEqual(
            {p.name: p.read_bytes() for p in respuestas.glob("S01*.md")},
            {"S01.md": b"Respuesta primera.\n", segunda.name: b"Respuesta segunda.\n",
             tercera.name: b"Respuesta tercera.\n"},
        )

    def test_regenerar_preserva_una_vuelta_con_solo_el_nombre_editado(self):
        original = self.base / "FASE0_RETORNO.md"
        alternativa = self.base / "FASE0_RETORNO.nuevo.md"
        plantilla = original.read_bytes()
        editada = plantilla.replace(b"Prueba de conservaci", b"Nombre anotado / Prueba de conservaci")
        self.assertNotEqual(editada, plantilla)
        original.write_bytes(editada)
        self.cli("hoja")
        self.assertEqual(original.read_bytes(), editada)
        self.assertEqual(alternativa.read_bytes(), plantilla)

    def test_regenerar_guarda_todas_las_vueltas_e_indica_la_correcta(self):
        original = self.base / "FASE0_RETORNO.md"
        alternativa = self.base / "FASE0_RETORNO.nuevo.md"
        ultima = self.base / "FASE0_RETORNO.nuevo.2.md"
        plantilla = original.read_bytes()
        self.cli("hoja")  # La plantilla idéntica no genera copias.
        self.assertFalse(alternativa.exists())

        primera = plantilla.replace(b"\n\nS01>>>", b"\nPrimera respuesta.\nS01>>>")
        self.assertNotEqual(primera, plantilla)
        original.write_bytes(primera)
        self.cli("hoja")
        respuesta = alternativa.read_bytes().replace(b"\n\nS01>>>", b"\nRespuesta ya recogida.\nS01>>>")
        self.assertNotEqual(respuesta, plantilla)
        alternativa.write_bytes(respuesta)
        self.cli("hoja")
        self.cli("hoja")
        self.assertEqual(original.read_bytes(), primera)
        self.assertEqual(alternativa.read_bytes(), respuesta)
        self.assertEqual(ultima.read_bytes(), plantilla)
        self.assertEqual(set(self.base.glob("FASE0_RETORNO*.md")), {original, alternativa, ultima})
        guia = (self.base / "FASE0_HOJA.md").read_text(encoding="utf-8")
        self.assertIn(f"importar {self.base.as_posix()} {ultima.as_posix()}", guia)


if __name__ == "__main__":
    unittest.main()
