"""Lectura del expediente de un episodio: episodio.json, brief.md, fuentes.md y narrativa."""

import json
import re
from pathlib import Path

from guionista import RUTA_NARRATIVA
from guionista.modelos import Afirmacion, Expediente

PATRON_ID = re.compile(r"^[A-Z]\d{2,3}$")
ENCABEZADO = "## Afirmaciones"
ENCABEZADO_FUENTES = "## Fuentes"
COLUMNAS = 6


class ErrorExpediente(Exception):
    """El expediente no se puede leer: falta un archivo o su formato no se reconoce."""


def _leer_texto(ruta: Path) -> str:
    if not ruta.is_file():
        raise ErrorExpediente(f"falta {ruta.name} en {ruta.parent}")
    return ruta.read_text(encoding="utf-8")


def _leer_meta(ruta: Path) -> dict:
    texto = _leer_texto(ruta)
    try:
        meta = json.loads(texto)
    except json.JSONDecodeError as error:
        raise ErrorExpediente(f"{ruta.name} no es JSON válido: {error}") from error
    if not isinstance(meta, dict):
        raise ErrorExpediente(f"{ruta.name} debe contener un objeto JSON")
    return meta


def _celdas(linea: str) -> list[str]:
    return [celda.strip() for celda in linea.strip().strip("|").split("|")]


def _lista(celda: str) -> list[str]:
    partes = (parte.strip() for parte in re.split(r"[,;]", celda))
    return [parte for parte in partes if parte and parte != "—"]


def es_ficcion(tipo: str) -> bool:
    """Ficción si el tipo EMPIEZA por «ficci» («Ficción didáctica»).

    «Hecho sobre un libro de ficción» es un hecho, no una ficción.
    """
    return tipo.strip().lower().startswith("ficci")


def parsear_afirmaciones(texto: str, origen: str = "fuentes.md") -> list[Afirmacion]:
    """Primera tabla markdown tras «## Afirmaciones»; columnas leídas por posición."""
    lineas = texto.splitlines()
    inicio = next((i for i, linea in enumerate(lineas) if linea.strip() == ENCABEZADO), None)
    if inicio is None:
        raise ErrorExpediente(f"{origen}: falta el encabezado «{ENCABEZADO}»")
    afirmaciones: list[Afirmacion] = []
    en_tabla = False
    for linea in lineas[inicio + 1 :]:
        if linea.startswith("## "):
            break
        if not linea.lstrip().startswith("|"):
            if en_tabla:
                break
            continue
        en_tabla = True
        celdas = _celdas(linea)
        identificador = celdas[0].replace("**", "").strip()
        if not PATRON_ID.match(identificador):
            continue
        if len(celdas) < COLUMNAS:
            raise ErrorExpediente(
                f"{origen}: la fila {identificador} tiene {len(celdas)} columnas; se esperan 6"
            )
        if any(afirmacion.id == identificador for afirmacion in afirmaciones):
            raise ErrorExpediente(f"{origen}: el ID {identificador} está repetido")
        afirmaciones.append(
            Afirmacion(
                id=identificador,
                redaccion=celdas[1],
                tipo=celdas[2],
                fuentes=_lista(celdas[3]),
                escenas=_lista(celdas[4]),
                estado=" | ".join(celdas[5:]),
                es_ficcion=es_ficcion(celdas[2]),
            )
        )
    if not afirmaciones:
        raise ErrorExpediente(f"{origen}: la tabla de afirmaciones está vacía")
    return afirmaciones


def ids_fuentes(texto: str) -> set[str]:
    """IDs de la primera columna de la tabla tras «## Fuentes» (F01…); vacío si no hay sección."""
    lineas = texto.splitlines()
    inicio = next(
        (i for i, linea in enumerate(lineas) if linea.strip() == ENCABEZADO_FUENTES), None
    )
    if inicio is None:
        return set()
    ids: set[str] = set()
    for linea in lineas[inicio + 1 :]:
        if linea.startswith("## "):
            break
        if linea.lstrip().startswith("|"):
            identificador = _celdas(linea)[0].replace("**", "").strip()
            if PATRON_ID.match(identificador):
                ids.add(identificador)
    return ids


def leer_expediente(dir_episodio: Path, ruta_narrativa: Path | None = None) -> Expediente:
    carpeta = Path(dir_episodio)
    if not carpeta.is_dir():
        raise ErrorExpediente(f"no existe el directorio del episodio: {carpeta}")
    meta = _leer_meta(carpeta / "episodio.json")
    brief = _leer_texto(carpeta / str(meta.get("brief", "brief.md")))
    nombre_fuentes = str(meta.get("fuentes", "fuentes.md"))
    fuentes = _leer_texto(carpeta / nombre_fuentes)
    narrativa = _leer_texto(ruta_narrativa or RUTA_NARRATIVA)
    return Expediente(
        dir=carpeta,
        meta=meta,
        brief=brief,
        afirmaciones=parsear_afirmaciones(fuentes, nombre_fuentes),
        narrativa=narrativa,
    )


def resumen(expediente: Expediente) -> str:
    meta = expediente.meta
    identificador = meta.get("id", "?")
    titulo = meta.get("titulo_trabajo") or meta.get("titulo") or "(sin título)"
    ficciones = sum(1 for afirmacion in expediente.afirmaciones if afirmacion.es_ficcion)
    ids = " ".join(expediente.ids())
    lineas = [
        f"expediente: {expediente.dir.name}",
        f"id: {identificador}",
        f"titulo: {titulo}",
        f"afirmaciones: {len(expediente.afirmaciones)} (ficciones: {ficciones})",
        f"ids: {ids}",
        f"narrativa: {len(expediente.narrativa)} caracteres",
    ]
    return "\n".join(lineas)
