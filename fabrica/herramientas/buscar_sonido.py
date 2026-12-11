#!/usr/bin/env python3
"""Busca grabaciones reales con licencia libre en Openverse (Freesound, Wikimedia, Jamendo) y baja los candidatos.

Uso:
  python3 -I fabrica/herramientas/buscar_sonido.py "<qué se oye, en inglés>" <carpeta> [--max 12] [--min 1] [--maxdur 600]
      [--licencias cc0,pdm,by]
Ejemplo:
  python3 -I fabrica/herramientas/buscar_sonido.py "rats squeaking" \
      fabrica/episodios/005-x/produccion/sonido/candidatos/ratas

Salida en <carpeta> (fuera de Git):
- NN-<título>.mp3: el preview de cada candidato (en Freesound, el mp3 de alta calidad);
- candidatos.json: título, autor, licencia, enlace, duración y la línea de crédito de cada uno;
- candidatos.md: la tabla para elegir.
Después se eligen con earshot (`escuchar_sonido.py rank`) y la escucha de Felipe. El elegido se recorta a `sonido/amb/` o
`sonido/sfx/`, y su fila de candidatos.md se copia a `sonido/licencias.md`.

Licencias: por defecto solo CC0, dominio público (pdm) y CC BY. Nunca BY-SA: sincronizada con la imagen, obligaría a licenciar el
video igual. Nunca NC: el canal se monetiza. CC BY exige el crédito en la descripción del video.
API: https://api.openverse.org/v1/audio/ (sin clave; los anónimos tienen límite de pedidos: buscar con calma).
"""

import argparse
import json
import re
import sys
import time
import unicodedata
import urllib.parse
import urllib.request
from pathlib import Path

API = "https://api.openverse.org/v1/audio/"
AGENTE = {"User-Agent": "VideosAutomatizados-buscar_sonido/1.0"}
PERMITIDAS = {"cc0", "pdm", "by"}


def pedir(url, intentos=3):
    for n in range(intentos):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=AGENTE), timeout=60) as r:
                return r.read()
        except Exception as e:  # red o límite de pedidos: esperar y reintentar
            if n == intentos - 1:
                raise SystemExit(f"buscar_sonido: no se pudo leer {url[:80]}… ({e})")
            time.sleep(4 * (n + 1))


def corto(s, n=40):
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")[:n] or "sonido"


def credito(x):
    lic = x.get("license", "")
    nombre = "Dominio público" if lic == "pdm" else ("CC0" if lic == "cc0" else f"CC {lic.upper()} {x.get('license_version') or ''}".strip())
    return f"«{x.get('title')}» de {x.get('creator') or 'autor desconocido'} ({x.get('source')}), {nombre}: {x.get('foreign_landing_url')}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("consulta")
    ap.add_argument("carpeta")
    ap.add_argument("--max", type=int, default=12)
    ap.add_argument("--min", type=float, default=0.0, help="duración mínima en segundos")
    ap.add_argument("--maxdur", type=float, default=900.0, help="duración máxima en segundos")
    ap.add_argument("--licencias", default="cc0,pdm,by")
    a = ap.parse_args()

    lic = [x.strip() for x in a.licencias.split(",") if x.strip()]
    if not set(lic) <= PERMITIDAS:
        raise SystemExit("buscar_sonido: solo se permiten cc0, pdm y by (BY-SA y NC no sirven para el canal).")
    elegidos, datos = [], {}
    for pagina in (1, 2, 3):  # sin cuenta, Openverse da hasta 20 por página
        q = urllib.parse.urlencode({"q": a.consulta, "license": ",".join(lic), "page_size": 20, "page": pagina})
        datos = json.loads(pedir(f"{API}?{q}")) if pagina == 1 or datos.get("page_count", 1) >= pagina else {}
        for x in datos.get("results", []):
            dur = (x.get("duration") or 0) / 1000
            if x.get("license") in lic and x.get("url") and a.min <= dur <= a.maxdur and len(elegidos) < a.max:
                elegidos.append(x)
        if len(elegidos) >= a.max or not datos.get("results"):
            break
        time.sleep(1)

    dest = Path(a.carpeta)
    dest.mkdir(parents=True, exist_ok=True)
    salida, filas = [], []
    for i, x in enumerate(elegidos, 1):
        ext = Path(urllib.parse.urlparse(x["url"]).path).suffix or ".mp3"
        archivo = dest / f"{i:02d}-{corto(x.get('title') or '')}{ext}"
        if not archivo.exists():
            archivo.write_bytes(pedir(x["url"]))
            time.sleep(0.5)
        d = {"archivo": archivo.name, "titulo": x.get("title"), "autor": x.get("creator"), "fuente": x.get("source"),
             "licencia": x.get("license"), "version": x.get("license_version"), "enlace": x.get("foreign_landing_url"),
             "duracion_s": round((x.get("duration") or 0) / 1000, 1), "etiquetas": [t.get("name") for t in x.get("tags") or []][:12],
             "credito_obligatorio": x.get("license") == "by", "credito": credito(x)}
        salida.append(d)
        filas.append(f"| `{d['archivo']}` | {d['titulo']} | {d['autor']} | {d['licencia']} | {d['duracion_s']} s | "
                     f"{'**Obligatorio en la descripción**' if d['credito_obligatorio'] else 'No'} | {d['enlace']} |")

    (dest / "candidatos.json").write_text(json.dumps({"consulta": a.consulta, "licencias": lic, "fecha": time.strftime("%Y-%m-%d"),
                                                      "candidatos": salida}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    md = [f"# Candidatos: {a.consulta} ({time.strftime('%d-%m-%Y')}, Openverse)", "",
          f"{datos.get('result_count', '?')} resultados en total; bajados {len(salida)} con licencia {', '.join(lic)}.", "",
          "| Archivo | Título | Autor | Licencia | Duración | Crédito | Enlace |", "|---|---|---|---|---|---|---|", *filas]
    (dest / "candidatos.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print("\n".join(md))
    if not salida:
        sys.exit(1)


if __name__ == "__main__":
    main()
