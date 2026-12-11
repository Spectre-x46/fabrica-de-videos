"""El modo final no acepta estimaciones ni excepciones de otra voz."""

import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from productor.base import RAIZ
from productor.anclas import ErrorAnclas, validar_tiempos


class AnclasTest(unittest.TestCase):
    def setUp(self):
        self.carpeta = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.anclas = self.carpeta / "anclas.json"
        self.palabras = self.carpeta / "palabras.json"
        self.salida = self.carpeta / "tiempos.json"
        self.voz = self.carpeta / "voz.wav"
        self.voz.write_bytes(b"voz sintetica para verificar procedencia")
        self.anclas.write_text(
            json.dumps(
                [
                    {"id": "s01_a", "escena": "S01", "dice": "hola"},
                    {"id": "s01_b", "escena": "S01", "dice": "fin"},
                ]
            )
        )
        self.palabras.write_text(
            json.dumps(
                [
                    {"p": "hola", "ini": 0, "fin": 0.4},
                    {"p": "fin", "ini": 1.5, "fin": 2},
                ]
            )
        )
        self.enterContext(patch("socket.socket.connect", side_effect=AssertionError("sin_red")))

    def correr(self, *opciones):
        return subprocess.run(
            [
                sys.executable,
                "-I",
                str(RAIZ / "fabrica/herramientas/anclas.py"),
                str(self.anclas),
                str(self.palabras),
                str(self.salida),
                *opciones,
            ],
            capture_output=True,
            text=True,
            timeout=15,
        )

    def insertar_faltante(self):
        valores = json.loads(self.anclas.read_text())
        valores.insert(1, {"id": "s01_manual", "escena": "S01", "dice": "no esta"})
        self.anclas.write_text(json.dumps(valores))

    def test_anclas_medidas_conservan_instante(self):
        resultado = self.correr()
        self.assertEqual(resultado.returncode, 0, resultado.stderr)
        tiempos = json.loads(self.salida.read_text())
        self.assertEqual(tiempos["anclas"], {"s01_a": 0, "s01_b": 1.5})
        self.assertEqual(tiempos["interpoladas"], [])
        validar_tiempos(tiempos)

    def test_estimadas_solo_preview_y_salida_previa_intacta(self):
        self.insertar_faltante()
        self.salida.write_text("aprobado")
        resultado = self.correr()
        self.assertEqual(resultado.returncode, 3, resultado.stderr)
        self.assertEqual(self.salida.read_text(), "aprobado")
        resultado = self.correr("--modo", "preview")
        self.assertEqual(resultado.returncode, 0, resultado.stderr)
        tiempos = json.loads(self.salida.read_text())
        self.assertEqual(tiempos["interpoladas"], ["s01_manual"])
        with self.assertRaises(ErrorAnclas) as fallo:
            validar_tiempos(tiempos, "produccion")
        self.assertEqual(fallo.exception.salida, 3)
        validar_tiempos(tiempos, "preview")

    def test_entradas_vacias_invertidas_nan(self):
        invalidos = [
            [],
            [{"p": "hola", "ini": 2, "fin": 1}],
            [{"p": "hola", "ini": 0, "fin": float("nan")}],
        ]
        for valor in invalidos:
            with self.subTest(valor=valor):
                self.palabras.write_text(json.dumps(valor))
                resultado = self.correr()
                self.assertEqual(resultado.returncode, 2, resultado.stderr)
                self.assertFalse(self.salida.exists())

    def test_excepcion_hash_y_cambio_de_voz(self):
        self.insertar_faltante()
        documento = self.carpeta / "excepcion.json"
        documento.write_text(
            json.dumps(
                {
                    "schema_version": 1,
                    "items": [
                        {
                            "anchor_id": "s01_manual",
                            "time": 0.8,
                            "reason": "revisada sobre forma de onda",
                            "author": "prueba",
                            "voice_hash": hashlib.sha256(self.voz.read_bytes()).hexdigest(),
                            "transcript_hash": hashlib.sha256(
                                self.palabras.read_bytes()
                            ).hexdigest(),
                        }
                    ],
                }
            )
        )
        resultado = self.correr("--excepciones", str(documento), "--voz", str(self.voz))
        self.assertEqual(resultado.returncode, 0, resultado.stderr)
        tiempos = json.loads(self.salida.read_text())
        self.assertEqual(tiempos["anclas"]["s01_manual"], 0.8)
        self.assertEqual(tiempos["interpoladas"], [])
        validar_tiempos(tiempos, carpeta=self.carpeta)
        anterior = self.salida.read_bytes()
        self.voz.write_bytes(b"voz diferente")
        with self.assertRaises(ErrorAnclas) as fallo:
            validar_tiempos(tiempos, carpeta=self.carpeta)
        self.assertEqual(fallo.exception.salida, 3)
        resultado = self.correr("--excepciones", str(documento), "--voz", str(self.voz))
        self.assertEqual(resultado.returncode, 3)
        self.assertEqual(self.salida.read_bytes(), anterior)

    def test_armador_real_rechaza_estimadas_antes_de_escribir(self):
        self.insertar_faltante()
        self.assertEqual(self.correr("--modo", "preview").returncode, 0)
        destino = self.carpeta / "render/S01"
        resultado = subprocess.run(
            [
                sys.executable,
                "-I",
                str(RAIZ / "fabrica/herramientas/armar_escena.py"),
                str(self.carpeta),
                "S01",
            ],
            capture_output=True,
            text=True,
            timeout=15,
        )
        self.assertEqual(resultado.returncode, 3, resultado.stderr)
        self.assertEqual(json.loads(resultado.stderr)["code"], "anclas_estimadas")
        self.assertFalse(destino.exists())


if __name__ == "__main__":
    unittest.main()
