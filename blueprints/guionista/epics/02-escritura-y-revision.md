# Epic 02: Escritura y revisión

> Después de este epic el motor escribe el guion escena a escena con memoria, lo dibuja en los formatos exactos del repo, lo chequea, lo juzga con citas verificadas, repara solo lo roto, lo adopta al expediente con respaldo, se mide contra una línea base y queda conectado a las skills de Felipe.

| | |
|---|---|
| **Epic id** | `02-escritura-y-revision` |
| **Tasks** | `E2-T1` … `E2-T8` (pasos 8 a 15 del blueprint) |
| **Depends on** | `01-cimientos-y-plan` |
| **Unlocks** | nada — es el último |
| **Parallel with** | nada |

No necesitas ningún otro archivo para completar este epic. Todo lo de abajo se repite aquí a propósito.

---

## Stack

Python 3.13 · argparse · pydantic · httpx · tomllib · pytest · ruff · Claude Code (`claude -p`).
Entorno: `.venv-guionista/` en la raíz del repo (lo creó el Bootstrap con
`bash fabrica/herramientas/entornos/instalar_guionista.sh` y los pins exactos de
`fabrica/herramientas/entornos/requirements-guionista.txt`; léelo, nunca adivines una versión). El
paquete `fabrica/guionista/guionista/` se importa por un `guionista.pth`; no hay build.

Todos los comandos se corren **desde la raíz del repo**, nunca desde `blueprints/guionista/`.

| Tarea | Comando |
|---|---|
| Instalar o reparar el entorno | `bash fabrica/herramientas/entornos/instalar_guionista.sh` |
| Motor | `.venv-guionista/bin/python -I -m guionista --help` |
| Pruebas (todas) | `.venv-guionista/bin/python -I -m pytest fabrica/guionista/tests -q` |
| Una prueba | `.venv-guionista/bin/python -I -m pytest fabrica/guionista/tests/test_escribir.py -q` |
| Lint | `.venv-guionista/bin/ruff check fabrica/guionista` |
| Formato | `.venv-guionista/bin/ruff format --check fabrica/guionista` · aplicar: `.venv-guionista/bin/ruff format fabrica/guionista` |
| Servicios locales | ninguno |

**Gate:** `.venv-guionista/bin/python -I -m pytest fabrica/guionista/tests -q && .venv-guionista/bin/ruff check fabrica/guionista && .venv-guionista/bin/ruff format --check fabrica/guionista` pasa antes de marcar cualquier tarea como terminada.

Ya están en disco desde el Bootstrap, y ninguna tarea los escribe: `fabrica/guionista/pyproject.toml`,
`fabrica/guionista/guionista.toml`, los prompts de `fabrica/guionista/guionista/prompts/`
(`escena.md`, `juez-rubrica.md`, `juez-hechos.md`, `reparar.md`, entre otros), el expediente sintético
`fabrica/guionista/tests/fixtures/episodio-prueba/` y las respuestas falsas
`fabrica/guionista/tests/fixtures/respuestas/*.json`, y `.claude/skills/guionista/SKILL.md`.

## Directory subtree

```
fabrica/guionista/
  guionista/
    cli.py                          # existe — editado en E2-T3, E2-T4, E2-T5, E2-T6, E2-T7
    modelos.py                      # existe (E1-T2) — solo lectura: ya trae todos los modelos
    intenciones.py                  # NUEVO E2-T1
    etapas/escritura.py             # NUEVO E2-T1; editado E2-T5
    render.py                       # NUEVO E2-T2
    parser.py                       # NUEVO E2-T2
    chequeos/guion.py               # NUEVO E2-T3
    jueces.py                       # NUEVO E2-T4
    reparacion.py                   # NUEVO E2-T5
    adopcion.py                     # NUEVO E2-T6
    evaluacion.py                   # NUEVO E2-T7
    llm/, config.py, plantillas.py, expediente.py, chequeos/plan.py, etapas/planificacion.py  # existen — solo lectura
  evals/
    casos.toml                      # NUEVO E2-T7
    linea-base.json                 # NUEVO E2-T7 (generado por evaluar --actualizar-linea-base)
  tests/
    test_escritura.py               # NUEVO E2-T1
    test_render_parser.py           # NUEVO E2-T2
    test_chequeos_guion.py          # NUEVO E2-T3
    test_jueces.py                  # NUEVO E2-T4
    test_escribir.py                # NUEVO E2-T5
    test_adoptar.py                 # NUEVO E2-T6
    test_evaluar.py                 # NUEVO E2-T7
.claude/skills/episodio/SKILL.md    # existe — E2-T8 le agrega un párrafo
.claude/skills/guionista/SKILL.md   # existe (workspace/) — E2-T8 lo commitea sin reescribirlo
fabrica/episodios/001-arqueologos-del-futuro/   # existe, en Git — solo lectura
fabrica/herramientas/voz_dirigida.py            # existe — se lee con ast, nunca se importa
```

Todo lo que esté fuera de este subárbol está fuera de alcance. Si una tarea parece exigir editar otro
archivo, detente y repórtalo.

## Data model touched here

| Entidad | Campos que este epic lee o produce | Notas |
|---|---|---|
| `Bloque` | `intenciones`, `texto`, `afirmaciones`, `pausa` | un párrafo narrado = una línea de locución |
| `EscenaGuion` | `id`, `titulo`, `bloques`, `intencion`, `accion_visible`, `recursos`, `sonido`, `anclas`, `enlace`; `ids_afirmaciones()`, `narracion()` | — |
| `EscenaEscrita` | `escena`, `resumen` | salida de la etapa `escena` y de `reparar_escena` |
| `Guion` | `titulo`, `pregunta`, `promesa`, `antes`, `despues`, `transferencia`, `forma` (texto libre), `escenas` | lo producen la escritura y el parser |
| `Violacion` | `codigo`, `severidad`, `escena`, `bloque`, `detalle`, `alcance` | C01, C02, C06, C07, C10, C11, C12, C13 en este epic |
| `Puntaje`, `Rubrica` | `criterio` (10), `valor` 1–5, `cita`, `justificacion` | — |
| `FraseSinRespaldo`, `FrasesSinRespaldo` | `escena`, `frase`, `motivo` | juez de hechos |
| `episodio.json` | solo `version_guion`, `fecha_guion`, `estado` | `adoptar`; el resto intacto |

Códigos: C01 ID citado inexistente (error, frase) · C02 escena repetida o ancla repetida/ausente
(error, escena) · C06 intención ausente o fuera de `INTENCIONES` (error, frase) · C07 dígito en la
narración (error, frase) · C10 `[A`, `{`, `(pausa` o `**` en guion-lectura (error, escena) · C11
duración a 169 palabras/min (aviso, una por escena) · C12 frase factual sin respaldo (error, frase) ·
C13 puntaje descartado o frase del juez no encontrada (aviso, plan).

## Contracts

**Consumed** — ya existe, no lo reconstruyas:

