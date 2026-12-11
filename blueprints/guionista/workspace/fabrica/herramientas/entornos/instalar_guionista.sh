#!/bin/bash
# Recrea el entorno del guionista (motor de guiones) con versiones exactas. Idempotente: correrlo
# dos veces seguidas sale 0 y no cambia nada que importe.
# Uso, desde cualquier carpeta: bash fabrica/herramientas/entornos/instalar_guionista.sh
# Resultado: <raíz del repo>/.venv-guionista (fuera de Git) y un guionista.pth en su site-packages
# que hace importable fabrica/guionista/guionista sin pip install ni build.
set -euo pipefail
AQUI="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
RAIZ="$(cd "$(dirname "${BASH_SOURCE[0]}")/../../.." && pwd)"
DEST="$RAIZ/.venv-guionista"
if [ ! -x "$DEST/bin/python" ]; then
  python3 -m venv "$DEST"
fi
"$DEST/bin/python" -I -c 'import sys; sys.exit(0 if sys.version_info >= (3, 13) else "el guionista requiere Python >= 3.13")'
"$DEST/bin/python" -I -m pip install --quiet --disable-pip-version-check -r "$AQUI/requirements-guionista.txt"
PURELIB="$("$DEST/bin/python" -I -c 'import sysconfig; print(sysconfig.get_paths()["purelib"])')"
printf '%s\n' "$RAIZ/fabrica/guionista" > "$PURELIB/guionista.pth"
"$DEST/bin/python" -I -c "import pydantic, httpx; print('pydantic', pydantic.VERSION, '| httpx', httpx.__version__)"
echo "OK: .venv-guionista listo en $DEST — usa $DEST/bin/python -I -m guionista"
