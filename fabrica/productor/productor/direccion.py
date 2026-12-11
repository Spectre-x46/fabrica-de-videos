"""Preparación A/B local: identidad textual, estimación efectiva y escucha pendiente."""

from copy import deepcopy
import json
from pathlib import Path
import random
import subprocess
import tempfile
import uuid

from productor.base import RAIZ
from productor.esquemas import ErrorDatos, exigir, ruta
from productor.media import publicar
from productor.manifiesto import sha_archivo
from productor.pasajes import comprobar_tiempos, referencia_valida, validar_pasaje
from productor.voz_peticion import canonico, huella


def leer(archivo, opcional=False):
    archivo = Path(archivo).resolve()
    exigir(not any(p.startswith(".env") for p in archivo.parts), "ruta_protegida")
    try:
        return json.loads(archivo.read_text())
    except FileNotFoundError:
        if opcional:
            return None
        raise ErrorDatos("pasaje_ausente", 3) from None
    except OSError:
        raise ErrorDatos("pasaje_ilegible", 3) from None
    except ValueError:
        raise ErrorDatos("pasaje_json_invalido") from None


def estimacion(guion, salida_audio, config):
    argumentos = [
        str(RAIZ / ".venv-analisis/bin/python"),
        "-I",
        str(RAIZ / "fabrica/herramientas/voz_dirigida.py"),
        str(guion),
        str(salida_audio),
        "--proveedor",
        config["provider"],
        "--voz",
        config["voice_id"],
        "--modelo",
        config["model"],
        "--estabilidad",
        str(config["stability"]),
        "--sin-etiquetas",
        "--estimar",
    ]
    if config["seseo"]:
        argumentos.append("--seseo")
    try:
        proceso = subprocess.run(argumentos, capture_output=True, text=True, timeout=30)
        if proceso.returncode:
            raise ErrorDatos("estimacion_voz_bloqueada", 3)
        datos = json.loads(proceso.stdout)
        exigir(
            datos["schema_version"] == 2
            and type(datos["characters"]) is int
            and datos["characters"] >= 0
        )
        return datos
    except (OSError, subprocess.SubprocessError):
        raise ErrorDatos("runtime_voz_no_disponible", 3) from None
    except (ValueError, TypeError, KeyError):
        raise ErrorDatos("estimacion_voz_invalida", 3) from None


def guardar_reporte(destino, reporte):
    destino.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=destino.parent) as temp:
        temporal = Path(temp) / "informe.json"
        temporal.write_text(canonico(reporte) + "\n")
        publicar({destino: temporal})


def preparar(episodio, pasaje, referencia, salida, semilla):
    episodio = Path(episodio).resolve()
    destino = Path(salida).resolve()
    exigir(
        destino.suffix == ".json" and destino.is_relative_to(ruta(episodio, "produccion/control")),
        "salida_ab_no_tecnica",
    )
    exigir(
        destino not in {Path(pasaje).resolve(), Path(referencia).resolve()},
        "salida_ab_sobrescribe_input",
    )
    exigir(type(semilla) is int)
    documento = leer(pasaje)
    try:
        validar_pasaje(documento, episodio)
        aprobacion = leer(referencia, opcional=True)
        audio = referencia_valida(aprobacion, episodio, documento["variants"][0])
        recorte = comprobar_tiempos(documento, episodio, audio) if audio else None
    except (TypeError, KeyError, AttributeError):
        raise ErrorDatos("contrato_pasaje_invalido") from None
    reporte = dict(
        schema_version=1,
        ok=True,
        state="listo_para_generar",
        variants=[],
        effective_config={v["id"]: v["config"] for v in documento["variants"]},
        estimated_characters=0,
        estimated_money=None,
        review_state="pendiente",
        metadata=dict(
            passage_hash=huella(documento),
            reference_hash=huella(aprobacion) if aprobacion else None,
            seed=semilla,
            measured_passage=recorte,
            generated_audio=False,
            config_sources=dict(
                model="explicito",
                voice_id="referencia_aprobada",
                stability="explicita",
                remaining_provider_defaults="no_verificados",
            ),
        ),
    )
    if audio is None or recorte is None:
        reporte["state"] = "referencia_faltante" if audio is None else "pendiente_de_recorte"
        guardar_reporte(destino, reporte)
        return reporte
    carpeta = destino.parent / ("ab-" + uuid.uuid4().hex)
    carpeta.mkdir(parents=True)
    etiquetas = list(range(1, len(documento["variants"]) + 1))
    random.Random(semilla).shuffle(etiquetas)
    clave, formulario = {}, []
    for variante, etiqueta in zip(documento["variants"], etiquetas):
        nombre = f"muestra-{etiqueta}"
        clave[nombre] = variante["id"]
        archivo_audio = None
        if variante["id"] == "A":
            archivo_audio = carpeta / (nombre + ".wav")
            try:
                subprocess.run(
                    [
                        "ffmpeg",
                        "-v",
                        "error",
                        "-y",
                        "-ss",
                        str(recorte["start"]),
                        "-i",
                        str(audio),
                        "-t",
                        str(recorte["duration"]),
                        "-c:a",
                        "pcm_s24le",
                        str(archivo_audio),
                    ],
                    capture_output=True,
                    check=True,
                    timeout=30,
                )
            except (OSError, subprocess.SubprocessError):
                raise ErrorDatos("recorte_referencia_fallido", 3) from None
            estimado = dict(
                characters=0, requests=0, blocks=[], source="referencia_aprobada_reutilizada"
            )
        else:
            inicio, fin = documento["start_block"], documento["end_block"]
            ventana = (
                deepcopy(documento["blocks"][max(0, inicio - 1) : inicio])
                + variante["blocks"]
                + deepcopy(documento["blocks"][fin + 1 : fin + 2])
            )
            guion = carpeta / (nombre + ".md")
            guion.write_text(
                "## S03\n"
                + "\n".join(
                    "{" + b["intention"] + "} " + b["text"] + f" (pausa {b['pause_after']})"
                    for b in ventana
                )
                + "\n"
            )
            estimado = estimacion(
                guion, ruta(episodio, "audio/ab-pendiente.wav"), variante["config"]
            )
            estimado["includes_context_neighbors"] = True
        reporte["estimated_characters"] += estimado["characters"]
        reporte["variants"].append(
            dict(
                id=nombre,
                blocks_hash=huella(variante["blocks"]),
                config_hash=huella(variante["config"]),
                audio_path=str(archivo_audio) if archivo_audio else None,
                audio_sha256=sha_archivo(archivo_audio) if archivo_audio else None,
                estimation=estimado,
                state="referencia" if archivo_audio else "pendiente_de_generacion",
            )
        )
        formulario.append(
            dict(
                sample=nombre,
                identity=None,
                emotion=None,
                naturalness=None,
                notes=None,
                timecodes=[],
                decision="pendiente",
            )
        )
    formulario.sort(key=lambda f: f["sample"])
    (carpeta / "clave-tecnica.json").write_text(canonico(clave) + "\n")
    (carpeta / "escucha-ciega.json").write_text(
        canonico(dict(review_state="pendiente", samples=formulario)) + "\n"
    )
    (carpeta / "direccion.json").write_text(canonico(documento) + "\n")
    reporte["metadata"]["kit_path"] = str(carpeta)
    reporte["metadata"]["estimated_requests"] = sum(
        v["estimation"]["requests"] for v in reporte["variants"]
    )
    guardar_reporte(destino, reporte)
    return reporte
