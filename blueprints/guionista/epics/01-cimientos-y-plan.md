# Epic 01: Cimientos y plan

> Después de este epic existe un motor ejecutable (`python -I -m guionista`) que lee expedientes, habla con Claude Code, con cualquier endpoint compatible con OpenAI o con un backend falso, y que con `planear` deja en `historia/vN/` una biblia, hitos, una escaleta chequeada y reparada, y tres aperturas con variantes elegidas por un juez.

| | |
|---|---|
| **Epic id** | `01-cimientos-y-plan` |
| **Tasks** | `E1-T1` … `E1-T7` (pasos 1 a 7 del blueprint) |
| **Depends on** | nada — se empieza aquí (después del Bootstrap) |
| **Unlocks** | `02-escritura-y-revision` |
| **Parallel with** | nada: `02` depende de `E1-T2`, `E1-T4`, `E1-T5`, `E1-T6` y `E1-T7` |

No necesitas ningún otro archivo para completar este epic. Todo lo de abajo se repite aquí a propósito.

---

## Stack

Python 3.13 · argparse · pydantic · httpx · tomllib · pytest · ruff · Claude Code (`claude -p`).
Entorno: `.venv-guionista/` en la raíz del repo, creado por
`bash fabrica/herramientas/entornos/instalar_guionista.sh` con los pins exactos de
`fabrica/herramientas/entornos/requirements-guionista.txt` (léelo; nunca adivines una versión). El
paquete `fabrica/guionista/guionista/` es importable gracias a un `guionista.pth` que escribe el
instalador: no hay `pip install -e`, ni `[project]`, ni build.

Todos los comandos se corren **desde la raíz del repo** (`/home/neo/Projectos/VideosAutomatizados` o su
clon), nunca desde `blueprints/guionista/`.

| Tarea | Comando |
|---|---|
| Instalar o reparar el entorno | `bash fabrica/herramientas/entornos/instalar_guionista.sh` |
| Motor | `.venv-guionista/bin/python -I -m guionista --version` |
| Pruebas (todas) | `.venv-guionista/bin/python -I -m pytest fabrica/guionista/tests -q` |
| Una prueba | `.venv-guionista/bin/python -I -m pytest fabrica/guionista/tests/test_expediente.py -q` |
| Lint | `.venv-guionista/bin/ruff check fabrica/guionista` |
| Formato | `.venv-guionista/bin/ruff format --check fabrica/guionista` · aplicar: `.venv-guionista/bin/ruff format fabrica/guionista` |
| Servicios locales | ninguno |

**Gate:** `.venv-guionista/bin/python -I -m pytest fabrica/guionista/tests -q && .venv-guionista/bin/ruff check fabrica/guionista && .venv-guionista/bin/ruff format --check fabrica/guionista` pasa antes de marcar cualquier tarea como terminada.

Antes de `E1-T1` ya corrió el Bootstrap del blueprint (§10): copió `workspace/` a la raíz del repo sin
pisar nada y creó `.venv-guionista`. Por eso ya existen en disco, y **ninguna tarea los escribe**:
`fabrica/guionista/pyproject.toml` (ruff + pytest), `fabrica/guionista/guionista.toml` (backends,
etapas, caché, evaluación), los 11 prompts de `fabrica/guionista/guionista/prompts/`, el expediente
sintético `fabrica/guionista/tests/fixtures/episodio-prueba/` y las respuestas del backend falso
`fabrica/guionista/tests/fixtures/respuestas/*.json`, además de `CLAUDE.md`, `AGENTS.md`,
`.claude/settings.json`, `.claude/rules/*.md` y `.claude/skills/guionista/SKILL.md`.

## Directory subtree

```
.gitignore                                 # existe — E1-T1 le agrega 2 líneas
fabrica/guionista/
  pyproject.toml                           # existe (workspace/) — solo lectura
  guionista.toml                           # existe (workspace/) — solo lectura
  guionista/
    __init__.py                            # NUEVO E1-T1
    __main__.py                            # NUEVO E1-T1
    cli.py                                 # NUEVO E1-T1; reemplazado E1-T2; editado E1-T4, E1-T6
    modelos.py                             # NUEVO E1-T2 — todos los modelos (también los del epic 02)
    expediente.py                          # NUEVO E1-T2
    config.py                              # NUEVO E1-T3
    plantillas.py                          # NUEVO E1-T3
    llm/__init__.py                        # NUEVO E1-T3; editado E1-T4
    llm/estructurado.py                    # NUEVO E1-T3
    llm/claude_code.py                     # NUEVO E1-T4
    llm/openai_compatible.py               # NUEVO E1-T4
    chequeos/__init__.py                   # NUEVO E1-T5
    chequeos/plan.py                       # NUEVO E1-T5
    etapas/__init__.py                     # NUEVO E1-T6
    etapas/planificacion.py                # NUEVO E1-T6; editado E1-T7
    etapas/variantes.py                    # NUEVO E1-T7
    prompts/*.md                           # existen (workspace/) — solo lectura
  tests/
    conftest.py                            # NUEVO E1-T2
    test_cli.py                            # NUEVO E1-T1
    test_expediente.py                     # NUEVO E1-T2
    test_gateway.py                        # NUEVO E1-T3
    test_backends.py                       # NUEVO E1-T4
    test_chequeos_plan.py                  # NUEVO E1-T5
    test_planear.py                        # NUEVO E1-T6
    test_variantes.py                      # NUEVO E1-T7
    fixtures/                              # existen (workspace/) — solo lectura; las pruebas copian a tmp_path
fabrica/episodios/001-arqueologos-del-futuro/   # existe, en Git — solo lectura
fabrica/herramientas/voz_dirigida.py            # existe — nunca se importa ni se edita
```

Todo lo que esté fuera de este subárbol está fuera de alcance. Si una tarea parece exigir editar otro
archivo, detente y repórtalo.

## Data model touched here

| Entidad | Campos que este epic crea o lee | Notas |
|---|---|---|
| `Afirmacion` | `id`, `redaccion`, `tipo`, `fuentes`, `escenas`, `estado`, `es_ficcion` | de `fuentes.md`, columnas por posición; ficción = tipo que **empieza** por «ficci» |
| `Expediente` | `dir`, `meta`, `brief`, `afirmaciones`, `narrativa` | `meta` es `episodio.json` intacto |
| `Biblia`, `Hito`, `Personaje`, `Analogia`, `Atmosfera`, `Tono` | todos | salida de las etapas `biblia` y `hitos` |
| `FichaEscena`, `Escaleta`, `Hilo`, `Chiste` | todos | salida de `escaleta`; `giro` no vacío; `tension` 0–10 |
| `Apertura`, `Aperturas`, `VariantesEscena`, `EleccionVariante`, `Seleccion` | todos | salida de `aperturas`, `variantes`, `juez_seleccion` |
| `Violacion` | `codigo`, `severidad`, `escena`, `bloque`, `detalle`, `alcance` | C03, C04, C05, C08, C09 en este epic |
| `Peticion`, `Respuesta` | todos | `guionista/llm/__init__.py` |

Archivos que escribe `planear` en `historia/vN/`: `biblia.json`, `biblia.md`, `escaleta.json`,
`escaleta.md`, `aperturas.json` (`{"aperturas": …, "seleccion": …}`), `aperturas.md`,
`informe-plan.md`, `trazas.jsonl` (una línea por llamada, claves en este orden: `ts`, `etapa`,
`backend`, `modelo`, `latencia_s`, `tokens_entrada`, `tokens_salida`, `costo_usd`, `desde_cache`,
`version_prompt`, `reparacion`).

## Contracts

**Consumed** — ya existe, no lo reconstruyas:

| De | Interfaz | Garantía |
|---|---|---|
| Bootstrap | `.venv-guionista/bin/python` con pydantic, httpx, pytest, ruff y `guionista.pth` | `import guionista` funciona con `-I` |
| `workspace/` | `fabrica/guionista/guionista.toml` | tablas `[cache]`, `[reintentos]`, `[backends.falso|claude-code|openai-compatible]`, `[etapas.<nombre>]` (`backend`, `modelo`, `max_tokens`), `[evaluacion]` |
| `workspace/` | `prompts/<nombre>.md` | primera línea `version: 1`, luego `# sistema` y `# mensaje`; variables `{{nombre}}` |
| `workspace/` | `tests/fixtures/respuestas/<etapa>.json` | arreglo JSON; la llamada k de la etapa recibe el elemento min(k, n − 1); plan y guion coherentes y sin violaciones |

**Produced** — el epic 02 depende exactamente de estas firmas:

