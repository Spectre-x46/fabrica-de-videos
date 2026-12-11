#!/usr/bin/env python3
"""Kit de revisión para UNA ESCENA de un episodio (render por escena, skill produccion-audiovisual).

Uso (desde la raíz del repo):
  python3 -I .claude/skills/revision-audiovisual/scripts/kit_escena.py <produccion/> <S01> --video <S01.mp4> --mezcla <S01.wav> [--salida DIR]
Lee produccion/tiempos.json (anclas), la transcripción de la voz (sonido.json → voz → <voz>.palabras.json) y las pistas
<mezcla>.stems/{voz,acompanamiento}.wav que escribe fabrica/herramientas/mezclar_escena.py.
Hace lo mismo que kit_revision.py: intencion.md, guion gráfico (fotogramas del video ya renderizado, 0,9 s después de
cada ancla) y sonido.md (voz frente a acompañamiento en 2-5 kHz, palabras con choque). No juzga: deja la vista lista.
"""
import argparse, importlib.util, json, os, shutil, subprocess, tempfile

aqui = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("kit", os.path.join(aqui, "kit_revision.py")); K = importlib.util.module_from_spec(spec); spec.loader.exec_module(K)
from PIL import Image, ImageDraw, ImageFont


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("produccion"); ap.add_argument("escena"); ap.add_argument("--video", required=True); ap.add_argument("--mezcla", required=True)
    ap.add_argument("--salida")
    a = ap.parse_args()
    P = os.path.abspath(a.produccion); sal = os.path.abspath(a.salida or os.path.join(P, "revision", a.escena)); os.makedirs(sal, exist_ok=True)
    T0 = json.load(open(os.path.join(P, "tiempos.json"))); S = json.load(open(os.path.join(P, "sonido.json")))
    q = lambda s: round(s * 30) / 30
    ini, fin = (q(v) for v in T0["escenas"][a.escena])
    pref = a.escena.lower() + "_"
    T = {k[len(pref):]: round(v - ini, 3) for k, v in T0["anclas"].items() if k.startswith(pref)}; T["fin"] = round(fin - ini, 3)
    voz = S["voz"] if os.path.isabs(S["voz"]) else os.path.join(P, S["voz"])
    pal = [dict(w, ini=round(w["ini"] - ini, 3), fin=round(w["fin"] - ini, 3)) for w in json.load(open(os.path.splitext(voz)[0] + ".palabras.json", encoding="utf-8"))
           if ini - 0.05 <= w["ini"] < fin]
    trs = K.tramos(T, pal)
    json.dump(trs, open(os.path.join(sal, "tramos.json"), "w"), ensure_ascii=False, indent=1)
    K.intencion(trs, sal)
    # guion gráfico desde el video renderizado
    ts = [round(min(tr["ini"] + 0.9, tr["fin"] - 0.1), 2) for tr in trs]
    dfot = os.path.join(sal, "fotogramas"); os.makedirs(dfot, exist_ok=True)
    for i, (t, tr) in enumerate(zip(ts, trs)):
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(max(0, t)), "-i", a.video, "-frames:v", "1", os.path.join(dfot, f"{i:02d}-{tr['ancla']}-{t:.2f}s.png")], check=True)
    W, H, TXT = 800, 450, 92
    f1, f2 = ImageFont.truetype(K.FUENTE_B, 22), ImageFont.truetype(K.FUENTE, 20)
    fotos = sorted(os.listdir(dfot)); paginas = [list(range(i, min(i + 8, len(fotos)))) for i in range(0, len(fotos), 8)]
    for n, idx in enumerate(paginas, 1):
        hoja = Image.new("RGB", (2 * W + 12, ((len(idx) + 1) // 2) * (H + TXT + 10)), "#111"); d = ImageDraw.Draw(hoja)
        for j, i in enumerate(idx):
            tr = trs[i]; x, y = (j % 2) * (W + 12), (j // 2) * (H + TXT + 10)
            hoja.paste(Image.open(os.path.join(dfot, fotos[i])).convert("RGB").resize((W, H)), (x, y))
            d.text((x + 8, y + H + 6), f"{ts[i]:.1f}s · [{tr['ancla']}]", fill="#ffd34d", font=f1)
            frase, lineas = tr["frase"], []
            while frase and len(lineas) < 2:
                corte = frase[:66].rfind(" ") if len(frase) > 66 else len(frase)
                lineas.append(frase[:corte]); frase = frase[corte:].strip()
            for k, l in enumerate(lineas): d.text((x + 8, y + H + 36 + k * 24), ("«" + l + "»") if k == 0 else l, fill="#eee", font=f2)
        hoja.save(os.path.join(sal, f"guion-grafico-{n}.jpg"), quality=85)
    # sonido: reutiliza K.sonido con una estructura temporal audio/stems/
    tmp = tempfile.mkdtemp(prefix="kit-escena-"); os.makedirs(os.path.join(tmp, "audio", "stems"))
    st = os.path.splitext(a.mezcla)[0] + ".stems"
    for n in ("voz.wav", "acompanamiento.wav"): shutil.copy(os.path.join(st, n), os.path.join(tmp, "audio", "stems", n))
    r = K.sonido(tmp, trs, pal, sal); shutil.rmtree(tmp, ignore_errors=True)
    print(f"ok: {len(trs)} tramos · {len(paginas)} hojas · {len(r['choques'])} palabras con choque en 2-5 kHz · en {sal}")


if __name__ == "__main__":
    main()
