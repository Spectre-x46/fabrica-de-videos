"""Comparación con evidencia explícita y pilotos sintéticos, sin juicio causal."""

from copy import deepcopy
import contextlib
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from productor.__main__ import main
from productor.base import RAIZ
from productor.comparacion import comparar
from productor.esquemas import ErrorDatos
from productor.manifiesto import ahora, sha_archivo


class ComparacionTest(unittest.TestCase):
    def setUp(self):
        self.raiz = Path(self.enterContext(tempfile.TemporaryDirectory()))
        for destino in (
            "socket.create_connection",
            "socket.socket.connect",
            "urllib.request.urlopen",
        ):
            self.enterContext(patch(destino, side_effect=AssertionError("red_prohibida")))
        self.archivos, self.documentos = [], []
        plantilla = json.loads((RAIZ / "fabrica/productor/plantillas/piloto.json").read_text())
        for identidad, segundos in (("001", 2), ("002", 3)):
            ep = self.raiz / identidad
            ep.mkdir()
            (ep / "fuentes.md").write_text("F01: dato sintético de prueba")
            (ep / "recurso.json").write_text('{"synthetic": true}')
            (ep / "anclas.json").write_text('{"anclas":{"inicio":0.1}}')
            (ep / "medicion.json").write_text(json.dumps(dict(duration=segundos)))
            (ep / "episodio.json").write_text('{"estado":"guion_en_revision"}')
            pilotos = deepcopy(plantilla["templates"])
            for ficha in pilotos:
                ficha["episode_id"] = identidad
                ficha["evidence_ids"] = ["F01"]
                ficha["resource_ids"] = ["recurso"]
                ficha["anchor_ids"] = ["inicio"]
                ficha["metadata"].update(
                    factual=True,
                    resources=dict(
                        recurso=dict(path="recurso.json", sha256=sha_archivo(ep / "recurso.json"))
                    ),
                    timing=dict(path="anclas.json", sha256=sha_archivo(ep / "anclas.json")),
                )
                for enlace in ficha["metadata"]["continuity"].values():
                    enlace.update(path="recurso.json", sha256=sha_archivo(ep / "recurso.json"))
            documento = dict(
                schema_version=1,
                episode_id=identidad,
                metrics=[
                    dict(
                        name="duration",
                        value=segundos,
                        unit="s",
                        source="medicion.json",
                        checked_at=ahora(),
                        range=None,
                        uncertainty="Fixture sintética, no medición histórica del canal",
                    )
                ],
                pilots=pilotos,
                metadata=dict(
                    episode_path=str(ep),
                    metric_evidence=dict(
                        duration=dict(sha256=sha_archivo(ep / "medicion.json"), field=["duration"])
                    ),
                ),
            )
            archivo = ep / "comparar.json"
            archivo.write_text(json.dumps(documento))
            self.archivos.append(archivo)
            self.documentos.append(documento)
        self.salida = self.raiz / "002/produccion/control/comparacion.json"

    def test_metricas_con_procedencia_pilotos_y_desconocidos_null(self):
        editoriales = {p: p.read_bytes() for p in self.raiz.glob("*/episodio.json")}
        salida = comparar(*self.archivos, self.salida)
        self.assertFalse(salida["causality_claim"])
        self.assertEqual(len(salida["metadata"]["pilots"]), 4)
        self.assertEqual(salida["metadata"]["creative_review"], "pendiente")
        for episodio in salida["episodes"]:
            metricas = {m["name"]: m for m in episodio["metrics"]}
            self.assertIn(metricas["duration"]["value"], (2, 3))
            self.assertEqual(metricas["duration"]["source"], "medicion.json")
            for nombre in ("human_hours", "voice_identity", "voice_emotion"):
                self.assertIsNone(metricas[nombre]["value"])
                self.assertIsNone(metricas[nombre]["source"])
                self.assertIsNone(metricas[nombre]["checked_at"])
        for archivo, contenido in editoriales.items():
            self.assertEqual(archivo.read_bytes(), contenido)

    def test_hecho_sin_fuente_bloquea_y_conserva_informe(self):
        self.salida.parent.mkdir(parents=True)
        self.salida.write_text("anterior")
        self.documentos[1]["pilots"][0]["evidence_ids"] = []
        self.archivos[1].write_text(json.dumps(self.documentos[1]))
        with self.assertRaises(ErrorDatos) as error:
            comparar(*self.archivos, self.salida)
        self.assertEqual(
            (error.exception.salida, error.exception.codigo), (3, "piloto_hecho_sin_fuente")
        )
        self.assertEqual(self.salida.read_text(), "anterior")

    def test_recurso_y_continuidad_anteriores_no_son_vigentes(self):
        for cambio in ("recurso", "continuidad", "ancla"):
            documento = deepcopy(self.documentos[1])
            ficha = documento["pilots"][0]
            if cambio == "recurso":
                ficha["metadata"]["resources"]["recurso"]["path"] = "ausente.json"
            elif cambio == "continuidad":
                ficha["metadata"]["continuity"]["S04"]["sha256"] = "a" * 64
            else:
                ficha["anchor_ids"] = ["inexistente"]
            self.archivos[1].write_text(json.dumps(documento))
            with self.subTest(cambio=cambio), self.assertRaises(ErrorDatos) as error:
                comparar(*self.archivos, self.salida)
            self.assertEqual(error.exception.salida, 3)

    def test_metrica_no_inventa_valor_ni_procedencia(self):
        for cambio in ("valor", "hash", "fecha", "nan"):
            documento = deepcopy(self.documentos[1])
            if cambio == "valor":
                documento["metrics"][0]["value"] = 999
            elif cambio == "hash":
                documento["metadata"]["metric_evidence"]["duration"]["sha256"] = "a" * 64
            elif cambio == "fecha":
                documento["metrics"][0]["checked_at"] = "sin_fecha"
            else:
                documento["metrics"][0]["value"] = float("nan")
            self.archivos[1].write_text(json.dumps(documento))
            with self.subTest(cambio=cambio), self.assertRaises(ErrorDatos):
                comparar(*self.archivos, self.salida)
            self.assertFalse(self.salida.exists())

    def test_revision_pendiente_no_habilita_piloto_listo(self):
        documento = self.documentos[1]
        ficha = documento["pilots"][0]
        ficha["state"] = "listo"
        ficha["metadata"]["review"] = dict(
            path="recurso.json",
            sha256=sha_archivo(self.raiz / "002/recurso.json"),
            decision="pendiente",
            author=None,
            at=None,
        )
        self.archivos[1].write_text(json.dumps(documento))
        with self.assertRaises(ErrorDatos) as error:
            comparar(*self.archivos, self.salida)
        self.assertEqual(error.exception.codigo, "piloto_revision_pendiente")

    def test_cli_json_sin_promocion_editorial(self):
        salida = io.StringIO()
        with contextlib.redirect_stdout(salida):
            codigo = main(
                [
                    "comparar",
                    "--base",
                    str(self.archivos[0]),
                    "--actual",
                    str(self.archivos[1]),
                    "--salida",
                    str(self.salida),
                    "--json",
                ]
            )
        self.assertEqual(codigo, 0, salida.getvalue())
        self.assertFalse(json.loads(salida.getvalue())["causality_claim"])


if __name__ == "__main__":
    unittest.main()
