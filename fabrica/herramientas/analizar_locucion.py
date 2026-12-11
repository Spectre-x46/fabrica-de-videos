#!/usr/bin/env python3
"""Analiza la INTERPRETACIÓN de una locución frase a frase: continuidad del narrador, saltos bruscos, susurros, pausas,
respiraciones y marcas de acento (c/z como θ de España; s final aspirada de Chile). Complementa medir_locucion.py.

Uso: <python con librosa> -I analizar_locucion.py <audio> <palabras.json> [--etiqueta X] [--json salida.json] [--frases]
                                                  [--segmentos voz.segmentos.json]   (frases = líneas generadas)
  palabras.json: lista de {p, ini, fin} (palabras_whisper.py o cronometrar_locucion.py --transcribir).
Frases: se cortan en puntuación final (. ? ! …) o en silencios ≥ 0,45 s entre palabras.

Qué mide (todo son indicios para orientar la escucha, no veredictos):
- continuidad: salto de tono mediano (semitonos), de nivel (dB) y de velocidad (sílabas/s) entre frases seguidas.
  Un narrador "envolvente" cambia de intención sin saltos grandes de una frase a la siguiente.
- susurro: frase con energía de habla pero poca voz sonora (proporción de tramas con f0 < 0,4).
- respiración: pausa con sonido no vocal claramente sobre el piso de ruido (las pausas de silencio digital no respiran).
- acento: «sibilancia» = pico de energía 4-10,5 kHz de la palabra respecto de su pico total. En palabras con c(e,i)/z
  frente a palabras con s: si la c/z suena mucho más débil que la s, se está diciendo θ (distinción de España).
  La s final antes de consonante: débil = aspirada (rasgo chileno); fuerte = s plena (México, España, lectura cuidada).
"""
import argparse, json, re, unicodedata
import numpy as np

SR, HOP, NFFT = 22050, 256, 1024


def norm(p):
    p = unicodedata.normalize("NFD", p.lower())
    return re.sub(r"[^a-zñ]", "", "".join(c for c in p if unicodedata.category(c) != "Mn" or c == "̃")).replace("ñ", "ñ")


def silabas(w):
    return max(1, len(re.findall(r"[aeiouáéíóúü]+", norm(w))))