| De | Interfaz | Garantía |
|---|---|---|
| `01` | `guionista` → `RAIZ_REPO`, `RUTA_CONFIG`, `RUTA_NARRATIVA`, `RUTA_VOZ_DIRIGIDA`, `__version__` | rutas derivadas de `__file__`; `"0.1.0"` |
| `01` | `expediente.leer_expediente(dir_episodio, ruta_narrativa=None)`, `parsear_afirmaciones(texto, origen)`, `ErrorExpediente` | lanza `ErrorExpediente` con mensaje claro |
| `01` | `config.cargar_config()`, `ErrorConfiguracion` | — |
| `01` | `plantillas.cargar_plantilla(nombre)`, `Plantilla.render(**valores)`, `esquema_de(modelo)` | `render` lanza `ErrorConfiguracion` si falta una variable |
| `01` | `llm.estructurado.Gateway(config, *, backend_forzado, modelo_forzado, ruta_trazas, backends, dormir)`, `.pedir(etapa, salida, sistema, mensaje, version_prompt, *, usar_cache=True)`, `.ruta_trazas`, `.ultima_respuesta` | valida contra el modelo, una reparación, `ErrorDefinitivo` si no |
| `01` | `llm.ErrorLLM`, `ErrorReintentable`, `ErrorDefinitivo`, `BackendFalso` (`.peticiones`) | — |
| `01` | `chequeos.errores`, `avisos`, `tabla_markdown`; `chequeos.plan.chequear_plan` | — |
| `01` | `etapas.formatear_afirmaciones`, `json_de`, `siguiente_version`, `palabras_objetivo`, `PALABRAS_POR_MINUTO` | — |
| `01` | `planear` escribe `historia/vN/biblia.json`, `escaleta.json`, `aperturas.json` (`{"aperturas": …, "seleccion": …}`) | — |
| `01` | `cli.main` mapea `ErrorExpediente`/`ErrorConfiguracion` → 2 y `ErrorLLM` → 4; opción global `--config` | — |

**Produced** — esto queda para el uso real y para futuros cambios:

| Export | Firma | Usado por |
|---|---|---|
| `guionista/intenciones.py` → `leer_intenciones(ruta=RUTA_VOZ_DIRIGIDA) -> frozenset[str]` | ast, sin importar | chequeos, escritura |
| `guionista/render.py` → `render_guion`, `render_lectura`, `render_locucion`, `contar_palabras` | ver E2-T2 | escribir |
| `guionista/parser.py` → `parsear_guion(texto) -> Guion`, `parsear_locucion(texto)` | ver E2-T2 | revisar, evaluar |
| `guionista/chequeos/guion.py` → `chequear_guion`, `revisar_archivo`, `informe_revision` | ver E2-T3 | revisar, escribir, evaluar |
| `guionista/jueces.py` → `juzgar_rubrica`, `juzgar_hechos`, `cita_valida` | ver E2-T4 | revisar, escribir, evaluar |
| `guionista/etapas/escritura.py` → `escribir(gateway, expediente, version, intenciones)` | ver E2-T5 | CLI |
| `guionista/adopcion.py` → `adoptar(dir_episodio, version, *, forzar=False, hoy=None)` | ver E2-T6 | CLI |
| `guionista/evaluacion.py` → `evaluar(config, gateway, backend, *, actualizar, ruta_casos=None) -> int` | ver E2-T7 | CLI |

## Conventions that bite in this area

- **Formatos congelados.** `guion.md`, `guion-lectura.md` y `guion-locucion.md` siguen exactamente el formato de los expedientes existentes (E2-T2 trae la forma literal). No inventes viñetas ni encabezados.
- **El motor escribe solo en `historia/vN/`.** Solo `adoptar` toca el expediente, y respalda antes.
- **Ep. 001 solo lectura; ep. 002 nunca exigido** (no está en Git). Las pruebas que lo usan lo hacen solo si existe, sin `skip`.
- **Copias completas de las respuestas falsas** en `tmp_path` cuando una prueba necesita respuestas propias.
- **No importes `voz_dirigida.py`**; `leer_intenciones` usa `ast`.
- **Commits con rutas explícitas**, nunca `git add -A`.
- **Si una tarea sale mal (antes de su Checkpoint), deshaz solo esa tarea, por nombre:** cada archivo *editado* de su lista **Files** con `git restore --source=guionista-paso-<NN-1> --staged --worktree -- <ruta>` (el tag de la tarea anterior; en `E2-T1`, `guionista-paso-07`), y cada archivo *nuevo* con `rm -f -- <ruta>`. Luego reintenta desde el principio de la tarea. **`git reset --hard` está prohibido**: borraría los cambios de Felipe sin commit. En `E2-T7`, `linea-base.json` es nuevo: se borra con `rm -f --`.
- **Formato:** si `ruff format --check` falla, `ruff format fabrica/guionista` es la autoridad.

Reglas completas: `CLAUDE.md`. Reglas por área: `.claude/rules/guionista-motor.md`,
`.claude/rules/guionista-pruebas.md`, `.claude/rules/expedientes.md`.

---

## Tasks

En el mismo orden que `tasks.json`. Ese orden es el orden de construcción.

### `E2-T1` — Escritura escena a escena con memoria

**Depends on:** `E1-T6` · **Priority:** p0 — metadato para recortes, no un orden

- `guionista/intenciones.py`: `leer_intenciones(ruta: Path = RUTA_VOZ_DIRIGIDA) -> frozenset[str]` — `ast.parse` del archivo; busca en el cuerpo del módulo la asignación a `INTENCIONES` cuyo valor es un `ast.Dict` y devuelve sus claves string (`ast.Constant`). No encontrada → `ErrorConfiguracion("no se encontró INTENCIONES en …")`. **Nunca importa el módulo.**
- `guionista/etapas/escritura.py`: `escribir_escenas(gateway, expediente, biblia, escaleta, apertura: str | None, intenciones) -> tuple[Guion, list[str]]` — por ficha k, plantilla `escena` (etapa `escena`) con: `biblia` (JSON), `ficha` (JSON), `memoria` (líneas `S01: <resumen>` de las escenas anteriores, o `— (es la primera escena)`), `hilos_abiertos` (`T01 — <descripción>` de los hilos abiertos en escenas < k y no cerrados en escenas < k, o `—`), `apertura` (el texto solo si k = 0; si no `—`), `afirmaciones` (`formatear_afirmaciones` de todas las del expediente: solo ID y redacción), `intenciones` (ordenadas, separadas por coma), `palabras_escena` (`round(palabras_objetivo(segundos) / n)`), `esquema` (`EscenaEscrita`). Fuerza `escena.id` = id de la ficha. Devuelve el `Guion` (`titulo` = `meta["titulo_trabajo"]`; `pregunta`, `promesa`, `antes`, `despues`, `transferencia`, `forma` de la biblia) y la lista de resúmenes.
- `tests/test_escritura.py`: plan y escenas de `tests/fixtures/respuestas/`; lee `BackendFalso.peticiones` para memoria, hilos, apertura y afirmaciones; reemplazo de id con un directorio propio; `leer_intenciones` sobre el `voz_dirigida.py` real **en un subproceso** con `sys.executable -I -c` que imprime si `numpy` quedó en `sys.modules` (debe imprimir `False`).

**Files**
- `fabrica/guionista/guionista/intenciones.py` — nuevo
- `fabrica/guionista/guionista/etapas/escritura.py` — nuevo
- `fabrica/guionista/tests/test_escritura.py` — nuevo

**Acceptance**

Copiados del arreglo `acceptance` de esta tarea en `tasks.json` — idénticos tras la normalización de énfasis de `agents/blueprint-writer.md` *Acceptance strings*. Cada uno lo decide un comando de abajo, en esta máquina, durante el build.

