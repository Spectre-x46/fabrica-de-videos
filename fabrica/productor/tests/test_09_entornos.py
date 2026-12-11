"""Rutas relocatables y diagnóstico sin instalación, red ni secretos."""

import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest
from unittest.mock import patch

from productor.base import RAIZ
from productor.entornos import bloques, diagnosticar


class EntornosTest(unittest.TestCase):
    def setUp(self):
        self.ep = (
            Path(self.enterContext(tempfile.TemporaryDirectory())) / "repositorio con espacios"
        )
        self.ep.mkdir()
        self.enterContext(patch.dict(os.environ, {"GEMINI_API_KEY": "SECRETO_SENUELO_09"}))
        for destino in (
            "socket.create_connection",
            "socket.socket.connect",
            "urllib.request.urlopen",
        ):
            self.enterContext(patch(destino, side_effect=AssertionError("red_prohibida")))

    def ejecutable(self, relativa, contenido="#!/bin/sh\nexit 0\n"):
        archivo = self.ep / relativa
        archivo.parent.mkdir(parents=True, exist_ok=True)
        archivo.write_text(contenido)
        archivo.chmod(0o755)
        return archivo

    def test_instalador_reubicado_cwd_distinto_y_override(self):
        relativa = "fabrica/herramientas/entornos/instalar_whisper.sh"
        instalador = self.ep / relativa
        instalador.parent.mkdir(parents=True)
        shutil.copy2(RAIZ / relativa, instalador)
        self.ejecutable(".venv-whisper/bin/python", '#!/bin/sh\nprintf "python local\\n"\n')
        entorno = os.environ.copy()
        entorno.pop("PRODUCTOR_WHISPER_ENTORNO", None)
        for argumentos in ([], [str(self.ep / "entorno elegido")]):
            if argumentos:
                self.ejecutable("entorno elegido/bin/python")
            resultado = subprocess.run(
                ["bash", str(instalador), *argumentos],
                cwd=self.ep.parent,
                env=entorno,
                capture_output=True,
                text=True,
                timeout=10,
            )
            self.assertEqual(resultado.returncode, 0, resultado.stderr)
            self.assertIn(
                str(self.ep / ("entorno elegido" if argumentos else ".venv-whisper")),
                resultado.stdout,
            )
            self.assertNotIn("SECRETO_SENUELO", resultado.stdout + resultado.stderr)

    def test_capacidades_resueltas_y_manifest_hash(self):
        binarios = {
            nombre: str(self.ejecutable("bin/" + nombre))
            for nombre in ("ffmpeg", "ffprobe", "node")
        }
        browser = self.ejecutable("browser local/chrome")
        whisper = self.ejecutable("whisper externo/bin/python")
        self.ejecutable(".venv-analisis/bin/python")
        self.ejecutable("fabrica/prueba-motores/hyperframes/node_modules/.bin/hyperframes")
        modulo = self.ep / "playwright externo"
        modulo.mkdir()
        (modulo / "package.json").write_text("{}")
        lock = self.ep / "fabrica/prueba-motores/hyperframes/package-lock.json"
        lock.write_text('{"lockfileVersion": 3}')
        with (
            patch("shutil.which", side_effect=lambda n: binarios.get(n)),
            patch.dict(
                os.environ,
                {
                    "HF_CHROME": str(browser),
                    "PRODUCTOR_PLAYWRIGHT": str(modulo),
                    "PRODUCTOR_WHISPER_ENTORNO": str(whisper.parent.parent),
                },
            ),
        ):
            informe = diagnosticar(self.ep)
        self.assertTrue(all(c["available"] for c in informe["capabilities"]))
        self.assertEqual(bloques(informe, "alineacion"), [])
        self.assertEqual(
            len(informe["manifest_hashes"]["fabrica/prueba-motores/hyperframes/package-lock.json"]),
            64,
        )
        self.assertNotIn("SECRETO_SENUELO", json.dumps(informe))

    def test_faltantes_bloquean_solo_su_etapa(self):
        binario = self.ejecutable("bin/ffmpeg")
        with (
            patch(
                "shutil.which",
                side_effect=lambda n: str(binario) if n in {"ffmpeg", "ffprobe"} else None,
            ),
            patch.dict(
                os.environ,
                {
                    "HF_CHROME": str(self.ep / "ausente"),
                    "PRODUCTOR_PLAYWRIGHT": str(self.ep / "ausente"),
                    "PRODUCTOR_WHISPER_ENTORNO": str(self.ep / "ausente"),
                },
            ),
        ):
            informe = diagnosticar(self.ep)
        self.assertEqual(bloques(informe, "mezcla"), [])
        self.assertEqual(bloques(informe, "ensamblado"), [])
        self.assertTrue(bloques(informe, "render"))
        self.assertEqual(bloques(informe, "alineacion")[0]["reason"], "no_disponible")

    def test_error_de_ejecutable_no_imprime_stderr(self):
        browser = self.ejecutable("chrome", '#!/bin/sh\nprintf "SECRETO_SENUELO_09" >&2\nexit 7\n')
        with (
            patch("shutil.which", return_value=None),
            patch.dict(os.environ, {"HF_CHROME": str(browser)}),
        ):
            informe = diagnosticar(self.ep)
        capacidad = next(c for c in informe["capabilities"] if c["name"] == "browser")
        self.assertFalse(capacidad["available"])
        self.assertNotIn("SECRETO_SENUELO", json.dumps(informe))

    def test_scripts_existentes_consumen_override_real(self):
        node = shutil.which("node")
        self.assertIsNotNone(node)
        modulo = self.ep / "playwright falso"
        modulo.mkdir()
        (modulo / "index.js").write_text('throw new Error("override_playwright_verificado");')
        scripts = [
            ".claude/skills/revision-audiovisual/scripts/revisar_textos.cjs",
            ".claude/skills/revision-audiovisual/scripts/revisar_camara.cjs",
            "fabrica/herramientas/capturar_html.cjs",
        ]
        for relativa in scripts:
            with self.subTest(script=relativa):
                resultado = subprocess.run(
                    [node, str(RAIZ / relativa)],
                    env={**os.environ, "PRODUCTOR_PLAYWRIGHT": str(modulo)},
                    capture_output=True,
                    text=True,
                    timeout=10,
                )
                self.assertNotEqual(resultado.returncode, 0)
                self.assertIn("override_playwright_verificado", resultado.stderr)
                self.assertNotIn("SECRETO_SENUELO", resultado.stdout + resultado.stderr)


if __name__ == "__main__":
    unittest.main()
