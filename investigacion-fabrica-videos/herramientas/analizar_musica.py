#!/usr/bin/env python3
"""Carácter musical de la cama (underscore) y su relación con la voz, sobre stems de Demucs + mezcla original.

Uso:
  venv/bin/python -I analizar_musica.py <nombre> <mezcla_original.wav|mp4> <stem_atmosfera.wav> <stem_voz.wav> <subs.tsv> <cortes.txt> <salida_dir>

Qué mide (todo es MEDICIÓN sobre señal; la lectura musical es INFERENCIA y se etiqueta aparte):
  1. Textura: separación armónico/percusivo (HPSS) del stem de atmósfera -> proporción de energía sostenida vs. transitoria.
  2. Armonía: croma CQT sobre la parte armónica -> perfil de clases de altura, tonalidad estimada (Krumhansl-Schmuckler), modo,
     estabilidad del croma (coseno entre ventanas consecutivas de 2 s) y tasa de "cambios armónicos" (mínimos de similitud).
  3. Movimiento melódico: onsets en la parte armónica (notas/min) y en la percusiva (golpes/min); tempo y confianza del pulso.
  4. Registro/timbre: centroide, ancho de banda, rolloff 85 %, planitud, energía por bandas (sub <120, graves 120-300, medios 300-2k,
     presencia 2k-5k, aire >5k), MFCC medios (para comparar entre videos), duración media de notas sostenidas (bandas con energía continua).
  5. Dinámica: RMS por 1 s; variación lenta (desv. típ. de medianas por 10 s), crest factor, nivel por tramos narrativos.
  6. Relación con la voz: nivel de atmósfera cuando la voz habla vs. en pausas (misma ventana de 20 s, para separar "ducking" de
     "edición por secciones"); correlación cruzada con retardo entre envolventes voz/atmósfera; comprobación sobre la MEZCLA ORIGINAL en
     pausas de voz (independiente de Demucs); nivel de atmósfera alrededor de cortes de imagen (±1,5 s) y continuidad del croma a través del corte.
  7. Comparación entre videos (si se pasan dos salidas previas con --comparar): distancia de MFCC, tonalidad, correlación de perfiles de croma,
     matriz de similitud de croma por segmentos de 4 s para buscar reutilización literal (diagonales).

Escribe <salida_dir>/musica_medidas.json y <salida_dir>/musica.png.
"""
import json, sys, os, subprocess, tempfile
import numpy as np

SR = 22050

KRUM_MAJOR = np.array([6.35, 2.23, 3.48, 2.33, 4.38, 4.09, 2.52, 5.19, 2.39, 3.66, 2.29, 2.88])
KRUM_MINOR = np.array([6.33, 2.68, 3.52, 5.38, 2.60, 3.53, 2.54, 4.75, 3.98, 2.69, 3.34, 3.17])
NOTAS = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]


def cargar(path):
    import librosa
    if path.lower().endswith((".mp4", ".mkv", ".webm", ".m4a")):
        tmp = tempfile.NamedTemporaryFile(suffix=".wav", delete=False).name
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", path, "-ac", "1", "-ar", str(SR), tmp], check=True)
        y, _ = librosa.load(tmp, sr=SR, mono=True); os.unlink(tmp)
    else:
        y, _ = librosa.load(path, sr=SR, mono=True)
    return y


def rng_ctrl(L, n=300):
    r = np.random.default_rng(3); return r.integers(120, L - 120, n)


def _json_default(o):
    if isinstance(o, (np.floating,)): return float(o)
    if isinstance(o, (np.integer,)): return int(o)
    if isinstance(o, np.ndarray): return o.tolist()
    raise TypeError(str(type(o)))


def dbfs(x):
    x = np.asarray(x, dtype=float)
    return float(20 * np.log10(np.sqrt(np.mean(x ** 2)) + 1e-12))


def rms_por(y, win_s, sr=SR):
    n = int(win_s * sr); m = len(y) // n
    seg = y[: m * n].reshape(m, n)
    return 20 * np.log10(np.sqrt(np.mean(seg ** 2, axis=1)) + 1e-12)


