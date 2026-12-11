"""Etapa de escritura: la narración escena a escena, con memoria de lo ya contado.

`escribir` orquesta el resto: chequeos, juez de hechos, reparación localizada, rúbrica y render.
"""

import json
import re
from datetime import date
from pathlib import Path

from guionista.chequeos import avisos, errores, tabla_markdown
from guionista.chequeos.guion import chequear_guion
from guionista.etapas import PALABRAS_POR_MINUTO, formatear_afirmaciones, json_de, palabras_objetivo
from guionista.etapas.planificacion import DURACION_POR_DEFECTO
from guionista.expediente import ErrorExpediente
from guionista.jueces import juzgar_hechos, juzgar_rubrica
from guionista.llm.estructurado import Gateway
from guionista.modelos import (
    Biblia,
    Escaleta,
    EscenaEscrita,
    EscenaGuion,
    Expediente,
    Guion,
    Puntaje,
    Seleccion,
    Violacion,
)
from guionista.plantillas import cargar_plantilla, esquema_de
from guionista.render import contar_palabras, render_guion, render_lectura, render_locucion
from guionista.reparacion import reparar_ronda

SIN_MEMORIA = "— (es la primera escena)"


def _memoria(escenas: list[EscenaGuion], resumenes: list[str]) -> str:
    if not escenas:
        return SIN_MEMORIA
    return "\n".join(f"{e.id}: {r}" for e, r in zip(escenas, resumenes, strict=True))


def _hilos_abiertos(escaleta: Escaleta, k: int) -> str:
    """Hilos abiertos en escenas anteriores a k y todavía sin cerrar antes de k."""
    anteriores = escaleta.escenas[:k]
    cerrados = {h for f in anteriores for h in f.hilos_cierra}
    abiertos = [h for f in anteriores for h in f.hilos_abre if h not in cerrados]
    descripciones = {h.id: h.descripcion for h in escaleta.hilos}
    if not abiertos:
        return "—"
    return "\n".join(f"{h} — {descripciones[h]}" if h in descripciones else h for h in abiertos)


def escribir_escenas(
    gateway: Gateway,
    expediente: Expediente,
    biblia: Biblia,
    escaleta: Escaleta,
    apertura: str | None,
    intenciones: frozenset[str],
) -> tuple[Guion, list[str]]:
    plantilla = cargar_plantilla("escena")
    segundos = int(expediente.meta.get("duracion_objetivo_segundos") or DURACION_POR_DEFECTO)
    palabras_escena = round(palabras_objetivo(segundos) / len(escaleta.escenas))
    afirmaciones = formatear_afirmaciones(expediente.afirmaciones)
    lista_intenciones = ", ".join(sorted(intenciones))
    escenas: list[EscenaGuion] = []
    resumenes: list[str] = []
    for k, ficha in enumerate(escaleta.escenas):
        sistema, mensaje = plantilla.render(
            biblia=json_de(biblia),
            ficha=json_de(ficha),
            memoria=_memoria(escenas, resumenes),
            hilos_abiertos=_hilos_abiertos(escaleta, k),
            apertura=apertura if k == 0 and apertura else "—",
            afirmaciones=afirmaciones,
            intenciones=lista_intenciones,
            palabras_escena=palabras_escena,
            esquema=esquema_de(EscenaEscrita),
        )
        escrita = gateway.pedir("escena", EscenaEscrita, sistema, mensaje, plantilla.version)
        escenas.append(escrita.escena.model_copy(update={"id": ficha.id}))
        resumenes.append(escrita.resumen)
    guion = Guion(
        titulo=str(expediente.meta.get("titulo_trabajo") or expediente.meta.get("titulo") or ""),
        pregunta=biblia.pregunta,
        promesa=biblia.promesa,
        antes=biblia.antes,
        despues=biblia.despues,
        transferencia=biblia.transferencia,
        forma=biblia.forma,
        escenas=escenas,
    )
    return guion, resumenes


EVALUACIONES = 3
RONDAS_REPARACION = 2
PATRON_VERSION = re.compile(r"^v\d+$")


def _apertura(carpeta: Path) -> str | None:
    ruta = carpeta / "aperturas.json"
    if not ruta.is_file():
        return None
    datos = json.loads(ruta.read_text(encoding="utf-8"))
    elegida = Seleccion.model_validate(datos["seleccion"]).apertura
    return next((a["texto"] for a in datos["aperturas"] if a["tipo"] == elegida), None)


def _costo(ruta_trazas: Path) -> str:
    costos = []
    if ruta_trazas.is_file():
        for linea in ruta_trazas.read_text(encoding="utf-8").splitlines():
            costo = json.loads(linea).get("costo_usd")
            if isinstance(costo, int | float):
                costos.append(costo)
    return f"{sum(costos):.4f} USD" if costos else "sin dato"


