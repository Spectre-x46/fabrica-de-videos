#!/usr/bin/env python3
"""Parecido entre una voz de referencia (la persona real) y otras (clones, otras voces), con escala propia.

Uso: <python con librosa> -I comparar_voces.py <referencia> <misma_persona_otro_tramo> <otra_persona> <candidato>...
Mide por archivo: f0 mediana, rango p10-p90 (semitonos), reparto de energía por bandas y la "huella de timbre"
(media y desviación de 20 MFCC, sin c0). El parecido de timbre es la similitud coseno de esas huellas con la referencia.
La escala se arma con dos anclas: la misma persona en otro tramo (techo) y otra persona (piso). Un candidato se
expresa como % del camino entre piso y techo. Es una aproximación acústica, NO una verificación de hablante;
el juicio final es de quien escucha.
"""
import json, sys
import numpy as np


def rasgos(path):
    import librosa
    y, sr = librosa.load(path, sr=22050, mono=True)
    y, _ = librosa.effects.trim(y, top_db=35)
    f0, v, _ = librosa.pyin(y, fmin=65, fmax=400, sr=sr, frame_length=1024)
    f = f0[v & ~np.isnan(f0)]
    mf = librosa.feature.mfcc(y=y, sr=sr, n_mfcc=21)[1:]
    habla = librosa.feature.rms(y=y)[0] > np.percentile(librosa.feature.rms(y=y)[0], 30)
    mf = mf[:, habla[: mf.shape[1]]]
    S = np.abs(librosa.stft(y, n_fft=2048)) ** 2; fr = librosa.fft_frequencies(sr=sr, n_fft=2048)
    tot = S[(fr >= 80) & (fr < 8000)].sum()
    bandas = {b: round(float(10 * np.log10(S[(fr >= lo) & (fr < hi)].sum() / tot)), 1)
              for b, (lo, hi) in {"80-300": (80, 300), "300-1k": (300, 1000), "1-3k": (1000, 3000), "3-8k": (3000, 8000)}.items()}
    return dict(f0_hz=round(float(np.median(f))), rango_st=round(float(12 * np.log2(np.percentile(f, 90) / np.percentile(f, 10))), 1),
                bandas_db=bandas, huella=np.concatenate([mf.mean(1), mf.std(1)]))


def coseno(a, b):
    return float(np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b)))


def main():
    ref, techo, piso, *cands = sys.argv[1:]
    R = rasgos(ref); T = rasgos(techo); P = rasgos(piso)
    s_t, s_p = coseno(R["huella"], T["huella"]), coseno(R["huella"], P["huella"])
    filas = []
    for nombre, X in [("referencia", R), ("techo: misma persona", T), ("piso: otra persona", P)] + [(c, rasgos(c)) for c in cands]:
        s = coseno(R["huella"], X["huella"])
        filas.append(dict(voz=nombre, f0_hz=X["f0_hz"], rango_st=X["rango_st"], bandas_db=X["bandas_db"],
                          similitud_timbre=round(s, 4), pct_piso_a_techo=round(100 * (s - s_p) / (s_t - s_p)) if s_t != s_p else None))
    print(json.dumps(filas, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
