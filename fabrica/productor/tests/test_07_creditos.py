"""Intentos durables, gasto desconocido explícito y ningún reenvío incierto."""

import io
import json
from pathlib import Path
import subprocess
import tempfile
import unittest
import urllib.error
from unittest.mock import patch

from productor.base import RAIZ
from productor import creditos, voz_peticion as voz


class CreditosTest(unittest.TestCase):
    def setUp(self):
        self.raiz = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.ruta = self.raiz / "intentos.jsonl"
        self.cache = voz.CacheVoz(self.raiz / "cache")
        self.solicitud = voz.peticion(
            "elevenlabs",
            "https://falso/voz",
            {"text": "Texto privado no debe aparecer en diario"},
            "falso",
            "falsa",
        )
        self.enterContext(patch("socket.socket.connect", side_effect=AssertionError("sin_red")))

    def generar(self, diario, enviar, solicitud=None):
        return creditos.generar(
            solicitud or self.solicitud, enviar, diario, self.cache, {}, voz.huella, voz.degradar
        )

    def test_completado_y_error_conocido_persisten(self):
        diario = creditos.Diario(self.ruta)
        self.generar(diario, lambda _: b"\x00\x10" * 600)
        segunda = voz.peticion(
            "elevenlabs", "https://falso/voz", {"text": "Otra frase"}, "falso", "falsa"
        )

        def fallar(_):
            raise urllib.error.HTTPError(
                "https://falso", 402, "rechazado", {}, io.BytesIO(b"clave-no-registrar")
            )

        with self.assertRaises(creditos.ErrorDiario) as fallo:
            self.generar(diario, fallar, segunda)
        self.assertEqual(fallo.exception.salida, 3)
        restaurado = creditos.Diario(self.ruta)
        self.assertEqual(
            [e["state"] for e in restaurado.ultimos.values()], ["completado", "fallido"]
        )
        self.assertTrue(all(e["observed"]["credits"] is None for e in restaurado.eventos))
        self.assertNotIn("privado", self.ruta.read_text())
        self.assertNotIn("clave-no-registrar", self.ruta.read_text())

    def test_interrupcion_exige_conciliacion(self):
        diario = creditos.Diario(self.ruta)
        intento = diario.reservar(voz.huella(self.solicitud), len(self.solicitud["text"]))
        diario.cambiar(intento, "enviado")
        restaurado = creditos.Diario(self.ruta)
        with self.assertRaises(creditos.ErrorDiario) as fallo:
            restaurado.bloquear_inciertos()
        self.assertEqual(fallo.exception.salida, 4)
        self.assertEqual(creditos.Diario(self.ruta).ultimos[intento]["state"], "incierto")
        restaurado.conciliar(intento, "fallido", {"source": "respuesta revisada del proveedor"})
        creditos.Diario(self.ruta).bloquear_inciertos()

    def test_cola_truncada_se_conserva_y_bloquea(self):
        diario = creditos.Diario(self.ruta)
        intento = diario.reservar(voz.huella(self.solicitud), 12)
        diario.cambiar(intento, "enviado")
        with self.ruta.open("ab") as archivo:
            archivo.write(b'{"state":')
        anterior = self.ruta.read_bytes()
        with self.assertRaises(creditos.ErrorDiario) as fallo:
            creditos.Diario(self.ruta).bloquear_inciertos()
        self.assertEqual(fallo.exception.salida, 4)
        self.assertEqual(self.ruta.read_bytes(), anterior)

    def escenario(self, modo):
        programa = r"""
import contextlib,importlib.util,io,json,sys,tempfile,urllib.error
from pathlib import Path
from unittest.mock import patch
import numpy as np
raiz=Path(sys.argv[1]);modo=sys.argv[2]
spec=importlib.util.spec_from_file_location('voz_prueba',raiz/'fabrica/herramientas/voz_dirigida.py')
m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
llamadas=[];claves=[]
m.clave=lambda *a:claves.append(1) or 'falsa'
class Respuesta:
 def __enter__(self):return self
 def __exit__(self,*a):pass
 def read(self):return np.full(1200,7000,np.int16).tobytes()
def enviar(req,timeout=0):
 llamadas.append(1)
 if modo=='desconocido':raise urllib.error.URLError('respuesta perdida')
 if modo=='conocido' and len(llamadas)==2:raise urllib.error.HTTPError(req.full_url,402,'rechazo',{},io.BytesIO(b'no generar'))
 return Respuesta()
with tempfile.TemporaryDirectory() as temporal,patch('urllib.request.urlopen',side_effect=enviar),patch('socket.socket.connect',side_effect=AssertionError('sin_red')):
 p=Path(temporal);g=p/'guion.md';s=p/'voz.wav'
 g.write_text(chr(10).join(['{informa} Primera idea.','{informa} Segunda idea.','']))
 def correr():
  extras={'peticiones':['--max-peticiones','1'],'caracteres':['--max-caracteres','14'],'estimar':['--estimar']}.get(modo,[])
  sys.argv=['voz_dirigida.py',str(g),str(s),'--proveedor','elevenlabs','--modelo','falso','--voz','falsa','--sin-etiquetas',*extras]
  with contextlib.redirect_stdout(io.StringIO()):
   try:m.main();return 0
   except m.CREDITOS.ErrorDiario as e:return e.salida
 primero=correr();diario=p/'voz-cache/intentos.jsonl'
 if modo=='conocido':
  assert primero==3 and not s.exists();assert correr()==0 and s.exists();assert len(llamadas)==3
 elif modo=='desconocido':
  assert primero==4
  m.clave=lambda *a:(_ for _ in ()).throw(AssertionError('no leer clave al bloquear'))
  assert correr()==4 and len(llamadas)==1
 elif modo in ('peticiones','caracteres'):
  assert primero==3 and len(llamadas)==1 and not s.exists()
 else:
  assert primero==0 and not llamadas and not claves and not (p/'voz-cache').exists()
 estados=[json.loads(l)['state'] for l in diario.read_text().splitlines()] if diario.exists() else []
 print(json.dumps(dict(calls=len(llamadas),states=estados)))
"""
        resultado = subprocess.run(
            [str(RAIZ / ".venv-analisis/bin/python"), "-I", "-c", programa, str(RAIZ), modo],
            capture_output=True,
            text=True,
            timeout=30,
        )
        self.assertEqual(resultado.returncode, 0, resultado.stderr)
        return json.loads(resultado.stdout)

    def test_script_reanuda_solo_bloque_fallido(self):
        resultado = self.escenario("conocido")
        self.assertEqual(resultado["calls"], 3)
        self.assertEqual(resultado["states"].count("completado"), 2)
        self.assertEqual(resultado["states"].count("fallido"), 1)

    def test_script_sin_retry_de_resultado_desconocido(self):
        resultado = self.escenario("desconocido")
        self.assertEqual(resultado["calls"], 1)
        self.assertEqual(resultado["states"][-1], "incierto")

    def test_limites_antes_de_enviar(self):
        for modo in ("peticiones", "caracteres"):
            with self.subTest(modo=modo):
                self.assertEqual(self.escenario(modo)["calls"], 1)

    def test_estimar_no_crea_cache_ni_lee_clave(self):
        self.assertEqual(self.escenario("estimar"), {"calls": 0, "states": []})


if __name__ == "__main__":
    unittest.main()