1. **WHEN** `escribir_escenas` corre con las respuestas falsas de `tests/fixtures/respuestas/` **THE SYSTEM SHALL** devolver un `Guion` con las escenas en el orden y con los ids de la escaleta (`S01` a `S04`) y la cabecera copiada de la biblia.
2. **WHEN** se arma el prompt de la escena k **THE SYSTEM SHALL** incluir los resúmenes de las escenas 1 a k−1 en orden, los hilos abiertos antes de k y aún sin cerrar, y la apertura elegida solo en la primera escena.
3. **WHEN** el prompt lista afirmaciones **THE SYSTEM SHALL** incluir solo el ID y la redacción (nunca fuentes ni estado), y marcar las ficciones con «(ficción: organiza, no prueba)».
4. **WHEN** el LLM devuelve una escena con un `id` distinto del de su ficha **THE SYSTEM SHALL** reemplazarlo por el id de la ficha.
5. **WHEN** `leer_intenciones` lee `fabrica/herramientas/voz_dirigida.py` con `ast` **THE SYSTEM SHALL** devolver un conjunto que contiene `apertura`, `informa`, `giro` y `cierre` sin importar ese módulo (`numpy` no aparece en `sys.modules` del subproceso de prueba).
6. **WHEN** la suite de pruebas, `ruff check` y `ruff format --check` corren sobre `fabrica/guionista` **THE SYSTEM SHALL** salir con 0 en los tres.

**Verify** — todos los comandos, en orden, desde la raíz del repo. Cada uno sale 0 cuando la tarea está bien.

```bash
.venv-guionista/bin/python -I -m pytest fabrica/guionista/tests -q
.venv-guionista/bin/ruff check fabrica/guionista
.venv-guionista/bin/ruff format --check fabrica/guionista
```

**Checkpoint**

```bash
git add fabrica/guionista/guionista/intenciones.py fabrica/guionista/guionista/etapas/escritura.py fabrica/guionista/tests/test_escritura.py
git commit -m "E2-T1: escritura escena a escena con memoria"
git tag guionista-paso-08
```

### `E2-T2` — Render y parser de los formatos del repo

**Depends on:** `E1-T2` · **Priority:** p0 — metadato para recortes, no un orden

- `guionista/render.py`:
  - `contar_palabras(texto) = len(texto.split())`.
  - `render_guion(guion, *, id_episodio, version, fecha: date, carpeta) -> str`, exactamente con esta forma (`version` es la etiqueta, p. ej. `guionista-v1`; `carpeta` es `historia/v1/`; listas vacías → `—` en la misma línea de la viñeta; escenas separadas por una línea `---` entre líneas vacías; la fecha en `DD-MM-AAAA`):

    ```markdown
    # Episodio 900 — ¿Por qué el pan de ayer está duro?

    **Guion guionista-v1 · 20-10-2026 · estado: `guion_en_revision`** (generado por el guionista 0.1.0 desde `historia/v1/`)

    - **Pregunta:** ¿Por qué el pan de ayer está duro si sigue húmedo por dentro?
    - **Promesa:** Entender qué le pasa al pan por dentro y poder predecir dónde conviene guardarlo.
    - **Transformación:**
      - **Antes:** «el pan se pone duro porque se seca»
      - **Después:** «el pan se pone duro porque el almidón se reordena; el frío lo acelera y el calor lo deshace por un rato»
    - **Transferencia:** Decidir dónde guardar el pan de mañana.
    - **Forma:** Error intuitivo

    **Convenciones:**
    - **Narración** es lo que se locuta.
    - **[A..]** son afirmaciones de `fuentes.md`.
    - **Anclas:** palabra de la narración → evento visual.

    ---

    ## S01 · La marraqueta de ayer

    **Narración**
    > Ayer era la reina de la mesa. Hoy, la marraqueta golpea el plato como una piedra.
    >
    > Lo raro es que por dentro sigue húmeda. Entonces, ¿se secó o no se secó?
    >
    > Ella, por supuesto, culpa al aire de la cocina.

    - **Afirmaciones:** —
    - **Intención:** Instalar el error del secado con complicidad.
    - **Acción visible:**
      1. Una marraqueta cae sobre un plato con un golpe seco.
      2. Primer plano de la miga todavía húmeda.
    - **Recursos:**
      - Generar: marraqueta y cocina de mañana.
    - **Sonido:**
      - Golpe seco de corteza; silencio antes de la pregunta.
    - **Anclas:** `piedra` → golpe seco sobre el plato · `húmeda` → la miga se abre en primer plano
    - **Enlace:** Si no es el agua, ¿qué cambió adentro?

    ---
    ```
  - `render_lectura(guion, *, version) -> str` — `# <título>`, línea vacía, `*Lectura corrida del guion guionista-v1: solo la narración, generada desde `guion.md`.*`, y por escena `### S01 · La marraqueta de ayer · 40 palabras` (número = `contar_palabras` de la narración) seguido de los párrafos separados por líneas vacías.
  - `render_locucion(guion, *, id_episodio, version) -> str` — `# Guion de locución guionista-v1: episodio 900`, una línea de explicación sin llaves, y por escena `## S01 · La marraqueta de ayer` seguido, sin líneas vacías, de una línea por bloque `{apertura} texto (pausa 0.6)`: intenciones unidas con `>` (bloque sin intenciones → `{informa}`; C06 ya lo reporta), pausa con `format(pausa, "g")`, sin `(pausa …)` si es nula. Escenas separadas por una línea vacía.
  - Todo archivo termina en salto de línea.
- `guionista/parser.py`:
  - `parsear_guion(texto) -> Guion` — título de `# Episodio … — <título>` (o la línea `# ` completa si no hay `—`); cabecera de `- **Pregunta:**`, `- **Promesa:**`, `  - **Antes:**`, `  - **Después:**` (sin `«»`), `- **Transferencia:**`, `- **Forma:**`; escenas solo en `^## (S\d{2}) · (.+)$` (cualquier otro `## ` cierra la escena y se ignora con su contenido); narración = líneas `>` tras `**Narración**`, un bloque por párrafo (una línea `>` vacía separa); viñetas de primer nivel `- **Etiqueta:**` con sus líneas sangradas de continuación; `Afirmaciones` → tokens `\b[A-Z]\d{2,3}\b` de la viñeta y su continuación, **excluidos** `S\d{2}`, en `bloques[0].afirmaciones`; `Anclas` → elementos separados por ` · ` de forma `` `palabra` `` con `→ evento` opcional; `Acción visible`, `Recursos` y `Sonido` → una entrada por línea de continuación (sin `1. ` ni `- `) o el texto de la misma línea.
  - `parsear_locucion(texto) -> list[tuple[str | None, list[str], str]]` — por cada línea que cumple `^\s*\{([\w>]+)\}\s*(.+)$` (la regex de `voz_dirigida.py`): escena en curso, intenciones, texto.
- `tests/test_render_parser.py`: el `Guion` desde `escena.json` y `biblia.json`; los tres formatos; ida y vuelta; el `guion.md` real del ep. 001; el del ep. 002 solo si existe en disco (sin `skip`).

**Files**
- `fabrica/guionista/guionista/render.py` — nuevo
- `fabrica/guionista/guionista/parser.py` — nuevo
- `fabrica/guionista/tests/test_render_parser.py` — nuevo

**Acceptance**

Copiados del arreglo `acceptance` de esta tarea en `tasks.json` — idénticos tras la normalización de énfasis de `agents/blueprint-writer.md` *Acceptance strings*.

