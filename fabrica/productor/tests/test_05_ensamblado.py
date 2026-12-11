"""Regresiones de sincronía y publicación con FFmpeg real y medios sintéticos."""

import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from productor.base import RAIZ
from productor import media


class EnsambladoTest(unittest.TestCase):
    def setUp(self):
        self.raiz = Path(
            self.enterContext(tempfile.TemporaryDirectory(prefix="ensamble ' prueba "))
        )
        self.produccion = self.raiz / "produccion"
        (self.produccion / "render").mkdir(parents=True)
        self.mezcla, self.salida = self.raiz / "mezcla.wav", self.raiz / "final.mp4"
        self.tiempos({"S01": [0, 1]})
        self.video("S01")
        self.audio(1)
        self.enterContext(patch("socket.socket.connect", side_effect=AssertionError("sin_red")))

    def tiempos(self, escenas):
        (self.produccion / "tiempos.json").write_text(json.dumps({"escenas": escenas}))

    def video(self, nombre, duracion=1, fps=30, codec="libx264"):
        subprocess.run(
            [
                "ffmpeg",
                "-v",
                "error",
                "-y",
                "-f",
                "lavfi",
                "-i",
                f"color=c=blue:s=64x64:r={fps}:d={duracion}",
                "-c:v",
                codec,
                "-pix_fmt",
                "yuv420p",
                str(self.produccion / "render" / (nombre + ".mp4")),
            ],
            capture_output=True,
            check=True,
            timeout=20,
        )

    def audio(self, duracion):
        subprocess.run(
            [
                "ffmpeg",
                "-v",
                "error",
                "-y",
                "-f",
                "lavfi",
                "-i",
                "sine=frequency=180:sample_rate=48000",
                "-t",
                str(duracion),
                "-af",
                "loudnorm=I=-14:TP=-2:LRA=11",
                "-ar",
                "48000",
                "-ac",
                "2",
                str(self.mezcla),
            ],
            capture_output=True,
            check=True,
            timeout=20,
        )

    def cli(self, *extras):
        return subprocess.run(
            [
                sys.executable,
                "-I",
                str(RAIZ / "fabrica/herramientas/ensamblar_episodio.py"),
                str(self.produccion),
                str(self.mezcla),
                str(self.salida),
                *extras,
            ],
            capture_output=True,
            text=True,
            timeout=30,
        )

    def test_master_y_liviano_reales(self):
        liviano = self.raiz / "liviano.mp4"
        resultado = self.cli("--liviano", str(liviano))
        self.assertEqual(resultado.returncode, 0, resultado.stderr)
        informe = json.loads(resultado.stdout)
        self.assertFalse(informe["delivery_ready"])
        self.assertEqual(informe["audio_levels"]["state"], "cumple")
        self.assertEqual(informe["audio_levels"]["measurement"], "ffmpeg_ebur128_decodificado")
        self.assertEqual(informe["subtitle_state"], "sin_subtitulos")
        for archivo in (self.salida, liviano):
            datos = media.sondear(archivo)
            self.assertAlmostEqual(media.duracion(datos), 1, delta=2 / 30)
            self.assertEqual(media.flujo_unico(datos, "audio")["codec_name"], "aac")
            self.assertEqual(media.flujo_unico(datos, "audio")["channels"], 2)
            self.assertEqual(media.flujo_unico(datos, "video")["codec_name"], "h264")
        self.assertEqual(media.flujo_unico(media.sondear(liviano), "video")["width"], 1280)

    def test_mezcla_corta_no_trunca_ni_reemplaza(self):
        self.salida.write_bytes(b"master aprobado")
        self.audio(0.4)
        resultado = self.cli()
        self.assertEqual(resultado.returncode, 3, resultado.stderr)
        self.assertEqual(json.loads(resultado.stderr)["code"], "duracion_mezcla_incompatible")
        self.assertEqual(self.salida.read_bytes(), b"master aprobado")
        self.assertFalse(list(self.raiz.glob(".final-*.mp4")))

    def test_desajustes_por_escena_no_se_cancelan(self):
        self.tiempos({"S01": [0, 1], "S02": [1, 2]})
        self.video("S01", 0.6)
        self.video("S02", 1.4)
        self.audio(2)
        resultado = self.cli()
        self.assertEqual(resultado.returncode, 3)
        self.assertEqual(json.loads(resultado.stderr)["code"], "duracion_escena_incompatible")
        self.assertFalse(self.salida.exists())

    def test_fps_y_codec_incompatibles(self):
        for fps, codec, codigo in (
            (25, "libx264", "fps_incompatible"),
            (30, "mpeg4", "codec_o_pixeles_incompatibles"),
        ):
            with self.subTest(fps=fps, codec=codec):
                self.video("S01", fps=fps, codec=codec)
                resultado = self.cli()
                self.assertEqual(resultado.returncode, 3, resultado.stderr)
                self.assertEqual(json.loads(resultado.stderr)["code"], codigo)
                self.assertFalse(self.salida.exists())

    def test_validacion_final_fallida_preserva_master(self):
        self.salida.write_bytes(b"anterior")
        with patch(
            "productor.media.validar_master", side_effect=media.ErrorMedia("final_invalido")
        ):
            with self.assertRaises(media.ErrorMedia):
                media.ensamblar(self.produccion, self.mezcla, self.salida)
        self.assertEqual(self.salida.read_bytes(), b"anterior")
        self.assertFalse(list(self.raiz.glob(".final-*.mp4")))

    def test_entrega_mide_aac_y_bloquea_nivel_o_silencio(self):
        subtitulos = self.raiz / "subtitulos.srt"
        subtitulos.write_text("1\n00:00:00,100 --> 00:00:00,900\nSintético\n")
        for fuente, esperado in (
            ("sine=frequency=180:duration=1", "niveles_audio_fuera_de_limites"),
            ("anullsrc=r=48000:cl=stereo:d=1", "audio_entrega_no_medible"),
        ):
            with self.subTest(fuente=fuente):
                subprocess.run(
                    ["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", fuente, str(self.mezcla)],
                    capture_output=True,
                    check=True,
                    timeout=10,
                )
                self.salida.write_bytes(b"aprobado")
                resultado = self.cli("--subtitulos", str(subtitulos), "--entrega")
                self.assertEqual(resultado.returncode, 3, resultado.stderr)
                self.assertEqual(json.loads(resultado.stderr)["code"], esperado)
                self.assertEqual(self.salida.read_bytes(), b"aprobado")

    def test_subtitulos_y_perfil_explicitos(self):
        subtitulos = self.raiz / "subtitulos.srt"
        subtitulos.write_text("1\n00:00:00,100 --> 00:00:00,900\nTexto sintético\n")
        resultado = self.cli("--subtitulos", str(subtitulos), "--entrega")
        self.assertEqual(resultado.returncode, 0, resultado.stderr)
        self.assertEqual(json.loads(resultado.stdout)["subtitle_state"], "requiere_revision_humana")
        anterior = self.salida.read_bytes()
        subtitulos.write_text("1\n00:00:00,100 --> 00:00:02,000\nFuera\n")
        resultado = self.cli("--subtitulos", str(subtitulos))
        self.assertEqual(resultado.returncode, 3)
        self.assertEqual(self.salida.read_bytes(), anterior)
        perfil = self.raiz / "perfil.json"
        perfil.write_text(json.dumps({"color_primaries": "bt709"}))
        resultado = self.cli("--perfil", str(perfil))
        self.assertEqual(resultado.returncode, 3)
        self.assertEqual(self.salida.read_bytes(), anterior)


if __name__ == "__main__":
    unittest.main()
