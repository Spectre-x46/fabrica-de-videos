#!/usr/bin/env python3
"""Tiempos de las anclas visuales de un episodio, sacados de la voz real (palabras de Whisper).

Uso: python3 -I anclas.py <anclas.json> <palabras.json> <salida tiempos.json> [--locucion guion-locucion.md --segmentos voz.segmentos.json]
  anclas.json: lista ordenada de {"id": "placa", "escena": "S01", "dice": "la placa dice"} (palabras tal como las
  transcribe Whisper: los números en cifras, p. ej. "1962"). Se buscan en orden, cada una después de la anterior.
Salida: {"anclas": {id: segundos}, "escenas": {S01: [ini, fin]}, "fin": s}. Con --locucion y --segmentos, las escenas
son los encabezados `## Sxx` del guion de locución con sus tiempos reales; avisa de las anclas no encontradas
(se interpolan entre sus vecinas para que la escena se pueda armar igual, y se marcan).
Sirve para cualquier episodio: reemplaza a las anclas fijas del minuto de prueba (prueba-motores/escena/tiempos.py).
"""
import argparse, json, re, unicodedata, importlib.util, sys, tempfile, os
from pathlib import Path


def cargar_helper():
    ruta = Path(__file__).resolve().parents[1] / "productor/productor/anclas.py"
    spec = importlib.util.spec_from_file_location("_productor_anclas", ruta)
    modulo = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = modulo
    spec.loader.exec_module(modulo)
    return modulo


CONTROL = cargar_helper()


