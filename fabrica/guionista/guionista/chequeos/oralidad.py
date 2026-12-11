"""Chequeos de oralidad: lo que Felipe rechazó de un guion que pasaba todo lo demás.

Son funciones puras. Detectan fallas concretas y repetibles; no miden si algo engancha.
C13 órdenes, C14 anuncios y C15 aclaraciones de producción son errores.
C16 nombres propios, C17 cifras seguidas y C18 mucha voz por evento visual solo avisan,
porque a veces sirven a la historia y el número de cortes no equivale a ritmo.
La etapa `relato` aplica además C19 (apertura sin «tú» o sin pregunta, aviso: también lo levanta
el polerón, que Felipe aprobó) y C20 (pasarse del tope de duración, error).
"""

import re

from guionista.modelos import Guion, Severidad, Violacion

ORDENES = re.compile(
    r"\b(?:guarda esa|gu[aá]rdate|an[oó]ta(?:lo|la)?\b|apunta esa|f[ií]jate|recuerda esto|"
    r"no olvides|presta atenci[oó]n)|(?:^|[.?!:;,]\s+)(?:apuesta|mete|pon|anota|mira)\b",
    re.IGNORECASE,
)
ANUNCIOS = re.compile(
    r"\b(?:dejemos anotad\w+|vamos a volver|volvamos al?|leamos|repasemos|hagamos lo|"
    r"a continuaci[oó]n|en este video|como dijimos|antes de seguir|veamos ahora)\b",
    re.IGNORECASE,
)
PRODUCCION = re.compile(
    r"\b(?:lo que ves es un dibujo|un dibujo nuestro|no (?:es )?su rostro|esta recreaci[oó]n|"
    r"recreaci[oó]n dibujada|imagen generada|ilustraci[oó]n de este video)\b",
    re.IGNORECASE,
)
NOMBRE_PROPIO = re.compile(r"(?<=[a-záéíóúñ,;] )[A-ZÁÉÍÓÚÑ][a-záéíóúñ]{2,}")
NOMBRES_COMUNES = frozenset(
    {
        "Chile",
        "Navidad",
        "Tierra",
        "Sol",
        "Luna",
        "América",
        "Latinoamérica",
        "Estados",
        "Unidos",
        "Dios",
        "Internet",
        "YouTube",
    }
)
NUMERO = (
    r"(?:dos|tres|cuatro|cinco|seis|siete|ocho|nueve|diez|once|doce|trece|catorce|quince|"
    r"veinte|veinti\w+|treinta|cuarenta|cincuenta|sesenta|setenta|ochenta|noventa|cien|ciento|"
    r"\w+cientos|mil|millones|millón|por ciento)"
)
CIFRA = re.compile(rf"\b{NUMERO}(?:\s+(?:y\s+)?{NUMERO})*\b", re.IGNORECASE)
MAX_CIFRAS_BLOQUE = 3
MAX_PALABRAS_POR_ANCLA = 80
SEGUNDA_PERSONA = re.compile(r"\b(?:t[úu]|te|ti|tus|contigo)\b", re.IGNORECASE)
PALABRAS_APERTURA = 85  # unos 30 s a 169 palabras por minuto
MARGEN_TOPE = 1.1


def _buscar(
    guion: Guion, patron: re.Pattern[str], codigo: str, severidad: Severidad, explica: str
) -> list[Violacion]:
    resultado = []
    for escena in guion.escenas:
        for i, bloque in enumerate(escena.bloques, 1):
            for m in patron.finditer(bloque.texto):
                resultado.append(
                    Violacion(
                        codigo=codigo,
                        severidad=severidad,
                        escena=escena.id,
                        bloque=i,
                        detalle=f"«{m.group(0).strip(' .?!:;')}»: {explica}",
                        alcance="frase",
                    )
                )
    return resultado


def c13_ordenes(guion: Guion) -> list[Violacion]:
    return _buscar(
        guion, ORDENES, "C13", "error", "no le des órdenes; haz la pregunta y deja que piense"
    )


def c14_anuncios(guion: Guion) -> list[Violacion]:
    return _buscar(guion, ANUNCIOS, "C14", "error", "cuenta lo que pasa; no anuncies el video")


def c15_produccion(guion: Guion) -> list[Violacion]:
    return _buscar(guion, PRODUCCION, "C15", "error", "esa aclaración va en pantalla, no en la voz")


def c16_nombres(guion: Guion) -> list[Violacion]:
    resultado = []
    for v in _buscar(
        guion, NOMBRE_PROPIO, "C16", "aviso", "¿el espectador lo conoce o la historia lo necesita?"
    ):
        nombre = v.detalle.split("»")[0].lstrip("«")
        if nombre not in NOMBRES_COMUNES:
            resultado.append(v)
    return resultado


def c17_cifras(guion: Guion) -> list[Violacion]:
    resultado = []
    for escena in guion.escenas:
        for i, bloque in enumerate(escena.bloques, 1):
            n = len(CIFRA.findall(bloque.texto))
            if n > MAX_CIFRAS_BLOQUE:
                resultado.append(
                    Violacion(
                        codigo="C17",
                        severidad="aviso",
                        escena=escena.id,
                        bloque=i,
                        detalle=f"{n} cifras en un solo bloque suenan a clase",
                        alcance="frase",
                    )
                )
    return resultado


def c18_voz_por_evento(guion: Guion) -> list[Violacion]:
    resultado = []
    for escena in guion.escenas:
        palabras = len(escena.narracion().split())
        if escena.anclas and palabras / len(escena.anclas) > MAX_PALABRAS_POR_ANCLA:
            resultado.append(
                Violacion(
                    codigo="C18",
                    severidad="aviso",
                    escena=escena.id,
                    detalle=f"{palabras} palabras con {len(escena.anclas)} eventos visuales: "
                    "¿qué cambia a la vista mientras tanto?",
                    alcance="escena",
                )
            )
    return resultado


def c19_apertura(guion: Guion) -> list[Violacion]:
    apertura = " ".join(" ".join(e.narracion() for e in guion.escenas).split()[:PALABRAS_APERTURA])
    faltan = []
    if not SEGUNDA_PERSONA.search(apertura):
        faltan.append("no le habla al espectador")
    if "?" not in apertura:
        faltan.append("no hace ninguna pregunta")
    if not faltan:
        return []
    return [
        Violacion(
            codigo="C19",
            severidad="aviso",
            escena=guion.escenas[0].id,
            detalle=f"los primeros treinta segundos {' y '.join(faltan)}",
            alcance="escena",
        )
    ]


def c20_tope(guion: Guion, tope_palabras: int) -> list[Violacion]:
    palabras = sum(len(e.narracion().split()) for e in guion.escenas)
    if palabras <= tope_palabras * MARGEN_TOPE:
        return []
    return [
        Violacion(
            codigo="C20",
            severidad="error",
            detalle=f"{palabras} palabras, tope {tope_palabras}: quita lo que menos aporta",
            alcance="plan",
        )
    ]


def chequear_oralidad(guion: Guion) -> list[Violacion]:
    return [
        *c13_ordenes(guion),
        *c14_anuncios(guion),
        *c15_produccion(guion),
        *c16_nombres(guion),
        *c17_cifras(guion),
        *c18_voz_por_evento(guion),
    ]
