#!/usr/bin/env python3
"""Prepara la vista para la revisión audiovisual. No juzga: deja el material para que se mire.

Uso (desde la raíz del repo):
  python3 -I .claude/skills/revision-audiovisual/scripts/kit_revision.py fabrica/prueba-motores [--salida DIR] [--sin-imagen]

Lee  escena/tiempos.json, escena/palabras_final.json, audio/stems/{voz,acompanamiento}.wav (los escribe mezclar.py)
Hace
  0. intencion.md: tabla con cada frase y su contexto, para juzgar qué debe VERSE (se completa a mano).
  1. Guion gráfico: un fotograma por ancla (lo que se VE cuando se DICE cada idea), con la frase escrita debajo.
     Fotogramas con `hyperframes snapshot` (sin GEMINI_API_KEY, telemetría apagada, RTX vía DRI_PRIME=1).
  2. Sonido: por tramo entre anclas, nivel de voz y de acompañamiento (total y en 2-5 kHz, la banda de la
     inteligibilidad), y la lista de palabras donde el acompañamiento queda a menos de 12 dB de la voz en esa banda.
Escribe en DIR (por defecto <proyecto>/revision/): guion-grafico-N.jpg, fotogramas/, sonido.md, sonido.json
"""
import argparse, json, os, shutil, subprocess, tempfile, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont

FUENTE = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FUENTE_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def tramos(T, palabras):
    anclas = sorted(((v, k) for k, v in T.items() if k != "fin"))
    out = []
    for i, (t, k) in enumerate(anclas):
        t1 = anclas[i + 1][0] if i + 1 < len(anclas) else T["fin"]
        frase = " ".join(w["p"] for w in palabras if t - 0.05 <= w["ini"] < t1 - 0.05)
        out.append(dict(ancla=k, ini=round(t, 2), fin=round(t1, 2), frase=frase))
    return out


