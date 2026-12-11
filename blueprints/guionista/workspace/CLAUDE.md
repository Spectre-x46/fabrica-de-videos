# VideosAutomatizados

Fábrica de videos de divulgación en español («Fábrica de historias para entender el mundo»): expedientes
investigados → guion → locución → producción audiovisual. Este archivo lo agregó el blueprint
`blueprints/guionista/` (motor de guiones); las skills de `.claude/skills/` siguen mandando en su área.

<!-- Origen: blueprints/guionista/blueprint.md §19.1. Bajo 200 líneas: lo que es de un área va en .claude/rules/. -->

## Comandos — guionista

Todos desde la raíz del repo. `EP` es la carpeta de un expediente, por ejemplo
`EP=fabrica/episodios/002-poleron-que-no-calienta`.

| Tarea | Comando |
|---|---|
| Instalar o reparar el entorno | `bash fabrica/herramientas/entornos/instalar_guionista.sh` |
| Versión | `.venv-guionista/bin/python -I -m guionista --version` |
| Validar un expediente | `.venv-guionista/bin/python -I -m guionista validar-entrada "$EP"` |
| Planear (biblia, hitos, escaleta, aperturas) | `.venv-guionista/bin/python -I -m guionista planear "$EP"` |
| Escribir sobre un plan | `.venv-guionista/bin/python -I -m guionista escribir "$EP" --version v1` |
| Revisar cualquier guion | `.venv-guionista/bin/python -I -m guionista revisar "$EP/guion.md" --fuentes "$EP/fuentes.md"` |
| Revisar sin LLM | agrega `--sin-jueces` al comando anterior |
| Pasar una versión al expediente | `.venv-guionista/bin/python -I -m guionista adoptar "$EP" v1` |
| Evaluar contra la línea base | `.venv-guionista/bin/python -I -m guionista evaluar --backend falso` |
| Probar la conexión con Claude Code | `.venv-guionista/bin/python -I -m guionista diagnostico --backend claude-code` |
| Pruebas (todas) | `.venv-guionista/bin/python -I -m pytest fabrica/guionista/tests -q` |
| Una prueba | `.venv-guionista/bin/python -I -m pytest fabrica/guionista/tests/test_expediente.py -q` |
| Lint | `.venv-guionista/bin/ruff check fabrica/guionista` |
| Formato (comprobar / aplicar) | `.venv-guionista/bin/ruff format --check fabrica/guionista` · `.venv-guionista/bin/ruff format fabrica/guionista` |

**Gate:** pruebas + `ruff check` + `ruff format --check` en verde antes de dar por terminado cualquier
cambio en `fabrica/guionista/`.

Opciones comunes: `--backend falso|claude-code|openai-compatible` fuerza un backend para todas las
etapas; `--modelo` fuerza un modelo; `--config` usa otro `guionista.toml`; `--narrativa` usa otros
criterios narrativos (planear, escribir y validar-entrada).

**Códigos de salida:** 0 bien · 1 regresión en `evaluar`, o `diagnostico` con `ok=false` · 2 entrada o configuración inválida ·
3 quedan violaciones con severidad error · 4 falló el backend LLM.

Versiones: Python ≥ 3.13 (`.venv-guionista`); dependencias con pin exacto en
`fabrica/herramientas/entornos/requirements-guionista.txt`. Nunca se instala nada con otro método.

## Stack

Python 3.13 · argparse · pydantic · httpx · tomllib · pytest · ruff · Claude Code (`claude -p`, suscripción).

## Arquitectura

**Flujo de una corrida.** `python -I -m guionista planear "$EP"` → `guionista/cli.py` →
`guionista/expediente.py` (lee `episodio.json`, `brief.md`, `fuentes.md` y la narrativa) →
`guionista/etapas/planificacion.py` (biblia → hitos → escaleta → `etapas/variantes.py`) → cada llamada
pasa por `guionista/llm/estructurado.py` (`Gateway`: caché, reintentos, salida JSON validada, trazas) →
un backend de `guionista/llm/` → `guionista/chequeos/plan.py` → escribe `"$EP"/historia/vN/`.
`escribir` sigue con `etapas/escritura.py` → `chequeos/guion.py` → `jueces.py` → `reparacion.py` →
`render.py`. `revisar` usa `parser.py` + chequeos + jueces sobre cualquier `guion.md`.

**Límites.** Cruzar uno en la dirección equivocada rompe el diseño:

