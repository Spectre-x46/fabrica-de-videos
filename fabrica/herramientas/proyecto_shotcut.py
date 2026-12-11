#!/usr/bin/env python3
"""Línea de tiempo del episodio para revisarla en Shotcut, y lectura de lo que Felipe cambió.

Uso:
  python3 -I proyecto_shotcut.py armar <produccion/> [--salida edicion/episodio.mlt]
  python3 -I proyecto_shotcut.py leer  <produccion/> [--proyecto edicion/episodio.mlt]

armar: escribe un proyecto MLT (el formato de Shotcut y Kdenlive) con las mismas fuentes que usan mezclar_escena.py y
ensamblar_episodio.py: V1 escenas renderizadas (sin su audio), A1 voz por párrafo, A2 fondo con su curva de volumen
(fotogramas clave del filtro Ganancia), A3+ un clip por efecto con su volumen en dB y su nota como nombre. Cada clip lleva
la propiedad «fabrica:id» para reconocerlo de vuelta. Los efectos con filtro ffmpeg se copian ya filtrados en edicion/medios/.
No toca sonido.json, tiempos.json ni los renders.

leer: compara el proyecto guardado con sonido.json y escribe edicion/cambios.json + un resumen: efectos movidos (con el
desfase nuevo respecto de su ancla), volúmenes cambiados, curva del fondo, clips borrados o agregados y los marcadores
con sus notas. No aplica nada: los cambios se pasan a la fuente del sonido (escenas_fuente.py) a mano y se revisan.
"""
import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

FPS = 30


def fr(t):
    return round(t * FPS)


def duracion(p):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(p)],
                         capture_output=True, text=True, check=True, stdin=subprocess.DEVNULL).stdout
    return float(out.strip())


def cargar(P):
    T = json.loads((P / "tiempos.json").read_text())
    S = json.loads((P / "sonido.json").read_text())

    def t_de(x):
        if type(x) in (int, float):
            return float(x)
        m = re.fullmatch(r"(\w+)([+-][\d.]+)?", x)
        if not m or m.group(1) not in T["anclas"]:
            raise ValueError(f"ancla desconocida: {x}")
        return T["anclas"][m.group(1)] + (float(m.group(2)) if m.group(2) else 0.0)
    return T, S, t_de


def prop(el, nombre, valor):
    ET.SubElement(el, "property", name=nombre).text = str(valor)


class Armador:
    def __init__(self, raiz):
        self.mlt = raiz
        self.n = 0

    def clip(self, recurso, largo_f, caption, fid, db=None, curva=None, mudo=False):
        self.n += 1
        ch = ET.SubElement(self.mlt, "chain", id=f"chain{self.n}", out=str(largo_f - 1))
        for k, v in (("length", largo_f), ("eof", "pause"), ("resource", recurso),
                     ("mlt_service", "avformat-novalidate"), ("seekable", 1), ("audio_index", -1 if mudo else 0),
                     ("shotcut:caption", caption), ("fabrica:id", fid)):
            prop(ch, k, v)
        if db is not None or curva:
            f = ET.SubElement(ch, "filter", id=f"filter{self.n}")
            for k, v in (("window", 75), ("max_gain", "20dB"), ("level", curva or db),
                         ("mlt_service", "volume"), ("shotcut:filter", "audioGain")):
                prop(f, k, v)
        return ch.get("id")


def pista(raiz, pid, nombre, items, audio):
    pl = ET.SubElement(raiz, "playlist", id=pid)
    prop(pl, "shotcut:audio" if audio else "shotcut:video", 1)
    prop(pl, "shotcut:name", nombre)
    cursor = 0
    for ini, cid, en, sal in sorted(items):
        if ini > cursor:
            ET.SubElement(pl, "blank", length=str(ini - cursor))
        elif ini < cursor:
            raise ValueError(f"clips superpuestos en {nombre}")
        ET.SubElement(pl, "entry", producer=cid, **{"in": str(en), "out": str(sal)})
        cursor = ini + sal - en + 1
    return cursor


def repartir(clips):
    """Reparte (ini, id, en, sal) en filas sin superposición, en orden de inicio."""
    filas = []
    for c in sorted(clips):
        for fila in filas:
            if fila[-1][0] + fila[-1][3] - fila[-1][2] + 1 <= c[0]:
                fila.append(c)
                break
        else:
            filas.append([c])
    return filas


def capas_de(edicion, sid):
    f = edicion / "capas" / sid / "capas.json"
    return json.loads(f.read_text()) if f.exists() else None


