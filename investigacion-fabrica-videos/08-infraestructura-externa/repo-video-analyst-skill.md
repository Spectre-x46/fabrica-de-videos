# Revisión: ninestonelee/youtube-video-analyst-skill

Revisado el 2026-10-13 en modo solo lectura. Se clonó con `git clone --depth 1` en `scratchpad/repos-externos/youtube-video-analyst-skill/` y no se ejecutó ni instaló nada del repositorio. Para comprobar la dependencia, se descargó por separado el código fuente de `youtube-transcript-api` 1.2.4 desde PyPI (en `scratchpad/pypi-yta/`) y solo se leyó, sin instalarlo.

Etiquetas: **[H]** = HECHO VERIFICADO (con `archivo:línea`), **[I]** = INFERENCIA FUNDAMENTADA, **[D]** = DESCONOCIDO.

## 1. Ficha

| Campo | Valor |
|---|---|
| URL | https://github.com/ninestonelee/youtube-video-analyst-skill |
| Autor | `ninestonelee` (redistribución). Diseño original atribuido a "Ship Shit Dev" (`shipshitdev`) [H] `README.md:99-100`, `plugin.json:5-9` |
| Licencia | MIT. El texto real dice "Copyright (c) 2025 Ship Shit Dev (shipshitdev) / Copyright (c) 2026 ninestonelee (redistribution)" [H] `LICENSE:1-4` |
| Último commit | `8234b1e`, 2026-05-13, "feat: initial release…". Es el **único commit** del repo (la API da 1 commit) [H] |
| Tamaño | 7 archivos y unos 25 KB. Hay un solo script de Python (5,5 KB, 183 líneas); el resto es Markdown y JSON [H] |
| Lenguaje | Python (solo por `fetch_transcript.py`). En la práctica es un **prompt en Markdown** [H] |
| Estrellas / forks | 1 / 0 (API de GitHub, 2026-10-13) [H] |
| Origen | El repo de `shipshitdev` (ahora `shipshitdev/skills`, 3539 rutas) **ya no contiene** ninguna ruta con "youtube", "viral" o "transcript" [H]. No se sabe si la versión original existió ahí ni cuál era [D] |

## 2. Qué es y cómo se usa

```
SKILL.md                      # skill de Claude Code: persona + 11 secciones de análisis (prompt)
plugin.json                   # metadatos
scripts/fetch_transcript.py   # descarga los subtítulos/transcripción
reference/analysis-framework.md  # checklist, taxonomías, frases, "Viral Scorecard" /70
README.md, LICENSE, .gitignore
```

- **Es una sola skill**, un prompt largo. No incluye agentes, servidores MCP, comandos propios ni código de análisis [H] (no hay otros archivos).
- **Cómo obtiene el video: solo el texto de la transcripción.**
  - No descarga video ni audio, no extrae fotogramas, no lee la miniatura y no obtiene metadatos como título, vistas, fecha o duración [H] (el único código de red es `fetch_transcript.py:90,104`).
  - Prefiere los subtítulos manuales, después los automáticos y por último cualquiera del **mismo idioma**. El idioma por defecto es `en` [H] `fetch_transcript.py:93-101,153`. El comentario de la línea 100 dice "any available transcript", pero el código solo busca `[language]`.
  - **Por defecto, la salida no lleva marcas de tiempo** (`--timestamps` es opcional) [H] `fetch_transcript.py:113-117,147-149`. El comando que indica la skill no pasa ese flag [H] `SKILL.md:34`.
  - La otra vía es que el usuario pegue la transcripción, por ejemplo copiada de ytscribe.ai o youtubetotranscript.com [H] `SKILL.md:39-45`.
- **Cómo hace el análisis.** Todo lo hace el LLM leyendo la transcripción. El prompt le asigna la persona de un "former YouTube algorithm engineer" que "mapped the neural patterns behind 5,000+ viral videos" [H] `SKILL.md:15`, y le pide 11 secciones más una hoja de referencia [H] `SKILL.md:65-153,172-242`.
- **Incoherencias internas** [H]:
  - El README describe 8 secciones (`README.md:80-91`) y SKILL.md tiene 11.
  - La ruta del script en `SKILL.md:34` (`library/agents/.claude/skills/...`) no coincide con la ruta de instalación del README (`~/.claude/skills/youtube-video-analyst`, `README.md:24-25`). Parece heredada de otro monorepo.
  - Se remite a una skill `content-creator` que no está incluida (`SKILL.md:246`).

