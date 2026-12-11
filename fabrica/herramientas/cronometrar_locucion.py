#!/usr/bin/env python3
"""Cronometra una locución generada con voz_dirigida.py, por escena, y (opcional) comprueba lo que se oye con Whisper.

Uso: <venv-whisper>/bin/python -I cronometrar_locucion.py <guion-locucion.md> <voz.wav> [--transcribir] [--salida informe.md]
                                                            [--mp3 escucha.mp3 --titulo "…"]
- Las escenas son los encabezados `## ` del guion de locución; las frases son las líneas `{intención} …` (mismo orden que
  <voz>.segmentos.json, que escribe voz_dirigida.py).
- Por escena: inicio, duración real (incluye la pausa de diseño final), palabras y palabras/min.
- --transcribir: faster-whisper local (sin costo) → <voz>.palabras.json y lista de frases donde lo oído difiere de lo
  escrito (palabras perdidas, cambiadas o inventadas por el TTS; nombres propios mal dichos). Es un aviso: decide el oído.
- --mp3: MP3 para escuchar, con un capítulo por escena y −1 dB de margen (sin otro procesamiento de la voz).
"""
import argparse, difflib, json, os, re, sys, unicodedata


def norm(p):
    p = unicodedata.normalize("NFD", p.lower())
    return re.sub(r"[^a-z0-9ñ ]", "", "".join(c for c in p if unicodedata.category(c) != "Mn" or c == "̃"))


def escenas(md):
    out, actual = [], None
    for l in open(md, encoding="utf-8"):
        if l.startswith("## "):
            actual = dict(nombre=l[3:].strip(), frases=[]); out.append(actual)
        elif re.match(r"\s*\{[\w>]+\}", l) and actual is not None:
            actual["frases"].append(l)
    return out


def mmss(s):
    return f"{int(s // 60)}:{s % 60:04.1f}"


def transcribir(wav):
    import numpy as np, subprocess, tempfile, wave
    from faster_whisper import WhisperModel
    with tempfile.TemporaryDirectory() as d:
        t = os.path.join(d, "v.wav")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", wav, "-ac", "1", "-ar", "16000", t], check=True)
        with wave.open(t) as w:
            x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
    m = WhisperModel("large-v3-turbo", device="cpu", compute_type="int8")
    segs, _ = m.transcribe(x, language="es", word_timestamps=True, beam_size=5, vad_filter=False)
    return [{"p": w.word.strip(), "ini": round(w.start, 3), "fin": round(w.end, 3)} for s in segs for w in s.words]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("guion"); ap.add_argument("voz")
    ap.add_argument("--transcribir", action="store_true"); ap.add_argument("--salida")
    ap.add_argument("--mp3"); ap.add_argument("--titulo", default="Escucha provisional")
    a = ap.parse_args()
    segs = json.load(open(a.voz.rsplit(".", 1)[0] + ".segmentos.json", encoding="utf-8"))
    esc = escenas(a.guion)
    if sum(len(e["frases"]) for e in esc) != len(segs):
        sys.exit("el guion y <voz>.segmentos.json no tienen las mismas frases: ¿se regeneró la voz?")
    total = segs[-1]["fin"]
    L = [f"Voz: `{os.path.basename(a.voz)}` · duración total **{mmss(total)}** ({total:.1f} s) · {len(segs)} frases", "",
         "| Escena | Inicio | Duración | Palabras | Palabras/min |", "|---|---|---|---|---|"]
    i = 0
    for k, e in enumerate(esc):
        n = len(e["frases"]); s0, s1 = segs[i], segs[i + n - 1]
        fin = segs[i + n]["ini"] if i + n < len(segs) else total
        pal = sum(len(s["texto"].split()) for s in segs[i:i + n]); dur = fin - s0["ini"]
        L.append(f"| {e['nombre']} | {mmss(s0['ini'])} | {dur:.1f} s | {pal} | {pal / dur * 60:.0f} |")
        e["ini"], e["i"] = s0["ini"], i; i += n
    pal = sum(len(s["texto"].split()) for s in segs)
    L.append(f"| **Total** | | **{total:.1f} s** | **{pal}** | **{pal / total * 60:.0f}** |")
    if a.transcribir:
        w = transcribir(a.voz)
        json.dump(w, open(a.voz.rsplit(".", 1)[0] + ".palabras.json", "w", encoding="utf-8"), ensure_ascii=False, indent=0)
        L += ["", "**Lo que se oye frente a lo escrito** (Whisper; similitud < 0,9). Los números y nombres propios",
              "suelen diferir solo en la escritura: escuchar antes de corregir.", ""]
        dif = 0
        for s in segs:
            oido = " ".join(x["p"] for x in w if s["ini"] - 0.15 <= (x["ini"] + x["fin"]) / 2 <= s["fin"] + 0.15)
            r = difflib.SequenceMatcher(None, norm(s["texto"]).split(), norm(oido).split()).ratio()
            if r < 0.9:
                dif += 1
                L.append(f"- [{mmss(s['ini'])}] ({r:.2f}) escrito: «{s['texto']}» · oído: «{oido}»")
        if not dif: L.append("- Sin diferencias.")
    if a.mp3:
        import subprocess, tempfile
        m = [";FFMETADATA1", "title=" + a.titulo, ""]
        for k, e in enumerate(esc):
            fin = esc[k + 1]["ini"] if k + 1 < len(esc) else total + 1
            m += ["[CHAPTER]", "TIMEBASE=1/1000", f"START={int(e['ini'] * 1000)}", f"END={int(fin * 1000)}", "title=" + e["nombre"], ""]
        with tempfile.NamedTemporaryFile("w", suffix=".txt", encoding="utf-8", delete=False) as h:
            h.write("\n".join(m))
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", a.voz, "-i", h.name, "-map_metadata", "1", "-map_chapters", "1",
                        "-af", "volume=-1dB", "-ar", "44100", "-b:a", "160k", "-id3v2_version", "3", a.mp3], check=True)
        os.unlink(h.name); print(f"mp3 con {len(esc)} capítulos: {a.mp3}", file=sys.stderr)
    txt = "\n".join(L)
    if a.salida: open(a.salida, "w", encoding="utf-8").write(txt + "\n")
    print(txt)


if __name__ == "__main__":
    main()
