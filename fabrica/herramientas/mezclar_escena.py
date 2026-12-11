#!/usr/bin/env python3
"""Mezcla una escena (o el episodio entero) desde produccion/sonido.json: voz real + cama por bloques + SFX en anclas.

Uso: python3 -I mezclar_escena.py <produccion/> <S01|todo> <salida.wav> [--sin-normalizar] [--sonido sonido-V1.json] [--sin-musica]
  --sonido: otro archivo de sonido dentro de produccion/ (verticales: uno por pieza, cada una con su voz).
  --sin-musica: solo voz y efectos (Reels/TikTok, donde la música se elige en la plataforma).
sonido.json:
{
 "voz": "../audio/voz-B-v21.wav",
 "cues": [{"id": "C1", "archivo": "musica/c1.mp3", "desde_s": 0, "base_db": -21,
           "puntos": [["s01_inicio", -40], ["s01_inicio+1.5", -21], ["s01_sabemos", -30], ["s01_sabemos+1.2", -21], ["s02_verdad", -40]],
           "filtro": "lowpass=f=4000"}],
 "sfx": [{"ancla": "s01_diosas", "desfase": 0.05, "archivo": "sfx/sello.wav", "db": -14, "filtro": "lowpass=f=1800"}]
}
- Tiempos: un id de ancla de tiempos.json, opcionalmente con "+s" o "-s"; o un número (segundos absolutos).
- La cama sigue sus "puntos" (dB, interpolación lineal) y se repite en bucle con fundido si es más corta. Sin ducking: el nivel
  lo deciden los puntos por bloque, como en CuriosaMente. El "filtro" (ffmpeg) puede limpiar agudos de 2-5 kHz.
- Salida: <salida>.wav normalizada a −14 LUFS con pico ≤ −1 dBTP, y <salida>.stems/{voz,acompanamiento}.wav para el kit de
  revisión (mismo rango, sin normalizar).
"""
import argparse
import importlib.util
import json
import math
from pathlib import Path
import re
import subprocess
import sys
import tempfile

import numpy as np

SR = 48000


def cargar(nombre):
    archivo = Path(__file__).resolve().parents[1] / "productor/productor" / (nombre + ".py")
    spec = importlib.util.spec_from_file_location("productor_" + nombre, archivo)
    modulo = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modulo)
    return modulo


MEZCLA, MEDIA = cargar("mezcla"), cargar("media")


def leer(ruta, filtro=None, desde=0.0, dur=None):
    cmd = ["ffmpeg", "-v", "error", "-ss", str(desde), "-i", str(ruta)]
    if dur is not None:
        cmd += ["-t", str(dur)]
    if filtro:
        cmd += ["-af", filtro]
    cmd += ["-ac", "2", "-ar", str(SR), "-f", "f32le", "-"]
    try:
        datos = subprocess.run(cmd, capture_output=True, check=True, timeout=120).stdout
        x = np.frombuffer(datos, np.float32).reshape(-1, 2).copy()
    except (OSError, ValueError, subprocess.SubprocessError):
        raise MEZCLA.ErrorMezcla("audio_no_decodificable") from None
    if not len(x) or not np.isfinite(x).all():
        raise MEZCLA.ErrorMezcla("audio_vacio_o_invalido")
    return x


