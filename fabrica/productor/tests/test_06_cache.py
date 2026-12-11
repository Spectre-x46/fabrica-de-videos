"""Probar la petición real, su contexto y caché sin llamar a servicios."""

import json
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch

from productor.base import RAIZ
from productor import voz_peticion as voz


class CacheTest(unittest.TestCase):
    def setUp(self):
        self.raiz = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.cache = voz.CacheVoz(self.raiz / "voz-cache")
        self.peticion = voz.peticion(
            "elevenlabs",
            "https://proveedor-falso/v1/voz?output_format=pcm_24000",
            {"text": "Segunda idea", "model_id": "falso", "previous_text": "Primera idea"},
            "falso",
            "voz-falsa",
        )
        self.enterContext(patch("socket.socket.connect", side_effect=AssertionError("sin_red")))

    def test_reutilizar_y_hash_contextual(self):
        ficha = self.cache.guardar(self.peticion, b"\x00\x10" * 600)
        self.assertEqual(self.cache.leer(self.peticion)[1]["key"], ficha["key"])
        diferente = json.loads(json.dumps(self.peticion))
        diferente["previous_text"] = "Otro contexto"
        diferente["settings"]["payload"]["previous_text"] = "Otro contexto"
        self.assertNotEqual(voz.huella(diferente), ficha["key"])
        self.assertIsNone(self.cache.leer(diferente))

    def test_legacy_sin_cargar_ni_modificar(self):
        self.cache.legacy.mkdir()
        legado = self.cache.legacy / "antiguo.npy"
        legado.write_bytes(b"legacy-no-cargar")
        estimacion = voz.estimar([self.peticion], self.cache)
        self.assertEqual(estimacion["legacy"][0]["state"], "legacy_no_verificado")
        self.assertEqual(estimacion["requests"], 1)
        self.assertEqual(legado.read_bytes(), b"legacy-no-cargar")
        self.assertFalse(self.cache.raiz.exists())

    def test_degradada_distinta_y_reutilizable(self):
        degradada = voz.degradar(self.peticion)
        ficha = self.cache.guardar(degradada, b"\x00\x10" * 600, self.peticion)
        self.assertNotEqual(ficha["key"], voz.huella(self.peticion))
        datos, recuperada = self.cache.leer(self.peticion)
        self.assertEqual(recuperada["request"]["context_mode"], "degraded")
        self.assertEqual(datos, b"\x00\x10" * 600)

    def test_corrupcion_no_regenera_silenciosamente(self):
        ficha = self.cache.guardar(self.peticion, b"\x00\x10" * 600)
        (self.cache.raiz / (ficha["key"] + ".pcm")).write_bytes(b"corrupto")
        with self.assertRaises(voz.ErrorCache):
            self.cache.leer(self.peticion)

    def test_gemini_estilo_es_parte_de_la_peticion(self):
        cuerpo = {
            "model": "falso",
            "input": [
                {"content": [{"text": "La misma frase", "annotations": [{"style": "curioso"}]}]}
            ],
        }
        primera = voz.peticion("gemini", "https://falso/interactions", cuerpo, "falso", "voz")
        self.cache.guardar(primera, b"\x00\x10" * 600)
        cuerpo["input"][0]["content"][0]["annotations"][0]["style"] = "reflexivo"
        segunda = voz.peticion("gemini", "https://falso/interactions", cuerpo, "falso", "voz")
        self.assertIsNone(self.cache.leer(segunda))

    def escenario(self, degradar=False, respaldo=False):
        programa = r"""
import contextlib, importlib.util, io, json, sys, tempfile, types, urllib.error
from pathlib import Path
from unittest.mock import patch
import numpy as np
raiz=Path(sys.argv[1]); degradar=sys.argv[2]=='1';respaldo=sys.argv[3]=='1'
spec=importlib.util.spec_from_file_location('voz_en_prueba',raiz/'fabrica/herramientas/voz_dirigida.py')
m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
m.time=types.SimpleNamespace(sleep=lambda *a:None)
m.clave=lambda *a:'clave-falsa';m.saldo_11=lambda *a:(0,10000)
llamadas=[];rechazos=[]
class Respuesta:
 def __enter__(self):return self
 def __exit__(self,*a):pass
 def read(self):return np.full(1200,8000,np.int16).tobytes()
def enviar(req,timeout=0):
 cuerpo=json.loads(req.data)
 if degradar and ('previous_text' in cuerpo or 'next_text' in cuerpo):
  rechazos.append(cuerpo)
  raise urllib.error.HTTPError(req.full_url,400,'contexto',{},io.BytesIO(b'previous_text unsupported'))
 llamadas.append(cuerpo);return Respuesta()
with tempfile.TemporaryDirectory() as carpeta, patch('urllib.request.urlopen',side_effect=enviar),patch('socket.socket.connect',side_effect=AssertionError('sin_red')):
 carpeta=Path(carpeta);guion=carpeta/'guion.md';salida=carpeta/'voz.wav'
 guion.write_text(chr(10).join(['{informa} Primera idea.','{informa} Segunda idea.','']))
 def correr(*extras):
  sys.argv=['voz_dirigida.py',str(guion),str(salida),'--proveedor','elevenlabs','--voz','falsa','--modelo','falso','--sin-etiquetas',*(['--respaldo','alternativo'] if respaldo else []),*extras]
  texto=io.StringIO()
  with contextlib.redirect_stdout(texto):m.main()
  return texto.getvalue()
 correr();cantidad=len(llamadas);audio=salida.read_bytes()
 m.clave=lambda *a:(_ for _ in ()).throw(AssertionError('no leer clave para cache'))
 correr();assert len(llamadas)==cantidad and salida.read_bytes()==audio
 estimacion=json.loads(correr('--estimar'));assert estimacion['requests']==0
 if not degradar:
  guion.write_text(chr(10).join(['{informa} Cambió la primera idea.','{informa} Segunda idea.','']))
  estimacion=json.loads(correr('--estimar'));assert [b['index'] for b in estimacion['blocks'] if not b['cached']]==[0,1]
  m.clave=lambda *a:'clave-falsa';correr();assert len(llamadas)==4
  guion.write_text(chr(10).join(['{informa} Cambió la primera idea. (pausa 1.7)','{informa} Segunda idea.','']))
  m.clave=lambda *a:(_ for _ in ()).throw(AssertionError('procesamiento local no requiere clave'))
  correr();assert len(llamadas)==4
 fichas=[json.loads(p.read_text()) for p in (carpeta/'voz-cache/v2').glob('*.json') if not p.name.endswith('.alias.json')]
 assert fichas and all(f['request']['context_mode']==('degraded' if degradar else 'full') for f in fichas)
 assert all(f['request']['model']==('alternativo' if respaldo else 'falso') for f in fichas)
 assert all(c['model_id']==('alternativo' if respaldo else 'falso') for c in llamadas)
 print(json.dumps(dict(calls=len(llamadas),rejections=len(rechazos))))
"""
        resultado = subprocess.run(
            [
                str(RAIZ / ".venv-analisis/bin/python"),
                "-I",
                "-c",
                programa,
                str(RAIZ),
                "1" if degradar else "0",
                "1" if respaldo else "0",
            ],
            capture_output=True,
            text=True,
            timeout=30,
        )
        self.assertEqual(resultado.returncode, 0, resultado.stderr)
        return json.loads(resultado.stdout)

    def test_script_numpy_cache_vecinos_y_procesamiento_local(self):
        self.assertEqual(self.escenario()["calls"], 4)

    def test_http400_registra_peticion_real_y_alias(self):
        resultado = self.escenario(degradar=True)
        self.assertEqual(resultado, {"calls": 2, "rejections": 2})

    def test_respaldo_conserva_modelo_real_en_clave_y_procedencia(self):
        self.assertEqual(self.escenario(respaldo=True)["calls"], 4)


if __name__ == "__main__":
    unittest.main()
