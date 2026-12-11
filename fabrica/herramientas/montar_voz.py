#!/usr/bin/env python3
"""Monta una voz nueva a partir de tramos de una voz ya grabada (verticales sin gastar locución).

Uso: python3 -I montar_voz.py <voz.wav> <voz.palabras.json> <tramos.json> <salida.wav>
tramos.json: [{"desde": "Año", "hasta": "tuyo", "buscar_desde": 0, "pausa": 0.3}, …]
  desde/hasta: primeras/últimas palabras del tramo tal como las transcribió Whisper (se buscan en orden, sin tildes ni
  puntuación); buscar_desde: segundo desde el que buscar; pausa: silencio después del tramo (s).
  También acepta {"ini": s, "fin": s} directos.
Escribe <salida>.wav (48 kHz) y <salida>.palabras.json con las palabras re-temporizadas, para subtítulos y anclas.
Cada tramo lleva fundidos de 15 ms en los bordes para que el corte no chasquee.
"""
import json, re, subprocess, sys, unicodedata
import numpy as np

voz, pal, tram, sal = sys.argv[1:5]
W = json.load(open(pal, encoding="utf-8")); T = json.load(open(tram, encoding="utf-8"))
n = lambda s: re.sub(r"[^a-z0-9ñ]", "", "".join(c for c in unicodedata.normalize("NFD", s.lower()) if unicodedata.category(c) != "Mn"))
SR = 48000
x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", voz, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32)

def buscar(frase, desde, ultima=False):
    f = [n(p) for p in frase.split()]
    for k in range(len(W) - len(f) + 1):
        if W[k]["ini"] >= desde - 0.01 and [n(W[k + m]["p"]) for m in range(len(f))] == f:
            return k + len(f) - 1 if ultima else k
    sys.exit(f"no encontré «{frase}» desde {desde}s")

partes, nuevas, t = [], [], 0.0
for tr in T:
    if "ini" in tr: a, b = tr["ini"], tr["fin"]; i0 = i1 = None
    else:
        i0 = buscar(tr["desde"], tr.get("buscar_desde", 0)); i1 = buscar(tr["hasta"], W[i0]["ini"], ultima=True)
        a, b = max(0, W[i0]["ini"] - tr.get("antes", 0.04)), W[i1]["fin"] + tr.get("despues", 0.12)
    seg = x[int(a * SR):int(b * SR)].copy(); fx = int(0.015 * SR)
    seg[:fx] *= np.linspace(0, 1, fx); seg[-fx:] *= np.linspace(1, 0, fx)
    for w in W:
        if w["ini"] >= a - 0.01 and w["fin"] <= b + 0.05: nuevas.append({"p": w["p"], "ini": round(w["ini"] - a + t, 3), "fin": round(w["fin"] - a + t, 3)})
    pausa = np.zeros(int(tr.get("pausa", 0.3) * SR), np.float32)
    partes += [seg, pausa]; t += len(seg) / SR + len(pausa) / SR
y = np.concatenate(partes)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-ac", "2", "-c:a", "pcm_s24le", sal], input=y.tobytes(), check=True)
json.dump(nuevas, open(sal.rsplit(".", 1)[0] + ".palabras.json", "w"), ensure_ascii=False, indent=0)
print(f"ok {sal}: {t:.2f} s, {len(T)} tramos, {len(nuevas)} palabras")
