#!/usr/bin/env python3
"""Extrae los Objetivos de Aprendizaje (código + texto literal) de páginas de curso de curriculumnacional.cl.

Uso: python3 -I oa_de_curso.py <salida.tsv> <ruta_curso> [<ruta_curso> ...]
  ruta_curso: p. ej. 7o-basico-2o-medio/ciencias-naturales/1-medio
Salida TSV: codigo, curso, url_oa, texto, fecha_consulta. Una petición por curso, 3 s de pausa. No descarga el currículo completo.
Fuente oficial; las Bases figuran como "Dominio público".
"""
import html, re, sys, time, urllib.request

BASE = "https://www.curriculumnacional.cl/curriculum/"
def limpiar(s):
    s = re.sub(r"<[^>]+>", " ", s); s = html.unescape(s); return re.sub(r"\s+", " ", s).strip()
out = open(sys.argv[1], "w", encoding="utf-8"); out.write("codigo\tcurso\turl_oa\ttexto\tfecha_consulta\n")
for i, ruta in enumerate(sys.argv[2:]):
    if i: time.sleep(3)
    req = urllib.request.Request(BASE + ruta, headers={"User-Agent": "Mozilla/5.0 (investigacion educativa)"})
    pag = urllib.request.urlopen(req, timeout=40).read().decode("utf-8", "ignore")
    vistos = {}
    # estructura: <span class="number-title">CÓDIGO</span></h4> <div ...>TEXTO</div> <a href="/curriculum/.../slug" class="link-more">
    for bloque in pag.split('<div class="item-wrapper')[1:]:
        cod = re.search(r'class="number-title">\s*([^<]+?)\s*</span>', bloque)
        url = re.search(r'href="(/curriculum/[^"]+)" class="link-more"', bloque)
        if not cod: continue
        cuerpo = bloque[cod.end(): url.start() if url else len(bloque)]
        cuerpo = re.sub(r"</li>", "; ", cuerpo)
        texto = re.sub(r"\s*<a\s*$", "", limpiar(cuerpo).replace(" ;", ";")).rstrip("; ")
        if len(texto) < 15 or cod.group(1) in vistos: continue
        vistos[cod.group(1)] = (cod.group(1), "https://www.curriculumnacional.cl" + url.group(1) if url else "", texto, "prioritized" in bloque[:40])
    for cod, url, texto, prio in vistos.values():
        out.write(f"{cod}\t{ruta}\t{url}\t{texto}\t{time.strftime('%Y-%m-%d')}\n")
    print(ruta, len(vistos), "OA", file=sys.stderr)
