"""Etapa `planear`: biblia → hitos → escaleta → chequeos y reparación → aperturas y variantes."""

import json
from pathlib import Path

from guionista.chequeos import avisos, errores, tabla_markdown
from guionista.chequeos.plan import chequear_plan
from guionista.etapas import (
    duracion_texto,
    formatear_afirmaciones,
    json_de,
    palabras_objetivo,
    siguiente_version,
)
from guionista.etapas.variantes import (
    aplicar_seleccion,
    crear_aperturas,
    crear_variantes,
    render_aperturas_md,
    seleccionar,
)
from guionista.llm.estructurado import Gateway
from guionista.modelos import Biblia, Escaleta, Expediente, PlanHitos, Violacion
from guionista.plantillas import cargar_plantilla, esquema_de

DURACION_POR_DEFECTO = 480
RONDAS_REPARACION = 2
INSTRUCCION_ESCALETA = (
    "Devuelve la escaleta completa corregida; conserva los IDs de escena y todo lo que no está "
    "implicado en las violaciones."
)


def _duracion(expediente: Expediente) -> int:
    return int(expediente.meta.get("duracion_objetivo_segundos") or DURACION_POR_DEFECTO)


def crear_biblia(gateway: Gateway, expediente: Expediente) -> Biblia:
    plantilla = cargar_plantilla("biblia")
    sistema, mensaje = plantilla.render(
        narrativa=expediente.narrativa,
        brief=expediente.brief,
        afirmaciones=formatear_afirmaciones(expediente.afirmaciones),
        duracion_objetivo=duracion_texto(_duracion(expediente)),
        esquema=esquema_de(Biblia),
    )
    return gateway.pedir("biblia", Biblia, sistema, mensaje, plantilla.version)


def crear_hitos(gateway: Gateway, expediente: Expediente, biblia: Biblia) -> PlanHitos:
    plantilla = cargar_plantilla("hitos")
    sistema, mensaje = plantilla.render(
        biblia=json_de(biblia),
        afirmaciones=formatear_afirmaciones(expediente.afirmaciones),
        esquema=esquema_de(PlanHitos),
    )
    return gateway.pedir("hitos", PlanHitos, sistema, mensaje, plantilla.version)


def crear_escaleta(gateway: Gateway, expediente: Expediente, biblia: Biblia) -> Escaleta:
    plantilla = cargar_plantilla("escaleta")
    duracion = _duracion(expediente)
    sistema, mensaje = plantilla.render(
        narrativa=expediente.narrativa,
        biblia=json_de(biblia),
        afirmaciones=formatear_afirmaciones(expediente.afirmaciones),
        duracion_objetivo=duracion_texto(duracion),
        palabras_objetivo=palabras_objetivo(duracion),
        esquema=esquema_de(Escaleta),
    )
    return gateway.pedir("escaleta", Escaleta, sistema, mensaje, plantilla.version)


def reparar_escaleta(
    gateway: Gateway,
    expediente: Expediente,
    biblia: Biblia,
    escaleta: Escaleta,
    violaciones: list[Violacion],
) -> Escaleta:
    plantilla = cargar_plantilla("reparar")
    contexto = (
        f"Biblia (JSON):\n{json_de(biblia)}\n\n"
        f"Afirmaciones permitidas (ID — redacción):\n"
        f"{formatear_afirmaciones(expediente.afirmaciones)}"
    )
    sistema, mensaje = plantilla.render(
        alcance="plan",
        instruccion=INSTRUCCION_ESCALETA,
        contexto=contexto,
        original=json_de(escaleta),
        violaciones=tabla_markdown(violaciones),
        esquema=esquema_de(Escaleta),
    )
    return gateway.pedir("reparar_escaleta", Escaleta, sistema, mensaje, plantilla.version)


def render_biblia_md(biblia: Biblia) -> str:
    lineas = [
        "# Biblia del episodio",
        "",
        f"**Idea rectora:** {biblia.idea_rectora}",
        "",
        f"**Pregunta:** {biblia.pregunta}",
        "",
        f"**Promesa:** {biblia.promesa}",
        "",
        f"**Antes:** {biblia.antes} · **Después:** {biblia.despues}",
        "",
        f"**Transferencia:** {biblia.transferencia}",
        "",
        f"**Forma:** {biblia.forma} · **Conductor:** {biblia.conductor}",
        "",
        "## Personajes",
        "",
    ]
    for p in biblia.personajes:
        lineas.append(
            f"- **{p.nombre}** ({p.rol}): quiere {p.deseo}; se lo impide {p.obstaculo}. "
            f"Voz: {p.voz}. Arco: {p.arco}."
        )
    lineas += ["", "## Analogías", ""]
    for a in biblia.analogias:
        lineas.append(f"- **{a.id}** {a.cotidiano} → {a.mecanismo}. Dónde falla: {a.donde_falla}.")
    atmosfera = biblia.atmosfera
    lineas += [
        "",
        "## Atmósfera y tono",
        "",
        f"- Registro: {atmosfera.registro}",
        f"- Paleta sensorial: {', '.join(atmosfera.paleta_sensorial)}",
        f"- Motivos: {', '.join(atmosfera.motivos)}",
        f"- Ritmo: {atmosfera.ritmo}",
        f"- Humor: {biblia.tono.humor}",
        f"- Prohibido: {', '.join(biblia.tono.prohibido) or '—'}",
        "",
        "## Hitos",
        "",
    ]
    for h in biblia.hitos:
        ids = ", ".join(h.afirmaciones) or "ficción"
        lineas.append(f"- **{h.id}** {h.descripcion} ({ids})")
    return "\n".join(lineas) + "\n"


