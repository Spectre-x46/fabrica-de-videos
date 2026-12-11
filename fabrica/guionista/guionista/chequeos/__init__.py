"""Chequeos deterministas: funciones puras que devuelven `list[Violacion]`."""

from guionista.modelos import Violacion

ENCABEZADO = "| Código | Severidad | Escena | Bloque | Alcance | Detalle |"
SEPARADOR = "|---|---|---|---|---|---|"


def errores(violaciones: list[Violacion]) -> list[Violacion]:
    return [v for v in violaciones if v.severidad == "error"]


def avisos(violaciones: list[Violacion]) -> list[Violacion]:
    return [v for v in violaciones if v.severidad == "aviso"]


def _orden(violacion: Violacion) -> tuple[int, str, str]:
    return (0 if violacion.severidad == "error" else 1, violacion.escena or "", violacion.codigo)


def tabla_markdown(violaciones: list[Violacion]) -> str:
    if not violaciones:
        return "Sin violaciones."
    filas = [ENCABEZADO, SEPARADOR]
    for v in sorted(violaciones, key=_orden):
        detalle = v.detalle.replace("|", "\\|").replace("\n", " ")
        escena = v.escena or "—"
        bloque = "—" if v.bloque is None else str(v.bloque)
        filas.append(
            f"| {v.codigo} | {v.severidad} | {escena} | {bloque} | {v.alcance} | {detalle} |"
        )
    return "\n".join(filas)
