"""A/B trazable, invariancia léxica y estimación real sin proveedor."""

from copy import deepcopy
import contextlib
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import wave

from productor.__main__ import main
from productor.direccion import preparar
from productor.esquemas import ErrorDatos
from productor.manifiesto import ahora, sha_archivo
from productor.media import duracion, sondear
from productor.pasajes import tokens
from productor.voz_peticion import huella, CacheVoz, peticion


class DireccionTest(unittest.TestCase):
    def setUp(self):
        self.ep = Path(self.enterContext(tempfile.TemporaryDirectory()))
        for destino in (
            "socket.create_connection",
            "socket.socket.connect",
            "urllib.request.urlopen",
        ):
            self.enterContext(patch(destino, side_effect=AssertionError("red_prohibida")))
        self.bloques = []
        for texto, fuente in (
            ("Primero, una prueba.", "F00"),
            ("Hicieron una apuesta: agua a punto de hervir.", "F01"),
            ("A la mañana siguiente: veinte grados. Todos.", "F02"),
            ("Después, observan.", "F03"),
        ):
            self.bloques.append(
                dict(
                    text=texto,
                    source_ids=[fuente],
                    intention="informa",
                    direction=dict(
                        turn="Preparación", focus="prueba", air="Que el espectador anticipe"
                    ),
                    pause_after=0.4,
                )
            )
        (self.ep / "guion.md").write_text(
            "## S03 · Fixture\n"
            + "\n".join("{informa} " + b["text"] + " (pausa 0.4)" for b in self.bloques)
            + "\n## S04\nOtra escena\n"
        )
        (self.ep / "fuentes.md").write_text("Fixture sintética: F00 F01 F02 F03\n")
        self.audio = self.ep / "audio/referencia.wav"
        self.audio.parent.mkdir()
        with wave.open(str(self.audio), "wb") as w:
            w.setparams((1, 2, 24000, 0, "NONE", "not compressed"))
            w.writeframes(b"\0\0" * 24000 * 46)
        segmentos = [
            dict(texto=b["text"], ini=a, fin=z)
            for b, (a, z) in zip(self.bloques, [(0, 5), (5, 22), (22, 40), (40, 45)])
        ]
        (self.ep / "segmentos.json").write_text(json.dumps(segmentos))
        config = dict(
            provider="elevenlabs",
            voice_id="clon-b-fixture",
            model="eleven_v4",
            stability=0.5,
            seseo=False,
            tags=False,
        )
        original = deepcopy(self.bloques[1:3])
        alternativa = deepcopy(original)
        alternativa[0]["text"] = "Hicieron una apuesta… agua a punto de hervir."
        alternativa[1]["text"] = "A la mañana siguiente… veinte grados. Todos."
        alternativa[1]["pause_after"] = 0.8
        self.doc = dict(
            schema_version=1,
            scene="S03",
            guion_path="guion.md",
            guion_sha256=sha_archivo(self.ep / "guion.md"),
            source_path="fuentes.md",
            source_sha256=sha_archivo(self.ep / "fuentes.md"),
            blocks=self.bloques,
            start_block=1,
            end_block=2,
            variants=[
                dict(id="A", blocks=original, config=config),
                dict(id="B", blocks=alternativa, config=deepcopy(config)),
            ],
            timing=dict(
                path="segmentos.json",
                sha256=sha_archivo(self.ep / "segmentos.json"),
                audio_sha256=sha_archivo(self.audio),
            ),
        )
        self.ref = dict(
            schema_version=1,
            approved=True,
            author="Persona en fixture",
            at=ahora(),
            audio_path="audio/referencia.wav",
            audio_sha256=sha_archivo(self.audio),
            blocks_hash=huella(original),
            config=config,
        )
        self.pasaje, self.referencia = self.ep / "pasaje.json", self.ep / "referencia.json"
        self.salida = self.ep / "produccion/control/ab.json"
        self.guardar()

    def guardar(self):
        self.pasaje.write_text(json.dumps(self.doc))
        self.referencia.write_text(json.dumps(self.ref))

    def preparar(self, semilla=42):
        return preparar(self.ep, self.pasaje, self.referencia, self.salida, semilla)

    def test_kit_35s_estimacion_vecinos_hashes_y_formulario_ciego(self):
        originales = {
            p: p.read_bytes()
            for p in (self.audio, self.ep / "guion.md", self.pasaje, self.referencia)
        }
        reporte = self.preparar()
        self.assertEqual(reporte["state"], "listo_para_generar")
        self.assertEqual(reporte["metadata"]["measured_passage"]["duration"], 35)
        self.assertGreater(reporte["estimated_characters"], 0)
        self.assertIsNone(reporte["estimated_money"])
        self.assertFalse(reporte["metadata"]["generated_audio"])
        self.assertEqual(reporte["review_state"], "pendiente")
        carpeta = Path(reporte["metadata"]["kit_path"])
        clave = json.loads((carpeta / "clave-tecnica.json").read_text())
        formulario = json.loads((carpeta / "escucha-ciega.json").read_text())
        self.assertEqual(set(clave.values()), {"A", "B"})
        for muestra in formulario["samples"]:
            self.assertIsNone(muestra["identity"])
            self.assertIsNone(muestra["emotion"])
            self.assertIsNone(muestra["naturalness"])
        for variante in reporte["variants"]:
            if clave[variante["id"]] == "A":
                self.assertAlmostEqual(duracion(sondear(variante["audio_path"])), 35, places=2)
            else:
                self.assertIsNone(variante["audio_path"])
                self.assertTrue(variante["estimation"]["includes_context_neighbors"])
                self.assertEqual(len(variante["estimation"]["blocks"]), 4)
        for archivo, contenido in originales.items():
            self.assertEqual(archivo.read_bytes(), contenido)
        self.assertFalse((self.ep / "audio/voz-cache").exists())

    def test_misma_semilla_y_pausa_no_inventan_llamadas(self):
        a = self.preparar(9)
        b = self.preparar(9)
        self.assertEqual(
            json.loads((Path(a["metadata"]["kit_path"]) / "clave-tecnica.json").read_text()),
            json.loads((Path(b["metadata"]["kit_path"]) / "clave-tecnica.json").read_text()),
        )
        self.assertEqual(a["estimated_characters"], b["estimated_characters"])
        self.assertNotEqual(a["metadata"]["kit_path"], b["metadata"]["kit_path"])

    def test_cache_efectiva_reutiliza_vecinos_sin_consumo_nuevo(self):
        ventana = [self.bloques[0], *self.doc["variants"][1]["blocks"], self.bloques[3]]
        config = self.doc["variants"][1]["config"]
        cache = CacheVoz(self.ep / "audio/voz-cache")
        for i, bloque in enumerate(ventana):
            cuerpo = dict(
                text=bloque["text"],
                model_id=config["model"],
                voice_settings=dict(stability=config["stability"], similarity_boost=0.75),
            )
            if i:
                cuerpo["previous_text"] = ventana[i - 1]["text"]
            if i + 1 < len(ventana):
                cuerpo["next_text"] = ventana[i + 1]["text"]
            solicitud = peticion(
                "elevenlabs",
                f"https://api.elevenlabs.io/v1/text-to-speech/{config['voice_id']}?output_format=pcm_24000",
                cuerpo,
                config["model"],
                config["voice_id"],
            )
            cache.guardar(solicitud, b"\0\0\1\0")
        reporte = self.preparar()
        self.assertEqual(reporte["estimated_characters"], 0)
        self.assertEqual(reporte["metadata"]["estimated_requests"], 0)
        self.assertIsNone(reporte["estimated_money"])

    def test_sin_tiempos_o_referencia_no_inventa_audio_ni_duracion(self):
        self.doc["timing"] = None
        self.guardar()
        reporte = self.preparar()
        self.assertEqual(reporte["state"], "pendiente_de_recorte")
        self.assertIsNone(reporte["metadata"]["measured_passage"])
        self.ref["approved"] = False
        self.guardar()
        reporte = self.preparar()
        self.assertEqual(reporte["state"], "referencia_faltante")
        self.assertEqual(reporte["variants"], [])

    def test_cambios_palabras_cifras_fuentes_rechazados_preservan_a(self):
        self.salida.parent.mkdir(parents=True)
        self.salida.write_text("informe anterior")
        original = deepcopy(self.doc)
        for cambio in ("palabra", "cifra", "fuente", "orden"):
            self.doc = deepcopy(original)
            b = self.doc["variants"][1]["blocks"]
            if cambio == "palabra":
                b[0]["text"] = b[0]["text"].replace("apuesta", "respuesta")
            elif cambio == "cifra":
                b[1]["text"] = b[1]["text"].replace("veinte", "treinta")
            elif cambio == "fuente":
                b[0]["source_ids"] = ["F02"]
            else:
                b.reverse()
            self.guardar()
            with self.subTest(cambio=cambio), self.assertRaises(ErrorDatos) as error:
                self.preparar()
            self.assertEqual(
                (error.exception.salida, error.exception.codigo),
                (3, "variante_modifica_tokens_o_fuentes"),
            )
            self.assertEqual(self.salida.read_text(), "informe anterior")
            self.assertEqual(self.doc["variants"][0], original["variants"][0])

    def test_agrupacion_permitida_y_unicode_nfc_casefold(self):
        b = self.doc["variants"][1]["blocks"]
        b[0]["text"] += " " + b[1]["text"]
        b[0]["source_ids"] += b[1]["source_ids"]
        del b[1]
        self.guardar()
        self.assertEqual(self.preparar()["state"], "listo_para_generar")
        self.assertEqual(tokens("MAÑANA… 20,5 <short pause> grados"), tokens("mañana 20 5 grados"))

    def test_tiempos_audio_y_fuente_modificados_bloquean(self):
        self.audio.write_bytes(b"audio cambiado")
        with self.assertRaises(ErrorDatos) as error:
            self.preparar()
        self.assertEqual(error.exception.codigo, "referencia_audio_obsoleta")

    def test_cli_solo_prepara_json_sin_proveedor(self):
        salida = io.StringIO()
        with contextlib.redirect_stdout(salida):
            codigo = main(
                [
                    "preparar-ab",
                    str(self.ep),
                    "--pasaje",
                    str(self.pasaje),
                    "--referencia",
                    str(self.referencia),
                    "--salida",
                    str(self.salida),
                    "--semilla",
                    "2",
                ]
            )
        self.assertEqual(codigo, 0, salida.getvalue())
        self.assertEqual(json.loads(salida.getvalue())["review_state"], "pendiente")


if __name__ == "__main__":
    unittest.main()
