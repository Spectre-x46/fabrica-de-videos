# Guionista — Blueprint (cambio brownfield en VideosAutomatizados)

> Generado por The Architect el 2026-10-20
> Shape: agent-app (modo durable: corridas por etapas con persistencia) · `knowledge/shapes/agent-app.md`
> Runtime track: python · `knowledge/runtime-tracks/python.md` — **las convenciones del repo mandan** (venv propio + pip con pins exactos, no uv)
> Modo de emisión: bundle (15 pasos)
> Versión del blueprint: 1
> Versiones verificadas: 2026-10-20 — ver §11 para la procedencia de cada paquete

**Cómo se usa este bundle.** Vive dentro del repo que cambia (`blueprints/guionista/`), a propósito: los
comandos `Verify` corren desde la raíz del repo. No lo muevas. Antes del paso 1 se ejecuta el bloque
Bootstrap de §10 (copia guardada de `workspace/` a la raíz del repo + instalador del entorno). El
estado de construcción vive en `tasks.json`; cada paso se ejecuta desde su epic
(`epics/01-cimientos-y-plan.md`, `epics/02-escritura-y-revision.md`).

---

## 1. Project Overview & Non-Goals

### Vision

Hoy los guiones de «Fábrica de historias para entender el mundo» los escribe Claude Code en una sola
pasada guiado por la skill `.claude/skills/episodio/SKILL.md`, y salen **planos**: les falta
profundidad, desarrollo, atmósfera, tono ligado a la voz, giros, tensión, personajes, analogías y
entretención. No es un problema de duración: es que una sola pasada no planifica la historia, no
compara alternativas y no se revisa contra criterios explícitos.

**Guionista** es un motor de ingeniería narrativa por etapas, reproducible y medible, que convierte un
expediente ya investigado (`brief.md` + `fuentes.md`) en un guion con historia coherente, original y
emocionalmente atractiva, **sin inventar datos** y con dirección de locución incluida. Planifica
(biblia → hitos → escaleta → variantes con juez), escribe escena a escena con memoria, chequea con
reglas determinísticas, puntúa con jueces que deben citar el texto literal, repara solo lo roto y deja
todo en `historia/vN/` sin tocar el expediente hasta que Felipe decide `adoptar`. Es independiente
del LLM: por defecto usa Claude Code (`claude -p`, la suscripción de Felipe); también corre contra
cualquier endpoint compatible con OpenAI (Ollama local incluido) y contra un backend falso
determinista que hace que todo el sistema se pueda probar sin red.

### Current state

**Repo Map — `/home/neo/Projectos/VideosAutomatizados` (git, rama `main`)**

| Aspecto | Hoy |
|---|---|
| Runtime | Python 3.13 (máquina: 3.13.5) para `fabrica/herramientas/*.py` (argparse, stdlib + venvs propios); Node 24 para algunos `.cjs`; render con HyperFrames/Remotion |
| Entornos Python | `.venv-<nombre>/` en la raíz (ignorados), recreados con `fabrica/herramientas/entornos/requirements-<nombre>.txt` (pins `==`) y `instalar_<nombre>.sh` idempotente (`set -euo pipefail`, crea el venv solo si falta, verifica con `python -I -c`). Las herramientas se invocan con `python -I` |
| Pruebas, lint, CI | **No hay.** Ni `pyproject.toml`, ni `ruff.toml`, ni `pytest.ini` en el repo |
| Instrucciones de agente | No hay `CLAUDE.md` ni `AGENTS.md` en la raíz. `.claude/` contiene solo `skills/` (episodio, direccion-locucion, revision-audiovisual, produccion-audiovisual, empaque-youtube) |
| Expediente | `fabrica/episodios/<id>-<slug>/`: `episodio.json` (estados investigacion → listo_para_borrador → guion_en_revision → listo_para_produccion → …; JSON con indentación de 1 espacio y no-ASCII sin escapar), `brief.md`, `fuentes.md`, `guion.md`, `guion-lectura.md`, `locucion/guion-locucion.md` |
| `fuentes.md` | Formato variable: ep. 002 (no está en Git) usa `## Afirmaciones` con «Redacción permitida» e IDs `A01…`; ep. 001 (en Git) usa «Redacción en el guion (resumen)», IDs `C01…`, `F01` como **ficción didáctica**, `I01`, y prosa entre el título y la tabla |
| Locución | `voz_dirigida.py` lee líneas `{intencion>intencion} texto (pausa 0.6)`; el vocabulario es el dict `INTENCIONES` (apertura, informa, sorpresa, lista, remate, pregunta, escalada, giro, aparte, reflexion, cierre); el módulo importa numpy |
| Criterios narrativos | `.claude/skills/episodio/references/narrativa.md`: seis formas, «idea que cambia», aperturas, humor preparación → remate |
| Árbol de trabajo | Tiene cambios **sin commit** de Felipe (p. ej. `.claude/skills/episodio/SKILL.md`, `README.md`) |
| Defecto previo | Algunos scripts usan la ruta fija `/home/neo/VideosAutomatizados`, que ya no existe (fuera de alcance; ver §20.2) |

Módulos que este cambio toca: `.gitignore` (agrega 2 líneas), `.claude/skills/episodio/SKILL.md`
(agrega 1 párrafo en el paso 15). Todo lo demás es nuevo.

### Target state

Un paquete Python `fabrica/guionista/guionista/` (importable por un `guionista.pth` que escribe su
instalador, sin build ni `pip install -e`), con pruebas en `fabrica/guionista/tests/`, prompts
versionados en `fabrica/guionista/guionista/prompts/*.md`, configuración en
`fabrica/guionista/guionista.toml` y su propio entorno `.venv-guionista/`, todo en las convenciones del
repo: español, argparse, `python -I`, requirements con `==`, instalador idempotente. Se invoca como
`.venv-guionista/bin/python -I -m guionista <subcomando>` desde la raíz del repo, y su salida va a
`<episodio>/historia/vN/` sin tocar el expediente salvo con `adoptar`.

### Users

| Persona | Qué viene a hacer | Frecuencia |
|---|---|---|
| Felipe (único usuario, autor del canal) | Pedir un guion con historia para un expediente investigado, revisar biblia y escaleta, escuchar y adoptar | Uno o dos episodios por semana |
| Claude Code operando la skill `guionista` | Correr las etapas, mostrarle a Felipe lo que importa y adoptar cuando él aprueba | En cada episodio |

### Goals — v1 scope

1. Planificar un episodio en etapas persistidas: biblia (idea rectora, forma, conductor, personajes con deseo/obstáculo/voz, analogías con límite, atmósfera, tono), hitos obligatorios, escaleta con ficha por escena y curva de tensión, tres aperturas y dos variantes por escena elegidas por un juez.
2. Escribir el guion escena a escena con memoria (biblia + ficha + resúmenes previos + hilos abiertos + solo la redacción permitida de las afirmaciones), con dirección de locución por bloque.
3. Verificar cada guion con chequeos determinísticos (C01–C11), un juez de rúbrica cuyas citas se verifican literalmente y un juez de hechos (C12); reparar por alcance (frase, escena, plan) en máximo dos rondas.
4. Entregar `guion.md`, `guion-lectura.md` y `guion-locucion.md` en los formatos exactos del repo, y adoptarlos al expediente con respaldo y `estado: "guion_en_revision"`.
5. Revisar cualquier guion existente, incluso escrito a mano, y medir el motor contra una línea base sobre los expedientes reales.
6. Correr sobre Claude Code (suscripción), cualquier endpoint compatible con OpenAI o un backend falso determinista, con caché por hash y trazas por llamada.

### Non-Goals — explicitly out of scope for v1

| No se construye | Por qué no ahora | Revisar cuando |
|---|---|---|
| Investigación y búsqueda de fuentes automática | La verificación de fuentes es el control de calidad del canal y hoy la hace la skill `episodio` con criterio humano | Felipe dedique más de un día por episodio solo a buscar fuentes durante un mes |
| Generar audio o llamar a un TTS | Ya existe `voz_dirigida.py` y la skill `direccion-locucion` | El paso de `guion-locucion.md` a audio necesite edición manual en cada episodio |
| Piezas verticales | Tienen su propia skill (`empaque-youtube`) y otro ritmo | El largo esté estable y los verticales se vuelvan el cuello de botella |
| Personajes simulados que interactúan entre sí (IBSEN completo) | Multiplica llamadas y costo sin evidencia de que mejore guiones de divulgación | Los evals muestren `personajes` ≤ 2 de forma sostenida |
| Interfaz web | Un único usuario que ya trabaja desde Claude Code | Haya un segundo usuario que no use la terminal |
| RAG de ejemplos literarios | Sin corpus con licencia ni evidencia de beneficio | Exista un corpus propio con derechos y un eval que lo justifique |
| Cambiar estados de `episodio.json` más allá de `guion_en_revision` | La escucha de Felipe es la aprobación final (§20.2, riesgo 2) | Nunca desde el motor |
| Modificar `voz_dirigida.py` u otras herramientas existentes | Fuera del alcance del cambio; el motor solo las lee | Un formato del motor choque con una herramienta |
| Corregir las rutas fijas antiguas (`/home/neo/VideosAutomatizados`) | Defecto previo ajeno al guionista | Otro blueprint ataque la deuda de herramientas |
| Mover el repo | Fuera de alcance | — |
| **Interfaz congelada:** formato de `guion.md`, `guion-lectura.md`, `locucion/guion-locucion.md` | Lo consumen la skill `episodio`, `direccion-locucion`, `voz_dirigida.py` y producción | Un cambio de formato se decida fuera de este blueprint |
| **Interfaz congelada:** forma de `episodio.json` (claves, orden, indentación de 1 espacio) | Lo leen la skill `episodio` y producción | Ídem |
| **Interfaz congelada:** `fuentes.md` (solo lectura para el motor) | La investigación es de la skill `episodio` | Ídem |

**El builder no implementa nada de esta tabla**, aunque parezca un agregado pequeño mientras trabaja en
un paso vecino. Si un paso parece exigir un non-goal, es un defecto del blueprint: detente y repórtalo.

### Success metrics

| Métrica | Objetivo | Cómo se mide |
|---|---|---|
| Hechos sin respaldo en guiones adoptados | 0 errores `C01` y `C12` | `informe.md` de la versión adoptada (`Errores: 0`) |
| Calidad narrativa | Puntaje medio de la rúbrica ≥ 4 en los guiones adoptados en el primer mes | sección «Puntajes» de `informe.md` |
| Aprobación en la escucha | Felipe aprueba en la primera escucha al menos 1 de cada 2 guiones adoptados en el primer mes | juicio de la escucha que Felipe registra en `episodio.json` (como hace hoy en `escucha.juicio_usuario`) |
| Sin regresiones al cambiar prompts | `evaluar` sale 0 antes de cada commit que toque `prompts/` | `.venv-guionista/bin/python -I -m guionista evaluar --backend claude-code` |

---

## 2. Tech Stack

**Runtime track: python.** Esta tabla nombra *decisiones*; cada versión vive solo en §11.

| Capa | Decisión | Por qué esto y no la alternativa |
|---|---|---|
| Lenguaje / runtime | CPython ≥ 3.13 (el de la máquina, 3.13.5) | Es el que ya usan todas las herramientas del repo; el track sugiere 3.14, pero la convención del repo manda y nada de este motor necesita 3.14 |
| Framework | Ninguno: CLI con `argparse` y un paquete de módulos | Convención del repo (todas las herramientas usan argparse); Typer/Click agregarían una dependencia sin ganancia |
| Styling | NOT APPLICABLE — CLI sin interfaz gráfica | — |
| Component layer | NOT APPLICABLE — CLI sin interfaz gráfica | — |
| Base de datos | Ninguna: archivos en el expediente (`historia/vN/*.json`, `*.md`, `trazas.jsonl`) | Un único usuario, corridas por etapas y todo legible en Git; SQLite escondería el plan que Felipe tiene que revisar |
| Acceso a datos | pydantic (modelos + validación de la salida del LLM) + `json`/`tomllib` de la stdlib | pydantic valida y genera el JSON Schema que va en cada prompt; dataclasses no validan |
| Auth | NOT APPLICABLE — herramienta local de un solo usuario | — |
| Trabajo en segundo plano | Ninguno: corridas síncronas por etapa, persistidas en disco | Cada etapa deja su archivo; si una corrida se corta, la siguiente crea `vN+1` y la caché evita repagar llamadas |
| Pagos | NOT APPLICABLE — sin pagos | — |
| Almacenamiento de archivos | Sistema de archivos del repo | Es donde ya vive el expediente |
| Email / notificaciones | NOT APPLICABLE — sin notificaciones | — |
| Hosting | Ninguno: corre en la máquina de Felipe | El LLM por defecto es la suscripción de Claude Code de Felipe |
| LLM por defecto | Claude Code CLI (`claude -p`) con alias `opus`/`sonnet` | Usa la suscripción que Felipe ya paga; el SDK `anthropic` exigiría API key y cobro aparte |
| LLM alternativo | Endpoint compatible con OpenAI vía httpx (Ollama, OpenAI, Gemini, OpenRouter) | Un solo backend cubre todos; mantiene el motor independiente del proveedor |
| Pruebas | pytest | Default del track; el repo no tenía pruebas |
| Lint + formato | ruff | Una herramienta para lint, imports y formato; default del track |
| Gestor de paquetes | `python3 -m venv` + pip con `requirements-guionista.txt` (pins `==`) | **Convención del repo** (`instalar_whisper.sh`); el track prefiere uv, pero introducir uv crearía un segundo estilo (§20.3) |

### Compatibility check

Revisado contra `knowledge/stack-compatibility.md` — ninguna combinación conocida como mala: no hay
CSS, ni proveedor de identidad, ni host serverless, ni base de datos, ni frameworks HTTP anidados. Las
únicas interacciones relevantes (pytest + `python -I`, ruff + bundle dentro del repo, `claude -p` +
`CLAUDE.md` del repo) están resueltas en §19.6.

---

## 3. Directory Structure

```
VideosAutomatizados/                               # repo existente, rama main
├── .gitignore                                     # EDITADO paso 1: + .venv-guionista/ y .cache-guionista/
├── CLAUDE.md                                      # NUEVO — workspace/ (§19.1); no existía
├── AGENTS.md                                      # NUEVO — workspace/ (§19.2)
├── .claude/
│   ├── settings.json                              # NUEVO — workspace/ (§19.3)
│   ├── rules/
│   │   ├── guionista-motor.md                     # NUEVO — workspace/ (§19.5)
│   │   ├── guionista-pruebas.md                   # NUEVO — workspace/ (§19.5)
│   │   └── expedientes.md                         # NUEVO — workspace/ (§19.5)
│   └── skills/
│       ├── guionista/SKILL.md                     # NUEVO — workspace/ (§19.4); se commitea en el paso 15
│       └── episodio/SKILL.md                      # EDITADO paso 15: solo agrega un párrafo
├── .venv-guionista/                               # GENERADO por instalar_guionista.sh (ignorado)
├── .cache-guionista/                              # GENERADO por el Gateway: <sha256>.json (ignorado)
├── blueprints/guionista/                          # este bundle; ninguna herramienta lo recorre (§19.6)
└── fabrica/
    ├── herramientas/
    │   ├── voz_dirigida.py                        # EXISTE — solo lectura (INTENCIONES vía ast)
    │   └── entornos/
    │       ├── requirements-guionista.txt         # NUEVO — workspace/ (§19.6); el «manifest»
    │       └── instalar_guionista.sh              # NUEVO — workspace/ (§19.6)
    ├── episodios/
    │   ├── 001-arqueologos-del-futuro/            # EXISTE, en Git — los Verify lo leen, nunca lo escriben
    │   └── 002-poleron-que-no-calienta/
    │       └── historia/v1/                       # ejemplo de salida GENERADA por planear/escribir
    │           ├── biblia.json · biblia.md        # planear
    │           ├── escaleta.json · escaleta.md    # planear
    │           ├── aperturas.json · aperturas.md  # planear (paso 7)
    │           ├── informe-plan.md                # planear
    │           ├── guion.md · guion-lectura.md    # escribir
    │           ├── guion-locucion.md · guion.json # escribir
    │           ├── informe.md                     # escribir
    │           └── trazas.jsonl                   # una línea por llamada al LLM
    └── guionista/
        ├── pyproject.toml                         # NUEVO — workspace/ (§19.6): solo [tool.ruff] y [tool.pytest.ini_options]
        ├── guionista.toml                         # NUEVO — workspace/ (§19.6): backends, etapas, caché, evaluación
        ├── guionista/                             # el paquete (import guionista)
        │   ├── __init__.py                        # paso 1 — __version__, RAIZ_REPO y rutas derivadas
        │   ├── __main__.py                        # paso 1 — `python -I -m guionista`
        │   ├── cli.py                             # paso 1; editado en 2, 4, 6, 10, 11, 12, 13, 14
        │   ├── modelos.py                         # paso 2 — todos los modelos pydantic (§4)
        │   ├── expediente.py                      # paso 2 — lectura del expediente
        │   ├── config.py                          # paso 3 — guionista.toml → Config
        │   ├── plantillas.py                      # paso 3 — carga y render de prompts
        │   ├── llm/
        │   │   ├── __init__.py                    # paso 3 — Peticion, Respuesta, errores, BackendFalso, crear_backend (editado en 4)
        │   │   ├── estructurado.py                # paso 3 — Gateway: caché, reintentos, JSON validado, trazas
        │   │   ├── claude_code.py                 # paso 4
        │   │   └── openai_compatible.py           # paso 4
        │   ├── chequeos/
        │   │   ├── __init__.py                    # paso 5 — errores(), avisos(), tabla_markdown()
        │   │   ├── plan.py                        # paso 5 — C03, C04, C05, C08, C09
        │   │   └── guion.py                       # paso 10 — C01, C02, C06, C07, C10, C11
        │   ├── etapas/
        │   │   ├── __init__.py                    # paso 6 — ayudas comunes de las etapas
        │   │   ├── planificacion.py               # paso 6 (editado en 7) — biblia, hitos, escaleta, planear()
        │   │   ├── variantes.py                   # paso 7 — aperturas, variantes, juez de selección
        │   │   └── escritura.py                   # paso 8 (editado en 12) — escena a escena, escribir()
        │   ├── intenciones.py                     # paso 8 — INTENCIONES leídas con ast
        │   ├── render.py                          # paso 9 — guion.md, guion-lectura.md, guion-locucion.md
        │   ├── parser.py                          # paso 9 — guion.md → Guion
        │   ├── jueces.py                          # paso 11 — rúbrica con citas verificadas, juez de hechos
        │   ├── reparacion.py                      # paso 12 — reparación por alcance
        │   ├── adopcion.py                        # paso 13 — adoptar
        │   ├── evaluacion.py                      # paso 14 — evaluar
        │   └── prompts/                           # NUEVO — workspace/ (§19.6), 11 prompts con `version: 1`
        │       ├── biblia.md · hitos.md · escaleta.md
        │       ├── aperturas.md · variantes.md · juez-seleccion.md
        │       ├── escena.md · juez-rubrica.md · juez-hechos.md
        │       └── reparar.md · diagnostico.md
        ├── evals/
        │   ├── casos.toml                         # paso 14 — apunta al expediente real 001 (el 002 es opcional y local)
        │   └── linea-base.json                    # paso 14 — generado con --actualizar-linea-base y commiteado
        └── tests/
            ├── conftest.py                        # paso 2 — fixtures compartidas
            ├── test_cli.py                        # paso 1
            ├── test_expediente.py                 # paso 2
            ├── test_gateway.py                    # paso 3
            ├── test_backends.py                   # paso 4
            ├── test_chequeos_plan.py              # paso 5
            ├── test_planear.py                    # paso 6
            ├── test_variantes.py                  # paso 7
            ├── test_escritura.py                  # paso 8
            ├── test_render_parser.py              # paso 9
            ├── test_chequeos_guion.py             # paso 10
            ├── test_jueces.py                     # paso 11
            ├── test_escribir.py                   # paso 12
            ├── test_adoptar.py                    # paso 13
            ├── test_evaluar.py                    # paso 14
            └── fixtures/                          # NUEVO — workspace/ (§19.6)
                ├── episodio-prueba/               # expediente sintético: episodio.json, brief.md, fuentes.md (A01–A03), narrativa.md
                └── respuestas/                    # respuestas del backend falso, un archivo por etapa:
                                                   # biblia, hitos, escaleta, aperturas, variantes, juez_seleccion,
                                                   # escena, juez_rubrica, juez_hechos, diagnostico (.json)
```

**Reglas de límite**
- `guionista/llm/` es el **único** lugar que llama a `subprocess` o a `httpx`. Las etapas, los jueces y la reparación piden siempre con `Gateway.pedir(...)`.
- `guionista/chequeos/plan.py` y cada función `c0x_*`/`c1x_*` de `chequeos/guion.py` son puras (modelos → `list[Violacion]`, sin LLM ni I/O). La única excepción es `chequeos/guion.py::revisar_archivo`, que lee el guion, `fuentes.md` y sus archivos hermanos e importa `parser` y `expediente`; nunca llama a un LLM ni escribe.
- `guionista/etapas/escritura.py` orquesta `escribir`: es la única etapa que importa `render`, `jueces`, `reparacion` e `intenciones`.
- `guionista/cli.py` solo traduce argumentos y excepciones a códigos de salida; la lógica vive en los módulos.
- El motor escribe solo en `<episodio>/historia/vN/` y en `.cache-guionista/`; `adopcion.py` es el único módulo que escribe en el expediente.
- Ninguna ruta absoluta fija: todo deriva de `guionista.RAIZ_REPO` (`Path(__file__).resolve().parents[3]`).
- Convención de imports: absolutos desde `guionista` — su reconciliación con cada cargador está en §19.6, *Resolution convention matrix*.

Todo archivo del árbol tiene un origen: un paso de §9 (en su lista **Do** y en `files` de `tasks.json`)
o `workspace/` (§19). Los nombres de los archivos generados por el motor (`historia/vN/…`) los fija el
código especificado en §4 y §9, no un generador externo.

### Delta

| Tipo | Rutas |
|---|---|
| Agregados (pasos) | Todo `fabrica/guionista/guionista/*.py` y `fabrica/guionista/tests/test_*.py` + `conftest.py`, `fabrica/guionista/evals/casos.toml`, `fabrica/guionista/evals/linea-base.json` |
| Agregados (workspace/) | `CLAUDE.md`, `AGENTS.md`, `.claude/settings.json`, `.claude/rules/*.md` (3), `.claude/skills/guionista/SKILL.md`, `fabrica/herramientas/entornos/requirements-guionista.txt`, `fabrica/herramientas/entornos/instalar_guionista.sh`, `fabrica/guionista/pyproject.toml`, `fabrica/guionista/guionista.toml`, `fabrica/guionista/guionista/prompts/*.md` (11), `fabrica/guionista/tests/fixtures/**` |
| Modificados | `.gitignore` (paso 1, 2 líneas agregadas), `.claude/skills/episodio/SKILL.md` (paso 15, un párrafo agregado; ninguna línea borrada) |
| Borrados | Ninguno |

---

## 4. Data Model

No hay base de datos. Los datos son modelos pydantic (fuente única: `guionista/modelos.py`, cuyo
**cuerpo literal completo está en el paso 2 de §9**) y archivos en disco con formatos fijados aquí.

### Entities

**Afirmacion** — una fila de la tabla `## Afirmaciones` de `fuentes.md`; solo lectura.

| Campo | Tipo | Restricciones | Notas |
|---|---|---|---|
| `id` | str | `^[A-Z]\d{2,3}$` | Columna 0, sin `**` |
| `redaccion` | str | — | Columna 1 («Redacción permitida» o «Redacción en el guion (resumen)») |
| `tipo` | str | — | Columna 2 |
| `fuentes` | list[str] | — | Columna 3 partida por `,` y `;` |
| `escenas` | list[str] | — | Columna 4 partida por `,` y `;` |
| `estado` | str | — | Columnas 5 en adelante unidas con ` \| ` |
| `es_ficcion` | bool | — | `True` si el tipo **empieza** por «ficci» (sin mayúsculas): `Ficción didáctica` sí; `Hecho sobre un libro de ficción` no (§20.3) |

**Expediente** — `dir` (Path), `meta` (dict de `episodio.json`, intacto), `brief` (str),
`afirmaciones` (list[Afirmacion], ≥ 1), `narrativa` (str: el archivo de criterios narrativos leído en
tiempo de ejecución). Métodos `ids()` y `por_id()`.

**Biblia** — `idea_rectora`, `pregunta`, `promesa`, `antes`, `despues`, `transferencia` (str),
`forma` (una de las 6 formas literales de `narrativa.md`), `conductor` (str), `personajes`
(list[Personaje(nombre, rol, deseo, obstaculo, voz, arco)]), `analogias`
(list[Analogia(id `^AN\d{2}$`, cotidiano, mecanismo, donde_falla)]), `atmosfera`
(Atmosfera(registro, paleta_sensorial, motivos, ritmo)), `tono` (Tono(humor, prohibido)),
`hitos` (list[Hito], vacía tras la etapa 1).

**Hito** — `id` (`^H\d{2}$`), `descripcion`, `afirmaciones`, `precondiciones`, `postcondiciones`.

