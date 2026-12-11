"""Etapa `cortos`: los tres cortos de una idea, antes del largo («cortos primero», Felipe
06-11-2026).

Cada corto abre con un choque contra lo que el espectador cree, gira con un «pero» y guarda la
respuesta para el final (chequeos C21-C28). Los hechos los juzga el juez de hechos; ningún
puntaje decide. Escribe solo en `historia/vN/`: `cortos.md` para leer y `cortos.json`.
"""

from pathlib import Path

from guionista.chequeos import errores, tabla_markdown
from guionista.chequeos.cortos import PALABRAS_MAX, chequear_cortos
from guionista.chequeos.guion import c01_citas, c07_digitos
from guionista.etapas import formatear_afirmaciones, json_de, siguiente_version
from guionista.jueces import juzgar_hechos
from guionista.llm.estructurado import Gateway
from guionista.modelos import Cortos, Expediente, Violacion
from guionista.plantillas import cargar_plantilla, esquema_de

RONDAS_REPARACION = 2
INSTRUCCION = (
    "Devuelve los tres cortos completos corregidos. Mueve la respuesta al final, saca la "
    "respuesta del banner o agrega el «pero» que falta; no agregues datos nuevos para arreglarlo."
)


def crear_cortos(gateway: Gateway, expediente: Expediente, intenciones: frozenset[str]) -> Cortos:
    plantilla = cargar_plantilla("cortos")
    sistema, mensaje = plantilla.render(
        narrativa=expediente.narrativa,
        intenciones=", ".join(sorted(intenciones)),
        titulo=str(expediente.meta.get("titulo_trabajo") or ""),
        brief=expediente.brief,
        afirmaciones=formatear_afirmaciones(expediente.afirmaciones),
        palabras_max=str(PALABRAS_MAX),
        esquema=esquema_de(Cortos),
    )
    return gateway.pedir("cortos", Cortos, sistema, mensaje, plantilla.version)


def reparar_cortos(
    gateway: Gateway, cortos: Cortos, expediente: Expediente, violaciones: list[Violacion]
) -> Cortos:
    plantilla = cargar_plantilla("reparar")
    sistema, mensaje = plantilla.render(
        alcance="los tres cortos",
        instruccion=INSTRUCCION,
        contexto=f"Afirmaciones permitidas:\n{formatear_afirmaciones(expediente.afirmaciones)}",
        original=json_de(cortos),
        violaciones=tabla_markdown(violaciones),
        esquema=esquema_de(Cortos),
    )
    return gateway.pedir("reparar_cortos", Cortos, sistema, mensaje, plantilla.version)


def _revisar(gateway: Gateway, cortos: Cortos, expediente: Expediente) -> list[Violacion]:
    ids = set(expediente.ids())
    resultado = chequear_cortos(cortos, ids)
    for n, corto in enumerate(cortos.cortos, 1):
        propias = [*c01_citas(corto.guion, ids), *c07_digitos(corto.guion)]
        propias += juzgar_hechos(gateway, corto.guion, expediente.afirmaciones)
        resultado += [v.model_copy(update={"escena": f"C{n}"}) for v in propias]
    return resultado


def render_cortos_md(cortos: Cortos, violaciones: list[Violacion], version: str) -> str:
    lineas = [
        f"# Cortos: {cortos.pregunta_comun} (guionista-{version})",
        "",
        "Para leer antes de gastar voz. Cada corto: choque → apuesta → pero → respuesta → bucle.",
        "",
    ]
    for n, c in enumerate(cortos.cortos, 1):
        lineas += [
            f"## C{n} · {c.banner}",
            "",
            f"- **Etapa:** {c.etapa}",
            f"- **Contradice:** {c.creencia}",
            f"- **Respuesta:** {c.respuesta}",
            f"- **No cuenta:** {c.no_cuenta}",
            "",
        ]
        for escena in c.guion.escenas:
            lineas += [f"> {b.texto}" for b in escena.bloques]
            lineas += [""] + [f"- *{p}* → {e}" for p, e in escena.anclas] + [""]
    lineas += ["## Chequeos", "", tabla_markdown(violaciones), ""]
    return "\n".join(lineas)


def escribir_cortos(
    gateway: Gateway, expediente: Expediente, intenciones: frozenset[str]
) -> tuple[Path, list[Violacion]]:
    version = siguiente_version(expediente.dir)
    carpeta = expediente.dir / "historia" / version
    carpeta.mkdir(parents=True)
    gateway.ruta_trazas = carpeta / "trazas.jsonl"
    cortos = crear_cortos(gateway, expediente, intenciones)
    rondas = 0
    while True:
        violaciones = _revisar(gateway, cortos, expediente)
        if not errores(violaciones) or rondas == RONDAS_REPARACION:
            break
        cortos = reparar_cortos(gateway, cortos, expediente, errores(violaciones))
        rondas += 1
    (carpeta / "cortos.json").write_text(json_de(cortos) + "\n", encoding="utf-8")
    texto = render_cortos_md(cortos, violaciones, version)
    texto += f"\nRondas de reparación: {rondas}\n"
    (carpeta / "cortos.md").write_text(texto, encoding="utf-8")
    return carpeta, violaciones
