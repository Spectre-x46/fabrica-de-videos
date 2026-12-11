"""Fixtures compartidas. Ninguna prueba usa la red ni escribe en el repo."""

import shutil
import subprocess
import sys
from collections.abc import Callable
from pathlib import Path

import pytest

from guionista import RAIZ_REPO

DIR_FIXTURES = Path(__file__).parent / "fixtures"
EPISODIO_001 = RAIZ_REPO / "fabrica" / "episodios" / "001-arqueologos-del-futuro"

Correr = Callable[..., subprocess.CompletedProcess[str]]


@pytest.fixture
def dir_fixtures() -> Path:
    return DIR_FIXTURES


@pytest.fixture
def episodio_prueba(tmp_path: Path) -> Path:
    """Copia del expediente sintético: las pruebas nunca escriben en fixtures/."""
    destino = tmp_path / "episodio-prueba"
    shutil.copytree(DIR_FIXTURES / "episodio-prueba", destino)
    return destino


@pytest.fixture
def episodio_001() -> Path:
    """Expediente real del ep. 001 (commiteado). Solo lectura."""
    return EPISODIO_001


@pytest.fixture
def correr_cli() -> Correr:
    def correr(*args: object) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [sys.executable, "-I", "-m", "guionista", *map(str, args)],
            capture_output=True,
            text=True,
            check=False,
            cwd=RAIZ_REPO,
        )

    return correr