1. **WHEN** `render_guion` dibuja el guion de las respuestas falsas **THE SYSTEM SHALL** producir encabezados como `## S01 · La marraqueta de ayer`, un bloque `**Narración**` con párrafos `> ` separados por una línea `>` sola, y las viñetas `- **Afirmaciones:**`, `- **Intención:**`, `- **Acción visible:**`, `- **Recursos:**`, `- **Sonido:**`, `- **Anclas:**` y `- **Enlace:**` en ese orden.
2. **WHEN** `render_lectura` lo dibuja **THE SYSTEM SHALL** producir encabezados como `### S01 · La marraqueta de ayer · 40 palabras`, con el número igual a las palabras separadas por espacios de la narración de la escena, seguidos solo de los párrafos narrados.
3. **WHEN** `render_locucion` lo dibuja **THE SYSTEM SHALL** producir bajo `## S01 · La marraqueta de ayer` una línea por bloque con la forma `{apertura} texto (pausa 0.6)`, uniendo intenciones con `>` y omitiendo `(pausa …)` cuando la pausa es nula.
4. **WHEN** `parsear_guion` lee la salida de `render_guion` **THE SYSTEM SHALL** devolver los mismos ids, títulos, textos de bloque, anclas y afirmaciones por escena.
5. **WHEN** `parsear_guion` lee `fabrica/episodios/001-arqueologos-del-futuro/guion.md` **THE SYSTEM SHALL** devolver una escena `S01` con título `La placa` cuyas afirmaciones incluyen `F01` y `C11`, e ignorar las secciones `##` que no son escenas.
6. **WHEN** la suite de pruebas, `ruff check` y `ruff format --check` corren sobre `fabrica/guionista` **THE SYSTEM SHALL** salir con 0 en los tres.

El «40» es el conteo de la narración de `S01` en `escena.json` (16 + 15 + 9 palabras separadas por
espacios); la prueba lo calcula con `contar_palabras`.

**Verify**

```bash
.venv-guionista/bin/python -I -m pytest fabrica/guionista/tests -q
.venv-guionista/bin/ruff check fabrica/guionista
.venv-guionista/bin/ruff format --check fabrica/guionista
```

**Checkpoint**

```bash
git add fabrica/guionista/guionista/render.py fabrica/guionista/guionista/parser.py fabrica/guionista/tests/test_render_parser.py
git commit -m "E2-T2: render y parser de los formatos del repo"
git tag guionista-paso-09
```

### `E2-T3` — Chequeos de guion y revisar --sin-jueces

**Depends on:** `E1-T5`, `E2-T1`, `E2-T2` · **Priority:** p0 — metadato para recortes, no un orden

- `guionista/chequeos/guion.py` (puras salvo `revisar_archivo`):
  - `c01_citas(guion, ids_validos)` — por bloque, cada ID de `afirmaciones` ausente de `ids_validos` → error `frase` con escena y bloque.
  - `c02_escenas_y_anclas(guion)` — id de escena repetido → error; por escena, palabra de ancla repetida (sin distinguir mayúsculas) o ausente de `narracion()` (subcadena, sin distinguir mayúsculas) → error `escena`.
  - `c06_intenciones(guion, validas, *, exigir=True)` — bloque sin intenciones (si `exigir`) o con una fuera de `validas` → error `frase`; `c06_locucion(texto, validas)` — lo mismo sobre `parsear_locucion`.
  - `c07_digitos(guion)` — texto de bloque con `\d` → error `frase` que cita los dígitos.
  - `c10_lectura(texto)` — por sección `### Sxx`, si contiene `[A`, `{`, `(pausa` o `**` → error `escena`.
  - `c11_duracion(guion)` — un aviso por escena: `N palabras ≈ M s a 169 palabras/min (informativo)`.
  - `chequear_guion(guion, ids_validos, intenciones, *, lectura=None, locucion=None, exigir_intenciones=True)` — en orden de código.
  - `revisar_archivo(ruta_guion, ruta_fuentes, intenciones) -> (Guion, list[Violacion])` — parsea guion y afirmaciones; C01, C02, C07, C11 y C06 con `exigir=False`; C10 sobre `guion-lectura.md` junto al guion si existe; C06 sobre `guion-locucion.md` junto al guion o `locucion/guion-locucion.md` si existe.
  - `informe_revision(ruta, guion, violaciones, puntajes=None, *, con_jueces=False) -> str` — `# Revisión de <ruta>`, `Errores: E · Avisos: A · Duración estimada: M min S s (169 palabras/min, informativo)`, `tabla_markdown`, y desde `E2-T4` la sección `## Puntajes`.
- `guionista/cli.py`: `revisar RUTA_GUION --fuentes RUTA [--backend] [--modelo] [--sin-jueces]`; con `--sin-jueces` imprime el informe y sale 3 si hay errores, si no 0. Sin `--sin-jueces`: `ErrorConfiguracion("revisar sin --sin-jueces necesita los jueces del paso 11")` → 2 (esta rama no se prueba; `E2-T4` la reemplaza).
- `tests/test_chequeos_guion.py`: un caso por código con guiones mínimos; el guion de las respuestas falsas sin errores; `revisar --sin-jueces` por CLI sobre el ep. 001 (0 o 3, con `S01` en la salida) y sobre un guion propio con un dígito (3, `C07`).

**Files**
- `fabrica/guionista/guionista/chequeos/guion.py` — nuevo
- `fabrica/guionista/guionista/cli.py` — edición: subcomando `revisar`
- `fabrica/guionista/tests/test_chequeos_guion.py` — nuevo

**Acceptance**

Copiados del arreglo `acceptance` de esta tarea en `tasks.json` — idénticos tras la normalización de énfasis de `agents/blueprint-writer.md` *Acceptance strings*.

1. **WHEN** un bloque cita `A99`, que no está en `fuentes.md` **THE SYSTEM SHALL** devolver `C01` con severidad `error` y alcance `frase`, con la escena y el bloque.
2. **WHEN** una escena repite un ancla, tiene un ancla cuya palabra no aparece en su narración o repite el id de otra escena **THE SYSTEM SHALL** devolver `C02` con severidad `error` y alcance `escena`.
3. **WHEN** un bloque no tiene intención o usa una que no es clave de `INTENCIONES` **THE SYSTEM SHALL** devolver `C06` con severidad `error`; **WHEN** la narración contiene un dígito **THE SYSTEM SHALL** devolver `C07` con severidad `error`.
4. **WHEN** un texto de guion-lectura contiene `[A`, `{`, `(pausa` o `**` **THE SYSTEM SHALL** devolver `C10` con severidad `error`, y cada escena **SHALL** recibir un `C11` con severidad `aviso` con sus palabras y segundos a 169 palabras por minuto.
5. **WHEN** `revisar fabrica/episodios/001-arqueologos-del-futuro/guion.md --fuentes fabrica/episodios/001-arqueologos-del-futuro/fuentes.md --sin-jueces` corre **THE SYSTEM SHALL** imprimir un informe que nombra `S01` y salir con 0 o con 3.
6. **WHEN** la suite de pruebas, `ruff check` y `ruff format --check` corren sobre `fabrica/guionista` **THE SYSTEM SHALL** salir con 0 en los tres.

**Verify**

```bash
.venv-guionista/bin/python -I -m pytest fabrica/guionista/tests -q
salida="$(mktemp)" && status=0 && { .venv-guionista/bin/python -I -m guionista revisar fabrica/episodios/001-arqueologos-del-futuro/guion.md --fuentes fabrica/episodios/001-arqueologos-del-futuro/fuentes.md --sin-jueces > "$salida" || status=$?; } && { test "$status" -eq 0 || test "$status" -eq 3; } && grep -q 'S01' "$salida"
.venv-guionista/bin/ruff check fabrica/guionista
.venv-guionista/bin/ruff format --check fabrica/guionista
```

La segunda línea acepta exactamente 0 (sin errores) o 3 (violaciones reales del ep. 001, como sus
dígitos); un 2 o un 4 la hacen fallar.

**Checkpoint**

```bash
git add fabrica/guionista/guionista/chequeos/guion.py fabrica/guionista/guionista/cli.py fabrica/guionista/tests/test_chequeos_guion.py
git commit -m "E2-T3: chequeos de guion y revisar --sin-jueces"
git tag guionista-paso-10
```

