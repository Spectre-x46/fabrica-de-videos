"""Sondeo y ensamblado verificables; nunca truncar para ocultar un desajuste."""

from fractions import Fraction
import hashlib
import importlib.util
import json
import math
import os
from pathlib import Path
import re
import subprocess
import tempfile
import uuid


class ErrorMedia(ValueError):
    def __init__(self, codigo, salida=3):
        super().__init__(codigo)
        self.codigo, self.salida = codigo, salida


def ejecutar(argumentos):
    return subprocess.run(argumentos, capture_output=True, text=True, check=True, timeout=600)


def sondear(ruta):
    return json.loads(
        ejecutar(
            ["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", str(ruta)]
        ).stdout
    )


def duracion(datos, flujo=None):
    valor = (flujo or {}).get("duration", datos.get("format", {}).get("duration"))
    try:
        valor = float(valor)
    except (ValueError, TypeError):
        raise ErrorMedia("duracion_desconocida") from None
    if not math.isfinite(valor) or valor <= 0:
        raise ErrorMedia("duracion_invalida")
    return valor


def flujo_unico(datos, tipo):
    flujos = [s for s in datos["streams"] if s["codec_type"] == tipo]
    if len(flujos) != 1:
        raise ErrorMedia("flujo_" + tipo + "_invalido")
    return flujos[0]


def perfil_video(flujo):
    claves = (
        "codec_name",
        "profile",
        "width",
        "height",
        "pix_fmt",
        "sample_aspect_ratio",
        "field_order",
        "time_base",
        "color_primaries",
        "color_transfer",
        "color_space",
        "color_range",
    )
    return {k: flujo.get(k, "unknown") for k in claves}


def comprobar_fps(flujo, fps):
    try:
        nominal = Fraction(flujo["r_frame_rate"])
        promedio = Fraction(flujo["avg_frame_rate"])
    except (KeyError, ValueError, ZeroDivisionError):
        raise ErrorMedia("fps_desconocido") from None
    if nominal != fps or promedio != fps:
        raise ErrorMedia("fps_incompatible")


def validar_entradas(produccion, mezcla, fps=30, perfil=None):
    fps = Fraction(str(fps))
    if fps <= 0:
        raise ErrorMedia("fps_invalido", 2)
    tiempos = json.loads((Path(produccion) / "tiempos.json").read_text())
    escenas = tiempos.get("escenas")
    if not isinstance(escenas, dict) or not escenas or tiempos.get("interpoladas"):
        raise ErrorMedia("escenas_invalidas_o_estimadas", 2)
    partes, total, fin_anterior, base = [], 0.0, 0.0, None
    for nombre, intervalo in escenas.items():
        if (
            not re.fullmatch(r"[A-Za-z0-9_-]+", nombre)
            or not isinstance(intervalo, list)
            or len(intervalo) != 2
            or not all(
                isinstance(t, (float, int)) and not isinstance(t, bool) and math.isfinite(t)
                for t in intervalo
            )
        ):
            raise ErrorMedia("intervalo_invalido", 2)
        ini, fin = intervalo
        if ini < 0 or fin <= ini or abs(ini - fin_anterior) > 1 / float(fps):
            raise ErrorMedia("intervalos_discontinuos", 2)
        ruta = Path(produccion) / "render" / (nombre + ".mp4")
        datos = sondear(ruta)
        video = flujo_unico(datos, "video")
        comprobar_fps(video, fps)
        actual = perfil_video(video)
        if actual["codec_name"] != "h264" or actual["pix_fmt"] != "yuv420p":
            raise ErrorMedia("codec_o_pixeles_incompatibles")
        if base is not None and actual != base:
            raise ErrorMedia("perfil_escena_incompatible")
        if perfil and any(actual.get(k) != v for k, v in perfil.items()):
            raise ErrorMedia("perfil_esperado_no_cumplido")
        base = actual
        segundos = duracion(datos, video)
        esperada = (round(fin * fps) - round(ini * fps)) / float(fps)
        if abs(segundos - esperada) > 2 / float(fps) + 1e-5:
            raise ErrorMedia("duracion_escena_incompatible")
        partes.append(ruta.resolve())
        total += segundos
        fin_anterior = fin
    audio = sondear(mezcla)
    flujo_audio = flujo_unico(audio, "audio")
    if abs(total - duracion(audio, flujo_audio)) > 2 / float(fps) + 1e-5:
        raise ErrorMedia("duracion_mezcla_incompatible")
    return partes, total, base


def validar_master(ruta, total, fps, perfil, liviano=False):
    datos = sondear(ruta)
    video, audio = flujo_unico(datos, "video"), flujo_unico(datos, "audio")
    comprobar_fps(video, Fraction(str(fps)))
    if video["codec_name"] != "h264" or video.get("pix_fmt") != "yuv420p":
        raise ErrorMedia("video_final_invalido")
    if audio["codec_name"] != "aac" or int(audio["sample_rate"]) != 48000 or audio["channels"] != 2:
        raise ErrorMedia("audio_final_invalido")
    for flujo in (video, audio):
        if abs(duracion(datos, flujo) - total) > 2 / float(fps) + 0.001:
            raise ErrorMedia("duracion_final_incompatible")
    if not liviano and any(
        video.get(k, "unknown") != v for k, v in perfil.items() if k != "time_base"
    ):
        raise ErrorMedia("perfil_final_incompatible")
    return datos