| Export | Firma | Usado por |
|---|---|---|
| `guionista` → `RAIZ_REPO`, `RUTA_CONFIG`, `RUTA_NARRATIVA`, `RUTA_VOZ_DIRIGIDA`, `__version__` | constantes `Path` / `"0.1.0"` | todo |
| `guionista/modelos.py` → todos los modelos | ver E1-T2 | todo |
| `guionista/expediente.py` → `ErrorExpediente`, `leer_expediente(dir_episodio, ruta_narrativa=None) -> Expediente`, `parsear_afirmaciones(texto, origen="fuentes.md")`, `resumen(expediente) -> str`, `es_ficcion(tipo) -> bool` | — | 02 |
| `guionista/config.py` → `ErrorConfiguracion`, `Config`, `ConfigEtapa`, `cargar_config(ruta=RUTA_CONFIG, raiz=RAIZ_REPO)` | — | 02 |
| `guionista/plantillas.py` → `cargar_plantilla(nombre) -> Plantilla`, `Plantilla.render(**valores) -> (sistema, mensaje)`, `esquema_de(modelo) -> str` | — | 02 |
| `guionista/llm/estructurado.py` → `Gateway(config, *, backend_forzado, modelo_forzado, ruta_trazas, backends, dormir)`, `.pedir(etapa, salida, sistema, mensaje, version_prompt, *, usar_cache=True)`, `.ruta_trazas`, `.ultima_respuesta` | — | 02 |
| `guionista/llm/__init__.py` → `ErrorLLM`, `ErrorReintentable`, `ErrorDefinitivo`, `BackendFalso` (`.peticiones`), `crear_backend` | — | 02 |
| `guionista/chequeos/__init__.py` → `errores`, `avisos`, `tabla_markdown` | — | 02 |
| `guionista/chequeos/plan.py` → `chequear_plan(biblia, escaleta) -> list[Violacion]` | — | 02 |
| `guionista/etapas/__init__.py` → `formatear_afirmaciones`, `json_de`, `siguiente_version`, `palabras_objetivo`, `duracion_texto`, `PALABRAS_POR_MINUTO = 169` | — | 02 |
| `guionista/etapas/planificacion.py` → `planear(gateway, expediente) -> (Path, list[Violacion])` | — | 02 |

## Conventions that bite in this area

- **Commits con rutas explícitas:** `git add <rutas>` y nunca `git add -A` ni `git add .` — el árbol tiene cambios de Felipe sin commit.
- **Si una tarea sale mal (antes de su Checkpoint), deshaz solo esa tarea, por nombre:** cada archivo *editado* de su lista **Files** con `git restore --source=guionista-paso-<NN-1> --staged --worktree -- <ruta>` (en `E1-T1`, `--source=HEAD`), y cada archivo *nuevo* con `rm -f -- <ruta>`. Luego reintenta desde el principio de la tarea. **`git reset --hard` está prohibido**: borraría los cambios de Felipe sin commit.
- **`python -I` siempre.** Nada de `sys.path.append`; imports absolutos `from guionista.x import y`.
- **Ninguna ruta absoluta fija.** Todo deriva de `guionista.RAIZ_REPO`.
- **`guionista/llm/` es el único lugar con `subprocess` o `httpx`.**
- **Las pruebas nunca escriben en `tests/fixtures/` ni en `fabrica/episodios/`**: copian a `tmp_path`. Las que necesitan respuestas falsas distintas **copian el directorio completo** `tests/fixtures/respuestas/` y sobrescriben solo lo suyo (así una tarea posterior que agrega una etapa no las rompe).
- **Sin red en las pruebas:** backend `falso`, un `claude` falso en `tmp_path`, `httpx.MockTransport`.
- **No importes `fabrica/herramientas/voz_dirigida.py`** (importa numpy).
- **Formato:** si `ruff format --check` marca un archivo, `ruff format fabrica/guionista` es la autoridad sobre el espaciado.
- **Modelos:** solo alias `opus`/`sonnet` (en `guionista.toml`); nunca IDs completos.

Reglas completas: `CLAUDE.md`. Reglas por área: `.claude/rules/guionista-motor.md`,
`.claude/rules/guionista-pruebas.md`, `.claude/rules/expedientes.md`. Están en la raíz del repo desde
el Bootstrap.

---

## Tasks

En el mismo orden que `tasks.json`. Ese orden es el orden de construcción: de arriba abajo, sin
reordenar por prioridad.

### `E1-T1` — Esqueleto ejecutable y entorno

**Depends on:** nada · **Priority:** p0 — metadato para recortes, no un orden

Precondición, antes de editar nada: `git diff --quiet HEAD -- .gitignore` debe salir 0 (compara con `HEAD`, así también detecta cambios ya en el índice). Si sale 1, el
`.gitignore` tiene cambios de Felipe sin commit: **detente y repórtalo**.

Agrega las dos líneas al `.gitignore` (idempotente; la primera línea garantiza el salto final):

```bash
test -z "$(tail -c1 .gitignore)" || printf '\n' >> .gitignore
grep -qxF '.venv-guionista/' .gitignore || printf '%s\n' '.venv-guionista/' >> .gitignore
grep -qxF '.cache-guionista/' .gitignore || printf '%s\n' '.cache-guionista/' >> .gitignore
```

Crea estos cuatro archivos con **exactamente** este contenido:

`fabrica/guionista/guionista/__init__.py`
```python
"""Guionista: motor de ingeniería narrativa de la fábrica de videos."""

from pathlib import Path

__version__ = "0.1.0"

# Raíz del repo, derivada de este archivo (<raíz>/fabrica/guionista/guionista/__init__.py).
# El guionista nunca usa rutas absolutas fijas.
RAIZ_REPO = Path(__file__).resolve().parents[3]
RUTA_CONFIG = RAIZ_REPO / "fabrica" / "guionista" / "guionista.toml"
RUTA_NARRATIVA = RAIZ_REPO / ".claude" / "skills" / "episodio" / "references" / "narrativa.md"
RUTA_VOZ_DIRIGIDA = RAIZ_REPO / "fabrica" / "herramientas" / "voz_dirigida.py"
```

`fabrica/guionista/guionista/__main__.py`
```python
"""Punto de entrada: `python -I -m guionista <subcomando>`."""

from guionista.cli import main

raise SystemExit(main())
```

`fabrica/guionista/guionista/cli.py`
```python
"""Línea de comandos del guionista: `python -I -m guionista <subcomando>`."""

import argparse
import sys

from guionista import __version__


def construir_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="guionista",
        description="Motor de ingeniería narrativa: de un expediente investigado a un guion.",
    )
    parser.add_argument("--version", action="version", version=f"guionista {__version__}")
    parser.add_subparsers(dest="subcomando", metavar="SUBCOMANDO")
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = construir_parser()
    args = parser.parse_args(argv)
    if args.subcomando is None:
        parser.print_help(sys.stderr)
        return 2
    return int(args.funcion(args))
```

`fabrica/guionista/tests/test_cli.py`
```python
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
```

**Files**
- `fabrica/guionista/guionista/__init__.py` — nuevo
- `fabrica/guionista/guionista/__main__.py` — nuevo
- `fabrica/guionista/guionista/cli.py` — nuevo
- `fabrica/guionista/tests/test_cli.py` — nuevo
- `.gitignore` — edición: agrega `.venv-guionista/` y `.cache-guionista/`

**Acceptance**

Copiados del arreglo `acceptance` de esta tarea en `tasks.json` — idénticos tras la normalización de énfasis de `agents/blueprint-writer.md` *Acceptance strings*. Cada uno lo decide un comando de abajo, en esta máquina, durante el build.

1. **WHEN** `.venv-guionista/bin/python -I -m guionista --version` corre desde la raíz del repo **THE SYSTEM SHALL** imprimir exactamente `guionista 0.1.0` y salir con 0.
2. **WHEN** `.venv-guionista/bin/python -I -m guionista` corre sin subcomando **THE SYSTEM SHALL** salir con 2 e imprimir en stderr una ayuda que empieza con `usage: guionista`.
3. **WHEN** `git check-ignore -q .venv-guionista/bin/python` y `git check-ignore -q .cache-guionista/x.json` corren **THE SYSTEM SHALL** salir con 0 en ambos, y `.gitignore` **SHALL** contener una sola vez cada una de las líneas `.venv-guionista/` y `.cache-guionista/`.
4. **WHEN** `.venv-guionista/bin/python -I -m pytest fabrica/guionista/tests -q` corre **THE SYSTEM SHALL** salir con 0 y 0 pruebas fallidas.
5. **WHEN** `.venv-guionista/bin/ruff check fabrica/guionista` y `.venv-guionista/bin/ruff format --check fabrica/guionista` corren **THE SYSTEM SHALL** salir con 0 en ambos.

**Verify** — todos los comandos, en orden, desde la raíz del repo. Cada uno sale 0 cuando la tarea está bien; la tarea termina cuando el último sale 0.

```bash
.venv-guionista/bin/python -I -m guionista --version | grep -qx 'guionista 0.1.0'
git check-ignore -q .venv-guionista/bin/python
git check-ignore -q .cache-guionista/x.json
test "$(grep -cxF '.venv-guionista/' .gitignore)" = 1
test "$(grep -cxF '.cache-guionista/' .gitignore)" = 1
.venv-guionista/bin/python -I -m pytest fabrica/guionista/tests -q
.venv-guionista/bin/ruff check fabrica/guionista
.venv-guionista/bin/ruff format --check fabrica/guionista
```

**Checkpoint**

```bash
git add .gitignore CLAUDE.md AGENTS.md .claude/settings.json .claude/rules fabrica/herramientas/entornos/requirements-guionista.txt fabrica/herramientas/entornos/instalar_guionista.sh fabrica/guionista
git commit -m "E1-T1: esqueleto ejecutable y entorno"
git tag guionista-paso-01
git ls-files --error-unmatch fabrica/guionista/pyproject.toml   # expect: exit 0 — commiteado en la línea de arriba
```

Este Checkpoint commitea también lo que el Bootstrap copió desde `workspace/` (salvo
`.claude/skills/guionista/SKILL.md`, que va en `E2-T8`). Corre ambos comandos después de que el último
`Verify` salga 0. El tag es el punto de retorno de la tarea siguiente (ver «Si una tarea sale mal»
en *Conventions that bite in this area*).

### `E1-T2` — Modelos, lectura del expediente y validar-entrada

**Depends on:** `E1-T1` · **Priority:** p0 — metadato para recortes, no un orden

