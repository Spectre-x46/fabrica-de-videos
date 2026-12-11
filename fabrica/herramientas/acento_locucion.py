#!/usr/bin/env python3
"""Rasgos de acento por sonido: θ de España (c/z), j uvular áspera, s apical y s final aspirada, por párrafo.

Uso: <python con librosa> -I acento_locucion.py <audio> <palabras.json> [--segmentos voz.segmentos.json] [--json salida.json]
     [--referencias ref1.json ref2.json ...]   (resúmenes de otros audios, para comparar)

Cómo funciona (aproximado, para decidir qué escuchar):
1. Detecta los tramos fricativos dentro de cada palabra (energía 3,5-10,5 kHz por encima de la grave, ≥ 18 ms).
2. Asigna cada letra fricativa (s, z, c+e/i, j, g+e/i, x, f, ch) a un tramo: en orden si hay tantos tramos como letras;
   si no, al más cercano a su posición esperada (letras repartidas en la duración que da Whisper, que puede incluir silencio).
3. Mide por sonido:
   - fuerza: el pico de la banda alta respecto del pico total de la palabra (θ y f son débiles; s es fuerte);
   - centroide: el "color" (la s apical de España es más grave, cercana a «sh»; la s latina es más aguda);
   - j/g: la energía de 1,2-3,5 kHz respecto del pico de la palabra (la j uvular de España es áspera y fuerte).
4. Por párrafo (o por frase): c/z − s (θ), centroide de la s, fuerza de la j y s final antes de consonante.
"""
import argparse, json, re, unicodedata
import numpy as np

SR, NFFT, HOP = 22050, 512, 128


def norm(p):
    p = unicodedata.normalize("NFD", p.lower())
    return re.sub(r"[^a-z]", "", "".join(c for c in p if unicodedata.category(c) != "Mn"))


