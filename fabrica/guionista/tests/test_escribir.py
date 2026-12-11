"""Paso 12: reparación localizada y `escribir`."""

import hashlib
import json
import shutil
from pathlib import Path

import pytest

from guionista import RUTA_CONFIG
from guionista.etapas.escritura import _costo

ARCHIVOS = ["guion.md", "guion-lectura.md", "guion-locucion.md", "guion.json", "informe.md"]


@pytest.fixture
def respuestas(tmp_path: Path, dir_fixtures: Path) -> Path:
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


def escribir_json(ruta: Path, datos: object) -> None:
    ruta.write_text(json.dumps(datos, ensure_ascii=False), encoding="utf-8")


def hashes(carpeta: Path) -> dict[str, str]:
    return {
        str(r.relative_to(carpeta)): hashlib.sha256(r.read_bytes()).hexdigest()
        for r in sorted(carpeta.rglob("*"))
        if r.is_file() and r.relative_to(carpeta).parts[0] != "historia"
    }


def correr(correr_cli, subcomando: str, episodio: Path, config_toml: Path, *extra: object):
    return correr_cli(
        subcomando,
        episodio,
        *extra,
        "--backend",
        "falso",
        "--narrativa",
        episodio / "narrativa.md",
        "--config",
        config_toml,
    )


def planear_y_escribir(correr_cli, episodio: Path, config_toml: Path):
    plan = correr(correr_cli, "planear", episodio, config_toml)
    assert plan.returncode == 0, plan.stderr
    return correr(correr_cli, "escribir", episodio, config_toml, "--version", "v1")


def guion_json(episodio: Path) -> dict:
    return json.loads((episodio / "historia" / "v1" / "guion.json").read_text(encoding="utf-8"))


def test_flujo_limpio(correr_cli, episodio_prueba: Path, config_toml: Path) -> None:
    antes = hashes(episodio_prueba)
    resultado = planear_y_escribir(correr_cli, episodio_prueba, config_toml)
    assert resultado.returncode == 0, resultado.stderr
    assert "errores: 0" in resultado.stdout and "puntajes: 10" in resultado.stdout
    carpeta = episodio_prueba / "historia" / "v1"
    for nombre in ARCHIVOS:
        assert (carpeta / nombre).is_file(), nombre
    assert hashes(episodio_prueba) == antes
    informe = (carpeta / "informe.md").read_text(encoding="utf-8")
    assert informe.startswith("# Informe de escritura v1\n")
    assert "Rondas de reparación: 0" in informe
    assert "Duración estimada: " in informe and "Costo: sin dato" in informe
    assert "## Violaciones" in informe and "## Puntajes" in informe
    assert "| gancho | 4 |" in informe
    guion_md = (carpeta / "guion.md").read_text(encoding="utf-8")
    assert "**Guion guionista-v1 · " in guion_md
    # La apertura elegida en planear llega al prompt de la primera escena.
    trazas = (carpeta / "trazas.jsonl").read_text(encoding="utf-8").splitlines()
    assert [json.loads(t)["etapa"] for t in trazas].count("escena") == 4


def test_digito_repara_solo_ese_bloque(
    correr_cli, episodio_prueba: Path, config_toml: Path, respuestas: Path
) -> None:
    escenas = leer(respuestas / "escena.json")
    original = json.loads(json.dumps(escenas[1]["escena"]["bloques"][0]))
    roto = dict(original, texto="Adentro hay 2 cosas: almidón y agua.")
    escenas[1]["escena"]["bloques"][0] = roto
    escribir_json(respuestas / "escena.json", escenas)
    corregido = dict(original, texto="Adentro hay dos cosas: almidón y agua.")
    escribir_json(respuestas / "reparar_bloque.json", [corregido])

    resultado = planear_y_escribir(correr_cli, episodio_prueba, config_toml)
    assert resultado.returncode == 0, resultado.stderr
    guion = guion_json(episodio_prueba)
    s02 = guion["escenas"][1]
    assert s02["bloques"][0]["texto"] == "Adentro hay dos cosas: almidón y agua."
    assert s02["bloques"][1:] == escenas[1]["escena"]["bloques"][1:]
    for i in (0, 2, 3):
        assert guion["escenas"][i]["bloques"] == escenas[i]["escena"]["bloques"]
    informe = (episodio_prueba / "historia" / "v1" / "informe.md").read_text(encoding="utf-8")
    assert "Rondas de reparación: 1" in informe


def test_ancla_ausente_reescribe_escena_y_sale_3(
    correr_cli, episodio_prueba: Path, config_toml: Path, respuestas: Path
) -> None:
    escenas = leer(respuestas / "escena.json")
    escenas[2]["escena"]["anclas"].append(["volcán", "una erupción"])
    escribir_json(respuestas / "escena.json", escenas)
    escribir_json(respuestas / "reparar_escena.json", [escenas[2]])

    resultado = planear_y_escribir(correr_cli, episodio_prueba, config_toml)
    assert resultado.returncode == 3
    carpeta = episodio_prueba / "historia" / "v1"
    informe = (carpeta / "informe.md").read_text(encoding="utf-8")
    assert "| C02 | error | S03 |" in informe
    assert "Rondas de reparación: 2" in informe
    etapas = [
        json.loads(t)["etapa"]
        for t in (carpeta / "trazas.jsonl").read_text(encoding="utf-8").splitlines()
    ]
    assert etapas.count("reparar_escena") == 2
    assert "reparar_bloque" not in etapas


def test_version_inexistente_sale_2(correr_cli, episodio_prueba: Path, config_toml: Path) -> None:
    resultado = correr(correr_cli, "escribir", episodio_prueba, config_toml, "--version", "v9")
    assert resultado.returncode == 2
    assert resultado.stderr.startswith("error:")
    invalida = correr(correr_cli, "escribir", episodio_prueba, config_toml, "--version", "uno")
    assert invalida.returncode == 2


def test_costo_suma_las_trazas(tmp_path: Path) -> None:
    trazas = tmp_path / "trazas.jsonl"
    trazas.write_text(
        "\n".join(json.dumps({"costo_usd": c}) for c in (0.01, None, 0.0025)) + "\n",
        encoding="utf-8",
    )
    assert _costo(trazas) == "0.0125 USD"
    trazas.write_text(json.dumps({"costo_usd": None}) + "\n", encoding="utf-8")
    assert _costo(trazas) == "sin dato"
