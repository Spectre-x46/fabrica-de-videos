#!/usr/bin/env python3
"""Arma una escena de un episodio como proyecto de HyperFrames independiente (render por escena).

Uso: python3 -I armar_escena.py <produccion/> <S01> [--salida <dir>] [--fps 30]
Lee:
  produccion/tiempos.json            anclas medidas en la voz (fabrica/herramientas/anclas.py) y límites de cada escena
  produccion/escenas/S01/escena.json {"recursos": {"nombre-publicado": "ruta relativa a produccion/"}}
  produccion/escenas/S01/marcado.html  capas de la escena (usar {{BASE}} delante de cada recurso)
  produccion/escenas/S01/construir.js  function construir(tl, q, T, U) { … }  (U = utiles() de fabrica/componentes/base.js)
Escribe <salida>/index.html (+ gsap, componentes, fuentes y recursos) con la duración exacta de la escena, cuantizada a
cuadros para que al unir las escenas el total coincida con la voz. T = {ancla: segundos desde el inicio de la escena,
dur: duración}. Las anclas de la escena son las que empiezan por "<s01>_" en tiempos.json; T también trae las de las
demás escenas con su nombre completo (para transiciones que anticipan).
Verticales: --ancho 1080 --alto 1920 (la .camara pasa a 1210×2150). Subtítulos: "subtitulos" en escena.json.
Renderizar: cd fabrica/prueba-motores/hyperframes && env -u GEMINI_API_KEY DRI_PRIME=1 npx --no-install hyperframes render <salida> -o x.mp4
"""
import argparse, json, os, shutil, importlib.util, re, sys
from pathlib import Path

FAB = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
COMP = os.path.join(FAB, "componentes")
GSAP = os.path.join(FAB, "prueba-motores", "hyperframes", "node_modules", "gsap", "dist", "gsap.min.js")


def cargar_helper(nombre):
    ruta = Path(__file__).resolve().parents[1] / "productor" / "productor" / (nombre + ".py")
    spec = importlib.util.spec_from_file_location("_productor_" + nombre, ruta)
    modulo = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = modulo
    spec.loader.exec_module(modulo)
    return modulo


