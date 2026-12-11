"""Contratos públicos y diagnóstico offline, con fallos por etapa explícitos."""

import contextlib
import io
import json
from pathlib import Path
import re
import tempfile
import unittest
from unittest.mock import patch

from productor import base
from productor.__main__ import construir_parser, main
from productor.preflight import contrato_cli, diagnostico


class PreflightExtendidoTest(unittest.TestCase):
    def setUp(self):
        for destino in (
            "socket.create_connection",
            "socket.socket.connect",
            "urllib.request.urlopen",
        ):
            self.enterContext(patch(destino, side_effect=AssertionError("red_prohibida")))

    def test_diagnostico_sin_credenciales(self):
        with tempfile.TemporaryDirectory() as carpeta, patch("shutil.which", return_value=None):
            informe = diagnostico(carpeta)
        self.assertTrue(informe["ok"])
        self.assertTrue(informe["capabilities"])
        for capacidad in informe["capabilities"]:
            self.assertFalse(capacidad["available"])
            self.assertIsNotNone(capacidad["reason"])
        self.assertEqual(
            {x["stage"] for x in informe["capabilities"]},
            {"mezcla", "ensamblado", "render", "locucion", "alineacion"},
        )

    def test_diagnostico_no_filtra_entorno(self):
        salida = io.StringIO()
        with (
            patch.dict("os.environ", {"GEMINI_API_KEY": "secreto_senuelo_no_imprimir"}),
            contextlib.redirect_stdout(salida),
        ):
            codigo = main(["diagnostico", "--json"])
        self.assertEqual(codigo, 0)
        self.assertNotIn("secreto_senuelo", salida.getvalue())
        self.assertTrue(json.loads(salida.getvalue())["ok"])

    def test_entrada_obligatoria_preserva_informe(self):
        with tempfile.TemporaryDirectory(dir=base.RAIZ) as carpeta:
            inventario = Path(carpeta) / "inventario.json"
            inventario.write_text(
                json.dumps({"schema_version": 1, "inputs": ["archivo-inexistente"]})
            )
            salida = Path(carpeta) / "salida.json"
            salida.write_text("anterior")
            texto = io.StringIO()
            with contextlib.redirect_stdout(texto):
                codigo = main(
                    ["preflight", str(inventario), "--salida", str(salida), "--modo", "produccion"]
                )
            self.assertEqual(codigo, 3)
            informe = json.loads(texto.getvalue())
            self.assertEqual(informe["blocks"][0]["path"], "archivo-inexistente")
            self.assertEqual(informe["stage"], "preflight")
            self.assertEqual(salida.read_text(), "anterior")

    def test_argumento_desconocido(self):
        with contextlib.redirect_stderr(io.StringIO()):
            with self.assertRaises(SystemExit) as fallo:
                main(["--argumento-inexistente"])
        self.assertEqual(fallo.exception.code, 2)

    def test_capacidad_futura_no_finge_exito(self):
        salida = io.StringIO()
        with contextlib.redirect_stdout(salida):
            codigo = main(["plan", "episodio-falso", "--json"])
        self.assertEqual(codigo, 3)
        self.assertEqual(json.loads(salida.getvalue())["code"], "manifiesto_ausente")

    def test_contrato_congelado(self):
        texto = (base.RAIZ / "fabrica/productor/CONTRATO.md").read_text()
        esperado = json.loads(re.search(r"```json\n(.*?)\n```", texto, re.S).group(1))
        self.assertEqual(contrato_cli(construir_parser()), esperado)
        self.assertEqual(
            set(esperado) - {"productor", "operacion registrar", "operacion informe"},
            {
                "preflight",
                "diagnostico",
                "plan",
                "ejecutar",
                "reanudar",
                "qa-visual",
                "preparar-ab",
                "comparar",
                "respaldo",
                "recuperar",
                "operacion",
                "reconciliar",
                "liberar-lock",
            },
        )


if __name__ == "__main__":
    unittest.main()
