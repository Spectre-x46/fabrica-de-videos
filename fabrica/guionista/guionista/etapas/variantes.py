"""Tres aperturas, dos variantes por ficha y un juez que elige: escapar de lo formulaico."""

import json

from guionista.etapas import formatear_afirmaciones, json_de
from guionista.llm import ErrorDefinitivo
from guionista.llm.estructurado import Gateway
from guionista.modelos import (
    Aperturas,
    Biblia,
    Escaleta,
    Expediente,
    Seleccion,
    VariantesEscena,
)
from guionista.plantillas import cargar_plantilla, esquema_de

TIPOS_APERTURA = {"escena", "contradiccion", "prueba"}


def crear_aperturas(
    gateway: Gateway, expediente: Expediente, biblia: Biblia, escaleta: Escaleta
) -> Aperturas:
    plantilla = cargar_plantilla("aperturas")
    sistema, mensaje = plantilla.render(
        narrativa=expediente.narrativa,
        biblia=json_de(biblia),
        escaleta=json_de(escaleta),
        afirmaciones=formatear_afirmaciones(expediente.afirmaciones),
        esquema=esquema_de(Aperturas),
    )
    aperturas = gateway.pedir("aperturas", Aperturas, sistema, mensaje, plantilla.version)
    if {a.tipo for a in aperturas.aperturas} != TIPOS_APERTURA:
        raise ErrorDefinitivo("aperturas: se esperan escena, contradiccion y prueba")
    return aperturas


def crear_variantes(gateway: Gateway, biblia: Biblia, escaleta: Escaleta) -> list[VariantesEscena]:
    """Una llamada por ficha. Un `giro` vacío no valida y dispara la reparación del gateway."""
    plantilla = cargar_plantilla("variantes")
    resultado: list[VariantesEscena] = []
    for ficha in escaleta.escenas:
        sistema, mensaje = plantilla.render(
            biblia=json_de(biblia),
            escaleta=json_de(escaleta),
            ficha=json_de(ficha),
            esquema=esquema_de(VariantesEscena),
        )
        variantes = gateway.pedir("variantes", VariantesEscena, sistema, mensaje, plantilla.version)
        fijas = [v.model_copy(update={"id": ficha.id}) for v in variantes.variantes]
        resultado.append(VariantesEscena(variantes=fijas))
    return resultado


def seleccionar(
    gateway: Gateway, biblia: Biblia, aperturas: Aperturas, variantes: list[VariantesEscena]
) -> Seleccion:
    plantilla = cargar_plantilla("juez-seleccion")
    por_escena = {
        v.variantes[0].id: [f.model_dump(mode="json") for f in v.variantes] for v in variantes
    }
    sistema, mensaje = plantilla.render(
        biblia=json_de(biblia),
        aperturas=json_de(aperturas),
        variantes=json.dumps(por_escena, ensure_ascii=False, indent=1),
        esquema=esquema_de(Seleccion),
    )
    return gateway.pedir("juez_seleccion", Seleccion, sistema, mensaje, plantilla.version)


def aplicar_seleccion(
    escaleta: Escaleta, variantes: list[VariantesEscena], seleccion: Seleccion
) -> Escaleta:
    """Por ficha, la variante elegida (0 si el juez no la nombra), con el id original."""
    indices = {e.escena: e.indice for e in seleccion.elecciones}
    escenas = []
    for ficha, opciones in zip(escaleta.escenas, variantes, strict=True):
        elegida = opciones.variantes[indices.get(ficha.id, 0)]
        escenas.append(elegida.model_copy(update={"id": ficha.id}))
    return escaleta.model_copy(update={"escenas": escenas})


def render_aperturas_md(aperturas: Aperturas, seleccion: Seleccion) -> str:
    lineas = ["# Aperturas", ""]
    for apertura in aperturas.aperturas:
        marca = " (elegida)" if apertura.tipo == seleccion.apertura else ""
        lineas += [
            f"## Apertura: {apertura.tipo}{marca}",
            "",
            apertura.texto,
            "",
            f"*Por qué engancha:* {apertura.por_que_engancha}",
            "",
        ]
    lineas += [
        "## Justificación del juez",
        "",
        seleccion.justificacion_apertura,
        "",
        "## Variantes elegidas",
        "",
        "| Escena | Índice | Justificación |",
        "|---|---|---|",
    ]
    for eleccion in seleccion.elecciones:
        justificacion = eleccion.justificacion.replace("|", "\\|")
        lineas.append(f"| {eleccion.escena} | {eleccion.indice} | {justificacion} |")
    return "\n".join(lineas) + "\n"
