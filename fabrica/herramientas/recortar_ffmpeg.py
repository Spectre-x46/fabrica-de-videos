#!/usr/bin/env python3
"""Quita el fondo con isnet (el mismo modelo que recortar.py) sin PIL: lee y escribe imágenes con ImageMagick y ffmpeg.

Uso: .venv-whisper/bin/python -I recortar_ffmpeg.py <entrada.jpg> <salida.png>
Por qué existe (06-11-2026, gotita del ep. 003): ningún entorno tiene a la vez onnxruntime y PIL (.venv-whisper tiene
onnxruntime; .venv-analisis, PIL), y el `convert` de este PC no acepta `-alpha`. Recorta al contenido con 12 px de margen.
"""
import os
import subprocess
import sys

import numpy as np
import onnxruntime as ort

MODELO = os.path.expanduser("~/.rembg/models/isnet-general-use/isnet-general-use.onnx")


def main(ent, sal):
    w, h = map(int, subprocess.run(["identify", "-format", "%w %h", ent], capture_output=True, text=True, check=True).stdout.split())
    raw = subprocess.run(["convert", ent, "-resize", "1024x1024!", "-depth", "8", "rgb:-"], capture_output=True, check=True).stdout
    x = np.frombuffer(raw, np.uint8).reshape(1024, 1024, 3).astype(np.float32) / 255.0 - 0.5   # normalización de rembg para isnet
    s = ort.InferenceSession(MODELO, providers=["CPUExecutionProvider"])
    pred = s.run(None, {s.get_inputs()[0].name: x.transpose(2, 0, 1)[None]})[0][0, 0]
    pred = ((pred - pred.min()) / (pred.max() - pred.min() + 1e-8) * 255).astype(np.uint8)
    big = subprocess.run(["ffmpeg", "-v", "error", "-f", "rawvideo", "-pix_fmt", "gray", "-s", "1024x1024", "-i", "-",
                          "-vf", f"scale={w}:{h}:flags=lanczos", "-f", "rawvideo", "-pix_fmt", "gray", "-"],
                         input=pred.tobytes(), capture_output=True, check=True).stdout
    m = np.frombuffer(big, np.uint8).reshape(h, w)
    mascara = sal + ".mask.png"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "gray", "-s", f"{w}x{h}", "-i", "-", mascara], input=m.tobytes(), check=True)
    ys, xs = np.where(m > 24); mg = 12
    x0, y0 = max(0, xs.min() - mg), max(0, ys.min() - mg)
    x1, y1 = min(w, xs.max() + mg), min(h, ys.max() + mg)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", ent, "-i", mascara, "-filter_complex",
                    f"[0:v]format=rgb24[c];[1:v]format=gray[a];[c][a]alphamerge,crop={x1 - x0}:{y1 - y0}:{x0}:{y0}",
                    "-frames:v", "1", "-pix_fmt", "rgba", sal], check=True)
    os.remove(mascara)
    print("ok", sal, x1 - x0, y1 - y0)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