**FichaEscena** — `id` (`^S\d{2}$`), `titulo`, `pregunta_local`, `expectativa`, `resultado`,
`valor_en_juego`, `carga_inicial`/`carga_final` (`"+"`/`"-"`), `giro` (no vacío), `tension` (0–10),
`analogia` (ID `AN..` o null), `preparaciones`/`remates` (IDs `J..`), `hilos_abre`/`hilos_cierra`
(IDs `T..`), `afirmaciones`, `hitos`, `intencion_visual`, `enlace`.

**Escaleta** — `escenas` (≥ 1 FichaEscena), `hilos` (list[Hilo(id `^T\d{2}$`, descripcion)]),
`chistes` (list[Chiste(id `^J\d{2}$`, preparacion, remate)]).

**Etapas intermedias** — `PlanHitos(hitos ≥ 1)`, `Apertura(tipo escena|contradiccion|prueba, texto,
por_que_engancha)`, `Aperturas(exactamente 3)`, `VariantesEscena(exactamente 2 FichaEscena)`,
`EleccionVariante(escena, indice 0|1, justificacion)`, `Seleccion(apertura, justificacion_apertura,
elecciones)`, `EscenaEscrita(escena, resumen)`, `Rubrica(puntajes)`,
`FraseSinRespaldo(escena, frase, motivo)`, `FrasesSinRespaldo(frases)`, `Diagnostico(ok)`.

**Bloque** — un párrafo narrado: `intenciones` (list[str]), `texto` (no vacío), `afirmaciones`
(IDs), `pausa` (float o null).

**EscenaGuion** — `id`, `titulo`, `bloques` (≥ 1), `intencion`, `accion_visible`, `recursos`,
`sonido` (list[str]), `anclas` (list[(palabra, evento)]), `enlace`. Métodos `ids_afirmaciones()`
(unión ordenada de los bloques) y `narracion()`.

**Guion** — `titulo`, `pregunta`, `promesa`, `antes`, `despues`, `transferencia`, `forma` (str libre,
para poder leer guiones a mano), `escenas` (≥ 1).

**Violacion** — `codigo` (`^C\d{2}$`), `severidad` (`error`|`aviso`), `escena` (o null), `bloque`
(índice desde 0, o null), `detalle`, `alcance` (`frase`|`escena`|`plan`).

**Puntaje** — `criterio` (uno de 10: gancho, tension, giros, personajes, analogias, atmosfera, humor,
desenlace, oralidad, originalidad), `valor` (1–5), `cita` (literal), `justificacion`.

**Códigos de violación**

| Código | Qué comprueba | Severidad | Alcance | Paso |
|---|---|---|---|---|
| C01 | cada ID citado existe en `fuentes.md` (tokens `[A-Z]\d{2,3}`, excluidos los IDs de escena `S\d\d`) | error | frase | 10 |
| C02 | IDs de escena únicos; anclas únicas dentro de cada escena y presentes en su narración | error | escena | 10 |
| C03 | todo hilo abierto se cierra en una escena posterior; nada se cierra sin abrirse antes | error | plan | 5 |
| C04 | toda preparación de humor tiene remate en la misma escena o en una posterior | error | plan | 5 |
| C05 | cada escena cambia de carga (aviso por escena); si cambian menos del 70 %, un error | aviso / error | plan | 5 |
| C06 | intenciones ⊆ claves de `INTENCIONES`; en guiones generados, cada bloque tiene al menos una | error | frase | 10 |
| C07 | sin dígitos en el texto narrado | error | frase | 10 |
| C08 | la tensión máxima está en una escena con índice ≥ n − ceil(0,4·n); no hay 3 escenas seguidas con la misma tensión | error | plan | 5 |
| C09 | cada hito aparece en ≥ 1 ficha y sus afirmaciones están en esas fichas | error | plan | 5 |
| C10 | `guion-lectura` sin `[A`, `{`, `(pausa` ni `**` | error | escena | 10 |
| C11 | duración estimada a 169 palabras/min, una por escena | aviso (nunca error) | escena | 10 |
| C12 | frase factual sin respaldo (juez de hechos) | error | frase | 11 |
| C13 | puntaje descartado por cita no literal, criterio sin puntuar o frase del juez de hechos no encontrada | aviso | plan | 11 |

### Relationships

- Expediente —(1:N)→ Afirmacion. Solo lectura; nunca se borra nada.
- Biblia —(1:N)→ Hito, Personaje, Analogia. Se guardan juntos en `biblia.json`.
- Escaleta —(1:N)→ FichaEscena, Hilo, Chiste; FichaEscena referencia por ID a Hito, Hilo, Chiste, Analogia y Afirmacion (sin cascada: un ID roto es una violación, no un borrado).
- Guion —(1:N)→ EscenaGuion —(1:N)→ Bloque; Bloque referencia Afirmacion por ID.
- Episodio —(1:N)→ `historia/vN/`. Las versiones nunca se sobrescriben ni se borran: `planear` siempre crea la siguiente.

### Indexes

| Tabla | Índice | Por qué |
|---|---|---|
| `.cache-guionista/` | nombre de archivo = sha256 de `[backend, modelo, sistema, mensaje, version_prompt]` | consulta O(1) de una respuesta ya pagada |
| `historia/` | nombre de carpeta `v\d+` | `siguiente_version` busca el máximo |

### Schema

El esquema ejecutable es `fabrica/guionista/guionista/modelos.py` (cuerpo literal en el paso 2).
Formatos en disco que no son modelos:

```text
historia/vN/trazas.jsonl — una línea JSON por llamada al backend (orden de claves fijo):
{"ts": "2026-10-20T15:04:05+00:00", "etapa": "biblia", "backend": "claude-code", "modelo": "opus",
 "latencia_s": 41.2, "tokens_entrada": 18234, "tokens_salida": 2310, "costo_usd": 0.41,
 "desde_cache": false, "version_prompt": 1, "reparacion": false}

.cache-guionista/<sha256>.json — la Respuesta serializada:
{"texto": "{\"ok\": true}", "modelo": "sonnet", "tokens_entrada": 0, "tokens_salida": 0,
 "costo_usd": null, "latencia_s": 0.0, "desde_cache": false}

historia/vN/aperturas.json — {"aperturas": <Aperturas>, "seleccion": <Seleccion>}

fabrica/guionista/evals/casos.toml:
[[casos]]
nombre = "001-arqueologos-del-futuro"
guion = "fabrica/episodios/001-arqueologos-del-futuro/guion.md"
fuentes = "fabrica/episodios/001-arqueologos-del-futuro/fuentes.md"

fabrica/guionista/evals/linea-base.json — claves ordenadas, indentación de 1 espacio:
{"falso": {"001-arqueologos-del-futuro": {"errores": {"C02": 1, "C07": 3}, "puntajes": {}}}}
```

Los valores numéricos de los ejemplos son ilustrativos de la forma; ningún `Verify` los compara.

### Migrations

NOT APPLICABLE — no hay base de datos. Cambiar un modelo pydantic es un cambio de código: las
versiones viejas de `historia/vN/*.json` pueden dejar de cargarse, y eso es aceptable porque el motor
nunca relee una versión que no sea la que se le pasa a `escribir`/`adoptar`.

### Delta

Todos los modelos son nuevos; ningún formato existente cambia (ver §5 *Interfaces held constant*).
Los únicos archivos nuevos dentro de un expediente son los de `historia/vN/`; `episodio.json` solo
cambia con `adoptar`, en tres claves que ya existen (`version_guion`, `fecha_guion`, `estado`).

### Seed data

`fabrica/guionista/tests/fixtures/episodio-prueba/` (expediente sintético «¿Por qué el pan de ayer
está duro?», A01–A03) y `fabrica/guionista/tests/fixtures/respuestas/*.json` (respuestas del backend
falso, coherentes con ese expediente: su plan pasa C03/C04/C05/C08/C09 y su guion pasa
C01/C02/C06/C07/C10). Ambos llegan con `workspace/` (§19.6).

---

## 5. API Design

La «API» es la línea de comandos. No hay HTTP.

### Conventions
- Invocación: `.venv-guionista/bin/python -I -m guionista <subcomando>` desde la raíz del repo (`-I`: modo aislado, convención del repo).
- Envoltorio de respuesta: texto plano en stdout; los errores son **una** línea en stderr que empieza con `error: ` (argparse imprime `usage: guionista …` para errores de uso).
- Códigos de salida: `0` bien · `1` regresión en `evaluar`, o `diagnostico` con `ok=false` · `2` entrada o configuración inválida (y errores de uso de argparse) · `3` quedan violaciones con severidad `error` · `4` falló el backend LLM (`ErrorLLM`).
- Validación: pydantic (`guionista/modelos.py`) para toda salida de LLM; `expediente.py` para la entrada.
- Paginación: NOT APPLICABLE — CLI.
- Idempotencia: `planear` nunca sobrescribe (crea `vN+1`); `escribir` sobrescribe solo los archivos de escritura de su `vN`; `adoptar` respalda antes de copiar; la caché hace que repetir una llamada idéntica no cueste.
- Límites de uso: `--max-turns 1`, caché por hash y modelo por etapa configurable (riesgo 3, §20.2).

### Routes

| Subcomando | Argumentos | Qué hace | Salida |
|---|---|---|---|
| `--version` | — | imprime `guionista 0.1.0` | 0 |
| `validar-entrada` | `DIR_EPISODIO [--narrativa RUTA]` | lee y resume el expediente | 0 · 2 |
| `planear` | `DIR_EPISODIO [--backend B] [--modelo M] [--narrativa RUTA]` | etapas 1–4 → `historia/vN/` | 0 · 2 · 3 · 4 |
| `escribir` | `DIR_EPISODIO --version vN [--backend B] [--modelo M] [--narrativa RUTA]` | etapas 5–9 sobre `historia/vN/` | 0 · 2 · 3 · 4 |
| `revisar` | `RUTA_GUION --fuentes RUTA [--backend B] [--modelo M] [--sin-jueces]` | chequeos (+ jueces) sobre cualquier `guion.md` | 0 · 2 · 3 · 4 |
| `adoptar` | `DIR_EPISODIO vN [--forzar]` | pasa la versión al expediente | 0 · 2 |
| `evaluar` | `[--casos RUTA] [--backend B] [--modelo M] [--actualizar-linea-base]` | compara con la línea base; la clave de la línea base es el valor de `--backend`, y sin `--backend` es `claude-code` (el backend por defecto de las etapas en `guionista.toml`) | 0 · 1 · 2 · 4 |
| `diagnostico` | `[--backend B] [--modelo M]` | una llamada mínima que pide `{"ok": true}` | 0 · 1 · 2 · 4 |

`B` ∈ `falso`, `claude-code`, `openai-compatible`. Opción global (antes del subcomando, desde el paso
4): `--config RUTA` (por defecto `fabrica/guionista/guionista.toml`).

### Critical endpoints — full detail

**`validar-entrada DIR_EPISODIO`** (paso 2). Lee `episodio.json` (objeto JSON), el brief y el
`fuentes.md` que nombran sus claves `brief`/`fuentes` (por defecto `brief.md`/`fuentes.md`), y la
narrativa (`--narrativa` o `.claude/skills/episodio/references/narrativa.md`). stdout, exactamente seis
líneas en este orden:

```text
expediente: 001-arqueologos-del-futuro
id: 001
titulo: ¿Qué creerán de nosotros en el año 5000?
afirmaciones: 35 (ficciones: 1)
ids: F01 C01 C10 C11 …
narrativa: 6123 caracteres
```

(los números de la línea `afirmaciones` y `narrativa` de este ejemplo son ilustrativos; ningún `Verify`
los compara). Errores → exit 2 con `error: no existe el directorio del episodio: …`,
`error: falta fuentes.md en …`, `error: fuentes.md: falta el encabezado «## Afirmaciones»`,
`error: fuentes.md: la tabla de afirmaciones está vacía`, `error: episodio.json no es JSON válido: …`.
Efectos: ninguno.

**`planear DIR_EPISODIO`** (pasos 6–7). Crea `historia/vN/` (N = máximo `v\d+` existente + 1).
Secuencia: biblia → hitos → escaleta → chequeos de plan → hasta 2 rondas de `reparar_escaleta` si hay
errores → si quedan errores: escribe y sale 3 sin aperturas ni variantes → si no: aperturas (3) →
variantes (2 por escena) → juez de selección → escaleta final → chequeos → hasta 2 rondas de
reparación → escribe `biblia.json`, `biblia.md`, `escaleta.json`, `escaleta.md`, `aperturas.json`,
`aperturas.md`, `informe-plan.md`; `trazas.jsonl` se escribe durante la corrida. stdout:
`plan: <ruta de historia/vN>` y `errores: E · avisos: A`. Exit 3 si quedan errores; 4 ante `ErrorLLM`
(la carpeta queda con lo ya escrito; la siguiente corrida crea `vN+1` y la caché evita repagar).

**`escribir DIR_EPISODIO --version vN`** (pasos 8, 9, 10, 11, 12). Requiere `historia/vN/biblia.json`
y `escaleta.json` (si falta alguno, o `vN` no existe o no cumple `^v\d+$` → exit 2). Escribe escena
a escena; chequeos C01/C02/C06/C07/C10/C11 + juez de hechos; hasta 2 rondas de reparación por
alcance; juez de rúbrica al final; escribe `guion.md`, `guion-lectura.md`, `guion-locucion.md`,
`guion.json`, `informe.md`. Nunca escribe fuera de `historia/vN/`. stdout: `guion: <ruta>`,
`errores: E · avisos: A · puntajes: P`. Exit 3 si quedan errores.

**`revisar RUTA_GUION --fuentes RUTA`** (pasos 10–11). Parsea `RUTA_GUION`; corre C01, C02, C07,
C11; si existe un `guion-lectura.md` junto a él corre C10 sobre ese archivo; si existe
`guion-locucion.md` junto a él o `locucion/guion-locucion.md` corre C06 sobre sus líneas `{…}`; salvo
`--sin-jueces`, corre el juez de hechos y el de rúbrica. Imprime el informe (formato en el paso 10).
Exit 3 si hay errores, 0 si no.

**`adoptar DIR_EPISODIO vN`** (paso 13). Ver el paso 13: copia con respaldo y actualiza
`episodio.json` (`version_guion: "guionista-vN"`, `fecha_guion: AAAA-MM-DD`,
`estado: "guion_en_revision"`) preservando el resto de claves, valores y orden.

### Delta

Nuevo: todo el CLI `guionista`. No se modifica ninguna interfaz existente.

### Interfaces held constant

| Interfaz | Contrato que no se mueve | Cómo se prueba |
|---|---|---|
| `guion.md` | `# Episodio <id> — <título>`, cabecera con viñetas Pregunta/Promesa/Transformación (Antes/Después)/Transferencia/Forma, escenas `## Sxx · título`, `**Narración**` en blockquote, viñetas Afirmaciones/Intención/Acción visible/Recursos/Sonido/Anclas/Enlace | paso 9: render ↔ parser y parseo del `guion.md` real del ep. 001 |
| `guion-lectura.md` | `# <título>`, una línea en cursiva, `### Sxx · título · N palabras` y solo la narración | paso 9 |
| `locucion/guion-locucion.md` | `## Sxx · título`; una línea por párrafo `{intencion>intencion} texto (pausa N)` legible por `voz_dirigida.py` | paso 9 + C06 (paso 10) |
| `episodio.json` | claves y orden preservados, indentación de 1 espacio, no-ASCII sin escapar; el motor solo toca `version_guion`, `fecha_guion` y `estado` | paso 13 |
| `fuentes.md` | solo lectura | ningún módulo lo abre en modo escritura (regla de §3) |
| `voz_dirigida.py` | no se importa ni se modifica | paso 8 (`numpy` no se carga al leer las intenciones) |

---

## 6. Frontend Architecture

NOT APPLICABLE — el guionista es una herramienta de línea de comandos sin interfaz gráfica; Felipe ve
los resultados como archivos markdown dentro de Claude Code.

---

## 7. Design System

NOT APPLICABLE — sin interfaz gráfica. Los formatos de salida (markdown) son contratos de datos y
viven en §5 *Interfaces held constant* y en el paso 9, no aquí.

---

## 8. Authentication & Authorization

NOT APPLICABLE — herramienta local de un solo usuario. La autenticación con Claude Code es la sesión
que Felipe ya tiene iniciada en la máquina; el motor no la toca (§14).

---

## 9. BUILD ORDER

### Las reglas de un paso

1. **Una sesión por paso**: máximo 5 archivos y 2–6 criterios de aceptación.
2. Cada paso tiene **Do**, **Done when**, **Verify** y **Checkpoint**. El orden es siempre Do → Done when → Verify → Checkpoint.
3. Los criterios son EARS: **WHEN** `<disparador>` **THE SYSTEM SHALL** `<respuesta observable>`.
4. **Verify** es shell literal, desde la raíz del repo, con el resultado esperado en un comentario; el propio código de salida decide. Un `Verify` nunca depende de su propio Checkpoint.
5. Un paso no termina hasta que sus `Verify` **y los de todos los pasos anteriores** salen 0.
6. **Checkpoint**: `git add <rutas explícitas del paso>` — **nunca** `git add -A` ni `git add .`, porque el árbol tiene cambios de Felipe sin commit — luego `git commit -m "<id de la tarea>: <título>"` (p. ej. `E1-T1: esqueleto ejecutable y entorno`) y `git tag guionista-paso-NN`.
7. **Si un paso sale mal (antes de su Checkpoint), se deshace solo ese paso**, nunca el árbol entero (`git reset --hard` está prohibido: borraría los cambios de Felipe sin commit). Para cada archivo **editado** de la lista `files` de la tarea: `git restore --source=guionista-paso-<NN-1> --staged --worktree -- <ruta>` (en el paso 1, `--source=HEAD`); para cada archivo **nuevo** de esa lista: `rm -f -- <ruta>`, nombrándolo. Luego se reintenta el paso desde su **Do**; nunca se depura hacia adelante.
8. Nunca se salta un paso. Si uno se bloquea, se detiene y se reporta.
9. Todos los `Verify` usan el backend `falso`; **solo el paso 15** llama a Claude Code real.
10. Un comando que sale 3 o 2 *a propósito* se escribe `status=0; cmd || status=$?; test "$status" -eq N`.

### Una unidad por paso — la regla de conteo

**Un paso de §9 = una tarea de `tasks.json` = un bloque de tarea en un epic.** 15 pasos → 15 tareas →
2 epics: `01-cimientos-y-plan` (pasos 1–7) y `02-escritura-y-revision` (pasos 8–15).

### Step map

| # | Paso | Depende de | Toca | Gate |
|---|---|---|---|---|
| 1 | Esqueleto ejecutable y entorno | — | `guionista/__init__.py`, `guionista/__main__.py`, `guionista/cli.py`, `tests/test_cli.py`, `.gitignore` | `python -I -m guionista --version` imprime `guionista 0.1.0` |
| 2 | Modelos, expediente y `validar-entrada` | 1 | `guionista/modelos.py`, `guionista/expediente.py`, `guionista/cli.py`, `tests/conftest.py`, `tests/test_expediente.py` | `validar-entrada` sobre el ep. 001 imprime `id: 001` |
| 3 | Gateway: núcleo, backend falso, salida estructurada, caché, trazas | 2 | `guionista/config.py`, `guionista/plantillas.py`, `guionista/llm/__init__.py`, `guionista/llm/estructurado.py`, `tests/test_gateway.py` | `pytest` |
| 4 | Backends claude-code y openai-compatible + `diagnostico` | 3 | `guionista/llm/claude_code.py`, `guionista/llm/openai_compatible.py`, `guionista/llm/__init__.py`, `guionista/cli.py`, `tests/test_backends.py` | `diagnostico --backend falso` imprime `diagnostico: ok` |
| 5 | Chequeos de plan (C03, C04, C05, C08, C09) | 2 | `guionista/chequeos/__init__.py`, `guionista/chequeos/plan.py`, `tests/test_chequeos_plan.py` | `pytest` |
| 6 | `planear`: biblia, hitos, escaleta, reparación de plan | 4, 5 | `guionista/etapas/__init__.py`, `guionista/etapas/planificacion.py`, `guionista/cli.py`, `tests/test_planear.py` | `planear --backend falso` crea `historia/v1/escaleta.json` |
| 7 | Aperturas, variantes y juez de selección | 6 | `guionista/etapas/variantes.py`, `guionista/etapas/planificacion.py`, `tests/test_variantes.py` | `planear` escribe `aperturas.md` |
| 8 | Escritura escena a escena con memoria | 6 | `guionista/intenciones.py`, `guionista/etapas/escritura.py`, `tests/test_escritura.py` | `pytest` |
| 9 | Render y parser de los formatos del repo | 2 | `guionista/render.py`, `guionista/parser.py`, `tests/test_render_parser.py` | `pytest` (incluye el `guion.md` real del ep. 001) |
| 10 | Chequeos de guion + `revisar --sin-jueces` | 5, 8, 9 | `guionista/chequeos/guion.py`, `guionista/cli.py`, `tests/test_chequeos_guion.py` | `revisar` del ep. 001 nombra `S01` y sale 0 o 3 |
| 11 | Jueces: rúbrica con citas verificadas y juez de hechos | 4, 10 | `guionista/jueces.py`, `guionista/cli.py`, `tests/test_jueces.py` | `revisar --backend falso` imprime `## Puntajes` |
| 12 | Reparación localizada + `escribir` completo | 7, 8, 11 | `guionista/reparacion.py`, `guionista/etapas/escritura.py`, `guionista/cli.py`, `tests/test_escribir.py` | `planear` + `escribir` dejan `guion.md` limpio |
| 13 | `adoptar` | 12 | `guionista/adopcion.py`, `guionista/cli.py`, `tests/test_adoptar.py` | `adoptar` deja `estado: guion_en_revision` en la copia |
| 14 | `evaluar` + casos + línea base | 11 | `guionista/evaluacion.py`, `guionista/cli.py`, `evals/casos.toml`, `evals/linea-base.json`, `tests/test_evaluar.py` | `evaluar --backend falso` sin regresiones |
| 15 | Integración con las skills y diagnóstico real | 13, 14 | `.claude/skills/episodio/SKILL.md`, `.claude/skills/guionista/SKILL.md` | `diagnostico --backend claude-code` imprime `diagnostico: ok` |

Rutas relativas a `fabrica/guionista/` salvo `.gitignore` y `.claude/…`. El punto de entrada se
ejecuta (no solo se construye) en el paso 1, y cada contrato entre artefactos emitidos se ejerce en el
primer paso donde existen ambos lados (§19.6, *Cross-artifact value reconciliation*).

---

#### Step 1 — Esqueleto ejecutable y entorno

**Do**

Precondición (antes de editar nada): `git diff --quiet HEAD -- .gitignore` debe salir 0 (compara con `HEAD`, así también detecta cambios ya en el índice). Si sale 1, el
`.gitignore` tiene cambios de Felipe sin commit: **detente y repórtalo**; no edites ni commitees.

Agrega las dos líneas al `.gitignore` (idempotente; la primera línea garantiza el salto de línea final):

```bash
test -z "$(tail -c1 .gitignore)" || printf '\n' >> .gitignore
grep -qxF '.venv-guionista/' .gitignore || printf '%s\n' '.venv-guionista/' >> .gitignore
grep -qxF '.cache-guionista/' .gitignore || printf '%s\n' '.cache-guionista/' >> .gitignore
```

Crea estos cuatro archivos con **exactamente** este contenido (pasan `ruff check` y
`ruff format --check` con `fabrica/guionista/pyproject.toml`):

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

Si `ruff format --check` marcara alguno de estos archivos, corre
`.venv-guionista/bin/ruff format fabrica/guionista` y vuelve a verificar: el formateador es la
autoridad sobre el espaciado, no este texto.

**Done when**
- [ ] WHEN `.venv-guionista/bin/python -I -m guionista --version` corre desde la raíz del repo THE SYSTEM SHALL imprimir exactamente `guionista 0.1.0` y salir con 0.
- [ ] WHEN `.venv-guionista/bin/python -I -m guionista` corre sin subcomando THE SYSTEM SHALL salir con 2 e imprimir en stderr una ayuda que empieza con `usage: guionista`.
- [ ] WHEN `git check-ignore -q .venv-guionista/bin/python` y `git check-ignore -q .cache-guionista/x.json` corren THE SYSTEM SHALL salir con 0 en ambos, y `.gitignore` SHALL contener una sola vez cada una de las líneas `.venv-guionista/` y `.cache-guionista/`.
- [ ] WHEN `.venv-guionista/bin/python -I -m pytest fabrica/guionista/tests -q` corre THE SYSTEM SHALL salir con 0 y 0 pruebas fallidas.
- [ ] WHEN `.venv-guionista/bin/ruff check fabrica/guionista` y `.venv-guionista/bin/ruff format --check fabrica/guionista` corren THE SYSTEM SHALL salir con 0 en ambos.

**Verify**
```bash
.venv-guionista/bin/python -I -m guionista --version | grep -qx 'guionista 0.1.0'   # expect: exit 0 — el entry point corre
git check-ignore -q .venv-guionista/bin/python                                     # expect: exit 0 — ignorado
git check-ignore -q .cache-guionista/x.json                                        # expect: exit 0 — ignorado
test "$(grep -cxF '.venv-guionista/' .gitignore)" = 1                               # expect: exit 0 — una sola vez
test "$(grep -cxF '.cache-guionista/' .gitignore)" = 1                              # expect: exit 0 — una sola vez
.venv-guionista/bin/python -I -m pytest fabrica/guionista/tests -q                 # expect: exit 0, 0 failed
.venv-guionista/bin/ruff check fabrica/guionista                                   # expect: exit 0
.venv-guionista/bin/ruff format --check fabrica/guionista                          # expect: exit 0
```

