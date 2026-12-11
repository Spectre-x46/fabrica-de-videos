#!/usr/bin/env python3
"""Hoja de contacto de los fotogramas de un archivo local: <dir>/frames/tNNNN.jpg -> <dir>/hoja.jpg (6 columnas, 300 px, marca MM:SS)."""
import sys, os, glob
from PIL import Image, ImageDraw
d = sys.argv[1]; cols = int(sys.argv[2]) if len(sys.argv) > 2 else 6; w = int(sys.argv[3]) if len(sys.argv) > 3 else 300
fs = sorted(glob.glob(os.path.join(d, "frames", "t*.jpg")))
ims = [Image.open(f).convert("RGB") for f in fs]
h = int(ims[0].height * w / ims[0].width)
rows = (len(ims) + cols - 1) // cols
sheet = Image.new("RGB", (cols * w, rows * h), "black"); dr = ImageDraw.Draw(sheet)
for i, (f, im) in enumerate(zip(fs, ims)):
    x, y = (i % cols) * w, (i // cols) * h
    sheet.paste(im.resize((w, h)), (x, y))
    t = int(os.path.basename(f)[1:5]); lab = f"{t // 60}:{t % 60:02d}"
    dr.rectangle([x, y, x + 46, y + 14], fill="black"); dr.text((x + 3, y + 1), lab, fill="yellow")
sheet.save(os.path.join(d, "hoja.jpg"), quality=80)
print(os.path.join(d, "hoja.jpg"), len(ims), sheet.size)
