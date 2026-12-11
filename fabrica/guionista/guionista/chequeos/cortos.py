"""Chequeos de los cortos: tensión verificable, no gusto (C21-C29).

Base (06-11-2026, ep. 004): el corto que más retuvo abría con una contradicción que el
espectador siente y la resolvía al final («la mano miente»); los que «preguntan y responden de
corrido» no dejaron nada pendiente. Evidencia: brecha de información (Loewenstein 1994),
refutación de ideas erróneas (Muller 2008; Schroeder y Kucera 2022), predicción antes de la
respuesta (Brod et al. 2018), «pero / por lo tanto» (Parker y Stone). Detalle en
`investigacion-fabrica-videos/04-narrativa/tension-en-cortos-2026-11-06.md`.
"""

import re
import unicodedata

from guionista.modelos import Corto, Cortos, Violacion

PALABRAS_MAX = 110  # ~40 s a 165 palabras por minuto
CONTEXTO_INICIAL = re.compile(
    r"\b(hace (unos |mas de |casi )?[a-z]+( [a-z]+){0,3} (anos|siglos)"
    r"|en (el )?(ano )?(dos mil|mil|novecientos)|en el siglo|hoy vamos|en este video)\b"
)
PALABRAS_APERTURA = 10
POS_GIRO = 0.4
POS_RESPUESTA = 0.6
PALABRAS_RESPUESTA = 20
VACIAS = frozenset(
    [
        "el",
        "la",
        "los",
        "las",
        "un",
        "una",
        "unos",
        "unas",
        "de",
        "del",
        "y",
        "o",
        "que",
        "en",
        "a",
        "al",
        "por",
        "para",
        "con",
        "sin",
        "se",
        "su",
        "sus",
        "es",
        "son",
        "lo",
        "le",
        "les",
        "ya",
        "no",
        "mas",
        "muy",
        "como",
        "pero",
        "cada",
        "este",
        "esta",
        "eso",
        "esa",
    ]
)


def _plano(texto: str) -> str:
    sin = unicodedata.normalize("NFD", texto.lower())
    return "".join(c for c in sin if unicodedata.category(c) != "Mn")


def _palabras(texto: str) -> list[str]:
    return re.findall(r"[a-zñ0-9]+", _plano(texto))


def _texto(corto: Corto) -> str:
    return " ".join(e.narracion() for e in corto.guion.escenas)


def _oraciones(texto: str) -> list[str]:
    return [o for o in re.split(r"(?<=[.?!])\s+", texto.strip()) if o]


def _aparece(termino: str, palabras: list[str]) -> int | None:
    """Índice de la primera palabra donde aparece el término (frase de una o más palabras)."""
    t = _palabras(termino)
    for i in range(len(palabras) - len(t) + 1):
        if palabras[i : i + len(t)] == t:
            return i
    return None


def _v(codigo: str, severidad: str, n: int, detalle: str) -> Violacion:
    return Violacion(
        codigo=codigo, severidad=severidad, escena=f"C{n}", detalle=detalle, alcance="escena"
    )


def chequear_corto(corto: Corto, n: int, ids: set[str] | None = None) -> list[Violacion]:
    texto = _texto(corto)
    palabras = _palabras(texto)
    total = max(1, len(palabras))
    resultado: list[Violacion] = []
    banner = _palabras(corto.banner)
    dichos = [t for t in corto.terminos_respuesta if _aparece(t, banner) is not None]
    if dichos:
        resultado.append(
            _v("C21", "error", n, f"el banner dice la respuesta ({', '.join(dichos)})")
        )
    oraciones = _oraciones(texto)
    if oraciones and CONTEXTO_INICIAL.search(" ".join(_palabras(oraciones[0])[:PALABRAS_APERTURA])):
        resultado.append(
            _v("C22", "aviso", n, "abre con contexto (fecha o lugar) en vez del choque")
        )
    bloques = [b for e in corto.guion.escenas for b in e.bloques]
    inicio_bloque, acumulado = [], 0
    for b in bloques:
        inicio_bloque.append(acumulado)
        acumulado += len(_palabras(b.texto))
    primera = min((f.bloque for f in corto.fallidas), default=None)
    if primera is None or primera > len(bloques) or inicio_bloque[primera - 1] > total * POS_GIRO:
        resultado.append(
            _v("C23", "error", n, "la primera explicación fallida no cae antes del 40 %")
        )
    for f in corto.fallidas:
        if ids is not None and f.hecho not in ids:
            resultado.append(
                _v("C23", "error", n, f"la explicación fallida cae por {f.hecho}, que no existe")
            )
        elif f.bloque <= len(bloques) and f.hecho not in bloques[f.bloque - 1].afirmaciones:
            resultado.append(
                _v(
                    "C29",
                    "aviso",
                    n,
                    f"el bloque {f.bloque} tumba una explicación sin citar {f.hecho}",
                )
            )
    temprano = [
        t
        for t in corto.terminos_respuesta
        if (i := _aparece(t, palabras)) is not None and i < total * POS_RESPUESTA
    ]
    if temprano:
        resultado.append(
            _v("C24", "error", n, f"la respuesta llega antes del 60 % ({', '.join(temprano)})")
        )
    if not any(_aparece(t, palabras) is not None for t in corto.terminos_respuesta):
        resultado.append(_v("C24", "error", n, "la narración nunca dice la respuesta"))
    if len(_palabras(corto.respuesta)) > PALABRAS_RESPUESTA:
        resultado.append(_v("C25", "aviso", n, "la respuesta no cabe en una frase corta"))
    if len(oraciones) >= 2:
        inicio = set(_palabras(oraciones[0])) - VACIAS
        final = set(_palabras(oraciones[-1])) - VACIAS
        if not inicio & final:
            resultado.append(_v("C26", "aviso", n, "la última frase no retoma la primera (bucle)"))
    if len(palabras) > PALABRAS_MAX:
        resultado.append(
            _v("C28", "error", n, f"{len(palabras)} palabras, tope {PALABRAS_MAX} (unos 40 s)")
        )
    return resultado


def c27_respuestas_distintas(cortos: Cortos) -> list[Violacion]:
    """Dos cortos no comparten respuesta: cada uno es una etapa distinta de la historia."""
    resultado = []
    for i, a in enumerate(cortos.cortos, 1):
        for j, b in enumerate(cortos.cortos[i:], i + 1):
            comunes = {_plano(t) for t in a.terminos_respuesta} & {
                _plano(t) for t in b.terminos_respuesta
            }
            if comunes:
                resultado.append(
                    _v(
                        "C27",
                        "error",
                        j,
                        f"comparte la respuesta del corto {i}: {', '.join(comunes)}",
                    )
                )
    return resultado


def chequear_cortos(cortos: Cortos, ids: set[str] | None = None) -> list[Violacion]:
    resultado = [v for n, c in enumerate(cortos.cortos, 1) for v in chequear_corto(c, n, ids)]
    return resultado + c27_respuestas_distintas(cortos)


# C23 es estructural, no léxico: la explicación fallida declara el hecho (ID) que la
# tumba y el bloque donde cae (escalera de Xie y Riedl 2024; enlace como dato de
# fable-teller). Así no premia un «pero» de muletilla, que `narrativa.md` desaconseja.
