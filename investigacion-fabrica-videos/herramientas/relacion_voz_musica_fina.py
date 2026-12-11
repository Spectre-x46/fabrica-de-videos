#!/usr/bin/env python3
"""¿Hay ducking (la música baja cuando la voz suena) o la música va a nivel fijo con cambios por bloques?

Uso: venv/bin/python -I relacion_voz_musica_fina.py <nombre> <stem_voz.wav> <stem_atmosfera.wav> <fin_voz_s> <salida.json>

Tres pruebas independientes de la detección de pausas (que falla con locutores que casi no paran):
 A. Escala sílaba (50 ms): dentro de ventanas de 15 s, correlación entre envolvente de voz y de música usando solo la
    parte ARMÓNICA de la música (sin SFX). Un sidechain/ducking rápido da r claramente negativa en la mayoría de ventanas.
 B. Escala frase (1 s): lo mismo con envolventes de 1 s, para ducking lento (ataque/liberación de 0,5-1 s).
 C. Tras la última palabra: cuánto tarda la música en subir a su nivel de cola y cuánto sube. Una rampa de varios segundos =
    automatización/fade; un salto <0,5 s = corte a otro cue o sidechain liberándose.
 D. Nivel de música en los 20 tramos de voz más FUERTE vs. los 20 más SUAVE (ventanas de 2 s) dentro de la locución, para
    ver si la música "sigue" a la voz (correlación positiva: mezcla por bloques donde ambas suben) o la evita (negativa).
"""
import json, sys
import numpy as np

SR = 22050


def env_db(y, hop):
    m = len(y) // hop
    return 20 * np.log10(np.sqrt(np.mean(y[: m * hop].reshape(m, hop) ** 2, axis=1)) + 1e-12)


def main(nombre, voz, atmo, fin_voz, out):
    import librosa
    fin_voz = float(fin_voz)
    yv, _ = librosa.load(voz, sr=SR, mono=True); ya, _ = librosa.load(atmo, sr=SR, mono=True)
    n = min(len(yv), len(ya)); yv, ya = yv[:n], ya[:n]
    D = librosa.stft(ya, n_fft=2048, hop_length=512); H, P = librosa.decompose.hpss(D, margin=(1.0, 3.0))
    yh = librosa.istft(H, hop_length=512, length=n)
    R = {"nombre": nombre}
    for et, hop_s, win_s in (("A_50ms", 0.05, 15), ("B_1s", 1.0, 30)):
        hop = int(hop_s * SR)
        ev, eh = env_db(yv, hop), env_db(yh, hop)
        L = min(len(ev), len(eh)); ev, eh = ev[:L], eh[:L]
        nf = int(fin_voz / hop_s); w = int(win_s / hop_s)
        rs = []
        for a in range(0, nf - w, w // 2):
            v, h = ev[a: a + w], eh[a: a + w]
            # solo frames con voz (evita que las pausas dominen): voz a <25 dB del máximo de la ventana
            sel = v > v.max() - 25
            if sel.sum() > w * 0.5 and np.std(v[sel]) > 1 and np.std(h[sel]) > 0.5:
                rs.append(float(np.corrcoef(v[sel], h[sel])[0, 1]))
        rs = np.array(rs)
        R[et] = {"ventanas": int(len(rs)), "r_mediana": round(float(np.median(rs)), 3), "r_p25": round(float(np.percentile(rs, 25)), 3),
                 "r_p75": round(float(np.percentile(rs, 75)), 3), "pct_ventanas_r<-0.3": round(100 * float(np.mean(rs < -0.3)), 0),
                 "pct_ventanas_r>0.3": round(100 * float(np.mean(rs > 0.3)), 0)}
    # C. rampa tras la última palabra
    hop = int(0.1 * SR); eh = env_db(yh, hop); ev = env_db(yv, hop)
    i0 = int(fin_voz / 0.1)
    # última palabra real: último frame con voz a <25 dB del p95 de la voz
    umbral = np.percentile(ev[: i0], 95) - 25
    ult = int(np.where(ev[: min(i0 + 50, len(ev))] > umbral)[0].max())
    cola = eh[ult + 30:]  # desde 3 s después
    nivel_cola = float(np.median(cola[: 60])) if len(cola) > 10 else None
    nivel_antes = float(np.median(eh[max(0, ult - 100): ult - 5]))
    t_sube = None
    if nivel_cola is not None and nivel_cola - nivel_antes > 3:
        objetivo = nivel_cola - 3
        idx = np.where(eh[ult:] >= objetivo)[0]
        t_sube = round(float(idx[0] * 0.1), 1) if len(idx) else None
    R["C_tras_ultima_palabra"] = {"t_ultima_palabra_s": round(ult * 0.1, 1), "musica_antes_dBFS": round(nivel_antes, 1),
                                 "musica_cola_dBFS": round(nivel_cola, 1) if nivel_cola is not None else None,
                                 "subida_dB": round(nivel_cola - nivel_antes, 1) if nivel_cola is not None else None,
                                 "tiempo_hasta_nivel_cola_menos_3dB_s": t_sube}
    # D. música bajo voz fuerte vs. voz suave (ventanas 2 s)
    hop = int(2 * SR); ev2, eh2 = env_db(yv, hop), env_db(yh, hop)
    L = min(len(ev2), len(eh2), int(fin_voz / 2)); ev2, eh2 = ev2[:L], eh2[:L]
    sel = ev2 > np.percentile(ev2, 95) - 25
    ev2, eh2 = ev2[sel], eh2[sel]
    o = np.argsort(ev2); k = min(20, len(o) // 4)
    R["D_voz_fuerte_vs_suave_2s"] = {"n_ventanas_con_voz": int(len(ev2)),
                                     "voz_suave_dBFS": round(float(np.mean(ev2[o[:k]])), 1), "musica_bajo_voz_suave_dBFS": round(float(np.mean(eh2[o[:k]])), 1),
                                     "voz_fuerte_dBFS": round(float(np.mean(ev2[o[-k:]])), 1), "musica_bajo_voz_fuerte_dBFS": round(float(np.mean(eh2[o[-k:]])), 1),
                                     "r_voz_musica_2s": round(float(np.corrcoef(ev2, eh2)[0, 1]), 3)}
    R["lectura"] = ("A/B: r mediana < -0,3 en la mayoría de ventanas = ducking; |r| < 0,2 = la música no reacciona a la voz. "
                    "C: rampa de varios segundos = fade/automatización; salto rápido = cambio de cue. D: si la música es más alta bajo la voz fuerte, "
                    "la mezcla sube ambas por bloques (dramaturgia), no hay evitación.")
    json.dump(R, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(json.dumps(R, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main(*sys.argv[1:6])