**Checkpoint**
```bash
git add .gitignore CLAUDE.md AGENTS.md .claude/settings.json .claude/rules fabrica/herramientas/entornos/requirements-guionista.txt fabrica/herramientas/entornos/instalar_guionista.sh fabrica/guionista
git commit -m "E1-T1: esqueleto ejecutable y entorno"
git tag guionista-paso-01
git ls-files --error-unmatch fabrica/guionista/pyproject.toml   # expect: exit 0 — commiteado en la línea de arriba
```

El Checkpoint del paso 1 también commitea los archivos que el Bootstrap copió desde `workspace/`
(salvo `.claude/skills/guionista/SKILL.md`, que se commitea en el paso 15). `fabrica/guionista` es
entera del guionista; sus `__pycache__/` están ignorados por el `.gitignore` existente y
`.ruff_cache/` se ignora sola.

---

#### Step 2 — Modelos, lectura del expediente y `validar-entrada`

**Do**

Crea `modelos.py`, `expediente.py`, `tests/conftest.py`, `tests/test_expediente.py` y **reemplaza**
`cli.py`, con exactamente este contenido. El expediente sintético que usan las pruebas
(`tests/fixtures/episodio-prueba/`) ya está en disco desde el Bootstrap (§19.6).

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

`fabrica/guionista/guionista/cli.py` (reemplaza el del paso 1)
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

Igual que en el paso 1: si `ruff format --check` marcara un archivo, `ruff format fabrica/guionista`
es la autoridad sobre el espaciado.

**Done when**
- [ ] WHEN `.venv-guionista/bin/python -I -m guionista validar-entrada fabrica/episodios/001-arqueologos-del-futuro` corre THE SYSTEM SHALL salir con 0 e imprimir la línea `id: 001` y una línea que empieza con `ids: F01 C01 `.
- [ ] WHEN se lee la tabla de afirmaciones del ep. 001 THE SYSTEM SHALL marcar `F01` (tipo «Ficción didáctica») como ficción y `C10` (tipo «Hecho sobre un libro de ficción») como no ficción.
- [ ] WHEN se lee un `fuentes.md` con el formato del ep. 002 (encabezado «Redacción permitida», IDs `A01`…, un ID con `**`, texto después de la tabla) THE SYSTEM SHALL devolver cada fila con sus columnas leídas por posición y el ID sin `**`.
- [ ] WHEN el directorio del episodio no existe, falta `fuentes.md` o la tabla de afirmaciones no tiene filas válidas THE SYSTEM SHALL salir con 2 e imprimir en stderr una línea que empieza con `error:` y nombra el problema.
- [ ] WHEN `validar-entrada` corre sobre `fabrica/guionista/tests/fixtures/episodio-prueba` con `--narrativa` apuntando a su `narrativa.md` THE SYSTEM SHALL imprimir exactamente la línea `ids: A01 A02 A03`.
- [ ] WHEN la suite de pruebas, `ruff check` y `ruff format --check` corren sobre `fabrica/guionista` THE SYSTEM SHALL salir con 0 en los tres.

**Verify**
```bash
.venv-guionista/bin/python -I -m pytest fabrica/guionista/tests -q                 # expect: exit 0, 0 failed
.venv-guionista/bin/python -I -m guionista validar-entrada fabrica/episodios/001-arqueologos-del-futuro | grep -qx 'id: 001'          # expect: exit 0
.venv-guionista/bin/python -I -m guionista validar-entrada fabrica/episodios/001-arqueologos-del-futuro | grep -q '^ids: F01 C01 '    # expect: exit 0
.venv-guionista/bin/python -I -m guionista validar-entrada fabrica/guionista/tests/fixtures/episodio-prueba --narrativa fabrica/guionista/tests/fixtures/episodio-prueba/narrativa.md | grep -qx 'ids: A01 A02 A03'   # expect: exit 0
status=0; .venv-guionista/bin/python -I -m guionista validar-entrada fabrica/guionista/tests/fixtures/no-existe 2>/dev/null || status=$?; test "$status" -eq 2   # expect: exit 0 — 2 = error de entrada (la prueba test_cli_error_sale_2 comprueba además el mensaje «error: no existe el directorio», que distingue este 2 de un error de uso)
.venv-guionista/bin/ruff check fabrica/guionista                                   # expect: exit 0
.venv-guionista/bin/ruff format --check fabrica/guionista                          # expect: exit 0
```

**Checkpoint**
```bash
git add fabrica/guionista/guionista/modelos.py fabrica/guionista/guionista/expediente.py fabrica/guionista/guionista/cli.py fabrica/guionista/tests/conftest.py fabrica/guionista/tests/test_expediente.py
git commit -m "E1-T2: modelos, lectura del expediente y validar-entrada"
git tag guionista-paso-02
```

---

#### Step 3 — Gateway: núcleo, backend falso, salida estructurada, caché y trazas

**Do**

Crea cinco archivos. La configuración (`fabrica/guionista/guionista.toml`) y los prompts
(`guionista/prompts/*.md`) ya están en disco (§19.6).

- `guionista/config.py`:
  - `class ErrorConfiguracion(Exception)`.
  - `@dataclass(frozen=True) class ConfigEtapa: backend: str; modelo: str; max_tokens: int`.
  - `@dataclass(frozen=True) class Config` con `raiz: Path`, `dir_cache: Path`, `intentos: int`, `espera_inicial_s: float`, `backends: dict[str, dict]`, `etapas: dict[str, ConfigEtapa]`, `tolerancia: float`, `ruta_casos: Path`, `ruta_linea_base: Path`; métodos `etapa(nombre) -> ConfigEtapa` y `backend(nombre) -> dict` que lanzan `ErrorConfiguracion("etapa desconocida: X")` / `("backend desconocido: X")`.
  - `cargar_config(ruta: Path = RUTA_CONFIG, raiz: Path = RAIZ_REPO) -> Config`: lee con `tomllib`; archivo inexistente o TOML inválido → `ErrorConfiguracion`; las rutas de `[cache]` y `[evaluacion]` se resuelven contra `raiz`. Las tablas son las de `guionista.toml` (§19.6).
- `guionista/plantillas.py`:
  - `DIR_PROMPTS = Path(__file__).parent / "prompts"`; `PATRON_VARIABLE = re.compile(r"\{\{([a-z_]+)\}\}")`.
  - `@dataclass(frozen=True) class Plantilla(nombre: str, version: int, sistema: str, mensaje: str)` con `variables() -> set[str]` y `render(**valores: str) -> tuple[str, str]`: si una variable de la plantilla no está en `valores` → `ErrorConfiguracion("plantilla X: faltan variables: a, b")`; si no, reemplaza cada `{{nombre}}` en sistema y mensaje (las variables sobrantes se ignoran).
  - `cargar_plantilla(nombre: str, dir_prompts: Path = DIR_PROMPTS) -> Plantilla`: lee `<dir>/<nombre>.md`; la primera línea debe cumplir `^version: (\d+)$`; luego una línea exactamente `# sistema` y más adelante una exactamente `# mensaje`; el texto entre marcas, sin saltos de línea al borde, es `sistema` y `mensaje`. Cualquier desvío → `ErrorConfiguracion` que nombra el archivo.
  - `esquema_de(modelo: type[BaseModel]) -> str` = `json.dumps(modelo.model_json_schema(), ensure_ascii=False, indent=1)`.
- `guionista/llm/__init__.py`:
  - `class Peticion(BaseModel)`: `sistema`, `mensaje`, `modelo`, `max_tokens`, `etapa`.
  - `class Respuesta(BaseModel)`: `texto: str`, `modelo: str`, `tokens_entrada: int = 0`, `tokens_salida: int = 0`, `costo_usd: float | None = None`, `latencia_s: float = 0.0`, `desde_cache: bool = False`.
  - `class ErrorLLM(Exception)`, `class ErrorReintentable(ErrorLLM)`, `class ErrorDefinitivo(ErrorLLM)`.
  - `class Backend(Protocol)`: `nombre: str`; `completar(self, peticion: Peticion) -> Respuesta`.
  - `class BackendFalso` (`nombre = "falso"`): `__init__(self, directorio: Path)`; guarda `self.peticiones: list[Peticion]` y un contador por etapa. `completar` lee `<directorio>/<etapa>.json` (si falta → `ErrorDefinitivo("falso: no hay respuestas para la etapa X en DIR")`; debe ser un arreglo JSON no vacío); la llamada k de esa etapa recibe el elemento `min(k, n − 1)`: si es un string se devuelve tal cual, si no `json.dumps(elemento, ensure_ascii=False)`. `latencia_s=0.0`, tokens 0, `costo_usd=None`.
  - `crear_backend(nombre: str, config: Config) -> Backend`: `"falso"` → `BackendFalso(config.raiz / config.backend("falso")["dir"])`; cualquier otro → `ErrorConfiguracion("backend desconocido: X")` (el paso 4 agrega los reales).
- `guionista/llm/estructurado.py`:
  - `class Gateway` con `__init__(self, config, *, backend_forzado=None, modelo_forzado=None, ruta_trazas: Path | None = None, backends: dict[str, Backend] | None = None, dormir=time.sleep)`; atributos públicos `ruta_trazas` (mutable) y `ultima_respuesta: Respuesta | None`. Cachea una instancia por nombre de backend (`backends` permite inyectar dobles en las pruebas).
  - `resolver(etapa) -> tuple[Backend, str, int]`: backend = `backend_forzado` o el de la etapa; modelo = `modelo_forzado`, o la clave `modelo` de la sección del backend forzado si se forzó uno distinto, o el modelo de la etapa. Si el backend es `openai-compatible` y el modelo es `opus` o `sonnet` → `ErrorConfiguracion("openai-compatible necesita --modelo o backends.openai-compatible.modelo")`.
  - `completar(etapa, sistema, mensaje, version_prompt, *, usar_cache=True, reparacion=False) -> Respuesta`: si `usar_cache` y el backend no es `falso`, busca `config.dir_cache / f"{clave}.json"` con `clave = sha256(json.dumps([backend, modelo, sistema, mensaje, version_prompt], ensure_ascii=False))`; acierto → `Respuesta(..., desde_cache=True)` sin llamar. Si no, llama con hasta `config.intentos` reintentos ante `ErrorReintentable`, durmiendo `espera_inicial_s * 2**n` con `dormir`; el último error se propaga. Guarda en caché (crea la carpeta) y, si hay `ruta_trazas`, agrega una línea JSON con las claves de §4 en ese orden (`ts` = `datetime.now(UTC).isoformat(timespec="seconds")`). Actualiza `ultima_respuesta`.
  - `pedir[M: BaseModel](etapa, salida: type[M], sistema, mensaje, version_prompt, *, usar_cache=True) -> M` (sintaxis de tipos de PEP 695): `salida.model_validate(extraer_json(r.texto))`; ante `ValueError` (incluye `ValidationError`) hace **una** petición de reparación con el mismo sistema y `mensaje + "\n\nTu respuesta anterior no cumple el esquema.\nError: <error>\nRespuesta anterior:\n<texto>\nDevuelve SOLO el objeto JSON corregido."` y `reparacion=True`; si vuelve a fallar → `ErrorDefinitivo("<etapa>: la respuesta no cumple el esquema tras una reparación: <error>")`.
  - `extraer_json(texto) -> dict`: desde cada `{`, en orden, intenta `json.JSONDecoder().raw_decode`; devuelve el primer `dict`; si no hay → `ValueError("no hay un objeto JSON en la respuesta")`.
- `tests/test_gateway.py`: un `config` de prueba vía `cargar_config()` + `dataclasses.replace(config, dir_cache=tmp_path / "cache", espera_inicial_s=0.0)`; directorios de respuestas falsas escritos en `tmp_path`; un doble de backend (`nombre = "doble"`) inyectado con `backends=` para caché y reintentos. Cubre cada criterio de abajo, más: cada archivo de `prompts/` carga con `cargar_plantilla`, y `render` sin una variable lanza `ErrorConfiguracion`. Una prueba usa la configuración **real sin modificar**: `crear_backend("falso", cargar_config()).completar(Peticion(sistema="s", mensaje="m", modelo="sonnet", max_tokens=256, etapa="diagnostico"))` y comprueba que `json.loads(respuesta.texto) == {"ok": True}` (así queda probado que `[backends.falso] dir` de `guionista.toml` apunta a `tests/fixtures/respuestas/`).

**Done when**
- [ ] WHEN `Gateway.pedir` recibe del backend falso un texto con un objeto JSON rodeado de prosa THE SYSTEM SHALL devolver el modelo pydantic validado y agregar exactamente una línea a `trazas.jsonl` con las claves `ts`, `etapa`, `backend`, `modelo`, `latencia_s`, `tokens_entrada`, `tokens_salida`, `costo_usd`, `desde_cache`, `version_prompt` y `reparacion`; WHEN `crear_backend("falso", cargar_config())`, con el `guionista.toml` real, completa una petición de la etapa `diagnostico` THE SYSTEM SHALL devolver un texto cuyo JSON es `{"ok": true}`.
- [ ] WHEN la primera respuesta no valida contra el modelo y la segunda sí THE SYSTEM SHALL hacer exactamente una petición de reparación y devolver el modelo válido; WHEN ambas fallan THE SYSTEM SHALL lanzar `ErrorDefinitivo`.
- [ ] WHEN la misma petición (backend, modelo, sistema, mensaje y versión de prompt) se hace dos veces por un backend que no es `falso` THE SYSTEM SHALL llamar al backend una sola vez y devolver `desde_cache=True` la segunda, con un archivo `.json` nombrado por el sha256 dentro del directorio de caché configurado.
- [ ] WHEN un backend lanza `ErrorReintentable` dos veces y luego responde THE SYSTEM SHALL devolver la respuesta tras 3 llamadas; WHEN lo lanza 3 veces THE SYSTEM SHALL propagar `ErrorReintentable`.
- [ ] WHEN se carga cada archivo de `fabrica/guionista/guionista/prompts/` THE SYSTEM SHALL leer su línea `version: N` y sus secciones `# sistema` y `# mensaje`, y `render` SHALL lanzar `ErrorConfiguracion` si falta una variable `{{nombre}}`.
- [ ] WHEN la suite de pruebas, `ruff check` y `ruff format --check` corren sobre `fabrica/guionista` THE SYSTEM SHALL salir con 0 en los tres.

**Verify**
```bash
.venv-guionista/bin/python -I -m pytest fabrica/guionista/tests -q                 # expect: exit 0, 0 failed
.venv-guionista/bin/python -I -m guionista --version | grep -qx 'guionista 0.1.0'   # expect: exit 0 — el gate del paso 1 sigue verde
.venv-guionista/bin/ruff check fabrica/guionista                                   # expect: exit 0
.venv-guionista/bin/ruff format --check fabrica/guionista                          # expect: exit 0
```

**Checkpoint**
```bash
git add fabrica/guionista/guionista/config.py fabrica/guionista/guionista/plantillas.py fabrica/guionista/guionista/llm/__init__.py fabrica/guionista/guionista/llm/estructurado.py fabrica/guionista/tests/test_gateway.py
git commit -m "E1-T3: gateway, backend falso, salida estructurada, caché y trazas"
git tag guionista-paso-03
```

---

#### Step 4 — Backends claude-code y openai-compatible + `diagnostico`

**Do**

- `guionista/llm/claude_code.py` — `class BackendClaudeCode` (`nombre = "claude-code"`), `__init__(self, comando: list[str], timeout_s: float)`. `completar`:
  - escribe el sistema en `sistema.md` dentro de un `tempfile.TemporaryDirectory()` y crea **otro** `TemporaryDirectory()` vacío que será el `cwd` (así `claude` no carga el `CLAUDE.md` del repo);
  - argv = `[*comando, "-p", "--output-format", "json", "--model", modelo, "--system-prompt-file", <ruta de sistema.md>, "--tools", "", "--disallowedTools", "mcp__*", "--max-turns", "1", "--no-session-persistence"]` — **nunca** `--bare` (exige API key);
  - `subprocess.run(argv, input=mensaje, capture_output=True, text=True, cwd=<vacío>, timeout=timeout_s, check=False)`; mide la latencia con `time.monotonic()`;
  - `FileNotFoundError` → `ErrorDefinitivo("no se encontró el comando de Claude Code: …")`; `subprocess.TimeoutExpired` → `ErrorReintentable`; stdout que no es un objeto JSON → `ErrorDefinitivo("claude devolvió algo que no es JSON (exit N): <cola de stderr>")`; `is_error` verdadero o `subtype` distinto de `"success"` → `ErrorReintentable("claude: <subtype>")`; `result` ausente o no string → `ErrorDefinitivo`;
  - `tokens_entrada` = `input_tokens + cache_creation_input_tokens + cache_read_input_tokens` de `usage` (los ausentes valen 0), `tokens_salida` = `output_tokens`, `costo_usd` = `total_cost_usd` si es número, si no `None`.
- `guionista/llm/openai_compatible.py` — `class BackendOpenAICompatible` (`nombre = "openai-compatible"`), `__init__(self, base_url: str, api_key_env: str | None, timeout_s: float, transport: httpx.BaseTransport | None = None)`. `completar` hace `POST {base_url sin "/" final}/chat/completions` con el cuerpo JSON `{"model": modelo, "messages": [{"role": "system", "content": sistema}, {"role": "user", "content": mensaje}], "max_tokens": max_tokens}`; agrega `Authorization: Bearer <clave>` solo si `os.environ.get(api_key_env)` existe. 429 o ≥ 500 → `ErrorReintentable`; otro ≥ 400 → `ErrorDefinitivo`; `httpx.TimeoutException`/`httpx.TransportError` → `ErrorReintentable`; texto = `choices[0].message.content` (si falta → `ErrorDefinitivo`); `usage.prompt_tokens`/`completion_tokens` leídos defensivamente (los campos `usage` de Ollama no están verificados: si faltan, 0); `costo_usd=None`.
- `guionista/llm/__init__.py` — `crear_backend` agrega `"claude-code"` (`comando`, `timeout_s` de su sección) y `"openai-compatible"` (`base_url`, `api_key_env`, `timeout_s`), con imports locales dentro de la función.
- `guionista/cli.py` — agrega la opción global `--config` (`type=Path`, por defecto `RUTA_CONFIG`) y el subcomando `diagnostico [--backend {falso,claude-code,openai-compatible}] [--modelo M]`: carga la config, crea un `Gateway` con el backend forzado, carga la plantilla `diagnostico`, `pedir("diagnostico", Diagnostico, ..., usar_cache=False)`; si `ok` imprime `diagnostico: ok (backend B, modelo M, latencia X.X s)` y sale 0; si `ok` es falso imprime `diagnostico: el backend respondió ok=false` y sale 1. `main` agrega: `ErrorConfiguracion` → `error: …` en stderr y 2; `ErrorLLM` → `error: backend: …` en stderr y 4.
- `tests/test_backends.py` — escribe en `tmp_path` un `claude` falso ejecutable (shebang `#!<sys.executable> -I`, `os.chmod` 0o755) que guarda su argv, su `os.getcwd()` y su stdin en archivos y responde según una variable de entorno de la prueba (éxito, `subtype` de error, texto no JSON); comprueba los flags, que el cwd no es `RAIZ_REPO` y no contiene `CLAUDE.md`, y el mapeo de `usage`. Comprueba el contrato de nombres: las `choices` de `--backend` en `cli.py` son exactamente `set(cargar_config().backends)` (`falso`, `claude-code`, `openai-compatible`). Usa `httpx.MockTransport` para 200/429/400 y `monkeypatch.setenv`/`delenv` para la clave. Corre `diagnostico` por CLI con `--backend falso`, y con `--config` apuntando a un toml en `tmp_path` cuyo `comando` es el `claude` falso que responde `error_during_execution` (espera exit 4).

**Done when**
- [ ] WHEN el backend claude-code corre contra un ejecutable `claude` falso THE SYSTEM SHALL pasarle `-p`, `--output-format json`, `--model` con el alias de la etapa, `--system-prompt-file`, `--tools ""`, `--disallowedTools mcp__*`, `--max-turns 1` y `--no-session-persistence`, enviar el mensaje por stdin, correrlo con cwd en un directorio temporal vacío distinto de la raíz del repo y llevar `result`, `usage` y `total_cost_usd` a la `Respuesta`.
- [ ] WHEN el `claude` falso responde con un `subtype` distinto de `success` THE SYSTEM SHALL lanzar `ErrorReintentable`; WHEN imprime algo que no es JSON THE SYSTEM SHALL lanzar `ErrorDefinitivo`.
- [ ] WHEN el backend openai-compatible recibe por `httpx.MockTransport` un 200, un 429 o un 400 THE SYSTEM SHALL devolver `choices[0].message.content`, lanzar `ErrorReintentable` o lanzar `ErrorDefinitivo`, respectivamente, y SHALL enviar `Authorization: Bearer` solo si la variable que nombra `api_key_env` existe.
- [ ] WHEN `.venv-guionista/bin/python -I -m guionista diagnostico --backend falso` corre THE SYSTEM SHALL imprimir una línea que empieza con `diagnostico: ok` y salir con 0.
- [ ] WHEN el backend falla con `ErrorLLM` durante `diagnostico` (un `claude` falso que responde `subtype` `error_during_execution`) THE SYSTEM SHALL salir con 4 e imprimir en stderr una línea que empieza con `error:`.
- [ ] WHEN la suite de pruebas, `ruff check` y `ruff format --check` corren sobre `fabrica/guionista` THE SYSTEM SHALL salir con 0 en los tres.

**Verify**
```bash
.venv-guionista/bin/python -I -m pytest fabrica/guionista/tests -q                 # expect: exit 0, 0 failed
.venv-guionista/bin/python -I -m guionista diagnostico --backend falso | grep -q '^diagnostico: ok'   # expect: exit 0 — ejerce config + plantilla + gateway + falso por el CLI real
.venv-guionista/bin/ruff check fabrica/guionista                                   # expect: exit 0
.venv-guionista/bin/ruff format --check fabrica/guionista                          # expect: exit 0
```

**Checkpoint**
```bash
git add fabrica/guionista/guionista/llm/claude_code.py fabrica/guionista/guionista/llm/openai_compatible.py fabrica/guionista/guionista/llm/__init__.py fabrica/guionista/guionista/cli.py fabrica/guionista/tests/test_backends.py
git commit -m "E1-T4: backends claude-code y openai-compatible, diagnostico"
git tag guionista-paso-04
```

---

#### Step 5 — Chequeos de plan (C03, C04, C05, C08, C09)

**Do**

- `guionista/chequeos/__init__.py`: `errores(violaciones)`, `avisos(violaciones)` (filtran por severidad) y `tabla_markdown(violaciones) -> str`: encabezado `| Código | Severidad | Escena | Bloque | Alcance | Detalle |`, separador, una fila por violación (errores primero, luego por escena y código; `—` para escena o bloque nulos) o el texto `Sin violaciones.` si la lista está vacía.
- `guionista/chequeos/plan.py`, funciones puras sobre los modelos de §4:
  - `c03_hilos(escaleta)`: recorre las escenas en orden; un hilo cerrado en la escena i que no se abrió en una escena < i → error (escena = la que cierra); un hilo abierto que ninguna escena posterior cierra → error (escena = la que abre). Abrir y cerrar en la misma escena es error.
  - `c04_humor(escaleta)`: cada ID de `preparaciones` de la escena i debe estar en `remates` de alguna escena j ≥ i; si no → error (escena i).
  - `c05_cambio_valor(escaleta)`: un aviso por escena con `carga_inicial == carga_final`; si las que cambian / n < 0,7 → un error con `escena=None` que dice cuántas cambian.
  - `c08_tension(escaleta)`: con n escenas e `inicio = n - math.ceil(0.4 * n)`, error si ninguna escena con índice ≥ `inicio` tiene la tensión máxima; error si hay tres escenas seguidas con la misma tensión.
  - `c09_hitos(biblia, escaleta)`: por cada hito de `biblia.hitos`, error si ninguna ficha lo lista; error por cada afirmación del hito que no está en la unión de `afirmaciones` de las fichas que lo listan.
  - `chequear_plan(biblia, escaleta) -> list[Violacion]` = concatenación en orden de código. Todas con `alcance="plan"`.
- `tests/test_chequeos_plan.py`: arma el plan de `tests/fixtures/respuestas/` (biblia.json[0] con `hitos` = hitos.json[0]["hitos"], escaleta.json[0]) y comprueba cero errores; luego lo altera con `model_copy(update=...)` para disparar cada código, incluidos los bordes (hilo abierto y cerrado en la misma escena; tensión máxima repetida al principio y al final → sin error C08).

**Done when**
- [ ] WHEN una escaleta abre el hilo `T01` y ninguna escena posterior lo cierra, o una escena cierra un hilo que no se abrió antes THE SYSTEM SHALL devolver una violación `C03` con severidad `error` y alcance `plan`.
- [ ] WHEN un chiste se prepara en una escena y su remate no aparece en esa escena ni en una posterior THE SYSTEM SHALL devolver una violación `C04` con severidad `error`.
- [ ] WHEN menos del 70 % de las escenas cambian de carga THE SYSTEM SHALL devolver una violación `C05` con severidad `error`, además de un `C05` con severidad `aviso` por cada escena sin cambio.
- [ ] WHEN la tensión máxima no aparece en ninguna escena con índice ≥ n − ceil(0,4·n), o tres escenas seguidas tienen la misma tensión THE SYSTEM SHALL devolver una violación `C08` con severidad `error`.
- [ ] WHEN un hito no aparece en ninguna ficha, o una de sus afirmaciones no está en ninguna de las fichas que lo llevan THE SYSTEM SHALL devolver una violación `C09` con severidad `error`; WHEN `chequear_plan` corre sobre la biblia, los hitos y la escaleta de `tests/fixtures/respuestas/` THE SYSTEM SHALL devolver cero errores.
- [ ] WHEN la suite de pruebas, `ruff check` y `ruff format --check` corren sobre `fabrica/guionista` THE SYSTEM SHALL salir con 0 en los tres.