def cortes_planos(capas, dur):
    """Un tramo por plano: en un fundido se corta en la mitad (planos.mp4 ya trae el fundido, así que no se nota)."""
    iv = sorted((a, z, p) for p in capas["planos"] for a, z in p["intervalos"])
    tramos = []
    for k, (a, z, p) in enumerate(iv):
        ini = 0.0 if k == 0 else tramos[-1][1]
        fin = dur if k == len(iv) - 1 else (iv[k + 1][0] + min(z, iv[k + 1][1])) / 2 if iv[k + 1][0] < z else iv[k + 1][0]
        tramos.append((ini, max(fin, ini + 1 / FPS), p))
    return tramos


def pistas_video(P, T, A, rel, edicion):
    """V1 planos (o la escena aplanada si no tiene capas); encima, gráficos y textos con transparencia."""
    base, graficos, textos = [], [], []
    for sid, (ini, fin) in sorted(T["escenas"].items()):
        capas = capas_de(edicion, sid)
        if not capas:
            r = P / "render" / f"{sid}.mp4"
            largo = fr(duracion(r))
            cid = A.clip(rel(r), largo, sid, f"escena:{sid}", mudo=True)
            base.append((fr(ini), cid, 0, min(largo, fr(fin) - fr(ini)) - 1))
            continue
        carpeta = edicion / "capas" / sid
        largo = fr(duracion(carpeta / "planos.mp4"))
        for a, z, p in cortes_planos(capas, min(capas["dur"], fin - ini)):
            cid = A.clip(rel(carpeta / "planos.mp4"), largo, f"{sid} · plano {p['img'] or p['id']}", f"plano:{sid}:{p['id']}", mudo=True)
            base.append((fr(ini + a), cid, fr(a), fr(z) - 1))
        for k, it in enumerate(capas["items"]):
            n = fr(it["fin"]) - fr(it["ini"])
            cid = A.clip(rel(carpeta / it["archivo"]), n, f"{sid} · {it['tipo']} · {it['nombre']}",
                         f"capa:{sid}:{k}", mudo=True)
            (textos if it["tipo"] == "texto" else graficos).append((fr(ini + it["ini"]), cid, 0, n - 1))
    pistas = [("V1 planos" if graficos or textos else "V1 escenas", base, False)]
    pistas += [(f"V{2 + k} gráficos", f, False) for k, f in enumerate(repartir(graficos))]
    n = len(pistas)
    pistas += [(f"V{1 + n + k} textos", f, False) for k, f in enumerate(repartir(textos))]
    return pistas


