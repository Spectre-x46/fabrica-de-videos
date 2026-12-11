#!/usr/bin/env python3
"""Compila los JSON de codificación (Gemini, Etapa 2) + muestra + subtítulos capturados en:
  - 03-fichas-audiovisuales/codificacion-etapa-2.csv   (una fila por video, libro de códigos)
  - 03-fichas-audiovisuales/fichas-etapa-2.md           (ficha corta por video, con fuente de cada dato)
  - 04-narrativa/tablas-etapa-2.md                      (frecuencias por canal)
  - 04-narrativa/pares-concepto-metafora.csv            (H3)
  - 04-narrativa/personajes-por-video.csv               (H4)
Uso: python3 -I compilar_codificacion.py  (desde la carpeta de investigación)
Todo lo que viene del JSON es INFERENCIA DE MODELO salvo que un fotograma/subtítulo lo confirme (columna 'evidencia').
"""
import csv, glob, json, os, re, collections, statistics

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
J = os.path.join(RAIZ, "05-tecnologia/api-gemini/etapa2")
MUESTRA = os.path.join(RAIZ, "02-canales/muestra-etapa-2.csv")
TRANS = os.path.join(RAIZ, "03-fichas-audiovisuales/transcripciones")
FRAMES = os.path.join(RAIZ, "03-fichas-audiovisuales/frames")

ETAPA1 = {  # canal, id, título, estrato, duración, vistas (de las fichas de la Etapa 1)
    "B3SL_4TvsSQ": ("CuriosaMente", "cm", "¿Por qué tu apellido es tu apellido?", "2018 / top (E1)", 365, 8937343),
    "9yc4JIMcZQg": ("CuriosaMente", "cm", "Aztecas vs Mayas", "antiguo / top (E1)", 327, 8400000),
    "SS4AKi9vvFg": ("CuriosaMente", "cm", "¿Guerra Santa en México? La Cristiada", "2026 / baja (E1)", 811, 84000),
    "cO7FrGZed5w": ("CuriosaMente", "cm", "¿Por qué los planetas son redondos y por qué giran?", "≈2018 / media (E1)", 156, 0),
    "qOBcblzIQFU": ("CuriosaMente", "cm", "¿Quién fue el primer ser humano? Ep1", "2014-15 / Ep1 (E1)", 396, 132000),
    "zLAYGZeVTPQ": ("TED-Ed", "ted", "The myth of Hades and Persephone", "mito / alta (E1)", 333, 4100000),
    "fJBlEPOj4Fk": ("TED-Ed", "ted", "How did they build the Great Pyramid of Giza?", "historia-ingeniería / media (E1)", 333, 1800000),
    "s-kDttqywJ4": ("TED-Ed", "ted", "The twins who tricked the Maya gods of death", "mito / media (E1)", 297, 2200000),
    "Uj3_KqkI9Zo": ("TED-Ed", "ted", "The Infinite Hotel Paradox", "2014 / top (E1)", 360, 25000000),
    "JjhrN0FcHpM": ("TED-Ed", "ted", "Why is Queen Victoria so controversial? (History vs.)", "2026 / baja (E1)", 380, 381000),
}


def seg(t):
    try:
        m, s = str(t).split(":")[-2:]; return int(m) * 60 + float(s)
    except Exception:
        return None


def ppm_subs(tag, vid):
    p = os.path.join(TRANS, f"{tag}_{vid}.tsv")
    if not os.path.exists(p):
        for sub, etiqueta in (("transcripciones-locales", "local (Whisper, error ≈ 5 %)"), ("transcripciones-modelo", "modelo (transcripción API, error ≈ ±5 %)")):
            p = os.path.join(RAIZ, "03-fichas-audiovisuales", sub, f"{tag}_{vid}.tsv")
            if not os.path.exists(p):
                continue
            filas = []
            for line in open(p, encoding="utf-8"):
                if line.startswith("#") or "\t" not in line or "[sin voz]" in line:
                    continue
                t, txt = line.rstrip("\n").split("\t", 1); filas.append((seg(t), txt))
            if len(filas) >= 5:
                palabras = sum(len(x[1].split()) for x in filas)
                return round(60 * palabras / (filas[-1][0] - filas[0][0] + 3)), palabras, etiqueta
        return None, None, None
    filas = []
    for line in open(p, encoding="utf-8"):
        if line.startswith("#") or "\t" not in line:
            continue
        t, txt = line.rstrip("\n").split("\t", 1); filas.append((seg(t), txt))
    if len(filas) < 5:
        return None, None, None
    palabras = sum(len(x[1].split()) for x in filas)
    dur = filas[-1][0] - filas[0][0] + 3
    kind = open(p, encoding="utf-8").readline()
    return round(60 * palabras / dur), palabras, ("manual" if "manual" in kind else "asr")