def guion_grafico(proy, trs, sal):
    hf = os.path.join(proy, "hyperframes")
    # fotograma ya asentado: 0,9 s después del ancla, sin pasar al tramo siguiente
    ts = [round(min(tr["ini"] + 0.9, tr["fin"] - 0.1), 2) for tr in trs]
    tmp = tempfile.mkdtemp(prefix="revision-")
    env = {k: v for k, v in os.environ.items() if k != "GEMINI_API_KEY"}
    env.update(HYPERFRAMES_NO_TELEMETRY="1", DO_NOT_TRACK="1", HYPERFRAMES_NO_UPDATE_CHECK="1", HYPERFRAMES_SKIP_SKILLS="1", DRI_PRIME="1")
    subprocess.run(["npx", "--no-install", "hyperframes", "snapshot", ".", "--at", ",".join(map(str, ts)), "--no-end",
                    "--describe", "false", "-o", tmp], cwd=hf, env=env, check=True, capture_output=True)
    fotos = sorted(f for f in os.listdir(tmp) if f.startswith("frame-") and f.endswith(".png"))
    dfot = os.path.join(sal, "fotogramas"); os.makedirs(dfot, exist_ok=True)
    W, H, TXT = 800, 450, 92
    f1, f2 = ImageFont.truetype(FUENTE_B, 22), ImageFont.truetype(FUENTE, 20)
    paginas = [list(range(i, min(i + 8, len(fotos)))) for i in range(0, len(fotos), 8)]
    for n, idx in enumerate(paginas, 1):
        hoja = Image.new("RGB", (2 * W + 12, ((len(idx) + 1) // 2) * (H + TXT + 10)), "#111")
        d = ImageDraw.Draw(hoja)
        for j, i in enumerate(idx):
            tr = trs[i]
            dst = os.path.join(dfot, f"{i:02d}-{tr['ancla']}-{ts[i]:.2f}s.png")
            shutil.copy(os.path.join(tmp, fotos[i]), dst)
            x, y = (j % 2) * (W + 12), (j // 2) * (H + TXT + 10)
            hoja.paste(Image.open(dst).convert("RGB").resize((W, H)), (x, y))
            d.text((x + 8, y + H + 6), f"{ts[i]:.1f}s · [{tr['ancla']}]", fill="#ffd34d", font=f1)
            frase, lineas = tr["frase"], []
            while frase and len(lineas) < 2:
                corte = frase[:66].rfind(" ") if len(frase) > 66 else len(frase)
                lineas.append(frase[:corte]); frase = frase[corte:].strip()
            for k, l in enumerate(lineas):
                d.text((x + 8, y + H + 36 + k * 24), "«" + l + "»" if k == 0 else l, fill="#eee", font=f2)
        hoja.save(os.path.join(sal, f"guion-grafico-{n}.jpg"), quality=85)
    shutil.rmtree(tmp, ignore_errors=True)
    return len(paginas)


def intencion(trs, sal):
    """Plantilla de la tabla de intención (§3 de la skill): cada frase con su contexto. Se completa a mano."""
    L = ["# Intención de cada frase", "",
         "Completa las tres columnas de la derecha ANTES de mirar los fotogramas; después pon el veredicto.", "",
         "| # | t | Frase (anterior → **esta** → siguiente) | Qué afirma / qué ocurre | Cómo se encadena | Qué debe VERSE | ¿La imagen lo cuenta? |",
         "|---|---|---|---|---|---|---|"]
    for i, tr in enumerate(trs):
        ant = trs[i - 1]["frase"][-40:] if i else ""
        sig = trs[i + 1]["frase"][:40] if i + 1 < len(trs) else ""
        L.append(f"| {i} | {tr['ini']:.1f} | …{ant} → **{tr['frase']}** → {sig}… | | | | |")
    open(os.path.join(sal, "intencion.md"), "w", encoding="utf-8").write("\n".join(L) + "\n")


def caracter_sfx(proy):
    """Carácter de cada SFX usado: centroide y si es tonal (endulzante sintético) o ruido (textura)."""
    log = os.path.join(proy, "audio/stems/sfx-colocacion.txt")
    usados = sorted({l.split()[0] for l in open(log)} if os.path.exists(log) else [])
    filas = []
    for n in usados:
        f = os.path.join(proy, "audio/sint", n + ".wav")
        if not os.path.exists(f): continue
        x, sr = leer(f); x = x[: sr * 3]
        S = np.abs(np.fft.rfft(x * np.hanning(len(x)))) ** 2; fr = np.fft.rfftfreq(len(x), 1 / sr)
        cen = float((S * fr).sum() / S.sum()); plan = float(np.exp(np.mean(np.log(S[1:] + 1e-12))) / np.mean(S[1:]))
        tonal = plan < 0.01
        filas.append(dict(sfx=n, veces=sum(1 for l in open(log) if l.split()[0] == n), centroide_hz=round(cen), tonal=tonal,
                          alerta="tonal y sobre 400 Hz: ¿endulzante sintético? escúchalo contra la atmósfera" if tonal and cen > 400 else ""))
    return filas


def leer(path):
    with wave.open(path) as w:
        x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
        ch, sr = w.getnchannels(), w.getframerate()
    return (x.reshape(-1, ch).mean(1) if ch > 1 else x), sr


def bandas(x, sr, n=4096, hop=2400):
    win = np.hanning(n); f = np.fft.rfftfreq(n, 1 / sr)
    m = (f >= 2000) & (f <= 5000)
    tot, banda = [], []
    for i in range(0, len(x) - n, hop):
        S = np.abs(np.fft.rfft(x[i:i + n] * win)) ** 2
        tot.append(S.sum()); banda.append(S[m].sum())
    db = lambda a: 10 * np.log10(np.array(a) + 1e-12)
    return db(tot), db(banda), hop / sr


def sonido(proy, trs, palabras, sal):
    v, sr = leer(os.path.join(proy, "audio/stems/voz.wav"))
    a, _ = leer(os.path.join(proy, "audio/stems/acompanamiento.wav"))
    vt, vb, paso = bandas(v, sr); at, ab, _ = bandas(a, sr)
    k = min(len(vt), len(at)); vt, vb, at, ab = vt[:k], vb[:k], at[:k], ab[:k]
    activa = vt > (np.percentile(vt, 90) - 25)            # ventanas con voz
    filas = []
    for tr in trs:
        s = slice(int(tr["ini"] / paso), max(int(tr["ini"] / paso) + 1, int(tr["fin"] / paso)))
        m = activa[s]
        if not m.any(): continue
        filas.append(dict(ancla=tr["ancla"], ini=tr["ini"], margen_total_db=round(float(np.median(vt[s][m] - at[s][m])), 1),
                          margen_2_5k_db=round(float(np.median(vb[s][m] - ab[s][m])), 1),
                          peor_2_5k_db=round(float(np.percentile(vb[s][m] - ab[s][m], 10)), 1)))
    choques = []
    for w in palabras:
        s = slice(int(w["ini"] / paso), max(int(w["ini"] / paso) + 1, int(w["fin"] / paso)))
        mg = (vb[s] - ab[s])[activa[s]]            # solo mientras la voz suena
        if len(mg) and float(np.median(mg)) < 12:
            choques.append(dict(t=w["ini"], palabra=w["p"], margen_2_5k_db=round(float(np.median(mg)), 1)))
    brillo = float(np.median((ab - at)[activa]))   # dB de la banda 2-5 kHz respecto del total del acompañamiento
    car = caracter_sfx(proy)
    res = dict(tramos=filas, choques=choques, acomp_2_5k_rel_db=round(brillo, 1), sfx=car)
    json.dump(res, open(os.path.join(sal, "sonido.json"), "w"), ensure_ascii=False, indent=1)
    L = ["# Sonido: ¿la música deja hablar a la voz?", "",
         "Referencias medidas en CuriosaMente (Etapa 2): cama 14-27 dB bajo la voz; casi sin energía en 2-5 kHz; nivel fijo por bloques, sin ducking.",
         f"Energía del acompañamiento en 2-5 kHz respecto de su total: **{brillo:.1f} dB** (más negativo = más grave, menos compite).", "",
         "| Ancla | Inicio | Voz − acomp. (total) | Voz − acomp. (2-5 kHz, mediana) | 2-5 kHz, percentil 10 |", "|---|---|---|---|---|"]
    L += [f"| {f['ancla']} | {f['ini']} s | {f['margen_total_db']} dB | {f['margen_2_5k_db']} dB | {f['peor_2_5k_db']} dB |" for f in filas]
    L += ["", f"## Palabras con el acompañamiento a < 12 dB de la voz en 2-5 kHz ({len(choques)})", ""]
    L += [f"- {c['t']:.2f} s «{c['palabra']}»: {c['margen_2_5k_db']} dB" for c in choques] or ["- ninguna"]
    L += ["", "## Carácter de los SFX (¿pertenecen al mundo?)", "",
          "Medir que no tapan la voz no basta: un sonido tonal y brillante (campanita, pop, chirrido) puede romper la atmósfera.", "",
          "| SFX | Veces | Centroide | Tipo | Alerta |", "|---|---|---|---|---|"]
    L += [f"| {c['sfx']} | {c['veces']} | {c['centroide_hz']} Hz | {'tonal' if c['tonal'] else 'ruido/textura'} | {c['alerta']} |" for c in car] or ["| — | | | | |"]
    open(os.path.join(sal, "sonido.md"), "w", encoding="utf-8").write("\n".join(L) + "\n")
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("proyecto"); ap.add_argument("--salida"); ap.add_argument("--sin-imagen", action="store_true")
    a = ap.parse_args()
    proy = os.path.abspath(a.proyecto); sal = os.path.abspath(a.salida or os.path.join(proy, "revision"))
    os.makedirs(sal, exist_ok=True)
    T = json.load(open(os.path.join(proy, "escena/tiempos.json")))
    pal = json.load(open(os.path.join(proy, "escena/palabras_final.json"), encoding="utf-8"))
    trs = tramos(T, pal)
    json.dump(trs, open(os.path.join(sal, "tramos.json"), "w"), ensure_ascii=False, indent=1)
    intencion(trs, sal)
    n = 0 if a.sin_imagen else guion_grafico(proy, trs, sal)
    r = sonido(proy, trs, pal, sal)
    print(f"ok: {len(trs)} tramos · {n} hojas de guion gráfico · {len(r['choques'])} palabras con choque en 2-5 kHz · en {sal}")


if __name__ == "__main__":
    main()
