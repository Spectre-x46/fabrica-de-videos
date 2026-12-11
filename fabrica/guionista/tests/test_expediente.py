"""Paso 2: lectura del expediente y validar-entrada."""

from pathlib import Path

import pytest

from guionista.expediente import ErrorExpediente, leer_expediente, parsear_afirmaciones

FORMATO_EP002 = """# Fuentes

## Afirmaciones

| ID | Redacción permitida | Tipo | Fuentes | Escenas | Estado |
|---|---|---|---|---|---|
| A01 | Un polerón solo no produce calor | ciencia | F01, F13 | S03 | verificado |
| **A02** | El calor va de lo caliente a lo frío | ciencia | F13 | S04 | verificado |

**Cita pública de F01:** texto que no es tabla.
"""


def test_formato_ep002_por_posicion() -> None:
    afirmaciones = parsear_afirmaciones(FORMATO_EP002)
    assert [afirmacion.id for afirmacion in afirmaciones] == ["A01", "A02"]
    assert afirmaciones[0].redaccion == "Un polerón solo no produce calor"
    assert afirmaciones[0].fuentes == ["F01", "F13"]
    assert afirmaciones[1].estado == "verificado"
    assert not any(afirmacion.es_ficcion for afirmacion in afirmaciones)


def test_ep001_real_ficcion_por_tipo(episodio_001: Path) -> None:
    expediente = leer_expediente(episodio_001)
    por_id = expediente.por_id()
    assert por_id["F01"].es_ficcion
    assert not por_id["C10"].es_ficcion
    assert "C11" in por_id
    assert expediente.ids()[:2] == ["F01", "C01"]


def test_episodio_prueba(episodio_prueba: Path) -> None:
    expediente = leer_expediente(episodio_prueba, episodio_prueba / "narrativa.md")
    assert expediente.ids() == ["A01", "A02", "A03"]
    assert expediente.meta["id"] == "900"


def test_falta_fuentes(episodio_prueba: Path) -> None:
    (episodio_prueba / "fuentes.md").unlink()
    with pytest.raises(ErrorExpediente, match="falta fuentes.md"):
        leer_expediente(episodio_prueba, episodio_prueba / "narrativa.md")


def test_tabla_vacia() -> None:
    with pytest.raises(ErrorExpediente, match="vacía"):
        parsear_afirmaciones("## Afirmaciones\n\n| ID | Redacción |\n|---|---|\n")


def test_sin_encabezado() -> None:
    with pytest.raises(ErrorExpediente, match="falta el encabezado"):
        parsear_afirmaciones("# Fuentes\n\nnada\n")


def test_cli_validar_entrada(correr_cli, dir_fixtures: Path) -> None:
    episodio = dir_fixtures / "episodio-prueba"
    resultado = correr_cli("validar-entrada", episodio, "--narrativa", episodio / "narrativa.md")
    assert resultado.returncode == 0, resultado.stderr
    assert "ids: A01 A02 A03" in resultado.stdout.splitlines()


def test_cli_error_sale_2(correr_cli, tmp_path: Path) -> None:
    resultado = correr_cli("validar-entrada", tmp_path / "no-existe")
    assert resultado.returncode == 2
    assert resultado.stderr.startswith("error: no existe el directorio")
