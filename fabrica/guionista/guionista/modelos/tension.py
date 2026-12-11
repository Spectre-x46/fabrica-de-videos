"""Modelos de tensión: los tres cortos de una idea (C21-C29), el plan del relato largo (C30-C36)
y el esqueleto de un video de referencia (C37).

Separados de `modelos/__init__.py` por tamaño (06-11-2026).
Se importan siempre desde `guionista.modelos`.
"""

import re
from typing import Annotated, Literal

from pydantic import AfterValidator, Field, model_validator

from guionista.modelos import ID_ESCENA, Guion, Modelo


class Fallida(Modelo):
    """Una explicación que el espectador daría, y el hecho que la tumba (escalera de cortos)."""

    explicacion: str = Field(min_length=1)
    hecho: str = Field(pattern=r"^A\d+$")
    bloque: int = Field(ge=1)


class Corto(Modelo):
    """Un corto de 30-45 s: una sola historia con choque, giro y respuesta guardada (ep. 004)."""

    etapa: str = Field(min_length=1)
    banner: str = Field(min_length=1)
    creencia: str = Field(min_length=1)
    respuesta: str = Field(min_length=1)
    terminos_respuesta: list[str] = Field(min_length=1, max_length=4)
    no_cuenta: str = Field(min_length=1)
    fallidas: list[Fallida] = Field(min_length=1, max_length=3)
    guion: Guion


class Cortos(Modelo):
    pregunta_comun: str = Field(min_length=1)
    cortos: list[Corto] = Field(min_length=3, max_length=3)


class Peldano(Modelo):
    """Un intento del largo que falla por un hecho; cada uno, por una razón más profunda."""

    explicacion: str = Field(min_length=1)
    hecho: str = Field(pattern=r"^A\d+$")
    escena: str = Field(pattern=ID_ESCENA)


class PreguntaAbierta(Modelo):
    """Una pregunta que el espectador se lleva de una escena y que otra posterior cierra."""

    id: str = Field(pattern=r"^P\d+$")
    texto: str = Field(min_length=1)
    abre: str = Field(pattern=ID_ESCENA)
    cierra: str = Field(pattern=ID_ESCENA)


class Enlace(Modelo):
    """Por qué se pasa a la escena `hacia`: «pero» o «por eso», con el hecho que lo provoca."""

    hacia: str = Field(pattern=ID_ESCENA)
    tipo: Literal["pero", "por_eso", "y_ademas"]
    hecho: str | None = Field(default=None, pattern=r"^A\d+$")


class PlanRelato(Modelo):
    """El esqueleto de tensión del largo, escrito antes que la prosa (relato v4, 06-11-2026)."""

    creencia: str = Field(min_length=1)
    respuesta: str = Field(min_length=1)
    terminos_respuesta: list[str] = Field(min_length=1, max_length=4)
    escena_respuesta: str = Field(pattern=ID_ESCENA)
    escalera: list[Peldano] = Field(min_length=2, max_length=4)
    preguntas: list[PreguntaAbierta] = Field(min_length=2)
    enlaces: list[Enlace] = []


class Relato(Modelo):
    plan: PlanRelato
    guion: Guion


# Esqueleto de referencia (`relato --referencia`, 09-11-2026): la forma de un video que ya
# funcionó, sin sus hechos. Los topes de palabras y la prohibición de cifras fuerzan la
# abstracción; si el modelo no cumple, el Gateway le pide corregir con el error de pydantic.
PALABRAS_QUE_HACE = 30
PALABRAS_RECURSO = 20
PALABRAS_CIERRE = 40


def _abstracto(maximo: int) -> AfterValidator:
    def validar(texto: str) -> str:
        if re.search(r"\d", texto):
            raise ValueError("sin cifras: describe qué hace el paso, no el dato de la referencia")
        if len(texto.split()) > maximo:
            raise ValueError(f"más de {maximo} palabras: descríbelo en abstracto, más corto")
        return texto

    return AfterValidator(validar)


class PasoEsqueleto(Modelo):
    """Un paso de la forma: qué función cumple y en qué proporción del video empieza."""

    orden: int = Field(ge=1)
    inicio: float = Field(ge=0, le=1)
    funcion: str = Field(min_length=1, max_length=40)
    que_hace: Annotated[str, Field(min_length=1), _abstracto(PALABRAS_QUE_HACE)]


class EsqueletoReferencia(Modelo):
    """La estructura de un video ajeno: el escritor la sigue y nunca ve la transcripción."""

    titulo_referencia: str = Field(min_length=1)
    pasos: list[PasoEsqueleto] = Field(min_length=3, max_length=16)
    recursos: list[Annotated[str, Field(min_length=1), _abstracto(PALABRAS_RECURSO)]] = Field(
        default=[], max_length=8
    )
    cierre: Annotated[str, Field(min_length=1), _abstracto(PALABRAS_CIERRE)]

    @model_validator(mode="after")
    def _orden_y_proporciones(self) -> "EsqueletoReferencia":
        if [p.orden for p in self.pasos] != list(range(1, len(self.pasos) + 1)):
            raise ValueError("los pasos van numerados 1, 2, 3… sin saltos y en orden")
        inicios = [p.inicio for p in self.pasos]
        if inicios != sorted(inicios):
            raise ValueError("«inicio» no puede retroceder: cada paso empieza después del anterior")
        return self
