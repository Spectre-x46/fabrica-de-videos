#!/usr/bin/env python3
"""Dinamismo visual de un video (o un tramo): cuánto se mueve la imagen y cada cuánto pasa algo nuevo.

Uso: python3 -I dinamismo.py <video.mp4> <salida.json> [--desde S] [--dur S] [--fps 10]

Por cada par de fotogramas consecutivos (gris 320×180, a --fps):
  dif   = diferencia media absoluta (0-255)
  area  = fracción de píxeles que cambian > 6 niveles
Clasificación por fotograma (heurística, documentada para poder discutirla):
  corte    : dif > 25 y area > 0.6               (cambio de plano)
  global   : area > 0.45 y no corte              (cámara: paneo/zoom/fundido → casi toda la imagen cambia poco)
  local    : 0.004 < area <= 0.45                (algo se mueve o aparece en una zona: objeto, personaje, texto)
  quieto   : area <= 0.004                       (imagen detenida; el grano fino no alcanza el umbral de 6)
Eventos = arranques de movimiento local o global tras ≥ 0,3 s de calma relativa, o cortes (≈ "pasa algo nuevo").
Salida: porcentajes de tiempo por clase, eventos/min, cortes/min, tramo quieto más largo, mediana del área local.
"""
import argparse, json, subprocess
import numpy as np

W, H = 320, 180


def fotogramas(path, desde, dur, fps):
    cmd = ["ffmpeg", "-loglevel", "error", "-ss", str(desde), "-i", path]
    if dur: cmd += ["-t", str(dur)]
    cmd += ["-vf", f"fps={fps},scale={W}:{H},format=gray", "-f", "rawvideo", "-"]
    raw = subprocess.run(cmd, capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, H, W).astype(np.int16)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("video"); ap.add_argument("salida")
    ap.add_argument("--desde", type=float, default=0); ap.add_argument("--dur", type=float, default=0)
    ap.add_argument("--fps", type=float, default=10)
    a = ap.parse_args()
    f = fotogramas(a.video, a.desde, a.dur, a.fps)
    d = np.abs(np.diff(f, axis=0))
    dif = d.mean(axis=(1, 2)); area = (d > 6).mean(axis=(1, 2))
    clase = np.where((dif > 25) & (area > 0.6), "corte", np.where(area > 0.45, "global", np.where(area > 0.004, "local", "quieto")))
    n = len(clase); seg = n / a.fps
    pct = {c: round(100 * float((clase == c).mean()), 1) for c in ("corte", "global", "local", "quieto")}
    # eventos: inicio de un tramo activo tras ≥0,3 s de calma (o corte)
    activo = clase != "quieto"; calma = int(0.3 * a.fps); eventos = []; quietos = 0
    for i, c in enumerate(clase):
        if c == "corte" or (activo[i] and quietos >= calma):
            eventos.append(round(a.desde + (i + 1) / a.fps, 2))
        quietos = 0 if activo[i] else quietos + 1
    # tramo quieto más largo
    largo = mx = 0
    for c in clase:
        largo = largo + 1 if c == "quieto" else 0; mx = max(mx, largo)
    res = dict(video=a.video, desde=a.desde, segundos=round(seg, 1), fps=a.fps, pct_tiempo=pct,
               eventos_por_min=round(len(eventos) / seg * 60, 1), cortes_por_min=round(float((clase == "corte").sum()) / seg * 60, 2),
               quieto_mas_largo_s=round(mx / a.fps, 1), area_local_mediana=round(float(np.median(area[clase == "local"])) if (clase == "local").any() else 0, 3),
               dif_media=round(float(dif.mean()), 2), eventos=eventos,
               serie=dict(dif=[round(float(x), 2) for x in dif], area=[round(float(x), 3) for x in area]))
    json.dump(res, open(a.salida, "w"), ensure_ascii=False)
    print(json.dumps({k: v for k, v in res.items() if k not in ("serie", "eventos")}, ensure_ascii=False))


if __name__ == "__main__":
    main()
