"""Etapa `relato`: la historia completa de una sola vez, sin biblia, escaleta ni fichas.

Es el camino por defecto desde el 02-11-2026: escribir escena por escena, con curva de tensión y
giros obligatorios, alargó el guion de la grasa un 45 % sobre su objetivo y sonó a clase.
Solo se juzgan los hechos: los puntajes de rúbrica no deciden nada.
Desde el prompt v4 (06-11-2026) el modelo escribe primero el plan de tensión (creencia, escalera
de intentos fallidos, preguntas que se abren y cierran, enlaces «pero/por eso») y luego la prosa;
`chequeos/relato.py` (C30-C36) lo comprueba sin LLM. El plan va a `plan.json`, fuera del guion.
Con `--referencia` (09-11-2026), `etapas/esqueleto.py` saca antes la forma de un video ajeno; el
plan y la prosa la siguen sin ver nunca la transcripción, y el esqueleto va a `esqueleto.json`.
"""

from pathlib import Path

from guionista.chequeos import errores, tabla_markdown
from guionista.chequeos.guion import chequear_guion
from guionista.chequeos.oralidad import c19_apertura, c20_tope
from guionista.chequeos.relato import chequear_relato
from guionista.etapas import formatear_afirmaciones, json_de, palabras_objetivo, siguiente_version
from guionista.etapas.escritura import guardar_guion
from guionista.etapas.esqueleto import bloques_forma, extraer_esqueleto, formatear_esqueleto
from guionista.etapas.planificacion import DURACION_POR_DEFECTO
from guionista.jueces import juzgar_hechos
from guionista.llm.estructurado import Gateway
from guionista.modelos import EsqueletoReferencia, Expediente, Relato, Violacion
from guionista.plantillas import cargar_plantilla, esquema_de
from guionista.render import render_lectura

RONDAS_REPARACION = 2
INSTRUCCION_RELATO = (
    "Devuelve el guion completo corregido. Si sobra duración, quita lo que menos aporta, "
    "no resumas todo por igual. Conserva la primera frase y el final si no están implicados."
)


def _titulo(expediente: Expediente) -> str:
    return str(expediente.meta.get("titulo_trabajo") or expediente.meta.get("titulo") or "")


def _tope(expediente: Expediente) -> int:
    return int(expediente.meta.get("duracion_objetivo_segundos") or DURACION_POR_DEFECTO)


def crear_relato(
    gateway: Gateway,
    expediente: Expediente,
    intenciones: frozenset[str],
    esqueleto: EsqueletoReferencia | None = None,
) -> Relato:
    plantilla = cargar_plantilla("relato")
    tope = _tope(expediente)
    forma_reglas, forma = bloques_forma(esqueleto)
    sistema, mensaje = plantilla.render(
        narrativa=expediente.narrativa,
        intenciones=", ".join(sorted(intenciones)),
        titulo=_titulo(expediente),
        brief=expediente.brief,
        afirmaciones=formatear_afirmaciones(expediente.afirmaciones),
        tope_segundos=tope,
        tope_palabras=palabras_objetivo(tope),
        esquema=esquema_de(Relato),
        forma_reglas=forma_reglas,
        forma=forma,
    )
    return gateway.pedir("relato", Relato, sistema, mensaje, plantilla.version)


def reparar_relato(
    gateway: Gateway,
    relato: Relato,
    expediente: Expediente,
    violaciones: list[Violacion],
    intenciones: frozenset[str],
    esqueleto: EsqueletoReferencia | None = None,
) -> Relato:
    plantilla = cargar_plantilla("reparar")
    contexto = (
        f"Afirmaciones permitidas (ID — redacción):\n"
        f"{formatear_afirmaciones(expediente.afirmaciones)}\n\n"
        f"Intenciones válidas: {', '.join(sorted(intenciones))}"
    )
    if esqueleto is not None:
        contexto += f"\n\nForma de referencia que el guion sigue:\n{formatear_esqueleto(esqueleto)}"
    sistema, mensaje = plantilla.render(
        alcance="guion completo",
        instruccion=INSTRUCCION_RELATO,
        contexto=contexto,
        original=json_de(relato),
        violaciones=tabla_markdown(violaciones),
        esquema=esquema_de(Relato),
    )
    return gateway.pedir("reparar_relato", Relato, sistema, mensaje, plantilla.version)


def escribir_relato(
    gateway: Gateway,
    expediente: Expediente,
    intenciones: frozenset[str],
    referencia: str | None = None,
) -> tuple[Path, list[Violacion]]:
    """`referencia`: transcripción de un video ajeno; solo la ve la etapa `esqueleto`."""
    version = siguiente_version(expediente.dir)
    carpeta = expediente.dir / "historia" / version
    carpeta.mkdir(parents=True)
    gateway.ruta_trazas = carpeta / "trazas.jsonl"
    etiqueta = f"guionista-{version}"
    ids = set(expediente.ids())
    tope_palabras = palabras_objetivo(_tope(expediente))

    esqueleto = extraer_esqueleto(gateway, referencia) if referencia is not None else None
    relato = crear_relato(gateway, expediente, intenciones, esqueleto)
    rondas = 0
    while True:
        guion = relato.guion.model_copy(update={"titulo": _titulo(expediente)})
        relato = relato.model_copy(update={"guion": guion})
        violaciones = chequear_guion(
            guion, ids, intenciones, lectura=render_lectura(guion, version=etiqueta)
        )
        violaciones += [*c19_apertura(guion), *c20_tope(guion, tope_palabras)]
        violaciones += chequear_relato(relato, ids)
        violaciones += juzgar_hechos(gateway, guion, expediente.afirmaciones)
        if not errores(violaciones) or rondas == RONDAS_REPARACION:
            break
        relato = reparar_relato(
            gateway, relato, expediente, errores(violaciones), intenciones, esqueleto
        )
        rondas += 1

    guardar_guion(carpeta, guion, expediente, version, violaciones, None, rondas, gateway)
    (carpeta / "plan.json").write_text(json_de(relato.plan) + "\n", encoding="utf-8")
    if esqueleto is not None:
        (carpeta / "esqueleto.json").write_text(json_de(esqueleto) + "\n", encoding="utf-8")
    return carpeta, violaciones
