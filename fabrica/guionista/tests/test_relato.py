"""Etapa relato: escribe de una vez, sin plan previo, y respeta el tope de duración."""

import json
import shutil
from pathlib import Path

import pytest

from guionista import RUTA_CONFIG
from guionista.chequeos.oralidad import c13_ordenes, c19_apertura, c20_tope
from guionista.modelos import Guion


@pytest.fixture
def respuestas(tmp_path: Path, dir_fixtures: Path) -> Path:
    destino = tmp_path / "respuestas"
    shutil.copytree(dir_fixtures / "respuestas", destino)
    return destino


@pytest.fixture
def config_toml(respuestas: Path, tmp_path: Path) -> Path:
    texto = (
        RUTA_CONFIG.read_text(encoding="utf-8")
        .replace(
            'dir = "fabrica/guionista/tests/fixtures/respuestas"',
            f"dir = {json.dumps(str(respuestas))}",
        )
        .replace('dir = ".cache-guionista"', f"dir = {json.dumps(str(tmp_path / 'cache'))}")
    )
    ruta = tmp_path / "guionista.toml"
    ruta.write_text(texto, encoding="utf-8")
    return ruta


def correr(correr_cli, episodio: Path, config_toml: Path):
    return correr_cli(
        "relato",
        episodio,
        "--backend",
        "falso",
        "--narrativa",
        episodio / "narrativa.md",
        "--config",
        config_toml,
    )


def guion_de(texto: str) -> Guion:
    return Guion.model_validate(
        {
            "titulo": "t",
            "escenas": [
                {
                    "id": "S01",
                    "titulo": "t",
                    "bloques": [{"intenciones": ["informa"], "texto": texto}],
                }
            ],
        }
    )


def test_escribe_sin_plan_y_sin_rubrica(
    correr_cli, episodio_prueba: Path, config_toml: Path
) -> None:
    resultado = correr(correr_cli, episodio_prueba, config_toml)
    assert resultado.returncode == 0, resultado.stderr
    assert "errores: 0" in resultado.stdout
    carpeta = episodio_prueba / "historia" / "v1"
    for nombre in ("guion.md", "guion-lectura.md", "guion-locucion.md", "guion.json", "informe.md"):
        assert (carpeta / nombre).is_file(), nombre
    assert not (carpeta / "biblia.json").exists()
    assert "Sin rúbrica" in (carpeta / "informe.md").read_text(encoding="utf-8")
    etapas = [
        json.loads(t)["etapa"]
        for t in (carpeta / "trazas.jsonl").read_text(encoding="utf-8").splitlines()
    ]
    assert etapas == ["relato", "juez_hechos"]


def test_pasarse_del_tope_pide_corregir_y_sale_3(
    correr_cli, episodio_prueba: Path, config_toml: Path, respuestas: Path
) -> None:
    ruta_meta = episodio_prueba / "episodio.json"
    meta = json.loads(ruta_meta.read_text(encoding="utf-8"))
    meta["duracion_objetivo_segundos"] = 5
    ruta_meta.write_text(json.dumps(meta, ensure_ascii=False, indent=1), encoding="utf-8")
    shutil.copy(respuestas / "relato.json", respuestas / "reparar_relato.json")

    resultado = correr(correr_cli, episodio_prueba, config_toml)
    assert resultado.returncode == 3
    informe = (episodio_prueba / "historia" / "v1" / "informe.md").read_text(encoding="utf-8")
    assert "| C20 | error |" in informe
    assert "Rondas de reparación: 2" in informe


def test_c20_respeta_el_margen() -> None:
    assert c20_tope(guion_de("una dos tres cuatro cinco seis siete ocho nueve diez"), 10) == []
    assert c20_tope(guion_de("una dos tres"), 2)[0].severidad == "error"


@pytest.mark.parametrize(
    ("texto", "espera"),
    [
        ("Te subes a la pesa. ¿Adónde se fue?", 0),
        ("Este hombre era físico. ¿Adónde se fue?", 1),
        ("Te subes a la pesa y marca menos.", 1),
    ],
)
def test_c19_apertura(texto: str, espera: int) -> None:
    resultado = c19_apertura(guion_de(texto))
    assert len(resultado) == espera
    assert all(v.severidad == "aviso" for v in resultado)


def test_c13_ve_una_orden_a_mitad_de_oracion() -> None:
    assert c13_ordenes(guion_de("Mete un termómetro y, antes de mirar, apuesta cuánto marca."))
    assert not c13_ordenes(guion_de("Esa apuesta ya se jugó, y con cuidado."))
