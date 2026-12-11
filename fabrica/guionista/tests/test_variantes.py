"""Paso 7: aperturas, variantes y juez de selección dentro de `planear`."""

import json
import shutil
from pathlib import Path

import pytest

from guionista import RUTA_CONFIG
from guionista.etapas.variantes import aplicar_seleccion
from guionista.modelos import Escaleta, Seleccion, VariantesEscena


@pytest.fixture
def respuestas(tmp_path: Path, dir_fixtures: Path) -> Path:
    """Copia completa de las respuestas falsas: las pruebas sobrescriben solo lo suyo."""
    destino = tmp_path / "respuestas"
    shutil.copytree(dir_fixtures / "respuestas", destino)
    return destino


@pytest.fixture
def config_toml(respuestas: Path, tmp_path: Path) -> Path:
    texto = RUTA_CONFIG.read_text(encoding="utf-8").replace(
        'dir = "fabrica/guionista/tests/fixtures/respuestas"',
        f"dir = {json.dumps(str(respuestas))}",
    )
    ruta = tmp_path / "guionista.toml"
    ruta.write_text(texto, encoding="utf-8")
    return ruta


def leer(ruta: Path) -> list:
    return json.loads(ruta.read_text(encoding="utf-8"))


def escribir(ruta: Path, datos: list) -> None:
    ruta.write_text(json.dumps(datos, ensure_ascii=False), encoding="utf-8")


def correr_planear(correr_cli, episodio: Path, config_toml: Path):
    return correr_cli(
        "planear",
        episodio,
        "--backend",
        "falso",
        "--narrativa",
        episodio / "narrativa.md",
        "--config",
        config_toml,
    )


def test_planear_escribe_aperturas(correr_cli, episodio_prueba: Path, config_toml: Path) -> None:
    resultado = correr_planear(correr_cli, episodio_prueba, config_toml)
    assert resultado.returncode == 0, resultado.stderr
    carpeta = episodio_prueba / "historia" / "v1"
    datos = json.loads((carpeta / "aperturas.json").read_text(encoding="utf-8"))
    assert list(datos) == ["aperturas", "seleccion"]
    assert {a["tipo"] for a in datos["aperturas"]} == {"escena", "contradiccion", "prueba"}
    texto = (carpeta / "aperturas.md").read_text(encoding="utf-8")
    assert "## Apertura: escena (elegida)" in texto
    assert "## Apertura: contradiccion\n" in texto
    assert datos["seleccion"]["justificacion_apertura"] in texto
    assert "| S01 | 0 |" in texto
    etapas = [
        json.loads(linea)["etapa"]
        for linea in (carpeta / "trazas.jsonl").read_text(encoding="utf-8").splitlines()
    ]
    assert etapas == [
        "biblia",
        "hitos",
        "escaleta",
        "aperturas",
        *["variantes"] * 4,
        "juez_seleccion",
    ]


def test_juez_elige_la_segunda_variante_de_s02(
    correr_cli, episodio_prueba: Path, config_toml: Path, respuestas: Path
) -> None:
    juez = leer(respuestas / "juez_seleccion.json")
    juez[0]["elecciones"] = [{"escena": "S02", "indice": 1, "justificacion": "más concreta"}]
    escribir(respuestas / "juez_seleccion.json", juez)
    resultado = correr_planear(correr_cli, episodio_prueba, config_toml)
    assert resultado.returncode == 0, resultado.stderr
    escaleta = leer(episodio_prueba / "historia" / "v1" / "escaleta.json")
    titulos = {e["id"]: e["titulo"] for e in escaleta["escenas"]}
    assert titulos == {
        "S01": "La marraqueta de ayer",
        "S02": "El orden que endurece",
        "S03": "El refrigerador traidor",
        "S04": "El rescate del horno",
    }


def test_giro_vacio_dos_veces_sale_4(
    correr_cli, episodio_prueba: Path, config_toml: Path, respuestas: Path
) -> None:
    variantes = leer(respuestas / "variantes.json")
    rota = json.loads(json.dumps(variantes[0]))
    rota["variantes"][1]["giro"] = ""
    escribir(respuestas / "variantes.json", [rota, rota])
    resultado = correr_planear(correr_cli, episodio_prueba, config_toml)
    assert resultado.returncode == 4
    assert resultado.stderr.startswith("error:")
    trazas = (episodio_prueba / "historia" / "v1" / "trazas.jsonl").read_text(encoding="utf-8")
    reparaciones = [json.loads(linea) for linea in trazas.splitlines()]
    assert [t["etapa"] for t in reparaciones if t["reparacion"]] == ["variantes"]


def test_plan_con_errores_omite_variantes(
    correr_cli, episodio_prueba: Path, config_toml: Path, respuestas: Path
) -> None:
    escaleta = leer(respuestas / "escaleta.json")
    escaleta[0]["escenas"][0]["tension"] = 10
    escribir(respuestas / "escaleta.json", escaleta)
    escribir(respuestas / "reparar_escaleta.json", escaleta)
    resultado = correr_planear(correr_cli, episodio_prueba, config_toml)
    assert resultado.returncode == 3
    carpeta = episodio_prueba / "historia" / "v1"
    assert not (carpeta / "aperturas.md").exists()
    assert not (carpeta / "aperturas.json").exists()
    assert "C08" in (carpeta / "informe-plan.md").read_text(encoding="utf-8")
    etapas = (carpeta / "trazas.jsonl").read_text(encoding="utf-8")
    assert '"variantes"' not in etapas


def test_aplicar_seleccion_ignora_ids_desconocidos(dir_fixtures: Path) -> None:
    respuestas = dir_fixtures / "respuestas"
    escaleta = Escaleta.model_validate(leer(respuestas / "escaleta.json")[0])
    variantes = [VariantesEscena.model_validate(v) for v in leer(respuestas / "variantes.json")]
    seleccion = Seleccion.model_validate(
        {
            "apertura": "prueba",
            "justificacion_apertura": "x",
            "elecciones": [
                {"escena": "S09", "indice": 1, "justificacion": "no existe"},
                {"escena": "S04", "indice": 1, "justificacion": "y"},
            ],
        }
    )
    resultado = aplicar_seleccion(escaleta, variantes, seleccion)
    assert [f.id for f in resultado.escenas] == ["S01", "S02", "S03", "S04"]
    assert resultado.escenas[3].titulo == "Segunda vida en el horno"
    assert resultado.escenas[0].titulo == "La marraqueta de ayer"