Crea `modelos.py`, `expediente.py`, `tests/conftest.py`, `tests/test_expediente.py` y **reemplaza**
`cli.py`, con exactamente este contenido. `modelos.py` trae **todos** los modelos del motor (también
los que usa el epic 02) para que la forma de los datos se decida una sola vez. El expediente sintético
`tests/fixtures/episodio-prueba/` ya está en disco.

`fabrica/guionista/guionista/modelos.py`
```python
"""Modelos de datos del guionista: la forma de todo lo que circula entre etapas.

Toda salida de un LLM se valida contra uno de estos modelos antes de usarse.
"""

from pathlib import Path
from typing import Literal, get_args

from pydantic import BaseModel, ConfigDict, Field

Forma = Literal[
    "Error intuitivo",
    "Misterio de evidencias",
    "Caso histórico",
    "Viaje de un objeto/material",
    "Experimento participativo",
    "Cambio de escala/perspectiva",
]
FORMAS: tuple[str, ...] = get_args(Forma)

Criterio = Literal[
    "gancho",
    "tension",
    "giros",
    "personajes",
    "analogias",
    "atmosfera",
    "humor",
    "desenlace",
    "oralidad",
    "originalidad",
]
CRITERIOS: tuple[str, ...] = get_args(Criterio)

Carga = Literal["+", "-"]
Severidad = Literal["error", "aviso"]
Alcance = Literal["frase", "escena", "plan"]
TipoApertura = Literal["escena", "contradiccion", "prueba"]

ID_ESCENA = r"^S\d{2}$"


class Modelo(BaseModel):
    """Base común: ignora claves extra que agregue un LLM y recorta espacios en los textos."""

    model_config = ConfigDict(extra="ignore", str_strip_whitespace=True)


class Afirmacion(Modelo):
    id: str = Field(pattern=r"^[A-Z]\d{2,3}$")
    redaccion: str
    tipo: str
    fuentes: list[str] = []
    escenas: list[str] = []
    estado: str = ""
    es_ficcion: bool = False


class Expediente(Modelo):
    dir: Path
    meta: dict
    brief: str
    afirmaciones: list[Afirmacion]
    narrativa: str

    def ids(self) -> list[str]:
        return [afirmacion.id for afirmacion in self.afirmaciones]

    def por_id(self) -> dict[str, Afirmacion]:
        return {afirmacion.id: afirmacion for afirmacion in self.afirmaciones}


class Personaje(Modelo):
    nombre: str
    rol: str
    deseo: str
    obstaculo: str
    voz: str
    arco: str


class Analogia(Modelo):
    id: str = Field(pattern=r"^AN\d{2}$")
    cotidiano: str
    mecanismo: str
    donde_falla: str


class Hito(Modelo):
    id: str = Field(pattern=r"^H\d{2}$")
    descripcion: str
    afirmaciones: list[str] = []
    precondiciones: list[str] = []
    postcondiciones: list[str] = []


class Atmosfera(Modelo):
    registro: str
    paleta_sensorial: list[str]
    motivos: list[str]
    ritmo: str


class Tono(Modelo):
    humor: str
    prohibido: list[str] = []


class Biblia(Modelo):
    idea_rectora: str
    pregunta: str
    promesa: str
    antes: str
    despues: str
    transferencia: str
    forma: Forma
    conductor: str
    personajes: list[Personaje] = []
    analogias: list[Analogia] = []
    atmosfera: Atmosfera
    tono: Tono
    hitos: list[Hito] = []


class PlanHitos(Modelo):
    hitos: list[Hito] = Field(min_length=1)


class Hilo(Modelo):
    id: str = Field(pattern=r"^T\d{2}$")
    descripcion: str


class Chiste(Modelo):
    id: str = Field(pattern=r"^J\d{2}$")
    preparacion: str
    remate: str


class FichaEscena(Modelo):
    id: str = Field(pattern=ID_ESCENA)
    titulo: str
    pregunta_local: str
    expectativa: str
    resultado: str
    valor_en_juego: str
    carga_inicial: Carga
    carga_final: Carga
    giro: str = Field(min_length=1)
    tension: int = Field(ge=0, le=10)
    analogia: str | None = None
    preparaciones: list[str] = []
    remates: list[str] = []
    hilos_abre: list[str] = []
    hilos_cierra: list[str] = []
    afirmaciones: list[str] = []
    hitos: list[str] = []
    intencion_visual: str
    enlace: str


class Escaleta(Modelo):
    escenas: list[FichaEscena] = Field(min_length=1)
    hilos: list[Hilo] = []
    chistes: list[Chiste] = []


class Apertura(Modelo):
    tipo: TipoApertura
    texto: str
    por_que_engancha: str


class Aperturas(Modelo):
    aperturas: list[Apertura] = Field(min_length=3, max_length=3)


class VariantesEscena(Modelo):
    variantes: list[FichaEscena] = Field(min_length=2, max_length=2)


class EleccionVariante(Modelo):
    escena: str = Field(pattern=ID_ESCENA)
    indice: int = Field(ge=0, le=1)
    justificacion: str


class Seleccion(Modelo):
    apertura: TipoApertura
    justificacion_apertura: str
    elecciones: list[EleccionVariante] = []


class Bloque(Modelo):
    intenciones: list[str] = []
    texto: str = Field(min_length=1)
    afirmaciones: list[str] = []
    pausa: float | None = None


class EscenaGuion(Modelo):
    id: str = Field(pattern=ID_ESCENA)
    titulo: str
    bloques: list[Bloque] = Field(min_length=1)
    intencion: str = ""
    accion_visible: list[str] = []
    recursos: list[str] = []
    sonido: list[str] = []
    anclas: list[tuple[str, str]] = []
    enlace: str = ""

    def ids_afirmaciones(self) -> list[str]:
        vistas: list[str] = []
        for bloque in self.bloques:
            for identificador in bloque.afirmaciones:
                if identificador not in vistas:
                    vistas.append(identificador)
        return vistas

    def narracion(self) -> str:
        return "\n\n".join(bloque.texto for bloque in self.bloques)


class EscenaEscrita(Modelo):
    escena: EscenaGuion
    resumen: str


class Guion(Modelo):
    titulo: str
    pregunta: str = ""
    promesa: str = ""
    antes: str = ""
    despues: str = ""
    transferencia: str = ""
    forma: str = ""
    escenas: list[EscenaGuion] = Field(min_length=1)


class Violacion(Modelo):
    codigo: str = Field(pattern=r"^C\d{2}$")
    severidad: Severidad
    escena: str | None = None
    bloque: int | None = None
    detalle: str
    alcance: Alcance


class Puntaje(Modelo):
    criterio: Criterio
    valor: int = Field(ge=1, le=5)
    cita: str
    justificacion: str


class Rubrica(Modelo):
    puntajes: list[Puntaje] = []


class FraseSinRespaldo(Modelo):
    escena: str = Field(pattern=ID_ESCENA)
    frase: str
    motivo: str


class FrasesSinRespaldo(Modelo):
    frases: list[FraseSinRespaldo] = []


class Diagnostico(Modelo):
    ok: bool
```