**Verify**
```bash
.venv-guionista/bin/python -I -m pytest fabrica/guionista/tests -q                 # expect: exit 0, 0 failed
.venv-guionista/bin/ruff check fabrica/guionista                                   # expect: exit 0
.venv-guionista/bin/ruff format --check fabrica/guionista                          # expect: exit 0
```

**Checkpoint**
```bash
git add fabrica/guionista/guionista/chequeos/__init__.py fabrica/guionista/guionista/chequeos/plan.py fabrica/guionista/tests/test_chequeos_plan.py
git commit -m "E1-T5: chequeos de plan"
git tag guionista-paso-05
```

---

#### Step 6 — `planear`: biblia, hitos, escaleta y reparación de plan

**Do**

- `guionista/etapas/__init__.py`: `PALABRAS_POR_MINUTO = 169`; `formatear_afirmaciones(afirmaciones) -> str` (una línea `A01 — <redaccion>` por afirmación; las ficciones terminan en ` (ficción: organiza, no prueba)`; **nunca** fuentes ni estado); `json_de(modelo) -> str` (`model_dump_json(indent=1)`); `siguiente_version(dir_episodio) -> str` (`v1` si no hay `historia/v\d+`, si no el máximo + 1); `palabras_objetivo(segundos) -> int` (`round(segundos / 60 * 169)`); `duracion_texto(segundos) -> str` (`"480 segundos"`).
- `guionista/etapas/planificacion.py`:
  - `crear_biblia(gateway, expediente) -> Biblia` — plantilla `biblia` con `narrativa`, `brief`, `afirmaciones`, `duracion_objetivo` (de `meta["duracion_objetivo_segundos"]`, 480 si falta), `esquema`.
  - `crear_hitos(gateway, expediente, biblia) -> list[Hito]` — plantilla `hitos` (`PlanHitos`).
  - `crear_escaleta(gateway, expediente, biblia) -> Escaleta` — plantilla `escaleta` con `palabras_objetivo`.
  - `reparar_escaleta(gateway, expediente, biblia, escaleta, violaciones) -> Escaleta` — plantilla `reparar`, etapa `reparar_escaleta`, `alcance="plan"`, instrucción «Devuelve la escaleta completa corregida; conserva los IDs de escena y todo lo que no está implicado en las violaciones.», `contexto` = biblia JSON + afirmaciones, `original` = escaleta JSON, `violaciones` = `tabla_markdown`.
  - `render_biblia_md(biblia)` y `render_escaleta_md(escaleta)` — markdown legible para Felipe: la escaleta con `## S01 · <título>` por escena (pregunta local, expectativa → resultado, giro, carga, tensión, hilos, chistes, afirmaciones, hitos) y una sección `## Curva de tensión` con una línea `S01 · 3` por escena.
  - `planear(gateway, expediente) -> tuple[Path, list[Violacion]]`: crea `historia/vN/`, fija `gateway.ruta_trazas = vN/trazas.jsonl`, biblia → hitos (se guardan en `biblia.hitos`) → escaleta → `chequear_plan` → hasta 2 rondas de `reparar_escaleta` mientras haya errores. Escribe `biblia.json`, `biblia.md`, `escaleta.json`, `escaleta.md` e `informe-plan.md` (`# Informe del plan vN`, `Errores: E · Avisos: A · Rondas de reparación: R`, `tabla_markdown`). Devuelve la carpeta y las violaciones finales. Las variantes llegan en el paso 7 **después** de estas rondas.
- `guionista/cli.py`: subcomando `planear DIR_EPISODIO [--backend] [--modelo] [--narrativa]` → imprime `plan: <carpeta>` y `errores: E · avisos: A`; sale 3 si hay errores.
- `tests/test_planear.py`: **copia el directorio completo** `tests/fixtures/respuestas/` a `tmp_path` antes de sobrescribir archivos (así el paso 7, que agrega etapas, no rompe estas pruebas); prueba por la función (con el `BackendFalso` inyectado para leer sus `peticiones`) y por el CLI. Casos: corrida limpia; segunda corrida → `v2` con `v1` intacta (hash de cada archivo); `MARCADOR-NARRATIVA-PRUEBA` en las peticiones de `biblia` y `escaleta`; escaleta con C08 + `reparar_escaleta.json` que la corrige → exit 0; escaleta con C08 + `reparar_escaleta.json` que la deja igual → exit 3 e `informe-plan.md` con `C08`; las tres primeras líneas de `trazas.jsonl` con `etapa` `biblia`, `hitos`, `escaleta`.

**Done when**
- [ ] WHEN `planear` corre con `--backend falso` sobre una copia de `episodio-prueba` THE SYSTEM SHALL crear `historia/v1/` con `biblia.json`, `biblia.md`, `escaleta.json`, `escaleta.md`, `informe-plan.md` y `trazas.jsonl`, salir con 0 y dejar idéntico byte a byte todo archivo que el episodio tenía antes.
- [ ] WHEN `planear` corre por segunda vez sobre el mismo episodio THE SYSTEM SHALL crear `historia/v2/` sin modificar `historia/v1/`.
- [ ] WHEN se arman los prompts de biblia y escaleta THE SYSTEM SHALL incluir el texto completo del archivo de narrativa recibido (la prueba encuentra `MARCADOR-NARRATIVA-PRUEBA` en las peticiones que registró el backend falso).
- [ ] WHEN la escaleta devuelta viola `C08` y la respuesta de `reparar_escaleta` la corrige THE SYSTEM SHALL escribir la escaleta reparada y salir con 0; WHEN dos rondas de reparación dejan errores THE SYSTEM SHALL listarlos en `informe-plan.md` y salir con 3.
- [ ] WHEN se lee `trazas.jsonl` de una corrida sin reparaciones THE SYSTEM SHALL tener una línea JSON por llamada al backend, y sus tres primeras líneas SHALL tener `etapa` igual a `biblia`, `hitos` y `escaleta`, en ese orden.
- [ ] WHEN la suite de pruebas, `ruff check` y `ruff format --check` corren sobre `fabrica/guionista` THE SYSTEM SHALL salir con 0 en los tres.

**Verify**
```bash
.venv-guionista/bin/python -I -m pytest fabrica/guionista/tests -q                 # expect: exit 0, 0 failed
d="$(mktemp -d)" && cp -R fabrica/guionista/tests/fixtures/episodio-prueba "$d/ep" && .venv-guionista/bin/python -I -m guionista planear "$d/ep" --backend falso --narrativa "$d/ep/narrativa.md" && test -f "$d/ep/historia/v1/escaleta.json" && test -f "$d/ep/historia/v1/trazas.jsonl"   # expect: exit 0 — el CLI real sobre una copia fuera del repo
.venv-guionista/bin/ruff check fabrica/guionista                                   # expect: exit 0
.venv-guionista/bin/ruff format --check fabrica/guionista                          # expect: exit 0
```

**Checkpoint**
```bash
git add fabrica/guionista/guionista/etapas/__init__.py fabrica/guionista/guionista/etapas/planificacion.py fabrica/guionista/guionista/cli.py fabrica/guionista/tests/test_planear.py
git commit -m "E1-T6: planear (biblia, hitos, escaleta, reparación de plan)"
git tag guionista-paso-06
```

---

#### Step 7 — Aperturas, variantes y juez de selección

**Do**

- `guionista/etapas/variantes.py`:
  - `crear_aperturas(gateway, expediente, biblia, escaleta) -> Aperturas` — plantilla `aperturas`; si los tipos no son exactamente {`escena`, `contradiccion`, `prueba`} → `ErrorDefinitivo("aperturas: se esperan escena, contradiccion y prueba")`.
  - `crear_variantes(gateway, biblia, escaleta) -> list[VariantesEscena]` — una llamada por ficha (plantilla `variantes`, etapa `variantes`); fuerza `id` = id de la ficha en ambas variantes. Un `giro` vacío no pasa la validación de `FichaEscena` y dispara la reparación del gateway.
  - `seleccionar(gateway, biblia, aperturas, variantes) -> Seleccion` — plantilla `juez-seleccion`, etapa `juez_seleccion`.
  - `aplicar_seleccion(escaleta, variantes, seleccion) -> Escaleta` — por cada ficha k, la variante del `indice` elegido para su id (0 si el juez no la nombra), con el id original; ignora IDs que no existen.
  - `render_aperturas_md(aperturas, seleccion) -> str` — las tres aperturas (`## Apertura: escena`…), la elegida marcada con `(elegida)`, la justificación de la apertura y una tabla escena → índice → justificación.
- `guionista/etapas/planificacion.py`: en `planear`, si tras las rondas de reparación **no** quedan errores: aperturas → variantes → selección → `aplicar_seleccion` → `chequear_plan` → hasta 2 rondas de `reparar_escaleta`; escribe además `aperturas.json` (`{"aperturas": …, "seleccion": …}`) y `aperturas.md`. Si quedan errores antes de las variantes, las omite y sale 3 como en el paso 6.
- `tests/test_variantes.py`: copia completa de `tests/fixtures/respuestas/` a `tmp_path`; casos: corrida limpia con `aperturas.md`/`aperturas.json`; selección con `indice` 1 para `S02` (escribiendo un `juez_seleccion.json` propio) → `escaleta.json` tiene el título de la segunda variante y el id `S02`; variante con `giro` `""` dos veces → exit 4; escaleta con errores no reparables → sin `aperturas.md` y exit 3.

**Done when**
- [ ] WHEN `planear` corre con `--backend falso` sobre una copia de `episodio-prueba` THE SYSTEM SHALL escribir además `aperturas.json` y `aperturas.md`, con las tres aperturas de tipos `escena`, `contradiccion` y `prueba`, la elegida marcada y la justificación del juez.
- [ ] WHEN el juez de selección elige el índice 1 para `S02` THE SYSTEM SHALL escribir en `escaleta.json` la segunda variante de `S02` conservando el id `S02`, y la variante 0 en las escenas que el juez no nombra.
- [ ] WHEN una variante llega con `giro` vacío THE SYSTEM SHALL hacer la petición de reparación del gateway y, si sigue vacío, salir con 4.
- [ ] WHEN la escaleta queda con errores de plan después de las rondas de reparación previas a las variantes THE SYSTEM SHALL omitir aperturas y variantes, listar los errores en `informe-plan.md` y salir con 3.
- [ ] WHEN la suite de pruebas, `ruff check` y `ruff format --check` corren sobre `fabrica/guionista` THE SYSTEM SHALL salir con 0 en los tres.

**Verify**
```bash
.venv-guionista/bin/python -I -m pytest fabrica/guionista/tests -q                 # expect: exit 0, 0 failed
d="$(mktemp -d)" && cp -R fabrica/guionista/tests/fixtures/episodio-prueba "$d/ep" && .venv-guionista/bin/python -I -m guionista planear "$d/ep" --backend falso --narrativa "$d/ep/narrativa.md" && test -f "$d/ep/historia/v1/aperturas.md" && test -f "$d/ep/historia/v1/aperturas.json"   # expect: exit 0
.venv-guionista/bin/ruff check fabrica/guionista                                   # expect: exit 0
.venv-guionista/bin/ruff format --check fabrica/guionista                          # expect: exit 0
```

**Checkpoint**
```bash
git add fabrica/guionista/guionista/etapas/variantes.py fabrica/guionista/guionista/etapas/planificacion.py fabrica/guionista/tests/test_variantes.py
git commit -m "E1-T7: aperturas, variantes y juez de selección"
git tag guionista-paso-07
```

---

#### Step 8 — Escritura escena a escena con memoria

**Do**

- `guionista/intenciones.py`: `leer_intenciones(ruta: Path = RUTA_VOZ_DIRIGIDA) -> frozenset[str]` — `ast.parse` del archivo; busca en el cuerpo del módulo una asignación a `INTENCIONES` cuyo valor es un `ast.Dict` y devuelve sus claves `ast.Constant` string. Si no la encuentra → `ErrorConfiguracion("no se encontró INTENCIONES en …")`. **Nunca importa el módulo** (importa numpy).
- `guionista/etapas/escritura.py`:
  - `escribir_escenas(gateway, expediente, biblia, escaleta, apertura: str | None, intenciones) -> tuple[Guion, list[str]]`: para cada ficha k, plantilla `escena` (etapa `escena`) con `biblia` (JSON), `ficha` (JSON), `memoria` (líneas `S01: <resumen>` de las escenas anteriores, o `— (es la primera escena)`), `hilos_abiertos` (`T01 — <descripción>` de los hilos abiertos en escenas < k y no cerrados en escenas < k, o `—`), `apertura` (el texto solo si k = 0, si no `—`), `afirmaciones` (`formatear_afirmaciones` de **todas** las del expediente: solo ID y redacción), `intenciones` (ordenadas, separadas por coma), `palabras_escena` (`round(palabras_objetivo(segundos) / n)`), `esquema` (`EscenaEscrita`). Fuerza `escena.id` = id de la ficha. Devuelve el `Guion` (cabecera desde la biblia: `titulo` = `meta["titulo_trabajo"]`, `pregunta`, `promesa`, `antes`, `despues`, `transferencia`, `forma`) y los resúmenes.
- `tests/test_escritura.py`: usa las respuestas de `tests/fixtures/respuestas/` y el plan de esas mismas respuestas; lee las `peticiones` del `BackendFalso` para comprobar memoria, hilos, apertura y afirmaciones; prueba el reemplazo de id con un directorio propio; prueba `leer_intenciones` sobre el `voz_dirigida.py` real **en un subproceso** `[sys.executable, "-I", "-c", ...]` que imprime si `numpy` quedó en `sys.modules`.

**Done when**
- [ ] WHEN `escribir_escenas` corre con las respuestas falsas de `tests/fixtures/respuestas/` THE SYSTEM SHALL devolver un `Guion` con las escenas en el orden y con los ids de la escaleta (`S01` a `S04`) y la cabecera copiada de la biblia.
- [ ] WHEN se arma el prompt de la escena k THE SYSTEM SHALL incluir los resúmenes de las escenas 1 a k−1 en orden, los hilos abiertos antes de k y aún sin cerrar, y la apertura elegida solo en la primera escena.
- [ ] WHEN el prompt lista afirmaciones THE SYSTEM SHALL incluir solo el ID y la redacción (nunca fuentes ni estado), y marcar las ficciones con «(ficción: organiza, no prueba)».
  - **Cambiado el 07-12-2026:** el estado se pasa como «[cautela: …]» cuando dice algo más que «verificado» (hipótesis, parcial, «no decir…», falta de fuente); ocultarlo hacía que escritor y juez narraran como firme lo que el expediente había matizado. Las fuentes siguen sin pasarse.
- [ ] WHEN el LLM devuelve una escena con un `id` distinto del de su ficha THE SYSTEM SHALL reemplazarlo por el id de la ficha.
- [ ] WHEN `leer_intenciones` lee `fabrica/herramientas/voz_dirigida.py` con `ast` THE SYSTEM SHALL devolver un conjunto que contiene `apertura`, `informa`, `giro` y `cierre` sin importar ese módulo (`numpy` no aparece en `sys.modules` del subproceso de prueba).
- [ ] WHEN la suite de pruebas, `ruff check` y `ruff format --check` corren sobre `fabrica/guionista` THE SYSTEM SHALL salir con 0 en los tres.

**Verify**
```bash
.venv-guionista/bin/python -I -m pytest fabrica/guionista/tests -q                 # expect: exit 0, 0 failed
.venv-guionista/bin/ruff check fabrica/guionista                                   # expect: exit 0
.venv-guionista/bin/ruff format --check fabrica/guionista                          # expect: exit 0
```

**Checkpoint**
```bash
git add fabrica/guionista/guionista/intenciones.py fabrica/guionista/guionista/etapas/escritura.py fabrica/guionista/tests/test_escritura.py
git commit -m "E2-T1: escritura escena a escena con memoria"
git tag guionista-paso-08
```

---

#### Step 9 — Render y parser de los formatos del repo

**Do**

- `guionista/render.py`:
  - `contar_palabras(texto) -> int` = `len(texto.split())`.
  - `render_guion(guion, *, id_episodio: str, version: str, fecha: date, carpeta: str) -> str` — exactamente esta forma (`version` es la etiqueta, p. ej. `guionista-v1`; `carpeta` es `historia/v1/`; listas vacías se escriben `—` en la misma línea de la viñeta; dos escenas se separan con una línea `---` rodeada de líneas vacías):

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
  - `render_lectura(guion, *, version: str) -> str` — `# <título>`, línea vacía, `*Lectura corrida del guion guionista-v1: solo la narración, generada desde `guion.md`.*`, y por escena `### S01 · La marraqueta de ayer · 40 palabras` (el número es `contar_palabras` de su narración) seguido de los párrafos separados por líneas vacías.
  - `render_locucion(guion, *, id_episodio: str, version: str) -> str` — `# Guion de locución guionista-v1: episodio 900`, una línea de explicación sin llaves, y por escena `## S01 · La marraqueta de ayer` seguido, sin líneas vacías, de una línea por bloque `{apertura} texto (pausa 0.6)`: intenciones unidas con `>` (si un bloque no tiene, `{informa}`; C06 ya lo reportó), pausa con `format(pausa, "g")`, y sin `(pausa …)` si es nula. Las escenas se separan con una línea vacía.
  - Todo archivo termina en un salto de línea.
- `guionista/parser.py`:
  - `parsear_guion(texto: str) -> Guion` — título desde `# Episodio … — <título>` (o la línea `# ` completa si no hay `—`); cabecera desde las viñetas `- **Pregunta:**`, `- **Promesa:**`, `  - **Antes:**`, `  - **Después:**` (sin `«»`), `- **Transferencia:**`, `- **Forma:**`; escenas solo en encabezados `^## (S\d{2}) · (.+)$` (cualquier otro `## ` cierra la escena en curso y se ignora con su contenido); narración = líneas `>` tras `**Narración**`, un bloque por párrafo (una línea `>` vacía separa párrafos); viñetas de primer nivel `- **Etiqueta:**` con sus líneas de continuación sangradas; `Afirmaciones` → tokens `\b[A-Z]\d{2,3}\b` de la viñeta y su continuación, **excluidos** los `S\d{2}`, asignados a `bloques[0].afirmaciones`; `Anclas` → elementos separados por ` · ` con forma `` `palabra` `` y opcional `→ evento`; `Acción visible`, `Recursos` y `Sonido` → una entrada por línea de continuación (sin la numeración `1. ` o `- `) o el texto de la misma línea.
  - `parsear_locucion(texto: str) -> list[tuple[str | None, list[str], str]]` — por cada línea que cumple `^\s*\{([\w>]+)\}\s*(.+)$` (la misma regex de `voz_dirigida.py`): la escena en curso (`## Sxx`), las intenciones y el texto.
- `tests/test_render_parser.py`: arma el `Guion` desde `escena.json` y `biblia.json` de las respuestas falsas; comprueba los tres formatos, el ida y vuelta, y el parseo del `guion.md` real del ep. 001. Si el `guion.md` del ep. 002 existe en disco, también lo parsea (escenas ≥ 1); si no existe, esa parte no corre (sin `skip`).

**Done when**
- [ ] WHEN `render_guion` dibuja el guion de las respuestas falsas THE SYSTEM SHALL producir encabezados como `## S01 · La marraqueta de ayer`, un bloque `**Narración**` con párrafos `> ` separados por una línea `>` sola, y las viñetas `- **Afirmaciones:**`, `- **Intención:**`, `- **Acción visible:**`, `- **Recursos:**`, `- **Sonido:**`, `- **Anclas:**` y `- **Enlace:**` en ese orden.
- [ ] WHEN `render_lectura` lo dibuja THE SYSTEM SHALL producir encabezados como `### S01 · La marraqueta de ayer · 40 palabras`, con el número igual a las palabras separadas por espacios de la narración de la escena, seguidos solo de los párrafos narrados.
- [ ] WHEN `render_locucion` lo dibuja THE SYSTEM SHALL producir bajo `## S01 · La marraqueta de ayer` una línea por bloque con la forma `{apertura} texto (pausa 0.6)`, uniendo intenciones con `>` y omitiendo `(pausa …)` cuando la pausa es nula.
- [ ] WHEN `parsear_guion` lee la salida de `render_guion` THE SYSTEM SHALL devolver los mismos ids, títulos, textos de bloque, anclas y afirmaciones por escena.
- [ ] WHEN `parsear_guion` lee `fabrica/episodios/001-arqueologos-del-futuro/guion.md` THE SYSTEM SHALL devolver una escena `S01` con título `La placa` cuyas afirmaciones incluyen `F01` y `C11`, e ignorar las secciones `##` que no son escenas.
- [ ] WHEN la suite de pruebas, `ruff check` y `ruff format --check` corren sobre `fabrica/guionista` THE SYSTEM SHALL salir con 0 en los tres.

El «40» del ejemplo es el conteo de la narración de `S01` en `tests/fixtures/respuestas/escena.json`
(16 + 15 + 9 palabras separadas por espacios); la prueba lo calcula con `contar_palabras`, no lo copia.

**Verify**
```bash
.venv-guionista/bin/python -I -m pytest fabrica/guionista/tests -q                 # expect: exit 0, 0 failed
.venv-guionista/bin/ruff check fabrica/guionista                                   # expect: exit 0
.venv-guionista/bin/ruff format --check fabrica/guionista                          # expect: exit 0
```

**Checkpoint**
```bash
git add fabrica/guionista/guionista/render.py fabrica/guionista/guionista/parser.py fabrica/guionista/tests/test_render_parser.py
git commit -m "E2-T2: render y parser de los formatos del repo"
git tag guionista-paso-09
```

---

#### Step 10 — Chequeos de guion + `revisar --sin-jueces`

**Do**

- `guionista/chequeos/guion.py` (funciones puras salvo `revisar_archivo`):
  - `c01_citas(guion, ids_validos)` — por bloque, cada ID de `afirmaciones` que no está en `ids_validos` → error `frase` con escena y bloque.
  - `c02_escenas_y_anclas(guion)` — id de escena repetido → error; por escena, palabra de ancla repetida (sin distinguir mayúsculas) o ausente de `narracion()` (subcadena, sin distinguir mayúsculas) → error `escena`.
  - `c06_intenciones(guion, validas, *, exigir=True)` — bloque sin intenciones (si `exigir`) o con una fuera de `validas` → error `frase`. `c06_locucion(texto, validas)` — lo mismo sobre `parsear_locucion`.
  - `c07_digitos(guion)` — bloque cuyo texto cumple `\d` → error `frase` que cita los dígitos.
  - `c10_lectura(texto)` — por sección `### Sxx`, si contiene `[A`, `{`, `(pausa` o `**` → error `escena`.
  - `c11_duracion(guion)` — un aviso por escena: `N palabras ≈ M s a 169 palabras/min (informativo)`.
  - `chequear_guion(guion, ids_validos, intenciones, *, lectura=None, locucion=None, exigir_intenciones=True)` — concatena en orden de código.
  - `revisar_archivo(ruta_guion, ruta_fuentes, intenciones) -> tuple[Guion, list[Violacion]]` — parsea el guion y las afirmaciones; corre C01, C02, C07, C11, C06 con `exigir=False` (los guiones a mano no llevan intenciones en `guion.md`); C10 sobre `guion-lectura.md` si existe junto al guion; C06 sobre `guion-locucion.md` junto al guion o `locucion/guion-locucion.md` si existe.
  - `informe_revision(ruta, guion, violaciones, puntajes=None, *, con_jueces=False) -> str` — `# Revisión de <ruta>`, `Errores: E · Avisos: A · Duración estimada: M min S s (169 palabras/min, informativo)`, `tabla_markdown`, y (desde el paso 11) la sección `## Puntajes`.
- `guionista/cli.py`: subcomando `revisar RUTA_GUION --fuentes RUTA [--backend] [--modelo] [--sin-jueces]`; con `--sin-jueces` imprime `informe_revision` y sale 3 si hay errores, si no 0. Sin `--sin-jueces` (los jueces llegan en el paso 11): `ErrorConfiguracion("revisar sin --sin-jueces necesita los jueces del paso 11")` → exit 2. Esta rama no se prueba.
- `tests/test_chequeos_guion.py`: un caso por código con guiones mínimos construidos en la prueba; el guion de las respuestas falsas sin errores; `revisar --sin-jueces` por CLI sobre el ep. 001 (exit 0 o 3, `S01` en la salida) y sobre un guion propio con un dígito (exit 3, `C07`).

