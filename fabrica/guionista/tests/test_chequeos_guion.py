"""Paso 10: chequeos de guion y `revisar --sin-jueces`."""

import json
import shutil
from datetime import date
from pathlib import Path

import pytest

from guionista.chequeos import errores
from guionista.chequeos.guion import (
    c01_citas,
    c02_escenas_y_anclas,
    c06_intenciones,
    c06_locucion,
    c07_digitos,
    c10_lectura,
    c11_duracion,
    chequear_guion,
    informe_revision,
    revisar_archivo,
)
from guionista.intenciones import leer_intenciones
from guionista.modelos import Bloque, EscenaEscrita, EscenaGuion, Guion
from guionista.render import render_guion, render_lectura, render_locucion

INTENCIONES = frozenset(
    {
        "apertura",
        "informa",
        "giro",
        "pregunta",
        "aparte",
        "reflexion",
        "sorpresa",
        "remate",
        "cierre",
    }
)


def guion_minimo(*escenas: EscenaGuion) -> Guion:
    return Guion(titulo="Prueba", escenas=list(escenas))


def escena(
    identificador: str = "S01",
    textos: tuple[str, ...] = ("Un pan duro.",),
    *,
    intenciones: list[str] | None = None,
    afirmaciones: list[str] | None = None,
    anclas: list[tuple[str, str]] | None = None,
) -> EscenaGuion:
    bloques = [
        Bloque(
            texto=t,
            intenciones=["informa"] if intenciones is None else intenciones,
            afirmaciones=afirmaciones or [],
        )
        for t in textos
    ]
    return EscenaGuion(id=identificador, titulo="T", bloques=bloques, anclas=anclas or [])


@pytest.fixture
def guion_falso(dir_fixtures: Path) -> Guion:
    datos = json.loads((dir_fixtures / "respuestas" / "escena.json").read_text(encoding="utf-8"))
    return guion_minimo(*(EscenaEscrita.model_validate(d).escena for d in datos))


def test_guion_de_las_respuestas_sin_errores(guion_falso: Guion) -> None:
    lectura = render_lectura(guion_falso, version="v")
    locucion = render_locucion(guion_falso, id_episodio="900", version="v")
    violaciones = chequear_guion(
        guion_falso, {"A01", "A02", "A03"}, leer_intenciones(), lectura=lectura, locucion=locucion
    )
    assert errores(violaciones) == []
    assert [v.codigo for v in violaciones] == ["C11"] * 4


def test_c01_id_inexistente() -> None:
    violaciones = c01_citas(guion_minimo(escena(afirmaciones=["A01", "A99"])), {"A01"})
    assert [(v.codigo, v.severidad, v.alcance, v.escena, v.bloque) for v in violaciones] == [
        ("C01", "error", "frase", "S01", 1)
    ]
    assert "A99" in violaciones[0].detalle


@pytest.mark.parametrize(
    "escenas",
    [
        [escena(anclas=[("pan", "x"), ("Pan", "y")])],
        [escena(anclas=[("horno", "x")])],
        [escena("S01"), escena("S01")],
    ],
    ids=["ancla-repetida", "ancla-ausente", "id-repetido"],
)
def test_c02(escenas: list[EscenaGuion]) -> None:
    violaciones = c02_escenas_y_anclas(guion_minimo(*escenas))
    assert [(v.codigo, v.severidad, v.alcance) for v in violaciones] == [("C02", "error", "escena")]


def test_c02_ancla_sin_distinguir_mayusculas() -> None:
    assert c02_escenas_y_anclas(guion_minimo(escena(anclas=[("PAN", "x")]))) == []


def test_c06_intenciones() -> None:
    sin = c06_intenciones(guion_minimo(escena(intenciones=[])), INTENCIONES)
    assert [(v.codigo, v.severidad) for v in sin] == [("C06", "error")]
    assert c06_intenciones(guion_minimo(escena(intenciones=[])), INTENCIONES, exigir=False) == []
    rara = c06_intenciones(guion_minimo(escena(intenciones=["susurro"])), INTENCIONES)
    assert "susurro" in rara[0].detalle
    locucion = "## S01 · T\n{informa>grito} Hola. (pausa 1)\n{giro} Chao.\n"
    violaciones = c06_locucion(locucion, INTENCIONES)
    assert [(v.codigo, v.escena) for v in violaciones] == [("C06", "S01")]


def test_c07_digitos() -> None:
    violaciones = c07_digitos(guion_minimo(escena(textos=("En 1962 y en 1993.", "Sin cifras."))))
    assert [(v.codigo, v.severidad, v.bloque) for v in violaciones] == [("C07", "error", 1)]
    assert "1962" in violaciones[0].detalle and "1993" in violaciones[0].detalle