`fabrica/guionista/guionista/expediente.py`
```python
"""Lectura del expediente de un episodio: episodio.json, brief.md, fuentes.md y narrativa."""

import json
import re
from pathlib import Path

from guionista import RUTA_NARRATIVA
from guionista.modelos import Afirmacion, Expediente

PATRON_ID = re.compile(r"^[A-Z]\d{2,3}$")
ENCABEZADO = "## Afirmaciones"
COLUMNAS = 6


class ErrorExpediente(Exception):
    """El expediente no se puede leer: falta un archivo o su formato no se reconoce."""


def _leer_texto(ruta: Path) -> str:
    if not ruta.is_file():
        raise ErrorExpediente(f"falta {ruta.name} en {ruta.parent}")
    return ruta.read_text(encoding="utf-8")


def _leer_meta(ruta: Path) -> dict:
    texto = _leer_texto(ruta)
    try:
        meta = json.loads(texto)
    except json.JSONDecodeError as error:
        raise ErrorExpediente(f"{ruta.name} no es JSON válido: {error}") from error
    if not isinstance(meta, dict):
        raise ErrorExpediente(f"{ruta.name} debe contener un objeto JSON")
    return meta


def _celdas(linea: str) -> list[str]:
    return [celda.strip() for celda in linea.strip().strip("|").split("|")]


def _lista(celda: str) -> list[str]:
    partes = (parte.strip() for parte in re.split(r"[,;]", celda))
    return [parte for parte in partes if parte and parte != "—"]


def es_ficcion(tipo: str) -> bool:
    """Ficción si el tipo EMPIEZA por «ficci» («Ficción didáctica»).

    «Hecho sobre un libro de ficción» es un hecho, no una ficción.
    """
    return tipo.strip().lower().startswith("ficci")


def parsear_afirmaciones(texto: str, origen: str = "fuentes.md") -> list[Afirmacion]:
    """Primera tabla markdown tras «## Afirmaciones»; columnas leídas por posición."""
    lineas = texto.splitlines()
    inicio = next((i for i, linea in enumerate(lineas) if linea.strip() == ENCABEZADO), None)
    if inicio is None:
        raise ErrorExpediente(f"{origen}: falta el encabezado «{ENCABEZADO}»")
    afirmaciones: list[Afirmacion] = []
    en_tabla = False
    for linea in lineas[inicio + 1 :]:
        if linea.startswith("## "):
            break
        if not linea.lstrip().startswith("|"):
            if en_tabla:
                break
            continue
        en_tabla = True
        celdas = _celdas(linea)
        identificador = celdas[0].replace("**", "").strip()
        if not PATRON_ID.match(identificador):
            continue
        if len(celdas) < COLUMNAS:
            raise ErrorExpediente(
                f"{origen}: la fila {identificador} tiene {len(celdas)} columnas; se esperan 6"
            )
        if any(afirmacion.id == identificador for afirmacion in afirmaciones):
            raise ErrorExpediente(f"{origen}: el ID {identificador} está repetido")
        afirmaciones.append(
            Afirmacion(
                id=identificador,
                redaccion=celdas[1],
                tipo=celdas[2],
                fuentes=_lista(celdas[3]),
                escenas=_lista(celdas[4]),
                estado=" | ".join(celdas[5:]),
                es_ficcion=es_ficcion(celdas[2]),
            )
        )
    if not afirmaciones:
        raise ErrorExpediente(f"{origen}: la tabla de afirmaciones está vacía")
    return afirmaciones


def leer_expediente(dir_episodio: Path, ruta_narrativa: Path | None = None) -> Expediente:
    carpeta = Path(dir_episodio)
    if not carpeta.is_dir():
        raise ErrorExpediente(f"no existe el directorio del episodio: {carpeta}")
    meta = _leer_meta(carpeta / "episodio.json")
    brief = _leer_texto(carpeta / str(meta.get("brief", "brief.md")))
    nombre_fuentes = str(meta.get("fuentes", "fuentes.md"))
    fuentes = _leer_texto(carpeta / nombre_fuentes)
    narrativa = _leer_texto(ruta_narrativa or RUTA_NARRATIVA)
    return Expediente(
        dir=carpeta,
        meta=meta,
        brief=brief,
        afirmaciones=parsear_afirmaciones(fuentes, nombre_fuentes),
        narrativa=narrativa,
    )


def resumen(expediente: Expediente) -> str:
    meta = expediente.meta
    identificador = meta.get("id", "?")
    titulo = meta.get("titulo_trabajo") or meta.get("titulo") or "(sin título)"
    ficciones = sum(1 for afirmacion in expediente.afirmaciones if afirmacion.es_ficcion)
    ids = " ".join(expediente.ids())
    lineas = [
        f"expediente: {expediente.dir.name}",
        f"id: {identificador}",
        f"titulo: {titulo}",
        f"afirmaciones: {len(expediente.afirmaciones)} (ficciones: {ficciones})",
        f"ids: {ids}",
        f"narrativa: {len(expediente.narrativa)} caracteres",
    ]
    return "\n".join(lineas)
```

`fabrica/guionista/guionista/cli.py` (reemplaza el de `E1-T1`)
```python
"""Línea de comandos del guionista: `python -I -m guionista <subcomando>`."""

import argparse
import sys
from pathlib import Path

from guionista import __version__
from guionista.expediente import ErrorExpediente, leer_expediente, resumen


def _cmd_validar_entrada(args: argparse.Namespace) -> int:
    expediente = leer_expediente(args.dir_episodio, args.narrativa)
    print(resumen(expediente))
    return 0


def construir_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="guionista",
        description="Motor de ingeniería narrativa: de un expediente investigado a un guion.",
    )
    parser.add_argument("--version", action="version", version=f"guionista {__version__}")
    sub = parser.add_subparsers(dest="subcomando", metavar="SUBCOMANDO")

    validar = sub.add_parser("validar-entrada", help="resume el expediente de un episodio")
    validar.add_argument("dir_episodio", type=Path, help="fabrica/episodios/<id>-<slug>")
    validar.add_argument(
        "--narrativa",
        type=Path,
        default=None,
        help="criterios narrativos (por defecto, los de la skill episodio)",
    )
    validar.set_defaults(funcion=_cmd_validar_entrada)
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = construir_parser()
    args = parser.parse_args(argv)
    if args.subcomando is None:
        parser.print_help(sys.stderr)
        return 2
    try:
        return int(args.funcion(args))
    except ErrorExpediente as error:
        print(f"error: {error}", file=sys.stderr)
        return 2
```

`fabrica/guionista/tests/conftest.py`
```python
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
```

`fabrica/guionista/tests/test_expediente.py`
```python
"""Paso 2: lectura del expediente y validar-entrada."""

from pathlib import Path

import pytest

from guionista.expediente import ErrorExpediente, leer_expediente, parsear_afirmaciones

FORMATO_EP002 = """# Fuentes

## Afirmaciones

| ID | Redacción permitida | Tipo | Fuentes | Escenas | Estado |
|---|---|---|---|---|---|
| A01 | Un polerón solo no produce calor | ciencia | F01, F13 | S03 | verificado |
| **A02** | El calor va de lo caliente a lo frío | ciencia | F13 | S04 | verificado |

**Cita pública de F01:** texto que no es tabla.
"""


def test_formato_ep002_por_posicion() -> None:
    afirmaciones = parsear_afirmaciones(FORMATO_EP002)
    assert [afirmacion.id for afirmacion in afirmaciones] == ["A01", "A02"]
    assert afirmaciones[0].redaccion == "Un polerón solo no produce calor"
    assert afirmaciones[0].fuentes == ["F01", "F13"]
    assert afirmaciones[1].estado == "verificado"
    assert not any(afirmacion.es_ficcion for afirmacion in afirmaciones)


def test_ep001_real_ficcion_por_tipo(episodio_001: Path) -> None:
    expediente = leer_expediente(episodio_001)
    por_id = expediente.por_id()
    assert por_id["F01"].es_ficcion
    assert not por_id["C10"].es_ficcion
    assert "C11" in por_id
    assert expediente.ids()[:2] == ["F01", "C01"]


def test_episodio_prueba(episodio_prueba: Path) -> None:
    expediente = leer_expediente(episodio_prueba, episodio_prueba / "narrativa.md")
    assert expediente.ids() == ["A01", "A02", "A03"]
    assert expediente.meta["id"] == "900"


def test_falta_fuentes(episodio_prueba: Path) -> None:
    (episodio_prueba / "fuentes.md").unlink()
    with pytest.raises(ErrorExpediente, match="falta fuentes.md"):
        leer_expediente(episodio_prueba, episodio_prueba / "narrativa.md")


def test_tabla_vacia() -> None:
    with pytest.raises(ErrorExpediente, match="vacía"):
        parsear_afirmaciones("## Afirmaciones\n\n| ID | Redacción |\n|---|---|\n")


def test_sin_encabezado() -> None:
    with pytest.raises(ErrorExpediente, match="falta el encabezado"):
        parsear_afirmaciones("# Fuentes\n\nnada\n")


def test_cli_validar_entrada(correr_cli, dir_fixtures: Path) -> None:
    episodio = dir_fixtures / "episodio-prueba"
    resultado = correr_cli("validar-entrada", episodio, "--narrativa", episodio / "narrativa.md")
    assert resultado.returncode == 0, resultado.stderr
    assert "ids: A01 A02 A03" in resultado.stdout.splitlines()


def test_cli_error_sale_2(correr_cli, tmp_path: Path) -> None:
    resultado = correr_cli("validar-entrada", tmp_path / "no-existe")
    assert resultado.returncode == 2
    assert resultado.stderr.startswith("error: no existe el directorio")
```

**Files**
- `fabrica/guionista/guionista/modelos.py` — nuevo
- `fabrica/guionista/guionista/expediente.py` — nuevo
- `fabrica/guionista/guionista/cli.py` — edición: reemplazo completo (agrega `validar-entrada`)
- `fabrica/guionista/tests/conftest.py` — nuevo
- `fabrica/guionista/tests/test_expediente.py` — nuevo

**Acceptance**

Copiados del arreglo `acceptance` de esta tarea en `tasks.json` — idénticos tras la normalización de énfasis de `agents/blueprint-writer.md` *Acceptance strings*. Cada uno lo decide un comando de abajo, en esta máquina, durante el build.

1. **WHEN** `.venv-guionista/bin/python -I -m guionista validar-entrada fabrica/episodios/001-arqueologos-del-futuro` corre **THE SYSTEM SHALL** salir con 0 e imprimir la línea `id: 001` y una línea que empieza con `ids: F01 C01 `.
2. **WHEN** se lee la tabla de afirmaciones del ep. 001 **THE SYSTEM SHALL** marcar `F01` (tipo «Ficción didáctica») como ficción y `C10` (tipo «Hecho sobre un libro de ficción») como no ficción.
3. **WHEN** se lee un `fuentes.md` con el formato del ep. 002 (encabezado «Redacción permitida», IDs `A01`…, un ID con `**`, texto después de la tabla) **THE SYSTEM SHALL** devolver cada fila con sus columnas leídas por posición y el ID sin `**`.
4. **WHEN** el directorio del episodio no existe, falta `fuentes.md` o la tabla de afirmaciones no tiene filas válidas **THE SYSTEM SHALL** salir con 2 e imprimir en stderr una línea que empieza con `error:` y nombra el problema.
5. **WHEN** `validar-entrada` corre sobre `fabrica/guionista/tests/fixtures/episodio-prueba` con `--narrativa` apuntando a su `narrativa.md` **THE SYSTEM SHALL** imprimir exactamente la línea `ids: A01 A02 A03`.
6. **WHEN** la suite de pruebas, `ruff check` y `ruff format --check` corren sobre `fabrica/guionista` **THE SYSTEM SHALL** salir con 0 en los tres.