def fricativas(p):
    """[(clase, índice relativo 0-1)] de las letras fricativas de la palabra."""
    out, i, n = [], 0, len(p)
    while i < n:
        c, sig = p[i], p[i + 1] if i + 1 < n else ""
        pos = (i + 0.5) / n
        if c == "c" and sig == "h": out.append(("ch", pos)); i += 2; continue
        if c == "s": out.append(("s_final" if i == n - 1 else "s", pos))
        elif c == "z" or (c == "c" and sig in "ei" and sig): out.append(("cz", pos))
        elif c == "j" or (c == "g" and sig in "ei" and sig): out.append(("j", pos))
        elif c == "x": out.append(("x", pos))
        elif c == "f": out.append(("f", pos))
        i += 1
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("audio"); ap.add_argument("palabras")
    ap.add_argument("--segmentos"); ap.add_argument("--json"); ap.add_argument("--referencias", nargs="*", default=[])
    a = ap.parse_args()
    import librosa
    y, _ = librosa.load(a.audio, sr=SR, mono=True)
    S = np.abs(librosa.stft(y, n_fft=NFFT, hop_length=HOP)) ** 2
    fr = librosa.fft_frequencies(sr=SR, n_fft=NFFT)
    db = lambda m: 10 * np.log10(m + 1e-12)
    e_tot, e_hi = db(S.sum(0)), db(S[(fr >= 3500) & (fr <= 10500)].sum(0))
    e_lo, e_mid = db(S[(fr >= 80) & (fr < 900)].sum(0)), db(S[(fr >= 1200) & (fr < 3500)].sum(0))
    banda = (fr >= 1000) & (fr <= 10500)
    cen = (S[banda] * fr[banda, None]).sum(0) / (S[banda].sum(0) + 1e-12)
    n = len(e_tot); T = lambda t: int(np.clip(round(t * SR / HOP), 0, n - 1))
    ws = [w for w in json.load(open(a.palabras, encoding="utf-8")) if w["fin"] > w["ini"]]

    sonidos = []
    for k, w in enumerate(ws):
        p = norm(w["p"]); letras = fricativas(p)
        if not letras or len(p) < 2: continue
        a0, a1 = T(w["ini"] - 0.03), T(w["fin"] + 0.04) + 1
        if a1 - a0 < 6: continue
        pico = e_tot[a0:a1].max()
        fric = (e_hi[a0:a1] - e_lo[a0:a1]) > -2
        tramos, j = [], 0                                 # tramos fricativos de ≥ 18 ms
        while j < len(fric):
            if fric[j]:
                k2 = j
                while k2 < len(fric) and fric[k2]: k2 += 1
                if (k2 - j) * HOP / SR >= 0.018: tramos.append((a0 + j, a0 + k2))
                j = k2
            else: j += 1
        dur = a1 - a0
        sig = norm(ws[k + 1]["p"]) if k + 1 < len(ws) else ""
        en_orden = len(tramos) == len(letras)   # mismo número de tramos que de letras: se asignan en orden (más fiable
        for q, (clase, pos) in enumerate(letras):  # que la posición, porque Whisper a veces incluye silencio en la palabra)
            if clase == "s_final" and (not sig or sig[0] in "aeiouh"): continue   # solo s final antes de consonante o pausa
            esperado = a0 + pos * dur
            if en_orden:
                t0, t1 = tramos[q]; lejos = False
            elif tramos:
                t0, t1 = min(tramos, key=lambda r: abs((r[0] + r[1]) / 2 - esperado))
                lejos = abs((t0 + t1) / 2 - esperado) * HOP / SR > 0.09
            if not tramos or lejos:   # sin tramo fricativo cerca: sonido débil (θ, f, s aspirada) o perdido
                c = int(np.clip(esperado, a0, a1 - 1)); t0, t1 = max(a0, c - 3), min(a1, c + 4)
            m = t0 + int(np.argmax(e_hi[t0:t1]))
            sonidos.append(dict(t=round(m * HOP / SR, 2), palabra=p, clase=clase, fuerza=round(float(e_hi[m] - pico), 1),
                                centroide=round(float(np.median(cen[t0:t1]))), media=round(float(e_mid[t0:t1].max() - pico), 1)))

    def resumen(lista):
        med = lambda c, k: float(np.median([x[k] for x in lista if x["clase"] == c])) if any(x["clase"] == c for x in lista) else None
        s = med("s", "fuerza")
        r = dict(n_s=sum(x["clase"] == "s" for x in lista), n_cz=sum(x["clase"] == "cz" for x in lista),
                 n_j=sum(x["clase"] == "j" for x in lista),
                 s_fuerza=round(s, 1) if s is not None else None,
                 cz_menos_s=round(med("cz", "fuerza") - s, 1) if s is not None and med("cz", "fuerza") is not None else None,
                 s_centroide=round(med("s", "centroide")) if med("s", "centroide") else None,
                 j_fuerza_media=round(med("j", "media"), 1) if med("j", "media") is not None else None,
                 s_final_menos_s=round(med("s_final", "fuerza") - s, 1) if s is not None and med("s_final", "fuerza") is not None else None)
        return r

    total = resumen(sonidos)
    salida = dict(resumen=total)
    print("total", json.dumps(total, ensure_ascii=False))
    refs = [json.load(open(r, encoding="utf-8"))["resumen"] | {"_": r.split("/")[-1]} for r in a.referencias]
    for r in refs: print("ref  ", json.dumps(r, ensure_ascii=False))
    if a.segmentos:
        par = []
        for g in json.load(open(a.segmentos, encoding="utf-8")):
            l = [x for x in sonidos if g["ini"] - 0.05 <= x["t"] <= g["fin"] + 0.05]
            r = resumen(l) | dict(i=g["i"], ini=g["ini"], texto=g["texto"][:60],
                                  cz=[(x["palabra"], x["fuerza"]) for x in l if x["clase"] == "cz"],
                                  j=[(x["palabra"], x["media"]) for x in l if x["clase"] == "j"])
            par.append(r)
            print(json.dumps(r, ensure_ascii=False))
        salida["parrafos"] = par
    salida["sonidos"] = sonidos
    if a.json: json.dump(salida, open(a.json, "w", encoding="utf-8"), ensure_ascii=False, indent=0)


if __name__ == "__main__":
    main()
