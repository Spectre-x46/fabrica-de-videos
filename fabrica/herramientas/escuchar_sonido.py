#!/usr/bin/env python3
"""Escucha sonidos con earshot (CLAP + AudioSet, en CPU) para elegir: qué suena, cuál se parece más a lo pedido, si suena real.

Se ejecuta con el entorno de earshot (ver fabrica/herramientas/entornos/README.md):
  .venv-earshot/bin/python -I fabrica/herramientas/escuchar_sonido.py rank "<descripción en inglés>" <archivos o carpeta>
  .venv-earshot/bin/python -I fabrica/herramientas/escuchar_sonido.py find <archivo> "<descripción>" [--top 3]
  .venv-earshot/bin/python -I fabrica/herramientas/escuchar_sonido.py describe <archivos…>
  .venv-earshot/bin/python -I fabrica/herramientas/escuchar_sonido.py realness <archivos…>
  .venv-earshot/bin/python -I fabrica/herramientas/escuchar_sonido.py timeline <mezcla.wav> [--video render.mp4]
Opción común: --json <salida.json> guarda el resultado completo.

`rank` además mide si cada candidato suena real, porque es la queja que tuvo Felipe con los efectos hechos por código.
Es evidencia para elegir, no un juez: los modelos de earshot se pueden equivocar (su autor lo advierte) y la escucha de Felipe decide.
Memoria: los modelos se cargan una vez por llamada (20-40 s). Se limitan los hilos y el proceso se cierra solo si muere quien lo llamó.
"""

import argparse
import json
import os
import sys
import threading
import time
from pathlib import Path

os.environ.setdefault("EARSHOT_THREADS", "3")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "3")
EXT = {".wav", ".mp3", ".ogg", ".flac", ".m4a", ".aac", ".opus", ".mp4", ".webm"}


def vigilar_padre():
    padre = os.getppid()

    def bucle():
        while True:
            time.sleep(5)
            if os.getppid() != padre:
                os._exit(3)

    threading.Thread(target=bucle, daemon=True).start()


def archivos(rutas):
    salida = []
    for r in rutas:
        p = Path(r)
        if p.is_dir():
            salida += sorted(x for x in p.iterdir() if x.suffix.lower() in EXT)
        elif p.suffix.lower() in EXT:
            salida.append(p)
    if not salida:
        raise SystemExit("escuchar_sonido: no hay archivos de audio en " + " ".join(rutas))
    return [str(x) for x in salida]


def val(d, *claves, defecto=None):
    for k in claves:
        if isinstance(d, dict) and k in d:
            return d[k]
    return defecto


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("rank"); r.add_argument("consulta"); r.add_argument("rutas", nargs="+")
    f = sub.add_parser("find"); f.add_argument("archivo"); f.add_argument("consulta"); f.add_argument("--top", type=int, default=3)
    d = sub.add_parser("describe"); d.add_argument("rutas", nargs="+")
    re_ = sub.add_parser("realness"); re_.add_argument("rutas", nargs="+")
    t = sub.add_parser("timeline"); t.add_argument("archivo"); t.add_argument("--video")
    for p in (r, f, d, re_, t):
        p.add_argument("--json")
    a = ap.parse_args()
    vigilar_padre()
    from earshot import api  # carga perezosa: los modelos se cargan aquí, una vez

    resultado = {}
    if a.cmd == "rank":
        rutas = archivos(a.rutas)
        orden = api.rank(rutas, a.consulta)
        filas = val(orden, "results", "ranked", "items", defecto=orden)
        resultado = {"consulta": a.consulta, "rank": orden, "realness": {}}
        print(f"# Candidatos para «{a.consulta}» (más parecido primero)\n")
        print("| # | Archivo | Parecido (z) | Veredicto | ¿Real? | Suena a |\n|---|---|---|---|---|---|")
        for i, x in enumerate(filas if isinstance(filas, list) else [], 1):
            ruta = val(x, "path", "file")
            rl = api.realness(ruta)
            ds = api.describe(ruta, top=3)
            resultado["realness"][ruta] = rl
            suena = ", ".join(f"{g.get('label')} {g.get('p', 0):.2f}" for g in (val(ds, "audioset", defecto=[]) or [])[:2])
            print(f"| {i} | `{Path(ruta).name}` | {val(x, 'z', 'score', defecto='?')} | {val(x, 'verdict', defecto='')} | "
                  f"{val(rl, 'verdict', defecto='?')} ({val(rl, 'p_real', defecto='?')}) | {suena} |")
    elif a.cmd == "find":
        resultado = api.find(a.archivo, a.consulta, top=a.top)
        print(f"# Mejores tramos de «{a.consulta}» en {Path(a.archivo).name}\n")
        for x in val(resultado, "results", "matches", "hits", defecto=[]) or []:
            print(f"- {val(x, 'start')} – {val(x, 'end')} s · z {val(x, 'z', 'score')} · {val(x, 'verdict', defecto='')}")
    elif a.cmd in ("describe", "realness"):
        fn = api.describe if a.cmd == "describe" else api.realness
        for ruta in archivos(a.rutas):
            res = fn(ruta)
            resultado[ruta] = res
            print(f"- `{Path(ruta).name}`: {val(res, 'summary', 'verdict', defecto=json.dumps(res, default=str)[:300])}")
    elif a.cmd == "timeline":
        resultado = api.timeline(a.archivo, video=a.video)
        print(val(resultado, "summary", "text", defecto=json.dumps(resultado, default=str, ensure_ascii=False)[:4000]))
    if a.json:
        Path(a.json).write_text(json.dumps(resultado, default=str, ensure_ascii=False, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
