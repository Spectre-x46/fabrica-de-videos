"""Escena sintética: proveedor y browser falsos; herramientas locales reales."""

import base64
import contextlib
import importlib.util
import io
import json
import os
from pathlib import Path
import subprocess
import sys
from unittest.mock import patch

from productor import adaptadores
from productor.base import RAIZ
from productor.manifiesto import guardar, nuevo, registrar_input
from productor.visual import comprobar, importar, sha
from productor.voz_peticion import huella

SCRIPTS = RAIZ / ".claude/skills/revision-audiovisual/scripts"
PNG = base64.b64decode(
    "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+jRZkAAAAASUVORK5CYII="
)


class FabricaSintetica:
    def __init__(self, raiz):
        self.ep = Path(raiz)
        self.prod = self.ep / "produccion"
        self.prod.mkdir()
        self.contador, self.interrumpir = {}, None
        self.escribir("guion.md", "Fixture narrada para prueba técnica")
        self.escribir(
            "produccion/anclas.json", [dict(id="s01_inicio", escena="S01", dice="fixture")]
        )
        self.escribir("produccion/palabras.json", [dict(p="fixture", ini=0, fin=1.5)])
        self.escribir(
            "produccion/escenas/S01/escena.json", dict(recursos={"imagen.png": "imagen.png"})
        )
        self.escribir("produccion/escenas/S01/marcado.html", '<img src="{{BASE}}imagen.png">')
        self.escribir("produccion/escenas/S01/construir.js", "function construir() {}")
        self.escribir("produccion/imagen.png", PNG)
        self.escribir("componentes/base.css", "body {margin:0}")
        self.escribir("componentes/base.js", "function utiles(){return {}}")
        self.escribir("componentes/recursos/grano.png", PNG)
        self.escribir("fixtures/gsap.js", "// Fixture GSAP; no se prueba render DOM")
        self.escribir(
            "produccion/sonido.json",
            dict(
                voz="../audio/voz.wav",
                cues=[dict(archivo="musica/cama.wav", puntos=[[0, -28], [2, -28]])],
            ),
        )
        (self.prod / "musica").mkdir()
        self.comando(
            [
                "ffmpeg",
                "-v",
                "error",
                "-y",
                "-f",
                "lavfi",
                "-i",
                "sine=frequency=110:duration=0.05",
                self.prod / "musica/cama.wav",
            ]
        )
        self.documento = nuevo("integracion-sintetica")
        entradas = [
            ("texto", "guion.md", "editorial"),
            ("anclas", "produccion/anclas.json", "config"),
            ("palabras", "produccion/palabras.json", "tiempos"),
            ("imagen", "produccion/imagen.png", "recurso"),
            ("escena_spec", "produccion/escenas/S01/escena.json", "config"),
            ("marcado", "produccion/escenas/S01/marcado.html", "codigo"),
            ("construccion", "produccion/escenas/S01/construir.js", "codigo"),
            ("base_css", "componentes/base.css", "codigo"),
            ("base_js", "componentes/base.js", "codigo"),
            ("grano", "componentes/recursos/grano.png", "recurso"),
            ("gsap", "fixtures/gsap.js", "codigo"),
            ("sonido", "produccion/sonido.json", "config"),
            ("cama", "produccion/musica/cama.wav", "recurso"),
        ]
        for identidad, relativa, tipo in entradas:
            self.documento = registrar_input(
                self.documento, self.ep, identidad, relativa, tipo, "fixture_sintetica"
            )
        self.agregar(
            "voz",
            "audio/voz.wav",
            ["texto"],
            dict(adapter="voz", text="Fixture narrada para prueba técnica", duration=2),
        )
        self.agregar(
            "tiempos",
            "produccion/tiempos.json",
            ["voz", "anclas", "palabras"],
            dict(
                adapter="anclas",
                anclas="produccion/anclas.json",
                palabras="produccion/palabras.json",
            ),
        )
        self.agregar(
            "escena",
            "produccion/render/S01/index.html",
            [
                "tiempos",
                "imagen",
                "escena_spec",
                "marcado",
                "construccion",
                "base_css",
                "base_js",
                "grano",
                "gsap",
            ],
            dict(adapter="escena", produccion="produccion"),
        )
        self.agregar(
            "render", "produccion/render/S01.mp4", ["escena"], dict(adapter="render", duration=2)
        )
        self.agregar(
            "mezcla",
            "produccion/mezcla.wav",
            ["voz", "tiempos", "sonido", "cama"],
            dict(adapter="mezcla", produccion="produccion", scene="S01"),
        )
        self.agregar(
            "master",
            "produccion/master.mp4",
            ["render", "mezcla"],
            dict(adapter="ensamblado", produccion="produccion", mezcla="produccion/mezcla.wav"),
        )
        self.agregar(
            "qa", "produccion/control/qa.json", ["master", "escena"], dict(adapter="qa_fixture")
        )
        guardar(self.ep, self.documento)
        self.escribir(
            "fixtures/playwright/index.js",
            """
const page={on(){},async goto(){},async waitForTimeout(){},async evaluate(fn){
 const s=fn.toString();if(s.includes('return out.sort'))return [];
 if(s.includes('duration()'))return 2;if(s.includes('!!'))return true;
 if(s.includes('window.__estado()'))return [];
}};
module.exports={chromium:{async launch(){return {async newPage(){return page},async close(){}}}}};
""",
        )

    def escribir(self, relativa, valor):
        archivo = self.ep / relativa
        archivo.parent.mkdir(parents=True, exist_ok=True)
        if isinstance(valor, bytes):
            archivo.write_bytes(valor)
        else:
            archivo.write_text(valor if isinstance(valor, str) else json.dumps(valor))

    def agregar(self, identidad, relativa, dependencias, config):
        self.documento["artifacts"].append(
            dict(
                id=identidad,
                scene="S01",
                path=relativa,
                sha256=None,
                config_hash=huella(config),
                inputs=dependencias,
                state="pendiente",
                metadata=dict(config=config),
            )
        )

    def comando(self, argumentos, env=None):
        return subprocess.run(
            [str(a) for a in argumentos],
            capture_output=True,
            text=True,
            check=True,
            timeout=60,
            env=env,
        )

    def armar(self):
        script = RAIZ / "fabrica/herramientas/armar_escena.py"
        spec = importlib.util.spec_from_file_location("armador_integracion", script)
        modulo = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(modulo)
        modulo.COMP, modulo.GSAP = str(self.ep / "componentes"), str(self.ep / "fixtures/gsap.js")
        with (
            patch.object(
                sys,
                "argv",
                [
                    str(script),
                    str(self.prod),
                    "S01",
                    "--salida",
                    str(self.prod / "render/S01"),
                    "--ancho",
                    "64",
                    "--alto",
                    "64",
                ],
            ),
            contextlib.redirect_stdout(io.StringIO()),
        ):
            modulo.main()

    def qa(self):
        referencias = []
        env = {
            **os.environ,
            "PRODUCTOR_PLAYWRIGHT": str(self.ep / "fixtures/playwright"),
            "HF_CHROME": "browser_falso",
        }
        for tipo, nombre in (("texto", "revisar_textos.cjs"), ("camara", "revisar_camara.cjs")):
            archivo = self.prod / "control" / (tipo + ".json")
            self.comando(
                ["node", SCRIPTS / nombre, self.prod / "render/S01", "--salida", archivo], env
            )
            referencias.append(
                dict(kind=tipo, path=archivo.relative_to(self.ep).as_posix(), sha256=sha(archivo))
            )
        archivo = self.prod / "control/quietud.json"
        self.comando(
            [
                RAIZ / ".venv-analisis/bin/python",
                "-I",
                SCRIPTS / "quietud.py",
                self.prod / "render/S01.mp4",
                self.prod / "palabras.json",
                "--salida",
                archivo,
            ]
        )
        referencias.append(
            dict(kind="quietud", path=archivo.relative_to(self.ep).as_posix(), sha256=sha(archivo))
        )
        informe = importar(
            self.ep,
            "S01",
            "produccion/render/S01.mp4",
            "produccion/render/S01/recursos-manifiesto.json",
            referencias,
        )
        capacidades = dict(
            capabilities=[
                dict(name=n, available=True)
                for n in ("node", "browser", "hyperframes", "playwright_externo")
            ]
        )
        with patch("productor.visual.diagnosticar", return_value=capacidades):
            resultado, codigo = comprobar(self.ep, informe)
        if codigo:
            raise AssertionError(resultado)
        self.escribir("produccion/control/qa.json", resultado)

    def ejecutar_nodo(self, ep, nodo, offline, run_id, max_caracteres, max_peticiones):
        identidad = nodo["id"]
        self.contador[identidad] = self.contador.get(identidad, 0) + 1
        if self.interrumpir == identidad:
            raise KeyboardInterrupt()
        if identidad == "escena":
            self.armar()
        elif identidad == "qa":
            self.qa()
        elif identidad in {"voz", "render"}:
            return adaptadores.ejecutar(ep, nodo, True, run_id)
        else:
            # Solo adaptadores locales de archivos sintéticos; jamás voz real.
            assert nodo["metadata"]["config"]["adapter"] in {"anclas", "mezcla", "ensamblado"}
            return adaptadores.ejecutar(ep, nodo, False, run_id)
        return dict(synthetic=True, adapter=identidad, output_validated=True)
