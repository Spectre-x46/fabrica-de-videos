#!/usr/bin/env python3
"""Contexto de YouTube para una pregunta: cómo lo dice la gente y qué videos ya existen.

Uso: python3 -I curiosidad_datos.py "<pregunta>" [--salida datos.md] [--max 12]
Solo contexto: el autocompletado mide búsquedas, no curiosidad, y las vistas dependen del canal, de la edad y del
empaque. YouTube también funciona por descubrimiento, así que nada de esto sirve para vetar una idea.
"""
import argparse, json, subprocess, urllib.parse, urllib.request


def sugerencias(q, ds="yt"):
    u = "https://suggestqueries.google.com/complete/search?client=firefox&hl=es&gl=CL&ds=%s&q=%s" % (ds, urllib.parse.quote(q))
    try:
        crudo = urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"}), timeout=15).read()
        return json.loads(crudo.decode("utf-8", "replace"))[1]
    except Exception as e:
        return [f"(sin datos: {e})"]


def videos(q, maximo):
    r = subprocess.run(["yt-dlp", "--flat-playlist", "--no-warnings", "--print",
                        "%(view_count)s\t%(duration)s\t%(channel)s\t%(title)s", f"ytsearch{maximo}:{q}"],
                       capture_output=True, text=True, timeout=180)
    salida = []
    for l in r.stdout.splitlines():
        c = l.split("\t")
        if len(c) == 4 and c[0].isdigit():
            salida.append((int(c[0]), c[1], c[2], c[3]))
    return sorted(salida, reverse=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("pregunta"); ap.add_argument("--salida"); ap.add_argument("--max", type=int, default=12)
    a = ap.parse_args()
    palabras = a.pregunta.strip("¿? ").split()
    raices = [a.pregunta, " ".join(palabras[:4]), " ".join(palabras[-4:])]
    L = [f"# Contexto de YouTube: {a.pregunta}", "", "Contexto, no un veto ni una medida de interés.", "", "## Autocompletado"]
    for r in dict.fromkeys(raices):
        L += [f"- **{r}:** " + (" · ".join(sugerencias(r)[:8]) or "(nada)")]
    L += ["", "## Videos que ya existen (más vistos primero)"]
    L += [f"- {v:,} vistas · {d} s · {c} · {t}".replace(",", ".") for v, d, c, t in videos(a.pregunta, a.max)] or ["- (sin resultados)"]
    texto = "\n".join(L) + "\n"
    if a.salida:
        open(a.salida, "w", encoding="utf-8").write(texto)
    print(texto)


if __name__ == "__main__":
    main()