def _duracion(guion: Guion) -> str:
    palabras = sum(contar_palabras(e.narracion()) for e in guion.escenas)
    segundos = round(palabras / PALABRAS_POR_MINUTO * 60)
    return f"{segundos // 60} min {segundos % 60} s"


def _informe(
    version: str,
    guion: Guion,
    violaciones: list[Violacion],
    puntajes: list[Puntaje] | None,
    rondas: int,
    costo: str,
) -> str:
    lineas = [
        f"# Informe de escritura {version}",
        "",
        f"Errores: {len(errores(violaciones))} · Avisos: {len(avisos(violaciones))} · "
        f"Rondas de reparación: {rondas} · Duración estimada: {_duracion(guion)} · Costo: {costo}",
        "",
        "## Violaciones",
        "",
        tabla_markdown(violaciones),
        "",
        "## Puntajes",
        "",
    ]
    if puntajes is None:
        lineas.append("Sin rúbrica: esta etapa solo juzga los hechos.")
    elif puntajes:
        lineas += ["| Criterio | Valor | Cita | Justificación |", "|---|---|---|---|"]
        for p in puntajes:
            cita = p.cita.replace("|", "\\|")
            lineas.append(f"| {p.criterio} | {p.valor} | «{cita}» | {p.justificacion} |")
    else:
        lineas.append("Sin puntajes válidos.")
    return "\n".join(lineas) + "\n"


def guardar_guion(
    carpeta: Path,
    guion: Guion,
    expediente: Expediente,
    version: str,
    violaciones: list[Violacion],
    puntajes: list[Puntaje] | None,
    rondas: int,
    gateway: Gateway,
) -> None:
    """Escribe guion.md, la lectura, la locución, el JSON y el informe en `historia/vN/`."""
    etiqueta = f"guionista-{version}"
    id_episodio = str(expediente.meta.get("id", "?"))
    (carpeta / "guion.md").write_text(
        render_guion(
            guion,
            id_episodio=id_episodio,
            version=etiqueta,
            fecha=date.today(),
            carpeta=f"historia/{version}/",
        ),
        encoding="utf-8",
    )
    (carpeta / "guion-lectura.md").write_text(
        render_lectura(guion, version=etiqueta), encoding="utf-8"
    )
    (carpeta / "guion-locucion.md").write_text(
        render_locucion(guion, id_episodio=id_episodio, version=etiqueta), encoding="utf-8"
    )
    (carpeta / "guion.json").write_text(json_de(guion) + "\n", encoding="utf-8")
    informe = _informe(version, guion, violaciones, puntajes, rondas, _costo(gateway.ruta_trazas))
    (carpeta / "informe.md").write_text(informe, encoding="utf-8")


def escribir(
    gateway: Gateway, expediente: Expediente, version: str, intenciones: frozenset[str]
) -> tuple[Path, list[Violacion], list[Puntaje]]:
    if not PATRON_VERSION.match(version):
        raise ErrorExpediente(f"versión inválida: {version} (se espera v1, v2…)")
    carpeta = expediente.dir / "historia" / version
    for nombre in ("biblia.json", "escaleta.json"):
        if not (carpeta / nombre).is_file():
            raise ErrorExpediente(f"no existe historia/{version}/{nombre}: corre antes planear")
    biblia = Biblia.model_validate_json((carpeta / "biblia.json").read_text(encoding="utf-8"))
    escaleta = Escaleta.model_validate_json((carpeta / "escaleta.json").read_text(encoding="utf-8"))
    gateway.ruta_trazas = carpeta / "trazas.jsonl"
    etiqueta = f"guionista-{version}"
    ids = set(expediente.ids())

    guion, _ = escribir_escenas(
        gateway, expediente, biblia, escaleta, _apertura(carpeta), intenciones
    )
    rondas = 0
    for _evaluacion in range(EVALUACIONES):
        violaciones = chequear_guion(
            guion, ids, intenciones, lectura=render_lectura(guion, version=etiqueta)
        )
        violaciones += juzgar_hechos(gateway, guion, expediente.afirmaciones)
        if not errores(violaciones) or rondas == RONDAS_REPARACION:
            break
        guion = reparar_ronda(
            gateway, guion, escaleta, biblia, expediente, violaciones, intenciones
        )
        rondas += 1
    puntajes, avisos_rubrica = juzgar_rubrica(gateway, guion, biblia)
    violaciones += avisos_rubrica

    guardar_guion(carpeta, guion, expediente, version, violaciones, puntajes, rondas, gateway)
    return carpeta, violaciones, puntajes
