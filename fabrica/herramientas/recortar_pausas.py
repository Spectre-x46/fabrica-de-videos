#!/usr/bin/env python3
"""Acorta las pausas largas de una voz a un máximo, cortando solo en el silencio REAL del audio.

Uso: .venv-analisis/bin/python -I recortar_pausas.py <voz.wav> <voz.palabras.json> <salida_dir> [--max 0.5] [--deja 0.3]
Escribe <salida_dir>/tramos.json y llama a montar_voz.py → <salida_dir>/voz.wav y voz.palabras.json.

Por qué (ep. 004, 06-11-2026): Whisper marcó que «dos mil veinticinco» terminaba a 0,66 s, pero la
palabra seguía hasta 1,25 s; cortar en el `fin` de Whisper se comió «-ticinco». Aquí cada corte se
mueve al primer tramo de 100 ms bajo −40 dB después del fin de la palabra, y el siguiente tramo
empieza en el último silencio antes de la palabra siguiente.
"""
import argparse
import json
import subprocess
import sys
from pathlib import Path

import numpy as np

SR = 16000
UMBRAL_DB = -40.0


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("voz"); ap.add_argument("palabras"); ap.add_argument("salida")
    ap.add_argument("--max", type=float, default=0.5, help="pausa máxima que se conserva (s)")
    ap.add_argument("--deja", type=float, default=0.3, help="pausa que queda donde se corta (s)")
    a = ap.parse_args()
    x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", a.voz, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                                     capture_output=True, check=True).stdout, np.float32)
    dur = len(x) / SR
    db = lambda t0, t1: 20 * np.log10(np.sqrt(np.mean(x[int(t0 * SR):max(int(t0 * SR) + 1, int(t1 * SR))] ** 2)) + 1e-9)
    W = json.loads(Path(a.palabras).read_text(encoding="utf-8"))
    tramos, ini = [], 0.0
    for i in range(len(W) - 1):
        if W[i + 1]["ini"] - W[i]["fin"] <= a.max:
            continue
        fin = W[i]["fin"]
        while fin < W[i + 1]["ini"] - 0.1 and db(fin, fin + 0.1) > UMBRAL_DB:
            fin += 0.02
        sig = W[i + 1]["ini"]
        while sig > fin + 0.1 and db(sig - 0.1, sig) > UMBRAL_DB:
            sig -= 0.02
        if sig - fin <= a.max:  # el silencio real ya es corto: no se corta
            continue
        tramos.append({"ini": round(ini, 3), "fin": round(fin + 0.04, 3), "pausa": a.deja})
        ini = sig - 0.04
    tramos.append({"ini": round(ini, 3), "fin": round(min(dur, W[-1]["fin"] + 0.4), 3), "pausa": 0.0})
    salida = Path(a.salida); salida.mkdir(parents=True, exist_ok=True)
    (salida / "tramos.json").write_text(json.dumps(tramos, indent=1) + "\n", encoding="utf-8")
    montar = Path(__file__).with_name("montar_voz.py")
    subprocess.run([sys.executable, "-I", str(montar), a.voz, a.palabras, str(salida / "tramos.json"), str(salida / "voz.wav")], check=True)
    print(json.dumps({"ok": True, "cortes": len(tramos) - 1}, ensure_ascii=False))


if __name__ == "__main__":
    main()