### `E2-T4` — Jueces con citas verificadas y juez de hechos

**Depends on:** `E1-T4`, `E2-T3` · **Priority:** p0 — metadato para recortes, no un orden

- `guionista/jueces.py`: `normalizar(texto) = " ".join(texto.split())`; `texto_para_jueces(guion)` (por escena `## S01 · título` y su narración); `cita_valida(cita, guion)` (normalizada, no vacía, subcadena de la narración completa normalizada); `juzgar_rubrica(gateway, guion, biblia | None) -> (list[Puntaje], list[Violacion])` — plantilla `juez-rubrica`, etapa `juez_rubrica`, `criterios = ", ".join(CRITERIOS)`, `biblia` = JSON o `no disponible`; si alguna cita es inválida, **una** segunda petición con el mensaje + la lista `criterio: «cita»` de las inválidas; por criterio, el primer puntaje con cita válida (de la segunda respuesta, si no de la primera); el resto → `C13` aviso «puntaje de X descartado: la cita no aparece en el guion»; criterio sin puntaje → `C13` aviso «el juez no puntuó X». `juzgar_hechos(gateway, guion, afirmaciones) -> list[Violacion]` — plantilla `juez-hechos`, etapa `juez_hechos`; frase normalizada dentro de la narración normalizada de su escena → `C12` error `frase` (bloque = el primero que la contiene; detalle `«frase»: motivo`); si no → `C13` aviso.
- `guionista/cli.py`: `revisar` sin `--sin-jueces` crea un `Gateway` (`--backend`, `--modelo`), corre `juzgar_hechos` y `juzgar_rubrica` (biblia `None`) y agrega `## Puntajes` (tabla `| Criterio | Valor | Cita | Justificación |`); con `--sin-jueces`, `## Puntajes` dice `No se corrieron jueces (--sin-jueces).`
- `tests/test_jueces.py`: guion de las respuestas falsas + `juez_rubrica.json` → 10 puntajes; directorio propio con una cita alterada en ambas respuestas → 9 puntajes y un `C13`; `juez_hechos` con una frase presente → `C12`; con una ausente → `C13`; `revisar --backend falso` por CLI sobre el ep. 001.

**Files**
- `fabrica/guionista/guionista/jueces.py` — nuevo
- `fabrica/guionista/guionista/cli.py` — edición: `revisar` con jueces
- `fabrica/guionista/tests/test_jueces.py` — nuevo

**Acceptance**

Copiados del arreglo `acceptance` de esta tarea en `tasks.json` — idénticos tras la normalización de énfasis de `agents/blueprint-writer.md` *Acceptance strings*.

1. **WHEN** el juez de rúbrica devuelve un puntaje cuya `cita` no es subcadena de la narración (con espacios normalizados) **THE SYSTEM SHALL** repetir la petición una vez y, si sigue inválida, descartar ese puntaje y agregar un `C13` con severidad `aviso`.
2. **WHEN** el juez de rúbrica devuelve citas válidas para los 10 criterios **THE SYSTEM SHALL** conservar los 10 puntajes (respuesta falsa `juez_rubrica.json` contra las escenas de `escena.json`).
3. **WHEN** el juez de hechos lista una frase que aparece en la escena indicada **THE SYSTEM SHALL** devolver `C12` con severidad `error` y alcance `frase`; **WHEN** la frase no aparece en esa escena **THE SYSTEM SHALL** devolver un `C13` con severidad `aviso` en su lugar.
4. **WHEN** `revisar fabrica/episodios/001-arqueologos-del-futuro/guion.md --fuentes fabrica/episodios/001-arqueologos-del-futuro/fuentes.md --backend falso` corre **THE SYSTEM SHALL** imprimir los hallazgos determinísticos y una sección `## Puntajes`, y salir con 0 o con 3.
5. **WHEN** la suite de pruebas, `ruff check` y `ruff format --check` corren sobre `fabrica/guionista` **THE SYSTEM SHALL** salir con 0 en los tres.

**Verify**

```bash
.venv-guionista/bin/python -I -m pytest fabrica/guionista/tests -q
salida="$(mktemp)" && status=0 && { .venv-guionista/bin/python -I -m guionista revisar fabrica/episodios/001-arqueologos-del-futuro/guion.md --fuentes fabrica/episodios/001-arqueologos-del-futuro/fuentes.md --backend falso > "$salida" || status=$?; } && { test "$status" -eq 0 || test "$status" -eq 3; } && grep -qx '## Puntajes' "$salida"
.venv-guionista/bin/ruff check fabrica/guionista
.venv-guionista/bin/ruff format --check fabrica/guionista
```

**Checkpoint**

```bash
git add fabrica/guionista/guionista/jueces.py fabrica/guionista/guionista/cli.py fabrica/guionista/tests/test_jueces.py
git commit -m "E2-T4: jueces con citas verificadas y juez de hechos"
git tag guionista-paso-11
```

### `E2-T5` — Reparación localizada y escribir

**Depends on:** `E1-T7`, `E2-T1`, `E2-T4` · **Priority:** p0 — metadato para recortes, no un orden

- `guionista/reparacion.py` — plantilla `reparar` con:
  - `reparar_bloque(gateway, guion, escena_id, indice, violaciones, afirmaciones) -> Guion` (etapa `reparar_bloque`, instrucción «Devuelve un único bloque corregido con sus intenciones, su texto, sus afirmaciones y su pausa.», `contexto` = narración de la escena + afirmaciones, `original` = el `Bloque`, salida `Bloque`) — reemplaza **solo** ese bloque.
  - `reparar_escena(gateway, guion, biblia, ficha, violaciones, afirmaciones, intenciones) -> tuple[Guion, str]` (etapa `reparar_escena`, instrucción «Devuelve la escena completa reescrita y su resumen; conserva el id y el título.»; `contexto` = biblia JSON + ficha JSON + afirmaciones permitidas (`formatear_afirmaciones`); `original` = el JSON de la `EscenaGuion`; salida `EscenaEscrita`).
  - `reparar_ficha(gateway, escaleta, ficha_id, violaciones) -> FichaEscena` (etapa `reparar_ficha`, instrucción «Devuelve la ficha corregida de esta escena; conserva el id.»; `contexto` = escaleta JSON; `original` = el JSON de la ficha; salida `FichaEscena`).
  - `reparar_ronda(gateway, guion, escaleta, biblia, expediente, violaciones, intenciones) -> Guion` — errores `plan` con escena → `reparar_ficha` y luego `reparar_escena`; `escena` → `reparar_escena`; `frase` con bloque → `reparar_bloque`, salvo en escenas ya reescritas en esta ronda. Un error sin escena ni bloque queda en el informe.
- `guionista/etapas/escritura.py` — agrega `escribir(gateway, expediente, version, intenciones) -> (Path, list[Violacion], list[Puntaje])`: valida `^v\d+$` y que existan `historia/<version>/biblia.json` y `escaleta.json` (si no → `ErrorExpediente`); lee `aperturas.json` si existe (apertura = la del `tipo` de `seleccion.apertura`); `gateway.ruta_trazas = …/trazas.jsonl`; `escribir_escenas`; hasta 3 evaluaciones y 2 rondas: `chequear_guion` (con `lectura=render_lectura(guion, version=f"guionista-{version}")`, `exigir_intenciones=True`) + `juzgar_hechos`, y `reparar_ronda` si hay errores y quedan rondas; al final `juzgar_rubrica`; escribe `guion.md`, `guion-lectura.md`, `guion-locucion.md` (etiqueta `guionista-<version>`, fecha de hoy), `guion.json` e `informe.md` (`# Informe de escritura <version>`, `Errores: E · Avisos: A · Rondas de reparación: R · Duración estimada: M min S s · Costo: X USD` — suma de `costo_usd` de `trazas.jsonl`, `sin dato` si todos son nulos —, `## Violaciones` con `tabla_markdown` y `## Puntajes`).
- `guionista/cli.py`: `escribir DIR_EPISODIO --version vN [--backend] [--modelo] [--narrativa]` → imprime `guion: <ruta de guion.md>` y `errores: E · avisos: A · puntajes: P`; exit 3 si hay errores.
- `tests/test_escribir.py`: copia completa de `tests/fixtures/respuestas/`; flujo limpio con hash de todo archivo fuera de `historia/`; `escena.json` propio con un dígito en el bloque 1 de `S02` + `reparar_bloque.json` corregido → solo cambia ese bloque; ancla ausente en `S03` + `reparar_escena.json` que no la arregla → `informe.md` con `C02` y exit 3; `--version v9` → exit 2.

