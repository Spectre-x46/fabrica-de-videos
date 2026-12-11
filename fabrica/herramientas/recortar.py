#!/usr/bin/env python3
"""Quita el fondo con el modelo local isnet-general-use (~/.rembg/models, el de rembg) usando onnxruntime, sin instalar rembg.
Uso: <python con onnxruntime> -I recortar.py <entrada.jpg> <salida.png>
Recorta además al contenido (con margen) para que la capa no arrastre área vacía."""
import os, sys
import numpy as np
import onnxruntime as ort
from PIL import Image

MODELO = os.path.expanduser("~/.rembg/models/isnet-general-use/isnet-general-use.onnx")

def main(ent, sal):
    im = Image.open(ent).convert("RGB")
    s = ort.InferenceSession(MODELO, providers=["CPUExecutionProvider"])
    x = np.asarray(im.resize((1024, 1024), Image.LANCZOS), dtype=np.float32) / 255.0
    x = (x - 0.5) / 1.0                                   # normalización de rembg para isnet
    x = x.transpose(2, 0, 1)[None]
    pred = s.run(None, {s.get_inputs()[0].name: x})[0][0, 0]
    pred = (pred - pred.min()) / (pred.max() - pred.min() + 1e-8)
    alfa = Image.fromarray((pred * 255).astype(np.uint8)).resize(im.size, Image.LANCZOS)
    rgba = im.copy(); rgba.putalpha(alfa)
    caja = alfa.point(lambda v: 255 if v > 24 else 0).getbbox()
    if caja:
        m = 12; caja = (max(0, caja[0] - m), max(0, caja[1] - m), min(im.width, caja[2] + m), min(im.height, caja[3] + m))
        rgba = rgba.crop(caja)
    rgba.save(sal); print("ok", sal, rgba.size)

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
