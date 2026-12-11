"""Paso 9: render y parser de los formatos del repo."""

import json
from datetime import date
from pathlib import Path

import pytest

from guionista import RAIZ_REPO
from guionista.modelos import Biblia, EscenaEscrita, Guion
from guionista.parser import parsear_guion, parsear_locucion
from guionista.render import contar_palabras, render_guion, render_lectura, render_locucion

EPISODIO_002 = RAIZ_REPO / "fabrica" / "episodios" / "002-poleron-que-no-calienta"


@pytest.fixture
def guion(dir_fixtures: Path) -> Guion:
    respuestas = dir_fixtures / "respuestas"
    biblia = Biblia.model_validate(json.loads((respuestas / "biblia.json").read_text())[0])
    escritas = [
        EscenaEscrita.model_validate(e)
        for e in json.loads((respuestas / "escena.json").read_text())
    ]
    return Guion(
        titulo="¿Por qué el pan de ayer está duro?",
        pregunta=biblia.pregunta,
        promesa=biblia.promesa,
        antes=biblia.antes,
        despues=biblia.despues,
        transferencia=biblia.transferencia,
        forma=biblia.forma,
        escenas=[e.escena for e in escritas],
    )


def dibujar(guion: Guion) -> str:
    return render_guion(
        guion,
        id_episodio="900",
        version="guionista-v1",
        fecha=date(2026, 10, 20),
        carpeta="historia/v1/",
    )


def test_render_guion_forma_exacta(guion: Guion) -> None:
    texto = dibujar(guion)
    assert texto.endswith("---\n")
    lineas = texto.splitlines()
    assert lineas[0] == "# Episodio 900 — ¿Por qué el pan de ayer está duro?"
    assert lineas[2] == (
        "**Guion guionista-v1 · 20-10-2026 · estado: `guion_en_revision`** "
        "(generado por el guionista 0.1.0 desde `historia/v1/`)"
    )
    assert "  - **Antes:** «el pan se pone duro porque se seca»" in lineas
    assert "- **Forma:** Error intuitivo" in lineas
    inicio = lineas.index("## S01 · La marraqueta de ayer")
    escena = lineas[inicio : lineas.index("## S02 · Lo que pasa adentro")]
    assert escena[:7] == [
        "## S01 · La marraqueta de ayer",
        "",
        "**Narración**",
        "> Ayer era la reina de la mesa. Hoy, la marraqueta golpea el plato como una piedra.",
        ">",
        "> Lo raro es que por dentro sigue húmeda. Entonces, ¿se secó o no se secó?",
        ">",
    ]
    vinetas = [linea.split(":**")[0] for linea in escena if linea.startswith("- **")]
    assert vinetas == [
        "- **Afirmaciones",
        "- **Intención",
        "- **Acción visible",
        "- **Recursos",
        "- **Sonido",
        "- **Anclas",
        "- **Enlace",
    ]
    assert "- **Afirmaciones:** —" in escena
    assert "  1. Una marraqueta cae sobre un plato con un golpe seco." in escena
    assert (
        "- **Anclas:** `piedra` → golpe seco sobre el plato · "
        "`húmeda` → la miga se abre en primer plano" in escena
    )
    assert escena[-3:] == ["", "---", ""]


def test_render_lectura(guion: Guion) -> None:
    texto = render_lectura(guion, version="guionista-v1")
    palabras = contar_palabras(guion.escenas[0].narracion())
    assert palabras == 40
    lineas = texto.splitlines()
    assert lineas[0] == "# ¿Por qué el pan de ayer está duro?"
    assert lineas[2].startswith("*Lectura corrida del guion guionista-v1:")
    inicio = lineas.index(f"### S01 · La marraqueta de ayer · {palabras} palabras")
    assert lineas[inicio + 2] == guion.escenas[0].bloques[0].texto
    assert "**" not in texto and "{" not in texto and "[A" not in texto


