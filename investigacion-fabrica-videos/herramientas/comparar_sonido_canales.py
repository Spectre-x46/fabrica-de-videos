#!/usr/bin/env python3
"""Compara el "sistema sonoro" de varios videos a partir de stems de Demucs (vocals.wav = voz, no_vocals.wav = cama + SFX).

Uso: comparar_sonido_canales.py <salida.json> <etiqueta>=<dir_stems> [...]
Métricas por video (ventanas de 0,1 s salvo indicación):
- voz_dBFS: nivel medio de la voz donde habla (ventanas > máx. local −22 dB y > piso).
- cama_bajo_voz_dBFS / cama_en_pausas_dBFS: nivel de no_vocals mientras hay voz / en pausas internas de 0,3-3 s (excluye intro y cierre sin voz).
- distancia_voz_cama_dB: voz − cama bajo voz (cuánto más baja va la cama).
- ducking_dB: cama en pausas − cama bajo voz (> 3 dB sugiere que la música baja cuando entra la voz).
- r_1s: correlación de envolventes voz–cama en ventanas de 1 s (negativa = ducking; ~0 = nivel fijo).
- cama_presente_pct: % del tiempo con cama a menos de 35 dB por debajo de la voz media (si no, hay "silencio" de cama).
- bandas de la cama: % de energía < 200 Hz, 200-700 Hz, 700-2000 Hz, 2-5 kHz, > 5 kHz (bajo voz).
- centroide_cama_Hz (mediana).
Limitación: la separación tiene fugas; la voz cantada (Destripando la Historia) queda en vocals.wav y cuenta como voz.
"""
import sys, json, numpy as np, soundfile as sf
from scipy.ndimage import maximum_filter1d
from scipy.signal import stft

def env_db(x, sr, w=0.1):
    W = int(sr * w); n = len(x) // W
    return 20 * np.log10(np.sqrt((x[: n * W].reshape(n, W) ** 2).mean(1)) + 1e-9)

def analiza(d):
    v, sr = sf.read(d + "/vocals.wav"); a, _ = sf.read(d + "/no_vocals.wav")
    v = v.mean(1) if v.ndim > 1 else v; a = a.mean(1) if a.ndim > 1 else a
    ev, ea = env_db(v, sr), env_db(a, sr); n = min(len(ev), len(ea)); ev, ea = ev[:n], ea[:n]
    piso = np.percentile(ev, 60) - 35; loc = maximum_filter1d(ev, size=81)  # misma regla que analizar_musica.py
    habla = (ev > loc - 22) & (ev > piso)
    # tramo de discurso: del primer al último bloque de habla de ≥ 1 s (excluye intro y cierre musicales)
    runs = []; i = 0
    while i < n:
        if habla[i]:
            j = i
            while j < n and habla[j]: j += 1
            if j - i >= 10: runs.append((i, j))
            i = j
        else: i += 1
    ini, fin = (runs[0][0], runs[-1][1]) if runs else (0, n)
    # pausas internas de 0,3-3 s
    pausa = np.zeros(n, bool); i = ini
    while i < fin:
        if not habla[i]:
            j = i
            while j < fin and not habla[j]: j += 1
            if 3 <= j - i <= 30: pausa[i:j] = True  # solo pausas internas del discurso (0,3-3 s)
            i = j
        else: i += 1
    voz = float(ev[habla].mean()); cama_v = float(ea[habla].mean()); cama_p = float(ea[pausa].mean()) if pausa.any() else None
    # correlación a 1 s
    k = 10; m = n // k; v1 = ev[: m * k].reshape(m, k).mean(1); a1 = ea[: m * k].reshape(m, k).mean(1); h1 = habla[: m * k].reshape(m, k).mean(1) > 0.5
    r1 = float(np.corrcoef(v1[h1], a1[h1])[0, 1]) if h1.sum() > 10 else None
    presente = float(100 * np.mean(ea > voz - 35))
    # bandas bajo voz
    f, t, Z = stft(a, sr, nperseg=4096, noverlap=2048); P = np.abs(Z) ** 2
    idx = np.clip((t / 0.1).astype(int), 0, n - 1); sel = habla[idx]
    Ps = P[:, sel].sum(1); tot = Ps.sum() + 1e-12
    bandas = {}
    for nom, lo, hi in (("<200", 0, 200), ("200-700", 200, 700), ("700-2k", 700, 2000), ("2k-5k", 2000, 5000), (">5k", 5000, 1e9)):
        bandas[nom] = round(float(100 * Ps[(f >= lo) & (f < hi)].sum() / tot), 1)
    cent = (f[:, None] * P[:, sel]).sum(0) / (P[:, sel].sum(0) + 1e-12)
    return {"duracion_s": round(n * 0.1, 1), "voz_dBFS": round(voz, 1), "cama_bajo_voz_dBFS": round(cama_v, 1),
            "cama_en_pausas_dBFS": round(cama_p, 1) if cama_p is not None else None,
            "distancia_voz_cama_dB": round(voz - cama_v, 1), "ducking_dB": round(cama_p - cama_v, 1) if cama_p is not None else None,
            "r_1s": round(r1, 2) if r1 is not None else None, "cama_presente_pct": round(presente, 1),
            "pct_tiempo_con_voz": round(float(100 * habla.mean()), 1), "discurso_s": [round(ini * 0.1, 1), round(fin * 0.1, 1)], "bandas_cama_pct": bandas,
            "centroide_cama_Hz": round(float(np.median(cent)))}

if __name__ == "__main__":
    out = {}
    for arg in sys.argv[2:]:
        et, d = arg.split("=", 1)
        try: out[et] = analiza(d); print(et, out[et])
        except Exception as e: print(et, "ERROR", e)
    json.dump(out, open(sys.argv[1], "w"), ensure_ascii=False, indent=1)
