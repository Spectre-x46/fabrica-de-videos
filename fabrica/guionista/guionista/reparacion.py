"""Reparación localizada: se reescribe solo lo que un chequeo o un juez rechazó.

Los índices de bloque son los de `Violacion.bloque`: empiezan en 1.
"""

from guionista.chequeos import errores, tabla_markdown
from guionista.etapas import formatear_afirmaciones, json_de
from guionista.llm.estructurado import Gateway
from guionista.modelos import (
    Afirmacion,
    Biblia,
    Bloque,
    Escaleta,
    EscenaEscrita,
    EscenaGuion,
    Expediente,
    FichaEscena,
    Guion,
    Violacion,
)
from guionista.plantillas import cargar_plantilla, esquema_de

INSTRUCCION_BLOQUE = (
    "Devuelve un único bloque corregido con sus intenciones, su texto, sus afirmaciones y su pausa."
)
INSTRUCCION_ESCENA = (
    "Devuelve la escena completa reescrita y su resumen; conserva el id y el título."
)
INSTRUCCION_FICHA = "Devuelve la ficha corregida de esta escena; conserva el id."


def _reemplazar_escena(guion: Guion, escena_id: str, nueva: EscenaGuion) -> Guion:
    escenas = [nueva if e.id == escena_id else e for e in guion.escenas]
    return guion.model_copy(update={"escenas": escenas})


def _escena(guion: Guion, escena_id: str) -> EscenaGuion:
    return next(e for e in guion.escenas if e.id == escena_id)


def reparar_bloque(
    gateway: Gateway,
    guion: Guion,
    escena_id: str,
    indice: int,
    violaciones: list[Violacion],
    afirmaciones: list[Afirmacion],
) -> Guion:
    escena = _escena(guion, escena_id)
    plantilla = cargar_plantilla("reparar")
    sistema, mensaje = plantilla.render(
        alcance="frase",
        instruccion=INSTRUCCION_BLOQUE,
        contexto=(
            f"Narración de la escena {escena.id} · {escena.titulo}:\n{escena.narracion()}\n\n"
            f"Afirmaciones permitidas (ID — redacción):\n{formatear_afirmaciones(afirmaciones)}"
        ),
        original=json_de(escena.bloques[indice - 1]),
        violaciones=tabla_markdown(violaciones),
        esquema=esquema_de(Bloque),
    )
    bloque = gateway.pedir("reparar_bloque", Bloque, sistema, mensaje, plantilla.version)
    bloques = list(escena.bloques)
    bloques[indice - 1] = bloque
    return _reemplazar_escena(guion, escena_id, escena.model_copy(update={"bloques": bloques}))


def reparar_escena(
    gateway: Gateway,
    guion: Guion,
    biblia: Biblia,
    ficha: FichaEscena,
    violaciones: list[Violacion],
    afirmaciones: list[Afirmacion],
    intenciones: frozenset[str],
) -> tuple[Guion, str]:
    escena = _escena(guion, ficha.id)
    plantilla = cargar_plantilla("reparar")
    sistema, mensaje = plantilla.render(
        alcance="escena",
        instruccion=INSTRUCCION_ESCENA,
        contexto=(
            f"Biblia (JSON):\n{json_de(biblia)}\n\nFicha de la escena (JSON):\n{json_de(ficha)}\n\n"
            f"Afirmaciones permitidas (ID — redacción):\n{formatear_afirmaciones(afirmaciones)}\n\n"
            f"Intenciones válidas: {', '.join(sorted(intenciones))}"
        ),
        original=json_de(escena),
        violaciones=tabla_markdown(violaciones),
        esquema=esquema_de(EscenaEscrita),
    )
    escrita = gateway.pedir("reparar_escena", EscenaEscrita, sistema, mensaje, plantilla.version)
    nueva = escrita.escena.model_copy(update={"id": escena.id, "titulo": escena.titulo})
    return _reemplazar_escena(guion, escena.id, nueva), escrita.resumen


def reparar_ficha(
    gateway: Gateway, escaleta: Escaleta, ficha_id: str, violaciones: list[Violacion]
) -> FichaEscena:
    ficha = next(f for f in escaleta.escenas if f.id == ficha_id)
    plantilla = cargar_plantilla("reparar")
    sistema, mensaje = plantilla.render(
        alcance="plan",
        instruccion=INSTRUCCION_FICHA,
        contexto=f"Escaleta (JSON):\n{json_de(escaleta)}",
        original=json_de(ficha),
        violaciones=tabla_markdown(violaciones),
        esquema=esquema_de(FichaEscena),
    )
    nueva = gateway.pedir("reparar_ficha", FichaEscena, sistema, mensaje, plantilla.version)
    return nueva.model_copy(update={"id": ficha.id})


def reparar_ronda(
    gateway: Gateway,
    guion: Guion,
    escaleta: Escaleta,
    biblia: Biblia,
    expediente: Expediente,
    violaciones: list[Violacion],
    intenciones: frozenset[str],
) -> Guion:
    """Una ronda: fichas y escenas primero; después bloques de escenas no reescritas."""
    afirmaciones = expediente.afirmaciones
    ids_guion = {e.id for e in guion.escenas}
    fichas = {f.id: f for f in escaleta.escenas}
    pendientes = [v for v in errores(violaciones) if v.escena in ids_guion]

    por_escena: dict[str, list[Violacion]] = {}
    fichas_rotas: dict[str, list[Violacion]] = {}
    por_bloque: dict[tuple[str, int], list[Violacion]] = {}
    for v in pendientes:
        if v.alcance == "plan":
            fichas_rotas.setdefault(v.escena, []).append(v)
            por_escena.setdefault(v.escena, []).append(v)
        elif v.alcance == "escena" or v.bloque is None:
            por_escena.setdefault(v.escena, []).append(v)
        else:
            por_bloque.setdefault((v.escena, v.bloque), []).append(v)

    reescritas: set[str] = set()
    for escena_id, propias in por_escena.items():
        ficha = fichas.get(escena_id)
        if ficha is None:
            continue
        if escena_id in fichas_rotas:
            ficha = reparar_ficha(gateway, escaleta, escena_id, fichas_rotas[escena_id])
        guion, _ = reparar_escena(gateway, guion, biblia, ficha, propias, afirmaciones, intenciones)
        reescritas.add(escena_id)

    for (escena_id, indice), propias in por_bloque.items():
        if escena_id in reescritas:
            continue
        if 1 <= indice <= len(_escena(guion, escena_id).bloques):
            guion = reparar_bloque(gateway, guion, escena_id, indice, propias, afirmaciones)
    return guion