def test_render_locucion(guion: Guion) -> None:
    texto = render_locucion(guion, id_episodio="900", version="guionista-v1")
    lineas = texto.splitlines()
    assert lineas[0] == "# Guion de locución guionista-v1: episodio 900"
    assert "{" not in lineas[2]
    inicio = lineas.index("## S01 · La marraqueta de ayer")
    assert lineas[inicio + 1] == (
        "{apertura} Ayer era la reina de la mesa. Hoy, la marraqueta golpea el plato como una "
        "piedra. (pausa 0.6)"
    )
    assert lineas[inicio + 2].endswith("(pausa 1)")
    assert lineas[inicio + 3] == "{aparte} Ella, por supuesto, culpa al aire de la cocina."
    assert "{informa>giro} " in texto
    assert lineas[inicio + 4] == ""
    lectura = parsear_locucion(texto)
    assert lectura[0] == ("S01", ["apertura"], guion.escenas[0].bloques[0].texto)
    assert lectura[4][1] == ["informa", "giro"]


def test_bloque_sin_intenciones_va_como_informa(guion: Guion) -> None:
    escena = guion.escenas[0]
    bloques = [escena.bloques[0].model_copy(update={"intenciones": []})]
    guion = guion.model_copy(update={"escenas": [escena.model_copy(update={"bloques": bloques})]})
    texto = render_locucion(guion, id_episodio="900", version="v")
    assert "{informa} Ayer era la reina" in texto


def test_ida_y_vuelta(guion: Guion) -> None:
    leido = parsear_guion(dibujar(guion))
    assert leido.titulo == guion.titulo
    assert (leido.pregunta, leido.antes, leido.despues, leido.forma) == (
        guion.pregunta,
        guion.antes,
        guion.despues,
        guion.forma,
    )
    for original, vuelta in zip(guion.escenas, leido.escenas, strict=True):
        assert vuelta.id == original.id
        assert vuelta.titulo == original.titulo
        assert [b.texto for b in vuelta.bloques] == [b.texto for b in original.bloques]
        assert vuelta.anclas == [tuple(a) for a in original.anclas]
        assert vuelta.ids_afirmaciones() == original.ids_afirmaciones()
        assert vuelta.accion_visible == original.accion_visible
        assert vuelta.recursos == original.recursos
        assert vuelta.sonido == original.sonido
        assert vuelta.intencion == original.intencion
        assert vuelta.enlace == original.enlace


def test_guion_real_del_001(episodio_001: Path) -> None:
    guion = parsear_guion((episodio_001 / "guion.md").read_text(encoding="utf-8"))
    assert guion.titulo == "¿Qué creerán de nosotros en el año 5000?"
    assert [e.id for e in guion.escenas] == [f"S0{i}" for i in range(1, 9)]
    s01 = guion.escenas[0]
    assert s01.titulo == "La placa"
    assert {"F01", "C11"} <= set(s01.ids_afirmaciones())
    assert len(s01.bloques) == 5
    assert ("vitrina", "foco") in s01.anclas
    assert len(s01.accion_visible) >= 5
    ultima = guion.escenas[-1]
    assert "dodecaedro" not in ultima.narracion()
    assert "invitación" not in " ".join(b.texto for b in ultima.bloques).lower()


def test_locucion_real_del_001(episodio_001: Path) -> None:
    lineas = parsear_locucion(
        (episodio_001 / "locucion" / "guion-locucion.md").read_text(encoding="utf-8")
    )
    assert lineas[0] == (
        "S01",
        ["apertura"],
        "Año cinco mil. Un museo. En esta vitrina hay algo tuyo.",
    )
    assert all(escena is not None for escena, _, _ in lineas)


def test_guion_del_002_si_existe() -> None:
    ruta = EPISODIO_002 / "guion.md"
    if ruta.is_file():
        guion = parsear_guion(ruta.read_text(encoding="utf-8"))
        assert guion.escenas
        assert all(e.id.startswith("S") for e in guion.escenas)
