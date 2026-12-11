"""Adaptadores explícitos; offline produce fixtures y real usa herramientas locales."""

import io
import hashlib
import json
import math
from pathlib import Path
import struct
import subprocess
import tempfile
import wave

from productor.base import RAIZ
from productor.creditos import Diario, ErrorDiario, generar
from productor.esquemas import ErrorDatos, ruta
from productor.media import duracion, flujo_unico, publicar, sondear
from productor.voz_peticion import CacheVoz, canonico, degradar, escribir_atomico, huella, peticion


def comando(argumentos, cwd=None):
    try:
        resultado = subprocess.run(
            [str(a) for a in argumentos],
            cwd=cwd,
            capture_output=True,
            text=True,
            timeout=600,
            check=False,
        )
    except (OSError, subprocess.SubprocessError):
        raise ErrorDatos("adaptador_no_disponible", 3) from None
    if resultado.returncode:
        raise ErrorDatos("adaptador_fallido", 4 if resultado.returncode == 4 else 3)
    return resultado


def validar_lote(informe, esperados):
    """Exit0 no certifica un lote: cada trabajo debe tener resultado verificable."""
    if not isinstance(informe, dict) or not isinstance(informe.get("jobs"), list):
        raise ErrorDatos("lote_sin_resultados", 3)
    trabajos = informe["jobs"]
    if any(not isinstance(t, dict) or not isinstance(t.get("id"), str) for t in trabajos):
        raise ErrorDatos("lote_resultado_invalido", 3)
    por_id = {t["id"]: t for t in trabajos}
    if len(por_id) != len(trabajos) or set(por_id) != set(esperados):
        raise ErrorDatos("lote_incompleto", 3)
    for identidad, salida in esperados.items():
        trabajo = por_id[identidad]
        if (
            trabajo.get("state") != "completed"
            or Path(trabajo.get("output", "")).resolve() != Path(salida).resolve()
        ):
            raise ErrorDatos("trabajo_no_completado", 3)
        datos = sondear(salida)
        flujo_unico(datos, "video")
        duracion(datos)
    return trabajos


def voz_falsa(episodio, nodo, run_id, config):
    """PCM sintético con caché/diario reales y endpoint aislado de proveedores."""
    texto = config.get("text", "Fixture sintética sin afirmaciones del canal")
    segundos = config.get("duration", 1)
    if (
        not isinstance(texto, str)
        or not texto
        or type(segundos) not in (int, float)
        or not 0 < segundos <= 60
    ):
        raise ErrorDatos("fixture_voz_invalida")
    solicitud = peticion(
        "elevenlabs", "offline://fixture", dict(text=texto, duration=segundos), "falso", "sintetica"
    )
    cache = CacheVoz(ruta(episodio, "produccion/control/cache-offline"))
    diario = Diario(ruta(episodio, "produccion/control/intentos-offline.jsonl"), run_id=run_id)

    def enviar(_):
        return b"".join(
            struct.pack("<h", round(6000 * math.sin(2 * math.pi * 220 * i / 24000)))
            for i in range(round(segundos * 24000))
        )

    try:
        pcm, ficha = generar(solicitud, enviar, diario, cache, {}, huella, degradar)
    except ErrorDiario as error:
        raise ErrorDatos(error.codigo, error.salida) from None
    buffer = io.BytesIO()
    with wave.open(buffer, "wb") as wav:
        wav.setparams((1, 2, 24000, 0, "NONE", "not compressed"))
        wav.writeframes(pcm)
    publicar_datos(ruta(episodio, nodo["path"]), buffer.getvalue(), config)
    return dict(adapter="voz_falsa", request_hash=ficha["key"], review_state="pendiente")


def validar_salida(archivo, config):
    if not archivo.is_file() or archivo.stat().st_size == 0:
        raise ErrorDatos("output_ausente_o_vacio", 3)
    if archivo.suffix in {".wav", ".mp4", ".m4a"}:
        datos = sondear(archivo)
        duracion(datos)
        if archivo.suffix == ".mp4":
            flujo_unico(datos, "video")
        else:
            flujo_unico(datos, "audio")
    elif archivo.suffix == ".json":
        try:
            json.loads(archivo.read_text())
        except ValueError:
            raise ErrorDatos("output_json_invalido", 3) from None
    if archivo.suffix == ".html":
        inventario = archivo.parent / "recursos-manifiesto.json"
        if not inventario.is_file():
            raise ErrorDatos("inventario_escena_ausente", 3)
        try:
            recursos = json.loads(inventario.read_text())["archivos"]
            for recurso in recursos:
                ruta_recurso = ruta(archivo.parent, recurso["path"])
                if hashlib.sha256(ruta_recurso.read_bytes()).hexdigest() != recurso["sha256"]:
                    raise ErrorDatos("recurso_escena_obsoleto", 3)
        except (OSError, ValueError, KeyError, TypeError):
            raise ErrorDatos("inventario_escena_invalido", 3) from None


