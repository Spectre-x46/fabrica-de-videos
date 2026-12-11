"""Ejercer armado real con recursos sintéticos y recuperación de fallos."""

import hashlib
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from productor.base import RAIZ


class RecursosTest(unittest.TestCase):
    def setUp(self):
        self.temporal = self.enterContext(tempfile.TemporaryDirectory())
        self.raiz = Path(self.temporal)
        self.produccion = self.raiz / "produccion"
        self.escena = self.produccion / "escenas/S01"
        self.escena.mkdir(parents=True)
        self.salida = self.raiz / "armado"
        self.componentes = self.raiz / "componentes"
        (self.componentes / "recursos").mkdir(parents=True)
        (self.componentes / "recursos/grano.png").write_bytes(b"textura")
        (self.componentes / "base.css").write_text("body { margin:0 }")
        (self.componentes / "base.js").write_text("function utiles() {return {}}")
        self.gsap = self.raiz / "gsap.min.js"
        self.gsap.write_text("// GSAP simulado: el test valida armado, no render")
        (self.produccion / "tiempos.json").write_text(
            json.dumps({"anclas": {"s01_a": 0}, "escenas": {"S01": [0, 1]}})
        )
        (self.produccion / "imagen.png").write_bytes("imagen sintética".encode())
        (self.escena / "escena.json").write_text(
            json.dumps({"recursos": {"imagen.png": "imagen.png"}})
        )
        (self.escena / "marcado.html").write_text('<img src="{{BASE}}imagen.png">')
        (self.escena / "construir.js").write_text("function construir() {}")
        self.script = RAIZ / "fabrica/herramientas/armar_escena.py"
        spec = importlib.util.spec_from_file_location("armado_en_prueba", self.script)
        self.modulo = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(self.modulo)
        self.modulo.COMP, self.modulo.GSAP = str(self.componentes), str(self.gsap)
        self.enterContext(patch("socket.socket.connect", side_effect=AssertionError("sin_red")))

    def armar(self):
        with patch.object(
            sys,
            "argv",
            [str(self.script), str(self.produccion), "S01", "--salida", str(self.salida)],
        ):
            self.modulo.main()

    def test_armado_completo_y_hashes(self):
        self.armar()
        self.assertIn('src="imagen.png"', (self.salida / "index.html").read_text())
        manifiesto = json.loads((self.salida / "recursos-manifiesto.json").read_text())
        self.assertTrue(manifiesto["archivos"])
        for registro in manifiesto["archivos"]:
            self.assertEqual(
                registro["sha256"],
                hashlib.sha256((self.salida / registro["path"]).read_bytes()).hexdigest(),
            )

    def test_faltante_conserva_destino(self):
        self.salida.mkdir()
        (self.salida / "index.html").write_text("aprobado anterior")
        (self.produccion / "imagen.png").unlink()
        with self.assertRaises(self.modulo.RECURSOS.ErrorRecursos) as fallo:
            self.armar()
        self.assertEqual(fallo.exception.salida, 3)
        self.assertEqual((self.salida / "index.html").read_text(), "aprobado anterior")

    def test_destino_limpio_con_respaldo(self):
        self.salida.mkdir()
        (self.salida / "obsoleto.png").write_bytes(b"conservar en respaldo")
        self.armar()
        self.assertFalse((self.salida / "obsoleto.png").exists())
        respaldos = list(self.raiz.glob("armado.anterior-*"))
        self.assertEqual(len(respaldos), 1)
        self.assertEqual((respaldos[0] / "obsoleto.png").read_bytes(), b"conservar en respaldo")

    def test_error_copia_preserva_salida(self):
        self.salida.mkdir()
        (self.salida / "index.html").write_text("aprobado")
        with patch.object(self.modulo.shutil, "copy2", side_effect=OSError("sin espacio")):
            with self.assertRaises(OSError):
                self.armar()
        self.assertEqual((self.salida / "index.html").read_text(), "aprobado")
        self.assertFalse(list(self.raiz.glob(".armado-*")))

    def test_error_publicacion_restaura_respaldo(self):
        self.salida.mkdir()
        (self.salida / "index.html").write_text("aprobado")
        reemplazar = self.modulo.RECURSOS.os.replace

        def fallar_al_publicar(origen, destino):
            if Path(origen).name.startswith(".armado-") and Path(destino) == self.salida:
                raise OSError("fallo al publicar")
            return reemplazar(origen, destino)

        with patch.object(self.modulo.RECURSOS.os, "replace", side_effect=fallar_al_publicar):
            with self.assertRaises(OSError):
                self.armar()
        self.assertEqual((self.salida / "index.html").read_text(), "aprobado")
        self.assertFalse(list(self.raiz.glob(".armado-*")))

    def test_colision_y_escape(self):
        for destino, origen in (
            ("../fuera.png", "imagen.png"),
            ("index.html", "imagen.png"),
            ("grano.png", "imagen.png"),
            ("imagen.png", "../privado.png"),
        ):
            with self.subTest(destino=destino, origen=origen):
                (self.escena / "escena.json").write_text(
                    json.dumps({"recursos": {destino: origen}})
                )
                with self.assertRaises(self.modulo.RECURSOS.ErrorRecursos) as fallo:
                    self.armar()
                self.assertEqual(fallo.exception.salida, 2)
        self.assertFalse(self.salida.exists())

    def test_cli_real_faltante_codigo_tres(self):
        (self.produccion / "imagen.png").unlink()
        resultado = subprocess.run(
            [
                sys.executable,
                "-I",
                str(self.script),
                str(self.produccion),
                "S01",
                "--salida",
                str(self.salida),
            ],
            capture_output=True,
            text=True,
            timeout=15,
        )
        self.assertEqual(resultado.returncode, 3)
        self.assertFalse(self.salida.exists())
        self.assertEqual(json.loads(resultado.stderr)["code"], "recurso_faltante")


if __name__ == "__main__":
    unittest.main()
