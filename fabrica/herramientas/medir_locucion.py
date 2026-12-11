#!/usr/bin/env python3
"""Mide una locución con los mismos criterios con que se midió a CuriosaMente (Etapa 2, informe-medicion-audio.md §8).

Uso: <python con librosa> -I medir_locucion.py <voz.wav> <palabras.json> [--aparte INI FIN] [--etiqueta X]
     (palabras.json: lista de {p, ini, fin}, como la que escribe escena/alinear.py o escena/tiempos.py)
Salida (JSON en una línea): palabras/min, pausas (micro ≥0,3 s, entre oraciones ≥0,5 s, estructurales ≥1,0 s),
f0 mediana y rango p10-p90 en semitonos, y diferencia de nivel del aparte frente al resto (si se indica).
Referencia CuriosaMente (Planetas): 175 ppm · pausas 0,5-0,9 s y 1,2-2 s estructurales · rango 12,5 st ·
aparte 3,6 dB más bajo y cayendo ~12 st · remates subiendo 8-15 st.
"""
import argparse, json
import numpy as np


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("voz"); ap.add_argument("palabras")
    ap.add_argument("--aparte", nargs=2, type=float); ap.add_argument("--etiqueta", default="")
    a = ap.parse_args()
    import librosa
    y, sr = librosa.load(a.voz, sr=22050, mono=True)
    w = json.load(open(a.palabras, encoding="utf-8"))
    dur = w[-1]["fin"] - w[0]["ini"]
    huecos = [w[i + 1]["ini"] - w[i]["fin"] for i in range(len(w) - 1)]
    f0, voiced, _ = librosa.pyin(y, fmin=65, fmax=400, sr=sr, frame_length=1024)
    f = f0[voiced & ~np.isnan(f0)]
    st = 12 * np.log2(np.percentile(f, 90) / np.percentile(f, 10)) if len(f) else 0
    res = dict(etiqueta=a.etiqueta, duracion_s=round(len(y) / sr, 1), ppm=round(len(w) / dur * 60),
               pausas_micro=sum(1 for h in huecos if h >= 0.3), pausas_oracion=sum(1 for h in huecos if h >= 0.5),
               pausas_estructurales=sum(1 for h in huecos if h >= 1.0), pausa_max_s=round(max(huecos), 2),
               f0_mediana_hz=round(float(np.median(f))) if len(f) else 0, rango_st=round(float(st), 1))
    if a.aparte:
        rms = librosa.feature.rms(y=y, frame_length=2048, hop_length=512)[0]
        t = librosa.frames_to_time(np.arange(len(rms)), sr=sr, hop_length=512)
        habla = rms > np.percentile(rms, 40)
        dentro = (t >= a.aparte[0]) & (t < a.aparte[1]) & habla
        fuera = ~((t >= a.aparte[0]) & (t < a.aparte[1])) & habla
        db = lambda m: 20 * np.log10(np.mean(rms[m]) + 1e-9)
        res["aparte_db_vs_resto"] = round(float(db(dentro) - db(fuera)), 1)
    print(json.dumps(res, ensure_ascii=False))


if __name__ == "__main__":
    main()
