#!/usr/bin/env python3
"""Cama musical y SFX sintetizados por código (sin licencias de terceros). Provisional para pruebas.
Uso: python3 -I sonido_sintetico.py <carpeta_salida> <duracion_cama_s>"""
import sys, os, wave
import numpy as np

SR = 44100

def guardar(path, x):
    x = np.clip(x, -1, 1)
    est = np.stack([x, x], 1) if x.ndim == 1 else x
    with wave.open(path, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((est * 32767).astype(np.int16).tobytes())

def lp(x, a):  # filtro paso bajo de un polo
    y = np.empty_like(x); acc = 0.0
    for i, v in enumerate(x):
        acc += a * (v - acc); y[i] = acc
    return y

def eco(x, retardos=(0.113, 0.187, 0.271, 0.379), g=0.45):
    y = x.copy()
    for r in retardos:
        n = int(r * SR); y[n:] += g * x[:-n] if n < len(x) else 0; g *= 0.8
    return y

def cama(dur):
    t = np.arange(int(dur * SR)) / SR
    # progresión lenta en re menor: Dm - Bb - F - C, 8 s por acorde, voces que se funden
    acordes = [(146.83, 174.61, 220.0), (116.54, 146.83, 174.61), (174.61, 220.0, 261.63), (130.81, 164.81, 196.0)]
    x = np.zeros_like(t)
    for i, ac in enumerate(acordes * int(dur // 32 + 1)):
        ini = i * 8.0
        if ini > dur: break
        env = np.clip(1 - np.abs((t - ini - 4) / 6.5), 0, 1) ** 1.2      # fundido cruzado amplio
        for f in ac:
            for det in (-0.6, 0.6):
                x += env * np.sin(2 * np.pi * (f + det) * t + det) * 0.05
    x += 0.06 * np.sin(2 * np.pi * 73.4 * t) * (0.6 + 0.4 * np.sin(2 * np.pi * t / 16))   # pedal grave
    ruido = lp(np.random.default_rng(3).normal(0, 1, len(t)), 0.02) * 0.05            # aire
    x = eco(x + ruido)
    fade = np.minimum(1, np.minimum(t / 2.0, (dur - t) / 3.0)).clip(0, 1)
    return x * fade / np.abs(x).max() * 0.7

def whoosh(d=0.9):
    t = np.arange(int(d * SR)) / SR
    n = np.random.default_rng(5).normal(0, 1, len(t))
    a = 0.01 + 0.25 * np.sin(np.pi * t / d) ** 2          # barrido de brillo
    y = np.empty_like(n); acc = 0.0
    for i, v in enumerate(n):
        acc += a[i] * (v - acc); y[i] = acc
    return y * np.sin(np.pi * t / d) ** 2 / np.abs(y).max() * 0.8

def pop(d=0.18):
    t = np.arange(int(d * SR)) / SR
    f = 900 * np.exp(-t * 18) + 300
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 28) * 0.7

def boom(d=2.5):
    t = np.arange(int(d * SR)) / SR
    f = 55 * np.exp(-t * 0.8) + 32
    return eco(np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 2.2) * 0.9, g=0.3)

def brillo(d=1.6):
    t = np.arange(int(d * SR)) / SR
    x = sum(np.sin(2 * np.pi * f * t) * np.exp(-t * (2 + k)) for k, f in enumerate((659.3, 880, 1046.5, 1318.5)))   # una octava bajo la banda 2-5 kHz de la voz
    return eco(x * np.minimum(1, t / 0.05) / 4 * 0.6)

def tierra(d=0.45):
    """Roce de tierra: ruido marrón grave con ataque suave (pertenece al mundo de la excavación)."""
    t = np.arange(int(d * SR)) / SR
    n = np.cumsum(np.random.default_rng(11).normal(0, 1, len(t))); n -= np.convolve(n, np.ones(400) / 400, "same")
    y = lp(n, 0.06) * np.minimum(1, t / 0.04) * np.exp(-t * 7)
    return y / np.abs(y).max() * 0.7


def oleada(d=2.8):
    """Oleada grave en re menor (la tonalidad de la cama), sin parciales agudos: asombro sin campanitas."""
    t = np.arange(int(d * SR)) / SR
    env = np.sin(np.pi * np.minimum(1, t / d)) ** 2
    x = sum(np.sin(2 * np.pi * f * t + k) / (k + 1) for k, f in enumerate((73.4, 110.0, 146.8, 174.6, 220.0)))
    return eco(lp(x, 0.08) * env / 2.2 * 0.8, g=0.35)


def aire(d=1.1):
    """Soplo suave y grave para transiciones (reemplaza al whoosh brillante)."""
    t = np.arange(int(d * SR)) / SR
    n = np.random.default_rng(13).normal(0, 1, len(t))
    a = 0.004 + 0.05 * np.sin(np.pi * t / d) ** 2
    y = np.empty_like(n); acc = 0.0
    for i, v in enumerate(n):
        acc += a[i] * (v - acc); y[i] = acc
    return y * np.sin(np.pi * t / d) ** 2 / np.abs(y).max() * 0.7


def main(out, dur):
    os.makedirs(out, exist_ok=True)
    guardar(f"{out}/cama.wav", cama(dur))
    for n, f in (("whoosh", whoosh), ("pop", pop), ("boom", boom), ("brillo", brillo), ("tierra", tierra), ("oleada", oleada), ("aire", aire)):
        guardar(f"{out}/{n}.wav", f())
    print("ok", sorted(os.listdir(out)))

if __name__ == "__main__":
    main(sys.argv[1], float(sys.argv[2]))