@pytest.mark.parametrize("marca", ["[A01]", "{informa}", "(pausa 1)", "**negrita**"])
def test_c10_lectura(marca: str) -> None:
    texto = (
        "# T\n\n### S01 · T · 3 palabras\n\nTexto limpio.\n\n"
        f"### S02 · U · 2 palabras\n\nCon {marca}.\n"
    )
    violaciones = c10_lectura(texto)
    assert [(v.codigo, v.severidad, v.escena) for v in violaciones] == [("C10", "error", "S02")]


def test_c11_duracion() -> None:
    texto = " ".join(["palabra"] * 169)
    violaciones = c11_duracion(guion_minimo(escena(textos=(texto,)), escena("S02")))
    assert [(v.codigo, v.severidad) for v in violaciones] == [("C11", "aviso")] * 2
    assert violaciones[0].detalle == "169 palabras ≈ 60 s a 169 palabras/min (informativo)"


def test_informe_revision(guion_falso: Guion) -> None:
    informe = informe_revision("x/guion.md", guion_falso, c11_duracion(guion_falso))
    lineas = informe.splitlines()
    assert lineas[0] == "# Revisión de x/guion.md"
    assert lineas[2].startswith("Errores: 0 · Avisos: 4 · Duración estimada: ")
    assert "| C11 | aviso | S01 |" in informe


def test_revisar_archivo_lee_hermanos(
    tmp_path: Path, guion_falso: Guion, episodio_prueba: Path
) -> None:
    ruta = tmp_path / "guion.md"
    ruta.write_text(
        render_guion(
            guion_falso, id_episodio="900", version="v", fecha=date(2026, 10, 20), carpeta="h/"
        ),
        encoding="utf-8",
    )
    (tmp_path / "guion-lectura.md").write_text("### S01 · T\n\n{giro} sucio\n", encoding="utf-8")
    (tmp_path / "locucion").mkdir()
    (tmp_path / "locucion" / "guion-locucion.md").write_text(
        "## S02 · T\n{volar} x\n", encoding="utf-8"
    )
    shutil.copy(episodio_prueba / "fuentes.md", tmp_path / "fuentes.md")
    _, violaciones = revisar_archivo(ruta, tmp_path / "fuentes.md", leer_intenciones())
    assert sorted(v.codigo for v in errores(violaciones)) == ["C06", "C10"]


def test_revisar_archivo_acepta_ids_de_fuentes(
    tmp_path: Path, guion_falso: Guion, episodio_prueba: Path
) -> None:
    primero = guion_falso.escenas[0]
    bloque = primero.bloques[0].model_copy(
        update={"afirmaciones": [*primero.bloques[0].afirmaciones, "F01", "F99"]}
    )
    escena = primero.model_copy(update={"bloques": [bloque, *primero.bloques[1:]]})
    guion = guion_falso.model_copy(update={"escenas": [escena, *guion_falso.escenas[1:]]})
    ruta = tmp_path / "guion.md"
    ruta.write_text(
        render_guion(guion, id_episodio="900", version="v", fecha=date(2026, 10, 22), carpeta="h/"),
        encoding="utf-8",
    )
    shutil.copy(episodio_prueba / "fuentes.md", tmp_path / "fuentes.md")
    _, violaciones = revisar_archivo(ruta, tmp_path / "fuentes.md", leer_intenciones())
    citas = [v.detalle for v in violaciones if v.codigo == "C01"]
    assert citas == ["cita F99, que no está en fuentes.md"]


def test_revisar_cli_ep001(correr_cli, episodio_001: Path) -> None:
    resultado = correr_cli(
        "revisar",
        episodio_001 / "guion.md",
        "--fuentes",
        episodio_001 / "fuentes.md",
        "--sin-jueces",
    )
    assert resultado.returncode in (0, 3), resultado.stderr
    assert "S01" in resultado.stdout
    assert resultado.stdout.startswith("# Revisión de ")


def test_revisar_cli_con_digito(
    correr_cli, tmp_path: Path, guion_falso: Guion, episodio_prueba: Path
) -> None:
    bloques = [
        guion_falso.escenas[0].bloques[0].model_copy(update={"texto": "Son las 7 de la mañana."})
    ]
    con_digito = guion_falso.escenas[0].model_copy(update={"bloques": bloques, "anclas": []})
    guion = guion_falso.model_copy(update={"escenas": [con_digito, *guion_falso.escenas[1:]]})
    ruta = tmp_path / "guion.md"
    ruta.write_text(
        render_guion(guion, id_episodio="900", version="v", fecha=date(2026, 10, 20), carpeta="h/"),
        encoding="utf-8",
    )
    resultado = correr_cli(
        "revisar", ruta, "--fuentes", episodio_prueba / "fuentes.md", "--sin-jueces"
    )
    assert resultado.returncode == 3
    assert "C07" in resultado.stdout


def test_revisar_sin_fuentes_sale_2(correr_cli, tmp_path: Path, episodio_001: Path) -> None:
    resultado = correr_cli(
        "revisar", episodio_001 / "guion.md", "--fuentes", tmp_path / "no.md", "--sin-jueces"
    )
    assert resultado.returncode == 2
    assert resultado.stderr.startswith("error:")
