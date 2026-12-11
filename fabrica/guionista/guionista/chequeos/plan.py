"""Chequeos del plan (biblia + escaleta): C03, C04, C05, C08 y C09. Sin archivos ni LLM."""

import math

from guionista.modelos import Biblia, Escaleta, Severidad, Violacion

MINIMO_CAMBIO_CARGA = 0.7
FRACCION_FINAL = 0.4


def _violacion(
    codigo: str, detalle: str, escena: str | None, severidad: Severidad = "error"
) -> Violacion:
    return Violacion(
        codigo=codigo, severidad=severidad, escena=escena, detalle=detalle, alcance="plan"
    )


def c03_hilos(escaleta: Escaleta) -> list[Violacion]:
    """Cada hilo se abre antes de cerrarse y se cierra en una escena posterior."""
    resultado: list[Violacion] = []
    escenas = escaleta.escenas
    for i, ficha in enumerate(escenas):
        for hilo in ficha.hilos_cierra:
            if not any(hilo in anterior.hilos_abre for anterior in escenas[:i]):
                resultado.append(
                    _violacion("C03", f"{ficha.id} cierra {hilo} sin abrirlo antes", ficha.id)
                )
        for hilo in ficha.hilos_abre:
            if not any(hilo in posterior.hilos_cierra for posterior in escenas[i + 1 :]):
                resultado.append(
                    _violacion(
                        "C03",
                        f"{ficha.id} abre {hilo} y ninguna escena posterior lo cierra",
                        ficha.id,
                    )
                )
    return resultado


def c04_humor(escaleta: Escaleta) -> list[Violacion]:
    """Cada chiste preparado tiene su remate en la misma escena o en una posterior."""
    resultado: list[Violacion] = []
    escenas = escaleta.escenas
    for i, ficha in enumerate(escenas):
        for chiste in ficha.preparaciones:
            if not any(chiste in posterior.remates for posterior in escenas[i:]):
                resultado.append(
                    _violacion(
                        "C04", f"{ficha.id} prepara {chiste} y su remate nunca llega", ficha.id
                    )
                )
    return resultado


def c05_cambio_valor(escaleta: Escaleta) -> list[Violacion]:
    """Las escenas cambian de carga; menos del 70 % que cambie es un error del plan."""
    resultado: list[Violacion] = []
    sin_cambio = [f for f in escaleta.escenas if f.carga_inicial == f.carga_final]
    for ficha in sin_cambio:
        resultado.append(
            _violacion(
                "C05",
                f"{ficha.id} no cambia de carga ({ficha.carga_inicial} → {ficha.carga_final})",
                ficha.id,
                "aviso",
            )
        )
    n = len(escaleta.escenas)
    proporcion = (n - len(sin_cambio)) / n
    if proporcion < MINIMO_CAMBIO_CARGA:
        resultado.append(
            _violacion(
                "C05",
                f"solo {proporcion:.0%} de las escenas cambia de carga (mínimo 70 %)",
                None,
            )
        )
    return resultado


def c08_tension(escaleta: Escaleta) -> list[Violacion]:
    """La tensión máxima cae en el último 40 % y nunca se estanca tres escenas seguidas."""
    resultado: list[Violacion] = []
    escenas = escaleta.escenas
    n = len(escenas)
    inicio = n - math.ceil(FRACCION_FINAL * n)
    maxima = max(f.tension for f in escenas)
    if not any(f.tension == maxima for f in escenas[inicio:]):
        resultado.append(
            _violacion(
                "C08",
                f"la tensión máxima ({maxima}) no aparece en el último 40 % "
                f"(desde {escenas[inicio].id})",
                None,
            )
        )
    for i in range(2, n):
        trio = escenas[i - 2 : i + 1]
        if len({f.tension for f in trio}) == 1:
            resultado.append(
                _violacion(
                    "C08",
                    f"{trio[0].id}–{trio[2].id} tienen la misma tensión ({trio[0].tension})",
                    trio[2].id,
                )
            )
    return resultado


def c09_hitos(biblia: Biblia, escaleta: Escaleta) -> list[Violacion]:
    """Cada hito aparece en alguna ficha, y sus afirmaciones en las fichas que lo llevan."""
    resultado: list[Violacion] = []
    for hito in biblia.hitos:
        fichas = [f for f in escaleta.escenas if hito.id in f.hitos]
        if not fichas:
            resultado.append(_violacion("C09", f"ninguna escena lleva el hito {hito.id}", None))
            continue
        cubiertas = {a for f in fichas for a in f.afirmaciones}
        for afirmacion in hito.afirmaciones:
            if afirmacion not in cubiertas:
                resultado.append(
                    _violacion(
                        "C09",
                        f"la afirmación {afirmacion} del hito {hito.id} no está en sus escenas "
                        f"({', '.join(f.id for f in fichas)})",
                        fichas[0].id,
                    )
                )
    return resultado


def chequear_plan(biblia: Biblia, escaleta: Escaleta) -> list[Violacion]:
    return [
        *c03_hilos(escaleta),
        *c04_humor(escaleta),
        *c05_cambio_valor(escaleta),
        *c08_tension(escaleta),
        *c09_hitos(biblia, escaleta),
    ]
