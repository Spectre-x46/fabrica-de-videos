"""Mezclas sintéticas reales con FFmpeg; nunca voz clonada ni servicios."""

import json
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch

from productor.base import RAIZ
from productor.media import duracion, sondear
from productor.mezcla import ErrorMezcla, medir

PYTHON = RAIZ / ".venv-analisis/bin/python"
SCRIPT = RAIZ / "fabrica/herramientas/mezclar_escena.py"


class MezclaTest(unittest.TestCase):
    def setUp(self):
        self.raiz = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.prod = self.raiz / "produccion"
        self.prod.mkdir()
        self.salida = self.raiz / "mezcla.wav"
        for destino in (
            "socket.create_connection",
            "socket.socket.connect",
            "urllib.request.urlopen",
        ):
            self.enterContext(patch(destino, side_effect=AssertionError("red_prohibida")))
        self.audio("voz.wav", "sine=frequency=440:duration=2")
        self.audio("cama.wav", "sine=frequency=220:duration=0.05")
        (self.prod / "tiempos.json").write_text(
            json.dumps(dict(escenas={"S01": [0, 2]}, anclas={}))
        )
        self.sonido = dict(
            voz="../voz.wav", cues=[dict(archivo="../cama.wav", puntos=[[0, -20], [2, -20]])]
        )
        self.configurar()

    def audio(self, nombre, fuente):
        subprocess.run(
            [
                "ffmpeg",
                "-v",
                "error",
                "-y",
                "-f",
                "lavfi",
                "-i",
                fuente,
                "-ar",
                "48000",
                "-ac",
                "2",
                str(self.raiz / nombre),
            ],
            capture_output=True,
            check=True,
            timeout=10,
        )

    def configurar(self):
        (self.prod / "sonido.json").write_text(json.dumps(self.sonido))

    def cli(self, *flags):
        return subprocess.run(
            [str(PYTHON), "-I", str(SCRIPT), str(self.prod), "S01", str(self.salida), *flags],
            capture_output=True,
            text=True,
            timeout=30,
        )

    def test_cama_corta_progreso_stems_y_aac_medido(self):
        resultado = self.cli()
        self.assertEqual(resultado.returncode, 0, resultado.stderr)
        informe = json.loads(resultado.stdout)
        self.assertEqual(informe["state"], "cumple")
        self.assertEqual(informe["review_state"], "pendiente")
        self.assertLessEqual(informe["true_peak_dbtp"], -1)
        self.assertLessEqual(abs(informe["integrated_lufs"] + 14), 1)
        for relativa in ("mezcla.wav", "mezcla.stems/voz.wav", "mezcla.stems/acompanamiento.wav"):
            self.assertAlmostEqual(duracion(sondear(self.raiz / relativa)), 2, places=3)
        final = medir(self.raiz / "mezcla.control.m4a", exigir=True)
        self.assertEqual(final["sha256"], informe["sha256"])
        self.assertEqual(
            json.loads((self.raiz / "mezcla.niveles.json").read_text())["state"], "cumple"
        )

    def test_vacio_corrupto_y_voz_corta_preservan(self):
        self.salida.write_bytes(b"aprobado")
        for contenido, codigo in (
            (b"", "audio_no_decodificable"),
            (b"corrupto", "audio_no_decodificable"),
        ):
            (self.raiz / "cama.wav").write_bytes(contenido)
            resultado = self.cli()
            self.assertEqual(resultado.returncode, 3, resultado.stderr)
            self.assertEqual(json.loads(resultado.stderr)["code"], codigo)
            self.assertEqual(self.salida.read_bytes(), b"aprobado")
        self.audio("cama.wav", "anullsrc=r=48000:cl=stereo:d=0.01")
        self.audio("voz.wav", "sine=frequency=440:duration=0.4")
        resultado = self.cli()
        self.assertEqual(resultado.returncode, 3)
        self.assertEqual(json.loads(resultado.stderr)["code"], "duracion_voz_incompatible")
        self.assertEqual(self.salida.read_bytes(), b"aprobado")

    def test_silencio_no_normaliza_ni_inventa_lufs(self):
        self.audio("voz.wav", "anullsrc=r=48000:cl=stereo:d=2")
        self.sonido["cues"] = []
        self.configurar()
        resultado = self.cli()
        self.assertEqual(resultado.returncode, 0, resultado.stderr)
        informe = json.loads(resultado.stdout)
        self.assertEqual(informe["state"], "no_medible")
        self.assertEqual(informe["normalization"], "omitida_silencio")
        self.assertIsNone(informe["integrated_lufs"])
        self.assertIsNone(informe["true_peak_dbtp"])

    def test_entrada_sin_normalizar_fuera_de_limites(self):
        resultado = self.cli("--sin-normalizar", "--sin-musica")
        self.assertEqual(resultado.returncode, 0, resultado.stderr)
        self.assertEqual(json.loads(resultado.stdout)["state"], "fuera_de_limites")
        with self.assertRaises(ErrorMezcla) as error:
            medir(self.raiz / "mezcla.control.m4a", exigir=True)
        self.assertEqual(error.exception.codigo, "niveles_audio_fuera_de_limites")

    def test_pausas_y_stems_sin_ducking_ni_cambios_voz(self):
        self.audio(
            "voz.wav", "aevalsrc=if(between(t\\,0.5\\,1.5)\\,0\\,0.1*sin(2*PI*440*t)):s=48000:d=2"
        )
        resultado = self.cli("--sin-normalizar")
        self.assertEqual(resultado.returncode, 0, resultado.stderr)
        stem = self.raiz / "mezcla.stems/voz.wav"
        volumen = subprocess.run(
            [
                "ffmpeg",
                "-hide_banner",
                "-ss",
                "0.6",
                "-t",
                "0.6",
                "-i",
                str(stem),
                "-af",
                "volumedetect",
                "-f",
                "null",
                "-",
            ],
            capture_output=True,
            text=True,
            check=True,
            timeout=10,
        ).stderr
        self.assertIn("max_volume: -91.0 dB", volumen)

    def test_fallo_publicacion_revierte_todas_las_salidas(self):
        # Importar el coordinador real en su entorno NumPy y fallar el segundo rename.
        codigo = """
import importlib.util, pathlib
s=importlib.util.spec_from_file_location("mezclador", SCRIPT)
m=importlib.util.module_from_spec(s); s.loader.exec_module(m)
salida=pathlib.Path(SALIDA); salida.write_bytes(b"anterior")
original=m.MEDIA.os.replace
contador=[0]
def fallar(a,b):
 contador[0]+=1
 if contador[0]==3: raise OSError("fallo_publicacion")
 return original(a,b)
m.MEDIA.os.replace=fallar
try: m.main([PROD,"S01",SALIDA])
except OSError: pass
else: raise AssertionError("debio_fallar")
assert salida.read_bytes()==b"anterior"
"""
        prefijo = f"SCRIPT={str(SCRIPT)!r}\nSALIDA={str(self.salida)!r}\nPROD={str(self.prod)!r}\n"
        resultado = subprocess.run(
            [str(PYTHON), "-I", "-c", prefijo + codigo], capture_output=True, text=True, timeout=30
        )
        self.assertEqual(resultado.returncode, 0, resultado.stderr)


if __name__ == "__main__":
    unittest.main()