**Done when**
- [ ] WHEN un bloque cita `A99`, que no está en `fuentes.md` THE SYSTEM SHALL devolver `C01` con severidad `error` y alcance `frase`, con la escena y el bloque.
- [ ] WHEN una escena repite un ancla, tiene un ancla cuya palabra no aparece en su narración o repite el id de otra escena THE SYSTEM SHALL devolver `C02` con severidad `error` y alcance `escena`.
- [ ] WHEN un bloque no tiene intención o usa una que no es clave de `INTENCIONES` THE SYSTEM SHALL devolver `C06` con severidad `error`; WHEN la narración contiene un dígito THE SYSTEM SHALL devolver `C07` con severidad `error`.
- [ ] WHEN un texto de guion-lectura contiene `[A`, `{`, `(pausa` o `**` THE SYSTEM SHALL devolver `C10` con severidad `error`, y cada escena SHALL recibir un `C11` con severidad `aviso` con sus palabras y segundos a 169 palabras por minuto.
- [ ] WHEN `revisar fabrica/episodios/001-arqueologos-del-futuro/guion.md --fuentes fabrica/episodios/001-arqueologos-del-futuro/fuentes.md --sin-jueces` corre THE SYSTEM SHALL imprimir un informe que nombra `S01` y salir con 0 o con 3.
- [ ] WHEN la suite de pruebas, `ruff check` y `ruff format --check` corren sobre `fabrica/guionista` THE SYSTEM SHALL salir con 0 en los tres.

**Verify**
```bash
.venv-guionista/bin/python -I -m pytest fabrica/guionista/tests -q                 # expect: exit 0, 0 failed
salida="$(mktemp)" && status=0 && { .venv-guionista/bin/python -I -m guionista revisar fabrica/episodios/001-arqueologos-del-futuro/guion.md --fuentes fabrica/episodios/001-arqueologos-del-futuro/fuentes.md --sin-jueces > "$salida" || status=$?; } && { test "$status" -eq 0 || test "$status" -eq 3; } && grep -q 'S01' "$salida"   # expect: exit 0 — 0 = sin errores · 3 = violaciones reales del ep. 001 (p. ej. dígitos); 2 o 4 fallan; el informe nombra S01 (C11 da un aviso por escena)
.venv-guionista/bin/ruff check fabrica/guionista                                   # expect: exit 0
.venv-guionista/bin/ruff format --check fabrica/guionista                          # expect: exit 0
```

**Checkpoint**
```bash
git add fabrica/guionista/guionista/chequeos/guion.py fabrica/guionista/guionista/cli.py fabrica/guionista/tests/test_chequeos_guion.py
git commit -m "E2-T3: chequeos de guion y revisar --sin-jueces"
git tag guionista-paso-10
```

---

#### Step 11 — Jueces: rúbrica con citas verificadas y juez de hechos

**Do**

- `guionista/jueces.py`:
  - `normalizar(texto) -> str` = `" ".join(texto.split())`; `texto_para_jueces(guion) -> str` (por escena `## S01 · título` y su narración); `cita_valida(cita, guion) -> bool` (cita normalizada no vacía y subcadena de la narración completa normalizada).
  - `juzgar_rubrica(gateway, guion, biblia: Biblia | None) -> tuple[list[Puntaje], list[Violacion]]` — plantilla `juez-rubrica`, etapa `juez_rubrica`, `criterios` = `", ".join(CRITERIOS)`, `biblia` = JSON o `no disponible`. Si alguna cita es inválida, **una** segunda petición con el mismo sistema y el mensaje + la lista `criterio: «cita»` de las citas que no aparecen literalmente. Por criterio, se queda con el primer puntaje de cita válida (segunda respuesta, si no la primera); el resto → `C13` aviso «puntaje de X descartado: la cita no aparece en el guion»; criterio sin puntaje → `C13` aviso «el juez no puntuó X».
  - `juzgar_hechos(gateway, guion, afirmaciones) -> list[Violacion]` — plantilla `juez-hechos`, etapa `juez_hechos`; cada frase cuyo texto normalizado está en la narración normalizada de su escena → `C12` error `frase` (bloque = el primero que la contiene, detalle `«frase»: motivo`); si no está → `C13` aviso.
- `guionista/cli.py`: `revisar` sin `--sin-jueces` crea un `Gateway` (con `--backend`/`--modelo`), corre `juzgar_hechos` y `juzgar_rubrica` (biblia `None`) y agrega `## Puntajes` (tabla `| Criterio | Valor | Cita | Justificación |`); con `--sin-jueces`, `## Puntajes` dice `No se corrieron jueces (--sin-jueces).`
- `tests/test_jueces.py`: el guion de las respuestas falsas + `juez_rubrica.json` → 10 puntajes; un directorio propio con una cita alterada en ambas respuestas → 9 puntajes y un `C13`; `juez_hechos` con una frase que sí está → `C12`; con una que no está → `C13`; `revisar --backend falso` por CLI sobre el ep. 001.

**Done when**
- [ ] WHEN el juez de rúbrica devuelve un puntaje cuya `cita` no es subcadena de la narración (con espacios normalizados) THE SYSTEM SHALL repetir la petición una vez y, si sigue inválida, descartar ese puntaje y agregar un `C13` con severidad `aviso`.
- [ ] WHEN el juez de rúbrica devuelve citas válidas para los 10 criterios THE SYSTEM SHALL conservar los 10 puntajes (respuesta falsa `juez_rubrica.json` contra las escenas de `escena.json`).
- [ ] WHEN el juez de hechos lista una frase que aparece en la escena indicada THE SYSTEM SHALL devolver `C12` con severidad `error` y alcance `frase`; WHEN la frase no aparece en esa escena THE SYSTEM SHALL devolver un `C13` con severidad `aviso` en su lugar.
- [ ] WHEN `revisar fabrica/episodios/001-arqueologos-del-futuro/guion.md --fuentes fabrica/episodios/001-arqueologos-del-futuro/fuentes.md --backend falso` corre THE SYSTEM SHALL imprimir los hallazgos determinísticos y una sección `## Puntajes`, y salir con 0 o con 3.
- [ ] WHEN la suite de pruebas, `ruff check` y `ruff format --check` corren sobre `fabrica/guionista` THE SYSTEM SHALL salir con 0 en los tres.

**Verify**
```bash
.venv-guionista/bin/python -I -m pytest fabrica/guionista/tests -q                 # expect: exit 0, 0 failed
salida="$(mktemp)" && status=0 && { .venv-guionista/bin/python -I -m guionista revisar fabrica/episodios/001-arqueologos-del-futuro/guion.md --fuentes fabrica/episodios/001-arqueologos-del-futuro/fuentes.md --backend falso > "$salida" || status=$?; } && { test "$status" -eq 0 || test "$status" -eq 3; } && grep -qx '## Puntajes' "$salida"   # expect: exit 0 — 0 o 3; 2 o 4 fallan
.venv-guionista/bin/ruff check fabrica/guionista                                   # expect: exit 0
.venv-guionista/bin/ruff format --check fabrica/guionista                          # expect: exit 0
```

**Checkpoint**
```bash
git add fabrica/guionista/guionista/jueces.py fabrica/guionista/guionista/cli.py fabrica/guionista/tests/test_jueces.py
git commit -m "E2-T4: jueces con citas verificadas y juez de hechos"
git tag guionista-paso-11
```

---

#### Step 12 — Reparación localizada + `escribir` completo

**Do**

- `guionista/reparacion.py` — plantilla `reparar` con estas instrucciones por alcance:
  - `reparar_bloque(gateway, guion, escena_id, indice, violaciones, afirmaciones) -> Guion` (etapa `reparar_bloque`, «Devuelve un único bloque corregido con sus intenciones, su texto, sus afirmaciones y su pausa.»; `contexto` = narración de la escena + afirmaciones; `original` = el `Bloque`; salida `Bloque`) — reemplaza **solo** ese bloque.
  - `reparar_escena(gateway, guion, biblia, ficha, violaciones, afirmaciones, intenciones) -> tuple[Guion, str]` (etapa `reparar_escena`, instrucción «Devuelve la escena completa reescrita y su resumen; conserva el id y el título.»; `contexto` = biblia JSON + ficha JSON + afirmaciones permitidas (`formatear_afirmaciones`); `original` = el JSON de la `EscenaGuion`; salida `EscenaEscrita`).
  - `reparar_ficha(gateway, escaleta, ficha_id, violaciones) -> FichaEscena` (etapa `reparar_ficha`, instrucción «Devuelve la ficha corregida de esta escena; conserva el id.»; `contexto` = escaleta JSON; `original` = el JSON de la ficha; salida `FichaEscena`).
  - `reparar_ronda(gateway, guion, escaleta, biblia, expediente, violaciones, intenciones) -> Guion` — agrupa los errores: alcance `plan` con escena → `reparar_ficha` y luego `reparar_escena`; alcance `escena` → `reparar_escena`; alcance `frase` con bloque → `reparar_bloque`, salvo en escenas ya reescritas en esta ronda. Un error sin escena ni bloque no se repara: queda en el informe.
- `guionista/etapas/escritura.py` — agrega `escribir(gateway, expediente, version: str, intenciones) -> tuple[Path, list[Violacion], list[Puntaje]]`: valida `^v\d+$` y que existan `historia/<version>/biblia.json` y `escaleta.json` (si no → `ErrorExpediente`); lee `aperturas.json` si existe (apertura elegida = la del `tipo` de `seleccion.apertura`); `gateway.ruta_trazas = …/trazas.jsonl` (se agrega a la existente); `escribir_escenas`; luego hasta 3 evaluaciones y 2 rondas: `chequear_guion` (con `lectura=render_lectura(guion, version=f"guionista-{version}")`, `exigir_intenciones=True`) + `juzgar_hechos`; si hay errores y quedan rondas → `reparar_ronda`. Al final `juzgar_rubrica` y escribe `guion.md`, `guion-lectura.md`, `guion-locucion.md` (etiqueta `guionista-<version>`, fecha de hoy), `guion.json` y `informe.md`: `# Informe de escritura <version>`, `Errores: E · Avisos: A · Rondas de reparación: R · Duración estimada: M min S s · Costo: X USD` (suma de `costo_usd` de `trazas.jsonl`; `sin dato` si todos son nulos), `## Violaciones` con `tabla_markdown` y `## Puntajes`.
- `guionista/cli.py`: subcomando `escribir DIR_EPISODIO --version vN [--backend] [--modelo] [--narrativa]` → imprime `guion: <ruta de guion.md>` y `errores: E · avisos: A · puntajes: P`; exit 3 si hay errores.
- `tests/test_escribir.py`: copia completa de `tests/fixtures/respuestas/` a `tmp_path`; casos: flujo limpio (hash de todo archivo fuera de `historia/` antes y después); `escena.json` propio con un dígito en el bloque 1 de `S02` + `reparar_bloque.json` corregido → solo cambia ese bloque; ancla ausente en `S03` + `reparar_escena.json` que no la arregla → `informe.md` con `C02` y exit 3; `--version v9` → exit 2.

**Done when**
- [ ] WHEN `planear` y luego `escribir --version v1 --backend falso` corren sobre una copia de `episodio-prueba` THE SYSTEM SHALL escribir `guion.md`, `guion-lectura.md`, `guion-locucion.md`, `guion.json` e `informe.md` en `historia/v1/`, salir con 0 y dejar idéntico byte a byte todo archivo fuera de `historia/`.
- [ ] WHEN un bloque escrito contiene un dígito (`C07`, alcance `frase`) THE SYSTEM SHALL reemplazar solo ese bloque con la respuesta de `reparar_bloque` y dejar idénticos los demás bloques.
- [ ] WHEN una escena tiene un error `C02` THE SYSTEM SHALL reescribir esa escena con `reparar_escena`; WHEN quedan errores tras dos rondas THE SYSTEM SHALL listarlos en `informe.md` y salir con 3.
- [ ] WHEN `escribir` termina THE SYSTEM SHALL incluir en `informe.md` los puntajes, las violaciones restantes, la duración estimada y la suma de `costo_usd` de `trazas.jsonl`.
- [ ] WHEN `--version v9` no existe en `historia/` THE SYSTEM SHALL salir con 2 e imprimir en stderr una línea que empieza con `error:`.
- [ ] WHEN la suite de pruebas, `ruff check` y `ruff format --check` corren sobre `fabrica/guionista` THE SYSTEM SHALL salir con 0 en los tres.

**Verify**
```bash
.venv-guionista/bin/python -I -m pytest fabrica/guionista/tests -q                 # expect: exit 0, 0 failed
d="$(mktemp -d)" && cp -R fabrica/guionista/tests/fixtures/episodio-prueba "$d/ep" && .venv-guionista/bin/python -I -m guionista planear "$d/ep" --backend falso --narrativa "$d/ep/narrativa.md" && .venv-guionista/bin/python -I -m guionista escribir "$d/ep" --version v1 --backend falso --narrativa "$d/ep/narrativa.md" && grep -q '^## S01 · ' "$d/ep/historia/v1/guion.md" && grep -qE '^### S01 · .+ · [0-9]+ palabras$' "$d/ep/historia/v1/guion-lectura.md" && grep -qE '^\{[a-z>]+\} ' "$d/ep/historia/v1/guion-locucion.md" && .venv-guionista/bin/python -I -m guionista revisar "$d/ep/historia/v1/guion.md" --fuentes "$d/ep/fuentes.md" --sin-jueces > /dev/null   # expect: exit 0 — el guion escrito pasa sus propios chequeos
.venv-guionista/bin/ruff check fabrica/guionista                                   # expect: exit 0
.venv-guionista/bin/ruff format --check fabrica/guionista                          # expect: exit 0
```

**Checkpoint**
```bash
git add fabrica/guionista/guionista/reparacion.py fabrica/guionista/guionista/etapas/escritura.py fabrica/guionista/guionista/cli.py fabrica/guionista/tests/test_escribir.py
git commit -m "E2-T5: reparación localizada y escribir"
git tag guionista-paso-12
```

---

#### Step 13 — `adoptar`

**Do**

- `guionista/adopcion.py`: `ESTADOS_PERMITIDOS = ("investigacion", "listo_para_borrador", "guion_en_revision")`; `class ErrorAdopcion(Exception)`; `adoptar(dir_episodio, version, *, forzar=False, hoy: date | None = None) -> list[str]`:
  1. Comprueba **todo antes de escribir nada**: `^v\d+$`; existen `historia/<version>/guion.md`, `guion-lectura.md` y `guion-locucion.md`; `episodio.json` es un objeto JSON; `estado` ∈ `ESTADOS_PERMITIDOS` o `forzar`. Cualquier falla → `ErrorAdopcion` (exit 2) sin tocar archivos.
  2. Destinos: `<dir>/<meta["guion"] o "guion.md">`, `<dir>/<meta["guion_lectura"] o "guion-lectura.md">`, `<dir>/locucion/guion-locucion.md` (crea `locucion/`).
  3. Respaldo de cada destino existente con `shutil.copy2` a `<stem>.anterior-<AAAA-MM-DD>.md` en la misma carpeta (si ya existe, `-2`, `-3`…), luego copia la versión nueva.
  4. `episodio.json`: actualiza en su lugar `version_guion` = `guionista-<version>`, `fecha_guion` = `hoy.isoformat()`, `estado` = `guion_en_revision` (las claves existentes conservan su posición; las ausentes se agregan al final) y escribe `json.dumps(meta, ensure_ascii=False, indent=1)` + `"\n"` solo si el original terminaba en salto de línea.
  5. Devuelve una línea por acción (`respaldo: …`, `copiado: …`, `episodio.json: estado guion_en_revision`).
- `guionista/cli.py`: subcomando `adoptar DIR_EPISODIO VERSION [--forzar]`; `ErrorAdopcion` → `error: …` y 2.
- `tests/test_adoptar.py`: sobre `episodio_prueba` (copia en `tmp_path`) con `planear` + `escribir` por la API y un `guion.md` previo creado en la prueba; comprueba respaldo, copias, claves (lista de claves en el mismo orden, valores intactos salvo los tres), formato (`json.dumps(…, ensure_ascii=False, indent=1)` del resultado igual al texto), estado `produccion_cerrada` sin `--forzar` → exit 2 y hash de todos los archivos sin cambios; versión incompleta → exit 2. **Nunca** sobre un expediente real.

**Done when**
- [ ] WHEN `adoptar` corre sobre una copia de `episodio-prueba` con `v1` ya escrita THE SYSTEM SHALL copiar `guion.md` y `guion-lectura.md` a la carpeta del episodio y `guion-locucion.md` a `locucion/`, respaldando cada archivo previo con el sufijo `.anterior-AAAA-MM-DD.md` (por ejemplo `guion.anterior-2026-10-20.md`).
- [ ] WHEN actualiza `episodio.json` THE SYSTEM SHALL dejar `version_guion` en `guionista-v1`, `fecha_guion` en la fecha de hoy `AAAA-MM-DD` y `estado` en `guion_en_revision`, conservando todas las demás claves, sus valores y su orden, con indentación de un espacio y caracteres no ASCII sin escapar.
- [ ] WHEN el `estado` del episodio no es `investigacion`, `listo_para_borrador` ni `guion_en_revision` y falta `--forzar` THE SYSTEM SHALL salir con 2 sin cambiar ningún archivo.
- [ ] WHEN a `historia/v1/` le falta alguno de los tres archivos de guion THE SYSTEM SHALL salir con 2 sin cambiar ningún archivo.
- [ ] WHEN la suite de pruebas, `ruff check` y `ruff format --check` corren sobre `fabrica/guionista` THE SYSTEM SHALL salir con 0 en los tres.

**Verify**
```bash
.venv-guionista/bin/python -I -m pytest fabrica/guionista/tests -q                 # expect: exit 0, 0 failed
d="$(mktemp -d)" && cp -R fabrica/guionista/tests/fixtures/episodio-prueba "$d/ep" && .venv-guionista/bin/python -I -m guionista planear "$d/ep" --backend falso --narrativa "$d/ep/narrativa.md" && .venv-guionista/bin/python -I -m guionista escribir "$d/ep" --version v1 --backend falso --narrativa "$d/ep/narrativa.md" && .venv-guionista/bin/python -I -m guionista adoptar "$d/ep" v1 && grep -q '"estado": "guion_en_revision"' "$d/ep/episodio.json" && grep -q '"version_guion": "guionista-v1"' "$d/ep/episodio.json" && test -f "$d/ep/locucion/guion-locucion.md"   # expect: exit 0 — siempre sobre una copia fuera del repo
.venv-guionista/bin/ruff check fabrica/guionista                                   # expect: exit 0
.venv-guionista/bin/ruff format --check fabrica/guionista                          # expect: exit 0
```

**Checkpoint**
```bash
git add fabrica/guionista/guionista/adopcion.py fabrica/guionista/guionista/cli.py fabrica/guionista/tests/test_adoptar.py
git commit -m "E2-T6: adoptar"
git tag guionista-paso-13
```

---

#### Step 14 — `evaluar` + casos + línea base

**Do**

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
- `guionista/evaluacion.py`: `cargar_casos(ruta, raiz)`; `medir(gateway, caso, intenciones) -> dict` = `revisar_archivo` + `juzgar_hechos` + `juzgar_rubrica` → `{"errores": {código: n}, "puntajes": {criterio: valor}}`; `comparar(base, actual, tolerancia) -> list[str]` (regresión si el conteo de un código sube, o si un puntaje de la base baja más que `tolerancia` o desaparece); `evaluar(config, gateway, backend, *, actualizar, ruta_casos=None) -> int`: por caso imprime `caso <nombre>: …` u `omitido <nombre>: no existe <ruta>`; con `actualizar` escribe la línea base (clave = el valor de `--backend`, o `claude-code` si no se pasa `--backend` (el backend por defecto de las etapas en `guionista.toml`); la misma regla elige la clave que se compara; reemplaza solo los casos medidos; `json.dumps(…, ensure_ascii=False, indent=1, sort_keys=True)` + `"\n"`) y sale 0; sin `actualizar`, si no hay base para ese backend → `ErrorConfiguracion` (exit 2); si hay regresiones imprime una línea `regresión <caso>: …` por cada una y `evaluación: N regresiones` y sale 1; si no, `evaluación: sin regresiones` y sale 0.
- `guionista/cli.py`: subcomando `evaluar [--casos] [--backend] [--modelo] [--actualizar-linea-base]` (casos y línea base por defecto desde `[evaluacion]` de `guionista.toml`).
- Genera la línea base y déjala en disco para commitearla: `.venv-guionista/bin/python -I -m guionista evaluar --backend falso --actualizar-linea-base` (exit 0).
- `tests/test_evaluar.py`: todo en `tmp_path` (casos y base propios); sin base → exit 2; base generada y repetida → exit 0; base con menos errores que la medición → exit 1 nombrando el código; un caso inexistente → línea `omitido` y exit 0.

**Done when**
- [ ] WHEN `evaluar --backend falso --actualizar-linea-base` corre THE SYSTEM SHALL escribir `fabrica/guionista/evals/linea-base.json` con, bajo la clave `falso`, los conteos de errores por código y los puntajes por criterio de cada caso existente, y salir con 0.
- [ ] WHEN `evaluar --backend falso` corre justo después THE SYSTEM SHALL imprimir `evaluación: sin regresiones` y salir con 0.
- [ ] WHEN los errores de un código aumentan respecto de la línea base, o un puntaje baja más que `tolerancia` (0.3 en `guionista.toml`) THE SYSTEM SHALL salir con 1 nombrando el caso y el código o criterio.
- [ ] WHEN el guion de un caso no existe THE SYSTEM SHALL imprimir una línea que empieza con `omitido` sin contarlo como regresión; WHEN no hay línea base para el backend THE SYSTEM SHALL salir con 2.
- [ ] WHEN la suite de pruebas, `ruff check` y `ruff format --check` corren sobre `fabrica/guionista` THE SYSTEM SHALL salir con 0 en los tres.

**Verify**
```bash
.venv-guionista/bin/python -I -m pytest fabrica/guionista/tests -q                 # expect: exit 0, 0 failed
test -f fabrica/guionista/evals/linea-base.json                                    # expect: exit 0 — la generó el Do
grep -q '"falso"' fabrica/guionista/evals/linea-base.json                          # expect: exit 0
.venv-guionista/bin/python -I -m guionista evaluar --backend falso | grep -qx 'evaluación: sin regresiones'   # expect: exit 0
.venv-guionista/bin/ruff check fabrica/guionista                                   # expect: exit 0
.venv-guionista/bin/ruff format --check fabrica/guionista                          # expect: exit 0
```

**Checkpoint**
```bash
git add fabrica/guionista/guionista/evaluacion.py fabrica/guionista/guionista/cli.py fabrica/guionista/evals/casos.toml fabrica/guionista/evals/linea-base.json fabrica/guionista/tests/test_evaluar.py
git commit -m "E2-T7: evaluar, casos y línea base"
git tag guionista-paso-14
```

---

#### Step 15 — Integración con las skills y diagnóstico real

**Do**

Precondición: `git diff --quiet HEAD -- .claude/skills/episodio/SKILL.md` debe salir 0 (cambios sin commit, en el árbol o en el índice). Si sale 1, Felipe
tiene cambios sin commit en ese archivo: **detente y repórtalo** («commitea o descarta tus cambios en
`.claude/skills/episodio/SKILL.md` y vuelve a pedir el paso 15»); no edites ni commitees nada.

1. En `.claude/skills/episodio/SKILL.md`, al **final** de la sección `## Historia y guion` (justo antes de la línea `## Entregables y estados`, con una línea vacía antes y otra después), **agrega** este párrafo sin borrar ni cambiar ninguna línea existente:

   ```markdown
   **Motor guionista.** Para escribir o reescribir el guion de un expediente ya investigado, usa la skill `guionista`: `.venv-guionista/bin/python -I -m guionista planear "$EP"` crea la biblia, los hitos, la escaleta y las aperturas en `historia/vN/`; después de revisarlos con Felipe, `escribir` produce `guion.md`, `guion-lectura.md` y `guion-locucion.md` con chequeos y jueces, y `adoptar` los pasa al expediente. Los criterios de esta sección siguen siendo la referencia: el motor lee `references/narrativa.md` en cada corrida. `revisar` sirve también para guiones escritos a mano.
   ```
2. `.claude/skills/guionista/SKILL.md` ya está en disco desde el Bootstrap (§19.4): no lo reescribas; este paso lo commitea.
3. Corre el diagnóstico real (requiere `claude` en el PATH con la sesión iniciada; si falla por sesión o red, detente y repórtalo: no es un defecto del código).

**Done when**
- [ ] WHEN se lee `.claude/skills/episodio/SKILL.md` después de este paso THE SYSTEM SHALL contener en su sección «Historia y guion» un párrafo que apunta a la skill `guionista` y al comando `.venv-guionista/bin/python -I -m guionista planear`, sin haber borrado ninguna línea (`git diff --numstat` del archivo reporta 0 líneas borradas).
- [ ] WHEN `.venv-guionista/bin/python -I -m guionista diagnostico --backend claude-code` corre en esta máquina con la sesión de Claude Code iniciada THE SYSTEM SHALL imprimir una línea que empieza con `diagnostico: ok` y salir con 0.
- [ ] WHEN la suite de pruebas, `ruff check` y `ruff format --check` corren sobre `fabrica/guionista` THE SYSTEM SHALL salir con 0 en los tres.

**Verify**
```bash
grep -qF '.venv-guionista/bin/python -I -m guionista planear' .claude/skills/episodio/SKILL.md   # expect: exit 0
test "$(git diff --numstat HEAD -- .claude/skills/episodio/SKILL.md | cut -f2)" = 0   # expect: exit 0 — la edición del paso (aún sin commit) solo agrega líneas
.venv-guionista/bin/python -I -m guionista diagnostico --backend claude-code | grep -q '^diagnostico: ok'   # expect: exit 0 — única llamada real del build
.venv-guionista/bin/python -I -m pytest fabrica/guionista/tests -q                 # expect: exit 0, 0 failed
.venv-guionista/bin/ruff check fabrica/guionista                                   # expect: exit 0
.venv-guionista/bin/ruff format --check fabrica/guionista                          # expect: exit 0
```

