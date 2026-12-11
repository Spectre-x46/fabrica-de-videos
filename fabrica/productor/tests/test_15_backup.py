"""Copiar selección explícita, corromper un bit y recuperar sin sobreescrituras."""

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
from productor.esquemas import ErrorDatos
from productor.manifiesto import ahora, sha_archivo
from productor.respaldo import respaldar, recuperar


class BackupTest(unittest.TestCase):
    def setUp(self):
        self.raiz = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.ep = self.raiz / "episodio"
        (self.ep / "audio").mkdir(parents=True)
        self.voz = self.ep / "audio/sintetica.wav"
        with wave.open(str(self.voz), "wb") as w:
            w.setparams((1, 2, 24000, 0, "NONE", "not compressed"))
            w.writeframes(b"\0\0" * 2400)
        self.doc = dict(
            schema_version=1,
            items=[
                dict(
                    path="audio/sintetica.wav",
                    size=self.voz.stat().st_size,
                    sha256=sha_archivo(self.voz),
                    license=None,
                    origin="generacion_sintetica_fixture",
                    backup_path=None,
                )
            ],
            checked_at=ahora(),
        )
        self.inventario = self.ep / "inventario.json"
        self.guardar()
        self.backup, self.recuperado = self.raiz / "respaldo con espacios", self.raiz / "recuperado"
        for destino in (
            "socket.create_connection",
            "socket.socket.connect",
            "urllib.request.urlopen",
        ):
            self.enterContext(patch(destino, side_effect=AssertionError("red_prohibida")))

    def guardar(self):
        self.inventario.write_text(json.dumps(self.doc))

    def cli(self, *args):
        salida = io.StringIO()
        with contextlib.redirect_stdout(salida):
            codigo = main(list(args))
        return codigo, json.loads(salida.getvalue())

    def test_respaldo_recuperacion_hash_identico_y_fuente_intacta(self):
        original = self.voz.read_bytes()
        codigo, informe = self.cli(
            "respaldo",
            str(self.ep),
            "--inventario",
            str(self.inventario),
            "--destino",
            str(self.backup),
        )
        self.assertEqual(codigo, 0, informe)
        self.assertEqual(informe["metadata"]["licenses_pending"], ["audio/sintetica.wav"])
        codigo, informe = self.cli(
            "recuperar",
            "--inventario",
            str(self.backup / "inventario.json"),
            "--destino",
            str(self.recuperado),
        )
        self.assertEqual(codigo, 0, informe)
        self.assertEqual((self.recuperado / "audio/sintetica.wav").read_bytes(), original)
        self.assertEqual(self.voz.read_bytes(), original)
        self.assertIsNone(json.loads(self.inventario.read_text())["items"][0]["backup_path"])

    def test_bit_corrupto_y_destino_ocupado_no_sobrescriben(self):
        respaldar(self.ep, self.inventario, self.backup)
        copia = self.backup / "media/audio/sintetica.wav"
        datos = bytearray(copia.read_bytes())
        datos[-1] ^= 1
        copia.write_bytes(datos)
        codigo, error = self.cli(
            "recuperar",
            "--inventario",
            str(self.backup / "inventario.json"),
            "--destino",
            str(self.recuperado),
        )
        self.assertEqual((codigo, error["code"]), (3, "medio_corrupto_o_ausente"))
        self.assertFalse(self.recuperado.exists())
        self.recuperado.mkdir()
        aprobado = self.recuperado / "aprobado.mp4"
        aprobado.write_bytes(b"aprobado")
        with self.assertRaises(ErrorDatos) as error:
            recuperar(self.backup / "inventario.json", self.recuperado)
        self.assertEqual(error.exception.codigo, "destino_respaldo_ocupado")
        self.assertEqual(aprobado.read_bytes(), b"aprobado")

    def test_seleccion_privada_env_symlink_rechazada_antes_de_leer(self):
        (self.ep / ".env").write_text("NO_LEER_SECRETO")
        clon = self.ep / "audio/clon/muestra.wav"
        clon.parent.mkdir()
        clon.write_bytes(b"muestra privada")
        (self.ep / "audio/enlace.wav").symlink_to(self.ep / ".env")
        original = deepcopy(self.doc)
        for ruta in (".env", "audio/clon/muestra.wav", "audio/enlace.wav", "../fuera.wav"):
            self.doc = deepcopy(original)
            self.doc["items"].append(
                dict(
                    path=ruta,
                    size=1,
                    sha256="a" * 64,
                    license=None,
                    origin="fixture",
                    backup_path=None,
                )
            )
            self.guardar()
            # Ningún medio, ni siquiera el primer ítem válido, se lee antes de autorizar TODOS.
            with patch.object(Path, "read_bytes", side_effect=AssertionError("no_leer_medios")):
                with self.subTest(ruta=ruta), self.assertRaises(ErrorDatos) as error:
                    respaldar(self.ep, self.inventario, self.backup)
            self.assertEqual(error.exception.salida, 2)
            self.assertFalse(self.backup.exists())

    def test_copia_corrupta_impide_publicar_y_no_borra_fuente(self):
        import shutil

        copiar = shutil.copyfile

        def corromper(origen, destino):
            copiar(origen, destino)
            with Path(destino).open("ab") as archivo:
                archivo.write(b"bit_extra")

        original = self.voz.read_bytes()
        with patch("productor.respaldo.shutil.copyfile", side_effect=corromper):
            with self.assertRaises(ErrorDatos) as error:
                respaldar(self.ep, self.inventario, self.backup)
        self.assertEqual(error.exception.salida, 3)
        self.assertFalse(self.backup.exists())
        self.assertEqual(self.voz.read_bytes(), original)

    def test_recuperacion_reubicada_y_ruta_maliciosa_no_se_lee(self):
        respaldar(self.ep, self.inventario, self.backup)
        movido = self.raiz / "backup movido"
        self.backup.rename(movido)
        recuperar(movido / "inventario.json", self.recuperado)
        self.assertEqual(
            sha_archivo(self.recuperado / "audio/sintetica.wav"), sha_archivo(self.voz)
        )
        inventario = json.loads((movido / "inventario.json").read_text())
        inventario["items"][0]["backup_path"] = "../../.env"
        (movido / "inventario.json").write_text(json.dumps(inventario))
        with (
            patch.object(Path, "read_bytes", side_effect=AssertionError("no_leer_medios")),
            self.assertRaises(ErrorDatos) as error,
        ):
            recuperar(movido / "inventario.json", self.raiz / "otro")
        self.assertEqual(error.exception.salida, 2)


if __name__ == "__main__":
    unittest.main()
