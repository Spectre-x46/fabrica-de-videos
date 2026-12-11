"""Paso 14: evaluar contra la línea base. Casos y base propios, en tmp_path."""

import dataclasses
import json
from pathlib import Path

import pytest

from guionista import RUTA_CONFIG
from guionista.config import Config, ErrorConfiguracion, cargar_config
from guionista.evaluacion import cargar_casos, comparar, evaluar
from guionista.llm.estructurado import Gateway

CASO_001 = """
[[casos]]
nombre = "001"
guion = "fabrica/episodios/001-arqueologos-del-futuro/guion.md"
fuentes = "fabrica/episodios/001-arqueologos-del-futuro/fuentes.md"
"""
CASO_FANTASMA = """
[[casos]]
nombre = "fantasma"
guion = "fabrica/episodios/no-existe/guion.md"
fuentes = "fabrica/episodios/no-existe/fuentes.md"
"""


@pytest.fixture
def config(tmp_path: Path) -> Config:
    return dataclasses.replace(
        cargar_config(),
        ruta_casos=tmp_path / "casos.toml",
        ruta_linea_base=tmp_path / "linea-base.json",
        dir_cache=tmp_path / "cache",
    )


def correr(config: Config, *, actualizar: bool = False) -> int:
    return evaluar(config, Gateway(config, backend_forzado="falso"), "falso", actualizar=actualizar)


def test_sin_base_es_error_de_configuracion(config: Config) -> None:
    config.ruta_casos.write_text(CASO_001, encoding="utf-8")
    with pytest.raises(ErrorConfiguracion, match="no hay línea base para el backend falso"):
        correr(config)


def test_sin_base_por_cli_sale_2(correr_cli, tmp_path: Path) -> None:
    (tmp_path / "casos.toml").write_text(CASO_001, encoding="utf-8")
    texto = RUTA_CONFIG.read_text(encoding="utf-8")
    texto = texto.replace(
        'linea_base = "fabrica/guionista/evals/linea-base.json"',
        f"linea_base = {json.dumps(str(tmp_path / 'base.json'))}",
    )
    ruta = tmp_path / "guionista.toml"
    ruta.write_text(texto, encoding="utf-8")
    resultado = correr_cli(
        "evaluar", "--backend", "falso", "--casos", tmp_path / "casos.toml", "--config", ruta
    )
    assert resultado.returncode == 2
    assert resultado.stderr.startswith("error:")


def test_base_generada_y_repetida(config: Config, capsys: pytest.CaptureFixture[str]) -> None:
    config.ruta_casos.write_text(CASO_001, encoding="utf-8")
    assert correr(config, actualizar=True) == 0
    texto = config.ruta_linea_base.read_text(encoding="utf-8")
    base = json.loads(texto)
    assert texto == json.dumps(base, ensure_ascii=False, indent=1, sort_keys=True) + "\n"
    assert set(base["falso"]["001"]) == {"errores", "puntajes"}
    capsys.readouterr()
    assert correr(config) == 0
    assert capsys.readouterr().out.splitlines()[-1] == "evaluación: sin regresiones"


def test_mas_errores_que_la_base_es_regresion(
    config: Config, capsys: pytest.CaptureFixture[str]
) -> None:
    config.ruta_casos.write_text(CASO_001, encoding="utf-8")
    assert correr(config, actualizar=True) == 0
    base = json.loads(config.ruta_linea_base.read_text(encoding="utf-8"))
    codigo = next(iter(base["falso"]["001"]["errores"]))
    base["falso"]["001"]["errores"][codigo] = 0
    config.ruta_linea_base.write_text(json.dumps(base), encoding="utf-8")
    capsys.readouterr()
    assert correr(config) == 1
    salida = capsys.readouterr().out
    assert f"regresión 001: {codigo}" in salida
    assert "evaluación: 1 regresiones" in salida


def test_caso_inexistente_se_omite(config: Config, capsys: pytest.CaptureFixture[str]) -> None:
    config.ruta_casos.write_text(CASO_001 + CASO_FANTASMA, encoding="utf-8")
    assert correr(config, actualizar=True) == 0
    assert correr(config) == 0
    salida = capsys.readouterr().out
    assert any(linea.startswith("omitido fantasma: ") for linea in salida.splitlines())
    assert "fantasma" not in json.loads(config.ruta_linea_base.read_text(encoding="utf-8"))["falso"]


def test_actualizar_reemplaza_solo_los_casos_medidos(config: Config) -> None:
    config.ruta_linea_base.write_text(
        json.dumps({"falso": {"otro": {"errores": {}, "puntajes": {}}}, "claude-code": {}}),
        encoding="utf-8",
    )
    config.ruta_casos.write_text(CASO_001, encoding="utf-8")
    assert correr(config, actualizar=True) == 0
    base = json.loads(config.ruta_linea_base.read_text(encoding="utf-8"))
    assert set(base["falso"]) == {"otro", "001"}
    assert base["claude-code"] == {}


def test_comparar_puntajes() -> None:
    base = {"errores": {"C07": 2}, "puntajes": {"gancho": 4, "humor": 3, "giros": 5}}
    actual = {"errores": {"C07": 1, "C12": 1}, "puntajes": {"gancho": 3.8, "humor": 2}}
    regresiones = comparar(base, actual, 0.3)
    assert regresiones == [
        "C12: 0 → 1 errores",
        "giros: el puntaje desapareció (base 5)",
        "humor: 3 → 2",
    ]


def test_cargar_casos_resuelve_contra_la_raiz(tmp_path: Path) -> None:
    ruta = tmp_path / "casos.toml"
    ruta.write_text(CASO_001, encoding="utf-8")
    (caso,) = cargar_casos(ruta, tmp_path)
    assert caso.guion == tmp_path / "fabrica/episodios/001-arqueologos-del-futuro/guion.md"