def n_frames(tag4):
    return len([f for f in os.listdir(FRAMES) if f.startswith(tag4 + "_t")]) if os.path.isdir(FRAMES) else 0


def medicion_local(tag, vid, dur):
    """Mediciones de herramientas/medir_archivo_local.sh sobre el mp4 aportado por el usuario (si existe)."""
    d = os.path.join(RAIZ, "03-fichas-audiovisuales/local", f"{tag}_{vid}")
    if not os.path.isdir(d):
        return {}
    r = {}
    c = os.path.join(d, "cortes.txt")
    if os.path.exists(c) and dur:
        n = sum(1 for l in open(c) if l.strip()); r["cortes_medidos"] = n; r["cortes_por_min_medidos"] = round(n / (dur / 60), 1)
    lz = os.path.join(d, "loudness.txt")
    if os.path.exists(lz):
        t = open(lz).read()
        m = re.search(r"I:\s+(-?[\d.]+) LUFS", t); r["lufs"] = float(m.group(1)) if m else None
        m = re.search(r"LRA:\s+([\d.]+) LU", t); r["lra"] = float(m.group(1)) if m else None
    fr = os.path.join(d, "frames"); r["fotogramas_locales"] = len(os.listdir(fr)) if os.path.isdir(fr) else 0
    return r


