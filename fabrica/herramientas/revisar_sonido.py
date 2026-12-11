#!/usr/bin/env python3
"""Revisa el plan de sonido contra las anclas: efectos sin ancla, momentos mudos y efectos encimados.

Uso: python3 -I fabrica/herramientas/revisar_sonido.py <produccion/> [--sonido sonido.json] [--ventana 0.4] [--choque 0.08]

Idea tomada de la autocrítica de la skill real-sfx (Clipwing, analizada el 09-11-2026): un momento planeado que queda mudo,
o un sonido que no corresponde a ningún momento, son los errores más frecuentes al poner efectos. Aquí se mide contra nuestras anclas
(cada evento visual atado a una palabra de la voz, en tiempos.json).
- ERROR: un efecto cuya ancla no existe en tiempos.json (mezclar_escena.py fallaría) o un archivo de efecto que no existe.
- AVISO: un ancla sin ningún efecto a ±ventana segundos (momento mudo). No todo momento necesita sonido: se revisa y se decide.
- AVISO: dos efectos a menos de --choque segundos (se tapan entre sí).
Código de salida: 0 sin errores, 1 con errores. Los avisos no cambian el código.
"""

import argparse
import json
import math
import re
import sys
from pathlib import Path


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("produccion")
    ap.add_argument("--sonido", default="sonido.json")
    ap.add_argument("--ventana", type=float, default=0.4)
    ap.add_argument("--choque", type=float, default=0.08)
    a = ap.parse_args()
    P = Path(a.produccion)
    T = json.loads((P / "tiempos.json").read_text(encoding="utf-8"))["anclas"]
    S = json.loads((P / a.sonido).read_text(encoding="utf-8"))
    nombres = {}
    if (P / "anclas.json").exists():
        nombres = {x["id"]: x.get("dice", "") for x in json.loads((P / "anclas.json").read_text(encoding="utf-8"))}

    errores, efectos = [], []
    for s in S.get("sfx", []):
        x = s.get("ancla")
        if isinstance(x, (int, float)) and math.isfinite(x):
            t = float(x)
        else:
            m = re.fullmatch(r"([\w]+)([+-][\d.]+)?", str(x))
            if not m or m.group(1) not in T:
                errores.append(f"efecto `{s.get('archivo')}` con ancla desconocida `{x}`")
                continue
            t = T[m.group(1)] + (float(m.group(2)) if m.group(2) else 0)
        t += s.get("desfase", 0)
        if not (P / s.get("archivo", "")).exists() and not (P / "sonido" / s.get("archivo", "")).exists():
            errores.append(f"efecto en {t:.2f} s: no existe el archivo `{s.get('archivo')}`")
        efectos.append((t, s.get("archivo"), s.get("nota", "")))

    efectos.sort()
    mudos = [(t, i) for i, t in sorted(T.items(), key=lambda kv: kv[1]) if not any(abs(t - e[0]) <= a.ventana for e in efectos)]
    choques = [(efectos[k], efectos[k + 1]) for k in range(len(efectos) - 1) if efectos[k + 1][0] - efectos[k][0] < a.choque]

    print(f"# Revisión del plan de sonido: {P}")
    print(f"\n{len(efectos)} efectos y {len(T)} anclas. Errores: {len(errores)} · momentos mudos: {len(mudos)} · encimados: {len(choques)}\n")
    for e in errores:
        print(f"- ERROR: {e}")
    if mudos:
        print(f"\n## Momentos sin efecto a ±{a.ventana} s (revisar uno por uno: ¿algo aparece o cambia y no suena?)\n")
        for t, i in mudos:
            print(f"- {t:7.2f} s · `{i}` · «{nombres.get(i, '')}»")
    if choques:
        print(f"\n## Efectos a menos de {a.choque * 1000:.0f} ms (se tapan)\n")
        for x, y in choques:
            print(f"- {x[0]:.2f} s `{x[1]}` y {y[0]:.2f} s `{y[1]}`")
    sys.exit(1 if errores else 0)


if __name__ == "__main__":
    main()
