"""Chequeo C37: el esqueleto de una referencia no arrastra nombres ni frases del video ajeno.

`relato --referencia` (09-11-2026, curso System Academy: «misma estructura, sin copiar») toma de un
video que funcionó solo su forma. Las cifras y el largo ya los rechaza el modelo pydantic; aquí se
comprueba, sin LLM, que ningún nombre propio ni frase de la transcripción pase al esqueleto, que es
lo único que ve el escritor.
"""

import re

from guionista.chequeos.cortos import _palabras
from guionista.modelos import EsqueletoReferencia, Violacion

NGRAMA_FUGA = 6
PATRON_CAPITAL = re.compile(r"^[A-ZÁÉÍÓÚÑÜ][a-záéíóúñü]{2,}$")
PATRON_INICIO = re.compile(r"[.?!¿¡:;\n«\"—#*]+")


def _textos(esqueleto: EsqueletoReferencia) -> list[str]:
    """Todo lo que del esqueleto llega al escritor (el título de la referencia no llega)."""
    return [
        *(f"{p.funcion} {p.que_hace}" for p in esqueleto.pasos),
        *esqueleto.recursos,
        esqueleto.cierre,
    ]


def nombres_propios(transcripcion: str) -> set[str]:
    """Palabras con mayúscula a mitad de oración que nunca aparecen en minúscula (en minúscula)."""
    capitalizadas: set[str] = set()
    for oracion in PATRON_INICIO.split(transcripcion):
        for palabra in oracion.split()[1:]:
            limpia = palabra.strip(",()[]'’")
            if PATRON_CAPITAL.match(limpia):
                capitalizadas.add(limpia.lower())
    comunes = set(re.findall(r"\b[a-záéíóúñü]+\b", transcripcion))
    return capitalizadas - comunes


def _ngramas(palabras: list[str], n: int) -> set[tuple[str, ...]]:
    return {tuple(palabras[i : i + n]) for i in range(len(palabras) - n + 1)}


def c37_fugas(esqueleto: EsqueletoReferencia, transcripcion: str) -> list[Violacion]:
    """Error por cada nombre propio o frase de seis palabras de la transcripción en el esqueleto."""
    nombres = nombres_propios(transcripcion)
    frases = _ngramas(_palabras(transcripcion), NGRAMA_FUGA)
    violaciones: list[Violacion] = []
    for texto in _textos(esqueleto):
        palabras_texto = {p.lower().strip(',.;:¿?¡!()«»"') for p in texto.split()}
        for nombre in sorted(nombres & palabras_texto):
            violaciones.append(_fuga(f"nombre propio de la referencia: «{nombre}» en «{texto}»"))
        copiadas = sorted(_ngramas(_palabras(texto), NGRAMA_FUGA) & frases)
        if copiadas:  # una por texto: las frases largas comparten varios n-gramas
            violaciones.append(_fuga(f"frase copiada de la referencia: «{' '.join(copiadas[0])}»"))
    return violaciones


def _fuga(detalle: str) -> Violacion:
    return Violacion(codigo="C37", severidad="error", detalle=detalle, alcance="plan")