def frases(ws):
    out, cur = [], []
    for i, w in enumerate(ws):
        cur.append(w)
        hueco = ws[i + 1]["ini"] - w["fin"] if i + 1 < len(ws) else 9
        if re.search(r"[.?!…]$", w["p"]) or hueco >= 0.45:
            out.append(cur); cur = []
    if cur: out.append(cur)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("audio"); ap.add_argument("palabras")
    ap.add_argument("--etiqueta", default=""); ap.add_argument("--json"); ap.add_argument("--frases", action="store_true")
    ap.add_argument("--segmentos", help="segmentos.json de voz_dirigida.py: usa sus límites como frases")
    a = ap.parse_args()
    import librosa
    y, _ = librosa.load(a.audio, sr=SR, mono=True)
    ws = [w for w in json.load(open(a.palabras, encoding="utf-8")) if w["fin"] > w["ini"]]
    f0, voiced, _ = librosa.pyin(y, fmin=65, fmax=400, sr=SR, frame_length=NFFT, hop_length=HOP)
    st = 12 * np.log2(np.where(voiced, f0, np.nan) / 100.0)
    S = np.abs(librosa.stft(y, n_fft=NFFT, hop_length=HOP)) ** 2
    fr = librosa.fft_frequencies(sr=SR, n_fft=NFFT)
    e_tot = 10 * np.log10(S.sum(0) + 1e-12)
    e_hi = 10 * np.log10(S[(fr >= 4000) & (fr <= 10500)].sum(0) + 1e-12)
    n = min(len(st), len(e_tot))
    T = lambda t: int(np.clip(round(t * SR / HOP), 0, n - 1))
    piso = np.percentile(e_tot[:n][e_tot[:n] > -90], 5)   # sin el silencio digital que se inserta entre frases

    F = []
    if a.segmentos:
        segs = json.load(open(a.segmentos, encoding="utf-8"))
        grupos = [[w for w in ws if s["ini"] - 0.1 <= (w["ini"] + w["fin"]) / 2 <= s["fin"] + 0.1] for s in segs]
        grupos = [g for g in grupos if g]
    else:
        grupos = frases(ws)
    for g in grupos:
        a0, a1 = T(g[0]["ini"]), T(g[-1]["fin"]) + 1
        tot = e_tot[a0:a1]; habla = tot > max(np.percentile(tot, 30), piso + 15)
        v = st[a0:a1]; vv = v[~np.isnan(v)]
        dur = g[-1]["fin"] - g[0]["ini"]
        cola = v[int(len(v) * 0.75):]; cola = cola[~np.isnan(cola)]
        F.append(dict(ini=round(g[0]["ini"], 2), fin=round(g[-1]["fin"], 2), texto=" ".join(w["p"] for w in g),
                      sil_s=round(sum(silabas(w["p"]) for w in g) / max(dur, 0.2), 2),
                      tono_st=round(float(np.median(vv)), 2) if len(vv) > 5 else None,
                      rango_st=round(float(np.percentile(vv, 90) - np.percentile(vv, 10)), 1) if len(vv) > 5 else None,
                      final_st=round(float(np.median(cola) - np.median(vv)), 1) if len(cola) > 3 and len(vv) > 5 else None,
                      nivel_db=round(float(np.mean(tot[habla])), 1) if habla.any() else None,
                      voz_sonora=round(float(np.mean(~np.isnan(v[habla]))), 2) if habla.any() else None))
    # pausas y respiraciones entre frases
    for i in range(1, len(F)):
        b0, b1 = T(F[i - 1]["fin"] + 0.05), T(F[i]["ini"] - 0.05)
        F[i]["pausa_s"] = round(F[i]["ini"] - F[i - 1]["fin"], 2)
        if b1 - b0 >= 8:
            seg, sv = e_tot[b0:b1], np.isnan(st[b0:b1])
            F[i]["respira"] = bool(np.max(seg) > piso + 14 and np.mean(sv) > 0.85)
    # acento
    sib = []
    for i, w in enumerate(ws):
        p = norm(w["p"]); a0, a1 = T(w["ini"] - 0.03), T(w["fin"] + 0.03) + 1
        if a1 - a0 < 4 or len(p) < 3: continue
        s_val = float(np.max(e_hi[a0:a1]) - np.max(e_tot[a0:a1]))
        sig = ws[i + 1]["p"] if i + 1 < len(ws) else ""
        clase = None
        if re.search(r"z|c[ei]", p) and "s" not in p and "x" not in p: clase = "cz"
        elif "s" in p[:-1] and not re.search(r"z|c[ei]", p): clase = "s"
        if p.endswith("s") and p.count("s") == 1 and not re.search(r"z|c[ei]", p) and (not sig or not re.match(r"[aeiouh]", norm(sig) or "a")):
            c0 = T(w["fin"] - 0.12)
            sib.append(dict(t=w["ini"], clase="s_final", v=float(np.max(e_hi[c0:a1]) - np.max(e_tot[a0:a1])), p=p))
        if clase: sib.append(dict(t=w["ini"], clase=clase, v=s_val, p=p))
    med = lambda c: float(np.median([x["v"] for x in sib if x["clase"] == c])) if any(x["clase"] == c for x in sib) else None
    s_ref = med("s")
    for f in F:   # c/z de la frase frente a la s típica del archivo
        cz = [x["v"] for x in sib if x["clase"] == "cz" and f["ini"] - 0.05 <= x["t"] <= f["fin"]]
        f["cz_vs_s_db"] = round(float(np.mean(cz) - s_ref), 1) if cz and s_ref is not None else None
        sf = [x["v"] for x in sib if x["clase"] == "s_final" and f["ini"] - 0.05 <= x["t"] <= f["fin"]]
        f["sfinal_vs_s_db"] = round(float(np.mean(sf) - s_ref), 1) if sf and s_ref is not None else None

    d = lambda k: np.abs(np.diff([f[k] for f in F if f[k] is not None])) if sum(f[k] is not None for f in F) > 2 else np.array([0])
    dt, dn, dv = d("tono_st"), d("nivel_db"), d("sil_s")
    pausas = [f["pausa_s"] for f in F if "pausa_s" in f]
    res = dict(etiqueta=a.etiqueta, frases=len(F), min=round(len(y) / SR / 60, 1),
               salto_tono_st_p50=round(float(np.median(dt)), 1), salto_tono_st_p90=round(float(np.percentile(dt, 90)), 1),
               salto_nivel_db_p50=round(float(np.median(dn)), 1), salto_nivel_db_p90=round(float(np.percentile(dn, 90)), 1),
               salto_vel_p90=round(float(np.percentile(dv, 90)), 2),
               tono_frases_sd_st=round(float(np.nanstd([f["tono_st"] for f in F if f["tono_st"] is not None])), 1),
               nivel_frases_sd_db=round(float(np.std([f["nivel_db"] for f in F if f["nivel_db"] is not None])), 1),
               rango_intra_st=round(float(np.median([f["rango_st"] for f in F if f["rango_st"] is not None])), 1),
               vel_sil_s=round(float(np.median([f["sil_s"] for f in F])), 2),
               susurros=sum(1 for f in F if f["voz_sonora"] is not None and f["voz_sonora"] < 0.4),
               pausa_p50=round(float(np.median(pausas)), 2) if pausas else None,
               pausas_con_respiracion=f"{sum(1 for f in F if f.get('respira'))}/{sum(1 for f in F if 'respira' in f)}",
               sib_s_db=round(s_ref, 1) if s_ref is not None else None,
               cz_menos_s_db=round(med("cz") - s_ref, 1) if med("cz") is not None and s_ref is not None else None,
               s_final_menos_s_db=round(med("s_final") - s_ref, 1) if med("s_final") is not None and s_ref is not None else None,
               n_cz=sum(x["clase"] == "cz" for x in sib), n_s_final=sum(x["clase"] == "s_final" for x in sib))
    print(json.dumps(res, ensure_ascii=False))
    if a.frases:
        for f in F:
            print(json.dumps(f, ensure_ascii=False))
    if a.json:
        json.dump(dict(resumen=res, frases=F), open(a.json, "w", encoding="utf-8"), ensure_ascii=False, indent=0)


if __name__ == "__main__":
    main()
