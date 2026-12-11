"""Adaptar los formatos reales de revisar_textos, revisar_camara y quietud."""

import math

from productor.esquemas import ErrorDatos, exigir, texto


def numero(valor):
    exigir(type(valor) in (int, float) and math.isfinite(valor) and valor >= 0)
    return valor


def intervalo(inicio, fin, duracion):
    numero(inicio)
    numero(fin)
    exigir(0 <= inicio <= fin <= duracion + 1e-6, "hallazgo_fuera_de_rango")


def parsear(tipo, datos, escena, duracion):
    exigir(isinstance(datos, dict))
    if tipo != "quietud":
        exigir(datos.get("escena") == escena, "escena_informe_no_corresponde")
    resultado = []
    if tipo == "texto":
        exigir(isinstance(datos.get("problemas"), list))
        numero(datos.get("dur"))
        exigir(abs(datos["dur"] - duracion) < 0.05, "duracion_informe_no_corresponde")
        for problema in datos["problemas"]:
            texto(problema["tipo"])
            exigir(isinstance(problema["intervalos"], list) and bool(problema["intervalos"]))
            for tramo in problema["intervalos"]:
                exigir(isinstance(tramo, list) and len(tramo) == 3)
                intervalo(tramo[0], tramo[1], duracion)
                resultado.append(
                    dict(
                        kind=tipo,
                        severity="error",
                        start=tramo[0],
                        end=tramo[1],
                        rule=problema["tipo"],
                    )
                )
        avisos = datos.get("avisos_gsap")
        exigir(type(avisos) is int and avisos >= 0)
        if avisos:
            resultado.append(
                dict(kind=tipo, severity="error", start=0, end=duracion, rule="avisos_gsap")
            )
    elif tipo == "camara":
        exigir(isinstance(datos.get("movimientos"), list) and isinstance(datos.get("marcas"), list))
        for marca in datos["marcas"]:
            texto(marca["tipo"])
            t = numero(marca["t"])
            intervalo(t, t, duracion)
            resultado.append(
                dict(kind=tipo, severity="marca_intencion", start=t, end=t, rule=marca["tipo"])
            )
    elif tipo == "quietud":
        exigir(isinstance(datos.get("tramos"), list))
        for tramo in datos["tramos"]:
            intervalo(tramo["start"], tramo["end"], duracion)
            resultado.append(
                dict(
                    kind=tipo,
                    severity="marca_intencion",
                    start=tramo["start"],
                    end=tramo["end"],
                    rule="quietud",
                )
            )
    else:
        raise ErrorDatos("tipo_qa_desconocido")
    for indice, hallazgo in enumerate(resultado):
        hallazgo["id"] = f"{tipo}-{indice:03d}"
    return resultado
