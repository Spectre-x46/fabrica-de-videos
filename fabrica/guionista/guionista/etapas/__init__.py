"""Utilidades compartidas por las etapas del motor."""

import re
from pathlib import Path

from pydantic import BaseModel

from guionista.modelos import Afirmacion

PALABRAS_POR_MINUTO = 169
PATRON_VERSION = re.compile(r"^v(\d+)$")


ESTADOS_LISOS = {"verificado", "verificada", "respaldado", "respaldada"}


def cautela(afirmacion: Afirmacion) -> str:
    """El estado si dice algo más que «verificado»: matiz, límite o falta de fuente."""
    estado = " ".join(afirmacion.estado.replace("*", "").split())
    if estado.rstrip(".").strip().lower() in ESTADOS_LISOS | {""}:
        return ""
    return estado


def formatear_afirmaciones(afirmaciones: list[Afirmacion]) -> str:
    """Una línea `ID — redacción` por afirmación, con su cautela cuando el estado la trae.

    Nunca las fuentes. El estado se pasa porque guarda límites que la redacción no dice
    («decir "tal vez"», «parcial», «no decir…», «falta una fuente»).
    """
    lineas = []
    for afirmacion in afirmaciones:
        linea = f"{afirmacion.id} — {afirmacion.redaccion}"
        if afirmacion.es_ficcion:
            linea += " (ficción: organiza, no prueba)"
        nota = cautela(afirmacion)
        if nota:
            linea += f" [cautela: {nota}]"
        lineas.append(linea)
    return "\n".join(lineas)


def json_de(modelo: BaseModel) -> str:
    return modelo.model_dump_json(indent=1)


def siguiente_version(dir_episodio: Path) -> str:
    historia = Path(dir_episodio) / "historia"
    numeros = [
        int(m.group(1))
        for hijo in (historia.iterdir() if historia.is_dir() else [])
        if hijo.is_dir() and (m := PATRON_VERSION.match(hijo.name))
    ]
    return f"v{max(numeros, default=0) + 1}"


def palabras_objetivo(segundos: int) -> int:
    return round(segundos / 60 * PALABRAS_POR_MINUTO)


def duracion_texto(segundos: int) -> str:
    return f"{segundos} segundos"