**Checkpoint**
```bash
git add .claude/skills/episodio/SKILL.md .claude/skills/guionista/SKILL.md
git commit -m "E2-T8: integración con las skills y diagnóstico real"
git tag guionista-paso-15
git ls-files --error-unmatch .claude/skills/guionista/SKILL.md   # expect: exit 0 — la skill que llegó con el Bootstrap quedó commiteada (con name: guionista y el flujo planear → escribir → adoptar → escucha, §19.4)
test "$(git diff --numstat HEAD~1 HEAD -- .claude/skills/episodio/SKILL.md | cut -f2)" = 0   # expect: exit 0 — el commit solo agregó líneas a la skill episodio
```

---

### 9.1 Parity and cutover

NOT APPLICABLE — cambio aditivo, no una migración: el flujo actual (Claude Code con la skill
`episodio`) sigue disponible sin cambios y la skill solo gana un párrafo que apunta al motor. No se
apaga ningún sistema ni se mueven datos; el motor nunca toca un expediente salvo con `adoptar`, que
respalda.

---

## 10. Environment Setup

### Prerequisites

| Herramienta | Versión | Comprobación |
|---|---|---|
| Python | ≥ 3.13 (máquina: 3.13.5) | `python3 --version` |
| git | la del sistema | `git --version` |
| bash | la del sistema | `bash --version` |
| Claude Code CLI | 2.1.304 (canal `stable`, §11) — solo para el paso 15 y el uso real | `claude --version` |
| Ollama | opcional, no lo usa ningún paso | `ollama --version` |

### Accounts to create first

Ninguna cuenta nueva. El paso 15 y el uso real necesitan la sesión de Claude Code de Felipe iniciada en
la máquina (ya existe). **Antes del Bootstrap, Felipe debe commitear o descartar sus cambios pendientes
en `.claude/skills/episodio/SKILL.md`**: el Bootstrap lo comprueba (`git diff --quiet`) para que el
problema aparezca antes del paso 1 y no en el paso 15, que repite la comprobación.

### Environment variables

| Variable | Propósito | Dónde se obtiene | Requerida desde el paso | ¿Secreta? |
|---|---|---|---|---|
| `GUIONISTA_API_KEY` | clave del backend `openai-compatible` cuando apunta a un proveedor con clave (OpenAI, Gemini, OpenRouter); Ollama local no la necesita | panel del proveedor elegido | ninguno — opcional; ningún `Verify` la usa | sí |

No hay `.env.example`: la única variable es opcional y la lee solo `llm/openai_compatible.py` desde el
entorno de la shell (mecanismo: `export GUIONISTA_API_KEY=…` en la misma shell que corre el comando).
Ninguna herramienta que corre en Bootstrap, en un `Verify` o en §20.1 lee variables de entorno del
proyecto; `claude` usa su propia sesión. `.env` (ya ignorado) nunca se lee.

### Files that must be committed

| Archivo | Por qué se commitea | Línea de excepción en el ignore |
|---|---|---|
| `CLAUDE.md`, `AGENTS.md` | instrucciones de agente del repo | — ningún patrón lo excluye |
| `.claude/settings.json`, `.claude/rules/*.md`, `.claude/skills/guionista/SKILL.md` | configuración de agente | — ningún patrón lo excluye (el `.gitignore` no menciona `.claude`) |
| `fabrica/herramientas/entornos/requirements-guionista.txt`, `instalar_guionista.sh` | recrean `.venv-guionista` | — ningún patrón lo excluye |
| `fabrica/guionista/pyproject.toml`, `guionista.toml`, `guionista/**/*.py`, `guionista/prompts/*.md` | el motor | — ningún patrón lo excluye (`__pycache__/` sí, a propósito) |
| `fabrica/guionista/tests/**` (incluidas `fixtures/**/*.json` y `*.md`) | pruebas y datos de prueba | — ningún patrón lo excluye |
| `fabrica/guionista/evals/casos.toml`, `linea-base.json` | evaluación reproducible | — ningún patrón lo excluye |

El `.gitignore` existente ya ignora `.env`, `__pycache__/`, audio y renders; ninguno de sus patrones
toca estos archivos. El paso 1 agrega `.venv-guionista/` y `.cache-guionista/`, y este orden es seguro
en este repo: ningún commit ocurre entre el Bootstrap y el Checkpoint del paso 1, todos los Checkpoint
usan `git add <rutas>` (nunca `-A`), y `python3 -m venv` en 3.13 escribe un `.gitignore` con `*` dentro
del propio `.venv-guionista/`.

### Bootstrap

Ejecuta este bloque **completo, desde la raíz del repo** (la carpeta que contiene `.git/`, `fabrica/`
y `blueprints/guionista/`), con `bash -euo pipefail`. Es no interactivo y se puede correr dos veces
seguidas: la segunda sale 0 y no cambia nada que importe.

**Quién lo corre:** Felipe, o la sesión de Claude Code que prepara el build **antes** de que exista
`.claude/settings.json` (lo trae este mismo bloque). Por eso el Bootstrap no depende del allowlist:
sus comandos se aprueban a mano una vez (el bucle `while … read -r` no tiene ni necesita una regla).
El allowlist de §19.3 cubre los `Verify`, Checkpoint, rollbacks y §20.1 que el builder corre después.

```bash
# order matters: repo existente → copia guardada de workspace/ (configs, instalador, prompts,
#   fixtures, CLAUDE.md, settings) → instalador (venv + guionista.pth) → comprobación.
# El .gitignore lo edita el paso 1 (ver «Files that must be committed»: ningún commit ocurre antes).
git rev-parse --git-dir >/dev/null 2>&1 || git init -b main   # no-op en este repo (ya existe, rama main); un tag del paso 1 apunta a su propio commit
test -f blueprints/guionista/blueprint.md                     # expect: exit 0 — estás en la raíz y el bundle está dentro
git diff --quiet HEAD -- .claude/skills/episodio/SKILL.md     # expect: exit 0 (compara con HEAD: árbol e índice). Si sale 1, Felipe tiene cambios sin commit en ese archivo (el paso 15 lo edita): que los commitee o descarte ANTES de seguir; el builder no los toca
find blueprints/guionista/workspace -type f | while IFS= read -r origen; do destino="${origen#blueprints/guionista/workspace/}"; if test ! -e "$destino"; then mkdir -p "$(dirname "$destino")" && cp -p "$origen" "$destino"; fi; done   # copia guardada: solo los archivos que faltan, nunca pisa uno existente y sale 0 también cuando omite (no se usa cp -n: en BSD sale 1 al omitir)
bash fabrica/herramientas/entornos/instalar_guionista.sh      # expect: exit 0; última línea «OK: .venv-guionista listo en …»
.venv-guionista/bin/ruff --version                            # expect: «ruff 0.17.1»
```

Archivos que la copia **nunca** sobrescribe una vez que existen: todos (es la regla del bucle), en
especial `requirements-guionista.txt`, `instalar_guionista.sh`, `pyproject.toml`, `guionista.toml`,
los prompts y `CLAUDE.md`. El instalador es idempotente: crea el venv solo si falta, `pip install -r`
con pins exactos no cambia nada si ya están instalados, y reescribe `guionista.pth` con el mismo
contenido. El instalador nunca se edita en un paso.

Comandos de un paso que **no** son Bootstrap: el paso 14 corre una vez
`.venv-guionista/bin/python -I -m guionista evaluar --backend falso --actualizar-linea-base`.

---

## 11. Dependencies

Todas las versiones vienen del informe de `stack-researcher` de esta sesión (2026-10-20). Ninguna se
escribió de memoria. El pin ejecutable vive en `fabrica/herramientas/entornos/requirements-guionista.txt`
(§19.6); esta tabla lleva su procedencia.

### Runtime

| Paquete | Versión | Fuente | Verificado | Instalado por | Propósito |
|---|---|---|---|---|---|
| CPython | ≥ 3.13 (máquina 3.13.5; 3.13.16 es el último parche) | https://peps.python.org/pep-0719/ | 2026-10-20 | §10 Prerequisites (sistema; no lo instala ningún paso) | intérprete del venv; `tomllib`, `ast`, PEP 695 |
| pydantic | 2.14.1 (arrastra pydantic-core 2.50.1; no se fija aparte) | https://api.github.com/repos/pydantic/pydantic/releases/latest | 2026-10-20 | §10 Bootstrap — `instalar_guionista.sh` → `pip install -r requirements-guionista.txt` | modelos y validación de la salida del LLM; JSON Schema de los prompts |
| httpx | 0.28.1 — VERIFIED; sin releases desde 2024-12 (riesgo aceptado, §20.2) | https://api.github.com/repos/encode/httpx/releases | 2026-10-20 | §10 Bootstrap — `instalar_guionista.sh` | backend `openai-compatible` y `httpx.MockTransport` en pruebas |
| Claude Code CLI | 2.1.304 (`stable`) | https://registry.npmjs.org/-/package/@anthropic-ai%2fclaude-code/dist-tags | 2026-10-20 | §10 Prerequisites — ya instalado en la máquina; el proyecto no lo instala | backend por defecto (`claude -p`) |
| Ollama (opcional) | sin versión fijada: endpoint `http://localhost:11434/v1/chat/completions`, texto en `choices[0].message.content`; campos `usage` **UNVERIFIED** → parseo defensivo | https://docs.ollama.com/api/openai-compatibility | 2026-10-20 | no lo instala ningún paso (servicio opcional del usuario) | LLM local alternativo |

### Development

| Paquete | Versión | Fuente | Verificado | Instalado por | Propósito |
|---|---|---|---|---|---|
| pytest | 9.1.1 | https://api.github.com/repos/pytest-dev/pytest/releases/latest | 2026-10-20 | §10 Bootstrap — `instalar_guionista.sh` | pruebas |
| ruff | 0.17.1 | https://api.github.com/repos/astral-sh/ruff/releases/latest | 2026-10-20 | §10 Bootstrap — `instalar_guionista.sh` | lint, orden de imports y formato |

Flags de `claude -p` confirmados por el investigador en code.claude.com/docs/en/cli-reference y
/headless (2026-10-20): `-p`, `--output-format json` (texto en `.result`, costo en `total_cost_usd`,
`usage` con tokens de entrada, salida y caché, errores con `subtype` como `error_during_execution`),
`--model <alias>`, `--system-prompt-file <ruta>`, `--tools ""`, `--disallowedTools "mcp__*"`,
`--max-turns 1`, `--no-session-persistence`. `--bare` exige API key: no se usa.

### Deliberately not used

| Rechazado | En su lugar | Por qué |
|---|---|---|
| uv | `python3 -m venv` + pip + `requirements-guionista.txt` | convención del repo (`instalar_whisper.sh`); no se introduce un segundo estilo |
| httpx2 | httpx 0.28.1 | el informe de esta sesión verificó httpx; httpx2 cambia el nombre de import y no aporta nada a un POST simple (§20.3) |
| anthropic (SDK) | `claude -p` | el SDK exige API key y cobro aparte; Felipe usa su suscripción |
| openai (SDK) | httpx directo | un POST a `/chat/completions` no justifica un SDK que cambia cada semana |
| pydantic-settings | `tomllib` + dataclasses | la configuración es un TOML versionado, no variables de entorno |
| mypy | ruff + pydantic en tiempo de ejecución | el repo no tiene type checker; agregarlo es otra convención (§20.3) |
| langchain / frameworks de agentes | `Gateway` propio de ~150 líneas | el flujo es una cascada fija de etapas; un framework escondería prompts y costos |
| numpy (vía `voz_dirigida.py`) | `ast` sobre el archivo fuente | importar la herramienta arrastraría numpy al entorno del guionista |

---

## 12. Deployment Strategy

### Hosting

NOT APPLICABLE — no se despliega: corre en la máquina de Felipe desde la raíz del repo.

### Environments

| Entorno | Rama | URL | Base de datos | Modo de terceros |
|---|---|---|---|---|
| Local | `main` | — | — (archivos) | `falso` en pruebas y `Verify`; `claude-code` (suscripción) en uso real |

### CI/CD

NOT APPLICABLE — el repo no tiene CI y este cambio no lo agrega (sería otra convención). El gate de
§20.1 se corre a mano o con el builder.

### Release and rollback

- **Por paso (falló antes de su Checkpoint):** se deshace solo lo que ese paso tocó, por nombre, con
  la lista `files` de su tarea: cada archivo editado con
  `git restore --source=guionista-paso-<NN-1> --staged --worktree -- <ruta>` (paso 1: `--source=HEAD`) y
  cada archivo nuevo con `rm -f -- <ruta>`. **`git reset --hard` está prohibido**: borraría los cambios
  de Felipe sin commit. Luego se reintenta el paso.
- **De un paso ya commiteado:** `git revert --no-edit guionista-paso-NN` crea un commit que deshace
  solo los archivos de ese paso (los pasos posteriores que dependan de él se revierten antes, del más
  nuevo al más viejo).
- **De todo el cambio:** `git revert` de los commits que apuntan los tags `guionista-paso-15` hasta `guionista-paso-01`, en ese
  orden; el `.gitignore` y la skill `episodio` vuelven a su estado previo, y `rm -r .venv-guionista
  .cache-guionista` limpia lo ignorado.
- **De un guion adoptado:** `adoptar` dejó `guion.anterior-AAAA-MM-DD.md` (y los de lectura y
  locución) junto al nuevo; restaurar es copiar el respaldo sobre el archivo y devolver
  `version_guion`/`estado` en `episodio.json` (o, si el expediente estaba commiteado,
  `git restore --source=HEAD --worktree -- <cada archivo que adoptar tocó, por nombre>`; nunca la
  carpeta entera, que puede tener cambios de Felipe). El motor nunca borra respaldos.
- **De una versión del plan:** las carpetas `historia/vN/` nunca se sobrescriben; una versión mala se
  ignora o se borra a mano.

### Domain, DNS, TLS

NOT APPLICABLE — sin dominio ni red pública.

---

## 13. Testing Strategy

| Capa | Framework | Qué cubre | Dónde | Corre |
|---|---|---|---|---|
| Unidad | pytest | modelos, lectura del expediente, chequeos, render/parser, gateway, backends con dobles | `fabrica/guionista/tests/test_*.py` | cada paso (`Verify`) |
| Integración | pytest + subprocess | el CLI real (`python -I -m guionista …`) sobre copias del expediente sintético en `tmp_path` | `test_cli.py`, `test_expediente.py`, `test_planear.py`, `test_escribir.py`, `test_adoptar.py` | cada paso |
| Datos reales | pytest (solo lectura) | lectura y parseo del ep. 001 commiteado | `test_expediente.py`, `test_render_parser.py`, `test_chequeos_guion.py` | cada paso |
| Evaluación | `guionista evaluar` | regresiones de calidad sobre los expedientes reales | `fabrica/guionista/evals/` | antes de cada cambio de prompt |
| E2E real | `guionista diagnostico --backend claude-code` | la conexión real con Claude Code | — | paso 15 y §20.1 |

### Critical flows to cover E2E

1. `planear` → `escribir` → `adoptar` sobre una copia del expediente sintético con el backend falso (pasos 12 y 13).
2. `revisar --sin-jueces` y `revisar --backend falso` sobre el `guion.md` real del ep. 001 (pasos 10 y 11).
3. `diagnostico --backend claude-code` contra el Claude Code real (paso 15).

### Test data

Expediente sintético `tests/fixtures/episodio-prueba/` y respuestas `tests/fixtures/respuestas/` (§19.6),
copiados a `tmp_path` por la fixture `episodio_prueba`; cada prueba que necesita otras respuestas copia
el directorio completo y sobrescribe solo lo suyo. Sin estado compartido: la caché de las pruebas va a
`tmp_path` y el backend falso nunca la usa. Ningún servicio local: no hay base de datos ni red.

### What is deliberately not tested

- La **calidad literaria** real de los guiones: no la decide un script; la miden `evaluar` (tendencia) y la escucha de Felipe (aprobación).
- El backend `openai-compatible` contra un Ollama real: solo con `httpx.MockTransport` (los campos `usage` de Ollama no están verificados).
- El consumo de cuota de la suscripción de Claude Code: no hay API para medirlo.

---

## 14. Security & Secrets

| Asunto | Control | Dónde |
|---|---|---|
| Almacenamiento de secretos | no hay secretos en el repo; `GUIONISTA_API_KEY` solo en la shell; Claude Code usa su sesión | §10 |
| Rotación | la del proveedor elegido | — |
| Validación de entrada | `expediente.py` (formato) + pydantic sobre toda salida de LLM | `guionista/expediente.py`, `guionista/modelos.py` |
| Codificación de salida / XSS | NOT APPLICABLE — sin navegador | — |
| Inyección SQL | NOT APPLICABLE — sin base de datos | — |
| Inyección de comandos | `subprocess.run` con lista de argumentos, sin `shell=True`; el prompt va por stdin | `guionista/llm/claude_code.py` |
| Inyección de prompt | las únicas entradas son archivos de Felipe; `claude -p` corre con `--tools ""`, `--disallowedTools "mcp__*"` y `--max-turns 1`, en un cwd vacío: aunque el texto intente instruir al modelo, no hay herramientas que ejecutar | `guionista/llm/claude_code.py` |
| AuthN / AuthZ | NOT APPLICABLE — herramienta local | — |
| CSRF / rate limiting / webhooks | NOT APPLICABLE | — |
| Auditoría de dependencias | 4 dependencias directas con pin exacto; revisar al subir un pin | `requirements-guionista.txt` |
| Datos personales | ninguno: textos de divulgación | — |
| Higiene de logs | `trazas.jsonl` guarda métricas (no prompts ni claves); la caché guarda respuestas, en `.cache-guionista/` ignorado | `guionista/llm/estructurado.py` |

**Reglas duras**
- Ningún secreto se commitea, se escribe en trazas o caché, ni se imprime.
- `.claude/settings.json` niega `Read(./.env)` y `git push`; las reglas de denegación desalientan, no aíslan.
- Datos regulados: ninguno.

---

## 15. Accessibility

NOT APPLICABLE — el guionista no tiene interfaz gráfica: produce archivos markdown que Felipe lee en
su editor, y el producto final (el video) tiene su propio proceso de producción fuera de este cambio.

---

## 16. Observability & Cost

### Instrumentation

| Señal | Herramienta | Qué captura | Quién la mira |
|---|---|---|---|
| Errores | stderr + códigos de salida (2, 3, 4) | entrada inválida, violaciones, fallas de backend | Felipe / Claude Code al correr el motor |
| Trazas | `historia/vN/trazas.jsonl` | una línea por llamada: etapa, backend, modelo, latencia, tokens, costo, caché, versión de prompt, reparación | Felipe al comparar corridas |
| Métricas de calidad | `informe.md`, `informe-plan.md`, `evaluar` | violaciones por código, puntajes por criterio, duración estimada, costo | Felipe antes de adoptar o de cambiar un prompt |
| Disponibilidad | `guionista diagnostico --backend claude-code` | que `claude -p` responde | a demanda |

### The metrics that matter for this project

| Métrica | Objetivo | Alerta en |
|---|---|---|
| Errores `C01` + `C12` en la versión adoptada | 0 | ≥ 1 (no adoptar) |
| Puntaje medio de la rúbrica | ≥ 4 | < 3 |
| Rondas de reparación por `escribir` | ≤ 1 | 2 en tres corridas seguidas (el prompt de `escena` necesita trabajo) |
| Llamadas por episodio (planear + escribir) | ~ 2·n + 10 con n escenas | > 3·n + 15 (reparaciones o reintentos fuera de control) |

### Health check

`.venv-guionista/bin/python -I -m guionista diagnostico --backend claude-code` — una llamada mínima
sin caché que exige el JSON `{"ok": true}` validado; prueba sesión, flags y parseo de la salida.

### Cost model

| Servicio | Gratis | Costo a la escala de v1 | Costo a 10× | Riesgo a vigilar |
|---|---|---|---|---|
| Claude Code (suscripción de Felipe) | incluido en la suscripción | sin costo marginal; consume cuota de uso | puede tocar los límites de uso | límites de la suscripción (riesgo 3) |
| Ollama local | sí | electricidad | — | calidad del modelo local |
| Proveedor con clave (opcional) | según proveedor | según tokens | según tokens | no se usa por defecto |

**Costo mensual estimado al lanzar: 0 USD adicionales.** El valor `total_cost_usd` que informa
`claude -p` se registra en trazas e informes como referencia de consumo. La palanca para cuidar la
cuota es la caché por hash (repetir una etapa idéntica no llama) y el modelo por etapa en
`guionista.toml` (jueces en `sonnet`).

---

## 17. Model Routing

Los modelos se nombran **solo por alias de Claude Code** (`opus`, `sonnet`), confirmados por el
investigador como valores válidos de `--model`; ningún ID completo, precio ni parámetro de API aparece
en el código ni en este blueprint. Si algún día se escribe un ID completo, primero se consulta la skill
`claude-api`.

### Routing table

| Tarea | Modelo | Por qué | Alternativa |
|---|---|---|---|
| biblia, hitos, escaleta, aperturas, variantes | `opus` | razonamiento narrativo largo; es donde se decide si el guion tiene historia | `sonnet` vía `--modelo` para iterar barato |
| escritura de escenas y reparaciones | `opus` | la voz y el ritmo del texto final | `sonnet` |
| jueces (selección, rúbrica, hechos) | `sonnet` | evaluar con evidencia es más barato que crear; la verificación de citas es determinística | `opus` si los evals muestran jueces poco discriminantes |
| diagnóstico | `sonnet` | una llamada mínima | — |

### Prompt and context strategy

- Prompts en `fabrica/guionista/guionista/prompts/*.md` (§19.6), con `version: N` en la primera línea, secciones `# sistema` y `# mensaje`, y variables `{{nombre}}`.
- El sistema lleva las reglas estables y `narrativa.md` (leído en tiempo de ejecución, fuente única); el mensaje lleva lo variable (brief, biblia, ficha, memoria) y el JSON Schema del modelo de salida (`esquema_de`).
- Variables por prompt: `biblia` (narrativa, brief, afirmaciones, duracion_objetivo, esquema) · `hitos` (biblia, afirmaciones, esquema) · `escaleta` (narrativa, biblia, afirmaciones, duracion_objetivo, palabras_objetivo, esquema) · `aperturas` (narrativa, biblia, escaleta, afirmaciones, esquema) · `variantes` (biblia, escaleta, ficha, esquema) · `juez-seleccion` (biblia, aperturas, variantes, esquema) · `escena` (intenciones, biblia, ficha, memoria, hilos_abiertos, apertura, afirmaciones, palabras_escena, esquema) · `juez-rubrica` (criterios, biblia, guion, esquema) · `juez-hechos` (afirmaciones, guion, esquema) · `reparar` (alcance, instruccion, contexto, original, violaciones, esquema) · `diagnostico` (esquema).
- Solo la **redacción** de las afirmaciones entra a los prompts (nunca fuentes ni estado), y las ficciones van marcadas «(ficción: organiza, no prueba)».
- Memoria de escritura acotada: resúmenes de dos o tres frases por escena, no el texto completo.

### Cost controls

Caché por hash de `[backend, modelo, sistema, mensaje, versión de prompt]`; `--max-turns 1`; un juez
`sonnet`; máximo 2 rondas de reparación en `planear` (antes y después de las variantes) y en
`escribir`; 2 reintentos con backoff. Sin topes de gasto en USD porque la suscripción no cobra por
llamada.

### Failure handling

`ErrorReintentable` (timeout, 429, 5xx, `subtype` de error de `claude`) → 2 reintentos con espera
exponencial; `ErrorDefinitivo` (4xx, JSON inválido tras una reparación, comando inexistente) → exit 4
con el mensaje. Una corrida cortada deja su `vN` con lo escrito; la siguiente corrida crea `vN+1` y
la caché devuelve gratis lo ya obtenido.

### Evaluation

`guionista evaluar` corre `revisar` (chequeos + jueces) sobre los expedientes reales de
`evals/casos.toml` y compara con `evals/linea-base.json` por backend: falla si sube el conteo de
errores de un código o si un puntaje baja más que `tolerancia`. Con `--backend falso` es
determinístico (gate del build); con `--backend claude-code` es la medición real antes de cambiar un
prompt (`--actualizar-linea-base` tras aceptar un cambio).

---

## 18. Skills to Use During Build

| Skill | Pasos | Por qué | Instalación |
|---|---|---|---|
| `claude-api` | 4, 15 | referencia vigente de Claude si hiciera falta un ID de modelo, un precio o un parámetro; este blueprint usa solo alias de `claude -p`, así que es una consulta de respaldo | Viene con Claude Code — no hay nada que instalar. En otro entorno: `/plugin marketplace add anthropics/skills` y luego `/plugin install claude-api@anthropic-agent-skills` |

Se activa sola (sin barra). Si no está disponible, el builder sigue con este blueprint —que no exige
ningún ID ni precio— y lo anota en una línea. Ninguna otra skill del registro aplica: no hay interfaz,
SEO ni contenido de marketing.

---

## 19. Agent Workspace