**Verify** — todos los comandos, en orden, desde la raíz del repo. Cada uno sale 0 cuando la tarea está bien.

```bash
.venv-guionista/bin/python -I -m pytest fabrica/guionista/tests -q
.venv-guionista/bin/python -I -m guionista validar-entrada fabrica/episodios/001-arqueologos-del-futuro | grep -qx 'id: 001'
.venv-guionista/bin/python -I -m guionista validar-entrada fabrica/episodios/001-arqueologos-del-futuro | grep -q '^ids: F01 C01 '
.venv-guionista/bin/python -I -m guionista validar-entrada fabrica/guionista/tests/fixtures/episodio-prueba --narrativa fabrica/guionista/tests/fixtures/episodio-prueba/narrativa.md | grep -qx 'ids: A01 A02 A03'
status=0; .venv-guionista/bin/python -I -m guionista validar-entrada fabrica/guionista/tests/fixtures/no-existe 2>/dev/null || status=$?; test "$status" -eq 2
.venv-guionista/bin/ruff check fabrica/guionista
.venv-guionista/bin/ruff format --check fabrica/guionista
```

La línea `status=…` exige exactamente el código 2 de un error de entrada; `test_cli_error_sale_2`
comprueba además el mensaje `error: no existe el directorio`, que distingue ese 2 de un error de uso.

**Checkpoint**

```bash
git add fabrica/guionista/guionista/modelos.py fabrica/guionista/guionista/expediente.py fabrica/guionista/guionista/cli.py fabrica/guionista/tests/conftest.py fabrica/guionista/tests/test_expediente.py
git commit -m "E1-T2: modelos, lectura del expediente y validar-entrada"
git tag guionista-paso-02
```

### `E1-T3` — Gateway: falso, salida estructurada, caché y trazas

**Depends on:** `E1-T2` · **Priority:** p0 — metadato para recortes, no un orden

Construye el único camino hacia un LLM. Usa tipos genéricos con la sintaxis de PEP 695
(`def pedir[M: BaseModel](...) -> M`). No hagas que las etapas llamen a un backend directo: todo pasa
por `Gateway`.

- `guionista/config.py`: `ErrorConfiguracion(Exception)`; `@dataclass(frozen=True) ConfigEtapa(backend: str, modelo: str, max_tokens: int)`; `@dataclass(frozen=True) Config(raiz: Path, dir_cache: Path, intentos: int, espera_inicial_s: float, backends: dict[str, dict], etapas: dict[str, ConfigEtapa], tolerancia: float, ruta_casos: Path, ruta_linea_base: Path)` con `etapa(nombre)` y `backend(nombre)` que lanzan `ErrorConfiguracion("etapa desconocida: X")` / `("backend desconocido: X")`; `cargar_config(ruta=RUTA_CONFIG, raiz=RAIZ_REPO)` con `tomllib` (archivo ausente o TOML inválido → `ErrorConfiguracion`; rutas de `[cache]` y `[evaluacion]` resueltas contra `raiz`).
- `guionista/plantillas.py`: `DIR_PROMPTS = Path(__file__).parent / "prompts"`; `PATRON_VARIABLE = re.compile(r"\{\{([a-z_]+)\}\}")`; `@dataclass(frozen=True) Plantilla(nombre, version, sistema, mensaje)` con `variables() -> set[str]` y `render(**valores) -> tuple[str, str]` (falta una variable → `ErrorConfiguracion("plantilla X: faltan variables: a, b")`; las sobrantes se ignoran); `cargar_plantilla(nombre, dir_prompts=DIR_PROMPTS)`: primera línea `^version: (\d+)$`, luego una línea exactamente `# sistema` y otra exactamente `# mensaje`; el texto entre marcas, sin saltos al borde, es `sistema`/`mensaje`; cualquier desvío → `ErrorConfiguracion` que nombra el archivo; `esquema_de(modelo) = json.dumps(modelo.model_json_schema(), ensure_ascii=False, indent=1)`.
- `guionista/llm/__init__.py`: `Peticion(BaseModel)` (`sistema`, `mensaje`, `modelo`, `max_tokens`, `etapa`); `Respuesta(BaseModel)` (`texto: str`, `modelo: str`, `tokens_entrada: int = 0`, `tokens_salida: int = 0`, `costo_usd: float | None = None`, `latencia_s: float = 0.0`, `desde_cache: bool = False`); `ErrorLLM`, `ErrorReintentable(ErrorLLM)`, `ErrorDefinitivo(ErrorLLM)`; `Backend(Protocol)` con `nombre` y `completar(peticion) -> Respuesta`; `BackendFalso` (`nombre = "falso"`, `__init__(self, directorio: Path)`, `self.peticiones: list[Peticion]`, contador por etapa): lee `<directorio>/<etapa>.json` (falta → `ErrorDefinitivo("falso: no hay respuestas para la etapa X en DIR")`; debe ser arreglo no vacío), la llamada k recibe el elemento `min(k, n − 1)`: string → tal cual, otro → `json.dumps(elemento, ensure_ascii=False)`; `crear_backend(nombre, config)`: `"falso"` → `BackendFalso(config.raiz / config.backend("falso")["dir"])`, otro → `ErrorConfiguracion("backend desconocido: X")`.
- `guionista/llm/estructurado.py`: `Gateway(config, *, backend_forzado=None, modelo_forzado=None, ruta_trazas=None, backends=None, dormir=time.sleep)` con atributos `ruta_trazas` (mutable) y `ultima_respuesta`; una instancia por backend (`backends` inyecta dobles).
  - `resolver(etapa) -> (Backend, modelo, max_tokens)`: backend = forzado o el de la etapa; modelo = `modelo_forzado`, o la clave `modelo` de la sección del backend forzado si es distinto del de la etapa, o el de la etapa; `openai-compatible` con `opus`/`sonnet` → `ErrorConfiguracion("openai-compatible necesita --modelo o backends.openai-compatible.modelo")`.
  - `completar(etapa, sistema, mensaje, version_prompt, *, usar_cache=True, reparacion=False) -> Respuesta`: caché en `config.dir_cache / f"{clave}.json"` (clave = sha256 de `json.dumps([backend, modelo, sistema, mensaje, version_prompt], ensure_ascii=False)`), nunca para el backend `falso`; acierto → `desde_cache=True` sin llamar; si no, hasta `config.intentos` reintentos ante `ErrorReintentable` durmiendo `espera_inicial_s * 2**n` con `dormir` (el último error se propaga); guarda en caché; si hay `ruta_trazas`, agrega una línea JSON con las claves `ts` (`datetime.now(UTC).isoformat(timespec="seconds")`), `etapa`, `backend`, `modelo`, `latencia_s`, `tokens_entrada`, `tokens_salida`, `costo_usd`, `desde_cache`, `version_prompt`, `reparacion`, en ese orden.
  - `pedir[M: BaseModel](etapa, salida, sistema, mensaje, version_prompt, *, usar_cache=True) -> M`: `salida.model_validate(extraer_json(texto))`; ante `ValueError` (incluye `ValidationError`), **una** petición de reparación con `mensaje + "\n\nTu respuesta anterior no cumple el esquema.\nError: <error>\nRespuesta anterior:\n<texto>\nDevuelve SOLO el objeto JSON corregido."` y `reparacion=True`; si vuelve a fallar → `ErrorDefinitivo("<etapa>: la respuesta no cumple el esquema tras una reparación: <error>")`.
  - `extraer_json(texto) -> dict`: desde cada `{` en orden, `json.JSONDecoder().raw_decode`; el primer `dict` gana; si no hay → `ValueError("no hay un objeto JSON en la respuesta")`.
- `tests/test_gateway.py`: config de prueba con `cargar_config()` + `dataclasses.replace(config, dir_cache=tmp_path / "cache", espera_inicial_s=0.0)`; respuestas falsas escritas en `tmp_path`; un doble `nombre = "doble"` inyectado con `backends=` para caché y reintentos; cada archivo de `prompts/` carga con `cargar_plantilla`; `render` sin una variable lanza `ErrorConfiguracion`; y una prueba con la configuración **real sin modificar**: `crear_backend("falso", cargar_config()).completar(Peticion(sistema="s", mensaje="m", modelo="sonnet", max_tokens=256, etapa="diagnostico"))` debe dar `json.loads(respuesta.texto) == {"ok": True}` (prueba que `[backends.falso] dir` de `guionista.toml` apunta a `tests/fixtures/respuestas/`).

**Files**
- `fabrica/guionista/guionista/config.py` — nuevo
- `fabrica/guionista/guionista/plantillas.py` — nuevo
- `fabrica/guionista/guionista/llm/__init__.py` — nuevo
- `fabrica/guionista/guionista/llm/estructurado.py` — nuevo
- `fabrica/guionista/tests/test_gateway.py` — nuevo

**Acceptance**

Copiados del arreglo `acceptance` de esta tarea en `tasks.json` — idénticos tras la normalización de énfasis de `agents/blueprint-writer.md` *Acceptance strings*.

