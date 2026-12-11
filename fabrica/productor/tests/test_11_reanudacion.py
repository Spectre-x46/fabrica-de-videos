"""Coordinación real de DAG con fixtures, interrupción, lock y lotes incompletos."""

from copy import deepcopy
import contextlib
import io
import json
import os
from pathlib import Path
import socket
import subprocess
import tempfile
import unittest
from unittest.mock import patch

from productor.__main__ import main
from productor import adaptadores
from productor.bloqueos import archivo_lock, bloquear, liberar
from productor.creditos import Diario
from productor.ejecucion import comprobar_presupuesto, ejecutar, reconciliar
from productor.esquemas import ErrorDatos
from productor.manifiesto import cargar, guardar, nuevo, plan, registrar_input
from productor.voz_peticion import huella


class ReanudacionTest(unittest.TestCase):
    def setUp(self):
        self.ep = Path(self.enterContext(tempfile.TemporaryDirectory()))
        for destino in (
            "socket.create_connection",
            "socket.socket.connect",
            "urllib.request.urlopen",
        ):
            self.enterContext(patch(destino, side_effect=AssertionError("red_prohibida")))
        (self.ep / "guion.md").write_text("Texto sintético")
        self.doc = registrar_input(
            nuevo("fixture"), self.ep, "guion", "guion.md", "editorial", "fixture"
        )
        self.agregar(
            "voz",
            "audio/voz.wav",
            ["guion"],
            dict(adapter="voz", text="Texto sintético", duration=1),
        )
        self.agregar(
            "tiempos",
            "produccion/tiempos.json",
            ["voz"],
            dict(adapter="falso", content={"synthetic": True}),
        )
        self.agregar(
            "render", "produccion/render/S01.mp4", ["tiempos"], dict(adapter="render", duration=1)
        )
        guardar(self.ep, self.doc)

    def agregar(self, identidad, archivo, dependencias, config):
        self.doc["artifacts"].append(
            dict(
                id=identidad,
                scene="S01",
                path=archivo,
                sha256=None,
                config_hash=huella(config),
                inputs=dependencias,
                state="pendiente",
                metadata=dict(config=config, estimated_characters=16 if identidad == "voz" else 0),
            )
        )

    def cli(self, *argumentos):
        salida = io.StringIO()
        with contextlib.redirect_stdout(salida):
            codigo = main(list(argumentos))
        return codigo, json.loads(salida.getvalue())

    def test_interrupcion_reanuda_solo_pendientes_sin_pagar_ni_regenerar(self):
        llamadas = []

        def interrumpir(ep, nodo, *args):
            llamadas.append(nodo["id"])
            if nodo["id"] == "tiempos":
                raise KeyboardInterrupt()
            return adaptadores.ejecutar(ep, nodo, *args)

        with self.assertRaises(KeyboardInterrupt):
            ejecutar(self.ep, "S01", adaptador=interrumpir)
        documento = cargar(self.ep)
        run_id = documento["runs"][0]["id"]
        voz_previa = (self.ep / "audio/voz.wav").read_bytes()
        diario = self.ep / "produccion/control/intentos-offline.jsonl"
        intentos_previos = diario.read_bytes()
        codigo, salida = self.cli(
            "reanudar", str(self.ep), "--run-id", run_id, "--offline", "--json"
        )
        self.assertEqual(codigo, 0, salida)
        self.assertEqual([n["id"] for n in salida["nodes"] if n["reused"]], ["voz"])
        self.assertEqual(diario.read_bytes(), intentos_previos)
        self.assertEqual((self.ep / "audio/voz.wav").read_bytes(), voz_previa)
        self.assertEqual(cargar(self.ep)["runs"][0]["state"], "vigente")
        self.assertFalse(archivo_lock(self.ep).exists())

    def test_lock_activo_no_ejecuta_y_no_se_libera_por_edad(self):
        with bloquear(self.ep, "dueno"), patch("productor.adaptadores.ejecutar") as adaptador:
            os.utime(archivo_lock(self.ep), (0, 0))
            codigo, error = self.cli("ejecutar", str(self.ep), "--escena", "S01", "--offline")
            self.assertEqual((codigo, error["code"]), (4, "episodio_bloqueado"))
            adaptador.assert_not_called()
            with self.assertRaises(ErrorDatos) as fallo:
                liberar(self.ep, "dueno")
            self.assertEqual(fallo.exception.codigo, "proceso_activo")

    def test_recuperacion_lock_muerto_explicita_y_host_ajeno_bloquea(self):
        archivo = archivo_lock(self.ep)
        archivo.parent.mkdir(parents=True, exist_ok=True)
        datos = dict(run_id="muerto", host=socket.gethostname(), pid=999999999)
        archivo.write_text(json.dumps(datos))
        codigo, salida = self.cli("liberar-lock", str(self.ep), "--run-id", "muerto")
        self.assertEqual(codigo, 0, salida)
        datos["host"] = "otra-maquina"
        archivo.write_text(json.dumps(datos))
        codigo, error = self.cli("liberar-lock", str(self.ep), "--run-id", "muerto")
        self.assertEqual((codigo, error["code"]), (4, "propietario_no_verificable"))
        self.assertTrue(archivo.exists())

    def test_exit_cero_lote_incompleto_falla_y_no_completa_nodo(self):
        def lote(ep, nodo, *args):
            if nodo["id"] == "render":
                proceso = subprocess.run(["true"], capture_output=True, check=True)
                self.assertEqual(proceso.returncode, 0)
                adaptadores.validar_lote({"jobs": []}, {"render": self.ep / nodo["path"]})
            return adaptadores.ejecutar(ep, nodo, *args)

        with self.assertRaises(ErrorDatos) as error:
            ejecutar(self.ep, "S01", adaptador=lote)
        self.assertEqual(error.exception.codigo, "lote_incompleto")
        documento = cargar(self.ep)
        self.assertEqual(documento["artifacts"][-1]["state"], "fallido")
        self.assertEqual(documento["runs"][0]["state"], "fallido")
        self.assertNotIn("render", documento["runs"][0]["outputs"])

    def test_presupuesto_hash_config_y_limites_antes_de_adaptadores(self):
        presupuesto = self.ep / "plan.json"
        presupuesto.write_text(json.dumps(plan(self.ep, "S01")))
        comprobar_presupuesto(self.ep, "S01", presupuesto, 100, 2)
        cambiado = deepcopy(self.doc)
        cambiado["artifacts"][0]["metadata"]["config"]["voice_id"] = "cambiada"
        guardar(self.ep, cambiado)
        with patch("productor.adaptadores.ejecutar") as adaptador:
            codigo, salida = self.cli(
                "ejecutar",
                str(self.ep),
                "--escena",
                "S01",
                "--real",
                "--presupuesto",
                str(presupuesto),
                "--max-caracteres",
                "100",
                "--max-peticiones",
                "2",
            )
            self.assertEqual((codigo, salida["code"]), (3, "presupuesto_obsoleto"))
            adaptador.assert_not_called()
            codigo, salida = self.cli("ejecutar", str(self.ep), "--escena", "S01", "--real")
            self.assertEqual((codigo, salida["code"]), (2, "presupuesto_y_limites_obligatorios"))
            adaptador.assert_not_called()

    def test_cambio_input_no_se_recalcula_sin_registrar_y_no_autopromueve_fixture(self):
        (self.ep / "guion.md").write_text("otro texto")
        codigo, error = self.cli("ejecutar", str(self.ep), "--escena", "S01", "--offline")
        self.assertEqual((codigo, error["code"]), (3, "input_no_registrado_o_modificado"))
        (self.ep / "guion.md").write_text("Texto sintético")
        ejecutar(self.ep, "S01")
        presupuesto = self.ep / "plan.json"
        presupuesto.write_text(json.dumps(plan(self.ep, "S01")))
        with patch("productor.adaptadores.ejecutar") as adaptador:
            codigo, error = self.cli(
                "ejecutar",
                str(self.ep),
                "--escena",
                "S01",
                "--real",
                "--presupuesto",
                str(presupuesto),
                "--max-caracteres",
                "100",
                "--max-peticiones",
                "2",
            )
        self.assertEqual((codigo, error["code"]), (3, "fixture_offline_no_promovible"))
        adaptador.assert_not_called()

    def test_conciliacion_expresa_no_reenvia(self):
        diario = Diario(self.ep / "produccion/control/intentos.jsonl", run_id="fixture")
        intento = diario.reservar("a" * 64, 10)
        diario.cambiar(intento, "enviado")
        diario.cambiar(intento, "incierto")
        resultado = self.ep / "resultado.json"
        resultado.write_text(
            json.dumps(
                dict(
                    state="completado",
                    source="comprobante humano",
                    observed={"credits": 10, "account_balance": None},
                )
            )
        )
        salida = reconciliar(self.ep, intento, resultado)
        self.assertTrue(salida["ok"])
        self.assertEqual(Diario(diario.ruta).ultimos[intento]["state"], "completado")

    def test_conciliacion_cola_truncada_conserva_original_y_consumo(self):
        diario = Diario(self.ep / "produccion/control/intentos.jsonl", run_id="fixture")
        intento = diario.reservar("b" * 64, 10)
        diario.cambiar(intento, "enviado")
        with diario.ruta.open("ab") as salida:
            salida.write(b'{"evento_interrumpido":')
        original = diario.ruta.read_bytes()
        resultado = self.ep / "resultado.json"
        resultado.write_text(
            json.dumps(
                dict(
                    state="fallido",
                    source="resultado verificado manualmente",
                    observed={"credits": 0, "account_balance": None},
                )
            )
        )
        codigo, informe = self.cli(
            "reconciliar", str(self.ep), "--attempt-id", intento, "--resultado", str(resultado)
        )
        self.assertEqual(codigo, 0, informe)
        self.assertEqual(Diario(diario.ruta).ultimos[intento]["observed"]["credits"], 0)
        copias = list(diario.ruta.parent.glob("intentos.truncado-*.jsonl"))
        self.assertEqual(len(copias), 1)
        self.assertEqual(copias[0].read_bytes(), original)

    def test_real_adaptador_local_anclas_con_entrada_sintetica(self):
        (self.ep / "anclas.json").write_text(
            json.dumps([dict(id="inicio", escena="S01", dice="hola")])
        )
        (self.ep / "palabras.json").write_text(json.dumps([dict(p="hola", ini=0.1, fin=0.5)]))
        nodo = dict(
            path="produccion/tiempos-reales.json",
            scene="S01",
            metadata=dict(
                config=dict(adapter="anclas", anclas="anclas.json", palabras="palabras.json")
            ),
        )
        resultado = adaptadores.ejecutar(self.ep, nodo, False, "fixture")
        self.assertTrue(resultado["output_validated"])
        self.assertEqual(json.loads((self.ep / nodo["path"]).read_text())["anclas"]["inicio"], 0.1)


if __name__ == "__main__":
    unittest.main()
