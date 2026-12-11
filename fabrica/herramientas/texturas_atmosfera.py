#!/usr/bin/env python3
"""Texturas atmosféricas hechas por código (sin IA): niebla y grano, ambas repetibles en mosaico.
Uso: python3 -I texturas_atmosfera.py <carpeta_salida>"""
import sys, os
import numpy as np
from PIL import Image

def ruido_suave(h, w, semilla, corte=6.0):
    """Ruido de baja frecuencia periódico en ambos ejes (filtrado en frecuencia): se repite en mosaico sin costuras."""
    rng = np.random.default_rng(semilla)
    f = np.fft.fft2(rng.normal(size=(h, w)))
    fy = np.fft.fftfreq(h)[:, None] * h; fx = np.fft.fftfreq(w)[None, :] * w / (w / h)
    r = np.real(np.fft.ifft2(f * np.exp(-(fx**2 + fy**2) / (2 * corte**2))))
    r -= r.min(); return r / r.max()

def main(out):
    os.makedirs(out, exist_ok=True)
    for n, semilla in (("niebla_a", 1), ("niebla_b", 2)):
        r = ruido_suave(540, 1920, semilla)
        alfa = np.clip((r - 0.4) * 2.0, 0, 1) ** 1.4
        v = np.sin(np.linspace(0, np.pi, r.shape[0]))[:, None] ** 1.5   # se desvanece arriba y abajo
        alfa = alfa * v
        rgba = np.dstack([np.full_like(r, 235), np.full_like(r, 228), np.full_like(r, 215), alfa * 255]).astype(np.uint8)
        Image.fromarray(rgba, "RGBA").save(f"{out}/{n}.png", optimize=True)
    g = (np.random.default_rng(7).normal(128, 40, (512, 512))).clip(0, 255).astype(np.uint8)
    Image.fromarray(g, "L").save(f"{out}/grano.png", optimize=True)
    print("ok", sorted(os.listdir(out)))

if __name__ == "__main__":
    main(sys.argv[1])
