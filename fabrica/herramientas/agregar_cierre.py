#!/usr/bin/env python3
"""Pega el cierre del canal (La Vuelta Curiosa) al final de un largo, sin gastar voz: la del cierre se grabó una vez.

Uso: python3 -I agregar_cierre.py <produccion/> <voz-episodio-sin-cola.wav> <salida voz-N.wav> [--pausa 0.5] [--cola 1.6]
Correr DESPUÉS de anclas.py (que reescribe tiempos.json) y de ajustar el final de la última escena.
- Voz: la del episodio, silencio hasta el fin de la última escena + pausa, la voz del cierre y una cola en silencio.
- tiempos.json: agrega la escena S(n+1) desde el fin de la última y las anclas s0n_preguntas, _vuelta, _siguenos, _proxima, _like.
- Copia fabrica/canal/cierre/escena/ a produccion/escenas/S(n+1)/ y el logo (identidad/kit/avatar.png).
Después: armar_escena.py y render de esa escena, mezclar_escena.py (sonido.json puede usar sus anclas) y ensamblar.
Pedido de Felipe (06-11-2026): cerrar con el canal, invitar a seguir y dejar el like.
"""
import argparse, json, shutil, subprocess, unicodedata, re
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
CIERRE = RAIZ / "fabrica" / "canal" / "cierre"
LOGO = RAIZ / "identidad" / "kit" / "avatar.png"
ANCLAS = {"preguntas": "preguntas", "vuelta": "vuelta", "siguenos": "siguenos", "proxima": "proxima", "like": "like"}
SR = 48000


def norm(p):
    return re.sub(r"[^a-z0-9ñ]", "", "".join(c for c in unicodedata.normalize("NFD", p.lower()) if unicodedata.category(c) != "Mn"))


def duracion(ruta):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(ruta)],
                                capture_output=True, text=True, check=True).stdout)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("produccion"); ap.add_argument("voz_episodio"); ap.add_argument("salida")
    ap.add_argument("--pausa", type=float, default=0.5); ap.add_argument("--cola", type=float, default=1.6)
    a = ap.parse_args()
    P = Path(a.produccion)
    T = json.loads((P / "tiempos.json").read_text(encoding="utf-8"))
    escenas = T["escenas"]
    ultima = max(escenas, key=lambda s: escenas[s][1])
    nueva = f"S{int(ultima[1:]) + 1:02d}"
    if nueva in escenas or any(k.startswith(nueva.lower() + "_") for k in T["anclas"]):
        raise SystemExit(f"{nueva} ya existe en tiempos.json: corre anclas.py de nuevo antes de agregar el cierre")
    ini = escenas[ultima][1]
    voz_ep = duracion(a.voz_episodio)
    if voz_ep > ini + 1e-3:
        raise SystemExit(f"la voz del episodio ({voz_ep:.2f} s) pasa del fin de {ultima} ({ini:.2f} s)")
    inicio_cierre = ini + a.pausa
    dur_cierre = duracion(CIERRE / "voz.wav")
    fin = round(inicio_cierre + dur_cierre + a.cola, 3)
    # voz: episodio + silencio hasta el cierre + cierre + cola
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", a.voz_episodio, "-i", str(CIERRE / "voz.wav"), "-filter_complex",
                    f"[0:a]aresample={SR},apad=whole_dur={inicio_cierre}[e];[1:a]aresample={SR},apad=pad_dur={a.cola}[c];[e][c]concat=n=2:v=0:a=1[s]",
                    "-map", "[s]", "-ac", "2", "-ar", str(SR), a.salida], check=True)
    W = json.loads((CIERRE / "voz.palabras.json").read_text(encoding="utf-8"))
    for nombre, palabra in ANCLAS.items():
        w = next(w for w in W if norm(w["p"]) == palabra)
        T["anclas"][f"{nueva.lower()}_{nombre}"] = round(inicio_cierre + w["ini"], 3)
    escenas[nueva] = [ini, fin]
    if "fin" in T:
        T["fin"] = fin
    (P / "tiempos.json").write_text(json.dumps(T, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    destino = P / "escenas" / nueva
    destino.mkdir(parents=True, exist_ok=True)
    for f in ("marcado.html", "construir.js", "escena.css"):
        shutil.copy2(CIERRE / "escena" / f, destino / f)
    (P / "recursos" / "canal").mkdir(parents=True, exist_ok=True)
    shutil.copy2(LOGO, P / "recursos" / "canal" / "avatar.png")
    (destino / "escena.json").write_text(json.dumps({"recursos": {"avatar.png": "recursos/canal/avatar.png"}}, indent=1) + "\n", encoding="utf-8")
    print(json.dumps({"ok": True, "escena": nueva, "desde": ini, "hasta": fin, "voz": a.salida, "duracion_voz": round(duracion(a.salida), 3)}, ensure_ascii=False))


if __name__ == "__main__":
    main()
