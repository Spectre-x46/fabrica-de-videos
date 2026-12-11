"""Paso 6: planear (biblia, hitos, escaleta y reparación del plan)."""

import dataclasses
import hashlib
import json
import shutil
from pathlib import Path

import pytest

from guionista import RUTA_CONFIG
from guionista.config import Config, cargar_config
from guionista.etapas import siguiente_version
from guionista.etapas.planificacion import planear
from guionista.expediente import leer_expediente
from guionista.llm.estructurado import Gateway

ARCHIVOS_PLAN = [
    "biblia.json",
    "biblia.md",
    "escaleta.json",
    "escaleta.md",
    "informe-plan.md",
    "trazas.jsonl",
]


@pytest.fixture
def respuestas(tmp_path: Path, dir_fixtures: Path) -> Path:
    """Copia completa de las respuestas falsas: las pruebas sobrescriben solo lo suyo."""
    destino = tmp_path / "respuestas"
    shutil.copytree(dir_fixtures / "respuestas", destino)
    return destino


@pytest.fixture
def config(respuestas: Path, tmp_path: Path) -> Config:
    base = cargar_config()
    backends = {**base.backends, "falso": {"dir": str(respuestas)}}
    return dataclasses.replace(base, backends=backends, dir_cache=tmp_path / "cache")


@pytest.fixture
def config_toml(respuestas: Path, tmp_path: Path) -> Path:
    texto = RUTA_CONFIG.read_text(encoding="utf-8").replace(
        'dir = "fabrica/guionista/tests/fixtures/respuestas"',
        f"dir = {json.dumps(str(respuestas))}",
    )
    ruta = tmp_path / "guionista.toml"
    ruta.write_text(texto, encoding="utf-8")
    return ruta


def hashes(carpeta: Path) -> dict[str, str]:
    return {
        str(ruta.relative_to(carpeta)): hashlib.sha256(ruta.read_bytes()).hexdigest()
        for ruta in sorted(carpeta.rglob("*"))
        if ruta.is_file()
    }


def escaleta_con_c08(respuestas: Path) -> tuple[list, dict]:
    original = json.loads((respuestas / "escaleta.json").read_text(encoding="utf-8"))
    rota = json.loads(json.dumps(original[0]))
    rota["escenas"][0]["tension"] = 10
    return original, rota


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


def test_planear_limpio_por_funcion(config: Config, episodio_prueba: Path) -> None:
    antes = hashes(episodio_prueba)
    expediente = leer_expediente(episodio_prueba, episodio_prueba / "narrativa.md")
    gateway = Gateway(config, backend_forzado="falso")
    carpeta, violaciones = planear(gateway, expediente)
    assert carpeta == episodio_prueba / "historia" / "v1"
    assert not [v for v in violaciones if v.severidad == "error"]
    for nombre in ARCHIVOS_PLAN:
        assert (carpeta / nombre).is_file(), nombre
    despues = {k: v for k, v in hashes(episodio_prueba).items() if not k.startswith("historia/")}
    assert despues == antes

    peticiones = gateway.resolver("biblia")[0].peticiones
    por_etapa = {p.etapa: p for p in peticiones}
    for etapa in ("biblia", "escaleta"):
        peticion = por_etapa[etapa]
        assert "MARCADOR-NARRATIVA-PRUEBA" in peticion.sistema + peticion.mensaje, etapa

    trazas = [json.loads(linea) for linea in (carpeta / "trazas.jsonl").read_text().splitlines()]
    assert len(trazas) == len(peticiones)
    assert [t["etapa"] for t in trazas[:3]] == ["biblia", "hitos", "escaleta"]

    biblia = json.loads((carpeta / "biblia.json").read_text(encoding="utf-8"))
    assert [h["id"] for h in biblia["hitos"]] == ["H01", "H02", "H03"]
    escaleta_md = (carpeta / "escaleta.md").read_text(encoding="utf-8")
    assert "## S01 · La marraqueta de ayer" in escaleta_md
    assert "## Curva de tensión" in escaleta_md
    assert "S04 · 9" in escaleta_md


def test_planear_por_cli_dos_veces(correr_cli, episodio_prueba: Path, config_toml: Path) -> None:
    primera = correr_planear(correr_cli, episodio_prueba, config_toml)
    assert primera.returncode == 0, primera.stderr
    assert "plan: " in primera.stdout
    assert "errores: 0" in primera.stdout
    v1 = episodio_prueba / "historia" / "v1"
    huella = hashes(v1)
    segunda = correr_planear(correr_cli, episodio_prueba, config_toml)
    assert segunda.returncode == 0, segunda.stderr
    assert (episodio_prueba / "historia" / "v2" / "escaleta.json").is_file()
    assert hashes(v1) == huella
    assert siguiente_version(episodio_prueba) == "v3"


def test_reparacion_corrige_c08(
    correr_cli, episodio_prueba: Path, config_toml: Path, respuestas: Path
) -> None:
    original, rota = escaleta_con_c08(respuestas)
    (respuestas / "escaleta.json").write_text(json.dumps([rota]), encoding="utf-8")
    (respuestas / "reparar_escaleta.json").write_text(json.dumps(original), encoding="utf-8")
    resultado = correr_planear(correr_cli, episodio_prueba, config_toml)
    assert resultado.returncode == 0, resultado.stderr
    carpeta = episodio_prueba / "historia" / "v1"
    escaleta = json.loads((carpeta / "escaleta.json").read_text(encoding="utf-8"))
    assert escaleta["escenas"][0]["tension"] == 3
    assert "Rondas de reparación: 1" in (carpeta / "informe-plan.md").read_text(encoding="utf-8")


def test_reparacion_que_no_corrige_sale_3(
    correr_cli, episodio_prueba: Path, config_toml: Path, respuestas: Path
) -> None:
    _, rota = escaleta_con_c08(respuestas)
    (respuestas / "escaleta.json").write_text(json.dumps([rota]), encoding="utf-8")
    (respuestas / "reparar_escaleta.json").write_text(json.dumps([rota]), encoding="utf-8")
    resultado = correr_planear(correr_cli, episodio_prueba, config_toml)
    assert resultado.returncode == 3
    informe = (episodio_prueba / "historia" / "v1" / "informe-plan.md").read_text(encoding="utf-8")
    assert "C08" in informe
    assert "Rondas de reparación: 2" in informe


def test_siguiente_version_ignora_lo_que_no_es_version(tmp_path: Path) -> None:
    assert siguiente_version(tmp_path) == "v1"
    (tmp_path / "historia" / "v2").mkdir(parents=True)
    (tmp_path / "historia" / "borrador").mkdir()
    (tmp_path / "historia" / "v10.txt").write_text("x")
    assert siguiente_version(tmp_path) == "v3"