def main():
    muestra = {r["id"]: r for r in csv.DictReader(open(MUESTRA, encoding="utf-8"))}
    filas, fichas, pares, personajes = [], [], [], []
    rutas = {}  # misma clave <tag>_<id>: la codificación local (Claude + Whisper + fotogramas) reemplaza a la de la API
    for path in sorted(glob.glob(os.path.join(J, "*.json"))) + sorted(glob.glob(os.path.join(RAIZ, "03-fichas-audiovisuales/codificacion-claude", "*.json"))):
        rutas[os.path.basename(path)] = path
    for path in sorted(rutas.values()):
        d = json.load(open(path, encoding="utf-8"))
        if "raw" in d or "gancho" not in d:
            print("malformado:", path); continue
        vid = d["_meta"]["video_id"]; tag = d["_meta"]["canal"]
        if vid in muestra:
            m = muestra[vid]; canal, titulo, estrato, dur, vistas = m["canal"], m["titulo"], m["estrato"], int(m["duracion_s"]), int(m["vistas"])
        elif vid in ETAPA1:
            canal, _, titulo, estrato, dur, vistas = ETAPA1[vid]
        else:
            canal, titulo, estrato, dur, vistas = tag, vid, "?", 0, 0
        g, e, p = d.get("gancho", {}), d.get("esqueleto", {}), d.get("protagonista", {})
        an = d.get("analogias", []) or []; hu = d.get("humor", {}) or {}; tx = d.get("texto_en_pantalla", {}) or {}
        mr = d.get("material_real", {}) or {}; ci = d.get("cierre", {}) or {}; na = d.get("narracion", {}) or {}
        mo = d.get("montaje", {}) or {}; es = d.get("estilo_visual", {}) or {}; pj = d.get("personajes", []) or []
        dur_min = max(dur, 1) / 60 if dur else None
        ppm, palabras, kind = ppm_subs(tag, vid)
        tag4 = f"{tag}_{vid[:4]}"
        nf = n_frames(tag4)
        ml = medicion_local(tag, vid, dur)
        cv, cvis = len(hu.get("chistes_verbales", []) or []), len(hu.get("chistes_visuales", []) or [])
        fila = {
            "canal": canal, "tag": tag, "id": vid, "titulo": titulo, "estrato": estrato, "duracion_s": dur, "vistas": vistas,
            "gancho_tipo": g.get("tipo"), "gancho_t_pregunta": g.get("t_pregunta_titulo_dicha"),
            "esqueleto_tipo": e.get("tipo"), "n_secciones": len(e.get("secciones", []) or []),
            "rotulos_en_pantalla": sum(1 for s in (e.get("secciones") or []) if str(s.get("rotulo_en_pantalla", "no")).lower() not in ("no", "", "no determinable")),
            "protagonista_tipo": p.get("tipo") if p.get("existe") else "ninguno",
            "n_personajes": len(pj), "personajes_que_hablan": sum(1 for x in pj if x.get("habla") is True),
            "n_analogias": len(an), "analogias_dibujadas": sum(1 for a in an if a.get("se_dibuja_literalmente") is True),
            "texto_pct": tx.get("proporcion_estimada_de_tiempo_con_texto"), "texto_tipos": "|".join(tx.get("tipos", []) or []),
            "material_real": "sí" if mr.get("usa_fotos_o_video_real") is True else "no", "material_real_n": len(mr.get("ejemplos", []) or []),
            "material_real_con_credito": sum(1 for x in (mr.get("ejemplos") or []) if str(x.get("credito_visible", "no")).lower() not in ("no", "", "no determinable")),
            "chistes_verbales": cv, "chistes_visuales": cvis,
            "chistes_por_min": round((cv + cvis) / dur_min, 2) if dur_min else None,
            "cierre_tipos": "|".join(ci.get("tipo", []) or []), "cierre_desde": ci.get("desde"),
            "n_voces": na.get("n_voces"), "ppm_modelo": na.get("ppm_estimado"), "ppm_subtitulos": ppm, "subs_tipo": kind,
            "acotaciones": len(na.get("acotaciones_o_cambios_de_voz", []) or []),
            "cortes_por_min_modelo": mo.get("cortes_por_minuto"), "transiciones": "|".join(mo.get("transiciones_tipicas", []) or []),
            "tecnica": es.get("tecnica"), "camara": es.get("camara"), "personajes_dibujados": es.get("personajes_dibujados"),
            "sfx_modelo_n": len((d.get("sonido_no_verificado") or {}).get("sfx", []) or []),
            "cortes_por_min_medidos": ml.get("cortes_por_min_medidos"), "lufs": ml.get("lufs"), "lra": ml.get("lra"),
            "modelo": d["_meta"].get("model"), "fuente_api": d["_meta"].get("fuente", "URL de YouTube"),
            "fotogramas": nf + ml.get("fotogramas_locales", 0), "evidencia": "API" + ("+fotogramas" if nf or ml.get("fotogramas_locales") else "") + ("+subtítulos" if ppm else "") + ("+medición local" if ml else ""),
            "tokens_video": re.search(r"modality='video', tokens=(\d+)", d["_meta"].get("usage", "")).group(1) if re.search(r"modality='video', tokens=(\d+)", d["_meta"].get("usage", "")) else "",
        }
        filas.append(fila)
        for a in an:
            pares.append({"canal": canal, "id": vid, "t": a.get("t"), "concepto": a.get("concepto"), "metafora": a.get("metafora_u_objeto_cotidiano"), "dibujada": a.get("se_dibuja_literalmente"), "estado": a.get("estado")})
        for x in pj:
            personajes.append({"canal": canal, "id": vid, "descripcion_visual": x.get("descripcion_visual"), "rol": x.get("rol"), "n_apariciones": len(x.get("apariciones", []) or []), "habla": x.get("habla")})
        # ficha corta
        secs = "; ".join(f"{s.get('desde')}-{s.get('hasta')} {s.get('titulo_o_tema')}" + (f" [rótulo: {s.get('rotulo_en_pantalla')}]" if str(s.get('rotulo_en_pantalla','no')).lower() not in ('no','','no determinable') else "") for s in (e.get("secciones") or [])[:12])
        fichas.append(f"""### {canal} · {titulo} (`{vid}`, {estrato}, {dur // 60}:{dur % 60:02d}, {vistas:,} vistas)
Evidencia: {fila['evidencia']} ({nf} fotogramas; subtítulos {kind or 'no capturados'}). Todo lo no marcado como fotograma/subtítulo es INFERENCIA DE MODELO (Gemini, fps 1).
- **Gancho** ({g.get('estado')}): {g.get('tipo')}; pregunta-título dicha en {g.get('t_pregunta_titulo_dicha')}. Primeros 15 s: {g.get('primeros_15s_que_pasa')}
- **Esqueleto** ({e.get('estado')}): {e.get('tipo')}, {len(e.get('secciones', []) or [])} secciones: {secs}
- **Protagonista**: {p.get('tipo') if p.get('existe') else 'ninguno'} — {p.get('descripcion', '')}
- **Personajes** ({len(pj)}): {'; '.join(f"{x.get('descripcion_visual')} ({x.get('rol')}, {len(x.get('apariciones', []) or [])} apariciones)" for x in pj[:6])}
- **Analogías** ({len(an)}, dibujadas {fila['analogias_dibujadas']}): {'; '.join(f"{a.get('t')} {a.get('concepto')} → {a.get('metafora_u_objeto_cotidiano')}" for a in an[:8])}
- **Texto en pantalla**: {tx.get('proporcion_estimada_de_tiempo_con_texto')}; tipos: {', '.join(tx.get('tipos', []) or [])}; ejemplos: {'; '.join(f"{x.get('t')} «{x.get('texto')}»" for x in (tx.get('ejemplos') or [])[:5])}
- **Material real**: {fila['material_real']} ({fila['material_real_n']} ejemplos, {fila['material_real_con_credito']} con crédito): {'; '.join(f"{x.get('t')} {x.get('que')}" for x in (mr.get('ejemplos') or [])[:4])}
- **Humor**: {cv} verbales, {cvis} visuales ({fila['chistes_por_min']} /min): {'; '.join(f"{x.get('t')} «{x.get('cita')}»" for x in (hu.get('chistes_verbales') or [])[:4])} {'; '.join(f"{x.get('t')} {x.get('que')}" for x in (hu.get('chistes_visuales') or [])[:3])}
- **Cierre** desde {ci.get('desde')}: {', '.join(ci.get('tipo', []) or [])}. «{ci.get('cita', '')}»
- **Narración**: {na.get('n_voces')} voz/voces ({na.get('genero_voz')}), tono {na.get('tono')}; ppm según modelo {na.get('ppm_estimado')}, según subtítulos {ppm or 'n/d'}; acotaciones: {'; '.join(f"{x.get('t')} {x.get('que')}" for x in (na.get('acotaciones_o_cambios_de_voz') or [])[:4])}
- **Montaje** ({mo.get('estado')}): ~{mo.get('cortes_por_minuto')} cortes/min; {', '.join(mo.get('transiciones_tipicas', []) or [])}
- **Medición local** (mp4 aportado por el usuario): {('cortes duros medidos ' + str(fila['cortes_por_min_medidos']) + '/min (escena > 0,3); ' + str(fila['lufs']) + ' LUFS, LRA ' + str(fila['lra']) + ' LU; hoja de contacto en 03-fichas-audiovisuales/local/' + tag + '_' + vid + '/hoja.jpg') if ml else 'no hay archivo local'}. Modelo: {fila['modelo']} ({fila['fuente_api']})
- **Estilo**: {es.get('tecnica')}; {es.get('paleta')}; fondo {es.get('fondo_tipico')}; cámara {es.get('camara')}
- **Sonido (ESCUCHA DE MODELO, no verificada)**: {fila['sfx_modelo_n']} SFX descritos; música: {'; '.join(f"{x.get('desde')}-{x.get('hasta')} {x.get('caracter')} ({x.get('nivel')})" for x in ((d.get('sonido_no_verificado') or {}).get('musica') or [])[:3])}
- No procesado: {d.get('no_procesado')}
""")
    if not filas:
        print("sin JSON"); return
    os.makedirs(os.path.join(RAIZ, "04-narrativa"), exist_ok=True)
    cols = list(filas[0].keys())
    with open(os.path.join(RAIZ, "03-fichas-audiovisuales/codificacion-etapa-2.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols); w.writeheader(); w.writerows(filas)
    with open(os.path.join(RAIZ, "04-narrativa/pares-concepto-metafora.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["canal", "id", "t", "concepto", "metafora", "dibujada", "estado"]); w.writeheader(); w.writerows(pares)
    with open(os.path.join(RAIZ, "04-narrativa/personajes-por-video.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["canal", "id", "descripcion_visual", "rol", "n_apariciones", "habla"]); w.writeheader(); w.writerows(personajes)
    orden = {"CuriosaMente": 0, "TED-Ed": 1}
    fichas_ord = sorted(zip(filas, fichas), key=lambda x: (orden.get(x[0]["canal"], 2), x[0]["canal"], x[0]["estrato"]))
    with open(os.path.join(RAIZ, "03-fichas-audiovisuales/fichas-etapa-2.md"), "w", encoding="utf-8") as f:
        f.write("# Fichas comparables de la Etapa 2 (generadas por `herramientas/compilar_codificacion.py`)\n\nFuente principal: codificación con la API de Gemini (fps 1, audio incluido), verificada parcialmente con fotogramas y subtítulos capturados en el navegador. Libro de códigos en `99-registro/plan-etapa-2.md`. Las fichas largas de la Etapa 1 siguen en `fichas-curiosamente.md` y `fichas-teded.md`.\n\n")
        for _, t in fichas_ord: f.write(t + "\n")
    # tablas por canal
    por = collections.defaultdict(list)
    for r in filas: por[r["canal"]].append(r)
    def frec(rows, k):
        c = collections.Counter(str(r.get(k)) for r in rows); n = len(rows)
        return ", ".join(f"{a} {b}/{n}" for a, b in c.most_common(4))
    def med(rows, k):
        v = [float(r[k]) for r in rows if r.get(k) not in (None, "", "None")]
        return f"{statistics.median(v):.1f} (n={len(v)})" if v else "n/d"
    L = ["# Tablas de la Etapa 2 por canal (generadas; n = videos codificados)\n", "Lectura: valores de la API de Gemini salvo `ppm_subtitulos` (subtítulos reales). INFERENCIA DE MODELO agregada; ver fichas para el detalle.\n"]
    for k, nombre in (("gancho_tipo", "Gancho"), ("esqueleto_tipo", "Esqueleto"), ("protagonista_tipo", "Protagonista"), ("tecnica", "Técnica visual"), ("camara", "Cámara"), ("material_real", "Material real"), ("cierre_tipos", "Cierre")):
        L.append(f"\n## {nombre}\n\n| Canal | n | Frecuencias |\n|---|---|---|")
        for canal, rows in sorted(por.items(), key=lambda x: orden.get(x[0], 2)): L.append(f"| {canal} | {len(rows)} | {frec(rows, k)} |")
    L.append("\n## Medianas\n\n| Canal | n | secciones | analogías | % dibujadas | chistes/min | texto % | ppm subtítulos | ppm modelo | cortes/min (modelo) | cortes duros/min (medidos) | LUFS (medido) | personajes | voces |\n|---|---|---|---|---|---|---|---|---|---|---|---|---|---|")
    for canal, rows in sorted(por.items(), key=lambda x: orden.get(x[0], 2)):
        na_, nd = sum(r["n_analogias"] for r in rows), sum(r["analogias_dibujadas"] for r in rows)
        txt = [float(m.group(0)) for m in (re.search(r"\d+(?:\.\d+)?", str(r.get("texto_pct") or "")) for r in rows) if m]  # primer número del rango ("25–62 %" → 25)
        L.append(f"| {canal} | {len(rows)} | {med(rows,'n_secciones')} | {med(rows,'n_analogias')} | {round(100*nd/na_) if na_ else 'n/d'} % | {med(rows,'chistes_por_min')} | {statistics.median(txt):.0f} % | {med(rows,'ppm_subtitulos')} | {med(rows,'ppm_modelo')} | {med(rows,'cortes_por_min_modelo')} | {med(rows,'cortes_por_min_medidos')} | {med(rows,'lufs')} | {med(rows,'n_personajes')} | {med(rows,'n_voces')} |")
    with open(os.path.join(RAIZ, "04-narrativa/tablas-etapa-2.md"), "w", encoding="utf-8") as f: f.write("\n".join(L) + "\n")
    print(f"{len(filas)} videos compilados; {len(pares)} pares concepto→metáfora; {len(personajes)} personajes")


if __name__ == "__main__":
    main()