**Files**
- `fabrica/guionista/guionista/reparacion.py` — nuevo
- `fabrica/guionista/guionista/etapas/escritura.py` — edición: agrega `escribir`
- `fabrica/guionista/guionista/cli.py` — edición: subcomando `escribir`
- `fabrica/guionista/tests/test_escribir.py` — nuevo

**Acceptance**

Copiados del arreglo `acceptance` de esta tarea en `tasks.json` — idénticos tras la normalización de énfasis de `agents/blueprint-writer.md` *Acceptance strings*.

1. **WHEN** `planear` y luego `escribir --version v1 --backend falso` corren sobre una copia de `episodio-prueba` **THE SYSTEM SHALL** escribir `guion.md`, `guion-lectura.md`, `guion-locucion.md`, `guion.json` e `informe.md` en `historia/v1/`, salir con 0 y dejar idéntico byte a byte todo archivo fuera de `historia/`.
2. **WHEN** un bloque escrito contiene un dígito (`C07`, alcance `frase`) **THE SYSTEM SHALL** reemplazar solo ese bloque con la respuesta de `reparar_bloque` y dejar idénticos los demás bloques.
3. **WHEN** una escena tiene un error `C02` **THE SYSTEM SHALL** reescribir esa escena con `reparar_escena`; **WHEN** quedan errores tras dos rondas **THE SYSTEM SHALL** listarlos en `informe.md` y salir con 3.
4. **WHEN** `escribir` termina **THE SYSTEM SHALL** incluir en `informe.md` los puntajes, las violaciones restantes, la duración estimada y la suma de `costo_usd` de `trazas.jsonl`.
5. **WHEN** `--version v9` no existe en `historia/` **THE SYSTEM SHALL** salir con 2 e imprimir en stderr una línea que empieza con `error:`.
6. **WHEN** la suite de pruebas, `ruff check` y `ruff format --check` corren sobre `fabrica/guionista` **THE SYSTEM SHALL** salir con 0 en los tres.

**Verify**

```bash
.venv-guionista/bin/python -I -m pytest fabrica/guionista/tests -q
d="$(mktemp -d)" && cp -R fabrica/guionista/tests/fixtures/episodio-prueba "$d/ep" && .venv-guionista/bin/python -I -m guionista planear "$d/ep" --backend falso --narrativa "$d/ep/narrativa.md" && .venv-guionista/bin/python -I -m guionista escribir "$d/ep" --version v1 --backend falso --narrativa "$d/ep/narrativa.md" && grep -q '^## S01 · ' "$d/ep/historia/v1/guion.md" && grep -qE '^### S01 · .+ · [0-9]+ palabras$' "$d/ep/historia/v1/guion-lectura.md" && grep -qE '^\{[a-z>]+\} ' "$d/ep/historia/v1/guion-locucion.md" && .venv-guionista/bin/python -I -m guionista revisar "$d/ep/historia/v1/guion.md" --fuentes "$d/ep/fuentes.md" --sin-jueces > /dev/null
.venv-guionista/bin/ruff check fabrica/guionista
.venv-guionista/bin/ruff format --check fabrica/guionista
```

**Checkpoint**

```bash
git add fabrica/guionista/guionista/reparacion.py fabrica/guionista/guionista/etapas/escritura.py fabrica/guionista/guionista/cli.py fabrica/guionista/tests/test_escribir.py
git commit -m "E2-T5: reparación localizada y escribir"
git tag guionista-paso-12
```

### `E2-T6` — adoptar

**Depends on:** `E2-T5` · **Priority:** p0 — metadato para recortes, no un orden

- `guionista/adopcion.py`: `ESTADOS_PERMITIDOS = ("investigacion", "listo_para_borrador", "guion_en_revision")`; `ErrorAdopcion(Exception)`; `adoptar(dir_episodio, version, *, forzar=False, hoy: date | None = None) -> list[str]`:
  1. Comprueba **todo antes de escribir nada**: `^v\d+$`; existen `historia/<version>/guion.md`, `guion-lectura.md` y `guion-locucion.md`; `episodio.json` es un objeto JSON; `estado` ∈ `ESTADOS_PERMITIDOS` o `forzar`. Cualquier falla → `ErrorAdopcion` sin tocar archivos.
  2. Destinos: `<dir>/<meta["guion"] o "guion.md">`, `<dir>/<meta["guion_lectura"] o "guion-lectura.md">`, `<dir>/locucion/guion-locucion.md` (crea `locucion/`).
  3. Respalda cada destino existente con `shutil.copy2` como `<stem>.anterior-<AAAA-MM-DD>.md` en la misma carpeta (si existe, `-2`, `-3`…), luego copia la versión nueva.
  4. `episodio.json`: `version_guion` = `guionista-<version>`, `fecha_guion` = `hoy.isoformat()`, `estado` = `guion_en_revision` (las claves existentes conservan su posición; las ausentes se agregan al final); escribe `json.dumps(meta, ensure_ascii=False, indent=1)` + `"\n"` solo si el original terminaba en salto de línea.
  5. Devuelve una línea por acción (`respaldo: …`, `copiado: …`, `episodio.json: estado guion_en_revision`).
- `guionista/cli.py`: `adoptar DIR_EPISODIO VERSION [--forzar]`; `ErrorAdopcion` → `error: …` y 2.
- `tests/test_adoptar.py`: sobre `episodio_prueba` (copia en `tmp_path`) con `planear` + `escribir` por la API y un `guion.md` previo creado en la prueba: respaldo, copias, claves en el mismo orden y valores intactos salvo los tres, formato (`json.dumps(…, ensure_ascii=False, indent=1)` igual al texto escrito); `estado` `produccion_cerrada` sin `--forzar` → 2 y hash de todos los archivos sin cambios; versión incompleta → 2. **Nunca** sobre un expediente real.

**Files**
- `fabrica/guionista/guionista/adopcion.py` — nuevo
- `fabrica/guionista/guionista/cli.py` — edición: subcomando `adoptar`
- `fabrica/guionista/tests/test_adoptar.py` — nuevo

**Acceptance**

Copiados del arreglo `acceptance` de esta tarea en `tasks.json` — idénticos tras la normalización de énfasis de `agents/blueprint-writer.md` *Acceptance strings*.

