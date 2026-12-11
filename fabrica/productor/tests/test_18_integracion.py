"""Cadena audiovisual sintética completa y recuperación de fallos durables."""

import hashlib
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from soporte_integracion import FabricaSintetica
from productor.base import RAIZ, preflight
from productor.bloqueos import liberar
from productor.creditos import Diario, ErrorDiario, generar
from productor.ejecucion import ejecutar
from productor.esquemas import ErrorDatos, ruta
from productor.manifiesto import ahora, cargar, evaluar, guardar, plan, registrar_input, sha_archivo
from productor.media import duracion, flujo_unico, sondear
from productor.voz_peticion import CacheVoz, degradar, huella, peticion


class IntegracionTest(unittest.TestCase):
    def setUp(self):
        cache = RAIZ / ".cache-productor"
        cache.mkdir(exist_ok=True)
        self.ep = Path(
            self.enterContext(tempfile.TemporaryDirectory(dir=cache, prefix="e2e con espacios "))
        )
        for destino in (
            "socket.create_connection",
            "socket.socket.connect",
            "urllib.request.urlopen",
        ):
            self.enterContext(patch(destino, side_effect=AssertionError("red_prohibida")))
        self.fabrica = FabricaSintetica(self.ep)

    def test_cadena_completa_interrupcion_reanuda_sin_doble_voz(self):
        inventario = self.ep / "inventario.json"
        inventario.write_text(
            json.dumps(
                dict(schema_version=1, inputs=[(self.ep / "guion.md").relative_to(RAIZ).as_posix()])
            )
        )
        previo, codigo = preflight(inventario, self.ep / "preflight.json")
        self.assertEqual(codigo, 0, previo)
        self.assertEqual(len(plan(self.ep, "S01")["nodes"]), 7)
        self.fabrica.interrumpir = "render"
        with self.assertRaises(KeyboardInterrupt):
            ejecutar(self.ep, "S01", adaptador=self.fabrica.ejecutar_nodo)
        run_id = cargar(self.ep)["runs"][0]["id"]
        voz = (self.ep / "audio/voz.wav").read_bytes()
        diario = self.ep / "produccion/control/intentos-offline.jsonl"
        intentos = diario.read_bytes()
        self.fabrica.interrumpir = None
        reporte = ejecutar(self.ep, run_id=run_id, adaptador=self.fabrica.ejecutar_nodo)
        self.assertTrue(reporte["ok"])
        self.assertEqual(
            {n["id"] for n in reporte["nodes"] if n["reused"]},
            {"voz", "tiempos", "escena", "mezcla"},
        )
        self.assertEqual((self.ep / "audio/voz.wav").read_bytes(), voz)
        self.assertEqual(diario.read_bytes(), intentos)
        self.assertEqual(self.fabrica.contador["voz"], 1)
        master = self.ep / "produccion/master.mp4"
        datos = sondear(master)
        self.assertAlmostEqual(duracion(datos), 2, delta=2 / 30)
        self.assertEqual(flujo_unico(datos, "audio")["codec_name"], "aac")
        self.assertEqual(flujo_unico(datos, "video")["width"], 64)
        estado = evaluar(cargar(self.ep), self.ep)
        self.assertTrue(all(n["state"] == "vigente" for n in estado["artifacts"]))
        qa = json.loads((self.ep / "produccion/control/qa.json").read_text())
        self.assertTrue(qa["ok"])
        self.assertEqual(qa["review_state"], "pendiente")
        self.assertEqual(estado["reviews"], [])

    def test_recurso_modificado_bloquea_preserva_y_revision_no_resucita(self):
        ejecutar(self.ep, "S01", adaptador=self.fabrica.ejecutar_nodo)
        master = self.ep / "produccion/master.mp4"
        anterior = master.read_bytes()
        documento = cargar(self.ep)
        nodo = next(n for n in documento["artifacts"] if n["id"] == "master")
        documento["reviews"].append(
            dict(
                id="revision-fixture",
                artifact_id="master",
                artifact_hash=nodo["sha256"],
                author="Persona de fixture",
                at=ahora(),
                decision="aprobada",
                reason="No es aprobación del canal",
            )
        )
        guardar(self.ep, documento)
        imagen = self.ep / "produccion/imagen.png"
        imagen.write_bytes(imagen.read_bytes() + b"fixture-version-2")
        estados = {n["id"]: n["state"] for n in plan(self.ep, "S01")["nodes"]}
        self.assertEqual(
            {i for i, s in estados.items() if s == "obsoleto"}, {"escena", "render", "master", "qa"}
        )
        with self.assertRaises(ErrorDatos) as error:
            ejecutar(self.ep, "S01", adaptador=self.fabrica.ejecutar_nodo)
        self.assertEqual(error.exception.codigo, "input_no_registrado_o_modificado")
        self.assertEqual(master.read_bytes(), anterior)
        documento = registrar_input(
            cargar(self.ep),
            self.ep,
            "imagen",
            "produccion/imagen.png",
            "recurso",
            "fixture_version_2",
        )
        guardar(self.ep, documento)
        contador = dict(self.fabrica.contador)
        resultado = ejecutar(self.ep, "S01", adaptador=self.fabrica.ejecutar_nodo)
        self.assertEqual(
            {n["id"] for n in resultado["nodes"] if n["reused"]}, {"voz", "tiempos", "mezcla"}
        )
        self.assertEqual(self.fabrica.contador["voz"], contador["voz"])
        self.assertEqual(master.read_bytes(), anterior)
        self.assertEqual(cargar(self.ep)["reviews"][0]["decision"], "obsoleta")
        self.assertTrue(list(master.parent.glob("master.anterior-*.mp4")))
        self.assertEqual(next(master.parent.glob("master.anterior-*.mp4")).read_bytes(), anterior)

    def test_kill_real_despues_de_enviado_no_repite_y_lock_se_libera_explicito(self):
        codigo = """
import os,signal,sys
from pathlib import Path
from productor.bloqueos import bloquear
from productor.creditos import Diario
ep=Path(sys.argv[1])
with bloquear(ep,"kill-fixture"):
 d=Diario(ep/"produccion/control/intentos-kill.jsonl",run_id="kill-fixture")
 intento=d.reservar("a"*64,10);d.cambiar(intento,"enviado")
 (ep/"attempt-id.txt").write_text(intento)
 os.kill(os.getpid(),signal.SIGKILL)
"""
        proceso = subprocess.run(
            [sys.executable, "-I", "-c", codigo, str(self.ep)],
            capture_output=True,
            text=True,
            timeout=10,
        )
        self.assertEqual(proceso.returncode, -9, proceso.stderr)
        with self.assertRaises(ErrorDatos) as error:
            ejecutar(self.ep, "S01", adaptador=self.fabrica.ejecutar_nodo)
        self.assertEqual(error.exception.salida, 4)
        liberar(self.ep, "kill-fixture")
        diario = Diario(self.ep / "produccion/control/intentos-kill.jsonl", run_id="kill-fixture")
        intento = (self.ep / "attempt-id.txt").read_text()
        cache = CacheVoz(self.ep / "produccion/control/cache-kill")
        solicitud = peticion(
            "elevenlabs", "offline://fixture", dict(text="Fixture"), "falso", "sintetica"
        )
        llamadas = []

        def enviar(_):
            llamadas.append(1)
            return b"\0\0\1\0"

        with self.assertRaises(ErrorDiario) as error:
            generar(solicitud, enviar, diario, cache, {}, huella, degradar)
        self.assertEqual(error.exception.salida, 4)
        self.assertEqual(llamadas, [])
        diario.conciliar(
            intento,
            "fallido",
            dict(
                source="Fixture: proceso terminó antes del proveedor falso",
                observed=dict(credits=0, account_balance=None),
            ),
        )
        generar(solicitud, enviar, diario, cache, {}, huella, degradar)
        generar(solicitud, enviar, diario, cache, {}, huella, degradar)
        self.assertEqual(llamadas, [1])

    def test_hash_streaming_y_alias_env_rechazado_antes_de_lectura(self):
        archivo = self.ep / "grande.bin"
        archivo.write_bytes(b"fixture" * 100000)
        esperado = hashlib.sha256(archivo.read_bytes()).hexdigest()
        with patch.object(
            Path, "read_bytes", side_effect=AssertionError("carga_completa_prohibida")
        ):
            self.assertEqual(sha_archivo(archivo), esperado)
        (self.ep / ".env").write_text("NO_ABRIR_SECRETO")
        (self.ep / "alias.json").symlink_to(self.ep / ".env")
        with patch.object(Path, "open", side_effect=AssertionError("no_abrir_env")):
            with self.assertRaises(ErrorDatos) as error:
                ruta(self.ep, "alias.json")
        self.assertEqual(error.exception.salida, 2)

    def test_gate_rechaza_suites_vacias_fallidas_o_con_skips(self):
        spec = importlib.util.spec_from_file_location(
            "aceptacion", RAIZ / "fabrica/productor/aceptar.py"
        )
        gate = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(gate)
        for codigo, salida in (
            (0, "Ran 0 tests\nOK"),
            (0, "Ran 2 tests\nOK (skipped=1)"),
            (1, "Ran 2 tests\nFAILED"),
        ):
            with self.subTest(salida=salida), self.assertRaises(gate.ErrorGate):
                gate.validar_suite(codigo, salida)
        self.assertEqual(gate.validar_suite(0, "Ran 2 tests in 0.1s\nOK"), 2)


if __name__ == "__main__":
    unittest.main()
