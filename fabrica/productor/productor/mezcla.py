"""Medición técnica de audio decodificado; ninguna medida certifica emoción."""

import hashlib
import math
from pathlib import Path
import re
import subprocess


class ErrorMezcla(ValueError):
    def __init__(self, codigo, salida=3):
        super().__init__(codigo)
        self.codigo, self.salida = codigo, salida


def ejecutar(argumentos):
    try:
        return subprocess.run(argumentos, capture_output=True, text=True, timeout=120, check=True)
    except (OSError, subprocess.SubprocessError):
        raise ErrorMezcla("audio_no_decodificable") from None


def medir(archivo, objetivo=-14.0, tolerancia=1.0, pico_max=-1.0, exigir=False):
    if any(not math.isfinite(x) for x in (objetivo, tolerancia, pico_max)) or tolerancia < 0:
        raise ErrorMezcla("limites_audio_invalidos", 2)
    resultado = ejecutar(
        [
            "ffmpeg",
            "-hide_banner",
            "-nostats",
            "-i",
            str(archivo),
            "-map",
            "0:a:0",
            "-af",
            "ebur128=peak=true",
            "-f",
            "null",
            "-",
        ]
    )
    integradas = re.findall(r"I:\s+(-?[\d.]+|-inf) LUFS", resultado.stderr)
    picos = re.findall(r"Peak:\s+(-?[\d.]+|-inf) dBFS", resultado.stderr)
    if not integradas or not picos:
        raise ErrorMezcla("medicion_audio_ausente")
    integrada, pico = float(integradas[-1]), float(picos[-1])
    medible = math.isfinite(integrada) and math.isfinite(pico) and integrada > -69.9
    cumple = medible and abs(integrada - objetivo) <= tolerancia and pico <= pico_max
    estado = "cumple" if cumple else "fuera_de_limites" if medible else "no_medible"
    if exigir and medible and not cumple:
        raise ErrorMezcla("niveles_audio_fuera_de_limites")
    with Path(archivo).open("rb") as entrada:
        digest = hashlib.file_digest(entrada, "sha256").hexdigest()
    return dict(
        state=estado,
        integrated_lufs=integrada if medible else None,
        true_peak_dbtp=pico if math.isfinite(pico) else None,
        target_lufs=objetivo,
        tolerance_lu=tolerancia,
        max_true_peak_dbtp=pico_max,
        sha256=digest,
        measurement="ffmpeg_ebur128_decodificado",
        review_state="pendiente",
    )


def preparar(crudo, wav, aac, normalizar=True, objetivo=-14.0, tolerancia=1.0, pico_max=-1.0):
    inicial = medir(crudo, objetivo, tolerancia, pico_max)
    filtros = []
    if normalizar and inicial["state"] != "no_medible":
        ganancia = objetivo - inicial["integrated_lufs"]
        limite = 10 ** ((pico_max - 1.0) / 20)
        filtros = ["-af", f"volume={ganancia:.4f}dB,alimiter=limit={limite:.6f}:level=false"]
    ejecutar(
        ["ffmpeg", "-v", "error", "-y", "-i", str(crudo), *filtros, "-c:a", "pcm_s24le", str(wav)]
    )
    ejecutar(
        [
            "ffmpeg",
            "-v",
            "error",
            "-y",
            "-i",
            str(wav),
            "-c:a",
            "aac",
            "-b:a",
            "320k",
            "-ar",
            "48000",
            "-ac",
            "2",
            str(aac),
        ]
    )
    resultado = medir(aac, objetivo, tolerancia, pico_max, exigir=normalizar)
    resultado["scope"] = "aac_prueba_de_codificacion_no_master"
    resultado["normalization"] = (
        "omitida_silencio"
        if inicial["state"] == "no_medible"
        else "aplicada"
        if normalizar
        else "omitida"
    )
    return resultado
