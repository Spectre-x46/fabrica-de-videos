#!/usr/bin/env python3
"""Palabras con tiempos (faster-whisper local, sin costo) para analizar una locución.

Uso: <venv-whisper>/bin/python -I palabras_whisper.py <audio> <salida.json> [--lang es]
Salida: lista de {p, ini, fin} (el mismo formato que escribe cronometrar_locucion.py --transcribir), entrada de
analizar_locucion.py y medir_locucion.py. Acepta cualquier audio o video que ffmpeg lea.
"""
import argparse, json, os, subprocess, tempfile, wave
import numpy as np


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("audio"); ap.add_argument("salida"); ap.add_argument("--lang", default="es")
    a = ap.parse_args()
    from faster_whisper import WhisperModel
    with tempfile.TemporaryDirectory() as d:
        t = os.path.join(d, "v.wav")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", a.audio, "-ac", "1", "-ar", "16000", t], check=True)
        with wave.open(t) as w:
            x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
    m = WhisperModel("large-v3-turbo", device="cpu", compute_type="int8")
    segs, _ = m.transcribe(x, language=a.lang, word_timestamps=True, beam_size=5, vad_filter=False)
    w = [{"p": p.word.strip(), "ini": round(p.start, 3), "fin": round(p.end, 3)} for s in segs for p in s.words]
    json.dump(w, open(a.salida, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    print(f"{a.salida}: {len(w)} palabras")


if __name__ == "__main__":
    main()
