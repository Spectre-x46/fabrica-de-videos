#!/usr/bin/env python3
"""Transcripción local (sin API, sin cuota) con faster-whisper sobre un audio/video aportado por el usuario.

Uso: venv-whisper/bin/python -I transcribir_local.py <audio.wav (mono 16 kHz, 16 bit)> <salida.tsv> [--model large-v3-turbo] [--lang es|en|auto] [--hilos 8]
Salida: TSV `M:SS.s<TAB>texto` (mismo formato que los subtítulos capturados) con cabecera "transcripción local (Whisper)".
El modelo se descarga una vez desde huggingface.co/Systran (o mobiuslabs para turbo) a ~/.cache/huggingface.
"""
import argparse, os, time, wave
import numpy as np
from faster_whisper import WhisperModel

ap = argparse.ArgumentParser()
ap.add_argument("entrada"); ap.add_argument("salida")
ap.add_argument("--model", default="large-v3-turbo"); ap.add_argument("--lang", default="auto"); ap.add_argument("--hilos", type=int, default=8); ap.add_argument("--sin-vad", action="store_true", help="desactiva el filtro de voz (útil para canto)")
a = ap.parse_args()
t0 = time.time()
m = WhisperModel(a.model, device="cpu", compute_type="int8", cpu_threads=a.hilos)
with wave.open(a.entrada) as w:  # se pasa el audio ya decodificado: la versión de PyAV instalada no es compatible con faster-whisper 1.2.1
    assert w.getframerate() == 16000 and w.getnchannels() == 1, "convertir antes: ffmpeg -i video.mp4 -vn -ac 1 -ar 16000 audio.wav"
    audio = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
segs, info = m.transcribe(audio, language=None if a.lang == "auto" else a.lang, vad_filter=not a.sin_vad, beam_size=5)
lineas, palabras = [], 0
for s in segs:
    txt = s.text.strip()
    if not txt: continue
    palabras += len(txt.split())
    lineas.append(f"{int(s.start // 60)}:{s.start % 60:04.1f}\t{txt}")
os.makedirs(os.path.dirname(os.path.abspath(a.salida)), exist_ok=True)
with open(a.salida, "w", encoding="utf-8") as f:
    f.write(f"# {os.path.basename(a.entrada)} | pista: transcripción local (Whisper {a.model}, idioma {info.language} p={info.language_probability:.2f}) | {time.strftime('%Y-%m-%d')} | archivo aportado por el usuario; NO son los subtítulos del canal\n")
    f.write("\n".join(lineas) + "\n")
print(f"guardado {a.salida} | {len(lineas)} líneas | {palabras} palabras | idioma {info.language} | {time.time() - t0:.0f} s")
