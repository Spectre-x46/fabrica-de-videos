"""Etapa `premisas`: propone qué video merece existir, antes de abrir un expediente.

No predice interés ni aprueba nada: entrega hipótesis baratas para descartar temprano.
"""

import re
import unicodedata
from pathlib import Path

from guionista.llm.estructurado import Gateway
from guionista.modelos import Premisas
from guionista.plantillas import cargar_plantilla, esquema_de

CANTIDAD_POR_DEFECTO = 8
SIN_DATOS = "(sin datos: no se consultó YouTube)"


def crear_premisas(
    gateway: Gateway,
    tema: str,
    narrativa: str,
    datos: str = SIN_DATOS,
    cantidad: int = CANTIDAD_POR_DEFECTO,
) -> Premisas:
    plantilla = cargar_plantilla("premisas")
    sistema, mensaje = plantilla.render(
        cantidad=str(cantidad),
        narrativa=narrativa,
        tema=tema,
        datos=datos,
        esquema=esquema_de(Premisas),
    )
    return gateway.pedir("premisas", Premisas, sistema, mensaje, plantilla.version)


def render_premisas_md(tema: str, premisas: Premisas) -> str:
    lineas = [
        f"# Premisas: {tema}",
        "",
        "Hipótesis para descartar, no predicciones. Elige una y prueba su apertura y su escena "
        "decisiva antes de producir el video completo.",
        "",
    ]
    for n, p in enumerate(premisas.premisas, 1):
        lineas += [
            f"## {n}. {p.pregunta}",
            "",
            f"- **Revelación:** {p.revelacion}",
            f"- **Se ve:** {p.demostracion_visual}",
            f"- **Cambia a la vista:** {p.quien_o_que_cambia}",
            f"- **Protagonista (historia y portada):** {p.protagonista}",
            "- **Progresión:** " + " → ".join(p.progresion),
            "- **Títulos:** " + " · ".join(p.titulos),
            f"- **Miniatura:** {p.miniatura}",
            f"- **Riesgo:** {p.riesgo}",
            "",
        ]
    return "\n".join(lineas)


def _slug(texto: str) -> str:
    plano = unicodedata.normalize("NFD", texto.lower())
    plano = "".join(c for c in plano if unicodedata.category(c) != "Mn")
    return re.sub(r"[^a-z0-9]+", "-", plano).strip("-")[:50] or "premisas"


def proponer(
    gateway: Gateway, tema: str, narrativa: str, dir_salida: Path, datos: str, cantidad: int
) -> tuple[Path, Premisas]:
    premisas = crear_premisas(gateway, tema, narrativa, datos, cantidad)
    dir_salida.mkdir(parents=True, exist_ok=True)
    ruta = dir_salida / f"{_slug(tema)}.md"
    ruta.write_text(render_premisas_md(tema, premisas), encoding="utf-8")
    ruta.with_suffix(".json").write_text(
        premisas.model_dump_json(indent=1) + "\n", encoding="utf-8"
    )
    return ruta, premisas