Bundle: los artefactos son archivos reales bajo `blueprints/guionista/workspace/`, que replican la
ruta que ocupan en el repo. El Bootstrap de §10 los copia **una sola vez y sin pisar nada** con el
bucle `find … | while read …; if test ! -e …; then cp -p …; fi` (sale 0 también cuando omite; no se usa
`cp -n`, que en BSD sale 1 al omitir). Por qué guardado: el Bootstrap es lo primero que un builder
atascado vuelve a correr, y una copia recursiva sin guardia revertiría cualquier archivo que un paso
haya editado. Archivos que nunca se sobrescriben una vez presentes: todos los de `workspace/`.

**En este brownfield, `CLAUDE.md` y `AGENTS.md` no existían en la raíz**, así que se copian tal cual;
si Felipe crea uno antes del Bootstrap, la copia no lo pisa y él debe fusionar a mano el contenido de
`workspace/CLAUDE.md`. **No se emite `.claude/commands/`.**

Todo lo emitido pasa los gates del blueprint: el único linter/formateador es ruff, que solo recorre
`fabrica/guionista` y no tiene archivos `.py` en `workspace/`; `pyproject.toml` excluye `blueprints`.

### 19.1 `CLAUDE.md`

Archivo: `workspace/CLAUDE.md` → `CLAUDE.md` en la raíz del repo (bajo 200 líneas, comandos primero).
Contiene: tabla de comandos del guionista (instalar, versión, cada subcomando, pruebas, una prueba,
lint, formato), gate, opciones comunes y códigos de salida, stack en una línea, flujo de una corrida
por archivo, tabla de límites entre capas, tabla de fuentes únicas, 8 reglas de código, la variable
`GUIONISTA_API_KEY`, la tabla de reglas por área y 7 reglas no negociables.

### 19.2 `AGENTS.md`

Archivo: `workspace/AGENTS.md` → `AGENTS.md` en la raíz. Puente neutral para agentes que no leen
`CLAUDE.md`: los comandos esenciales, las 7 reglas no negociables y el puntero a `CLAUDE.md`.

### 19.3 `.claude/settings.json`

Archivo: `workspace/.claude/settings.json`. `permissions.allow` cubre cada subcomando de cada `Verify`,
Checkpoint, rollback de paso (§9 regla 7) y línea de §20.1 —salvo el rollback de prueba de §20.1, que
corre Felipe a mano fuera de Claude Code—, partido en `&&`, `||`, `;`, `|` y dentro de
`$( )`. El Bootstrap **no** depende de este archivo: lo corre Felipe o la sesión que prepara el build
antes de que el archivo exista (§10); sus comandos simples tienen reglas por comodidad en una segunda
corrida, pero la construcción de shell `while … read -r … done` no tiene regla y se aprueba a mano.

| Comando (subcomando) | Regla |
|---|---|
| `.venv-guionista/bin/python -I -m pytest …` | `Bash(.venv-guionista/bin/python -I -m pytest:*)` |
| `.venv-guionista/bin/python -I -m guionista …` (todos los subcomandos, incluido `diagnostico --backend claude-code`) | `Bash(.venv-guionista/bin/python -I -m guionista:*)` |
| `ruff check` / `ruff format --check` / `ruff format` / `ruff --version` | una regla exacta por comando |
| `bash fabrica/herramientas/entornos/instalar_guionista.sh` | regla exacta |
| `mktemp -d`, `mktemp`, `cp -R fabrica/guionista/tests/fixtures/episodio-prueba …` | `Bash(mktemp -d)`, `Bash(mktemp)`, `Bash(cp -R fabrica/guionista/tests/fixtures/episodio-prueba:*)` |
| `test …` | `Bash(test:*)` (no está en el conjunto de solo lectura documentado) |
| `grep …`, `tail -c1 .gitignore`, `cut -f2`, `printf …` | `Bash(grep:*)`, `Bash(tail -c1 .gitignore)`, `Bash(cut -f2)`, `Bash(printf:*)` |
| `git check-ignore -q`, `git diff --quiet`, `git diff --numstat`, `git rev-parse`, `git ls-files`, `git show guionista-paso-01 …`, `git status`, `git log` | `Bash(git check-ignore:*)`, `Bash(git diff:*)`, `Bash(git rev-parse:*)`, `Bash(git ls-files:*)`, `Bash(git show:*)`, `Bash(git status:*)`, `Bash(git log:*)` |
| `git add <rutas>`, `git commit -m …`, `git tag guionista-paso-NN`, `git tag -l …` | `Bash(git add:*)`, `Bash(git commit:*)`, `Bash(git tag:*)` |
| Rollback de un paso (§9 regla 7): `git restore --source=guionista-paso-<NN-1> --staged --worktree -- <ruta>`, `rm -f -- <ruta>`; de un paso commiteado: `git revert --no-edit …` | `Bash(git restore:*)`, `Bash(rm -f --:*)`, `Bash(git revert:*)` |
| §20.1, rollback de prueba (`git worktree …`, `git -C "$w" …`) | **sin regla, a propósito**: lo corre Felipe a mano en su propia terminal (ver §20.1). `Bash(git -C:*)` permitiría cualquier subcomando de git a través de `git -C <dir> …` (incluido `git -C . push`, que esquiva la denegación de `git push`), así que está **denegado**, igual que `Bash(git -c:*)`; `git worktree` no lo necesita ningún gate del builder y no tiene regla |
| Bootstrap: `find blueprints/guionista/workspace -type f`, `dirname`, `mkdir -p`, `cp -p "$origen" "$destino"`, `git init -b main` | `Bash(find blueprints/guionista/workspace -type f)`, `Bash(dirname:*)`, `Bash(mkdir -p:*)`, `Bash(cp -p:*)`, `Bash(git init -b main)` |

Las reglas terminan en una palabra completa antes de `:*` (`git tag`, `git show`, `git restore`): un
prefijo cortado a mitad de palabra no coincide con la forma en que Claude Code parte el comando.
`test …` reemplaza a `[ … ]` en todo bloque que corre el builder (Bootstrap y paso 1), porque `[` no
tiene regla.

`deny`: `Read(./.env)`, `Read(./.env.*)`, `Bash(git push:*)`, `Bash(git -C:*)`, `Bash(git -c:*)` (defensa en profundidad: ambas formas cambian dónde o cómo corre git y permitirían esquivar las demás reglas), `Bash(git reset --hard:*)`, `Bash(git add -A:*)`,
`Bash(git add --all:*)`, `Bash(git commit -a:*)`, `Bash(git commit --all:*)`, `Bash(rm -rf:*)`.
Ningún intérprete pelado, ninguna herramienta de red, ningún comodín de `sh -c`, ningún
`bypassPermissions`. Las denegaciones desalientan; no aíslan.

### 19.4 Project skills — `.claude/skills/<name>/SKILL.md`

| Skill | Se activa con | Qué automatiza |
|---|---|---|
| `guionista` (`workspace/.claude/skills/guionista/SKILL.md`) | «escribe / reescribe el guion», «más tensión, giros, atmósfera, humor», «revisa este guion» | validar-entrada → planear → revisión de biblia/escaleta/aperturas con Felipe → escribir → adoptar → escucha con `direccion-locucion`; o solo `revisar` |

La copia del Bootstrap la deja en disco; se commitea en el paso 15, junto con el párrafo que la skill
`episodio` agrega para apuntarle.

### 19.5 `.claude/rules/*.md`

| Archivo | Globs `paths` | Cubre |
|---|---|---|
| `.claude/rules/guionista-motor.md` | `fabrica/guionista/guionista/**`, `fabrica/guionista/guionista.toml` | gateway único, rutas derivadas, prompts versionados, alias de modelos, flags de `claude -p`, chequeos puros (salvo `revisar_archivo`), `escritura.py` como orquestador, códigos de salida, no importar `voz_dirigida.py` |
| `.claude/rules/guionista-pruebas.md` | `fabrica/guionista/tests/**` | sin red, copias a `tmp_path`, ep. 001 solo lectura, ep. 002 nunca exigido, formato de las respuestas falsas, caché en `tmp_path`, sin `skip` |
| `.claude/rules/expedientes.md` | `fabrica/episodios/**` | formatos congelados, `fuentes.md` solo lectura, el motor solo escribe `historia/vN/`, estado máximo `guion_en_revision` |

### 19.6 Verify-critical config and local infrastructure

El «manifest» de este cambio no lo genera ningún scaffolder: lo emite este blueprint. Todos estos
archivos son reales bajo `workspace/`, con contenido completo, en su ruta del repo; ningún paso de §9
los escribe (salvo lo que dice cada fila).

| Archivo | Ruta en el proyecto | Qué `Verify` lo necesita | Resolución / entorno que lleva | Exclusión del bundle |
|---|---|---|---|---|
| requirements | `fabrica/herramientas/entornos/requirements-guionista.txt` | todos (instala pydantic, httpx, pytest, ruff) | pins `==` de §11 | n/a — pip no recorre el árbol |
| instalador | `fabrica/herramientas/entornos/instalar_guionista.sh` | Bootstrap y §20.1 | `RAIZ` derivada de `BASH_SOURCE`; escribe `guionista.pth` con `$RAIZ/fabrica/guionista` en el `purelib` del venv; no lee variables de entorno | n/a — no recorre el árbol |
| config de herramientas | `fabrica/guionista/pyproject.toml` | todos (`ruff check`, `ruff format --check`, `pytest`) | ruff: `known-first-party = ["guionista"]`, `target-version = "py313"`; pytest: `--import-mode=importlib -p no:cacheprovider`, `testpaths = ["tests"]` | `extend-exclude = ["blueprints"]` (ruff) y `norecursedirs = ["blueprints", …]` (pytest) |
| config del motor | `fabrica/guionista/guionista.toml` | 3–15 | rutas relativas a `RAIZ_REPO`; `backends.falso.dir` = `fabrica/guionista/tests/fixtures/respuestas`; `api_key_env` nombra una variable opcional | n/a — `tomllib` lee un archivo |
| prompts (11) | `fabrica/guionista/guionista/prompts/*.md` | 3 (carga) y 4–15 (render) | `version: 1`, `# sistema`, `# mensaje`, `{{variables}}` de §17 | n/a — se cargan por nombre |
| expediente sintético | `fabrica/guionista/tests/fixtures/episodio-prueba/{episodio.json,brief.md,fuentes.md,narrativa.md}` | 2, 6, 7, 12, 13 | A01–A03 en el formato del ep. 002; `MARCADOR-NARRATIVA-PRUEBA` | n/a — se copian por ruta |
| respuestas del backend falso (10) | `fabrica/guionista/tests/fixtures/respuestas/{biblia,hitos,escaleta,aperturas,variantes,juez_seleccion,escena,juez_rubrica,juez_hechos,diagnostico}.json` | 4–15 | arreglos JSON coherentes con los modelos del paso 2 y entre sí | n/a — se leen por nombre de etapa |
| servicios locales | — | ninguno | NOT APPLICABLE — ningún `Verify` necesita base de datos, cola ni red | — |

Las respuestas falsas fueron escritas para cumplir los chequeos: su plan pasa C03 (T01 se abre en S01 y
se cierra en S04), C04 (J01: S01 → S04), C05 (las 4 escenas cambian), C08 (tensiones 3, 5, 8, 9; el
máximo en el índice 3 ≥ 4 − ceil(1,6) = 2) y C09 (H01 en S01; H02 con A01 en S02; H03 con A02 y A03
en S03–S04); la variante 0 de cada escena es idéntica a su ficha y el juez elige el índice 0; sus
escenas pasan C01 (solo A01–A03), C02 (anclas presentes y únicas), C06 (intenciones del vocabulario),
C07 (sin dígitos) y C10; cada cita de `juez_rubrica.json` es una subcadena literal de la narración de
`escena.json`.

#### Resolution convention matrix

**La convención, una sola vez:** imports absolutos desde el paquete `guionista`
(`from guionista.modelos import Guion`), sin imports relativos ni `sys.path.append`; el paquete es
importable porque `instalar_guionista.sh` escribe en el `purelib` de `.venv-guionista` un
`guionista.pth` cuyo contenido es la ruta absoluta de `<raíz del repo>/fabrica/guionista`.

| Contexto | Comando que lo ejerce | Forma | Config + ajuste que la hace funcionar |
|---|---|---|---|
| Código de la aplicación | `.venv-guionista/bin/python -I -m guionista --version` | `from guionista.x import y` | `guionista.pth` (escrito por `instalar_guionista.sh`): `-I` desactiva el sitio de usuario y el cwd en `sys.path`, pero **no** el procesamiento de `.pth` del `site-packages` del venv |
| Pruebas | `.venv-guionista/bin/python -I -m pytest fabrica/guionista/tests -q` | `from guionista.x import y` en tests; fixtures desde `conftest.py` | el mismo `.pth` + `pyproject.toml` `addopts = "--import-mode=importlib"` (pytest no toca `sys.path`; los tests no se importan entre sí) |
| Scripts independientes | `bash fabrica/herramientas/entornos/instalar_guionista.sh` (único script; solo importa `pydantic` y `httpx`) y el subproceso `[sys.executable, "-I", "-c", …]` del paso 8 | `from guionista.intenciones import leer_intenciones` | el mismo `.pth` (el subproceso usa el intérprete del venv) |
| Build / bundle | ninguno — el paquete no se construye (`pyproject.toml` sin `[build-system]` ni `[project]`) | — | NOT APPLICABLE con razón: no hay artefacto de build |
| Lint (orden de imports) | `.venv-guionista/bin/ruff check fabrica/guionista` | `guionista` como primera parte | `pyproject.toml` `[tool.ruff.lint.isort] known-first-party = ["guionista"]` |
| `voz_dirigida.py` (lectura de intenciones) | pruebas del paso 8 | no se importa: `ast.parse` del archivo | `guionista.RUTA_VOZ_DIRIGIDA` derivada de `RAIZ_REPO` |

#### Cross-artifact value reconciliation

Alcance: valores literales (rutas, nombres de archivo, de backend, de etapa, de subcomando y de opción,
estados, versiones, etiquetas, números y códigos de salida) que aparecen en dos o más artefactos
emitidos (`workspace/**`, `tasks.json`, epics) o gates (§9 `Verify`/Checkpoint, §10 Bootstrap, §19,
§20), según el barrido del 2026-10-21. Las cadenas exactas que un `Verify` compara están además en
*Byte-exact artifact reconciliation*. La columna «Otros lugares» solo nombra lugares que
contienen el valor **literalmente**; cuando un artefacto lo arma por partes (p. ej. `RAIZ_REPO / "fabrica" / …`)
o usa una forma relativa, eso se dice en la columna «Fuente única» y no se cuenta como aparición.

| Valor compartido | Fuente única | Valor literal | Otros lugares donde aparece (literal) | Comparado |
|---|---|---|---|---|
| carpeta del venv | `instalar_guionista.sh` — `DEST="$RAIZ/.venv-guionista"` | `.venv-guionista` | `.gitignore` (línea `.venv-guionista/`, paso 1) · `settings.json` (reglas `.venv-guionista/bin/…`) · `CLAUDE.md` · `AGENTS.md` · todos los `Verify` · §10 Bootstrap · §20.1 · epics | sí |
| raíz del paquete | `instalar_guionista.sh` — escribe `"$RAIZ/fabrica/guionista"` en `guionista.pth`; `__init__.py` la recalcula con `parents[3]` (por partes) | `fabrica/guionista` | comentario de `__init__.py` (`<raíz>/fabrica/guionista/guionista/__init__.py`) · `settings.json` (`ruff check fabrica/guionista`, `ruff format --check fabrica/guionista`) · todos los `Verify` (ruff) · Checkpoint del paso 1 (`git add … fabrica/guionista`) · `CLAUDE.md` · `AGENTS.md` | sí |
| archivo de import | `instalar_guionista.sh` — `"$PURELIB/guionista.pth"` | `guionista.pth` | comentario de `pyproject.toml` · `CLAUDE.md` (regla de código 3) · §19.6 *Resolution convention matrix* · epics (Stack) | sí |
| carpeta de caché | `guionista.toml` — `[cache] dir` | `.cache-guionista` | `.gitignore` (línea `.cache-guionista/`, paso 1) · `Verify` del paso 1 (`.cache-guionista/x.json`) · `CLAUDE.md` y `AGENTS.md` (no negociable 6) | sí |
| respuestas falsas | `guionista.toml` — `[backends.falso] dir` | `fabrica/guionista/tests/fixtures/respuestas` | ruta de los archivos en `workspace/` · §19.6, tabla de archivos (`fabrica/guionista/tests/fixtures/respuestas/{…}.json`) · epics 01 y 02 (Stack: `fabrica/guionista/tests/fixtures/respuestas/*.json`). `.claude/rules/guionista-pruebas.md` y los pasos 5–12 usan la forma relativa `tests/fixtures/respuestas/` (no cuentan) | sí |
| expediente sintético | ruta de la carpeta en `workspace/` | `fabrica/guionista/tests/fixtures/episodio-prueba` | `settings.json` (`Bash(cp -R fabrica/guionista/tests/fixtures/episodio-prueba:*)`) · `Verify` de los pasos 2, 6, 7, 12 y 13 · §20.1 · `tasks.json` (verify de E1-T2, E1-T6, E1-T7, E2-T5, E2-T6) · epics. `conftest.py` la arma por partes (`DIR_FIXTURES / "episodio-prueba"`) | sí |
| narrativa de prueba | archivo en `workspace/` | `fabrica/guionista/tests/fixtures/episodio-prueba/narrativa.md` | `Verify` del paso 2 · `tasks.json` (E1-T2) · epic 01 (E1-T2). Los demás gates usan la copia `"$d/ep/narrativa.md"` y `conftest`/pruebas `episodio_prueba / "narrativa.md"` (no cuentan) | sí |
| expediente real 001 | `evals/casos.toml` (paso 14) — `guion`/`fuentes` del caso `001-arqueologos-del-futuro` | `fabrica/episodios/001-arqueologos-del-futuro` (y `…/guion.md`, `…/fuentes.md`) | `Verify` del paso 2 (carpeta), 10 y 11 (`guion.md`, `fuentes.md`) · criterios de los pasos 9, 10 y 11 · §20.1 (carpeta) · `tasks.json` (E1-T2, E2-T2, E2-T3, E2-T4) · epics · `.claude/rules/guionista-pruebas.md` (carpeta). `conftest.py` la arma por partes (`EPISODIO_001`) | sí |
| skill del motor | archivo en `workspace/` | `.claude/skills/guionista/SKILL.md` | Checkpoint del paso 15 (`git add`, `git ls-files --error-unmatch`) · `tasks.json` (`files` de E2-T8) · §10 *Files that must be committed* · §19.4 (`workspace/.claude/skills/guionista/SKILL.md`) · nota del Checkpoint del paso 1 · epics 01 y 02 | sí |
| skill episodio | archivo existente del repo | `.claude/skills/episodio/SKILL.md` | §10 Bootstrap (`git diff --quiet HEAD -- …`) · Do, `Verify` y Checkpoint del paso 15 · `tasks.json` (E2-T8) · epic 02 · §1 *Current state* | sí |
| narrativa | archivo existente del repo; `__init__.py` arma `RUTA_NARRATIVA` por partes | `.claude/skills/episodio/references/narrativa.md` | `CLAUDE.md` (tabla «Dónde vive cada cosa») · §1 *Current state* · §5 (`validar-entrada`) · fixture `episodio-prueba/narrativa.md` (su descripción). El párrafo del paso 15 usa la forma relativa `references/narrativa.md` (no cuenta) | sí |
| herramienta de voz | archivo existente del repo; `__init__.py` arma `RUTA_VOZ_DIRIGIDA` por partes | `fabrica/herramientas/voz_dirigida.py` | `CLAUDE.md` (tabla «Dónde vive cada cosa») · `.claude/rules/guionista-motor.md` · criterio del paso 8 y `tasks.json` (E2-T1) · §20.1 (gate `git diff --quiet …`) · epic 02 | sí |
| instalador | archivo en `workspace/` | `fabrica/herramientas/entornos/instalar_guionista.sh` | §10 Bootstrap · §20.1 · `settings.json` (`Bash(bash fabrica/herramientas/entornos/instalar_guionista.sh)`) · `CLAUDE.md` · `AGENTS.md` · Checkpoint del paso 1 · epics | sí |
| requirements | archivo en `workspace/`; el instalador lo nombra relativo a su carpeta (`"$AQUI/requirements-guionista.txt"`) | `fabrica/herramientas/entornos/requirements-guionista.txt` | §11 · `CLAUDE.md` · Checkpoint del paso 1 · epics (Stack) | sí |
| config del motor | archivo en `workspace/`; `__init__.py` arma `RUTA_CONFIG` por partes y es el valor por defecto de `cargar_config` (paso 3) y de `--config` (paso 4) | `fabrica/guionista/guionista.toml` | §5 (opción global `--config`) · `.claude/rules/guionista-motor.md` (`paths`) · `CLAUDE.md` (tablas de fuentes y de reglas) · epics (Stack) | sí |
| config de herramientas | archivo en `workspace/` | `fabrica/guionista/pyproject.toml` | Checkpoint del paso 1 (`git ls-files --error-unmatch`) · §19.6 tabla de archivos · epics | sí |
| carpeta de pruebas | `pyproject.toml` — `testpaths = ["tests"]` (relativo a `fabrica/guionista`) | `fabrica/guionista/tests` | argumento de `pytest` en todos los `Verify` y en §20.1 · `CLAUDE.md` · `AGENTS.md` · `.claude/rules/guionista-pruebas.md` (`paths: fabrica/guionista/tests/**`) · `guionista.toml` (prefijo de `backends.falso.dir`) | sí |
| línea base y casos | `guionista.toml` — `[evaluacion] casos` y `linea_base` | `fabrica/guionista/evals/casos.toml`, `fabrica/guionista/evals/linea-base.json` | paso 14 (Do, `Verify`, Checkpoint) · `tasks.json` (E2-T7) · epic 02 · §4 *Schema* | sí |
| tolerancia | `guionista.toml` — `[evaluacion] tolerancia` | `0.3` | criterio 3 del paso 14 · `tasks.json` (E2-T7) · epic 02 | sí |
| nombres de etapa | `guionista.toml` — tablas `[etapas.*]` | `biblia`, `hitos`, `escaleta`, `aperturas`, `variantes`, `juez_seleccion`, `escena`, `juez_rubrica`, `juez_hechos`, `reparar_escaleta`, `reparar_ficha`, `reparar_escena`, `reparar_bloque`, `diagnostico` | nombres de los diez `.json` de `tests/fixtures/respuestas/` (`biblia`, `hitos`, `escaleta`, `aperturas`, `variantes`, `juez_seleccion`, `escena`, `juez_rubrica`, `juez_hechos`, `diagnostico`) · la etapa que nombra cada paso 3–14 en su Do · epics | sí |
| prompts ↔ etapas | nombres de archivo de `guionista/prompts/` (con guion) | `biblia`, `hitos`, `escaleta`, `aperturas`, `variantes`, `juez-seleccion`, `escena`, `juez-rubrica`, `juez-hechos`, `reparar`, `diagnostico` | **Correspondencia explícita (el código la escribe tal cual):** `cargar_plantilla("juez-seleccion")` → `pedir("juez_seleccion", …)`; `cargar_plantilla("juez-rubrica")` → `pedir("juez_rubrica", …)`; `cargar_plantilla("juez-hechos")` → `pedir("juez_hechos", …)`; `cargar_plantilla("reparar")` → `pedir("reparar_escaleta" \| "reparar_ficha" \| "reparar_escena" \| "reparar_bloque", …)`; las demás tienen el mismo nombre de plantilla y de etapa. Aparecen como plantilla en el Do de los pasos 4, 6, 7, 8, 11 y 12, en §17 y en epics; como etapa, en `guionista.toml` y en los nombres de las respuestas falsas | sí |
| versión | `guionista/__init__.py` — `__version__` | `0.1.0` | `Verify` de los pasos 1 y 3 y §20.1 (`guionista 0.1.0`) · criterio 1 del paso 1 y `tasks.json` (E1-T1) · ejemplo de cabecera de `guion.md` (paso 9) · epics | sí |
| tags | §9 regla 6 | `guionista-paso-NN` | `checkpoint` de cada tarea en `tasks.json` · Checkpoint de cada paso · §9 regla 7 (`--source=guionista-paso-<NN-1>`) · §12 · §20.1 (`git tag -l 'guionista-paso-*'`, `git show guionista-paso-01`, worktree en `guionista-paso-15`) · epics | sí |
| carpeta de salida | `etapas/__init__.py::siguiente_version` (paso 6) | `historia/vN/` (en los gates, `historia/v1/`) | `CLAUDE.md` · `.claude/rules/guionista-motor.md` · `.claude/rules/expedientes.md` · skill `guionista` · `Verify` de los pasos 6, 7, 12 y 13 (`historia/v1/`) · §4 · §5 | sí |
| palabras por minuto | `etapas/__init__.py` — `PALABRAS_POR_MINUTO = 169` (paso 6) | `169` | §4 (C11) · Do y criterio 4 del paso 10 · `tasks.json` (E2-T3) · epics. El prompt `escaleta.md` lo escribe en palabras (no cuenta) | sí |
| variable de clave | `guionista.toml` — `api_key_env` | `GUIONISTA_API_KEY` | §10 · `CLAUDE.md` | sí |
| alias de modelo | `guionista.toml` — `modelo` por etapa | `opus`, `sonnet` | §17 · Do del paso 3 (`resolver`) · `.claude/rules/guionista-motor.md` · epic 01 | sí |
| archivos de agente | archivos en `workspace/` | `CLAUDE.md`, `AGENTS.md`, `.claude/settings.json`, `.claude/rules` | Checkpoint del paso 1 · §10 *Files that must be committed* · §20.1 (`git status --porcelain -- …`) · epics (Stack) · `CLAUDE.md` (tabla de reglas: `.claude/rules/guionista-motor.md`, `.claude/rules/guionista-pruebas.md`, `.claude/rules/expedientes.md`) | sí |
| bundle | este bundle | `blueprints` (desde la raíz) | `pyproject.toml` (`extend-exclude`, `norecursedirs`) · §10 Bootstrap (`blueprints/guionista/workspace`, `blueprints/guionista/blueprint.md`) · `settings.json` (`Bash(find blueprints/guionista/workspace -type f)`) | sí |
| nombres de backend | `guionista.toml` — nombres de las secciones `[backends.falso]`, `[backends.claude-code]`, `[backends.openai-compatible]`. **Contrato:** las `choices` de `--backend` en `cli.py` son exactamente estos tres nombres (el paso 4 lo prueba: `set(choices) == set(cargar_config().backends)`) | `falso`, `claude-code`, `openai-compatible` | `cli.py` (`choices` de `--backend`, paso 4) · §5 (`B` ∈ …) · `CLAUDE.md` (opciones comunes) · skill `guionista` (`--backend claude-code`, `--backend falso`) · `.claude/rules/guionista-pruebas.md` (backend `falso`) · `crear_backend` (pasos 3–4) · cada `Verify` con `--backend falso` (pasos 4, 6, 7, 11, 12, 13, 14) · paso 15 y §20.1 (`--backend claude-code` / `--backend falso`) · `tasks.json` · epics | sí |
| estados del episodio | skill `episodio` (`.claude/skills/episodio/SKILL.md`, «Estados de trabajo») | `guion_en_revision` (y `investigacion`, `listo_para_borrador`, permitidos por `adoptar`) | `CLAUDE.md` (no negociable 4) · `AGENTS.md` (no negociable 4) · skill `guionista` · `.claude/rules/expedientes.md` · paso 13 (`ESTADOS_PERMITIDOS`, criterios 2–3, `Verify`) · ejemplo de cabecera de `guion.md` (paso 9) · fixture `episodio-prueba/episodio.json` (`listo_para_borrador`) · §20.1 · `tasks.json` (E2-T6) · epic 02 | sí |
| subcomandos | `cli.py` — `add_parser(...)` (pasos 2, 4, 6, 10, 12, 13, 14) | `validar-entrada`, `planear`, `escribir`, `revisar`, `adoptar`, `evaluar`, `diagnostico` | §5 (tabla de rutas) · `CLAUDE.md` (tabla de comandos) · skill `guionista` (pasos 1–6) · párrafo del paso 15 (`planear`, `escribir`, `adoptar`, `revisar`) · `Verify` de los pasos 2, 4, 6, 7, 10–15 · §20.1 · `tasks.json` · epics | sí |
| opciones del CLI | `cli.py` — `add_argument(...)` | `--sin-jueces`, `--narrativa`, `--actualizar-linea-base`, `--backend`, `--modelo`, `--config`, `--version`, `--forzar` | §5 · `CLAUDE.md` (`--sin-jueces`, `--narrativa`, `--backend`, `--modelo`, `--config`, `--version`) · skill `guionista` (`--sin-jueces`, `--backend`, `--version`) · `Verify` de los pasos 1 y 3 (`--version`) y 2, 4, 6, 7, 10–15 (`--narrativa`, `--sin-jueces`, `--backend`, `--version v1`) · paso 14 y §17 (`--actualizar-linea-base`) · paso 13 (`--forzar`) · `tasks.json` · epics | sí |
| versión de ruff | `requirements-guionista.txt` — `ruff==0.17.1` | `0.17.1` | §10 Bootstrap (`# expect: «ruff 0.17.1»`) · §11 | sí |
| códigos de salida | §5 *Conventions* | `0` bien · `1` regresión de `evaluar` o `diagnostico` con `ok=false` · `2` entrada/configuración/uso · `3` violaciones con severidad `error` · `4` `ErrorLLM` | `CLAUDE.md` (Códigos de salida) · `.claude/rules/guionista-motor.md` (Errores tipados) · skill `guionista` (`0`, `2` y `3`) · criterios y `Verify` de los pasos 1, 2, 4, 6, 7, 10–14 · epics | sí |
| marcador de narrativa | fixture `episodio-prueba/narrativa.md` | `MARCADOR-NARRATIVA-PRUEBA` | criterio 3 del paso 6 · `tasks.json` (E1-T6) · epic 01 | sí |
| IDs del expediente sintético | fixture `episodio-prueba/fuentes.md` | `A01`, `A02`, `A03` | `Verify` y criterio 5 del paso 2 (`ids: A01 A02 A03`) · respuestas falsas (`hitos.json`, `escaleta.json`, `variantes.json`, `escena.json`) · `tasks.json` (E1-T2) · epic 01 | sí |
| etiqueta del guion | `adopcion.py` / `render.py` — `f"guionista-{version}"` (pasos 9, 12, 13) | `guionista-v1` (forma `guionista-vN`) | ejemplo de render del paso 9 · criterio 2 y `Verify` del paso 13 · `tasks.json` (E2-T6) · epic 02 | sí |
| sufijo de respaldo | `adopcion.py` (paso 13) | `.anterior-AAAA-MM-DD.md` | criterio 1 del paso 13 · `.claude/rules/expedientes.md` · §12 · `tasks.json` (E2-T6) · epic 02 | sí |
| vocabulario de intenciones | `fabrica/herramientas/voz_dirigida.py` — dict `INTENCIONES` | `INTENCIONES` | `CLAUDE.md` · paso 8 (`leer_intenciones`) · paso 10 (C06) · §4 (C06) · `tasks.json` (E2-T3) · epic 02 | sí |
| id del expediente sintético | fixture `episodio-prueba/episodio.json` — `"id": "900"` | `900` | fixture `brief.md` (`Episodio 900`) y `fuentes.md` (`Ep. 900`) · prueba del paso 2 (`meta["id"] == "900"`) · ejemplos de render del paso 9 (`# Episodio 900 — …`, `episodio 900`) · epics 01 y 02 | sí |
| título de la primera escena | fixture `respuestas/escaleta.json` (`S01`) | `La marraqueta de ayer` | `variantes.json` · `escena.json` · ejemplos y criterios del paso 9 · `tasks.json` (E2-T2) · epic 02 | sí |
| IDs de escena del plan sintético | fixture `respuestas/escaleta.json` | `S01`, `S02`, `S03`, `S04`; índice de variante `0`/`1` | `variantes.json` · `juez_seleccion.json` (`indice` 0 por escena) · `escena.json` · criterio 1 del paso 8 (`S01` a `S04`) · criterio 2 del paso 7 (índice 1 para `S02`) · pasos 9 y 12 (`S01`, `S02`, `S03` en pruebas) · `tasks.json` (E1-T7, E2-T1, E2-T2) · epics | sí |
| prueba del expediente | `tasks.json` (`files` de E1-T2) | `fabrica/guionista/tests/test_expediente.py` | Do y Checkpoint del paso 2 · `CLAUDE.md` (comando «Una prueba») · epic 01 (Stack, Files, Checkpoint) · §3 | sí |
| prueba de escribir | `tasks.json` (`files` de E2-T5) | `fabrica/guionista/tests/test_escribir.py` | Do y Checkpoint del paso 12 · epic 02 (Stack, Files, Checkpoint) · §3 | sí |
| expediente de ejemplo | `CLAUDE.md` (valor de ejemplo de `EP`) | `002-poleron-que-no-calienta` | skill `guionista` (`EP=…`) · §3 (árbol de ejemplo) | sí |
| modo de import de pytest | `pyproject.toml` — `addopts` | `--import-mode=importlib` | §19.6 (tabla de archivos y *Resolution convention matrix*) · `.claude/rules/guionista-pruebas.md` · epics | sí |
| globs de las reglas | `paths` del frontmatter de cada `.claude/rules/*.md` | `fabrica/guionista/guionista/**`, `fabrica/guionista/guionista.toml`, `fabrica/guionista/tests/**`, `fabrica/episodios/**` | `CLAUDE.md` (tabla «Reglas por área») · §19.5 | sí |
| skill de locución | skill existente del repo | `direccion-locucion` | skill `guionista` (paso 7) · §19.4 · §1 (*Current state* y Non-Goals) · §20.1 (escucha) | sí |
| modelos y prompts | `tasks.json` (`files` de E1-T2) / archivos de `workspace/` | `fabrica/guionista/guionista/modelos.py`, `fabrica/guionista/guionista/prompts/` | `CLAUDE.md` (tabla «Dónde vive cada cosa») · `.claude/rules/guionista-motor.md` (`guionista/prompts/<nombre>.md`) · §3 · §4 · §17 · §19.6 · Checkpoint del paso 2 · epics | sí |
| archivos de cada paso (agregado) | `tasks.json` — `files[]` de cada tarea | cada ruta de `files[]` | §9 Do y Checkpoint (`git add <rutas>`) · epic, **Files** y Checkpoint de la tarea · §3 (árbol) | sí |