1. **WHEN** `Gateway.pedir` recibe del backend falso un texto con un objeto JSON rodeado de prosa **THE SYSTEM SHALL** devolver el modelo pydantic validado y agregar exactamente una línea a `trazas.jsonl` con las claves `ts`, `etapa`, `backend`, `modelo`, `latencia_s`, `tokens_entrada`, `tokens_salida`, `costo_usd`, `desde_cache`, `version_prompt` y `reparacion`; **WHEN** `crear_backend("falso", cargar_config())`, con el `guionista.toml` real, completa una petición de la etapa `diagnostico` **THE SYSTEM SHALL** devolver un texto cuyo JSON es `{"ok": true}`.
2. **WHEN** la primera respuesta no valida contra el modelo y la segunda sí **THE SYSTEM SHALL** hacer exactamente una petición de reparación y devolver el modelo válido; **WHEN** ambas fallan **THE SYSTEM SHALL** lanzar `ErrorDefinitivo`.
3. **WHEN** la misma petición (backend, modelo, sistema, mensaje y versión de prompt) se hace dos veces por un backend que no es `falso` **THE SYSTEM SHALL** llamar al backend una sola vez y devolver `desde_cache=True` la segunda, con un archivo `.json` nombrado por el sha256 dentro del directorio de caché configurado.
4. **WHEN** un backend lanza `ErrorReintentable` dos veces y luego responde **THE SYSTEM SHALL** devolver la respuesta tras 3 llamadas; **WHEN** lo lanza 3 veces **THE SYSTEM SHALL** propagar `ErrorReintentable`.
5. **WHEN** se carga cada archivo de `fabrica/guionista/guionista/prompts/` **THE SYSTEM SHALL** leer su línea `version: N` y sus secciones `# sistema` y `# mensaje`, y `render` **SHALL** lanzar `ErrorConfiguracion` si falta una variable `{{nombre}}`.
6. **WHEN** la suite de pruebas, `ruff check` y `ruff format --check` corren sobre `fabrica/guionista` **THE SYSTEM SHALL** salir con 0 en los tres.

**Verify**

```bash
.venv-guionista/bin/python -I -m pytest fabrica/guionista/tests -q
.venv-guionista/bin/python -I -m guionista --version | grep -qx 'guionista 0.1.0'
.venv-guionista/bin/ruff check fabrica/guionista
.venv-guionista/bin/ruff format --check fabrica/guionista
```

**Checkpoint**

```bash
git add fabrica/guionista/guionista/config.py fabrica/guionista/guionista/plantillas.py fabrica/guionista/guionista/llm/__init__.py fabrica/guionista/guionista/llm/estructurado.py fabrica/guionista/tests/test_gateway.py
git commit -m "E1-T3: gateway, backend falso, salida estructurada, caché y trazas"
git tag guionista-paso-03
```

### `E1-T4` — Backends claude-code y openai-compatible, diagnostico

**Depends on:** `E1-T3` · **Priority:** p0 — metadato para recortes, no un orden

- `guionista/llm/claude_code.py` — `BackendClaudeCode` (`nombre = "claude-code"`, `__init__(self, comando: list[str], timeout_s: float)`): escribe el sistema en `sistema.md` dentro de un `TemporaryDirectory()` y usa **otro** `TemporaryDirectory()` vacío como `cwd` (así no carga el `CLAUDE.md` del repo); argv `[*comando, "-p", "--output-format", "json", "--model", modelo, "--system-prompt-file", <sistema.md>, "--tools", "", "--disallowedTools", "mcp__*", "--max-turns", "1", "--no-session-persistence"]` — **nunca** `--bare`; `subprocess.run(argv, input=mensaje, capture_output=True, text=True, cwd=<vacío>, timeout=timeout_s, check=False)`; latencia con `time.monotonic()`. `FileNotFoundError` → `ErrorDefinitivo`; `TimeoutExpired` → `ErrorReintentable`; stdout que no es objeto JSON → `ErrorDefinitivo("claude devolvió algo que no es JSON (exit N): <cola de stderr>")`; `is_error` o `subtype != "success"` → `ErrorReintentable("claude: <subtype>")`; `result` ausente → `ErrorDefinitivo`. `tokens_entrada` = `input_tokens + cache_creation_input_tokens + cache_read_input_tokens` (ausentes = 0), `tokens_salida` = `output_tokens`, `costo_usd` = `total_cost_usd` numérico o `None`.
- `guionista/llm/openai_compatible.py` — `BackendOpenAICompatible` (`nombre = "openai-compatible"`, `__init__(self, base_url, api_key_env, timeout_s, transport=None)`): `POST {base_url sin "/" final}/chat/completions` con `{"model": modelo, "messages": [{"role": "system", "content": sistema}, {"role": "user", "content": mensaje}], "max_tokens": max_tokens}`; `Authorization: Bearer <clave>` solo si `os.environ.get(api_key_env)`; 429 o ≥ 500 → `ErrorReintentable`; otro ≥ 400 → `ErrorDefinitivo`; `httpx.TimeoutException`/`httpx.TransportError` → `ErrorReintentable`; texto = `choices[0].message.content`; `usage` defensivo (los campos de Ollama no están verificados); `costo_usd=None`.
- `guionista/llm/__init__.py` — `crear_backend` agrega `claude-code` y `openai-compatible` (imports locales).
- `guionista/cli.py` — opción global `--config` (`Path`, por defecto `RUTA_CONFIG`); subcomando `diagnostico [--backend {falso,claude-code,openai-compatible}] [--modelo M]`: plantilla `diagnostico`, `pedir("diagnostico", Diagnostico, …, usar_cache=False)`; `ok` → imprime `diagnostico: ok (backend B, modelo M, latencia X.X s)` y 0; `ok` falso → `diagnostico: el backend respondió ok=false` y 1. `main` mapea `ErrorConfiguracion` → `error: …` y 2, `ErrorLLM` → `error: backend: …` y 4.
- `tests/test_backends.py` — un `claude` falso ejecutable en `tmp_path` (shebang `#!<sys.executable> -I`, `os.chmod(…, 0o755)`) que guarda argv, `os.getcwd()` y stdin y responde según una variable de entorno de la prueba (éxito, `subtype` de error, texto no JSON); verifica los flags, que el cwd no es `RAIZ_REPO` ni contiene `CLAUDE.md`, y el mapeo de `usage`; el contrato de nombres (las `choices` de `--backend` en `cli.py` son exactamente `set(cargar_config().backends)`: `falso`, `claude-code`, `openai-compatible`); `httpx.MockTransport` para 200/429/400; `monkeypatch.setenv`/`delenv` para la clave; `diagnostico` por CLI con `--backend falso` y con `--config` a un toml en `tmp_path` cuyo `comando` es el `claude` falso que responde `error_during_execution` (exit 4).

**Files**
- `fabrica/guionista/guionista/llm/claude_code.py` — nuevo
- `fabrica/guionista/guionista/llm/openai_compatible.py` — nuevo
- `fabrica/guionista/guionista/llm/__init__.py` — edición: `crear_backend` con los dos backends reales
- `fabrica/guionista/guionista/cli.py` — edición: `--config`, `diagnostico`, mapeo de errores
- `fabrica/guionista/tests/test_backends.py` — nuevo

**Acceptance**

Copiados del arreglo `acceptance` de esta tarea en `tasks.json` — idénticos tras la normalización de énfasis de `agents/blueprint-writer.md` *Acceptance strings*.

1. **WHEN** el backend claude-code corre contra un ejecutable `claude` falso **THE SYSTEM SHALL** pasarle `-p`, `--output-format json`, `--model` con el alias de la etapa, `--system-prompt-file`, `--tools ""`, `--disallowedTools mcp__*`, `--max-turns 1` y `--no-session-persistence`, enviar el mensaje por stdin, correrlo con cwd en un directorio temporal vacío distinto de la raíz del repo y llevar `result`, `usage` y `total_cost_usd` a la `Respuesta`.
2. **WHEN** el `claude` falso responde con un `subtype` distinto de `success` **THE SYSTEM SHALL** lanzar `ErrorReintentable`; **WHEN** imprime algo que no es JSON **THE SYSTEM SHALL** lanzar `ErrorDefinitivo`.
3. **WHEN** el backend openai-compatible recibe por `httpx.MockTransport` un 200, un 429 o un 400 **THE SYSTEM SHALL** devolver `choices[0].message.content`, lanzar `ErrorReintentable` o lanzar `ErrorDefinitivo`, respectivamente, y **SHALL** enviar `Authorization: Bearer` solo si la variable que nombra `api_key_env` existe.
4. **WHEN** `.venv-guionista/bin/python -I -m guionista diagnostico --backend falso` corre **THE SYSTEM SHALL** imprimir una línea que empieza con `diagnostico: ok` y salir con 0.
5. **WHEN** el backend falla con `ErrorLLM` durante `diagnostico` (un `claude` falso que responde `subtype` `error_during_execution`) **THE SYSTEM SHALL** salir con 4 e imprimir en stderr una línea que empieza con `error:`.
6. **WHEN** la suite de pruebas, `ruff check` y `ruff format --check` corren sobre `fabrica/guionista` **THE SYSTEM SHALL** salir con 0 en los tres.

**Verify**

```bash
.venv-guionista/bin/python -I -m pytest fabrica/guionista/tests -q
.venv-guionista/bin/python -I -m guionista diagnostico --backend falso | grep -q '^diagnostico: ok'
.venv-guionista/bin/ruff check fabrica/guionista
.venv-guionista/bin/ruff format --check fabrica/guionista
```

**Checkpoint**

```bash
git add fabrica/guionista/guionista/llm/claude_code.py fabrica/guionista/guionista/llm/openai_compatible.py fabrica/guionista/guionista/llm/__init__.py fabrica/guionista/guionista/cli.py fabrica/guionista/tests/test_backends.py
git commit -m "E1-T4: backends claude-code y openai-compatible, diagnostico"
git tag guionista-paso-04
```

### `E1-T5` — Chequeos de plan C03, C04, C05, C08, C09

**Depends on:** `E1-T2` · **Priority:** p0 — metadato para recortes, no un orden

