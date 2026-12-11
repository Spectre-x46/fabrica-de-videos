"""Registro observado, banco vigente y capacidad condicionada a reposición medida."""

from copy import deepcopy
import contextlib
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from productor.__main__ import main
from productor.creditos import Diario
from productor.esquemas import ErrorDatos
from productor.manifiesto import ahora, guardar, nuevo, registrar_input, registrar_artefacto
from productor.operacion import informe, registrar


class OperacionTest(unittest.TestCase):
    def setUp(self):
        self.raiz = Path(self.enterContext(tempfile.TemporaryDirectory()))
        for destino in (
            "socket.create_connection",
            "socket.socket.connect",
            "urllib.request.urlopen",
        ):
            self.enterContext(patch(destino, side_effect=AssertionError("red_prohibida")))
        self.docs = []
        for identidad in ("001", "002"):
            ep = self.raiz / identidad
            ep.mkdir()
            (ep / "brief.md").write_text("Fixture técnica sintética")
            (ep / "produccion").mkdir()
            (ep / "produccion/master.mp4").write_bytes(b"Master de fixture: no video del canal")
            (ep / "publicacion").mkdir()
            (ep / "publicacion/paquete.json").write_text('{"synthetic": true}')
            doc = registrar_input(nuevo(identidad), ep, "guion", "brief.md", "editorial", "fixture")
            doc = registrar_artefacto(
                doc, ep, "master", None, "produccion/master.mp4", ["guion"], {"synthetic": True}
            )
            doc = registrar_artefacto(
                doc,
                ep,
                "packaging",
                None,
                "publicacion/paquete.json",
                ["master"],
                {"synthetic": True},
            )
            doc["metadata"] = dict(roles=dict(master="master", packaging="packaging"))
            for nodo in doc["artifacts"]:
                doc["reviews"].append(
                    dict(
                        id="revision-" + nodo["id"],
                        artifact_id=nodo["id"],
                        artifact_hash=nodo["sha256"],
                        author="Persona de fixture",
                        at="2026-10-20T00:00:00Z",
                        decision="aprobada",
                        reason="Fixture, no aprobación del canal",
                    )
                )
            guardar(ep, doc)
            self.docs.append(doc)
        self.seleccion = self.raiz / "manifiestos.json"
        self.seleccion.write_text(
            json.dumps(dict(schema_version=1, episodes=[dict(path=i) for i in ("001", "002")]))
        )
        self.registro = self.raiz / "sesiones.jsonl"
        self.entrada = self.raiz / "sesion.json"
        self.sesion = dict(
            schema_version=1,
            run_id="fixture-001",
            episode_id="001",
            stage="produccion",
            active_minutes=120,
            elapsed_minutes=180,
            rework_minutes=20,
            category="correccion",
            at=ahora(),
            metadata=dict(measurement_scope="episode_complete"),
        )
        self.entrada.write_text(json.dumps(self.sesion))

    def test_tiempos_retrabajo_banco_y_capacidad_con_reposicion_medida(self):
        registrar(self.registro, self.entrada)
        otra = dict(
            self.sesion,
            run_id="fixture-002",
            episode_id="002",
            active_minutes=60,
            elapsed_minutes=90,
            rework_minutes=10,
        )
        self.entrada.write_text(json.dumps(otra))
        registrar(self.registro, self.entrada)
        salida = informe(self.registro, self.seleccion, 3)
        self.assertEqual(
            (salida["active_minutes"], salida["elapsed_minutes"], salida["rework_minutes"]),
            (180, 270, 30),
        )
        self.assertEqual(salida["bank_ready"], 2)
        self.assertEqual(salida["weekly_capacity"], 2)
        self.assertEqual(salida["capacity_state"], "estimable")
        self.assertEqual(salida["metadata"]["replacement_episodes_measured"], 2)
        self.assertIsNone(salida["metadata"]["historical_hours"])
        self.assertIsNone(salida["metadata"]["costs"]["estimated_characters"])
        self.assertEqual(salida["metadata"]["target_bank"], 3)

    def test_faltan_horas_o_reposicion_no_se_inventa_cadencia(self):
        registrar(self.registro, self.entrada)
        salida = informe(self.registro, self.seleccion)
        self.assertIsNone(salida["weekly_capacity"])
        self.assertEqual(salida["capacity_state"], "no_estimable")
        self.sesion["metadata"]["measurement_scope"] = "partial"
        self.entrada.write_text(json.dumps(self.sesion))
        otro = self.raiz / "parcial.jsonl"
        registrar(otro, self.entrada)
        salida = informe(otro, self.seleccion, 10)
        self.assertIsNone(salida["weekly_capacity"])
        self.assertEqual(salida["metadata"]["replacement_episodes_measured"], 0)

    def test_revision_obsoleta_rechazada_o_fixture_excluye_banco(self):
        original = deepcopy(self.docs[1])
        for caso in ("hash", "rechazo", "offline"):
            doc = deepcopy(original)
            if caso == "hash":
                doc["reviews"][0]["artifact_hash"] = "b" * 64
            elif caso == "rechazo":
                revision = dict(
                    doc["reviews"][0],
                    id="rechazo-posterior",
                    decision="rechazada",
                    at="2026-10-21T00:00:00Z",
                )
                doc["reviews"].append(revision)
            else:
                doc["artifacts"][0]["metadata"]["offline"] = True
            guardar(self.raiz / "002", doc)
            salida = informe(self.registro, self.seleccion, 3)
            self.assertEqual(salida["bank_ready"], 1)
            self.assertFalse(salida["metadata"]["bank"][1]["ready"])
        guardar(self.raiz / "002", original)
        (self.raiz / "002/produccion/master.mp4").write_bytes(b"cambio posterior")
        self.assertEqual(informe(self.registro, self.seleccion, 3)["bank_ready"], 1)

    def test_sesion_negativa_incoherente_y_repeticion(self):
        for valores in ((-1, 2, 0), (3, 2, 0), (1, 2, 3)):
            documento = dict(
                self.sesion,
                active_minutes=valores[0],
                elapsed_minutes=valores[1],
                rework_minutes=valores[2],
            )
            self.entrada.write_text(json.dumps(documento))
            with self.assertRaises(ErrorDatos) as error:
                registrar(self.registro, self.entrada)
            self.assertEqual(error.exception.salida, 2)
            self.assertFalse(self.registro.exists())
        self.entrada.write_text(json.dumps(self.sesion))
        registrar(self.registro, self.entrada)
        anterior = self.registro.read_bytes()
        registrar(self.registro, self.entrada)
        self.assertEqual(self.registro.read_bytes(), anterior)
        self.sesion["active_minutes"] = 121
        self.entrada.write_text(json.dumps(self.sesion))
        with self.assertRaises(ErrorDatos) as error:
            registrar(self.registro, self.entrada)
        self.assertEqual(error.exception.codigo, "sesion_contradictoria")
        self.assertEqual(self.registro.read_bytes(), anterior)

    def test_consumo_estimado_observado_y_atribucion_separados(self):
        diario = Diario(self.raiz / "001/produccion/control/intentos.jsonl", run_id="fixture")
        uno = diario.reservar("a" * 64, 10)
        diario.cambiar(uno, "enviado")
        diario.cambiar(uno, "completado")
        dos = diario.reservar("b" * 64, 10)
        diario.cambiar(dos, "enviado")
        diario.cambiar(dos, "incierto")
        diario.conciliar(
            dos,
            "completado",
            dict(source="comprobante fixture", observed=dict(credits=5, account_balance=None)),
        )
        seleccion = json.loads(self.seleccion.read_text())
        seleccion["metadata"] = dict(
            ledgers=[dict(episode_path="001", path="produccion/control/intentos.jsonl")]
        )
        self.seleccion.write_text(json.dumps(seleccion))
        costos = informe(self.registro, self.seleccion, 3)["metadata"]["costs"]
        self.assertEqual((costos["estimated_characters"], costos["estimated_requests"]), (20, 2))
        self.assertIsNone(costos["observed_credits"])
        self.assertEqual(costos["known_observed_credits"], 5)
        self.assertEqual(costos["attribution"], "incierta")
        self.assertIsNone(costos["estimated_money"])

    def test_cli_y_diario_sesion_truncado(self):
        salida = io.StringIO()
        with contextlib.redirect_stdout(salida):
            codigo = main(
                [
                    "operacion",
                    "registrar",
                    "--registro",
                    str(self.registro),
                    "--sesion",
                    str(self.entrada),
                ]
            )
        self.assertEqual(codigo, 0, salida.getvalue())
        salida = io.StringIO()
        with contextlib.redirect_stdout(salida):
            codigo = main(
                [
                    "operacion",
                    "informe",
                    "--registro",
                    str(self.registro),
                    "--manifiestos",
                    str(self.seleccion),
                    "--horas-disponibles",
                    "3",
                ]
            )
        self.assertEqual(codigo, 0, salida.getvalue())
        self.assertEqual(json.loads(salida.getvalue())["bank_ready"], 2)
        with self.registro.open("ab") as archivo:
            archivo.write(b'{"parcial":')
        original = self.registro.read_bytes()
        with self.assertRaises(ErrorDatos) as error:
            informe(self.registro, self.seleccion, 3)
        self.assertEqual(error.exception.salida, 3)
        self.assertEqual(self.registro.read_bytes(), original)


if __name__ == "__main__":
    unittest.main()
