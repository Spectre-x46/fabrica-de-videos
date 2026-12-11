#!/usr/bin/env python3
"""Hojas de revisión: un fotograma poco después de cada ancla de la voz, para mirar el video entero de una pasada.

Uso: python3 -I hoja_anclas.py <produccion/> <video.mp4> <carpeta_salida> [--tras 0.6] [--cada-segundo 60-76] [--columnas 4]
Escribe <carpeta_salida>/hoja1.jpg, hoja2.jpg… (20 fotogramas por hoja, rotulados con el ancla y el segundo).
--cada-segundo agrega un fotograma por segundo en un tramo que el usuario señaló (p. ej. «entre 1:00 y 1:15»).
Qué mirar en cada fotograma (skill produccion-audiovisual § Revisión antes de mostrar): lo que la voz nombra o explica
¿se ve pasar?; textos enteros y legibles; nada fuera de su escena; cada ancla en su palabra.
"""
import argparse
import json
import subprocess
import tempfile
from pathlib import Path


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("produccion"); ap.add_argument("video"); ap.add_argument("salida")
    ap.add_argument("--tras", type=float, default=0.6)
    ap.add_argument("--cada-segundo")
    ap.add_argument("--columnas", type=int, default=4)
    a = ap.parse_args()
    T = json.loads((Path(a.produccion) / "tiempos.json").read_text())
    puntos = [(t + a.tras, k) for k, t in T["anclas"].items()]
    if a.cada_segundo:
        ini, fin = (int(x) for x in a.cada_segundo.split("-"))
        puntos += [(float(s), f"t{s}") for s in range(ini, fin + 1)]
    puntos.sort()
    salida = Path(a.salida); salida.mkdir(parents=True, exist_ok=True)
    por_hoja = a.columnas * 5
    with tempfile.TemporaryDirectory(dir=salida) as tmp:
        for i, (s, k) in enumerate(puntos):
            rotulo = f"{k} {int(s // 60)}\\:{s % 60:04.1f}"
            subprocess.run(["ffmpeg", "-v", "error", "-nostdin", "-y", "-ss", f"{s:.2f}", "-i", a.video, "-frames:v", "1", "-vf",
                            f"scale=480:-1,drawtext=text='{rotulo}':x=6:y=6:fontsize=20:fontcolor=yellow:box=1:boxcolor=black@0.6",
                            f"{tmp}/f{i:04d}.jpg"], check=True)
        hojas = []
        for h in range(0, len(puntos), por_hoja):
            n = len(hojas) + 1
            lista = Path(tmp) / f"l{n}.txt"
            lista.write_text("".join(f"file 'f{i:04d}.jpg'\n" for i in range(h, min(h + por_hoja, len(puntos)))))
            subprocess.run(["ffmpeg", "-v", "error", "-nostdin", "-y", "-f", "concat", "-safe", "0", "-i", str(lista),
                            "-vf", f"tile={a.columnas}x5", "-frames:v", "1", str(salida / f"hoja{n}.jpg")], check=True)
            hojas.append(str(salida / f"hoja{n}.jpg"))
    print(json.dumps(dict(ok=True, fotogramas=len(puntos), hojas=hojas), ensure_ascii=False))


if __name__ == "__main__":
    main()
