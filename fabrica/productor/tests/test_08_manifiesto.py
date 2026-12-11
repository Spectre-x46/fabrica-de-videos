"""Cambios locales, procedencia, rutas y revisiones sin red ni medios privados."""

from copy import deepcopy
import contextlib
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from productor.__main__ import main
from productor.esquemas import ErrorDatos
from productor.manifiesto import (
    ahora,
    cargar,
    evaluar,
    guardar,
    nuevo,
    plan,
    registrar_artefacto,
    registrar_input,
)


class ManifiestoTest(unittest.TestCase):
    def setUp(self):
        self.ep = Path(self.enterContext(tempfile.TemporaryDirectory()))
        for destino in (
            "socket.create_connection",
            "socket.socket.connect",
            "urllib.request.urlopen",
        ):
            self.enterContext(patch(destino, side_effect=AssertionError("red_prohibida")))
        self.doc = nuevo("sintetico")
        self.escribir("episodio.json", "editorial intacto")
        for escena in ("S01", "S03"):
            voz = f"audio/{escena}.wav"
            self.escribir(voz, "voz sintetica " + escena)
            self.doc = registrar_input(self.doc, self.ep, "voz-" + escena, voz, "voz", "fixture")
            for etapa, dependencia in (
                ("tiempos", "voz-" + escena),
                ("render", "tiempos-" + escena),
            ):
                relativa = f"produccion/{escena}/{etapa}.json"
                self.escribir(relativa, etapa + escena)
                self.doc = registrar_artefacto(
                    self.doc,
                    self.ep,
                    etapa + "-" + escena,
                    escena,
                    relativa,
                    [dependencia],
                    {"fps": 30},
                )
        artefacto = self.doc["artifacts"][1]
        self.doc["reviews"].append(
            dict(
                id="escucha",
                artifact_id=artefacto["id"],
                artifact_hash=artefacto["sha256"],
                author="Persona",
                at=ahora(),
                decision="aprobada",
                reason="Revisión explícita",
            )
        )
        guardar(self.ep, self.doc)

    def escribir(self, relativa, texto):
        archivo = self.ep / relativa
        archivo.parent.mkdir(parents=True, exist_ok=True)
        archivo.write_text(texto)

    def cli(self, *argumentos):
        salida = io.StringIO()
        with contextlib.redirect_stdout(salida):
            codigo = main(list(argumentos))
        return codigo, json.loads(salida.getvalue())

    def test_cambio_voz_invalida_solo_descendientes_y_revision(self):
        self.escribir("audio/S01.wav", "voz modificada")
        anterior = (self.ep / "produccion/control/manifiesto.json").read_bytes()
        codigo, salida = self.cli("plan", str(self.ep), "--json")
        self.assertEqual(codigo, 0)
        estados = {n["id"]: n["state"] for n in salida["nodes"]}
        self.assertEqual(
            estados,
            {
                "tiempos-S01": "obsoleto",
                "render-S01": "obsoleto",
                "tiempos-S03": "vigente",
                "render-S03": "vigente",
            },
        )
        revision = salida["metadata"]["reviews"][0]
        self.assertEqual(revision["decision"], "obsoleta")
        self.assertEqual(revision["metadata"]["reason"], "revision_obsoleta")
        self.assertEqual((self.ep / "episodio.json").read_text(), "editorial intacto")
        self.assertEqual((self.ep / "produccion/control/manifiesto.json").read_bytes(), anterior)
        self.assertIsNone(salida["estimated_money"])

    def test_configuracion_contenido_y_baseline_actualizado_no_certifican_derivados(self):
        for cambio in ("config", "archivo", "baseline"):
            with self.subTest(cambio=cambio):
                documento = deepcopy(self.doc)
                if cambio == "config":
                    documento["artifacts"][0]["metadata"]["config"]["fps"] = 24
                elif cambio == "archivo":
                    self.escribir("produccion/S01/tiempos.json", "editado")
                else:
                    self.escribir("audio/S01.wav", "nueva voz")
                    documento = registrar_input(
                        documento, self.ep, "voz-S01", "audio/S01.wav", "voz", "fixture"
                    )
                informe = evaluar(documento, self.ep)
                self.assertEqual(informe["artifacts"][0]["state"], "obsoleto")
                self.assertEqual(informe["artifacts"][1]["state"], "obsoleto")
                self.assertEqual(informe["artifacts"][2]["state"], "vigente")
                self.escribir("produccion/S01/tiempos.json", "tiemposS01")

    def test_ciclos_referencias_rutas_schemas_no_escriben(self):
        anterior = (self.ep / "produccion/control/manifiesto.json").read_bytes()
        casos = []
        d = deepcopy(self.doc)
        d["artifacts"][0]["inputs"] = ["render-S01"]
        casos.append(d)
        d = deepcopy(self.doc)
        d["artifacts"][0]["inputs"] = ["desconocido"]
        casos.append(d)
        for ruta_mala in ("../fuera", "/tmp/externo", ".env", "produccion/../../fuera"):
            d = deepcopy(self.doc)
            d["inputs"][0]["path"] = ruta_mala
            casos.append(d)
        for campo, valor in (("schema_version", True), ("intruso", 1), ("inputs", {})):
            d = deepcopy(self.doc)
            d[campo] = valor
            casos.append(d)
        for documento in casos:
            with self.subTest(documento=documento):
                with self.assertRaises(ErrorDatos) as error:
                    guardar(self.ep, documento)
                self.assertEqual(error.exception.salida, 2)
                self.assertEqual(
                    (self.ep / "produccion/control/manifiesto.json").read_bytes(), anterior
                )

    def test_symlink_externo_y_colisiones(self):
        (self.ep / "enlace").symlink_to(self.ep.parent, target_is_directory=True)
        for cambio in ("symlink", "editorial", "duplicada", "input"):
            d = deepcopy(self.doc)
            if cambio == "symlink":
                d["inputs"][0]["path"] = "enlace/fuera"
            elif cambio == "editorial":
                d["artifacts"][0]["path"] = "episodio.json"
            elif cambio == "duplicada":
                d["artifacts"][1]["path"] = d["artifacts"][0]["path"]
            else:
                d["artifacts"][0]["path"] = d["inputs"][0]["path"]
            with self.subTest(cambio=cambio), self.assertRaises(ErrorDatos):
                guardar(self.ep, d)

    def test_revision_no_se_aprueba_y_falta_procedencia_bloquea_vigencia(self):
        d = deepcopy(self.doc)
        d["reviews"][0]["decision"] = "pendiente"
        self.assertEqual(evaluar(d, self.ep)["reviews"][0]["decision"], "pendiente")
        del d["artifacts"][0]["metadata"]["input_hashes"]
        self.assertEqual(evaluar(d, self.ep)["artifacts"][0]["state"], "obsoleto")
        d = deepcopy(self.doc)
        d["reviews"][0]["author"] = None
        with self.assertRaises(ErrorDatos):
            guardar(self.ep, d)

    def test_filtro_escena_y_error_cli_exacto(self):
        salida = plan(self.ep, "S03")
        self.assertEqual({n["id"] for n in salida["nodes"]}, {"tiempos-S03", "render-S03"})
        codigo, error = self.cli("plan", str(self.ep), "--escena", "S99")
        self.assertEqual((codigo, error["code"]), (3, "escena_ausente"))
        self.escribir("produccion/control/manifiesto.json", '{"schema_version": true}')
        codigo, error = self.cli("plan", str(self.ep))
        self.assertEqual((codigo, error["code"]), (2, "manifiesto_invalido"))

    def test_escritura_atomica_preserva_anterior(self):
        anterior = cargar(self.ep)
        with patch("productor.voz_peticion.os.replace", side_effect=OSError("fallo")):
            with self.assertRaises(ErrorDatos) as error:
                guardar(self.ep, self.doc)
        self.assertEqual(error.exception.salida, 3)
        self.assertEqual(cargar(self.ep), anterior)


if __name__ == "__main__":
    unittest.main()
