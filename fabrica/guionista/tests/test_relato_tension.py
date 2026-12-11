"""Chequeos de tensión del largo (C30-C36) sobre el plan del relato v4."""

import json
from pathlib import Path

import pytest

from guionista.chequeos.relato import (
    c30_preguntas,
    c31_enlaces,
    c32_escalera,
    c33_respuesta,
    c34_tras_respuesta,
    c35_repeticion,
    c36_contexto,
    chequear_relato,
)
from guionista.modelos import Relato

IDS = {"A01", "A02", "A03"}


@pytest.fixture
def relato(dir_fixtures: Path) -> Relato:
    datos = json.loads((dir_fixtures / "respuestas" / "relato.json").read_text(encoding="utf-8"))
    return Relato.model_validate(datos[0])


def con_plan(relato: Relato, **cambios) -> Relato:
    return relato.model_copy(update={"plan": relato.plan.model_copy(update=cambios)})


def con_texto(relato: Relato, escena: int, bloque: int, texto: str) -> Relato:
    datos = relato.model_dump()
    datos["guion"]["escenas"][escena]["bloques"][bloque]["texto"] = texto
    return Relato.model_validate(datos)


def codigos(violaciones) -> list[tuple[str, str]]:
    return [(v.codigo, v.severidad) for v in violaciones]


def test_el_fixture_pasa_limpio(relato: Relato) -> None:
    assert chequear_relato(relato, IDS) == []


def test_c30_escena_sin_pregunta_pendiente(relato: Relato) -> None:
    sin_p2 = [p for p in relato.plan.preguntas if p.id != "P2"]
    assert codigos(c30_preguntas(con_plan(relato, preguntas=sin_p2))) == [("C30", "aviso")]


def test_c30_pregunta_que_se_cierra_antes_de_abrirse(relato: Relato) -> None:
    mala = relato.plan.preguntas[0].model_copy(update={"abre": "S03", "cierra": "S02"})
    resultado = c30_preguntas(con_plan(relato, preguntas=[mala, *relato.plan.preguntas[1:]]))
    assert ("C30", "error") in codigos(resultado)


def test_c31_y_ademas_es_error(relato: Relato) -> None:
    enlaces = [
        e.model_copy(update={"tipo": "y_ademas"}) if e.hacia == "S03" else e
        for e in relato.plan.enlaces
    ]
    assert codigos(c31_enlaces(con_plan(relato, enlaces=enlaces), IDS)) == [("C31", "error")]


def test_c31_falta_enlace_o_hecho(relato: Relato) -> None:
    solo_dos = relato.plan.enlaces[:2]
    assert codigos(c31_enlaces(con_plan(relato, enlaces=solo_dos), IDS)) == [("C31", "aviso")]
    sin_hecho = [e.model_copy(update={"hecho": None}) for e in relato.plan.enlaces]
    assert len(c31_enlaces(con_plan(relato, enlaces=sin_hecho), IDS)) == 3


def test_c32_dos_intentos_en_la_misma_escena_es_lista(relato: Relato) -> None:
    escalera = [
        p.model_copy(update={"escena": "S02", "hecho": "A01"}) for p in relato.plan.escalera
    ]
    assert ("C32", "error") in codigos(c32_escalera(con_plan(relato, escalera=escalera), IDS))


def test_c32_intento_despues_de_la_respuesta(relato: Relato) -> None:
    resultado = c32_escalera(con_plan(relato, escena_respuesta="S03"), IDS)
    assert ("C32", "error") in codigos(resultado)


def test_c32_hecho_inexistente(relato: Relato) -> None:
    escalera = [
        relato.plan.escalera[0].model_copy(update={"hecho": "A99"}),
        relato.plan.escalera[1],
    ]
    assert ("C32", "error") in codigos(c32_escalera(con_plan(relato, escalera=escalera), IDS))


def test_c33_respuesta_filtrada_antes(relato: Relato) -> None:
    filtrado = con_texto(relato, 0, 2, "Ella culpa al aire, pero es su propio almidón.")
    assert ("C33", "error") in codigos(c33_respuesta(filtrado))


def test_c33_la_escena_no_dice_la_respuesta(relato: Relato) -> None:
    assert ("C33", "error") in codigos(c33_respuesta(con_plan(relato, escena_respuesta="S03")))


def test_c34_dato_nuevo_en_el_cierre(relato: Relato) -> None:
    datos = relato.model_dump()
    datos["plan"]["escena_respuesta"] = "S02"
    datos["guion"]["escenas"][3]["bloques"][2]["afirmaciones"] = ["A09"]
    resultado = c34_tras_respuesta(Relato.model_validate(datos))
    assert codigos(resultado) == [("C34", "aviso")]
    assert "segundo final" in resultado[0].detalle


def test_c34_la_ultima_escena_puede_responder_su_pregunta(relato: Relato) -> None:
    datos = relato.model_dump()
    datos["plan"]["escena_respuesta"] = "S02"
    assert c34_tras_respuesta(Relato.model_validate(datos)) == []


def test_c34_dato_nuevo_sin_cerrar_pregunta(relato: Relato) -> None:
    datos = relato.model_dump()
    datos["plan"]["escena_respuesta"] = "S02"
    datos["plan"]["preguntas"] = [p for p in datos["plan"]["preguntas"] if p["cierra"] != "S03"]
    resultado = c34_tras_respuesta(Relato.model_validate(datos))
    assert codigos(resultado) == [("C34", "aviso")]
    assert "vuelve clase" in resultado[0].detalle


def test_c35_repeticion_entre_escenas(relato: Relato) -> None:
    repetido = con_texto(relato, 2, 1, "Dentro del pan hay almidón, y en el frío se ordena.")
    assert codigos(c35_repeticion(repetido)) == [("C35", "aviso")]


def test_c35_el_final_puede_retomar_el_inicio(relato: Relato) -> None:
    bucle = con_texto(relato, 3, 2, "Hoy, la marraqueta golpea el plato como una piedra.")
    assert c35_repeticion(bucle) == []


@pytest.mark.parametrize(
    ("texto", "espera"),
    [
        ("Hace unos mil setecientos años, alguien escribió un papiro.", 1),
        ("En dos mil veinticinco lo lograron.", 1),
        ("Tienes en la mano un trozo de plomo.", 0),
    ],
)
def test_c36_contexto_en_la_apertura(relato: Relato, texto: str, espera: int) -> None:
    assert len(c36_contexto(con_texto(relato, 0, 1, texto))) == espera
