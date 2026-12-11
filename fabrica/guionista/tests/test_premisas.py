"""Etapa premisas: propone hipótesis, escribe solo donde se le pide y no da puntajes."""

import dataclasses
from pathlib import Path

import pytest
from pydantic import ValidationError

from guionista.config import cargar_config
from guionista.etapas.premisas import proponer, render_premisas_md
from guionista.llm.estructurado import Gateway
from guionista.modelos import Premisa, Premisas

BASE = {
    "pregunta": "¿Por dónde se va la grasa?",
    "revelacion": "La respiras.",
    "demostracion_visual": "Una nube sale de tu boca.",
    "quien_o_que_cambia": "Tú.",
    "protagonista": "Una gotita de grasa con ojos.",
    "progresion": ["uno", "dos", "tres", "cuatro"],
    "titulos": ["a", "b", "c"],
    "miniatura": "Una persona soplando.",
    "riesgo": "Es un dato conocido.",
}


def test_una_premisa_sin_escena_decisiva_se_rechaza() -> None:
    with pytest.raises(ValidationError):
        Premisa.model_validate({**BASE, "demostracion_visual": ""})


def test_render_muestra_riesgo_y_escena() -> None:
    texto = render_premisas_md("grasa", Premisas(premisas=[Premisa(**BASE)]))
    assert "**Riesgo:** Es un dato conocido." in texto
    assert "**Se ve:** Una nube" in texto


def test_proponer_escribe_en_la_salida(tmp_path: Path, dir_fixtures: Path) -> None:
    base = cargar_config()
    backends = {**base.backends, "falso": {"dir": str(dir_fixtures / "respuestas")}}
    config = dataclasses.replace(base, backends=backends, dir_cache=tmp_path / "cache")
    gateway = Gateway(config, backend_forzado="falso")
    ruta, premisas = proponer(gateway, "La grasa", "narrativa", tmp_path / "s", "datos", 2)
    assert ruta.parent == tmp_path / "s"
    assert ruta.with_suffix(".json").exists()
    assert premisas.premisas
