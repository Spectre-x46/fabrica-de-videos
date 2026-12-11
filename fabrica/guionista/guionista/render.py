"""Dibuja un `Guion` en los tres formatos congelados del repo.

`guion.md`, `guion-lectura.md` y `locucion/guion-locucion.md` siguen la forma de los expedientes
existentes; no se inventan viñetas ni encabezados.
"""

from datetime import date

from guionista import __version__
from guionista.modelos import EscenaGuion, Guion

ESTADO = "guion_en_revision"
CONVENCIONES = [
    "**Convenciones:**",
    "- **Narración** es lo que se locuta.",
    "- **[A..]** son afirmaciones de `fuentes.md`.",
    "- **Anclas:** palabra de la narración → evento visual.",
]


def contar_palabras(texto: str) -> int:
    return len(texto.split())


def _sin_comillas(texto: str) -> str:
    return texto.strip().strip("«»").strip()


def _lista(etiqueta: str, elementos: list[str], *, numerada: bool = False) -> list[str]:
    if not elementos:
        return [f"- **{etiqueta}:** —"]
    lineas = [f"- **{etiqueta}:**"]
    for i, elemento in enumerate(elementos, start=1):
        lineas.append(f"  {i}. {elemento}" if numerada else f"  - {elemento}")
    return lineas


def _anclas(escena: EscenaGuion) -> str:
    if not escena.anclas:
        return "—"
    partes = [
        f"`{palabra}` → {evento}" if evento else f"`{palabra}`" for palabra, evento in escena.anclas
    ]
    return " · ".join(partes)


def _escena_md(escena: EscenaGuion) -> list[str]:
    narracion: list[str] = []
    for i, bloque in enumerate(escena.bloques):
        if i:
            narracion.append(">")
        narracion.append(f"> {bloque.texto}")
    return [
        f"## {escena.id} · {escena.titulo}",
        "",
        "**Narración**",
        *narracion,
        "",
        f"- **Afirmaciones:** {', '.join(escena.ids_afirmaciones()) or '—'}",
        f"- **Intención:** {escena.intencion or '—'}",
        *_lista("Acción visible", escena.accion_visible, numerada=True),
        *_lista("Recursos", escena.recursos),
        *_lista("Sonido", escena.sonido),
        f"- **Anclas:** {_anclas(escena)}",
        f"- **Enlace:** {escena.enlace or '—'}",
        "",
        "---",
        "",
    ]


def render_guion(guion: Guion, *, id_episodio: str, version: str, fecha: date, carpeta: str) -> str:
    lineas = [
        f"# Episodio {id_episodio} — {guion.titulo}",
        "",
        f"**Guion {version} · {fecha:%d-%m-%Y} · estado: `{ESTADO}`** "
        f"(generado por el guionista {__version__} desde `{carpeta}`)",
        "",
        f"- **Pregunta:** {guion.pregunta}",
        f"- **Promesa:** {guion.promesa}",
        "- **Transformación:**",
        f"  - **Antes:** «{_sin_comillas(guion.antes)}»",
        f"  - **Después:** «{_sin_comillas(guion.despues)}»",
        f"- **Transferencia:** {guion.transferencia}",
        f"- **Forma:** {guion.forma}",
        "",
        *CONVENCIONES,
        "",
        "---",
        "",
    ]
    for escena in guion.escenas:
        lineas += _escena_md(escena)
    return "\n".join(lineas).rstrip("\n") + "\n"


def render_lectura(guion: Guion, *, version: str) -> str:
    lineas = [
        f"# {guion.titulo}",
        "",
        f"*Lectura corrida del guion {version}: solo la narración, generada desde `guion.md`.*",
        "",
    ]
    for escena in guion.escenas:
        lineas += [
            f"### {escena.id} · {escena.titulo} · {contar_palabras(escena.narracion())} palabras",
            "",
        ]
        for bloque in escena.bloques:
            lineas += [bloque.texto, ""]
    return "\n".join(lineas).rstrip("\n") + "\n"


def render_locucion(guion: Guion, *, id_episodio: str, version: str) -> str:
    lineas = [
        f"# Guion de locución {version}: episodio {id_episodio}",
        "",
        "Una línea por bloque: intención, texto y pausa. Generada por el guionista.",
        "",
    ]
    for escena in guion.escenas:
        lineas.append(f"## {escena.id} · {escena.titulo}")
        for bloque in escena.bloques:
            intencion = ">".join(bloque.intenciones) or "informa"
            pausa = "" if bloque.pausa is None else f" (pausa {format(bloque.pausa, 'g')})"
            lineas.append(f"{{{intencion}}} {bloque.texto}{pausa}")
        lineas.append("")
    return "\n".join(lineas).rstrip("\n") + "\n"