def armar(P, salida):
    T, S, t_de = cargar(P)
    edicion = salida.parent
    medios = edicion / "medios"
    def rel(p):
        return os.path.relpath(Path(p).resolve(), edicion.resolve())
    total = max(v[1] for v in T["escenas"].values())
    raiz = ET.Element("mlt", LC_NUMERIC="C", version="7.30.0", title="fabrica: " + P.parent.name, producer="main_bin",
                      root=str(edicion.resolve()))
    ET.SubElement(raiz, "profile", description="HD 1080p 30 fps", width="1920", height="1080", progressive="1",
                  sample_aspect_num="1", sample_aspect_den="1", display_aspect_num="16", display_aspect_den="9",
                  frame_rate_num=str(FPS), frame_rate_den="1", colorspace="709")
    bin_ = ET.SubElement(raiz, "playlist", id="main_bin")
    prop(bin_, "xml_retain", 1)
    largo_total = fr(total)
    negro = ET.SubElement(raiz, "producer", id="black", **{"in": "0", "out": str(largo_total - 1)})
    for k, v in (("length", largo_total), ("eof", "pause"), ("resource", "0"), ("aspect_ratio", 1),
                 ("mlt_service", "color"), ("mlt_image_format", "rgba"), ("set.test_audio", 0)):
        prop(negro, k, v)
    fondo_pl = ET.SubElement(raiz, "playlist", id="background")
    ET.SubElement(fondo_pl, "entry", producer="black", **{"in": "0", "out": str(largo_total - 1)})
    A = Armador(raiz)
    pistas = []
    pistas += pistas_video(P, T, A, rel, edicion)
    # A1: voz por párrafo
    voz = (P / S["voz"]).resolve()
    segs = json.loads(voz.with_suffix(".segmentos.json").read_text())
    largo_voz = fr(duracion(voz))
    items = []
    for s in segs:
        cap = f"voz {s['i'] + 1} · {s.get('intencion', '')} · {s['texto'][:40]}…"
        cid = A.clip(rel(voz), largo_voz, cap, f"voz:{s['i']}", db=0)
        items.append((fr(s["ini"]), cid, fr(s["ini"]), fr(s["fin"]) - 1))
    pistas.append(("A1 voz", items, True))
    # A2: fondo (cues)
    items = []
    for c in S.get("cues", []):
        pts = sorted((t_de(t), float(db)) for t, db in c["puntos"])
        t0, t1 = pts[0][0], min(max(pts[-1][0], total), total)
        r = (P / c["archivo"]).resolve()
        curva = ";".join(f"{fr(t) - fr(t0)}={db:g}" for t, db in pts)
        cid = A.clip(rel(r), fr(duracion(r)), f"fondo {c['id']} · {c.get('nota', '')[:60]}", f"cue:{c['id']}", curva=curva)
        en = fr(c.get("desde_s", 0))
        items.append((fr(t0), cid, en, en + fr(t1) - fr(t0) - 1))
    pistas.append(("A2 fondo", items, True))
    # A3+: efectos, repartidos en pistas sin superposición
    filas = []
    for i, s in enumerate(S.get("sfx", [])):
        r = (P / s["archivo"]).resolve()
        if s.get("filtro"):
            medios.mkdir(parents=True, exist_ok=True)
            h = hashlib.sha1((s["archivo"] + s["filtro"]).encode()).hexdigest()[:8]
            dst = medios / f"{r.stem}-{h}.wav"
            if not dst.exists():
                subprocess.run(["ffmpeg", "-v", "error", "-nostdin", "-y", "-i", str(r), "-af", s["filtro"], str(dst)], check=True)
            r = dst
        t = t_de(s["ancla"]) + s.get("desfase", 0)
        largo = fr(duracion(r))
        cid = A.clip(rel(r), largo, f"{i + 1} · {s.get('nota', Path(s['archivo']).stem)}", f"sfx:{i}", db=s.get("db", -12))
        ini = max(0, fr(t))
        recorte = ini - fr(t)
        largo = min(largo - recorte, largo_total - ini)
        filas.append((ini, cid, recorte, recorte + largo - 1))
    for k, fila in enumerate(repartir(filas)):
        pistas.append((f"A{3 + k} efectos", fila, True))
    tractor = ET.Element("tractor", id="tractor0", title="fabrica", **{"in": "0", "out": str(largo_total - 1)})
    for k, v in (("shotcut", 1), ("shotcut:projectAudioChannels", 2), ("shotcut:projectFolder", 0)):
        prop(tractor, k, v)
    marcas = ET.SubElement(tractor, "properties", name="shotcut:markers")
    for j, (sid, (ini, _)) in enumerate(sorted(T["escenas"].items())):
        m = ET.SubElement(marcas, "properties", name=str(j))
        for k, v in (("text", sid), ("start", fr(ini)), ("end", fr(ini)), ("color", "#3daee9")):
            prop(m, k, v)
    ET.SubElement(tractor, "track", producer="background")
    for k, (nombre, items, audio) in enumerate(pistas):
        pid = f"playlist{k}"
        pista(raiz, pid, nombre, items, audio)
        ET.SubElement(tractor, "track", producer=pid, **({"hide": "video"} if audio else {"hide": "audio"}))
    for k, (_, _, audio) in enumerate(pistas, start=1):
        tr = ET.SubElement(tractor, "transition", id=f"mix{k}")
        for kk, v in (("a_track", 0), ("b_track", k), ("mlt_service", "mix"), ("always_active", 1), ("sum", 1)):
            prop(tr, kk, v)
        if not audio:
            tr2 = ET.SubElement(tractor, "transition", id=f"blend{k}")
            for kk, v in (("a_track", 0), ("b_track", k), ("version", "0.1"), ("mlt_service", "frei0r.cairoblend"),
                          ("threads", 0), ("disable", 1 if k == 1 else 0)):
                prop(tr2, kk, v)
    raiz.append(tractor)
    ET.indent(raiz, " ")
    salida.parent.mkdir(parents=True, exist_ok=True)
    salida.write_text('<?xml version="1.0" standalone="no"?>\n' + ET.tostring(raiz, encoding="unicode") + "\n")
    return dict(ok=True, proyecto=str(salida), pistas=[p[0] for p in pistas], clips=A.n, segundos=round(total, 2))


def a_seg(v):
    v = str(v).strip()
    if ":" in v:
        h, m, s = v.split(":")
        return int(h) * 3600 + int(m) * 60 + float(s)
    return int(v) / FPS


def curva_de(texto):
    pts = []
    for par in str(texto).split(";"):
        if "=" not in par:
            return [(0.0, float(par))]
        t, db = par.split("=")
        pts.append((round(a_seg(re.sub(r"[~|$\-]$", "", t)), 3), float(db)))
    return pts


