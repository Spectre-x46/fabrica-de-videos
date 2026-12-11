"""Paso 1: el punto de entrada `python -I -m guionista` existe y responde."""

import subprocess
import sys

from guionista import RAIZ_REPO, __version__


def correr(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, "-I", "-m", "guionista", *args],
        capture_output=True,
        text=True,
        check=False,
        cwd=RAIZ_REPO,
    )


def test_version_imprime_nombre_y_version() -> None:
    resultado = correr("--version")
    assert resultado.returncode == 0
    assert resultado.stdout.strip() == f"guionista {__version__}"


def test_sin_subcomando_sale_2_con_ayuda() -> None:
    resultado = correr()
    assert resultado.returncode == 2
    assert resultado.stderr.startswith("usage: guionista")


def test_raiz_repo_derivada_de_este_paquete() -> None:
    assert (RAIZ_REPO / "fabrica" / "guionista" / "guionista" / "__init__.py").is_file()
    assert (RAIZ_REPO / ".git").exists()
