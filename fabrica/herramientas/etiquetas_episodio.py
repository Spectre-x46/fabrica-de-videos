#!/usr/bin/env python3
"""Etiquetas de YouTube para un episodio: fijas del canal + cómo busca la gente la pregunta + personas y conceptos.

Uso:
  python3 -I fabrica/herramientas/etiquetas_episodio.py "<pregunta del episodio>" \
      --personas "Newton,Glenn Seaborg" --conceptos "alquimia,transmutación,CERN" [--salida etiquetas.md]

De dónde sale cada etiqueta (curso System Academy, fase 01, y el canal Giro Imposible, 09-11-2026):
- las fijas del canal, iguales en todos los vídeos;
- el autocompletado de YouTube y de Google para Chile: las formas en que la gente escribe la pregunta;
- el nombre de la persona real y los conceptos del episodio (Giro Imposible pone «Lavoisier» o «E=mc2»).
Solo entran las sugerencias que comparten palabras con la pregunta. YouTube admite hasta 500 caracteres de etiquetas:
si se pasa, se recortan primero las sugerencias. Es contexto para el empaque, no una medida de interés.
"""

import argparse
import json
import re
import unicodedata
import urllib.parse
import urllib.request

FIJAS = ["La Vuelta Curiosa", "divulgación científica", "ciencia explicada", "historias animadas", "ciencia en español"]
LIMITE = 500
VACIAS = set("el la los las un una unos unas de del al a y o que se te tu tus mi por para con en es lo le como".split())


def sugerencias(q, ds):
    u = "https://suggestqueries.google.com/complete/search?client=firefox&hl=es&gl=CL&q=%s" % urllib.parse.quote(q)
    if ds:
        u += "&ds=" + ds
    try:
        crudo = urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"}), timeout=15).read()
        return json.loads(crudo.decode("utf-8", "replace"))[1]
    except Exception:
        return []


def normal(s):
    s = unicodedata.normalize("NFD", s.lower())
    return "".join(c for c in s if not unicodedata.combining(c))


def palabras(s):
    return {p for p in re.findall(r"[a-z0-9ñ]+", normal(s)) if p not in VACIAS and len(p) > 2}


def largo(etiquetas):
    # YouTube cuenta las comas y las comillas de las etiquetas con espacios
    return sum(len(e) + (2 if " " in e else 0) for e in etiquetas) + max(len(etiquetas) - 1, 0)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("pregunta")
    ap.add_argument("--personas", default="")
    ap.add_argument("--conceptos", default="")
    ap.add_argument("--salida")
    a = ap.parse_args()

    pregunta = a.pregunta.strip("¿? ")
    clave = palabras(pregunta)
    toks = pregunta.split()
    raices = list(dict.fromkeys([pregunta, " ".join(toks[:3]), " ".join(toks[-3:])]))
    # el tema son las palabras del final de la pregunta («plomo en oro»): toda sugerencia debe tocar alguna
    tema = palabras(" ".join(toks[-3:])) or clave
    vistas, sug = set(), []
    for r in raices:
        for ds, fuente in (("yt", "YouTube"), ("", "Google")):
            for s in sugerencias(r, ds):
                n, ps = normal(s), palabras(s)
                if n not in vistas and ps & tema and len(ps & clave) >= 2 and "wikipedia" not in n:
                    vistas.add(n)
                    sug.append((s, fuente))
    sug.sort(key=lambda x: (-len(palabras(x[0]) & clave), len(x[0])))

    personas = [p.strip() for p in a.personas.split(",") if p.strip()]
    conceptos = [c.strip() for c in a.conceptos.split(",") if c.strip()]
    pregunta_tag = re.sub(r"\s+", " ", re.sub(r"[¿?¡!,.;:«»\"]", " ", pregunta)).strip().lower()
    base = FIJAS + [pregunta_tag] + personas + conceptos
    elegidas = list(base)
    for s, _ in sug:
        if largo(elegidas + [s]) <= LIMITE:
            elegidas.append(s)
    elegidas = list(dict.fromkeys(elegidas))
    if largo(elegidas) > LIMITE:
        raise SystemExit("Las fijas, la pregunta, las personas y los conceptos ya pasan los 500 caracteres: acorta la lista.")

    L = [f"## Etiquetas · {a.pregunta}", "", "Revisar a mano antes de pegar en Studio (Detalles → Mostrar más → Etiquetas): quitar lo que no trate del episodio.", "", "```text",
         ", ".join(elegidas), "```", "", f"{largo(elegidas)} de {LIMITE} caracteres.", "",
         "| Etiqueta | De dónde sale |", "|---|---|"]
    origen = {s: f"autocompletado de {f}" for s, f in sug}
    for e in elegidas:
        o = ("fija del canal" if e in FIJAS else "la pregunta" if e == pregunta_tag else "persona real" if e in personas
             else "concepto del episodio" if e in conceptos else origen.get(e, ""))
        L.append(f"| {e} | {o} |")
    fuera = [s for s, _ in sug if s not in elegidas]
    if fuera:
        L += ["", "No cupieron: " + " · ".join(fuera)]
    texto = "\n".join(L) + "\n"
    if a.salida:
        open(a.salida, "w", encoding="utf-8").write(texto)
    print(texto)


if __name__ == "__main__":
    main()
