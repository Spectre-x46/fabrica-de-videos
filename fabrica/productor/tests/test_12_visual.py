"""Parsear informes reales y rechazar evidencia ausente/obsoleta sin browser externo."""

from copy import deepcopy
import contextlib
import io
import json
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest
from unittest.mock import patch

from productor.base import RAIZ
from productor.__main__ import main
from productor.esquemas import ErrorDatos
from productor.visual import comprobar, importar, sha

SCRIPTS = RAIZ / ".claude/skills/revision-audiovisual/scripts"


class VisualTest(unittest.TestCase):
    def setUp(self):
        self.ep = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.prod = self.ep / "produccion"
        self.prod.mkdir()
        self.render = self.prod / "S01.mp4"
        self.config = self.prod / "recursos-manifiesto.json"
        (self.prod / "index.html").write_text("Fixture HTML sintética")
        self.config.write_text(
            json.dumps(
                dict(
                    schema_version=1,
                    archivos=[dict(path="index.html", sha256=sha(self.prod / "index.html"))],
                )
            )
        )
        subprocess.run(
            [
                "ffmpeg",
                "-v",
                "error",
                "-y",
                "-f",
                "lavfi",
                "-i",
                "color=c=blue:s=64x64:r=30:d=1",
                "-c:v",
                "libx264",
                "-pix_fmt",
                "yuv420p",
                str(self.render),
            ],
            capture_output=True,
            check=True,
            timeout=10,
        )
        for destino in (
            "socket.create_connection",
            "socket.socket.connect",
            "urllib.request.urlopen",
        ):
            self.enterContext(patch(destino, side_effect=AssertionError("red_prohibida")))
        self.enterContext(
            patch(
                "productor.visual.diagnosticar",
                return_value=dict(
                    capabilities=[
                        dict(name=n, available=True)
                        for n in ("node", "browser", "hyperframes", "playwright_externo")
                    ]
                ),
            )
        )
        self.datos = {
            "texto": dict(
                escena="S01",
                dur=1,
                paso=0.2,
                textos_revisados=1,
                avisos_gsap=0,
                problemas=[
                    dict(
                        tipo="recortado",
                        texto="Sintético",
                        detalle="fixture",
                        intervalos=[[0.2, 0.6, 0.2]],
                        R=[0, 0, 20, 20],
                    )
                ],
                source_hash=sha(self.config),
                coverage=dict(start=0, end=1, sample_times=[0, 0.2, 0.4, 0.6, 0.8, 1]),
            ),
            "camara": dict(
                escena="S01",
                movimientos=[],
                marcas=[
                    dict(
                        tipo="recorrido", t=0.5, plano="plano", detalle="fixture", dice="Sintético"
                    )
                ],
                source_hash=sha(self.config),
                coverage=dict(start=0, end=1, sample_times=[]),
            ),
            "quietud": dict(
                tramos=[dict(start=0, end=0.9, text="Sintético")],
                paso=0.1,
                render_hash=sha(self.render),
                coverage=dict(start=0, end=1, sample_times=[k / 10 for k in range(10)]),
            ),
        }
        self.referencias = []
        self.guardar_fuentes()

    def guardar_fuentes(self):
        self.referencias = []
        for tipo, datos in self.datos.items():
            archivo = self.prod / (tipo + ".json")
            archivo.write_text(json.dumps(datos))
            self.referencias.append(
                dict(kind=tipo, path=archivo.relative_to(self.ep).as_posix(), sha256=sha(archivo))
            )

    def importar(self):
        return importar(
            self.ep,
            "S01",
            "produccion/S01.mp4",
            "produccion/recursos-manifiesto.json",
            self.referencias,
        )

    def test_importa_formatos_timecodes_y_kit_nuevo_por_hash(self):
        informe = self.importar()
        datos = json.loads(informe.read_text())
        self.assertIn(sha(self.render), str(informe.parent))
        self.assertEqual({h["kind"] for h in datos["findings"]}, {"texto", "camara", "quietud"})
        self.assertEqual([h["start"] for h in datos["findings"]], [0.2, 0.5, 0])
        for hallazgo in datos["findings"]:
            evidencia = self.ep / hallazgo["evidence_path"]
            self.assertTrue(evidencia.is_file())
            self.assertEqual(sha(evidencia), hallazgo["evidence_hash"])
        salida, codigo = comprobar(self.ep, informe)
        self.assertEqual(codigo, 3)
        self.assertEqual(len(salida["blocks"]), 3)
        self.assertEqual(salida["review_state"], "pendiente")
        nuevo = self.importar()
        self.assertNotEqual(informe.parent, nuevo.parent)
        self.assertTrue(informe.is_file())

    def test_excepcion_intencion_motivada_no_aprueba(self):
        self.datos["texto"]["problemas"] = []
        self.guardar_fuentes()
        informe = self.importar()
        datos = json.loads(informe.read_text())
        datos["exceptions"] = [
            dict(
                finding_id=h["id"],
                render_hash=datos["render_hash"],
                author="Persona",
                reason="Pausa deliberada para remate",
                start=h["start"],
                end=h["end"],
            )
            for h in datos["findings"]
        ]
        informe.write_text(json.dumps(datos))
        salida, codigo = comprobar(self.ep, informe)
        self.assertEqual(codigo, 0)
        self.assertTrue(salida["ok"])
        self.assertEqual(salida["review_state"], "pendiente")
        datos["exceptions"][0]["render_hash"] = "b" * 64
        informe.write_text(json.dumps(datos))
        with self.assertRaises(ErrorDatos) as error:
            comprobar(self.ep, informe)
        self.assertEqual(
            (error.exception.salida, error.exception.codigo), (3, "excepcion_qa_obsoleta")
        )

    def test_render_fuente_y_evidencia_stale_son_rechazados(self):
        informe = self.importar()
        original = json.loads(informe.read_text())
        for tipo in ("render", "fuente", "evidencia"):
            with self.subTest(tipo=tipo):
                datos = deepcopy(original)
                if tipo == "render":
                    datos["render_hash"] = "a" * 64
                elif tipo == "fuente":
                    datos["metadata"]["sources"][0]["sha256"] = "a" * 64
                else:
                    datos["findings"][0]["evidence_path"] = "produccion/ausente.png"
                informe.write_text(json.dumps(datos))
                with self.assertRaises(ErrorDatos) as error:
                    comprobar(self.ep, informe)
                self.assertEqual(error.exception.salida, 3)

    def test_no_omite_hallazgos_ni_excepciona_error_tecnico(self):
        informe = self.importar()
        original = json.loads(informe.read_text())
        datos = deepcopy(original)
        datos["findings"] = []
        informe.write_text(json.dumps(datos))
        with self.assertRaises(ErrorDatos) as error:
            comprobar(self.ep, informe)
        self.assertEqual(error.exception.codigo, "hallazgos_qa_omitidos_o_alterados")
        original["exceptions"] = [
            dict(
                finding_id="texto-000",
                render_hash=original["render_hash"],
                author="Persona",
                reason="Quiero ignorarlo",
                start=0.2,
                end=0.6,
            )
        ]
        informe.write_text(json.dumps(original))
        with self.assertRaises(ErrorDatos) as error:
            comprobar(self.ep, informe)
        self.assertEqual(error.exception.codigo, "error_tecnico_no_excepcionable")

    def test_cobertura_y_herramientas_no_se_inventan(self):
        self.datos["texto"]["coverage"]["sample_times"] = [0]
        self.guardar_fuentes()
        with self.assertRaises(ErrorDatos) as error:
            self.importar()
        self.assertEqual(error.exception.codigo, "cobertura_qa_incompleta")
        self.datos["texto"]["coverage"]["sample_times"] = [k / 5 for k in range(6)]
        self.datos["texto"]["problemas"] = []
        self.datos["camara"]["marcas"] = []
        self.datos["quietud"]["tramos"] = []
        self.guardar_fuentes()
        informe = self.importar()
        with patch("productor.visual.diagnosticar", return_value=dict(capabilities=[])):
            salida, codigo = comprobar(self.ep, informe)
        self.assertEqual(codigo, 3)
        self.assertEqual(salida["blocks"][0]["id"], "herramienta_qa_no_disponible")

    def test_scripts_reales_con_browser_falso_y_quietud_sintetica(self):
        # Ejecutar JS real con superficie Playwright mínima falsa, sin abrir navegador.
        escena = self.prod / "S01"
        escena.mkdir()
        shutil.copy2(self.config, escena / "recursos-manifiesto.json")
        shutil.copy2(self.prod / "index.html", escena / "index.html")
        modulo = self.ep / "playwright-falso"
        modulo.mkdir()
        (modulo / "index.js").write_text("""
const page = { on(){}, async goto(){}, async waitForTimeout(){}, async evaluate(fn){
 const s=fn.toString(); if(s.includes('return out.sort')) return [];
 if(s.includes('duration()')) return 1;
 if(s.includes('!!')) return true;
 if(s.includes('return out.sort') || s.includes('window.__estado()')) return [];
}};
module.exports={chromium:{async launch(){return {async newPage(){return page},async close(){}}}}};
""")
        import os

        env = {**os.environ, "PRODUCTOR_PLAYWRIGHT": str(modulo), "HF_CHROME": "browser_falso"}
        for nombre in ("revisar_textos.cjs", "revisar_camara.cjs"):
            informe = escena / (nombre + ".json")
            resultado = subprocess.run(
                ["node", str(SCRIPTS / nombre), str(escena), "--salida", str(informe)],
                env=env,
                capture_output=True,
                text=True,
                timeout=10,
            )
            self.assertEqual(resultado.returncode, 0, resultado.stderr)
            datos = json.loads(informe.read_text())
            self.assertEqual(datos["source_hash"], sha(self.config))
            self.assertEqual(datos["coverage"]["end"], 1)
        palabras = self.ep / "palabras.json"
        palabras.write_text("[]")
        informe = self.ep / "quietud-real.json"
        resultado = subprocess.run(
            [
                str(RAIZ / ".venv-analisis/bin/python"),
                "-I",
                str(SCRIPTS / "quietud.py"),
                str(self.render),
                str(palabras),
                "--min",
                "0.2",
                "--salida",
                str(informe),
            ],
            capture_output=True,
            text=True,
            timeout=15,
        )
        self.assertEqual(resultado.returncode, 0, resultado.stderr)
        datos = json.loads(informe.read_text())
        self.assertEqual(datos["render_hash"], sha(self.render))
        self.assertTrue(datos["tramos"])
        self.assertEqual(datos["coverage"]["sample_times"], [k / 10 for k in range(10)])

    def test_cli_informe_invalido_bloquea_sin_traceback(self):
        informe = self.ep / "invalido.json"
        informe.write_text("{}")
        salida = io.StringIO()
        with contextlib.redirect_stdout(salida):
            codigo = main(["qa-visual", str(self.ep), "--informe", str(informe)])
        self.assertEqual(codigo, 2)
        self.assertFalse(json.loads(salida.getvalue())["ok"])


if __name__ == "__main__":
    unittest.main()