## 3. Dependencias y servicios externos

| Elemento | Detalle | Etiqueta |
|---|---|---|
| `youtube-transcript-api` | Es la única dependencia. Se instala con `pip install` **sin versión fijada** y no hay `requirements.txt` | [H] `README.md:43`, `fetch_transcript.py:22-27` |
| **El script no funciona con la versión actual** | Llama a `YouTubeTranscriptApi.list_transcripts(...)` como método estático (`fetch_transcript.py:90`) y lee `entry["text"]` (`:109`). En la versión 1.2.4 de PyPI (2026-01-29), ese método **no existe** (la clase solo tiene `__init__`, `fetch` y `list`, en `_api.py:13,51,76`) y cada fragmento es un `@dataclass` sin `__getitem__` (`_transcripts.py:34-47`). | [H] (fuente de la librería) |
| Consecuencia | Si se instala sin fijar versión, el `except Exception` (`fetch_transcript.py:127-128`) atrapa el `AttributeError`. El script **imprime "Error: …" y sale con código 0** (`:179`), así que el LLM podría recibir un mensaje de error en lugar de la transcripción. Solo funcionaría con versiones 0.x. | [I] (no se ejecutó) |
| Servicio de YouTube | La librería hace scraping de `youtube.com/watch` y de la API interna `youtubei/v1/player`, haciéndose pasar por el cliente ANDROID. No es una API oficial y puede fallar por `RequestBlocked` o `PoTokenRequired`. | [H] `youtube_transcript_api/_settings.py:1-3`, `_transcripts.py:136,404` |
| LLM | El propio Claude Code que ejecuta la skill. No llama a ninguna otra API. | [H] |
| Claves y costos | No pide claves (`fetch_transcript.py:6`). El único costo son los tokens del LLM: el prompt pide una salida de 11 secciones y "Be exhaustive" (`SKILL.md:59`). | [H] / [I] |
| YouTube Data API / Analytics API | **No se usan** | [H] (no aparecen en ningún archivo) |

## 4. Inventario de métricas y señales

Lo único que entra al análisis es el texto de la transcripción, que es contenido y no una métrica. No hay ningún cálculo en código: todas las "señales" las produce el LLM o vienen de reglas fijas del prompt.

