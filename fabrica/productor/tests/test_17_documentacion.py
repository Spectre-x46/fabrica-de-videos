"""Ejemplos del manual ejecutados como están publicados y contratos documentales."""

import contextlib
import io
import json
import re
import shlex
import subprocess
import sys
import unittest
from unittest.mock import patch

from productor.__main__ import construir_parser
from productor.base import RAIZ

MANUAL = RAIZ / "fabrica/productor/README.md"
DOCUMENTOS = [
    RAIZ / "README.md",
    RAIZ / "fabrica/README.md",
    MANUAL,
    RAIZ / ".claude/skills/produccion-audiovisual/SKILL.md",
]
PATRON = re.compile(
    r"<!-- ejemplo-productor ([\w-]+) exit=(\d+) keys=([\w,]+) -->\s*```(bash|python)\n(.*?)\n```",
    re.S,
)


def separa_aprobaciones(texto):
    prohibido = re.compile(
        r"(?:video|episodio)\s*0*2\s+(?:ya\s+)?(?:está\s+|esta\s+)?(?:listo|aprobado|publicable)[^.]*?(?:porque|tras|por)\s+(?:pasar\s+|aprobar\s+|las\s+)?(?:pruebas|tests)",
        re.I,
    )
    return prohibido.search(texto) is None


class DocumentacionTest(unittest.TestCase):
    def setUp(self):
        for destino in (
            "socket.create_connection",
            "socket.socket.connect",
            "urllib.request.urlopen",
        ):
            self.enterContext(patch(destino, side_effect=AssertionError("red_prohibida")))

    def test_ejecutar_ejemplos_documentados_json_y_codigos(self):
        ejemplos = PATRON.findall(MANUAL.read_text())
        self.assertEqual(
            {e[0] for e in ejemplos},
            {"diagnostico", "preflight", "plan-reanudar", "respaldo-recuperacion"},
        )
        guardia = "import socket, urllib.request\n"
        guardia += "def sin_red(*args, **kwargs): raise AssertionError('red_prohibida_en_ejemplo')\nsocket.create_connection=sin_red\nsocket.socket.connect=sin_red\nurllib.request.urlopen=sin_red\n"
        for nombre, esperado, claves, lenguaje, codigo in ejemplos:
            with self.subTest(ejemplo=nombre):
                if lenguaje == "bash":
                    argumentos = shlex.split(codigo, comments=True)
                else:
                    argumentos = [sys.executable, "-I", "-c", guardia + codigo]
                proceso = subprocess.run(
                    argumentos, cwd=RAIZ, capture_output=True, text=True, timeout=45
                )
                self.assertEqual(
                    proceso.returncode,
                    int(esperado),
                    f"{MANUAL}: ejemplo {nombre}: {proceso.stderr}",
                )
                informe = json.loads(proceso.stdout)
                self.assertTrue(set(claves.split(",")) <= informe.keys(), nombre)
                self.assertTrue(informe["ok"])
                if nombre == "plan-reanudar":
                    self.assertTrue(informe["resume"]["nodes"][0]["reused"])
                    self.assertEqual(informe["run"]["nodes"][0]["state"], "vigente")

    def test_comandos_cli_publicados_siguen_contrato(self):
        contador = 0
        for documento in DOCUMENTOS:
            for numero, linea in enumerate(documento.read_text().splitlines(), 1):
                if linea.startswith(".venv-productor/bin/python -I -m productor "):
                    argumentos = shlex.split(linea, comments=True)[4:]
                    try:
                        with (
                            contextlib.redirect_stdout(io.StringIO()),
                            contextlib.redirect_stderr(io.StringIO()),
                        ):
                            construir_parser().parse_args(argumentos)
                    except SystemExit as error:
                        self.assertTrue(
                            argumentos == ["--help"] and error.code == 0,
                            f"{documento}:{numero}: CLI publicado inválido ({error.code})",
                        )
                    contador += 1
        self.assertGreaterEqual(contador, 6)

    def test_sin_rutas_antiguas_y_estado_viene_del_expediente(self):
        for documento in DOCUMENTOS:
            texto = documento.read_text()
            self.assertNotIn("/home/neo/VideosAutomatizados", texto, str(documento))
            self.assertTrue(separa_aprobaciones(texto), str(documento))
        for ruta in ("001-arqueologos-del-futuro", "002-poleron-que-no-calienta"):
            datos = json.loads((RAIZ / "fabrica/episodios" / ruta / "episodio.json").read_text())
            for documento in (RAIZ / "README.md", RAIZ / "fabrica/README.md", MANUAL):
                texto = re.sub(r"\s+", " ", documento.read_text().replace("**", ""))
                self.assertIn(datos["id"] + ": " + datos["estado"], texto, str(documento))

    def test_no_confundir_build_con_aprobacion_del_video(self):
        self.assertFalse(
            separa_aprobaciones("El episodio 002 está listo porque las pruebas pasaron.")
        )
        self.assertFalse(separa_aprobaciones("Video 2 aprobado tras pasar tests."))
        texto = MANUAL.read_text()
        self.assertIn("Build y lanzamiento son decisiones separadas", texto)
        self.assertIn("build_ready", texto)
        self.assertIn("licencias", texto)
        self.assertIn("escucha humana", texto)
        self.assertIn("no_estimable", texto)
        self.assertIn("referencia_faltante", texto)


if __name__ == "__main__":
    unittest.main()
