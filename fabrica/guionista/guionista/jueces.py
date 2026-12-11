"""Jueces LLM: rúbrica con citas verificadas contra el guion y juez de hechos.

Un puntaje vale solo si su cita aparece en la narración: es la defensa contra un juez que inventa.
"""

from guionista.etapas import formatear_afirmaciones, json_de
from guionista.llm.estructurado import Gateway
from guionista.modelos import (
    CRITERIOS,
    Afirmacion,
    Biblia,
    FrasesSinRespaldo,
    Guion,
    Puntaje,
    Rubrica,
    Violacion,
)
from guionista.plantillas import cargar_plantilla, esquema_de


def normalizar(texto: str) -> str:
    return " ".join(texto.split())


def texto_para_jueces(guion: Guion) -> str:
    return "\n\n".join(f"## {e.id} · {e.titulo}\n{e.narracion()}" for e in guion.escenas)


def _narracion_completa(guion: Guion) -> str:
    return normalizar(" ".join(e.narracion() for e in guion.escenas))


def cita_valida(cita: str, guion: Guion) -> bool:
    cita = normalizar(cita)
    return bool(cita) and cita in _narracion_completa(guion)


def _aviso(detalle: str, escena: str | None = None) -> Violacion:
    return Violacion(
        codigo="C13", severidad="aviso", escena=escena, detalle=detalle, alcance="plan"
    )


def juzgar_rubrica(
    gateway: Gateway, guion: Guion, biblia: Biblia | None
) -> tuple[list[Puntaje], list[Violacion]]:
    plantilla = cargar_plantilla("juez-rubrica")
    sistema, mensaje = plantilla.render(
        criterios=", ".join(CRITERIOS),
        biblia=json_de(biblia) if biblia else "no disponible",
        guion=texto_para_jueces(guion),
        esquema=esquema_de(Rubrica),
    )
    primera = gateway.pedir("juez_rubrica", Rubrica, sistema, mensaje, plantilla.version).puntajes
    respuestas = [primera]
    invalidas = [p for p in primera if not cita_valida(p.cita, guion)]
    if invalidas:
        lista = "\n".join(f"{p.criterio}: «{p.cita}»" for p in invalidas)
        segundo_mensaje = (
            f"{mensaje}\n\nEstas citas no aparecen literalmente en el guion. Vuelve a puntuar "
            f"citando frases exactas de la narración:\n{lista}"
        )
        segunda = gateway.pedir(
            "juez_rubrica", Rubrica, sistema, segundo_mensaje, plantilla.version
        ).puntajes
        respuestas = [segunda, primera]

    puntajes: list[Puntaje] = []
    violaciones: list[Violacion] = []
    for criterio in CRITERIOS:
        candidatos = [p for respuesta in respuestas for p in respuesta if p.criterio == criterio]
        valido = next((p for p in candidatos if cita_valida(p.cita, guion)), None)
        if valido:
            puntajes.append(valido)
        elif candidatos:
            violaciones.append(
                _aviso(f"puntaje de {criterio} descartado: la cita no aparece en el guion")
            )
        else:
            violaciones.append(_aviso(f"el juez no puntuó {criterio}"))
    return puntajes, violaciones


def _sin_dato_que_falte(dato: str | None) -> bool:
    """El juez a veces cita una frase para decir que está respaldada: eso no es un error."""
    return dato is not None and dato.strip(" .-—").lower() in {"", "ninguno", "ninguna", "nada"}


def juzgar_hechos(
    gateway: Gateway, guion: Guion, afirmaciones: list[Afirmacion]
) -> list[Violacion]:
    plantilla = cargar_plantilla("juez-hechos")
    sistema, mensaje = plantilla.render(
        afirmaciones=formatear_afirmaciones(afirmaciones),
        guion=texto_para_jueces(guion),
        esquema=esquema_de(FrasesSinRespaldo),
    )
    resultado = gateway.pedir("juez_hechos", FrasesSinRespaldo, sistema, mensaje, plantilla.version)
    escenas = {e.id: e for e in guion.escenas}
    violaciones: list[Violacion] = []
    for frase in resultado.frases:
        if _sin_dato_que_falte(frase.dato_que_falta):
            continue
        buscada = normalizar(frase.frase)
        escena = escenas.get(frase.escena)
        if not buscada or escena is None or buscada not in normalizar(escena.narracion()):
            violaciones.append(
                _aviso(
                    f"el juez de hechos citó una frase que no está en {frase.escena}: "
                    f"«{frase.frase}»",
                    frase.escena,
                )
            )
            continue
        bloque = next(
            (i for i, b in enumerate(escena.bloques, start=1) if buscada in normalizar(b.texto)),
            None,
        )
        violaciones.append(
            Violacion(
                codigo="C12",
                severidad="error",
                escena=escena.id,
                bloque=bloque,
                detalle=f"«{frase.frase}»: {frase.motivo}",
                alcance="frase",
            )
        )
    return violaciones
