#!/usr/bin/env python3
"""Detectar quietud sin juzgar intención. --salida emite evidencia JSON ligada al render."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys

import numpy as np
import scipy.ndimage as nd


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("video"); ap.add_argument("palabras")
    ap.add_argument("--min", type=float, default=3.5)
    ap.add_argument("--umbral", type=float, default=0.6)
    ap.add_argument("--desfase", type=float, default=0)
    ap.add_argument("--salida")
    a = ap.parse_args()
    if not all(np.isfinite(v) for v in (a.min, a.umbral, a.desfase)) or a.min <= 0 or a.umbral < 0:
        ap.error("umbrales inválidos")
    W, H, F = 192, 108, 10
    render_hash = hashlib.sha256(Path(a.video).read_bytes()).hexdigest()
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", a.video, "-vf", f"fps={F},scale={W}:{H},format=gray", "-f", "rawvideo", "-"], capture_output=True, check=True, timeout=600).stdout
    if not raw:
        raise ValueError("video_vacio")
    v = nd.uniform_filter(np.frombuffer(raw, np.uint8).reshape(-1, H, W).astype(np.float32), size=(1, 5, 5))
    d = np.abs(np.diff(v, axis=0)).mean(axis=(1, 2)); q = d < a.umbral
    P = json.loads(Path(a.palabras).read_text())
    i, tramos = 0, []
    while i < len(q):
        if q[i]:
            j = i
            while j < len(q) and q[j]: j += 1
            if (j-i)/F >= a.min:
                tramos.append(dict(start=i/F, end=j/F, text=" ".join(w["p"] for w in P if i/F <= w["ini"]-a.desfase < j/F)))
            i = j
        else:
            i += 1
    probe = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=duration", "-of", "json", a.video], capture_output=True, text=True, check=True, timeout=30)
    dur = float(json.loads(probe.stdout)["streams"][0]["duration"])
    if hashlib.sha256(Path(a.video).read_bytes()).hexdigest() != render_hash:
        raise ValueError("render_modificado_durante_qa")
    informe = dict(render_hash=render_hash, paso=1/F, umbral=a.umbral, minimo=a.min, tramos=tramos,
                   coverage=dict(start=0, end=dur, sample_times=[k/F for k in range(len(v)) if k/F <= dur]))
    if a.salida:
        destino = Path(a.salida)
        if destino.resolve() in {Path(a.video).resolve(), Path(a.palabras).resolve()} or destino.suffix != ".json":
            ap.error("salida JSON distinta de las entradas requerida")
        temporal = destino.with_name(destino.name + ".tmp")
        temporal.write_text(json.dumps(informe, ensure_ascii=False, allow_nan=False) + "\n")
        temporal.replace(destino)
    print(f"{len(tramos)} tramos quietos ≥ {a.min} s · {sum(t['end']-t['start'] for t in tramos):.0f} s de {dur:.0f} s")
    for t in tramos:
        print(f"{t['start']:7.1f}-{t['end']:7.1f} {t['text'][:160]}")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError, TypeError, subprocess.SubprocessError):
        print(json.dumps(dict(ok=False, code="quietud_no_verificable")), file=sys.stderr)
        raise SystemExit(3)