def medir_final(archivo, entrega=False):
    spec = importlib.util.spec_from_file_location(
        "_niveles_audio", Path(__file__).with_name("mezcla.py")
    )
    modulo = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modulo)
    try:
        resultado = modulo.medir(archivo, exigir=entrega)
    except modulo.ErrorMezcla as error:
        raise ErrorMedia(error.codigo, error.salida) from None
    if entrega and resultado["state"] == "no_medible":
        raise ErrorMedia("audio_entrega_no_medible")
    return resultado


def publicar(salidas):
    respaldos, publicados = {}, []
    try:
        for destino, temporal in salidas.items():
            if destino.exists():
                respaldo = destino.with_name(
                    destino.stem + ".anterior-" + uuid.uuid4().hex + destino.suffix
                )
                os.replace(destino, respaldo)
                respaldos[destino] = respaldo
            os.replace(temporal, destino)
            publicados.append(destino)
    except OSError:
        for destino in reversed(publicados):
            os.replace(
                destino,
                destino.with_name(destino.stem + ".fallido-" + uuid.uuid4().hex + destino.suffix),
            )
        for destino, respaldo in respaldos.items():
            os.replace(respaldo, destino)
        raise


def ensamblar(
    produccion, mezcla, salida, liviano=None, fps=30, perfil=None, subtitulos=None, entrega=False
):
    partes, total, base = validar_entradas(produccion, mezcla, fps, perfil)
    protegidos = {*partes, Path(mezcla).resolve(), (Path(produccion) / "tiempos.json").resolve()}
    destinos = [Path(salida).resolve()]
    if liviano:
        destinos.append(Path(liviano).resolve())
    if len(set(destinos)) != len(destinos) or any(
        d in protegidos or d.suffix != ".mp4" for d in destinos
    ):
        raise ErrorMedia("salida_protegida", 2)
    estado_subtitulos = "sin_subtitulos"
    evidencia_subtitulos = None
    if subtitulos:
        ruta = Path(subtitulos)
        texto = ruta.read_text(encoding="utf-8-sig")
        marcas = re.findall(r"(\d{2}):(\d{2}):(\d{2}),(\d{3})", texto)
        instantes = [
            3600 * int(h) + 60 * int(m) + int(s) + int(ms) / 1000 for h, m, s, ms in marcas
        ]
        if not marcas or any(t > total + 2 / float(fps) for t in instantes):
            raise ErrorMedia("subtitulos_fuera_de_rango")
        evidencia_subtitulos = dict(
            path=str(ruta), sha256=hashlib.sha256(ruta.read_bytes()).hexdigest()
        )
        estado_subtitulos = "requiere_revision_humana"
    if entrega and not subtitulos:
        raise ErrorMedia("subtitulos_requeridos_para_entrega")
    temporales = {}
    try:
        for destino in destinos:
            destino.parent.mkdir(parents=True, exist_ok=True)
            descriptor, nombre = tempfile.mkstemp(
                dir=destino.parent, prefix="." + destino.stem + "-", suffix=".mp4"
            )
            os.close(descriptor)
            temporales[destino] = Path(nombre)
        with tempfile.TemporaryDirectory(prefix="concat-episodio-") as directorio:
            lista = Path(directorio) / "escenas.txt"
            lista.write_text(
                "".join("file '" + str(p).replace("'", "'\\''") + "'\n" for p in partes)
            )
            master = temporales[destinos[0]]
            ejecutar(
                [
                    "ffmpeg",
                    "-v",
                    "error",
                    "-y",
                    "-f",
                    "concat",
                    "-safe",
                    "0",
                    "-i",
                    str(lista),
                    "-i",
                    str(mezcla),
                    "-map",
                    "0:v:0",
                    "-map",
                    "1:a:0",
                    "-c:v",
                    "copy",
                    "-c:a",
                    "aac",
                    "-b:a",
                    "320k",
                    "-ar",
                    "48000",
                    "-ac",
                    "2",
                    "-movflags",
                    "+faststart",
                    str(master),
                ]
            )
            datos = validar_master(master, total, fps, base)
            niveles = medir_final(master, entrega)
            if liviano:
                reducido = temporales[destinos[1]]
                ejecutar(
                    [
                        "ffmpeg",
                        "-v",
                        "error",
                        "-y",
                        "-i",
                        str(master),
                        "-vf",
                        "scale=1280:-2",
                        "-c:v",
                        "libx264",
                        "-pix_fmt",
                        "yuv420p",
                        "-crf",
                        "26",
                        "-preset",
                        "medium",
                        "-c:a",
                        "aac",
                        "-b:a",
                        "160k",
                        "-ar",
                        "48000",
                        "-ac",
                        "2",
                        "-movflags",
                        "+faststart",
                        str(reducido),
                    ]
                )
                validar_master(reducido, total, fps, base, liviano=True)
                medir_final(reducido, entrega)
            publicar(temporales)
        return dict(
            ok=True,
            duration=total,
            fps=float(fps),
            video=perfil_video(flujo_unico(datos, "video")),
            audio_levels=niveles,
            subtitle_state=estado_subtitulos,
            subtitles=evidencia_subtitulos,
            review_state="pendiente",
            delivery_ready=False,
        )
    finally:
        for temporal in temporales.values():
            temporal.unlink(missing_ok=True)