Funciones puras: reciben modelos, devuelven `list[Violacion]` con `alcance="plan"`; sin archivos ni LLM.

- `guionista/chequeos/__init__.py`: `errores(violaciones)`, `avisos(violaciones)`, `tabla_markdown(violaciones) -> str` (encabezado `| Código | Severidad | Escena | Bloque | Alcance | Detalle |`, separador, una fila por violación — errores primero, luego por escena y código; `—` para escena o bloque nulos — o `Sin violaciones.` si está vacía).
- `guionista/chequeos/plan.py`:
  - `c03_hilos(escaleta)`: un hilo cerrado en la escena i sin haberse abierto en una escena < i → error (escena que cierra); un hilo abierto que ninguna escena posterior cierra → error (escena que abre). Abrir y cerrar en la misma escena es error.
  - `c04_humor(escaleta)`: cada ID en `preparaciones` de la escena i debe estar en `remates` de una escena j ≥ i; si no → error (escena i).
  - `c05_cambio_valor(escaleta)`: aviso por escena con `carga_inicial == carga_final`; si las que cambian / n < 0,7 → un error con `escena=None`.
  - `c08_tension(escaleta)`: `inicio = n - math.ceil(0.4 * n)`; error si ninguna escena con índice ≥ `inicio` tiene la tensión máxima; error si tres escenas seguidas tienen la misma tensión.
  - `c09_hitos(biblia, escaleta)`: por hito de `biblia.hitos`, error si ninguna ficha lo lista; error por cada afirmación del hito ausente de la unión de `afirmaciones` de las fichas que lo listan.
  - `chequear_plan(biblia, escaleta)` = concatenación en orden de código.
- `tests/test_chequeos_plan.py`: arma el plan de `tests/fixtures/respuestas/` (`biblia.json[0]` con `hitos` = `hitos.json[0]["hitos"]`, `escaleta.json[0]`) → cero errores; lo altera con `model_copy` para disparar cada código, incluidos los bordes (hilo abierto y cerrado en la misma escena → C03; tensión máxima repetida al principio y al final → sin C08).

**Files**
- `fabrica/guionista/guionista/chequeos/__init__.py` — nuevo
- `fabrica/guionista/guionista/chequeos/plan.py` — nuevo
- `fabrica/guionista/tests/test_chequeos_plan.py` — nuevo

**Acceptance**

Copiados del arreglo `acceptance` de esta tarea en `tasks.json` — idénticos tras la normalización de énfasis de `agents/blueprint-writer.md` *Acceptance strings*.

1. **WHEN** una escaleta abre el hilo `T01` y ninguna escena posterior lo cierra, o una escena cierra un hilo que no se abrió antes **THE SYSTEM SHALL** devolver una violación `C03` con severidad `error` y alcance `plan`.
2. **WHEN** un chiste se prepara en una escena y su remate no aparece en esa escena ni en una posterior **THE SYSTEM SHALL** devolver una violación `C04` con severidad `error`.
3. **WHEN** menos del 70 % de las escenas cambian de carga **THE SYSTEM SHALL** devolver una violación `C05` con severidad `error`, además de un `C05` con severidad `aviso` por cada escena sin cambio.
4. **WHEN** la tensión máxima no aparece en ninguna escena con índice ≥ n − ceil(0,4·n), o tres escenas seguidas tienen la misma tensión **THE SYSTEM SHALL** devolver una violación `C08` con severidad `error`.
5. **WHEN** un hito no aparece en ninguna ficha, o una de sus afirmaciones no está en ninguna de las fichas que lo llevan **THE SYSTEM SHALL** devolver una violación `C09` con severidad `error`; **WHEN** `chequear_plan` corre sobre la biblia, los hitos y la escaleta de `tests/fixtures/respuestas/` **THE SYSTEM SHALL** devolver cero errores.
6. **WHEN** la suite de pruebas, `ruff check` y `ruff format --check` corren sobre `fabrica/guionista` **THE SYSTEM SHALL** salir con 0 en los tres.

**Verify**

```bash
.venv-guionista/bin/python -I -m pytest fabrica/guionista/tests -q
.venv-guionista/bin/ruff check fabrica/guionista
.venv-guionista/bin/ruff format --check fabrica/guionista
```

**Checkpoint**

```bash
git add fabrica/guionista/guionista/chequeos/__init__.py fabrica/guionista/guionista/chequeos/plan.py fabrica/guionista/tests/test_chequeos_plan.py
git commit -m "E1-T5: chequeos de plan"
git tag guionista-paso-05
```

### `E1-T6` — planear: biblia, hitos, escaleta y reparación de plan

**Depends on:** `E1-T4`, `E1-T5` · **Priority:** p0 — metadato para recortes, no un orden

- `guionista/etapas/__init__.py`: `PALABRAS_POR_MINUTO = 169`; `formatear_afirmaciones(afirmaciones)` (una línea `A01 — <redaccion>`; las ficciones terminan en ` (ficción: organiza, no prueba)`; **nunca** fuentes ni estado); `json_de(modelo)` (`model_dump_json(indent=1)`); `siguiente_version(dir_episodio)` (`v1` o el máximo `v\d+` de `historia/` + 1); `palabras_objetivo(segundos)` (`round(segundos / 60 * 169)`); `duracion_texto(segundos)` (`"480 segundos"`).
- `guionista/etapas/planificacion.py`: `crear_biblia` (plantilla `biblia`: `narrativa`, `brief`, `afirmaciones`, `duracion_objetivo` de `meta["duracion_objetivo_segundos"]` o 480, `esquema`), `crear_hitos` (plantilla `hitos`, salida `PlanHitos`), `crear_escaleta` (plantilla `escaleta`, con `palabras_objetivo`), `reparar_escaleta` (plantilla `reparar`, etapa `reparar_escaleta`, `alcance="plan"`, instrucción «Devuelve la escaleta completa corregida; conserva los IDs de escena y todo lo que no está implicado en las violaciones.», `contexto` = biblia JSON + afirmaciones, `original` = escaleta JSON, `violaciones` = `tabla_markdown`), `render_biblia_md`, `render_escaleta_md` (`## S01 · <título>` por escena y una sección `## Curva de tensión` con una línea `S01 · 3` por escena) y `planear(gateway, expediente) -> (Path, list[Violacion])`: crea `historia/vN/`, fija `gateway.ruta_trazas`, biblia → hitos (en `biblia.hitos`) → escaleta → `chequear_plan` → hasta 2 rondas de `reparar_escaleta` mientras haya errores; escribe `biblia.json`, `biblia.md`, `escaleta.json`, `escaleta.md` e `informe-plan.md` (`# Informe del plan vN`, `Errores: E · Avisos: A · Rondas de reparación: R`, tabla). Las variantes de `E1-T7` van **después** de estas rondas.
- `guionista/cli.py`: `planear DIR_EPISODIO [--backend] [--modelo] [--narrativa]` → imprime `plan: <carpeta>` y `errores: E · avisos: A`; exit 3 si hay errores.
- `tests/test_planear.py`: **copia el directorio completo** `tests/fixtures/respuestas/` a `tmp_path` antes de sobrescribir archivos (así `E1-T7`, que agrega etapas, no rompe estas pruebas); por función (leyendo `BackendFalso.peticiones`) y por CLI: corrida limpia; segunda corrida → `v2` con `v1` intacta (hash de cada archivo); `MARCADOR-NARRATIVA-PRUEBA` en las peticiones de `biblia` y `escaleta`; escaleta con C08 + `reparar_escaleta.json` correcto → 0; escaleta con C08 + reparación que no corrige → 3 e `informe-plan.md` con `C08`; las tres primeras líneas de `trazas.jsonl` con `etapa` `biblia`, `hitos`, `escaleta`.

**Files**
- `fabrica/guionista/guionista/etapas/__init__.py` — nuevo
- `fabrica/guionista/guionista/etapas/planificacion.py` — nuevo
- `fabrica/guionista/guionista/cli.py` — edición: subcomando `planear`
- `fabrica/guionista/tests/test_planear.py` — nuevo

**Acceptance**

Copiados del arreglo `acceptance` de esta tarea en `tasks.json` — idénticos tras la normalización de énfasis de `agents/blueprint-writer.md` *Acceptance strings*.

1. **WHEN** `planear` corre con `--backend falso` sobre una copia de `episodio-prueba` **THE SYSTEM SHALL** crear `historia/v1/` con `biblia.json`, `biblia.md`, `escaleta.json`, `escaleta.md`, `informe-plan.md` y `trazas.jsonl`, salir con 0 y dejar idéntico byte a byte todo archivo que el episodio tenía antes.
2. **WHEN** `planear` corre por segunda vez sobre el mismo episodio **THE SYSTEM SHALL** crear `historia/v2/` sin modificar `historia/v1/`.
3. **WHEN** se arman los prompts de biblia y escaleta **THE SYSTEM SHALL** incluir el texto completo del archivo de narrativa recibido (la prueba encuentra `MARCADOR-NARRATIVA-PRUEBA` en las peticiones que registró el backend falso).
4. **WHEN** la escaleta devuelta viola `C08` y la respuesta de `reparar_escaleta` la corrige **THE SYSTEM SHALL** escribir la escaleta reparada y salir con 0; **WHEN** dos rondas de reparación dejan errores **THE SYSTEM SHALL** listarlos en `informe-plan.md` y salir con 3.
5. **WHEN** se lee `trazas.jsonl` de una corrida sin reparaciones **THE SYSTEM SHALL** tener una línea JSON por llamada al backend, y sus tres primeras líneas **SHALL** tener `etapa` igual a `biblia`, `hitos` y `escaleta`, en ese orden.
6. **WHEN** la suite de pruebas, `ruff check` y `ruff format --check` corren sobre `fabrica/guionista` **THE SYSTEM SHALL** salir con 0 en los tres.

