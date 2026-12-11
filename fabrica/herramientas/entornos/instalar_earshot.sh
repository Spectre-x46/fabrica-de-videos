#!/bin/bash
# Recrea el entorno de earshot (escuchar sonidos para elegirlos) con versiones exactas, y baja sus dos modelos.
# Uso: bash fabrica/herramientas/entornos/instalar_earshot.sh
# Resultado: <raíz-del-repo>/.venv-earshot (fuera de Git; ~1,7 GB) y los modelos en ~/.cache/earshot (~1,1 GB, versiones fijas).
# earshot 0.4.1 (MIT), commit 4ac3d2ac2b151e1c23376f9ce7f3047a17050013; torch CPU desde el índice de PyTorch.
set -euo pipefail
AQUI="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
RAIZ="$(cd "$AQUI/../../.." && pwd)"
DEST="${1:-$RAIZ/.venv-earshot}"
if [ ! -x "$DEST/bin/python" ]; then
  python3 -m venv "$DEST"
  "$DEST/bin/pip" install --quiet --upgrade pip
  "$DEST/bin/pip" install --quiet --extra-index-url https://download.pytorch.org/whl/cpu -r "$AQUI/requirements-earshot.txt"
fi
EARSHOT_THREADS=3 "$DEST/bin/earshot" doctor --fetch | grep -E "^(fetched|models_cached|problems):"
echo "OK: usa $DEST/bin/python -I fabrica/herramientas/escuchar_sonido.py …"