def publicar_datos(archivo, datos, config):
    archivo.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=archivo.parent) as temp:
        temporal = Path(temp) / archivo.name
        escribir_atomico(temporal, datos)
        validar_salida(temporal, config)
        publicar({archivo: temporal})


def ejecutar(episodio, nodo, offline, run_id, max_caracteres=None, max_peticiones=None):
    config = nodo.get("metadata", {}).get("config", {})
    adaptador = config.get("adapter")
    archivo = ruta(episodio, nodo["path"])
    if offline:
        if adaptador == "voz":
            evidencia = voz_falsa(episodio, nodo, run_id, config)
        elif adaptador == "falso":
            publicar_datos(
                archivo,
                (canonico(config.get("content", {"synthetic": True})) + "\n").encode(),
                config,
            )
            evidencia = dict(adapter="falso", synthetic=True)
        elif adaptador == "render":
            archivo.parent.mkdir(parents=True, exist_ok=True)
            with tempfile.TemporaryDirectory(dir=archivo.parent) as temp:
                temporal = Path(temp) / "render.mp4"
                comando(
                    [
                        "ffmpeg",
                        "-v",
                        "error",
                        "-y",
                        "-f",
                        "lavfi",
                        "-i",
                        f"color=c=blue:s=64x64:r=30:d={float(config.get('duration', 1))}",
                        "-c:v",
                        "libx264",
                        "-pix_fmt",
                        "yuv420p",
                        temporal,
                    ]
                )
                validar_salida(temporal, config)
                publicar({archivo: temporal})
            evidencia = dict(adapter="render_sintetico", synthetic=True)
        else:
            raise ErrorDatos("adaptador_offline_no_permitido")
    else:
        evidencia = real(episodio, nodo, run_id, max_caracteres, max_peticiones)
    validar_salida(archivo, config)
    return evidencia


def real(episodio, nodo, run_id, max_caracteres, max_peticiones):
    config = nodo["metadata"]["config"]
    nombre = config.get("adapter")
    destino = ruta(episodio, nodo["path"])

    def p(clave):
        if clave not in config:
            raise ErrorDatos("config_adapter_incompleta")
        return ruta(episodio, config[clave])

    herramientas = RAIZ / "fabrica/herramientas"
    python = RAIZ / ".venv-analisis/bin/python"
    if nombre == "voz":
        requeridas = {"provider", "voice_id", "model", "guion"}
        if not requeridas <= config.keys():
            raise ErrorDatos("voz_efectiva_no_declarada")
        argumentos = [
            python,
            "-I",
            herramientas / "voz_dirigida.py",
            p("guion"),
            destino,
            "--proveedor",
            config["provider"],
            "--voz",
            config["voice_id"],
            "--modelo",
            config["model"],
            "--run-id",
            run_id,
            "--diario",
            ruta(episodio, "produccion/control/intentos.jsonl"),
            "--max-caracteres",
            str(max_caracteres),
            "--max-peticiones",
            str(max_peticiones),
        ]
    elif nombre == "anclas":
        argumentos = [
            python,
            "-I",
            herramientas / "anclas.py",
            p("anclas"),
            p("palabras"),
            destino,
            "--modo",
            "produccion",
        ]
        for clave in ("locucion", "segmentos", "voz", "excepciones"):
            if clave in config:
                argumentos += ["--" + clave, p(clave)]
    elif nombre == "escena":
        if destino.name != "index.html":
            raise ErrorDatos("salida_escena_debe_ser_index")
        argumentos = [
            python,
            "-I",
            herramientas / "armar_escena.py",
            p("produccion"),
            nodo["scene"],
            "--salida",
            destino.parent,
            "--modo",
            "produccion",
        ]
    elif nombre == "mezcla":
        argumentos = [
            python,
            "-I",
            herramientas / "mezclar_escena.py",
            p("produccion"),
            config.get("scene", nodo["scene"]),
            destino,
        ]
    elif nombre == "ensamblado":
        argumentos = [
            python,
            "-I",
            herramientas / "ensamblar_episodio.py",
            p("produccion"),
            p("mezcla"),
            destino,
        ]
        if "subtitulos" in config:
            argumentos += ["--subtitulos", p("subtitulos")]
        if config.get("entrega") is True:
            argumentos.append("--entrega")
    elif nombre == "render":
        hf = RAIZ / "fabrica/prueba-motores/hyperframes/node_modules/.bin/hyperframes"
        destino.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(dir=destino.parent) as temp:
            temporal = Path(temp) / "render.mp4"
            comando([hf, "render", p("html_dir"), "-o", temporal, "--fps", "30", "--crf", "18"])
            validar_salida(temporal, config)
            publicar({destino: temporal})
        return dict(adapter=nombre, output_validated=True)
    else:
        raise ErrorDatos("adaptador_real_no_permitido")
    comando(argumentos)
    return dict(adapter=nombre, output_validated=True)