**Verify**

```bash
.venv-guionista/bin/python -I -m pytest fabrica/guionista/tests -q
d="$(mktemp -d)" && cp -R fabrica/guionista/tests/fixtures/episodio-prueba "$d/ep" && .venv-guionista/bin/python -I -m guionista planear "$d/ep" --backend falso --narrativa "$d/ep/narrativa.md" && test -f "$d/ep/historia/v1/escaleta.json" && test -f "$d/ep/historia/v1/trazas.jsonl"
.venv-guionista/bin/ruff check fabrica/guionista
.venv-guionista/bin/ruff format --check fabrica/guionista
```

**Checkpoint**

```bash
git add fabrica/guionista/guionista/etapas/__init__.py fabrica/guionista/guionista/etapas/planificacion.py fabrica/guionista/guionista/cli.py fabrica/guionista/tests/test_planear.py
git commit -m "E1-T6: planear (biblia, hitos, escaleta, reparación de plan)"
git tag guionista-paso-06
```

### `E1-T7` — Aperturas, variantes y juez de selección

**Depends on:** `E1-T6` · **Priority:** p1 — metadato para recortes, no un orden

- `guionista/etapas/variantes.py`: `crear_aperturas(gateway, expediente, biblia, escaleta) -> Aperturas` (plantilla `aperturas`; si los tipos no son exactamente `escena`, `contradiccion`, `prueba` → `ErrorDefinitivo("aperturas: se esperan escena, contradiccion y prueba")`); `crear_variantes(gateway, biblia, escaleta) -> list[VariantesEscena]` (una llamada por ficha, etapa `variantes`; fuerza el `id` de la ficha en ambas; un `giro` vacío no valida y dispara la reparación del gateway); `seleccionar(gateway, biblia, aperturas, variantes) -> Seleccion` (plantilla `juez-seleccion`, etapa `juez_seleccion`); `aplicar_seleccion(escaleta, variantes, seleccion) -> Escaleta` (por ficha, la variante del `indice` elegido para su id, 0 si el juez no la nombra, con el id original; IDs desconocidos se ignoran); `render_aperturas_md(aperturas, seleccion)` (`## Apertura: escena` …, la elegida marcada `(elegida)`, la justificación, y una tabla escena → índice → justificación).
- `guionista/etapas/planificacion.py`: en `planear`, solo si tras las rondas de reparación **no** quedan errores: aperturas → variantes → selección → `aplicar_seleccion` → `chequear_plan` → hasta 2 rondas de `reparar_escaleta`; escribe además `aperturas.json` (`{"aperturas": …, "seleccion": …}`) y `aperturas.md`. Con errores antes de las variantes, las omite y sale 3.
- `tests/test_variantes.py`: copia completa de `tests/fixtures/respuestas/` a `tmp_path`; corrida limpia con `aperturas.md`/`aperturas.json`; `juez_seleccion.json` propio con `indice` 1 para `S02` → `escaleta.json` con el título de la segunda variante y el id `S02`; variante con `giro` `""` dos veces → exit 4; escaleta con errores no reparables → sin `aperturas.md` y exit 3.

**Files**
- `fabrica/guionista/guionista/etapas/variantes.py` — nuevo
- `fabrica/guionista/guionista/etapas/planificacion.py` — edición: etapa 4 dentro de `planear`
- `fabrica/guionista/tests/test_variantes.py` — nuevo

**Acceptance**

Copiados del arreglo `acceptance` de esta tarea en `tasks.json` — idénticos tras la normalización de énfasis de `agents/blueprint-writer.md` *Acceptance strings*.

1. **WHEN** `planear` corre con `--backend falso` sobre una copia de `episodio-prueba` **THE SYSTEM SHALL** escribir además `aperturas.json` y `aperturas.md`, con las tres aperturas de tipos `escena`, `contradiccion` y `prueba`, la elegida marcada y la justificación del juez.
2. **WHEN** el juez de selección elige el índice 1 para `S02` **THE SYSTEM SHALL** escribir en `escaleta.json` la segunda variante de `S02` conservando el id `S02`, y la variante 0 en las escenas que el juez no nombra.
3. **WHEN** una variante llega con `giro` vacío **THE SYSTEM SHALL** hacer la petición de reparación del gateway y, si sigue vacío, salir con 4.
4. **WHEN** la escaleta queda con errores de plan después de las rondas de reparación previas a las variantes **THE SYSTEM SHALL** omitir aperturas y variantes, listar los errores en `informe-plan.md` y salir con 3.
5. **WHEN** la suite de pruebas, `ruff check` y `ruff format --check` corren sobre `fabrica/guionista` **THE SYSTEM SHALL** salir con 0 en los tres.

**Verify**

```bash
.venv-guionista/bin/python -I -m pytest fabrica/guionista/tests -q
d="$(mktemp -d)" && cp -R fabrica/guionista/tests/fixtures/episodio-prueba "$d/ep" && .venv-guionista/bin/python -I -m guionista planear "$d/ep" --backend falso --narrativa "$d/ep/narrativa.md" && test -f "$d/ep/historia/v1/aperturas.md" && test -f "$d/ep/historia/v1/aperturas.json"
.venv-guionista/bin/ruff check fabrica/guionista
.venv-guionista/bin/ruff format --check fabrica/guionista
```

**Checkpoint**

```bash
git add fabrica/guionista/guionista/etapas/variantes.py fabrica/guionista/guionista/etapas/planificacion.py fabrica/guionista/tests/test_variantes.py
git commit -m "E1-T7: aperturas, variantes y juez de selección"
git tag guionista-paso-07
```

---

## Epic acceptance

El epic termina cuando cada tarea está `done` **y**:

1. **WHEN** `planear` corre con `--backend falso` sobre una copia de `episodio-prueba` **THE SYSTEM SHALL** dejar en `historia/v1/` la biblia, la escaleta, las aperturas, el informe del plan y las trazas, y salir con 0.
2. **WHEN** el backend de una etapa falla con `ErrorLLM` **THE SYSTEM SHALL** salir con 4 e imprimir en stderr una línea que empieza con `error:`.

```bash
.venv-guionista/bin/python -I -m pytest fabrica/guionista/tests -q && .venv-guionista/bin/ruff check fabrica/guionista && .venv-guionista/bin/ruff format --check fabrica/guionista
d="$(mktemp -d)" && cp -R fabrica/guionista/tests/fixtures/episodio-prueba "$d/ep" && .venv-guionista/bin/python -I -m guionista planear "$d/ep" --backend falso --narrativa "$d/ep/narrativa.md" && test -f "$d/ep/historia/v1/biblia.json" && test -f "$d/ep/historia/v1/escaleta.json" && test -f "$d/ep/historia/v1/aperturas.md" && test -f "$d/ep/historia/v1/informe-plan.md" && test -f "$d/ep/historia/v1/trazas.jsonl"
.venv-guionista/bin/python -I -m guionista diagnostico --backend falso | grep -q '^diagnostico: ok'
```

El criterio 2 lo decide `tests/test_backends.py` (exit 4 con el `claude` falso), que corre dentro de
la suite de la primera línea.

## Pitfalls

- **Romper las pruebas de una tarea anterior al agregar una etapa.** Las pruebas de `planear` copian el directorio de respuestas completo; si escribes un directorio de respuestas desde cero, `E1-T7` lo rompe al pedir `aperturas.json`.
- **Cachear el backend falso.** El falso responde por orden de llamada; la caché desordenaría las respuestas. El `Gateway` nunca cachea `falso`.
- **Importar `voz_dirigida.py`.** Trae numpy al entorno. Aquí no se usa; en el epic 02 se lee con `ast`.
- **`cwd` del `claude` real en el repo.** Cargaría el `CLAUDE.md` del repo en cada llamada: `cwd` va en un directorio temporal vacío.
- **`git add -A`.** El árbol tiene cambios de Felipe; siempre rutas explícitas.
- **Formato a mano.** Si `ruff format --check` falla, corre `ruff format fabrica/guionista`; no discutas con el formateador.

## Before moving on

- [ ] Cada tarea de este epic está `done` en `tasks.json` — ninguna queda `in_progress`.
- [ ] Pasó cada comando `verify` de cada tarea, no solo el primero.
- [ ] Ningún comando `verify` se editó ni se saltó.
- [ ] **Cada tarea tiene su tag** (`guionista-paso-01` … `guionista-paso-07`): `git tag -l 'guionista-paso-*'` los lista.
- [ ] El gate pasa limpio desde la raíz del repo, con el bundle presente.
- [ ] Cada contrato «Produced» existe con la firma indicada.
- [ ] Ningún archivo del guionista quedó sin commit: `git status --porcelain -- fabrica/guionista fabrica/herramientas/entornos .gitignore CLAUDE.md AGENTS.md .claude/settings.json .claude/rules` no imprime nada. (`.claude/skills/guionista/SKILL.md` sigue sin commit hasta `E2-T8`, a propósito.)
- [ ] Este epic no agrega variables de entorno (la única, `GUIONISTA_API_KEY`, es opcional y no la usa ningún `verify`).
- [ ] Un commit por tarea, con el id de la tarea al inicio del mensaje, seguido de su tag.
