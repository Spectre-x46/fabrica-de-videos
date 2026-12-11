#!/bin/bash
# Recrea el entorno de Whisper local (tiempos por palabra de la voz) en una ruta estable, con versiones exactas.
# Uso: bash fabrica/herramientas/entornos/instalar_whisper.sh
# Resultado: <raíz-del-repo>/.venv-whisper (fuera de Git; ~460 MB)
# El modelo (large-v3-turbo, ~1,6 GB, licencia MIT) se guarda aparte en ~/.cache/huggingface y se descarga solo la primera vez.
set -euo pipefail
AQUI="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
RAIZ="$(cd "$AQUI/../../.." && pwd)"
DEST="${1:-${PRODUCTOR_WHISPER_ENTORNO:-$RAIZ/.venv-whisper}}"
REV=0a363e9161cbc7ed1431c9597a8ceaf0c4f78fcf   # versión del modelo usada y calibrada (4,6 % de error en español)
if [ ! -x "$DEST/bin/python" ]; then
  python3 -m venv "$DEST"
  "$DEST/bin/pip" install --quiet --upgrade pip
  "$DEST/bin/pip" install --quiet -r "$AQUI/requirements-whisper.txt"
fi
"$DEST/bin/python" -I -c "import faster_whisper, ctranslate2; print('faster-whisper', faster_whisper.__version__, '| ctranslate2', ctranslate2.__version__)"
# descarga (si falta) y verifica el modelo en la versión fijada
"$DEST/bin/python" -I -c "
from huggingface_hub import snapshot_download
p = snapshot_download('mobiuslabsgmbh/faster-whisper-large-v3-turbo', revision='$REV')
print('modelo listo en', p)"
echo "OK: usa $DEST/bin/python -I <script>"
