"""Chequeos de oralidad: órdenes, anuncios, aclaraciones, nombres y cifras."""

import pytest

from guionista.chequeos.oralidad import chequear_oralidad
from guionista.modelos import Guion


def guion_con(texto: str) -> Guion:
    return Guion.model_validate(
        {
            "titulo": "t",
            "pregunta": "p",
            "promesa": "p",
            "antes": "a",
            "despues": "d",
            "transferencia": "t",
            "forma": "Error intuitivo",
            "escenas": [
                {
                    "id": "S01",
                    "titulo": "t",
                    "bloques": [{"intenciones": ["informa"], "texto": texto, "afirmaciones": []}],
                    "intencion": "i",
                    "accion_visible": [],
                    "recursos": [],
                    "sonido": [],
                    "anclas": [],
                    "enlace": "",
                }
            ],
        }
    )


@pytest.mark.parametrize(
    ("texto", "codigo", "severidad"),
    [
        ("¿Se quemaron? Guarda esa respuesta.", "C13", "error"),
        ("Cinco años después. Apuesta: ¿cuánto falta?", "C13", "error"),
        ("Dejemos anotada esa frase.", "C14", "error"),
        ("Volvamos al sauce.", "C14", "error"),
        ("Lo que ves es un dibujo nuestro.", "C15", "error"),
        ("Y entonces habló el doctor Meerman con ellos.", "C16", "aviso"),
        ("Tiene dos gatos, cuatro perros, seis loros, ocho peces y diez sapos.", "C17", "aviso"),
    ],
)
def test_detecta(texto: str, codigo: str, severidad: str) -> None:
    violaciones = chequear_oralidad(guion_con(texto))
    assert any(v.codigo == codigo and v.severidad == severidad for v in violaciones)


@pytest.mark.parametrize(
    "texto",
    [
        "¿Tú qué le habrías dicho? ¿Que se quemaron? ¿Que los sudó?",
        "Esa apuesta ya se jugó, y con cuidado.",
        "Un físico australiano se pasó cuatro meses haciendo cálculos.",
        "En Chile, cerca de Navidad, le entró una duda.",
    ],
)
def test_no_molesta_a_un_relato_normal(texto: str) -> None:
    assert chequear_oralidad(guion_con(texto)) == []


def test_c18_avisa_mucha_voz_por_evento_visual() -> None:
    guion = guion_con("palabra " * 200).model_copy(deep=True)
    guion.escenas[0].anclas = [("palabra", "algo cambia")]
    assert any(v.codigo == "C18" for v in chequear_oralidad(guion))
