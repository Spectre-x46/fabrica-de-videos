"""Paso 5: chequeos del plan C03, C04, C05, C08 y C09."""

import json
from pathlib import Path

import pytest

from guionista.chequeos import avisos, errores, tabla_markdown
from guionista.chequeos.plan import (
    c03_hilos,
    c04_humor,
    c05_cambio_valor,
    c08_tension,
    c09_hitos,
    chequear_plan,
)
from guionista.modelos import Biblia, Escaleta, FichaEscena, Hito, Violacion


def _primero(dir_fixtures: Path, etapa: str) -> dict:
    return json.loads((dir_fixtures / "respuestas" / f"{etapa}.json").read_text(encoding="utf-8"))[
        0
    ]


@pytest.fixture
def biblia(dir_fixtures: Path) -> Biblia:
    datos = _primero(dir_fixtures, "biblia")
    datos["hitos"] = _primero(dir_fixtures, "hitos")["hitos"]
    return Biblia.model_validate(datos)


@pytest.fixture
def escaleta(dir_fixtures: Path) -> Escaleta:
    return Escaleta.model_validate(_primero(dir_fixtures, "escaleta"))


def cambiar(escaleta: Escaleta, indice: int, **campos: object) -> Escaleta:
    escenas = list(escaleta.escenas)
    escenas[indice] = escenas[indice].model_copy(update=campos)
    return escaleta.model_copy(update={"escenas": escenas})


def codigos(violaciones: list[Violacion]) -> list[str]:
    return [v.codigo for v in errores(violaciones)]


def test_plan_de_las_fixtures_no_tiene_errores(biblia: Biblia, escaleta: Escaleta) -> None:
    violaciones = chequear_plan(biblia, escaleta)
    assert errores(violaciones) == []
    assert all(v.alcance == "plan" for v in violaciones)


def test_c03_hilo_sin_cerrar(escaleta: Escaleta) -> None:
    roto = cambiar(escaleta, 3, hilos_cierra=[])
    violaciones = c03_hilos(roto)
    assert codigos(violaciones) == ["C03"]
    assert violaciones[0].escena == "S01"


def test_c03_hilo_cerrado_sin_abrir(escaleta: Escaleta) -> None:
    roto = cambiar(escaleta, 0, hilos_abre=[])
    violaciones = c03_hilos(roto)
    assert codigos(violaciones) == ["C03"]
    assert violaciones[0].escena == "S04"


def test_c03_abrir_y_cerrar_en_la_misma_escena(escaleta: Escaleta) -> None:
    roto = cambiar(cambiar(escaleta, 0, hilos_abre=[]), 2, hilos_abre=["T01"], hilos_cierra=["T01"])
    roto = cambiar(roto, 3, hilos_cierra=[])
    assert "C03" in codigos(c03_hilos(roto))


def test_c04_remate_que_no_llega(escaleta: Escaleta) -> None:
    roto = cambiar(escaleta, 3, remates=[])
    assert codigos(c04_humor(roto)) == ["C04"]


def test_c04_remate_anterior_no_cuenta(escaleta: Escaleta) -> None:
    roto = cambiar(
        cambiar(escaleta, 0, preparaciones=[], remates=["J01"]),
        3,
        preparaciones=["J01"],
        remates=[],
    )
    assert codigos(c04_humor(roto)) == ["C04"]
    misma = cambiar(cambiar(escaleta, 3, remates=[]), 0, remates=["J01"])
    assert codigos(c04_humor(misma)) == []


def test_c05_cambio_de_carga(escaleta: Escaleta) -> None:
    una = cambiar(escaleta, 1, carga_final="-")
    violaciones = c05_cambio_valor(una)
    assert codigos(violaciones) == []  # 3 de 4 cambian: 75 % ≥ 70 %
    assert [v.escena for v in avisos(violaciones)] == ["S02"]

    dos = cambiar(una, 2, carga_final="+")
    violaciones = c05_cambio_valor(dos)
    assert codigos(violaciones) == ["C05"]
    assert errores(violaciones)[0].escena is None
    assert [v.escena for v in avisos(violaciones)] == ["S02", "S03"]


def test_c08_maxima_al_principio(escaleta: Escaleta) -> None:
    roto = cambiar(escaleta, 0, tension=10)
    assert codigos(c08_tension(roto)) == ["C08"]


def test_c08_maxima_repetida_al_principio_y_al_final(escaleta: Escaleta) -> None:
    ok = cambiar(escaleta, 0, tension=9)
    assert codigos(c08_tension(ok)) == []


def test_c08_tres_seguidas_iguales(escaleta: Escaleta) -> None:
    roto = cambiar(cambiar(escaleta, 0, tension=5), 2, tension=5)
    violaciones = c08_tension(roto)
    assert codigos(violaciones) == ["C08"]
    assert violaciones[0].escena == "S03"


def test_c09_hito_sin_escena(biblia: Biblia, escaleta: Escaleta) -> None:
    hitos = [*biblia.hitos, Hito(id="H04", descripcion="un hito huérfano")]
    violaciones = c09_hitos(biblia.model_copy(update={"hitos": hitos}), escaleta)
    assert codigos(violaciones) == ["C09"]
    assert "H04" in violaciones[0].detalle


def test_c09_afirmacion_fuera_de_sus_escenas(biblia: Biblia, escaleta: Escaleta) -> None:
    roto = cambiar(cambiar(escaleta, 2, afirmaciones=[]), 3, afirmaciones=["A03", "A01"])
    violaciones = c09_hitos(biblia, roto)
    assert codigos(violaciones) == ["C09"]
    assert "A02" in violaciones[0].detalle


def test_tabla_markdown() -> None:
    assert tabla_markdown([]) == "Sin violaciones."
    tabla = tabla_markdown(
        [
            Violacion(codigo="C05", severidad="aviso", escena="S02", detalle="a", alcance="plan"),
            Violacion(codigo="C08", severidad="error", escena=None, detalle="b|c", alcance="plan"),
        ]
    )
    lineas = tabla.splitlines()
    assert lineas[0] == "| Código | Severidad | Escena | Bloque | Alcance | Detalle |"
    assert lineas[2] == "| C08 | error | — | — | plan | b\\|c |"
    assert lineas[3].startswith("| C05 | aviso | S02 |")


def test_ficha_exige_giro() -> None:
    with pytest.raises(ValueError):
        FichaEscena.model_validate({"id": "S01", "giro": ""})