def leer_subs(path):
    filas = []
    for line in open(path, encoding="utf-8"):
        if line.startswith("#") or "\t" not in line:
            continue
        t, txt = line.rstrip("\n").split("\t", 1)
        m, s = t.split(":"); filas.append((int(m) * 60 + float(s), txt))
    return filas


def mmss(t):
    return f"{int(t // 60)}:{t % 60:05.2f}"


def tonalidad(perfil):
    mejores = []
    for i in range(12):
        for nombre, plantilla in (("mayor", KRUM_MAJOR), ("menor", KRUM_MINOR)):
            r = np.corrcoef(np.roll(plantilla, i), perfil)[0, 1]
            mejores.append((r, f"{NOTAS[i]} {nombre}"))
    mejores.sort(reverse=True)
    return {"estimada": mejores[0][1], "r": round(mejores[0][0], 3), "segunda": mejores[1][1], "r2": round(mejores[1][0], 3)}


def analizar(nombre, mezcla, atmo, voz, subs, cortes, outdir):
    import librosa
    os.makedirs(outdir, exist_ok=True)
    R = {"nombre": nombre}
    y_mix, y_a, y_v = cargar(mezcla), cargar(atmo), cargar(voz)
    n = min(len(y_mix), len(y_a), len(y_v)); y_mix, y_a, y_v = y_mix[:n], y_a[:n], y_v[:n]
    dur = n / SR; R["duracion_s"] = round(dur, 1)
    filas = leer_subs(subs)
    fin_voz = filas[-1][0] + 4 if filas else dur
    # recorte útil: hasta el fin de la voz (la cola musical se analiza aparte)
    ia = y_a[: int(fin_voz * SR)]

    # ---- 1. textura HPSS
    D = librosa.stft(ia, n_fft=2048, hop_length=512)
    H, P = librosa.decompose.hpss(D, margin=(1.0, 3.0))
    yh, yp = librosa.istft(H, hop_length=512, length=len(ia)), librosa.istft(P, hop_length=512, length=len(ia))
    eh, ep = np.sum(yh ** 2), np.sum(yp ** 2)
    R["textura"] = {"energia_armonica_pct": round(100 * eh / (eh + ep + 1e-12), 1),
                    "energia_percusiva_pct": round(100 * ep / (eh + ep + 1e-12), 1),
                    "lectura": "mayor % armónico = capa sostenida (pads/cuerdas/colchón); % percusivo recoge golpes, SFX y ataques de notas"}

    # ---- 2. armonía
    chroma = librosa.feature.chroma_cqt(y=yh, sr=SR, hop_length=512)
    # ventanas de 2 s
    fpv = int(2 * SR / 512)
    nv = chroma.shape[1] // fpv
    cv = chroma[:, : nv * fpv].reshape(12, nv, fpv).mean(axis=2)
    cvn = cv / (np.linalg.norm(cv, axis=0, keepdims=True) + 1e-9)
    sim = np.sum(cvn[:, 1:] * cvn[:, :-1], axis=0)  # coseno consecutivo
    # energía por ventana para ignorar silencios
    e_v = rms_por(yh, 2.0)[: nv]
    nv = min(nv, len(e_v)); cv = cv[:, :nv]; cvn = cvn[:, :nv]; sim = sim[: nv - 1]; e_v = e_v[:nv]
    activo = e_v > (np.median(e_v) - 12)
    perfil = cv[:, activo].mean(axis=1) if activo.any() else cv.mean(axis=1)
    perfil_n = perfil / perfil.sum()
    cambios = np.where((sim < 0.80) & activo[1:] & activo[:-1])[0]
    # tonalidad por tercios para ver si modula
    tercios = []
    for k in range(3):
        a, b = k * nv // 3, (k + 1) * nv // 3
        sel = activo[a:b]
        if sel.sum() > 3:
            tercios.append(tonalidad(cv[:, a:b][:, sel].mean(axis=1))["estimada"])
    R["armonia"] = {
        "perfil_clases_altura_pct": {NOTAS[i]: round(100 * perfil_n[i], 1) for i in range(12)},
        "clases_dominantes": [NOTAS[i] for i in np.argsort(perfil_n)[::-1][:4]],
        "tonalidad": tonalidad(perfil),
        "tonalidad_por_tercios": tercios,
        "estabilidad_croma_mediana_cos": round(float(np.median(sim[activo[1:] & activo[:-1]])), 3) if activo.sum() > 2 else None,
        "cambios_armonicos_por_min": round(60 * len(cambios) / max(fin_voz, 1), 2),
        "cambios_armonicos_t": [mmss(2 * (i + 1)) for i in cambios[:40]],
        "lectura": "estabilidad >0,95 = armonía casi estática (dron/pad); cambios/min bajos = progresiones lentas; la tonalidad es estimación por perfil, no lectura de partitura",
    }

    # ---- 3. movimiento: onsets armónicos y percusivos
    on_h = librosa.onset.onset_detect(y=yh, sr=SR, hop_length=512, backtrack=False, delta=0.12, wait=4)
    on_p = librosa.onset.onset_detect(y=yp, sr=SR, hop_length=512, backtrack=False, delta=0.2, wait=2)
    oenv = librosa.onset.onset_strength(y=ia, sr=SR, hop_length=512)
    tempo, beats = librosa.beat.beat_track(onset_envelope=oenv, sr=SR, hop_length=512)
    # fuerza de pulso: autocorrelación normalizada del onset envelope en 60-180 bpm
    ac = librosa.autocorrelate(oenv, max_size=int(4 * SR / 512))
    ac = ac / (ac[0] + 1e-9)
    lo, hi = int(60 / 180 * SR / 512), int(60 / 60 * SR / 512)
    fuerza = float(np.max(ac[lo:hi])) if hi > lo else None
    # onsets armónicos por tramos para distinguir tramos "de notas" vs. sostenidos
    on_h_t = librosa.frames_to_time(on_h, sr=SR, hop_length=512)
    hist, edges = np.histogram(on_h_t, bins=np.arange(0, fin_voz + 30, 30))
    R["movimiento"] = {
        "onsets_armonicos_por_min": round(60 * len(on_h) / max(fin_voz, 1), 1),
        "onsets_percusivos_por_min": round(60 * len(on_p) / max(fin_voz, 1), 1),
        "onsets_armonicos_por_tramo_30s": [[mmss(edges[i]), int(hist[i])] for i in range(len(hist))],
        "tempo_estimado_bpm": round(float(np.atleast_1d(tempo)[0]), 1),
        "fuerza_pulso_autocorr": round(fuerza, 3) if fuerza is not None else None,
        "lectura": "onsets armónicos = ataques de nota detectables (melodía/arpegios); <20/min sugiere colchón; fuerza de pulso <0,3 = sin pulso audible estable",
    }

    # ---- 4. timbre / registro
    S = np.abs(librosa.stft(ia, n_fft=2048, hop_length=512)) ** 2
    freqs = librosa.fft_frequencies(sr=SR, n_fft=2048)
    def banda(a, b):
        return float(np.sum(S[(freqs >= a) & (freqs < b)]))
    tot = np.sum(S) + 1e-12
    bandas = {"sub_<120": banda(0, 120), "graves_120-300": banda(120, 300), "medios_300-2k": banda(300, 2000),
              "presencia_2k-5k": banda(2000, 5000), "aire_>5k": banda(5000, SR / 2)}
    cent = librosa.feature.spectral_centroid(S=S, sr=SR)[0]
    bw = librosa.feature.spectral_bandwidth(S=S, sr=SR)[0]
    roll = librosa.feature.spectral_rolloff(S=S, sr=SR, roll_percent=0.85)[0]
    flat = librosa.feature.spectral_flatness(S=S)[0]
    mfcc = librosa.feature.mfcc(y=ia, sr=SR, n_mfcc=13)
    # notas sostenidas: en el CQT armónico, duración de rachas continuas por bin por encima de umbral
    C = np.abs(librosa.cqt(yh, sr=SR, hop_length=512, n_bins=72, bins_per_octave=12, fmin=librosa.note_to_hz("C2")))
    thr = np.percentile(C, 97)
    duraciones = []
    for b in range(C.shape[0]):
        act = C[b] > thr
        if act.any():
            d = np.diff(np.concatenate([[0], act.astype(int), [0]]))
            ini, fin = np.where(d == 1)[0], np.where(d == -1)[0]
            duraciones += list((fin - ini) * 512 / SR)
    duraciones = np.array([d for d in duraciones if d > 0.1])
    R["timbre"] = {
        "centroide_Hz_mediana": round(float(np.median(cent)), 0),
        "ancho_banda_Hz_mediana": round(float(np.median(bw)), 0),
        "rolloff85_Hz_mediana": round(float(np.median(roll)), 0),
        "planitud_mediana": round(float(np.median(flat)), 4),
        "energia_por_banda_pct": {k: round(100 * v / tot, 1) for k, v in bandas.items()},
        "mfcc_media": [round(float(x), 2) for x in mfcc.mean(axis=1)],
        "notas_sostenidas_s": {"n": int(len(duraciones)), "mediana": round(float(np.median(duraciones)), 2) if len(duraciones) else None,
                               "p90": round(float(np.percentile(duraciones, 90)), 2) if len(duraciones) else None,
                               "max": round(float(duraciones.max()), 2) if len(duraciones) else None},
        "lectura": "planitud baja (<0,01) = tonal; notas sostenidas largas (>2 s) = pads/cuerdas/órgano; la identificación de instrumento NO se deduce de esto",
    }

    # ---- 5. dinámica
    r1 = rms_por(ia, 1.0)
    r10 = rms_por(ia, 10.0)
    R["dinamica"] = {
        "rms_1s_mediana_dBFS": round(float(np.median(r1)), 1), "rms_1s_p10": round(float(np.percentile(r1, 10)), 1),
        "rms_1s_p90": round(float(np.percentile(r1, 90)), 1), "rango_p10_p90_dB": round(float(np.percentile(r1, 90) - np.percentile(r1, 10)), 1),
        "variacion_lenta_std_10s_dB": round(float(np.std(r10)), 1),
        "crest_dB": round(20 * np.log10(np.max(np.abs(ia)) + 1e-12) - dbfs(ia), 1),
        "lectura": "rango p10-p90 <6 dB = cama plana; variación lenta alta = edición por bloques o swells largos",
    }

    # ---- 6. relación con la voz
    hop = int(0.05 * SR)
    def env(y):
        m = len(y) // hop
        return 20 * np.log10(np.sqrt(np.mean(y[: m * hop].reshape(m, hop) ** 2, axis=1)) + 1e-12)
    ev, ea, em = env(y_v), env(y_a), env(y_mix)
    L = min(len(ev), len(ea), len(em)); ev, ea, em = ev[:L], ea[:L], em[:L]
    t = np.arange(L) * 0.05
    fv = t < fin_voz
    # voz "presente" si está a <22 dB del máximo local (±2 s) y por encima de un piso global; así las pausas cortas
    # dentro de la locución se detectan aunque el stem conserve cola de sala
    from scipy.ndimage import maximum_filter1d
    loc_max = maximum_filter1d(ev, size=81)
    piso = np.percentile(ev[fv], 60) - 35
    habla = (ev > loc_max - 22) & (ev > piso)
    # pausas de voz ≥0,4 s dentro de la locución
    d = np.diff(np.concatenate([[0], (~habla & fv).astype(int), [0]]))
    ini, fin = np.where(d == 1)[0], np.where(d == -1)[0]
    pausas = [(a, b) for a, b in zip(ini, fin) if (b - a) * 0.05 >= 0.3 and t[a] > 1.0]
    # ducking: comparar atmósfera en pausa vs. en los 2 s de habla que la rodean (mismo contexto)
    difs, difs_mix = [], []
    for a, b in pausas:
        ctx = np.r_[max(0, a - 40): a, b: min(L, b + 40)]
        ctx = ctx[habla[ctx]]
        if len(ctx) < 10:
            continue
        difs.append(float(np.median(ea[a:b]) - np.median(ea[ctx])))
    # mezcla original en pausas: nivel del mix cuando no hay voz (= música + SFX reales, sin Demucs) comparado con el stem de atmósfera en ese mismo tramo
    for a, b in pausas:
        difs_mix.append(float(np.median(em[a:b]) - np.median(ea[a:b])))
    # correlación cruzada con retardo entre envolventes (solo tramo con voz)
    xv, xa = ev[fv] - ev[fv].mean(), ea[fv] - ea[fv].mean()
    lags = range(-40, 41, 2)  # ±2 s
    cc = [float(np.corrcoef(xv[max(0, l): L - max(0, -l) if l < 0 else None][: len(xa) - abs(l)], xa[max(0, -l): len(xa) - max(0, l)])[0, 1]) for l in lags]
    # nivel de atmósfera por sección narrativa (por 10 s ya existe); aquí alrededor de cortes
    cortes_t = [float(x) for x in open(cortes).read().split()] if os.path.exists(cortes) else []
    # envolventes de la parte armónica (música) y percusiva (golpes/SFX) del stem completo
    Df = librosa.stft(y_a, n_fft=2048, hop_length=512); Hf, Pf = librosa.decompose.hpss(Df, margin=(1.0, 3.0))
    yhf, ypf = librosa.istft(Hf, hop_length=512, length=len(y_a)), librosa.istft(Pf, hop_length=512, length=len(y_a))
    eh_, ep_ = env(yhf)[:L], env(ypf)[:L]
    alr_h, alr_p = [], []
    alrededor = []
    cont_croma = []
    chroma_full = librosa.feature.chroma_cqt(y=y_a, sr=SR, hop_length=512)
    for c in cortes_t:
        i = int(c / 0.05)
        if 30 < i < L - 30:
            antes, despues = np.median(ea[i - 30: i - 2]), np.median(ea[i + 2: i + 30])
            alrededor.append(round(float(despues - antes), 1))
            alr_h.append(float(np.median(eh_[i + 2: i + 30]) - np.median(eh_[i - 30: i - 2])))
            alr_p.append(float(np.max(ep_[i - 10: i + 10]) - np.median(ep_[i - 100: i + 100])))
            fa, fb = int((c - 1.5) * SR / 512), int((c + 1.5) * SR / 512)
            ca, cb = chroma_full[:, max(0, fa): int(c * SR / 512)].mean(axis=1), chroma_full[:, int(c * SR / 512): fb].mean(axis=1)
            cont_croma.append(float(np.dot(ca, cb) / (np.linalg.norm(ca) * np.linalg.norm(cb) + 1e-9)))
    # control: continuidad del croma en instantes aleatorios (misma ventana)
    rng = np.random.default_rng(0)
    ctrl = []
    for c in rng.uniform(5, fin_voz - 5, 200):
        fa, fb = int((c - 1.5) * SR / 512), int((c + 1.5) * SR / 512)
        ca, cb = chroma_full[:, fa: int(c * SR / 512)].mean(axis=1), chroma_full[:, int(c * SR / 512): fb].mean(axis=1)
        ctrl.append(float(np.dot(ca, cb) / (np.linalg.norm(ca) * np.linalg.norm(cb) + 1e-9)))
    # entrada y salida de la música
    r_a = rms_por(y_a, 0.5)
    primer_musica = next((i * 0.5 for i, v in enumerate(r_a) if v > -60), None)
    primer_voz = next((i * 0.05 for i in range(L) if habla[i]), None)
    R["relacion_con_voz"] = {
        "n_pausas_voz_>=0.4s": len(pausas),
        "atmosfera_en_pausa_menos_en_habla_dB": {"mediana": round(float(np.median(difs)), 2) if difs else None,
                                                  "p25": round(float(np.percentile(difs, 25)), 2) if difs else None,
                                                  "p75": round(float(np.percentile(difs, 75)), 2) if difs else None,
                                                  "pct_pausas_con_subida_>2dB": round(100 * np.mean(np.array(difs) > 2), 0) if difs else None,
                                                  "pct_pausas_con_bajada_<-2dB": round(100 * np.mean(np.array(difs) < -2), 0) if difs else None},
        "control_mezcla_original_en_pausas_dB": {"mediana_mix_menos_stem": round(float(np.median(difs_mix)), 2) if difs_mix else None,
                                                  "lectura": "≈0 dB: en las pausas la mezcla original contiene lo mismo que el stem (la separación no inventó nivel); >3 dB: hay en la mezcla algo que Demucs sacó de la atmósfera (p. ej. respiración, cola de voz)"},
        "correlacion_cruzada_voz_atmosfera": {"lags_s": [round(l * 0.05, 2) for l in lags], "r": [round(c, 3) for c in cc],
                                             "max_abs": round(float(np.max(np.abs(cc))), 3), "lag_max_s": round(float(list(lags)[int(np.argmax(np.abs(cc)))] * 0.05), 2)},
        "cortes_de_imagen": {"n": len(alrededor), "salto_nivel_dB_mediana": round(float(np.median(alrededor)), 1) if alrededor else None,
                             "salto_abs_>3dB_pct": round(100 * np.mean(np.abs(alrededor) > 3), 0) if alrededor else None,
                             "musica_salto_abs_>3dB_pct": round(100 * np.mean(np.abs(alr_h) > 3), 0) if alr_h else None,
                             "musica_salto_dB_mediana": round(float(np.median(alr_h)), 1) if alr_h else None,
                             "sfx_pico_en_corte_>8dB_pct": round(100 * np.mean(np.array(alr_p) > 8), 0) if alr_p else None,
                             "sfx_pico_control_aleatorio_>8dB_pct": round(100 * np.mean([float(np.max(ep_[j - 10: j + 10]) - np.median(ep_[j - 100: j + 100])) > 8 for j in rng_ctrl(L)]), 0) if alr_p else None,
                             "continuidad_croma_en_corte_mediana": round(float(np.median(cont_croma)), 3) if cont_croma else None,
                             "continuidad_croma_control_aleatorio_mediana": round(float(np.median(ctrl)), 3),
                             "lectura": "si la continuidad en cortes ≈ control, la música no cambia con el corte de imagen (es independiente del montaje)"},
        "entrada": {"primera_musica_s": primer_musica, "primera_voz_s": round(primer_voz, 2) if primer_voz is not None else None},
        "lectura": "ducking real = atmósfera SUBE en pausas (mediana > +2 dB con mayoría de pausas); ≈0 = nivel fijo; negativo = la música baja en las pausas (poco probable, revisar)",
    }

    # ---- 7. cola musical tras la voz
    cola = y_a[int(fin_voz * SR):]
    if len(cola) > SR * 3:
        oc = librosa.onset.onset_strength(y=cola, sr=SR)
        tc, _ = librosa.beat.beat_track(onset_envelope=oc, sr=SR)
        chc = librosa.feature.chroma_cqt(y=cola, sr=SR).mean(axis=1)
        R["cola_tras_voz"] = {"dur_s": round(len(cola) / SR, 1), "nivel_dBFS": round(dbfs(cola), 1), "tempo_bpm": round(float(np.atleast_1d(tc)[0]), 1),
                              "tonalidad": tonalidad(chc), "centroide_Hz": round(float(np.median(librosa.feature.spectral_centroid(y=cola, sr=SR))), 0)}

    # ---- gráfico
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    fig, ax = plt.subplots(4, 1, figsize=(16, 13), sharex=False)
    ax[0].plot(t, ev, lw=0.4, label="voz (stem)"); ax[0].plot(t, ea, lw=0.4, label="atmósfera (stem)"); ax[0].plot(t, em, lw=0.3, alpha=0.5, label="mezcla original")
    for c in cortes_t: ax[0].axvline(c, color="k", alpha=0.15, lw=0.6)
    ax[0].set_ylim(-80, 0); ax[0].legend(loc="lower right", fontsize=8); ax[0].set_title(f"{nombre}: envolventes 50 ms (líneas verticales = cortes de imagen)")
    librosa.display.specshow(chroma, x_axis="time", y_axis="chroma", sr=SR, hop_length=512, ax=ax[1], cmap="magma"); ax[1].set_title("croma (parte armónica del stem de atmósfera)")
    ax[2].plot(np.arange(len(sim)) * 2 + 2, sim, lw=0.8); ax[2].axhline(0.8, color="r", lw=0.6); ax[2].set_ylim(0.3, 1.02); ax[2].set_title("similitud de croma entre ventanas consecutivas de 2 s (caídas = cambio armónico)")
    ax[3].bar(NOTAS, 100 * perfil_n); ax[3].set_title(f"perfil de clases de altura (%); tonalidad estimada {R['armonia']['tonalidad']['estimada']} r={R['armonia']['tonalidad']['r']}")
    plt.tight_layout(); plt.savefig(os.path.join(outdir, "musica.png"), dpi=110); plt.close()
    json.dump(R, open(os.path.join(outdir, "musica_medidas.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=_json_default)
    print(json.dumps({k: R[k] for k in ("textura", "armonia", "movimiento", "timbre", "dinamica", "relacion_con_voz", "cola_tras_voz") if k in R}, ensure_ascii=False, indent=1, default=_json_default)[:6000])
    return R


def comparar(json_a, json_b, atmo_a, atmo_b, out_png, fin_a, fin_b):
    import librosa
    A, B = json.load(open(json_a)), json.load(open(json_b))
    ma, mb = np.array(A["timbre"]["mfcc_media"]), np.array(B["timbre"]["mfcc_media"])
    pa = np.array(list(A["armonia"]["perfil_clases_altura_pct"].values())); pb = np.array(list(B["armonia"]["perfil_clases_altura_pct"].values()))
    # mejor correlación de perfiles permitiendo transposición
    rots = [float(np.corrcoef(np.roll(pa, k), pb)[0, 1]) for k in range(12)]
    # similitud literal: croma por segmentos de 4 s
    ya, yb = cargar(atmo_a)[: int(fin_a * SR)], cargar(atmo_b)[: int(fin_b * SR)]
    ca = librosa.feature.chroma_cqt(y=ya, sr=SR, hop_length=2048); cb = librosa.feature.chroma_cqt(y=yb, sr=SR, hop_length=2048)
    f = int(4 * SR / 2048)
    def seg(c):
        n = c.shape[1] // f; s = c[:, : n * f].reshape(12, n, f).mean(axis=2); return s / (np.linalg.norm(s, axis=0, keepdims=True) + 1e-9)
    sa, sb = seg(ca), seg(cb)
    M = sa.T @ sb
    # diagonales: media de similitud a lo largo de diagonales de longitud ≥ 4 segmentos (16 s)
    mejores = []
    for off in range(-sa.shape[1] + 4, sb.shape[1] - 3):
        diag = np.diagonal(M, offset=off)
        if len(diag) >= 4:
            # ventana deslizante de 4
            w = np.convolve(diag, np.ones(4) / 4, mode="valid")
            i = int(np.argmax(w)); mejores.append((float(w[i]), off, i))
    mejores.sort(reverse=True)
    top = mejores[:5]
    # control: mismo cálculo con B barajado por segmentos
    rng = np.random.default_rng(1); sb_sh = sb[:, rng.permutation(sb.shape[1])]
    Mc = sa.T @ sb_sh
    ctrl = []
    for off in range(-sa.shape[1] + 4, sb_sh.shape[1] - 3):
        diag = np.diagonal(Mc, offset=off)
        if len(diag) >= 4:
            w = np.convolve(diag, np.ones(4) / 4, mode="valid"); ctrl.append(float(w.max()))
    # ¿misma música de cierre? DTW de MFCC+croma entre las colas (tras la voz) vs. control con tramos aleatorios del cuerpo
    ya_full, yb_full = cargar(atmo_a), cargar(atmo_b)
    cola_a, cola_b = ya_full[int(fin_a * SR):], yb_full[int(fin_b * SR):]
    def feats(y):
        m = librosa.feature.mfcc(y=y, sr=SR, n_mfcc=13, hop_length=1024)[1:]
        c = librosa.feature.chroma_cqt(y=y, sr=SR, hop_length=1024)
        return np.vstack([m / (np.std(m) + 1e-9), c * 3])
    fa_, fb_ = feats(cola_a), feats(cola_b)
    D, wp = librosa.sequence.dtw(X=fa_, Y=fb_, metric="cosine", subseq=True)
    costo_cola = float(D[-1, :].min() / fa_.shape[1])
    ctrl_c = []
    r = np.random.default_rng(5)
    for _ in range(12):
        s0 = r.uniform(10, fin_b - 30); seg_b = yb_full[int(s0 * SR): int((s0 + 25) * SR)]
        Dc, _ = librosa.sequence.dtw(X=fa_, Y=feats(seg_b), metric="cosine", subseq=True); ctrl_c.append(float(Dc[-1, :].min() / fa_.shape[1]))
    jingle = {"costo_dtw_cola_a_vs_cola_b": round(costo_cola, 3), "control_cola_a_vs_tramos_cuerpo_b_min": round(min(ctrl_c), 3),
              "control_mediana": round(float(np.median(ctrl_c)), 3),
              "lectura": "si el costo cola-cola es claramente menor que el mínimo del control, las dos colas comparten material (misma música de cierre)"}
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    plt.figure(figsize=(12, 5)); plt.imshow(M, aspect="auto", origin="lower", cmap="viridis", extent=[0, sb.shape[1] * 4, 0, sa.shape[1] * 4]); plt.colorbar(label="coseno de croma (4 s)")
    plt.xlabel(f"{B['nombre']} (s)"); plt.ylabel(f"{A['nombre']} (s)"); plt.title("similitud de croma entre segmentos: una diagonal brillante continua indicaría la misma música"); plt.tight_layout(); plt.savefig(out_png, dpi=110); plt.close()
    res = {
        "distancia_mfcc_euclidea": round(float(np.linalg.norm(ma - mb)), 2),
        "distancia_mfcc_sin_c0": round(float(np.linalg.norm(ma[1:] - mb[1:])), 2),
        "tonalidad": [A["armonia"]["tonalidad"]["estimada"], B["armonia"]["tonalidad"]["estimada"]],
        "correlacion_perfiles_croma_sin_transponer": round(rots[0], 3),
        "correlacion_perfiles_croma_mejor_transposicion": {"r": round(max(rots), 3), "semitonos": int(np.argmax(rots))},
        "reutilizacion_literal": {"mejor_diagonal_16s_cos": round(top[0][0], 3) if top else None,
                                  "control_barajado_p99": round(float(np.percentile(ctrl, 99)), 3) if ctrl else None,
                                  "control_barajado_max": round(float(np.max(ctrl)), 3) if ctrl else None,
                                  "lectura": "si la mejor diagonal no supera claramente el máximo del control barajado, no hay evidencia de que compartan un pasaje musical literal"},
        "comparables": {k: [A[k2][k] if False else None for k2 in ()] for k in ()},
    }
    tabla = {}
    for sec, claves in (("textura", ["energia_armonica_pct"]), ("armonia", ["estabilidad_croma_mediana_cos", "cambios_armonicos_por_min"]),
                        ("movimiento", ["onsets_armonicos_por_min", "onsets_percusivos_por_min", "fuerza_pulso_autocorr", "tempo_estimado_bpm"]),
                        ("timbre", ["centroide_Hz_mediana", "rolloff85_Hz_mediana", "planitud_mediana"]),
                        ("dinamica", ["rms_1s_mediana_dBFS", "rango_p10_p90_dB", "variacion_lenta_std_10s_dB"])):
        for k in claves:
            tabla[f"{sec}.{k}"] = [A[sec][k], B[sec][k]]
    tabla["timbre.energia_por_banda_pct"] = [A["timbre"]["energia_por_banda_pct"], B["timbre"]["energia_por_banda_pct"]]
    tabla["timbre.notas_sostenidas_s"] = [A["timbre"]["notas_sostenidas_s"], B["timbre"]["notas_sostenidas_s"]]
    res["tabla"] = tabla
    res["musica_de_cierre"] = jingle
    del res["comparables"]
    print(json.dumps(res, ensure_ascii=False, indent=1, default=_json_default))
    return res


if __name__ == "__main__":
    if sys.argv[1] == "--comparar":
        _, _, ja, jb, aa, ab, png, fa, fb, out = sys.argv
        r = comparar(ja, jb, aa, ab, png, float(fa), float(fb))
        json.dump(r, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=_json_default)
    else:
        analizar(*sys.argv[1:8])