| # | Señal | Origen | Tipo |
|---|---|---|---|
| 1 | Tipo de gancho primario y su "mecanismo psicológico" | `SKILL.md:67` | L |
| 2 | Ganchos secundarios "with timestamp markers" | `SKILL.md:68` | L |
| 3 | Marco de contenido (PAS, Story-Lesson-CTA…) | `SKILL.md:74` | L |
| 4 | Beat map / puntos de transición | `SKILL.md:75` | L |
| 5 | Ritmo: picos y valles de energía | `SKILL.md:76` | L |
| 6 | % de tiempo por sección | `SKILL.md:78`, `analysis-framework.md:21` | L |
| 7 | Bucles abiertos, brechas de curiosidad, payoffs, cliffhangers | `SKILL.md:82-87` | L |
| 8 | Pattern interrupts | `SKILL.md:83` | L |
| 9 | Arco emocional ("Graph the emotional journey") | `SKILL.md:91` | L |
| 10 | Palabras gatillo, identity hooks, us vs. them, status plays | `SKILL.md:92-96` | L |
| 11 | Marco narrativo, conflicto, anclas de especificidad | `SKILL.md:100-105` | L |
| 12 | Patrones lingüísticos (ritmo de frases, repetición, "you/we") | `SKILL.md:109-114` | L |
| 13 | "Algorithm signals": watch-time optimizers, share/save triggers | `SKILL.md:118-122` | L |
| 14 | Alineación miniatura/título (sin tener ni miniatura ni título) | `SKILL.md:123` | L |
| 15 | Shareability Score 1-10 | `SKILL.md:135`, `analysis-framework.md:198` | L |
| 16 | Comment Bait Density ("measured", aunque no hay conteo en código) | `SKILL.md:136`, `analysis-framework.md:69,199` | L |
| 17 | Controversy calibration / niche crossover | `SKILL.md:137-138` | L |
| 18 | Hook Strength /10 | `analysis-framework.md:195` | L |
| 19 | Retention Mechanics /10 (sin datos de retención) | `analysis-framework.md:196` | L |
| 20 | Emotional Intensity /10 y su mapa | `analysis-framework.md:197`, `SKILL.md:139` | L |
| 21 | Practical Value /10 | `analysis-framework.md:200` | L |
| 22 | Production Quality /10 (sin ver la imagen ni oír el audio) | `analysis-framework.md:201` | L |
| 23 | Gancho = "first 3-8 seconds" | `SKILL.md:67`, `analysis-framework.md:11` | R |
| 24 | Taxonomía cerrada de 6 tipos de gancho | `SKILL.md:67`, `analysis-framework.md:90-97` | R |
| 25 | 4 plantillas de estructura (PAS, Story-Lesson-CTA, List-Depth-Summary, Before-After-Bridge) | `analysis-framework.md:103-133` | R |
| 26 | 3 arcos emocionales canónicos | `analysis-framework.md:139-155` | R |
| 27 | Frases "power phrase" predefinidas | `analysis-framework.md:161-185` | R |
| 28 | Total = suma no ponderada de 7 notas, sobre 70 | `analysis-framework.md:193-202` | R |
| 29 | Umbrales: 60-70 "Viral potential", 45-59, 30-44, <30 | `analysis-framework.md:204-209` | R |
| 30 | "Keep the timing — Match percentage breakdowns" | `analysis-framework.md:218` | R |
| 31 | Premisa: "Every sentence exists for a reason in viral content" | `SKILL.md:59` | R |

**Conteo: H = 0 · P = 0 · L = 22 · R = 9.**

Notas:
- **Tiempos inventados.** Sin `--timestamps`, las marcas de tiempo, los "primeros 3-8 s" y los porcentajes de tiempo que pide el prompt (señales 2, 6 y 23) solo pueden **estimarse a partir de la posición en el texto** [I]. Incluso con el flag, `start` y `duration` son tiempos de pantalla del subtítulo y no de habla; la librería avisa que pueden solaparse (`_transcripts.py:39-46`) [H].
- **No comprueba que el video tenga éxito.** El prompt da por hecho que el video "explotó" (`SKILL.md:15,59`), pero no consulta vistas ni ningún otro dato [H].
- **Pide cosas que no puede ver.** Las señales 14 y 22 piden juzgar la miniatura, el título y la calidad de producción, y nada de eso llega al modelo [H].

## 5. Metodología y evidencia

- **No cita ningún estudio, dataset ni fuente** [H] (en los 7 archivos no aparecen referencias, enlaces a papers ni datos).
- **Las afirmaciones de autoridad no tienen respaldo.** "Former YouTube algorithm engineer" y "5,000+ viral videos" (`SKILL.md:15`) son parte de la persona del prompt, sin datos detrás [H]. Esto empuja al modelo a responder con un exceso de confianza [I].
- **Los umbrales son arbitrarios.** El "3-8 s", los cortes 60/45/30 sobre 70 y el peso igual para los 7 criterios no se justifican en ninguna parte [H] `analysis-framework.md:193-209`.
- **No hay validación.** Ninguna puntuación se compara con resultados reales: no hay retención, vistas, CTR, conjunto de prueba ni comparación entre videos exitosos y fallidos [H]. Las notas /10 son juicio del LLM sobre un texto [H], y probablemente cambien de una ejecución a otra porque no hay rúbrica con anclas [I].
- **El enfoque es de copywriting para marketing** (CTA, "engagement bait", "Steal This", "clone a viral formula") [H] `SKILL.md:125-131,155`, `analysis-framework.md:215-222`. No trata el aprendizaje ni la comprensión.

