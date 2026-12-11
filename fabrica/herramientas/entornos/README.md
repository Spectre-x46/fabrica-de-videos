# Entornos de Python de la fábrica

Las listas `requirements-*.txt` tienen las versiones exactas con las que se midió y calibró todo. Los entornos en sí (carpetas `.venv-*`) **no van a Git**: se recrean con estas listas.

## Whisper local: necesario en cada video

- **Qué es:** un entorno aislado de Python con **faster-whisper 1.2.1** (motor CTranslate2) y el modelo **large-v3-turbo** (OpenAI Whisper, licencia MIT; conversión `mobiuslabsgmbh/faster-whisper-large-v3-turbo`, revisión `0a363e91…`).
- **Para qué:** transcribe la narración y da el **tiempo de cada palabra**. Con eso:
  - `escena/alinear.py` encuentra las anclas;
  - `escena/tiempos.py` inserta respiros;
  - las animaciones y los SFX caen sobre la palabra justa.
- También lo usan las herramientas de análisis de la investigación (`investigacion-fabrica-videos/herramientas/transcribir_local.py`).
- **Calibración:** 4,6 % de error de palabras en español (Etapa 2). Corre en CPU, unos 24 s para 1 min de voz.
- **Dónde está:**
  - entorno en `./.venv-whisper` (~460 MB);
  - modelo en `~/.cache/huggingface/hub/models--mobiuslabsgmbh--faster-whisper-large-v3-turbo` (~1,6 GB).
- **Recrear o verificar:** `bash fabrica/herramientas/entornos/instalar_whisper.sh`. Es idempotente: si el entorno existe, solo verifica; si falta el modelo, lo descarga en la versión fijada.
- **Usar:** `./.venv-whisper/bin/python -I escena/alinear.py audio/<voz>.wav`.
- **Comprobado el 2026-10-14:** el entorno recreado da tiempos idénticos al original (`palabras.json` y `tiempos.json` sin diferencias en Git).
- **Detalle técnico:** se le pasa el audio ya decodificado (numpy), porque PyAV 19 dio problemas al abrir archivos directamente.

## Gemini + Demucs: solo para analizar referencias (opcional)

- **Qué es:** `google-genai` 2.30.0 y **Demucs 4.1.0**, que separa voz y música, con `torch` 2.14.1+cpu.
- **Para qué:** los análisis de sonido de las etapas 1-2 (cama musical bajo la voz de los referentes). No interviene en la producción de videos.
- **Dónde estaba:** en el scratchpad temporal de la sesión de octubre. Puede desaparecer y no se recreó.
- **Recrear solo si se vuelve a analizar audio de referencia:**
  ```bash
  python3 -m venv ./.venv-demucs
  ./.venv-demucs/bin/pip install --extra-index-url https://download.pytorch.org/whl/cpu -r fabrica/herramientas/entornos/requirements-gemini-demucs.txt
  ```
  `torch …+cpu` se baja del índice de PyTorch para CPU. El modelo `htdemucs` se descarga solo la primera vez.

## Análisis de audio (librosa): para medir voces y muestras

- **Qué es:** librosa 1.0.0 con sus dependencias (24 paquetes, `requirements-analisis.txt`). Entorno en `./.venv-analisis` (~490 MB, fuera de Git).
- **Para qué:** `medir_locucion.py` (palabras/min, pausas, rango en semitonos, aparte) y `comparar_voces.py` (parecido de un clon con la voz real).
- **Recrear:** `python3 -m venv ./.venv-analisis && ./.venv-analisis/bin/pip install -r fabrica/herramientas/entornos/requirements-analisis.txt`.
- **Contexto:** antes vivía en el `venv-gemini` del directorio temporal y se perdió al cambiar de sesión (14-10-2026).


## earshot: escuchar sonidos para elegirlos (09-11-2026)

- **Qué es:** [earshot](https://github.com/Leonxlnx/earshot) 0.4.1, licencia MIT, fijado al commit `4ac3d2ac2b151e1c23376f9ce7f3047a17050013`, con `torch` CPU.
  Usa dos modelos abiertos (unos 1,1 GB, en `~/.cache/earshot`):
  - CLAP `laion/larger_clap_general`, que relaciona texto y audio;
  - el etiquetador AudioSet `MIT/ast-finetuned-audioset-10-10-0.4593`.
- **Para qué:** elegir entre los candidatos que baja `buscar_sonido.py` (Openverse), sacar el mejor tramo de una grabación larga, decir si algo suena
  real o sintetizado, y revisar la mezcla. Es evidencia, no un juez: decide Felipe.
- **Recrear o verificar:** `bash fabrica/herramientas/entornos/instalar_earshot.sh`. Es idempotente. Las versiones exactas están en `requirements-earshot.txt`.
- **Usar:** `.venv-earshot/bin/python -I fabrica/herramientas/escuchar_sonido.py rank|find|describe|realness|timeline …`.
  Carga los modelos una sola vez por llamada (20-40 s) y procesa todo en ese mismo proceso.
- **Memoria:**
  - limita los hilos (`EARSHOT_THREADS=3`);
  - el script se cierra solo si muere el proceso que lo llamó;
  - al cortarlo, buscar restos con `ps -eo pid,ppid,rss,cmd | grep escuchar_sonido`.
- **No se usan** sus efectos fabricados por código (`forge`, `sfx`, `kit`): Felipe pidió grabaciones reales de lo que se ve.

## Rutas del productor audiovisual

El instalador Whisper deriva la raíz de su propia ubicación; funciona desde otro
cwd y con espacios. Primer argumento selecciona el entorno; en su ausencia,
`PRODUCTOR_WHISPER_ENTORNO` y finalmente `.venv-whisper` bajo la raíz. Instalar
puede descargar paquetes/modelo; el diagnóstico nunca instala ni descarga.

`.venv-productor/bin/python -I -m productor diagnostico --json` informa ejecutables,
capacidades por etapa y hashes de requirements/lock. `ok` significa diagnóstico
completado: una capacidad ausente bloquea su etapa al usarla. Whisper detectado
no garantiza que el modelo esté descargado; la alineación debe comprobarlo antes
de transcribir. El modelo fijado y el entorno de análisis se preservan.

El browser se resuelve con `HF_CHROME` o el comando local `hyperframes browser
path`, sin `npx` ni instalación. Playwright externo sigue siendo una dependencia
opcional no reproducida: `PRODUCTOR_PLAYWRIGHT` permite seleccionar su carpeta de
módulo (con package.json). Los revisores de texto/cámara y capturar_html respetan
ese override; conserva el default del entorno histórico si no se define.
No se agrega motor de navegador ni CDP. Los gates usan ejecutables falsos y no
abren sesiones, `.env` o cuentas. El lock HyperFrames no se actualiza: su pin
externo sigue pendiente de verificación, y una instalación local no lo demuestra.