def leer(P, proyecto):
    _, S, t_de = cargar(P)
    raiz = ET.parse(proyecto).getroot()
    clips = {c.get("id"): c for c in raiz if c.tag in ("chain", "producer")}
    vistos = {}
    nuevos = []
    for pl in raiz.iter("playlist"):
        if pl.get("id") in ("main_bin", "background"):
            continue
        cursor = 0
        for el in pl:
            if el.tag == "blank":
                cursor += round(a_seg(el.get("length")) * FPS)
            elif el.tag == "entry":
                c = clips[el.get("producer")]
                ps = {p.get("name"): p.text for p in c.iter("property")}
                en, sal = round(a_seg(el.get("in")) * FPS), round(a_seg(el.get("out")) * FPS)
                gan = [f for f in c.iter("filter") if any(p.get("name") == "mlt_service" and p.text == "volume" for p in f)]
                nivel = next((p.text for f in gan for p in f if p.get("name") == "level"), None)
                dato = dict(t=round(cursor / FPS, 3), en=round(en / FPS, 3), largo=round((sal - en + 1) / FPS, 3),
                            nivel=nivel, recurso=ps.get("resource"), nombre=ps.get("shotcut:caption"))
                if ps.get("fabrica:id"):
                    vistos[ps["fabrica:id"]] = dato
                else:
                    nuevos.append(dato)
                cursor += sal - en + 1
    cambios = dict(efectos=[], fondo=[], voz=[], borrados=[], agregados=nuevos, marcadores=[])
    for i, s in enumerate(S.get("sfx", [])):
        d = vistos.get(f"sfx:{i}")
        if d is None:
            cambios["borrados"].append(dict(efecto=i + 1, nota=s.get("nota"), archivo=s["archivo"]))
            continue
        t0 = t_de(s["ancla"]) + s.get("desfase", 0)
        t = d["t"] - d["en"]
        db = float(curva_de(d["nivel"])[0][1]) if d["nivel"] else 0.0
        if abs(t - t0) > 1.5 / FPS or abs(db - s.get("db", -12)) > 0.05:
            cambios["efectos"].append(dict(efecto=i + 1, nota=s.get("nota"), ancla=s["ancla"],
                                           desfase=[s.get("desfase", 0), round(t - t_de(s["ancla"]), 2)],
                                           db=[s.get("db", -12), round(db, 1)]))
    for c in S.get("cues", []):
        d = vistos.get(f"cue:{c['id']}")
        if d is None:
            cambios["borrados"].append(dict(fondo=c["id"]))
            continue
        pts = sorted((t_de(t), float(db)) for t, db in c["puntos"])
        nuevo = [(round(d["t"] + t, 2), db) for t, db in curva_de(d["nivel"])] if d["nivel"] else []
        viejo = [(round(t, 2), db) for t, db in pts]
        if [(round(fr(a) / FPS, 2), b) for a, b in viejo] != [(round(fr(a) / FPS, 2), b) for a, b in nuevo]:
            cambios["fondo"].append(dict(id=c["id"], antes=viejo, ahora=nuevo))
    segs = json.loads((P / S["voz"]).resolve().with_suffix(".segmentos.json").read_text())
    for s in segs:
        d = vistos.get(f"voz:{s['i']}")
        if d is None:
            cambios["borrados"].append(dict(voz=s["i"] + 1))
        elif abs(d["t"] - s["ini"]) > 1.5 / FPS or (d["nivel"] and abs(float(curva_de(d["nivel"])[0][1])) > 0.05):
            cambios["voz"].append(dict(parrafo=s["i"] + 1, ini=[s["ini"], d["t"]], nivel=d["nivel"]))
    for tr in raiz.iter("tractor"):
        for m in tr.iter("properties"):
            if m.get("name") == "shotcut:markers":
                for mk in m:
                    ps = {p.get("name"): p.text for p in mk.iter("property")}
                    cambios["marcadores"].append(dict(t=round(a_seg(ps.get("start", 0)), 2), nota=ps.get("text")))
    destino = Path(proyecto).parent / "cambios.json"
    destino.write_text(json.dumps(cambios, ensure_ascii=False, indent=1) + "\n")
    return dict(ok=True, informe=str(destino), **{k: len(v) for k, v in cambios.items()})


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("accion", choices=["armar", "leer"])
    ap.add_argument("produccion")
    ap.add_argument("--salida", default="edicion/episodio.mlt")
    ap.add_argument("--proyecto", default="edicion/episodio.mlt")
    a = ap.parse_args()
    P = Path(a.produccion).resolve()
    if a.accion == "armar":
        r = armar(P, P / a.salida)
    else:
        r = leer(P, P / a.proyecto)
    print(json.dumps(r, ensure_ascii=False))


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError, subprocess.SubprocessError, ET.ParseError) as e:
        print(json.dumps(dict(ok=False, error=type(e).__name__, detalle=str(e)[:200]), ensure_ascii=False), file=sys.stderr)
        raise SystemExit(2)