def norm(p):
    p = unicodedata.normalize("NFD", p.lower())
    return re.sub(r"[^a-z0-9ñ]", "", "".join(c for c in p if unicodedata.category(c) != "Mn"))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("anclas"); ap.add_argument("palabras"); ap.add_argument("salida"); ap.add_argument("--segmentos"); ap.add_argument("--locucion")
    ap.add_argument("--modo", choices=["preview", "produccion"], default="produccion")
    ap.add_argument("--excepciones"); ap.add_argument("--voz")
    a = ap.parse_args()
    if any(part.startswith(".env") for ruta in (a.anclas, a.palabras, a.segmentos, a.locucion, a.excepciones, a.voz) if ruta for part in Path(ruta).resolve().parts):
        raise CONTROL.ErrorAnclas("ruta_protegida")
    A = json.loads(Path(a.anclas).read_text(encoding="utf-8"))
    W = json.loads(Path(a.palabras).read_text(encoding="utf-8"))
    CONTROL.validar_palabras(W)
    if not isinstance(A, list) or not A or len({x["id"] for x in A}) != len(A):
        raise CONTROL.ErrorAnclas("anclas_invalidas")
    if bool(a.segmentos) != bool(a.locucion):
        raise CONTROL.ErrorAnclas("locucion_y_segmentos_requeridos")
    n = [norm(w["p"]) for w in W]
    T, faltan, i = {}, [], 0
    for anc in A:
        buscar = [norm(x) for x in anc["dice"].split() if norm(x)]
        k = len(buscar)
        if not k: raise CONTROL.ErrorAnclas("texto_ancla_vacio")
        j = next((j for j in range(i, len(n) - k + 1) if n[j:j + k] == buscar), None)
        if j is None:
            faltan.append(anc["id"]); continue
        T[anc["id"]] = round(W[j]["ini"], 3); i = j + 1
    # interpolar las que faltan entre sus vecinas encontradas
    ids = [x["id"] for x in A]
    for f in faltan:
        k = ids.index(f)
        prev = next((T[ids[m]] for m in range(k - 1, -1, -1) if ids[m] in T), 0.0)
        sig = next((T[ids[m]] for m in range(k + 1, len(ids)) if ids[m] in T), W[-1]["fin"])
        T[f] = round((prev + sig) / 2, 3)
    T = {x["id"]: T[x["id"]] for x in A}
    esc = {}
    if a.segmentos and a.locucion:   # escena = del primer bloque de su encabezado al primero de la siguiente
        segs = json.loads(Path(a.segmentos).read_text(encoding="utf-8")); nombres, cuenta = [], []
        for l in Path(a.locucion).read_text(encoding="utf-8").splitlines():
            if l.startswith("## "): nombres.append(l[3:].split("·")[0].strip()); cuenta.append(0)
            elif re.match(r"\s*\{[\w>]+\}", l) and cuenta: cuenta[-1] += 1
        if not cuenta or not all(cuenta) or sum(cuenta) != len(segs):
            raise CONTROL.ErrorAnclas("segmentos_no_coinciden")
        CONTROL.validar_palabras([dict(p="segmento", ini=s["ini"], fin=s["fin"]) for s in segs])
        k = 0
        for nom, c in zip(nombres, cuenta):
            ini = segs[k]["ini"]; k += c
            esc[nom] = [round(ini, 3), round(segs[k]["ini"] if k < len(segs) else W[-1]["fin"] + 0.5, 3)]
    else:
        nombres = list(dict.fromkeys(x["escena"] for x in A if x.get("escena")))
        for indice, nombre in enumerate(nombres):
            primeros = [x["id"] for x in A if x.get("escena") == nombre]
            ini = T[primeros[0]]
            siguiente = next((T[x["id"]] for x in A if indice + 1 < len(nombres) and x.get("escena") == nombres[indice + 1]), W[-1]["fin"] + .5)
            esc[nombre] = [ini, siguiente]
    out = dict(anclas=T, escenas=esc, fin=round(W[-1]["fin"], 3), interpoladas=faltan, modo=a.modo, escenas_de_anclas={x["id"]: x.get("escena") for x in A})
    if a.excepciones:
        CONTROL.aplicar_excepciones(out, json.loads(Path(a.excepciones).read_text(encoding="utf-8")), a.voz, a.palabras, Path(a.salida).parent)
    CONTROL.validar_tiempos(out, a.modo, Path(a.salida).parent)
    # anclas.json sigue el orden del guion: si una ancla cae antes que la anterior, se emparejó con otra aparición de la
    # palabra (ep. 003, 06-11-2026: Whisper omitió «Tres.» y el ancla saltó al «uno de los tres» siguiente).
    fuera = [(A[i]["id"], A[i + 1]["id"]) for i in range(len(A) - 1) if out["anclas"][A[i + 1]["id"]] < out["anclas"][A[i]["id"]]]
    if fuera and a.modo == "produccion":
        print(json.dumps(dict(ok=False, code="anclas_fuera_de_orden", pares=fuera), ensure_ascii=False), file=sys.stderr)
        raise SystemExit(3)
    destino = Path(a.salida).resolve()
    protegidos = [Path(p).resolve() for p in (a.anclas, a.palabras, a.segmentos, a.locucion, a.voz, a.excepciones) if p]
    if destino in protegidos or destino.name.startswith(".env"):
        raise CONTROL.ErrorAnclas("salida_protegida")
    destino.parent.mkdir(parents=True, exist_ok=True)
    temporal = None
    try:
        with tempfile.NamedTemporaryFile("w", dir=destino.parent, suffix=".json", delete=False, encoding="utf-8") as h:
            temporal = Path(h.name)
            json.dump(out, h, ensure_ascii=False, indent=1); h.flush(); os.fsync(h.fileno())
        os.replace(temporal, destino)
    finally:
        if temporal: temporal.unlink(missing_ok=True)
    print(f"{len(A) - len(faltan)}/{len(A)} anclas encontradas" + (f"; interpoladas: {', '.join(out['interpoladas'])}" if out["interpoladas"] else ""))


if __name__ == "__main__":
    try:
        main()
    except CONTROL.ErrorAnclas as error:
        print(json.dumps(dict(ok=False, code=error.codigo)), file=sys.stderr)
        raise SystemExit(error.salida)
    except (ValueError, KeyError, TypeError, IndexError):
        print(json.dumps(dict(ok=False, code="entrada_invalida")), file=sys.stderr)
        raise SystemExit(2)
    except OSError:
        print(json.dumps(dict(ok=False, code="entrada_o_escritura_fallida")), file=sys.stderr)
        raise SystemExit(3)