1. **WHEN** `adoptar` corre sobre una copia de `episodio-prueba` con `v1` ya escrita **THE SYSTEM SHALL** copiar `guion.md` y `guion-lectura.md` a la carpeta del episodio y `guion-locucion.md` a `locucion/`, respaldando cada archivo previo con el sufijo `.anterior-AAAA-MM-DD.md` (por ejemplo `guion.anterior-2026-10-20.md`).
2. **WHEN** actualiza `episodio.json` **THE SYSTEM SHALL** dejar `version_guion` en `guionista-v1`, `fecha_guion` en la fecha de hoy `AAAA-MM-DD` y `estado` en `guion_en_revision`, conservando todas las demás claves, sus valores y su orden, con indentación de un espacio y caracteres no ASCII sin escapar.
3. **WHEN** el `estado` del episodio no es `investigacion`, `listo_para_borrador` ni `guion_en_revision` y falta `--forzar` **THE SYSTEM SHALL** salir con 2 sin cambiar ningún archivo.
4. **WHEN** a `historia/v1/` le falta alguno de los tres archivos de guion **THE SYSTEM SHALL** salir con 2 sin cambiar ningún archivo.
5. **WHEN** la suite de pruebas, `ruff check` y `ruff format --check` corren sobre `fabrica/guionista` **THE SYSTEM SHALL** salir con 0 en los tres.

**Verify**

```bash
.venv-guionista/bin/python -I -m pytest fabrica/guionista/tests -q
d="$(mktemp -d)" && cp -R fabrica/guionista/tests/fixtures/episodio-prueba "$d/ep" && .venv-guionista/bin/python -I -m guionista planear "$d/ep" --backend falso --narrativa "$d/ep/narrativa.md" && .venv-guionista/bin/python -I -m guionista escribir "$d/ep" --version v1 --backend falso --narrativa "$d/ep/narrativa.md" && .venv-guionista/bin/python -I -m guionista adoptar "$d/ep" v1 && grep -q '"estado": "guion_en_revision"' "$d/ep/episodio.json" && grep -q '"version_guion": "guionista-v1"' "$d/ep/episodio.json" && test -f "$d/ep/locucion/guion-locucion.md"
.venv-guionista/bin/ruff check fabrica/guionista
.venv-guionista/bin/ruff format --check fabrica/guionista
```

**Checkpoint**

```bash
git add fabrica/guionista/guionista/adopcion.py fabrica/guionista/guionista/cli.py fabrica/guionista/tests/test_adoptar.py
git commit -m "E2-T6: adoptar"
git tag guionista-paso-13
```

### `E2-T7` — evaluar, casos y línea base

**Depends on:** `E2-T4` · **Priority:** p1 — metadato para recortes, no un orden

- `fabrica/guionista/evals/casos.toml`, exactamente:

  ```toml
  # Casos de evaluación del guionista: expedientes REALES (no copias) y commiteados, para que la
  # línea base sea la misma en cualquier clon. Un caso cuyo guion no existe en disco se omite con
  # aviso. El ep. 002 no está en Git: agregarlo aquí es opcional, local y volátil (blueprint §20.2).

  [[casos]]
  nombre = "001-arqueologos-del-futuro"
  guion = "fabrica/episodios/001-arqueologos-del-futuro/guion.md"
  fuentes = "fabrica/episodios/001-arqueologos-del-futuro/fuentes.md"
  ```

  La línea base se genera solo con este caso commiteado: no agregues el 002 en este paso.
- `guionista/evaluacion.py`: `cargar_casos(ruta, raiz)`; `medir(gateway, caso, intenciones) -> dict` = `revisar_archivo` + `juzgar_hechos` + `juzgar_rubrica` → `{"errores": {código: n}, "puntajes": {criterio: valor}}`; `comparar(base, actual, tolerancia) -> list[str]` (regresión si sube el conteo de un código, o si un puntaje de la base baja más que `tolerancia` o desaparece); `evaluar(config, gateway, backend, *, actualizar, ruta_casos=None) -> int`: por caso imprime `caso <nombre>: …` u `omitido <nombre>: no existe <ruta>`; con `actualizar` escribe la línea base (clave = el valor de `--backend`, o `claude-code` si no se pasa `--backend` (el backend por defecto de las etapas en `guionista.toml`); la misma regla elige la clave que se compara; reemplaza solo los casos medidos; `json.dumps(…, ensure_ascii=False, indent=1, sort_keys=True)` + `"\n"`) y sale 0; sin `actualizar`, sin base para ese backend → `ErrorConfiguracion` (2); con regresiones imprime `regresión <caso>: …` por cada una y `evaluación: N regresiones` y sale 1; si no, `evaluación: sin regresiones` y 0.
- `guionista/cli.py`: `evaluar [--casos] [--backend] [--modelo] [--actualizar-linea-base]` (por defecto, rutas de `[evaluacion]` en `guionista.toml`).
- Genera la línea base y déjala en disco para commitearla: `.venv-guionista/bin/python -I -m guionista evaluar --backend falso --actualizar-linea-base` (exit 0).
- `tests/test_evaluar.py`: todo en `tmp_path` (casos y base propios): sin base → 2; base generada y repetida → 0; base con menos errores que la medición → 1 nombrando el código; un caso inexistente → línea `omitido` y 0.

**Files**
- `fabrica/guionista/guionista/evaluacion.py` — nuevo
- `fabrica/guionista/guionista/cli.py` — edición: subcomando `evaluar`
- `fabrica/guionista/evals/casos.toml` — nuevo
- `fabrica/guionista/evals/linea-base.json` — nuevo (generado)
- `fabrica/guionista/tests/test_evaluar.py` — nuevo

**Acceptance**

Copiados del arreglo `acceptance` de esta tarea en `tasks.json` — idénticos tras la normalización de énfasis de `agents/blueprint-writer.md` *Acceptance strings*.

1. **WHEN** `evaluar --backend falso --actualizar-linea-base` corre **THE SYSTEM SHALL** escribir `fabrica/guionista/evals/linea-base.json` con, bajo la clave `falso`, los conteos de errores por código y los puntajes por criterio de cada caso existente, y salir con 0.
2. **WHEN** `evaluar --backend falso` corre justo después **THE SYSTEM SHALL** imprimir `evaluación: sin regresiones` y salir con 0.
3. **WHEN** los errores de un código aumentan respecto de la línea base, o un puntaje baja más que `tolerancia` (0.3 en `guionista.toml`) **THE SYSTEM SHALL** salir con 1 nombrando el caso y el código o criterio.
4. **WHEN** el guion de un caso no existe **THE SYSTEM SHALL** imprimir una línea que empieza con `omitido` sin contarlo como regresión; **WHEN** no hay línea base para el backend **THE SYSTEM SHALL** salir con 2.
5. **WHEN** la suite de pruebas, `ruff check` y `ruff format --check` corren sobre `fabrica/guionista` **THE SYSTEM SHALL** salir con 0 en los tres.

**Verify**

```bash
.venv-guionista/bin/python -I -m pytest fabrica/guionista/tests -q
test -f fabrica/guionista/evals/linea-base.json
grep -q '"falso"' fabrica/guionista/evals/linea-base.json
.venv-guionista/bin/python -I -m guionista evaluar --backend falso | grep -qx 'evaluación: sin regresiones'
.venv-guionista/bin/ruff check fabrica/guionista
.venv-guionista/bin/ruff format --check fabrica/guionista
```

**Checkpoint**

```bash
git add fabrica/guionista/guionista/evaluacion.py fabrica/guionista/guionista/cli.py fabrica/guionista/evals/casos.toml fabrica/guionista/evals/linea-base.json fabrica/guionista/tests/test_evaluar.py
git commit -m "E2-T7: evaluar, casos y línea base"
git tag guionista-paso-14
```

### `E2-T8` — Integración con las skills y diagnóstico real

**Depends on:** `E2-T6`, `E2-T7` · **Priority:** p1 — metadato para recortes, no un orden

