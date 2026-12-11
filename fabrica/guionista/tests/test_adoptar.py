"""Paso 13: adoptar una versión al expediente, con respaldo. Nunca sobre un expediente real."""

import dataclasses
import hashlib
import json
import shutil
from datetime import date
from pathlib import Path

import pytest

from guionista.adopcion import ErrorAdopcion, adoptar
from guionista.config import cargar_config
from guionista.etapas.escritura import escribir
from guionista.etapas.planificacion import planear
from guionista.expediente import leer_expediente
from guionista.intenciones import leer_intenciones
from guionista.llm.estructurado import Gateway

HOY = date(2026, 10, 20)


@pytest.fixture
def episodio(episodio_prueba: Path, dir_fixtures: Path, tmp_path: Path) -> Path:
    """Copia de episodio-prueba con historia/v1/ planeada y escrita por la API."""
    respuestas = tmp_path / "respuestas"
    shutil.copytree(dir_fixtures / "respuestas", respuestas)
    base = cargar_config()
    config = dataclasses.replace(
        base,
        backends={**base.backends, "falso": {"dir": str(respuestas)}},
        dir_cache=tmp_path / "cache",
    )
    expediente = leer_expediente(episodio_prueba, episodio_prueba / "narrativa.md")
    planear(Gateway(config, backend_forzado="falso"), expediente)
    escribir(Gateway(config, backend_forzado="falso"), expediente, "v1", leer_intenciones())
    return episodio_prueba


def hashes(carpeta: Path) -> dict[str, str]:
    return {
        str(r.relative_to(carpeta)): hashlib.sha256(r.read_bytes()).hexdigest()
        for r in sorted(carpeta.rglob("*"))
        if r.is_file()
    }


def test_adoptar_respalda_y_copia(episodio: Path) -> None:
    (episodio / "guion.md").write_text("guion previo\n", encoding="utf-8")
    (episodio / "guion.anterior-2026-10-20.md").write_text("respaldo viejo\n", encoding="utf-8")
    texto_meta = (episodio / "episodio.json").read_text(encoding="utf-8")
    meta_antes = json.loads(texto_meta)

    acciones = adoptar(episodio, "v1", hoy=HOY)

    respaldo = episodio / "guion.anterior-2026-10-20-2.md"
    assert respaldo.read_text(encoding="utf-8") == "guion previo\n"
    assert (episodio / "guion.anterior-2026-10-20.md").read_text() == "respaldo viejo\n"
    v1 = episodio / "historia" / "v1"
    assert (episodio / "guion.md").read_bytes() == (v1 / "guion.md").read_bytes()
    assert (episodio / "guion-lectura.md").read_bytes() == (v1 / "guion-lectura.md").read_bytes()
    locucion = episodio / "locucion" / "guion-locucion.md"
    assert locucion.read_bytes() == (v1 / "guion-locucion.md").read_bytes()
    assert "respaldo: guion.anterior-2026-10-20-2.md" in acciones
    assert acciones[-1] == "episodio.json: estado guion_en_revision"

    texto = (episodio / "episodio.json").read_text(encoding="utf-8")
    meta = json.loads(texto)
    assert list(meta) == list(meta_antes)
    assert meta["version_guion"] == "guionista-v1"
    assert meta["fecha_guion"] == "2026-10-20"
    assert meta["estado"] == "guion_en_revision"
    cambiadas = {"version_guion", "fecha_guion", "estado"}
    assert {k: v for k, v in meta.items() if k not in cambiadas} == {
        k: v for k, v in meta_antes.items() if k not in cambiadas
    }
    esperado = json.dumps(meta, ensure_ascii=False, indent=1)
    assert texto == esperado + ("\n" if texto_meta.endswith("\n") else "")
    assert "¿Por qué" in texto


def test_claves_ausentes_van_al_final(episodio: Path) -> None:
    ruta = episodio / "episodio.json"
    meta = json.loads(ruta.read_text(encoding="utf-8"))
    del meta["version_guion"]
    ruta.write_text(json.dumps(meta, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    adoptar(episodio, "v1", hoy=HOY)
    assert list(json.loads(ruta.read_text(encoding="utf-8")))[-1] == "version_guion"


def test_estado_cerrado_no_toca_nada(correr_cli, episodio: Path) -> None:
    ruta = episodio / "episodio.json"
    meta = json.loads(ruta.read_text(encoding="utf-8"))
    meta["estado"] = "produccion_cerrada"
    ruta.write_text(json.dumps(meta, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    antes = hashes(episodio)
    resultado = correr_cli("adoptar", episodio, "v1")
    assert resultado.returncode == 2
    assert resultado.stderr.startswith("error:")
    assert hashes(episodio) == antes

    forzado = correr_cli("adoptar", episodio, "v1", "--forzar")
    assert forzado.returncode == 0, forzado.stderr
    assert json.loads(ruta.read_text(encoding="utf-8"))["estado"] == "guion_en_revision"


def test_version_incompleta_no_toca_nada(correr_cli, episodio: Path) -> None:
    (episodio / "historia" / "v1" / "guion-locucion.md").unlink()
    antes = hashes(episodio)
    resultado = correr_cli("adoptar", episodio, "v1")
    assert resultado.returncode == 2
    assert "guion-locucion.md" in resultado.stderr
    assert hashes(episodio) == antes


def test_version_invalida(episodio: Path) -> None:
    with pytest.raises(ErrorAdopcion):
        adoptar(episodio, "../v1")
    with pytest.raises(ErrorAdopcion):
        adoptar(episodio, "v7")