def render_escaleta_md(escaleta: Escaleta) -> str:
    lineas = ["# Escaleta", ""]
    for f in escaleta.escenas:
        hitos = ", ".join(f.hitos) or "—"
        ids = ", ".join(f.afirmaciones) or "—"
        lineas += [
            f"## {f.id} · {f.titulo}",
            "",
            f"- Pregunta local: {f.pregunta_local}",
            f"- Expectativa: {f.expectativa}",
            f"- Resultado: {f.resultado}",
            f"- Giro: {f.giro}",
            f"- Valor en juego: {f.valor_en_juego} ({f.carga_inicial} → {f.carga_final})",
            f"- Tensión: {f.tension}",
            f"- Hitos: {hitos} · Afirmaciones: {ids}",
            f"- Intención visual: {f.intencion_visual}",
            f"- Enlace: {f.enlace}",
            "",
        ]
    lineas += ["## Curva de tensión", ""]
    lineas += [f"{f.id} · {f.tension}" for f in escaleta.escenas]
    return "\n".join(lineas) + "\n"


def _informe(version: str, violaciones: list[Violacion], rondas: int) -> str:
    return (
        f"# Informe del plan {version}\n\n"
        f"Errores: {len(errores(violaciones))} · Avisos: {len(avisos(violaciones))} · "
        f"Rondas de reparación: {rondas}\n\n"
        f"{tabla_markdown(violaciones)}\n"
    )


def _con_reparaciones(
    gateway: Gateway, expediente: Expediente, biblia: Biblia, escaleta: Escaleta
) -> tuple[Escaleta, list[Violacion], int]:
    """Chequea el plan y lo repara hasta RONDAS_REPARACION veces mientras haya errores."""
    violaciones = chequear_plan(biblia, escaleta)
    rondas = 0
    while errores(violaciones) and rondas < RONDAS_REPARACION:
        escaleta = reparar_escaleta(gateway, expediente, biblia, escaleta, errores(violaciones))
        violaciones = chequear_plan(biblia, escaleta)
        rondas += 1
    return escaleta, violaciones, rondas


def planear(gateway: Gateway, expediente: Expediente) -> tuple[Path, list[Violacion]]:
    version = siguiente_version(expediente.dir)
    carpeta = expediente.dir / "historia" / version
    carpeta.mkdir(parents=True)
    gateway.ruta_trazas = carpeta / "trazas.jsonl"

    biblia = crear_biblia(gateway, expediente)
    biblia = biblia.model_copy(update={"hitos": crear_hitos(gateway, expediente, biblia).hitos})
    escaleta = crear_escaleta(gateway, expediente, biblia)
    escaleta, violaciones, rondas = _con_reparaciones(gateway, expediente, biblia, escaleta)

    # Etapa 4 (aperturas y variantes): solo sobre un plan sin errores.
    if not errores(violaciones):
        aperturas = crear_aperturas(gateway, expediente, biblia, escaleta)
        variantes = crear_variantes(gateway, biblia, escaleta)
        seleccion = seleccionar(gateway, biblia, aperturas, variantes)
        escaleta = aplicar_seleccion(escaleta, variantes, seleccion)
        escaleta, violaciones, mas = _con_reparaciones(gateway, expediente, biblia, escaleta)
        rondas += mas
        datos = {
            "aperturas": aperturas.model_dump(mode="json")["aperturas"],
            "seleccion": seleccion.model_dump(mode="json"),
        }
        (carpeta / "aperturas.json").write_text(
            json.dumps(datos, ensure_ascii=False, indent=1) + "\n", encoding="utf-8"
        )
        (carpeta / "aperturas.md").write_text(
            render_aperturas_md(aperturas, seleccion), encoding="utf-8"
        )

    (carpeta / "biblia.json").write_text(json_de(biblia) + "\n", encoding="utf-8")
    (carpeta / "biblia.md").write_text(render_biblia_md(biblia), encoding="utf-8")
    (carpeta / "escaleta.json").write_text(json_de(escaleta) + "\n", encoding="utf-8")
    (carpeta / "escaleta.md").write_text(render_escaleta_md(escaleta), encoding="utf-8")
    (carpeta / "informe-plan.md").write_text(
        _informe(version, violaciones, rondas), encoding="utf-8"
    )
    return carpeta, violaciones