Precondición: `git diff --quiet HEAD -- .claude/skills/episodio/SKILL.md` debe salir 0 (cambios sin commit, en el árbol o en el índice). Si sale 1, Felipe
tiene cambios sin commit en ese archivo: **detente y repórtalo** («commitea o descarta tus cambios en
`.claude/skills/episodio/SKILL.md` y vuelve a pedir este paso»); no edites ni commitees nada.

1. En `.claude/skills/episodio/SKILL.md`, al **final** de la sección `## Historia y guion` (justo antes de la línea `## Entregables y estados`, con una línea vacía antes y otra después), **agrega** este párrafo sin borrar ni cambiar ninguna línea existente:

   ```markdown
   **Motor guionista.** Para escribir o reescribir el guion de un expediente ya investigado, usa la skill `guionista`: `.venv-guionista/bin/python -I -m guionista planear "$EP"` crea la biblia, los hitos, la escaleta y las aperturas en `historia/vN/`; después de revisarlos con Felipe, `escribir` produce `guion.md`, `guion-lectura.md` y `guion-locucion.md` con chequeos y jueces, y `adoptar` los pasa al expediente. Los criterios de esta sección siguen siendo la referencia: el motor lee `references/narrativa.md` en cada corrida. `revisar` sirve también para guiones escritos a mano.
   ```
2. `.claude/skills/guionista/SKILL.md` ya está en disco desde el Bootstrap: no lo reescribas; esta tarea lo commitea.
3. Corre el diagnóstico real (`claude` en el PATH con la sesión iniciada; si falla por sesión o red, detente y repórtalo: no es un defecto del código).

**Files**
- `.claude/skills/episodio/SKILL.md` — edición: agrega un párrafo, no borra nada
- `.claude/skills/guionista/SKILL.md` — existe (workspace/): solo se commitea

**Acceptance**

Copiados del arreglo `acceptance` de esta tarea en `tasks.json` — idénticos tras la normalización de énfasis de `agents/blueprint-writer.md` *Acceptance strings*.

1. **WHEN** se lee `.claude/skills/episodio/SKILL.md` después de este paso **THE SYSTEM SHALL** contener en su sección «Historia y guion» un párrafo que apunta a la skill `guionista` y al comando `.venv-guionista/bin/python -I -m guionista planear`, sin haber borrado ninguna línea (`git diff --numstat` del archivo reporta 0 líneas borradas).
2. **WHEN** `.venv-guionista/bin/python -I -m guionista diagnostico --backend claude-code` corre en esta máquina con la sesión de Claude Code iniciada **THE SYSTEM SHALL** imprimir una línea que empieza con `diagnostico: ok` y salir con 0.
3. **WHEN** la suite de pruebas, `ruff check` y `ruff format --check` corren sobre `fabrica/guionista` **THE SYSTEM SHALL** salir con 0 en los tres.

**Verify**

```bash
grep -qF '.venv-guionista/bin/python -I -m guionista planear' .claude/skills/episodio/SKILL.md
test "$(git diff --numstat HEAD -- .claude/skills/episodio/SKILL.md | cut -f2)" = 0
.venv-guionista/bin/python -I -m guionista diagnostico --backend claude-code | grep -q '^diagnostico: ok'
.venv-guionista/bin/python -I -m pytest fabrica/guionista/tests -q
.venv-guionista/bin/ruff check fabrica/guionista
.venv-guionista/bin/ruff format --check fabrica/guionista
```

**Checkpoint**

```bash
git add .claude/skills/episodio/SKILL.md .claude/skills/guionista/SKILL.md
git commit -m "E2-T8: integración con las skills y diagnóstico real"
git tag guionista-paso-15
git ls-files --error-unmatch .claude/skills/guionista/SKILL.md   # expect: exit 0 — la skill del Bootstrap quedó commiteada
test "$(git diff --numstat HEAD~1 HEAD -- .claude/skills/episodio/SKILL.md | cut -f2)" = 0   # expect: exit 0 — el commit solo agregó líneas
```

---

## Epic acceptance

El epic termina cuando cada tarea está `done` **y**:

1. **WHEN** `planear`, `escribir --version v1` y `adoptar` corren con `--backend falso` sobre una copia de `episodio-prueba` **THE SYSTEM SHALL** salir con 0 en los tres y dejar `estado: "guion_en_revision"` en el `episodio.json` de la copia.
2. **WHEN** `revisar` corre sobre el `guion.md` real del ep. 001 con `--backend falso` **THE SYSTEM SHALL** salir con 0 o con 3, nunca con 2 ni 4.

```bash
.venv-guionista/bin/python -I -m pytest fabrica/guionista/tests -q && .venv-guionista/bin/ruff check fabrica/guionista && .venv-guionista/bin/ruff format --check fabrica/guionista
d="$(mktemp -d)" && cp -R fabrica/guionista/tests/fixtures/episodio-prueba "$d/ep" && .venv-guionista/bin/python -I -m guionista planear "$d/ep" --backend falso --narrativa "$d/ep/narrativa.md" && .venv-guionista/bin/python -I -m guionista escribir "$d/ep" --version v1 --backend falso --narrativa "$d/ep/narrativa.md" && .venv-guionista/bin/python -I -m guionista adoptar "$d/ep" v1 && grep -q '"estado": "guion_en_revision"' "$d/ep/episodio.json"
status=0; .venv-guionista/bin/python -I -m guionista revisar fabrica/episodios/001-arqueologos-del-futuro/guion.md --fuentes fabrica/episodios/001-arqueologos-del-futuro/fuentes.md --backend falso > /dev/null || status=$?; test "$status" -eq 0 || test "$status" -eq 3
.venv-guionista/bin/python -I -m guionista evaluar --backend falso | grep -qx 'evaluación: sin regresiones'
```

## Pitfalls

- **Romper los formatos congelados.** La forma literal de `guion.md` está en `E2-T2`; las herramientas de locución y producción la leen. Una viñeta renombrada es un defecto aunque «se vea mejor».
- **Asertar que el ep. 001 está limpio.** Tiene violaciones reales (por ejemplo dígitos como `1962`); los gates aceptan 0 o 3 y comprueban que el informe existe.
- **Tratar `S05` como una cita.** El ep. 001 nombra escenas dentro de la viñeta de afirmaciones; el parser excluye `S\d{2}`.
- **Repetir la petición del juez infinitamente.** Una sola repetición; lo que siga inválido se descarta con `C13`.
- **Adoptar sobre un expediente real en una prueba.** Siempre una copia en `tmp_path` o en `mktemp -d`.
- **Escribir el párrafo de la skill `episodio` reescribiendo la sección.** Solo se agrega; el `Verify` (sobre la edición) y el Checkpoint (sobre el commit) verifican 0 líneas borradas.

## Before moving on

- [ ] Cada tarea de este epic está `done` en `tasks.json` — ninguna queda `in_progress`.
- [ ] Pasó cada comando `verify` de cada tarea, no solo el primero.
- [ ] Ningún comando `verify` se editó ni se saltó.
- [ ] **Cada tarea tiene su tag** (`guionista-paso-08` … `guionista-paso-15`): `git tag -l 'guionista-paso-*'` los lista.
- [ ] El gate pasa limpio desde la raíz del repo, con el bundle presente.
- [ ] Cada contrato «Produced» existe con la firma indicada.
- [ ] Ningún archivo del guionista quedó sin commit: `git status --porcelain -- fabrica/guionista fabrica/herramientas/entornos .gitignore CLAUDE.md AGENTS.md .claude/settings.json .claude/rules .claude/skills/guionista .claude/skills/episodio/SKILL.md` no imprime nada.
- [ ] Este epic no agrega variables de entorno.
- [ ] Un commit por tarea, con el id de la tarea al inicio del mensaje, seguido de su tag.
