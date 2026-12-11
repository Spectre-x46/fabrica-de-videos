#!/usr/bin/env python3
"""Escucha a ciegas por párrafo entre varias tomas completas de la misma locución (elegir el acento chileno).

Uso: python3 -I escucha_tomas.py <salida/> <toma_a/voz.wav> <toma_b/voz.wav> [...] [--semilla N]
Cada toma es la salida de voz_dirigida.py (con su .segmentos.json al lado), generada igual: mismo guion, clon y modelo.
Escribe <salida>/P1-X.mp3, P1-Y.mp3… igualadas a −16 LUFS, con las letras sorteadas en cada párrafo; LEEME.txt con el
comienzo de cada párrafo; y ../clave-NO-ABRIR.txt fuera de la carpeta de escucha.
Si Felipe elige la misma toma en los primeros párrafos y pide usarla entera, se usa entera, pero los párrafos no oídos
se marcan como tales (README de pruebas, E8). La voz elegida se copia como voz-N.wav con sus .segmentos.json.
"""
import argparse
import json
import random
import subprocess
from pathlib import Path

LETRAS = "XYZW"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("salida"); ap.add_argument("tomas", nargs="+")
    ap.add_argument("--semilla", type=int, default=20261106)
    a = ap.parse_args()
    if not 2 <= len(a.tomas) <= len(LETRAS):
        ap.error("entre 2 y 4 tomas")
    rnd = random.Random(a.semilla)
    segs = [json.loads(Path(t).with_suffix(".segmentos.json").read_text()) for t in a.tomas]
    if len({len(s) for s in segs}) != 1:
        ap.error("las tomas no tienen los mismos párrafos")
    salida = Path(a.salida); salida.mkdir(parents=True, exist_ok=True)
    clave, lista = [], []
    for n, grupo in enumerate(zip(*segs), start=1):
        orden = list(range(len(a.tomas))); rnd.shuffle(orden)
        for letra, k in zip(LETRAS, orden):
            s = grupo[k]
            subprocess.run(["ffmpeg", "-v", "error", "-nostdin", "-y", "-ss", str(s["ini"]), "-to", str(s["fin"]), "-i", a.tomas[k],
                            "-af", "loudnorm=I=-16:TP=-1.5", "-b:a", "160k", str(salida / f"P{n}-{letra}.mp3")], check=True)
            clave.append(f"P{n}-{letra} = {a.tomas[k]}")
        lista.append(f"P{n}: {grupo[0]['texto'][:70]}…")
    (salida.parent / "clave-NO-ABRIR.txt").write_text("\n".join(clave) + "\n")
    (salida / "LEEME.txt").write_text("Escucha a ciegas por párrafo: en cada P, ¿cuál suena más chilena y más a ti? Si ninguna, «ninguna».\n\n"
                                      + "\n".join(lista) + "\n")
    print(json.dumps(dict(ok=True, parrafos=len(lista), carpeta=str(salida)), ensure_ascii=False))


if __name__ == "__main__":
    main()
