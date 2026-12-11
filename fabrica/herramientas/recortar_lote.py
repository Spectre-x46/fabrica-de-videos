#!/usr/bin/env python3
"""Recorta en lote los recursos aislados (fondo gris #D9D9D9) con recortar.py (isnet local) y, si se pide, separa una imagen con
varios sujetos en una capa por sujeto (componentes conexos del alfa, de izquierda a derecha).

Uso: <python de .venv-whisper> -I recortar_lote.py <dir_entrada> <dir_salida> nombre[:N] [nombre[:N] …] [--pil RUTA]
  nombre      → <dir_salida>/nombre.png
  nombre:N    → además <dir_salida>/nombre_1.png … nombre_N.png (los N componentes más grandes, ordenados de izquierda a derecha)
--pil agrega al sys.path el Pillow del sistema si el entorno no lo tiene (p. ej. /usr/lib/python3/dist-packages).
"""
import argparse, os, sys

ap = argparse.ArgumentParser()
ap.add_argument("ent"); ap.add_argument("sal"); ap.add_argument("nombres", nargs="+"); ap.add_argument("--pil")
a = ap.parse_args()
if a.pil: sys.path.append(a.pil)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image
import recortar

os.makedirs(a.sal, exist_ok=True)
for n in a.nombres:
    nombre, _, k = n.partition(":")
    ent = os.path.join(a.ent, nombre + ".jpg"); sal = os.path.join(a.sal, nombre + ".png")
    if not os.path.exists(ent): print("FALTA", ent); continue
    if not os.path.exists(sal): recortar.main(ent, sal)
    if not k: continue
    im = Image.open(sal); al = np.asarray(im)[..., 3] > 40
    # componentes conexos por inundación (4-vecinos) sobre una versión reducida, para que sea rápido
    f = 4; peq = al[::f, ::f]; H, W = peq.shape; etq = np.zeros((H, W), int); n_et = 0; tam = {}
    for y in range(H):
        for x in range(W):
            if peq[y, x] and not etq[y, x]:
                n_et += 1; pila = [(y, x)]; etq[y, x] = n_et; c = 0
                while pila:
                    yy, xx = pila.pop(); c += 1
                    for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                        y2, x2 = yy + dy, xx + dx
                        if 0 <= y2 < H and 0 <= x2 < W and peq[y2, x2] and not etq[y2, x2]:
                            etq[y2, x2] = n_et; pila.append((y2, x2))
                tam[n_et] = c
    mayores = sorted(tam, key=tam.get, reverse=True)[: int(k)]
    cajas = []
    for e in mayores:
        ys, xs = np.where(etq == e); cajas.append((xs.min() * f, ys.min() * f, (xs.max() + 1) * f, (ys.max() + 1) * f, e))
    cajas.sort()
    arr = np.asarray(im).copy()
    for i, (x0, y0, x1, y1, e) in enumerate(cajas, 1):
        m = 10; x0, y0, x1, y1 = max(0, x0 - m), max(0, y0 - m), min(im.width, x1 + m), min(im.height, y1 + m)
        # solo el alfa de este componente (dilatado un poco), para que no entren trozos de los vecinos
        mask = np.kron(etq == e, np.ones((f, f), bool))[: im.height, : im.width]
        from PIL import ImageFilter
        mimg = Image.fromarray((mask * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(9))
        pieza = arr.copy(); pieza[..., 3] = np.minimum(pieza[..., 3], np.asarray(mimg))
        Image.fromarray(pieza).crop((x0, y0, x1, y1)).save(os.path.join(a.sal, f"{nombre}_{i}.png"))
        print("  pieza", f"{nombre}_{i}.png", (x1 - x0, y1 - y0))
