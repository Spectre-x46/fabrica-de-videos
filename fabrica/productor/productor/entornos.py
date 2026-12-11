"""Descubrimiento local, con overrides explícitos y sin instalar dependencias."""

import hashlib
import os
from pathlib import Path
import shutil
import subprocess

from productor.base import RAIZ


def ejecutar(argumentos):
    try:
        resultado = subprocess.run(argumentos, capture_output=True, timeout=15, check=False)
        return (
            resultado.stdout.decode(errors="replace").strip() if resultado.returncode == 0 else None
        )
    except (OSError, subprocess.TimeoutExpired):
        return None


def diagnosticar(raiz=None):
    raiz = Path(raiz or RAIZ).resolve()
    capacidades = []

    def registrar(etapa, nombre, disponible, ruta, motivo="no_disponible"):
        capacidades.append(
            dict(
                stage=etapa,
                name=nombre,
                available=bool(disponible),
                reason=None if disponible else motivo,
                path=str(ruta) if ruta else None,
            )
        )

    for etapa, nombre in (("mezcla", "ffmpeg"), ("ensamblado", "ffprobe"), ("render", "node")):
        ejecutable = shutil.which(nombre)
        registrar(etapa, nombre, ejecutable, ejecutable)
    for etapa, nombre, entorno in (
        ("locucion", "numpy", raiz / ".venv-analisis"),
        (
            "alineacion",
            "faster_whisper",
            Path(os.environ.get("PRODUCTOR_WHISPER_ENTORNO", raiz / ".venv-whisper")),
        ),
    ):
        python = entorno / "bin/python"
        disponible = (
            python.is_file()
            and ejecutar(
                [
                    str(python),
                    "-I",
                    "-c",
                    "import importlib.util,sys; sys.exit(0 if importlib.util.find_spec(sys.argv[1]) else 1)",
                    nombre,
                ]
            )
            is not None
        )
        registrar(etapa, nombre, disponible, python)
    hf = raiz / "fabrica/prueba-motores/hyperframes/node_modules/.bin/hyperframes"
    registrar("render", "hyperframes", hf.is_file() and os.access(hf, os.X_OK), hf)
    navegador = os.environ.get("HF_CHROME")
    if not navegador and hf.is_file() and os.access(hf, os.X_OK):
        salida = ejecutar([str(hf), "browser", "path"])
        navegador = salida.splitlines()[-1] if salida else None
    disponible = bool(navegador and Path(navegador).is_file() and os.access(navegador, os.X_OK))
    if disponible:
        disponible = ejecutar([navegador, "--version"]) is not None
    registrar("render", "browser", disponible, navegador)
    playwright = Path(
        os.environ.get(
            "PRODUCTOR_PLAYWRIGHT",
            Path.home() / ".local/share/playwright-mcp/node_modules/playwright",
        )
    )
    node = shutil.which("node")
    disponible = bool(node and (playwright / "package.json").is_file())
    if disponible:
        disponible = (
            ejecutar([node, "-e", "require(process.argv[1]);", str(playwright)]) is not None
        )
    registrar(
        "render",
        "playwright_externo",
        disponible,
        playwright,
        "dependencia_opcional_no_reproducida",
    )
    manifiestos = {}
    for relativa in (
        "fabrica/prueba-motores/hyperframes/package-lock.json",
        "fabrica/herramientas/entornos/requirements-analisis.txt",
        "fabrica/herramientas/entornos/requirements-whisper.txt",
    ):
        archivo = raiz / relativa
        try:
            manifiestos[relativa] = hashlib.sha256(archivo.read_bytes()).hexdigest()
        except OSError:
            manifiestos[relativa] = None
    return dict(schema_version=1, ok=True, capabilities=capacidades, manifest_hashes=manifiestos)


def bloques(informe, etapa):
    """La falta de un componente solo bloquea su etapa, no todo el diagnóstico."""
    return [c for c in informe["capabilities"] if c["stage"] == etapa and not c["available"]]
