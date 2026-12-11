"""Lee `guion.md` y `guion-locucion.md` (generados o escritos a mano) de vuelta a modelos."""

import re

from guionista.modelos import Bloque, EscenaGuion, Guion

PATRON_ESCENA = re.compile(r"^## (S\d{2}) · (.+)$")
PATRON_VINETA = re.compile(r"^- \*\*([^*]+):\*\*\s*(.*)$")
PATRON_ID = re.compile(r"\b[A-Z]\d{2,3}\b")
PATRON_ESCENA_ID = re.compile(r"^S\d{2}$")
PATRON_ANCLA = re.compile(r"^`([^`]+)`(?:\s*→\s*(.+))?$")
PATRON_LOCUCION = re.compile(r"^\s*\{([\w>]+)\}\s*(.+)$")
PATRON_OPCION = re.compile(r"\s*\(\w+ [-\d.]+\)\s*$")
PATRON_LISTA = re.compile(r"^(?:\d+\.|-)\s+")
CABECERA = {
    "Pregunta": "pregunta",
    "Promesa": "promesa",
    "Antes": "antes",
    "Después": "despues",
    "Transferencia": "transferencia",
    "Forma": "forma",
}


def _titulo(linea: str) -> str:
    texto = linea[2:].strip()
    return texto.split(" — ", 1)[1].strip() if " — " in texto else texto


def _cabecera(lineas: list[str]) -> dict[str, str]:
    datos: dict[str, str] = {}
    for linea in lineas:
        if PATRON_ESCENA.match(linea):
            break
        m = re.match(r"^\s*- \*\*([^*]+):\*\*\s*(.*)$", linea)
        if m and m.group(1) in CABECERA and CABECERA[m.group(1)] not in datos:
            datos[CABECERA[m.group(1)]] = m.group(2).strip().strip("«»").strip()
    return datos


def _vinetas(lineas: list[str]) -> dict[str, tuple[str, list[str]]]:
    """Viñetas de primer nivel `- **Etiqueta:** texto` con sus líneas sangradas de continuación."""
    vinetas: dict[str, tuple[str, list[str]]] = {}
    actual: str | None = None
    for linea in lineas:
        m = PATRON_VINETA.match(linea)
        if m:
            actual = m.group(1)
            vinetas[actual] = (m.group(2).strip(), [])
        elif linea.startswith((" ", "\t")) and linea.strip():
            if actual:
                vinetas[actual][1].append(linea.strip())
        elif linea.strip():
            actual = None  # texto sin sangría: termina la viñeta en curso
    return vinetas


def _entradas(vineta: tuple[str, list[str]] | None) -> list[str]:
    if vineta is None:
        return []
    mismo, continuacion = vineta
    if continuacion:
        return [PATRON_LISTA.sub("", c) for c in continuacion]
    return [] if mismo in ("", "—") else [mismo]


def _anclas(texto: str) -> list[tuple[str, str]]:
    anclas = []
    for parte in texto.split(" · "):
        m = PATRON_ANCLA.match(parte.strip())
        if m:
            anclas.append((m.group(1), (m.group(2) or "").strip()))
    return anclas


def _escena(identificador: str, titulo: str, lineas: list[str]) -> EscenaGuion:
    parrafos: list[list[str]] = []
    resto: list[str] = []
    en_narracion = False
    for linea in lineas:
        if linea.strip() == "**Narración**":
            en_narracion = True
            parrafos.append([])
            continue
        if en_narracion and linea.startswith(">"):
            contenido = linea[1:].strip()
            if contenido:
                parrafos[-1].append(contenido)
            elif parrafos[-1]:
                parrafos.append([])
            continue
        en_narracion = False
        resto.append(linea)
    textos = [" ".join(p) for p in parrafos if p] or ["—"]
    vinetas = _vinetas(resto)
    afirmaciones_vineta = vinetas.get("Afirmaciones", ("", []))
    crudo = " ".join([afirmaciones_vineta[0], *afirmaciones_vineta[1]])
    ids: list[str] = []
    for token in PATRON_ID.findall(crudo):
        if not PATRON_ESCENA_ID.match(token) and token not in ids:
            ids.append(token)
    bloques = [Bloque(texto=t, afirmaciones=ids if i == 0 else []) for i, t in enumerate(textos)]
    intencion = vinetas.get("Intención", ("", []))
    anclas = vinetas.get("Anclas", ("", []))
    enlace = vinetas.get("Enlace", ("", []))
    return EscenaGuion(
        id=identificador,
        titulo=titulo.strip(),
        bloques=bloques,
        intencion=" ".join([intencion[0], *intencion[1]]).strip(),
        accion_visible=_entradas(vinetas.get("Acción visible")),
        recursos=_entradas(vinetas.get("Recursos")),
        sonido=_entradas(vinetas.get("Sonido")),
        anclas=_anclas(" ".join([anclas[0], *anclas[1]])),
        enlace=" ".join([enlace[0], *enlace[1]]).strip(),
    )


def parsear_guion(texto: str) -> Guion:
    lineas = texto.splitlines()
    titulo = next((_titulo(linea) for linea in lineas if linea.startswith("# ")), "")
    escenas: list[EscenaGuion] = []
    actual: tuple[str, str] | None = None
    cuerpo: list[str] = []
    for linea in [*lineas, "## FIN"]:
        if linea.startswith("## "):
            if actual:
                escenas.append(_escena(actual[0], actual[1], cuerpo))
            m = PATRON_ESCENA.match(linea)
            actual = (m.group(1), m.group(2)) if m else None
            cuerpo = []
        elif actual:
            cuerpo.append(linea)
    return Guion(titulo=titulo, escenas=escenas, **_cabecera(lineas))


def parsear_locucion(texto: str) -> list[tuple[str | None, list[str], str]]:
    """Por línea de locución: escena en curso, intenciones y texto (sin las opciones finales)."""
    resultado: list[tuple[str | None, list[str], str]] = []
    escena: str | None = None
    for linea in texto.splitlines():
        m_escena = PATRON_ESCENA.match(linea)
        if m_escena:
            escena = m_escena.group(1)
            continue
        m = PATRON_LOCUCION.match(linea)
        if m:
            texto_linea = m.group(2)
            while PATRON_OPCION.search(texto_linea):
                texto_linea = PATRON_OPCION.sub("", texto_linea)
            resultado.append((escena, m.group(1).split(">"), texto_linea.strip()))
    return resultado
