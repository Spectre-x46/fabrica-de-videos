#!/usr/bin/env python3
"""Transcripción de la narración de un video público de YouTube con la API oficial de Gemini (audio; imagen a fps bajo).

Uso: venv/bin/python -I gemini_transcribir.py <video_id> <salida.tsv> [--fps 0.2] [--model gemini-3.8-flash]
Salida: TSV `M:SS.s<TAB>texto` (mismo formato que los subtítulos capturados) + cabecera con origen = "transcripción de modelo".
Sirve para medir palabras por minuto cuando no se pueden capturar los subtítulos reales. Calibración: ver 99-registro/estado.md.
"""
import argparse, json, os, re, sys, time

PROMPT = """Transcribe literalmente TODO lo que dice la narración de este video, en su idioma original, con una marca de tiempo
MM:SS al inicio de cada oración o cada ~8 segundos. No resumas, no traduzcas, no omitas frases. No describas la imagen.
Formato de salida, una línea por fragmento, sin nada más:
MM:SS<TAB>texto
Si hay texto cantado, transcríbelo igual. Si una parte no tiene voz, escribe MM:SS<TAB>[sin voz]."""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("video_id"); ap.add_argument("out")
    ap.add_argument("--fps", type=float, default=0.2)
    ap.add_argument("--model", default="gemini-3.8-flash")
    ap.add_argument("--archivo", default=None, help="archivo local aportado por el usuario (se sube por Files API y se borra al terminar) en vez de la URL de YouTube")
    a = ap.parse_args()
    env_path = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), ".env")
    for line in open(env_path, encoding="utf-8"):
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            k, v = line.split("=", 1); os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))
    from google import genai
    from google.genai import types
    client = genai.Client(http_options=types.HttpOptions(timeout=600000, retry_options=types.HttpRetryOptions(attempts=1)))  # sin reintentos silenciosos: un 429 de cuota debe verse
    url = f"https://www.youtube.com/watch?v={a.video_id}"
    subido = None
    if a.archivo:  # vía local: no usa la cuota de video de YouTube por URL
        subido = client.files.upload(file=a.archivo)
        while str(getattr(subido, "state", "")).endswith("PROCESSING"):
            time.sleep(3); subido = client.files.get(name=subido.name)
        fuente = {"type": "audio", "uri": subido.uri, "mime_type": subido.mime_type}
    else:
        fuente = {"type": "video", "uri": url, "processing": {"type": "static", "fps": a.fps}}
    espera = 65  # el límite por minuto se libera en ~60 s; esperar menos gasta peticiones del cupo diario
    for intento in range(2):
        try:
            t0 = time.time()
            inter = client.interactions.create(model=a.model, input=[
                fuente,
                {"type": "text", "text": PROMPT}])
            break
        except Exception as e:
            print(f"intento {intento + 1}: {str(e)[:200]}", file=sys.stderr)
            if "RESOURCE_EXHAUSTED" in str(e) or "quota" in str(e).lower():
                sys.exit("CUOTA AGOTADA para " + a.model)
            if intento == 1: raise
            time.sleep(espera); espera *= 2
    if subido is not None:
        try: client.files.delete(name=subido.name)
        except Exception: pass
    lines = []
    for raw in inter.output_text.splitlines():
        m = re.match(r"\s*(\d{1,2}):(\d{2})(?:[.,](\d))?\s*[\t|:\-–]+\s*(.+)", raw)
        if m:
            t = int(m.group(1)) * 60 + int(m.group(2)) + (int(m.group(3)) / 10 if m.group(3) else 0)
            lines.append(f"{int(t // 60)}:{t % 60:04.1f}\t{m.group(4).strip()}")
    with open(a.out, "w", encoding="utf-8") as f:
        f.write(f"# {a.video_id} | pista: transcripción de modelo ({a.model}, fps {a.fps}) | {time.strftime('%Y-%m-%d')} | fuente: API de Gemini sobre {'el audio del archivo local aportado por el usuario' if a.archivo else 'el audio del video público'}; NO son los subtítulos del canal\n")
        f.write("\n".join(lines) + "\n")
    palabras = sum(len(l.split("\t", 1)[1].split()) for l in lines if "[sin voz]" not in l)
    print("guardado", a.out, "| líneas", len(lines), "| palabras", palabras, "|", round(time.time() - t0), "s |", str(getattr(inter, "usage", ""))[:120])


if __name__ == "__main__":
    main()