## 6. Calidad y riesgos

| Aspecto | Evaluación |
|---|---|
| Ejecución de código | La skill le pide al agente que ejecute `python …/fetch_transcript.py` [H] `SKILL.md:33-35`. El script es corto y no hace nada peligroso: no usa `eval` ni `subprocess`, y solo escribe en disco con `-o` [H] `fetch_transcript.py:174-176`. El riesgo real es instalar la dependencia sin versión fijada [I]. |
| Credenciales | No maneja ninguna [H]. |
| Red | Solo hace peticiones a youtube.com a través de la librería [H]. |
| Términos de servicio | La librería usa scraping de endpoints internos no oficiales (`youtubei/v1/player`) [H]. Esto probablemente contraviene los ToS de YouTube sobre acceso automatizado, aunque no descarga video ni audio [I]. |
| Inyección de prompt | La transcripción de un tercero entra directamente al contexto del agente y no se aísla [H]. Es un riesgo bajo pero real en un agente con acceso a Bash [I]. |
| Mantenimiento | Tiene un solo commit (2026-05-13), sin issues ni actividad posterior [H]. El script está roto con la versión actual de la librería [H]/[I] (§3). |
| Calidad | Los errores se devuelven como texto con código de salida 0 [H] `fetch_transcript.py:121-128,179`. La documentación tiene incoherencias (§2). Hay buen manejo de los formatos de URL [H] `:34-62`. |

## 7. Relevancia para nuestra investigación

**No es infraestructura para medir la curiosidad o la retención humanas.** Es una checklist de lectura atenta convertida en prompt. Pueden servir algunas ideas, siempre como hipótesis:

| Elemento | Posible uso | Condición |
|---|---|---|
| Lista de categorías (bucles abiertos, payoffs, pattern interrupts, anclas de especificidad, arco emocional) `SKILL.md:80-105` | Hipótesis: sirve como **esquema de anotación** para marcar guiones de videos educativos y luego **cruzarlo con datos humanos** (curva de retención propia, "most replayed"). | Las anotaciones del LLM se tratan como etiquetas candidatas y no como medición. Hay que validarlas contra datos H. |
| Emparejar bucles abiertos con su payoff | Hipótesis: medir la distancia en segundos entre que se plantea una pregunta y se responde podría predecir caídas de retención. | Necesita transcripción con tiempos reales (`--timestamps` o ASR propio) y datos de retención. El repo no hace nada de esto. |
| Señales lingüísticas que sí se pueden calcular (largo de frases, densidad de "tú/nosotros", preguntas por minuto) `SKILL.md:109-114` | Hipótesis: calcularlas **de forma determinista con código propio** y no con juicio del LLM, y correlacionarlas con la retención. | Haría falta escribir ese código; el repo no lo tiene. |
| `extract_video_id` `fetch_transcript.py:34-62` | Regex reutilizable (licencia MIT). | Es trivial y no compensa la dependencia. |

**Qué no sirve:**
- El "Viral Scorecard" /70 y sus umbrales: son de tipo L/R y no están validados.
- La persona "algorithm engineer".
- El enfoque de "clonar fórmulas" y "engagement bait", que se opone al objetivo de rigor educativo.
- Cualquier conclusión sobre montaje, dirección audiovisual, ritmo visual o calidad de producción, porque la skill **no ve el video**.
- No incluye nada sobre aprendizaje o comprensión.

## 8. Veredicto en 3 líneas

1. La "deconstrucción forense" consiste en un prompt de Claude que lee **solo la transcripción**: no descarga video ni audio, no extrae fotogramas y por defecto ni siquiera usa marcas de tiempo.
2. Las 31 señales inventariadas son **juicio del LLM (22) o reglas fijas sin fuente (9)**, sin ningún comportamiento humano medido ni validación. Además, el script que obtiene la transcripción está roto con la versión actual de `youtube-transcript-api`.
3. Para nosotros, como mucho, aporta una lista de categorías de anotación narrativa que habría que validar contra datos reales de retención. No es una herramienta de medición.