Cada contrato se ejerce en el primer paso donde existen ambos lados: venv + paquete + `.pth` +
`__version__` en el paso 1 (`--version`); `guionista.toml` ↔ respuestas falsas en el paso 3
(`crear_backend("falso", cargar_config())` responde `{"ok": true}` a la etapa `diagnostico`) y prompts en
el paso 3 (carga de cada uno); config + plantilla + gateway + CLI en el paso 4
(`diagnostico --backend falso`); etapas ↔ respuestas en el paso 6
(`planear` por CLI); casos ↔ línea base en el paso 14.

#### Byte-exact artifact reconciliation

Este blueprint no emite archivos «golden» que un `Verify` compare byte a byte. Sí escribe literales
que los `Verify` buscan con `grep`; cada uno se reconcilió:

| Literal | Lo produce | Primero comparado en | Reglas del blueprint que lo fijan | Llamada en el runtime fijado | Ambos confirmados |
|---|---|---|---|---|---|
| `guionista 0.1.0` | argparse `action="version"` con `f"guionista {__version__}"` | paso 1 | `__version__ = "0.1.0"` (paso 1) | argparse imprime la cadena `version` tal cual en stdout y sale 0 (comportamiento estable de argparse en 3.x) | sí |
| `usage: guionista` (prefijo de stderr) | `parser.print_help(sys.stderr)` con `prog="guionista"` | paso 1 (prueba) | `prog="guionista"` | argparse en 3.13 empieza la ayuda con `usage: ` + `prog`; con `-I` se ignora `PYTHON_COLORS` (y el color llega recién en 3.14) | sí — ejecutado 2026-10-21 en smoke test (Python 3.13.5): test_sin_subcomando_sale_2_con_ayuda pasó |
| `id: 001`, `ids: F01 C01 ` | `resumen()` sobre el ep. 001 real | paso 2 | `episodio.json` del ep. 001 dice `"id": "001"`; su tabla `## Afirmaciones` empieza con las filas `F01` y `C01` (leído el 2026-10-20) | — (formato propio) | sí |
| `ids: A01 A02 A03` | `resumen()` sobre `episodio-prueba` | paso 2 | `fuentes.md` sintético de §19.6 | — | sí |
| `diagnostico: ok` | `_cmd_diagnostico` | paso 4 | paso 4 | — | sí |
| `## Puntajes`, `evaluación: sin regresiones` | `informe_revision`, `evaluar` | pasos 11, 14 | pasos 10–11, 14 | — | sí |
| `"estado": "guion_en_revision"`, `"version_guion": "guionista-v1"` | `json.dumps(meta, ensure_ascii=False, indent=1)` | paso 13 | paso 13 | con `indent` no nulo, `json.dumps` usa por defecto los separadores `(",", ": ")`: clave, `": "`, valor | sí |
| `### S01 · … · N palabras`, `{intención} ` | `render_lectura`, `render_locucion` | paso 12 (regex) | paso 9 | — | sí |

---

## 20. Acceptance Gate, Risks & Decision Log

### 20.1 Global acceptance gate

El cambio está **terminado** cuando cada comando de abajo sale 0 desde la raíz del repo, con el bundle
presente.

```bash
bash fabrica/herramientas/entornos/instalar_guionista.sh                           # expect: exit 0 (re-ejecución idempotente)
.venv-guionista/bin/ruff check fabrica/guionista                                   # expect: exit 0, sin hallazgos
.venv-guionista/bin/ruff format --check fabrica/guionista                          # expect: exit 0
.venv-guionista/bin/python -I -m pytest fabrica/guionista/tests -q                 # expect: exit 0, 0 failed, 0 skipped
.venv-guionista/bin/python -I -m guionista --version | grep -qx 'guionista 0.1.0'   # expect: exit 0 — el entry point corre
.venv-guionista/bin/python -I -m guionista validar-entrada fabrica/episodios/001-arqueologos-del-futuro | grep -qx 'id: 001'   # expect: exit 0
.venv-guionista/bin/python -I -m guionista evaluar --backend falso | grep -qx 'evaluación: sin regresiones'   # expect: exit 0
d="$(mktemp -d)" && cp -R fabrica/guionista/tests/fixtures/episodio-prueba "$d/ep" && .venv-guionista/bin/python -I -m guionista planear "$d/ep" --backend falso --narrativa "$d/ep/narrativa.md" && .venv-guionista/bin/python -I -m guionista escribir "$d/ep" --version v1 --backend falso --narrativa "$d/ep/narrativa.md" && .venv-guionista/bin/python -I -m guionista adoptar "$d/ep" v1 && grep -q '"estado": "guion_en_revision"' "$d/ep/episodio.json"   # expect: exit 0 — flujo completo sobre una copia
.venv-guionista/bin/python -I -m guionista diagnostico --backend claude-code | grep -q '^diagnostico: ok'   # expect: exit 0 — conexión real
```

Toda expectativa es una propiedad, no un conteo. Toda línea sale 0 en un build correcto y falla por la
razón que dice (ningún `!` ni `test $? -ne 0`).

Gates manuales — checklist posterior al build, una vez:

- [ ] `git tag -l 'guionista-paso-*'` lista una etiqueta por cada paso de §9 (de `guionista-paso-01` a `guionista-paso-15`).
- [ ] Cada archivo de §10 *Files that must be committed* está en Git: `git ls-files --error-unmatch <ruta>` sale 0 **una ruta por invocación** (por ejemplo `git ls-files --error-unmatch CLAUDE.md`, luego `git ls-files --error-unmatch .claude/settings.json`, …), y `status=0; git check-ignore -q <ruta> || status=$?; test "$status" -eq 1` sale 0 para cada una.
- [ ] Las líneas de ignore entraron en el paso 1 y antes de cualquier commit que pudiera tomar el venv o la caché: `git show guionista-paso-01 -- .gitignore | grep -qx '+.venv-guionista/'` y `git show guionista-paso-01 -- .gitignore | grep -qx '+.cache-guionista/'` salen 0, y `git ls-files .venv-guionista .cache-guionista` no imprime nada.
- [ ] El bloque Bootstrap de §10 se corrió una segunda vez sobre el árbol ya preparado, **salió 0** y no cambió nada que importe: `git status --porcelain -- fabrica/herramientas/entornos fabrica/guionista CLAUDE.md AGENTS.md .claude/settings.json .claude/rules` no imprime nada.
- [ ] Cada fila de §19.6 *Cross-artifact value reconciliation* dice `Comparado: sí`, y los gates de ruff y pytest de arriba se corrieron desde la raíz con el bundle presente.
- [ ] Cada fila de §19.6 *Byte-exact artifact reconciliation* dice `Ambos confirmados: sí`.
- [ ] Cada non-goal de §1 sigue sin construirse; `fabrica/herramientas/voz_dirigida.py` no cambió: `git diff --quiet guionista-paso-01~1 HEAD -- fabrica/herramientas/voz_dirigida.py` sale 0.
- [ ] Un rollback de prueba, en un worktree temporal (no toca el árbol de Felipe ni ninguna rama).
      **Lo corre Felipe a mano, en su propia terminal y fuera de Claude Code, como el Bootstrap: no lo
      cubre el allowlist**, y `settings.json` deniega `Bash(git -C:*)` a propósito, así que el builder no
      puede ni debe correrlo:
      `w="$(mktemp -d)/r" && git worktree add --detach "$w" guionista-paso-15 && git -C "$w" revert --no-edit guionista-paso-15 && git -C "$w" diff --quiet guionista-paso-14 HEAD -- .claude/skills/episodio/SKILL.md && git worktree remove --force "$w"`
      sale 0: revertir el commit del paso 15 deja la skill `episodio` idéntica a la del paso 14, y el
      worktree se borra. Si una parte falla, el worktree queda en `$w`: bórralo con
      `git worktree remove --force "$w"`.
- [ ] **Escucha de Felipe** (no es un gate automático): el primer guion real escrito con `--backend claude-code` sobre un expediente nuevo se adopta, se escucha con `direccion-locucion` y Felipe registra su juicio en `episodio.json`.

**Ninguna advertencia se ignora.**

### 20.2 Risk register

| Riesgo | Prob. | Impacto | Primera señal | Mitigación |
|---|---|---|---|---|
| Salida formulaica (la crítica a Dramatron) | M | A | `originalidad` ≤ 3 en `evaluar` con `claude-code` | tres aperturas + dos variantes por escena con juez + criterio `originalidad`; medir antes de cada cambio de prompt (Felipe) |
| El juez LLM no es la audiencia | A | M | puntajes altos en guiones que a Felipe no le gustan | la escucha de Felipe es la aprobación final; el motor nunca deja un estado más allá de `guion_en_revision` |
| Límites de uso de la suscripción en `claude -p` | M | M | `ErrorReintentable` repetidos o rechazos por límite | caché por hash, `--max-turns 1`, jueces en `sonnet`, modelo por etapa en `guionista.toml` |
| Datos inventados | M | A | `C01` o `C12` en `informe.md` | solo la «redacción» entra al prompt; C01 + juez de hechos bloquean; Felipe no adopta con errores |
| Deriva del formato de `guion.md` | M | M | `parsear_guion` falla o pierde escenas en un guion nuevo | parser probado con el ep. 001 real y, cuando existe, con el ep. 002; render ↔ parser |
| Licencias de las referencias (MUSE CC BY-NC; StoryDaemon sin LICENSE) | B | A | código o prompt copiado de esos proyectos | solo ideas; ningún código ni prompt copiado (§20.3, decisión 14) |
| Cambios de Felipe sin commit en `.claude/skills/episodio/SKILL.md` | A | B | el paso 15 se detiene en su precondición | Felipe commitea o descarta antes del paso 15; los Checkpoint nunca usan `git add -A` |
| `claude -p` carga el `~/.claude/CLAUDE.md` global de Felipe aunque el cwd esté vacío | M | B | respuestas que mencionan instrucciones del navegador u otras | `--system-prompt-file` reemplaza el sistema, `--tools ""` impide actuar; si molesta, revisar en la referencia del CLI una opción para no cargar memoria y agregarla al backend |
| `claude -p` anidado dentro de una sesión de Claude Code (`CLAUDECODE=1`) no funciona | — | A | `diagnostico --backend claude-code` falla dentro del builder | **VERIFICADO que funciona** (2026-10-20, hilo principal): `claude -p --output-format json --model sonnet --tools "" --disallowedTools "mcp__*" --max-turns 1 --no-session-persistence` desde un directorio temporal vacío devolvió JSON con `total_cost_usd` y `usage`. No hace falta limpiar variables de entorno |
| El caso 002 de `evaluar` es volátil (no está en Git) | M | B | la línea base cambia según la máquina | `evals/casos.toml` trae solo el caso 001 (commiteado) y la línea base se genera solo con él; agregar 002 a mano en `casos.toml` es opcional y local, y se documenta como caso volátil: si se agrega, su entrada en la línea base solo vale en la máquina de Felipe |
| httpx sin releases desde 2024-12 | B | B | un CVE o incompatibilidad con Python | se usa solo para un POST; migrar a httpx2 es un cambio de import (§20.3) |
| Dependencias transitivas sin pin | M | B | una prueba cambia de resultado tras reinstalar | pins exactos de las 4 directas; congelar con `pip freeze` si pasa |
| Defecto previo: rutas fijas `/home/neo/VideosAutomatizados` en herramientas viejas (p. ej. `instalar_whisper.sh`) | A | M | una herramienta vieja escribe o busca fuera del repo | fuera de alcance (non-goal); el guionista deriva todo de `__file__` / `BASH_SOURCE` |

### 20.3 Decision log

| # | Decisión | Alternativa rechazada | Por qué | Se revierte si |
|---|---|---|---|---|
| 1 | venv + pip + `requirements-guionista.txt` | uv (default del track) | convención del repo; un segundo estilo de entorno confunde | el repo adopta uv para todas sus herramientas |
| 2 | Tags `guionista-paso-NN` | `step-NN-<slug>` del template | el repo es compartido con futuros blueprints; el prefijo evita choques y sigue el idioma del repo | se decide un esquema de tags común del repo |
| 3 | `git add <rutas>` en cada Checkpoint | `git add -A` del template | el árbol tiene cambios de Felipe sin commit | el árbol queda siempre limpio |
| 4 | Paquete importable con `guionista.pth` | `pip install -e` con `[project]` + `[build-system]` | sin red de build ni metadatos de paquete; el motor no se distribuye | el motor se publica o se usa desde otro repo |
| 5 | Ficción = tipo que **empieza** por «ficci» | «contiene ficci» (el brief) | el ep. 001 tiene `C10` con tipo «Hecho sobre un libro de ficción», que es un hecho | aparece una ficción cuyo tipo no empieza por «ficci» |
| 6 | C01 excluye tokens `S\d\d` de la viñeta de afirmaciones | todos los tokens `[A-Z]\d{2,3}` | el ep. 001 menciona `S05` dentro de la viñeta de afirmaciones de `S04` | un expediente usa IDs de afirmación con prefijo S |
| 7 | Prompts y respuestas falsas los emite el blueprint (§19.6) | que los escriba el builder | los prompts son el corazón del producto y las respuestas falsas deben cumplir los chequeos: escritos por el builder, el gate probaría lo que el builder decidiera | los evals con `claude-code` muestran que un prompt rinde peor que una alternativa |
| 8 | Código `C13` (aviso) para puntajes descartados y frases no encontradas | no registrar | sin registro, un juez que alucina citas pasa inadvertido | — |
| 9 | El backend falso nunca usa caché | caché para todos | el falso responde por orden de llamada; la caché desordenaría las respuestas | el falso pasa a responder por clave de petición |
| 10 | `adoptar` exige `--forzar` si el estado está más allá de `guion_en_revision` | adoptar siempre | evita reemplazar el guion de un episodio ya producido por accidente | Felipe pide reescribir episodios cerrados con frecuencia |
| 11 | `version_guion = "guionista-vN"` | numeración libre | deja claro qué guion vino del motor y de qué carpeta | Felipe pide otra convención |
| 12 | `claude -p` con alias por etapa | SDK `anthropic` con IDs | usa la suscripción; sin claves | Felipe pasa a facturación por API |
| 13 | httpx 0.28.1 | httpx2 (el track) | verificado en esta sesión; un POST simple | httpx deja de instalarse en el Python del repo |
| 14 | Ideas de Dramatron (cascada), MUSE/McKee (cambio de valor, idea rectora), IBSEN (hitos con juez), GOAT (ficha de escena), StoryDaemon (memoria, tensión, hilos) y ConWriter (validadores determinísticos, reparación por alcance; MIT) | copiar código o prompts | MUSE es CC BY-NC y StoryDaemon no tiene LICENSE: solo ideas, **ningún código ni prompt copiado** | — |
| 15 | `.gitignore` editado en el paso 1 y no en el Bootstrap | Bootstrap | el repo ya tiene `.gitignore` y commits; ningún commit ocurre antes del paso 1 y el venv de 3.13 se ignora solo | aparece un commit con `-A` en el flujo |
| 16 | Sin mypy | mypy (default del track) | el repo no tiene type checker; pydantic valida en tiempo de ejecución | el motor supera ~3.000 líneas |
| 17 | Archivos extra `aperturas.json` y `guion.json` en `historia/vN/` | solo los `.md` | `escribir` necesita la apertura elegida sin parsear markdown; `guion.json` hace reproducible un informe | — |
| 18 | `revisar` del paso 10 sale 2 sin `--sin-jueces` hasta el paso 11 | jueces vacíos | ningún gate anterior puede depender de una llamada real que llegaría después | — |
| 19 | Planear repara antes **y** después de las variantes | solo después | permite omitir variantes si el plan no se sostiene y mantiene válidas las pruebas del paso 6 | — |

### 20.4 What to build next

1. Escucha asistida: comparar `guion-locucion.md` con el audio real (cuando la escucha necesite edición manual en cada episodio).
2. Personajes simulados que discuten la escena (IBSEN completo), si `personajes` queda ≤ 2 de forma sostenida.
3. Verticales desde la escaleta, cuando el largo esté estable.
4. Investigación asistida de fuentes, si buscar fuentes toma más de un día por episodio durante un mes.
5. Corregir las rutas fijas antiguas de `fabrica/herramientas/` en un blueprint propio.

---

*Fin del blueprint. El orden de construcción es §9. Se termina cuando §20.1 está en verde.*