RECURSOS = cargar_helper("recursos")
ANCLAS = cargar_helper("anclas")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("produccion"); ap.add_argument("escena"); ap.add_argument("--salida"); ap.add_argument("--fps", type=int, default=30)
    ap.add_argument("--ancho", type=int, default=1920); ap.add_argument("--alto", type=int, default=1080)   # 1080×1920 para verticales
    ap.add_argument("--modo", choices=["preview", "produccion"], default="produccion")
    a = ap.parse_args()
    if not re.fullmatch(r"[A-Za-z0-9_-]+", a.escena) or min(a.fps, a.ancho, a.alto) <= 0:
        raise RECURSOS.ErrorRecursos("argumento_invalido", a.escena, 2)
    P = os.path.abspath(a.produccion); E = os.path.join(P, "escenas", a.escena)
    sal = os.path.abspath(a.salida or os.path.join(P, "render", a.escena))
    T0 = json.loads((Path(P) / "tiempos.json").read_text(encoding="utf-8"))
    ANCLAS.validar_tiempos(T0, a.modo, P)
    ini, fin = T0["escenas"][a.escena]
    q = lambda s: round(s * a.fps) / a.fps
    ini, fin = q(ini), q(fin); dur = round(fin - ini, 4)
    pref = a.escena.lower() + "_"
    T = {k[len(pref):] if k.startswith(pref) else k: round(v - ini, 3) for k, v in T0["anclas"].items()}
    T["dur"] = dur
    cfg = json.loads((Path(E) / "escena.json").read_text(encoding="utf-8"))
    copias = RECURSOS.inventariar(P, cfg.get("recursos", {}), COMP, GSAP)
    sal_final = sal
    origenes = [*copias.values(), Path(COMP) / "base.css", Path(COMP) / "base.js",
                Path(E) / "escena.json", Path(E) / "marcado.html", Path(E) / "construir.js"]
    with RECURSOS.escena_temporal(sal_final, origenes) as sal:
        for pub, origen in copias.items():
            destino = Path(sal) / pub
            destino.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(origen, destino)
        css = (Path(COMP) / "base.css").read_text(encoding="utf-8").replace("{{BASE}}", "")
        extra_css = os.path.join(E, "escena.css")
        if os.path.exists(extra_css): css += "\n" + Path(extra_css).read_text(encoding="utf-8").replace("{{BASE}}", "")
        base_js = (Path(COMP) / "base.js").read_text(encoding="utf-8")
        marcado = (Path(E) / "marcado.html").read_text(encoding="utf-8").replace("{{BASE}}", "")
        # subtítulos opcionales: "subtitulos": "ruta a <voz>.palabras.json" (relativa a produccion/); se pasan relativos a la escena
        palabras = []
        if cfg.get("subtitulos"):
            for w in json.loads((Path(P) / cfg["subtitulos"]).read_text(encoding="utf-8")):
                if ini - 0.05 <= w["ini"] < fin: palabras.append({"p": w["p"], "ini": round(w["ini"] - ini, 3), "fin": round(w["fin"] - ini, 3)})
        vertical = a.alto > a.ancho
        construir = (Path(E) / "construir.js").read_text(encoding="utf-8")
        html = f"""<!doctype html>
    <html lang="es"><head><meta charset="UTF-8"><meta name="viewport" content="width={a.ancho}, height={a.alto}">
    <script src="gsap.min.js"></script>
    <style>body{{margin:0}}
    {css}</style></head>
    <body>
    <div id="raiz" class="{"vertical" if vertical else ""}" style="width:{a.ancho}px;height:{a.alto}px" data-composition-id="main" data-start="0" data-duration="{dur}" data-width="{a.ancho}" data-height="{a.alto}" data-fps="{a.fps}">
    {marcado}
    </div>
    <script>
    window.FORMATO = {{ w: {a.ancho}, h: {a.alto} }};
    window.PALABRAS = {json.dumps(palabras, ensure_ascii=False)};
    {base_js}
    {construir}
    window.__timelines = window.__timelines || {{}};
    const tl = gsap.timeline({{ paused: true }});
    const q = gsap.utils.selector(document);
    const T = {json.dumps(T)};
    construir(tl, q, T, utiles(tl, q, T.dur));
    tl.set({{}}, {{}}, T.dur);   // la línea de tiempo dura exactamente la escena
    window.__timelines.main = tl;
    </script>
    </body></html>
    """
        (Path(sal) / "index.html").write_text(html, encoding="utf-8")
        (Path(sal) / "escena-meta.json").write_text(json.dumps(dict(escena=a.escena, ini=ini, fin=fin, dur=dur, fps=a.fps, ancho=a.ancho, alto=a.alto), indent=1), encoding="utf-8")
    print(f"ok {a.escena}: {dur} s ({ini}–{fin}) → {sal_final}")


if __name__ == "__main__":
    try:
        main()
    except ANCLAS.ErrorAnclas as error:
        print(json.dumps(dict(ok=False, code=error.codigo)), file=sys.stderr)
        raise SystemExit(error.salida)
    except RECURSOS.ErrorRecursos as error:
        print(json.dumps(dict(ok=False, code=error.codigo, path=error.ruta)), file=sys.stderr)
        raise SystemExit(error.salida)
    except (ValueError, KeyError, TypeError) as error:
        print(json.dumps(dict(ok=False, code="entrada_invalida")), file=sys.stderr)
        raise SystemExit(2)
    except OSError as error:
        print(json.dumps(dict(ok=False, code="recurso_o_escritura_fallida")), file=sys.stderr)
        raise SystemExit(3)
