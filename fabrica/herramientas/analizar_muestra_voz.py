#!/usr/bin/env python3
"""Calidad técnica de una muestra de voz para clonar (qué copiará el clon: ruido, saturación, sala, banda).

Uso: python3 -I analizar_muestra_voz.py <muestra.(mp3|wav)> [--salida informe.json]
Mide sobre la señal completa:
- saturación: % de muestras a ≥ −0,1 dBFS y tramos con 3+ muestras seguidas al tope (recorte digital)
- nivel: RMS de los tramos con voz, pico, LUFS integrado (ffmpeg ebur128)
- ruido de fondo: nivel de los tramos sin voz (percentil 10 de energía por ventana) y relación señal/ruido
- banda: frecuencia bajo la que está el 95 % y el 99 % de la energía de la voz (un micrófono de teléfono o un
  códec de navegador corta arriba de 7-8 kHz)
- sala (aprox.): caída de energía al terminar las frases (cola de reverberación): cuánto tarda en bajar 20 dB
Referencias de ElevenLabs para clonar (documentación de IVC/PVC): voz sola, sin música ni ruido, sin reverberación,
nivel de habla entre −23 y −18 dB RMS, picos bajo −3 dB; 1-2 min bastan para el clon instantáneo.
"""
import argparse, json, subprocess, tempfile, os, wave
import numpy as np

SR = 44100


def leer(path):
    with tempfile.TemporaryDirectory() as d:
        w = os.path.join(d, "m.wav")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", path, "-ac", "1", "-ar", str(SR), w], check=True)
        with wave.open(w) as f:
            return np.frombuffer(f.readframes(f.getnframes()), np.int16).astype(np.float32) / 32768


def lufs(path):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", path, "-af", "ebur128=peak=true", "-f", "null", "-"],
                       capture_output=True, text=True).stderr
    linea = [l for l in r.splitlines() if l.strip().startswith("I:")]
    return float(linea[-1].split()[1]) if linea else None


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("muestra"); ap.add_argument("--salida")
    a = ap.parse_args()
    x = leer(a.muestra); dur = len(x) / SR
    ab = np.abs(x)
    tope = ab >= 0.988                                       # ≥ −0,1 dBFS
    corridas = 0; c = 0
    for v in tope:
        c = c + 1 if v else 0
        if c == 3: corridas += 1
    win = int(0.05 * SR); n = len(x) // win
    rms = np.sqrt(np.mean(x[: n * win].reshape(n, win) ** 2, axis=1) + 1e-12)
    db = 20 * np.log10(rms)
    piso = float(np.percentile(db, 10))
    voz = db > piso + 20
    spec_f = np.fft.rfftfreq(4096, 1 / SR); acum = np.zeros(len(spec_f))
    for i in np.where(voz)[0][::4]:
        seg = x[i * win: i * win + 4096]
        if len(seg) == 4096: acum += np.abs(np.fft.rfft(seg * np.hanning(4096))) ** 2
    cum = np.cumsum(acum) / acum.sum()
    f95, f99 = float(spec_f[np.searchsorted(cum, 0.95)]), float(spec_f[np.searchsorted(cum, 0.99)])
    # cola de sala: al terminar cada tramo de voz, cuántas ventanas tarda en caer 20 dB
    colas = []
    for i in range(1, n - 12):
        if voz[i - 1] and not voz[i]:
            ref = db[i - 1]; k = next((k for k in range(12) if db[i + k] < ref - 20), None)
            if k is not None: colas.append(k * 0.05)
    res = dict(duracion_s=round(dur, 1), lufs_integrado=lufs(a.muestra), pico_dbfs=round(float(20 * np.log10(ab.max() + 1e-12)), 2),
               pct_muestras_al_tope=round(float(tope.mean() * 100), 3), recortes_3_muestras=corridas,
               rms_voz_db=round(float(np.median(db[voz])), 1), ruido_fondo_db=round(piso, 1),
               snr_db=round(float(np.median(db[voz]) - piso), 1), pct_tiempo_con_voz=round(float(voz.mean() * 100), 1),
               banda_95pct_hz=round(f95), banda_99pct_hz=round(f99),
               cola_sala_mediana_s=round(float(np.median(colas)), 2) if colas else None)
    alertas = []
    if res["recortes_3_muestras"] > 20 or res["pico_dbfs"] > -0.5: alertas.append("SATURACIÓN: la grabación toca el tope; el clon copia esa distorsión. Grabar más bajo (picos cerca de −6 dB).")
    if res["rms_voz_db"] > -12: alertas.append("NIVEL MUY ALTO: la voz está muy por encima de −23/−18 dB RMS recomendados.")
    if res["snr_db"] < 35: alertas.append("RUIDO: la relación voz/ruido es baja; buscar un lugar más silencioso.")
    if res["banda_99pct_hz"] < 8000: alertas.append("BANDA ESTRECHA: parece micrófono o códec limitado (teléfono/navegador).")
    if res["cola_sala_mediana_s"] and res["cola_sala_mediana_s"] > 0.25: alertas.append("SALA: se oye la habitación al terminar las frases; grabar en un lugar con muebles/telas o más cerca del micrófono.")
    res["alertas"] = alertas
    if a.salida: json.dump(res, open(a.salida, "w"), ensure_ascii=False, indent=1)
    print(json.dumps(res, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