| Capa | Puede importar | Nunca |
|---|---|---|
| `guionista/cli.py` | todo el paquete | lógica de negocio propia: solo argumentos y códigos de salida |
| `guionista/etapas/planificacion.py`, `etapas/variantes.py`, `jueces.py`, `reparacion.py` | `llm`, `modelos`, `plantillas`, `chequeos`, `expediente`, `etapas` | `subprocess` o `httpx` |
| `guionista/etapas/escritura.py` | lo anterior + `render`, `jueces`, `reparacion`, `intenciones` (orquesta `escribir`) | `subprocess` o `httpx` |
| `guionista/llm/**` | `modelos`, `config` | etapas, chequeos o render |
| `guionista/chequeos/plan.py`, las funciones `c0x_*`/`c1x_*` e `informe_revision` | `modelos`, `parser` (`c06_locucion` usa `parsear_locucion`), `chequeos` (`informe_revision` usa `tabla_markdown`) | `llm`, leer o escribir archivos |
| `guionista/chequeos/guion.py` → `revisar_archivo` | `modelos`, `parser`, `expediente`, `chequeos`; lee el guion, `fuentes.md` y los archivos hermanos | `llm`, escribir archivos |
| `guionista/intenciones.py` | `config`; lee `voz_dirigida.py` con `ast` | importar `voz_dirigida.py` |
| `guionista/render.py`, `parser.py` | `modelos` | `llm`, archivos |
| `guionista/adopcion.py` | stdlib (`json`, `shutil`) | `llm`; escribir fuera del expediente que recibe |
| `guionista/evaluacion.py` | `config`, `chequeos`, `jueces`, `intenciones`, `llm` (vía `Gateway`) | escribir fuera de `fabrica/guionista/evals/` |

**Dónde vive cada cosa.**

| Asunto | Fuente única |
|---|---|
| Formas de datos | `fabrica/guionista/guionista/modelos.py` |
| Backend y modelo por etapa, caché, tolerancia | `fabrica/guionista/guionista.toml` |
| Prompts (con `version: N`) | `fabrica/guionista/guionista/prompts/*.md` |
| Criterios narrativos | `.claude/skills/episodio/references/narrativa.md`, leído en tiempo de ejecución |
| Vocabulario de intenciones | dict `INTENCIONES` de `fabrica/herramientas/voz_dirigida.py`, leído con `ast` |
| Raíz del repo | `guionista.RAIZ_REPO`, derivada de `__file__` |

## Reglas de código

1. Identificadores, mensajes y documentación en español, como el resto del repo.
2. Ninguna ruta absoluta fija (`/home/...`): todo deriva de `guionista.RAIZ_REPO`.
3. Imports absolutos (`from guionista.modelos import Guion`); el paquete se importa por el
   `guionista.pth` que escribe el instalador. Nada de `sys.path.append`.
4. Toda salida de un LLM se valida contra un modelo pydantic de `modelos.py` antes de usarse.
5. Cambiar el texto de un prompt obliga a subir su `version:` en el mismo commit.
6. Los chequeos (`chequeos/plan.py` y cada `c0x_*`/`c1x_*`) son funciones puras que devuelven `list[Violacion]`; solo `revisar_archivo` lee archivos.
7. Máximo ~300 líneas por módulo; si crece, se divide por responsabilidad.
8. Ninguna dependencia nueva sin pin exacto en `requirements-guionista.txt` y razón en el commit.

## Entorno

| Variable | Requerida | La usa | Fuente |
|---|---|---|---|
| `GUIONISTA_API_KEY` | no — solo con `openai-compatible` contra un proveedor con clave | `guionista/llm/openai_compatible.py` | panel del proveedor; se exporta en la shell |

Claude Code usa tu sesión iniciada (`claude` en el PATH); no hay claves en el repo. `.env` nunca se lee.

## Reglas por área

| Archivo | Aplica a |
|---|---|
| `.claude/rules/guionista-motor.md` | `fabrica/guionista/guionista/**`, `fabrica/guionista/guionista.toml` |
| `.claude/rules/guionista-pruebas.md` | `fabrica/guionista/tests/**` |
| `.claude/rules/expedientes.md` | `fabrica/episodios/**` |

## No negociable

1. No inventar datos: toda frase factual narrada se respalda con un ID de `fuentes.md`; la ficción organiza, no prueba.
2. Prohibido rellenar para alargar.
3. Los formatos de `guion.md`, `guion-lectura.md`, `locucion/guion-locucion.md` y `episodio.json` no cambian.
4. El motor escribe solo en `historia/vN/`; solo `adoptar` toca el expediente, respalda antes y nunca sube el estado más allá de `guion_en_revision`.
5. Commits con `git add <rutas explícitas>`: nunca `git add -A` ni `git add .`; nunca `git reset --hard` (el árbol tiene cambios de Felipe sin commit). Deshacer un paso es `git restore --source=<tag anterior> --staged --worktree -- <rutas del paso>` + `rm -f -- <archivos nuevos del paso>`.
6. Nunca se commitean `.env`, `.venv-*`, `.cache-guionista/` ni audio o renders.
7. Ninguna tarea se marca terminada con un gate en rojo.