def repetir(m, largo):
    if not len(m):
        raise MEZCLA.ErrorMezcla("audio_vacio_o_invalido")
    # Conservar siempre al menos media toma de progreso en cada vuelta.
    fx = min(2 * SR, len(m) // 2)
    resultado = np.empty((max(largo, len(m)), 2), np.float32)
    resultado[:len(m)] = m
    fin = len(m)
    while fin < largo:
        copiar = min(len(m) - fx, largo - fin)
        if fx:
            rampa = np.linspace(0, 1, fx, dtype=np.float32)[:, None]
            resultado[fin-fx:fin] = resultado[fin-fx:fin] * (1-rampa) + m[:fx] * rampa
        resultado[fin:fin+copiar] = m[fx:fx+copiar]
        fin += copiar
    return resultado


def escribir(ruta, audio, codec="pcm_s24le"):
    with tempfile.NamedTemporaryFile(suffix=".f32") as h:
        h.write(np.ascontiguousarray(audio, np.float32).tobytes())
        h.flush()
        MEZCLA.ejecutar(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR),
                         "-ac", "2", "-i", h.name, "-c:a", codec, str(ruta)])


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("produccion")
    ap.add_argument("escena")
    ap.add_argument("salida")
    ap.add_argument("--sin-normalizar", action="store_true")
    ap.add_argument("--sonido", default="sonido.json")
    ap.add_argument("--sin-musica", action="store_true")
    ap.add_argument("--objetivo-lufs", type=float, default=-14)
    ap.add_argument("--tolerancia-lu", type=float, default=1)
    ap.add_argument("--pico-max", type=float, default=-1)
    a = ap.parse_args(argv)
    P = Path(a.produccion).resolve()
    def ruta(r):
        p = (P / r).resolve()
        if not p.is_relative_to(P.parent) or any(x.startswith(".env") for x in p.parts):
            raise MEZCLA.ErrorMezcla("ruta_audio_invalida", 2)
        return p
    T = json.loads((P / "tiempos.json").read_text())
    S = json.loads(ruta(a.sonido).read_text())
    if a.escena == "todo":
        ini, fin = 0.0, max(v[1] for v in T["escenas"].values())
    else:
        ini, fin = T["escenas"][a.escena]
    if any(type(v) not in (float, int) or not math.isfinite(v) for v in (ini, fin)) or ini < 0 or fin <= ini:
        raise MEZCLA.ErrorMezcla("intervalo_invalido", 2)
    ini, fin = (round(v * 30) / 30 for v in (ini, fin))
    n = round((fin - ini) * SR)
    if n <= 0:
        raise MEZCLA.ErrorMezcla("intervalo_vacio", 2)

    def t_de(x):
        if type(x) in (int, float) and math.isfinite(x):
            return float(x)
        m = re.fullmatch(r"([\w]+)([+-][\d.]+)?", x) if isinstance(x, str) else None
        if not m or m.group(1) not in T["anclas"]:
            raise MEZCLA.ErrorMezcla("ancla_desconocida", 2)
        valor = T["anclas"][m.group(1)] + (float(m.group(2)) if m.group(2) else 0)
        if not math.isfinite(valor):
            raise MEZCLA.ErrorMezcla("ancla_invalida", 2)
        return valor

    protegidos = {ruta(S["voz"]), P / "tiempos.json", ruta(a.sonido)}
    protegidos.update(ruta(c["archivo"]) for c in S.get("cues", []) + S.get("sfx", []))
    salida = Path(a.salida).resolve()
    base = salida.with_suffix("")
    destinos = [salida, Path(str(base) + ".stems"), Path(str(base) + ".control.m4a"), Path(str(base) + ".niveles.json")]
    if salida.suffix != ".wav" or any(d in protegidos for d in destinos) or len(set(destinos)) != 4 or any(p.is_relative_to(destinos[1]) for p in protegidos):
        raise MEZCLA.ErrorMezcla("salida_protegida", 2)
    voz = leer(ruta(S["voz"]), desde=ini, dur=fin-ini)
    if abs(len(voz)-n) > SR / 30 * 2:
        raise MEZCLA.ErrorMezcla("duracion_voz_incompatible")
    voz = np.pad(voz[:n], ((0, max(0, n-len(voz))), (0, 0)))
    acomp = np.zeros((n, 2), np.float32)
    tt = ini + np.arange(n) / SR
    for c in ([] if a.sin_musica else S.get("cues", [])):
        pts = sorted((t_de(t), float(db)) for t, db in c["puntos"])
        if not pts or not all(math.isfinite(db) for _, db in pts):
            raise MEZCLA.ErrorMezcla("puntos_musica_invalidos", 2)
        if pts[-1][0] < ini or pts[0][0] > fin:
            continue
        db = np.interp(tt, [p[0] for p in pts], [p[1] for p in pts], left=-120, right=-120)
        m = leer(ruta(c["archivo"]), c.get("filtro"), c.get("desde_s", 0))
        t0 = pts[0][0]
        largo = int((fin-min(ini, t0))*SR) + SR
        if len(m) < largo:
            m = repetir(m, largo)
        off = round((ini-t0)*SR)
        if off >= 0:
            seg = m[off:off+n]
        else:
            seg = np.concatenate([np.zeros((-off, 2), np.float32), m[:max(0, n+off)]])
        seg = np.pad(seg, ((0, max(0, n-len(seg))), (0, 0)))[:n]
        acomp += seg * (10 ** (db/20)).astype(np.float32)[:, None]
    for s in S.get("sfx", []):
        t = t_de(s["ancla"]) + s.get("desfase", 0)
        if not (ini-2 <= t < fin):
            continue
        x = leer(ruta(s["archivo"]), s.get("filtro")) * (10 ** (s.get("db", -12)/20))
        k = round((t-ini)*SR)
        if k < 0:
            x, k = x[-k:], 0
        x = x[:n-k]
        acomp[k:k+len(x)] += x
    if not np.isfinite(voz + acomp).all():
        raise MEZCLA.ErrorMezcla("mezcla_no_finita", 2)
    salida.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=salida.parent, prefix=".mezcla-") as temp:
        temp = Path(temp)
        stems = temp / "stems"
        stems.mkdir()
        escribir(stems / "voz.wav", voz, "pcm_s16le")
        escribir(stems / "acompanamiento.wav", acomp, "pcm_s16le")
        crudo, wav, aac = temp / "cruda.wav", temp / "mezcla.wav", temp / "control.m4a"
        escribir(crudo, voz + acomp)
        informe = MEZCLA.preparar(crudo, wav, aac, not a.sin_normalizar, a.objetivo_lufs, a.tolerancia_lu, a.pico_max)
        informe.update(duration=n/SR, wav_sha256=__import__("hashlib").sha256(wav.read_bytes()).hexdigest())
        ficha = temp / "niveles.json"
        ficha.write_text(json.dumps(informe, ensure_ascii=False, allow_nan=False) + "\n")
        MEDIA.publicar(dict(zip(destinos, [wav, stems, aac, ficha])))
    print(json.dumps(dict(ok=True, output=str(salida), **informe), ensure_ascii=False, allow_nan=False))
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (MEZCLA.ErrorMezcla, MEDIA.ErrorMedia) as error:
        print(json.dumps(dict(ok=False, code=error.codigo, stage="mezcla")), file=sys.stderr)
        raise SystemExit(error.salida)
    except (OSError, subprocess.SubprocessError):
        print(json.dumps(dict(ok=False, code="fallo_tecnico_mezcla", stage="mezcla")), file=sys.stderr)
        raise SystemExit(3)
    except (ValueError, TypeError, KeyError, IndexError):
        print(json.dumps(dict(ok=False, code="entrada_mezcla_invalida", stage="mezcla")), file=sys.stderr)
        raise SystemExit(2)
