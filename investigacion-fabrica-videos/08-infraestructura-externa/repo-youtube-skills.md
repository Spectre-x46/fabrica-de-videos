# Revisión: tubealfred/youtube-skills

Revisado el 2026-10-13. Solo lectura: clon `--depth 1` en el scratchpad (`repos-externos/youtube-skills/`). No se ejecutó, instaló ni importó nada del repo; dos scripts propios leyeron el JSON del contrato con `python3 -I` desde fuera del repo. Rutas relativas a la raíz del repo. Leyenda: **HV** = HECHO VERIFICADO · **IF** = INFERENCIA FUNDAMENTADA · **D** = DESCONOCIDO.

## 1. Ficha

| Campo | Valor |
|---|---|
| URL | https://github.com/tubealfred/youtube-skills |
| Autor | Organización `tubealfred` (creada 2026-05-12, 9 repos). 1 contribuidor: `raakesh` (14 commits) (HV, API de GitHub) |
| Licencia | MIT, "Copyright (c) 2026 TubeAlfred" (HV, `LICENSE:1-3`) |
| Último commit | `d4a960b`, 2026-10-13, "Price API comments at 1 credit per 20 with a 5-credit minimum (#4)". Repo creado el 2026-08-02 |
| Tamaño | 496 KB en disco, 66 archivos. 15 skills en Markdown, 3 scripts Python (1.090 líneas), 3 tests |
| Lenguaje | Markdown (las skills) y Python solo de la biblioteca estándar (validación) |
| Estrellas / forks | 1 / 0 |
| Versión | `VERSION` = 2.0.2. `plugin.json:5` dice 2.0.0 (no coinciden) |

## 2. Qué es y cómo se usa

**HV:** son **15 skills de agente** (SKILL.md) que funcionan como **cliente de un servicio de pago, TubeAlfred**. Dicen qué endpoint llamar y qué se puede concluir de la respuesta. No hay código de análisis: lo hace el LLM del usuario (Claude, Codex, etc.) siguiendo las instrucciones.

```
.mcp.json                      → registra el MCP remoto https://mcp.tubealfred.com/ (.mcp.json:5)
.claude-plugin/plugin.json     → manifiesto de plugin de Claude Code
contracts/…operations.v1.json  → manifiesto de 35 operaciones de la API (34 públicas por MCP)
references/tubealfred-tools.json, skills/youtube-full/references/tool-catalog.md → contrato generado (pinned 2026-08-18)
skills/<15>/SKILL.md + agents/openai.yaml
scripts/validate_skills.py     → valida la estructura de los SKILL.md
scripts/check_output.py        → "juez" con regex: comprueba que un informe etiqueta y cita
scripts/sync_contract.py       → descarga el manifiesto de tubealfred.com y regenera el contrato
tests/fixtures/                → respuestas JSON inventadas (video "Example Channel") y salidas buenas/malas
```

| Skill | Qué produce | Endpoints |
|---|---|---|
| youtube-transcript | Resumen con marcas de tiempo | transcript/fast |
| youtube-video | Ficha de metadatos | video, enhanced |
| youtube-channels / -playlist / -community / -hashtag | Inventarios acotados | channel/*, playlist/*, search/hashtag |
| **youtube-comments** | Exportación CSV/JSON de comentarios con sus hilos | comments, replies |
| **youtube-sentiment** | Polaridad, intención y temas de una muestra de comentarios | comments + video |
| **youtube-comment-leads** | Señales de "oportunidad comercial" en los comentarios | comments + video |
| youtube-shorts | Inventario de Shorts y "gancho hablado" (transcripción) | channel/shorts, transcript, trending/shorts |
| youtube-seo-audit / -channel-audit / -competitor / -keyword-ideas | Auditorías y comparativas | search, suggestions, related, trending, opcionalmente comments |
| youtube-full | Orquestación de 3 o más familias de datos | todas |

Se instalan con `npx skills add …` (`README.md:20`) o copiando la carpeta (`README.md:41`). **No se ejecutó.**

## 3. Dependencias y servicios externos

| Elemento | Detalle | Etiqueta |
|---|---|---|
| Paquetes | Ninguno: no hay requirements, package.json ni pyproject. Los scripts usan solo la biblioteca estándar (`scripts/*.py`, imports) | HV |
| **Servicio externo** | **TubeAlfred**: MCP en `https://mcp.tubealfred.com/` (OAuth o API key) y REST en `https://api.tubealfred.com` con la clave `TUBEALFRED_API_KEY` (alcance `youtube.read`) (`README.md:107-117`, `.mcp.json:5`, `youtube-comments/SKILL.md:16`) | HV |
| ¿Es la API oficial? | **No.** "No YouTube API key required" (descripción del repo; `README.md:204`). La web: "it is not the official YouTube Data API" (tubealfred.com/pricing.md) y "managed upstream access, parsing, and normalization layer" (tubealfred.com/data-sources) | HV (README y web) |
| Cómo obtiene los datos | Probablemente **extrae datos de las páginas públicas de YouTube / InnerTube**, no de la Data API. Indicios: tokens de continuación de hasta 50.000 caracteres (contrato, regla `max:50000`); orden `top/newest` como en la interfaz web (la Data API usa `relevance/time`); `published_time_text` relativo ("2 months ago"); transcripciones de videos ajenos, que la Data API no ofrece; y la web pasa al cliente la responsabilidad de cumplir los ToS de YouTube | IF |
| YouTube Analytics API | **No se usa.** Ningún resultado al buscar `analytics`, `retention`, `heatmap`, `most replayed`, `watch time`, `CTR` o `impression` | HV (grep) |
| LLM | El repo no llama a ningún LLM. Todo el análisis (sentimiento, temas, veredictos) lo hace el agente que carga la skill. La web no menciona análisis con IA en el servidor | HV (repo) / IF (servidor) |
| Costo | Registro: 50 créditos gratis por 14 días. **Creator Plus: 15 USD/mes por 5.000 créditos. Creator Pro: 29 USD/mes por 12.000 créditos** (`README.md:127-131`). Casi todo cuesta 1 crédito por llamada. **Comentarios y respuestas: 1 crédito por cada 20 comentarios, mínimo de 100 comentarios, o sea ≥5 créditos por llamada** (`README.md:141`, `tool-catalog.md:22-30`). El precio cambió hoy: antes era 1 crédito por cada 5 comentarios, ≥20 por llamada (diff del commit d4a960b) | HV |
| Escala de comentarios | Gratis: ~1.000 comentarios (10 páginas). Plus: hasta ~100.000 comentarios al mes (`README.md:141`) | HV (cálculo con sus cifras) |

**Datos que salen de nuestro lado (IF, a partir de las rutas del contrato):** IDs de video, canal y playlist, URLs, términos de búsqueda, hashtags, IDs de comentario, la API key o el token OAuth, y la IP y la hora de cada llamada. Según la web: "lightweight billing and operational metadata is retained"; las respuestas a POST con clave se guardan hasta 24 h; los comentarios y transcripciones en bruto no se guardan a largo plazo "by default". Aparte, el texto de los comentarios entra en el contexto del LLM del usuario, es decir, también llega a su proveedor (Anthropic, OpenAI, etc.). Política de privacidad: **D** (no aparece enlazada en llms.txt; no la leí).

### Skills de comentarios en detalle

| Aspecto | youtube-comments | youtube-sentiment | youtube-comment-leads |
|---|---|---|---|
| Cómo los obtiene | `GET /v1/youtube/video/{id}/comments?count≤100&sort=top\|newest`, paginación con POST y token, respuestas por hilo (`youtube-comments/SKILL.md:46-49`) | Igual (`:36-39`) | Igual (`:41-44`) |
| Valores por defecto | 1 página, `count=100`, `sort=top`. Respuestas nunca automáticas (`:24,32`) | 1 página de nivel superior (`:43`) | 1 página, sin respuestas (`:48`) |
| Control de gasto | Antes de **cada** llamada informa el costo `max(5, ceil(count/20))` y pide confirmación explícita (`:26-30`) | Igual (`:43`) | Igual (`:48`) |
| Campos (HV, fixture) | `comment_id, parent_comment_id, reply_level, is_reply, content, published_time, published_time_text, author_name, author_channel_id, author_channel_url, author_is_verified, author_is_creator, like_count, reply_count` (`youtube-comments/SKILL.md:67-74`; `tests/fixtures/responses/comments_list.json:8-23`) | | |
| Análisis | Ninguno: solo exporta. "Do not turn this retrieval skill into sentiment…" (`:12`) | **El LLM etiqueta cada comentario**: polaridad (positive/negative/mixed/neutral/unclear) e intención (praise, **question**, request, objection, **confusion**, comparison, purchase-signal, spam) (`:25-26`). Agrupa temas (`:27`) y calcula porcentajes con un denominador explícito (`:28`) | El LLM asigna componentes ordinales (intent, pain, specificity, thread_support, fit) (`:54-58`). Una regla fija los convierte en "strong / worth checking / weak" (`:62-64`). Prohíbe sumarlos en un puntaje (`:60`) |
| Salvaguardas | No inferir datos privados (`:59`) | Una página `top` es una "convenience sample", no representativa (`:48`). Los comentarios borrados u ocultos no aparecen (`:51`) | Excluye a menores, prohíbe outreach masivo (`:73`) |

Lo que **no** hacen: no detectan las **marcas de tiempo citadas en los comentarios** (p. ej. "4:32 no entendí"), no relacionan comentarios con momentos del video, no calculan tasas de preguntas por cada mil vistas, no comparan videos entre sí y no validan las etiquetas del LLM contra anotación humana (HV: no aparece en ninguna skill).

## 4. Inventario de métricas y señales

Criterio usado: **H** = expresión o conducta de una persona concreta y observable una por una (un comentario, sus likes, sus respuestas). **P** = contador público acumulado, o una muestra que devuelve el algoritmo, usado como proxy. Las vistas y los likes de un video son conducta humana, pero aquí solo existen como total acumulado sin dimensión temporal, por eso van en P.

| # | Señal | De dónde sale | Tipo |
|---|---|---|---|
| 1 | Texto de los comentarios | `youtube-comments/SKILL.md:69`; `comments_list.json:13` | **H** |
| 2 | Likes de cada comentario (`like_count`) | `youtube-comments/SKILL.md:73` | **H** |
| 3 | Respuestas (`reply_count` y texto de los hilos) | `youtube-comments/SKILL.md:48-49,73` | **H** |
| 4 | Vistas, likes y número de comentarios del video | `youtube-video/SKILL.md:60`; `video_get.json:12-14` | P |
| 5 | Ratio likes/vistas [Calculated] | `youtube-video/SKILL.md:61` | P |
| 6 | Vistas ÷ días desde la publicación ("lifetime daily average, not velocity") | `youtube-video/SKILL.md:45` | P |
| 7 | Fecha, duración, keywords, categoría, capítulos | `youtube-video/SKILL.md:3,59-62` | P |
| 8 | Suscriptores y vistas totales del canal | `youtube-channels/SKILL.md:72` | P |
| 9 | Cadencia de publicación (intervalo mediano) | `youtube-competitor/SKILL.md:27`; `youtube-channel-audit/SKILL.md:26` | P |
| 10 | Mezcla de formatos (Shorts / largos) | `youtube-competitor/SKILL.md:26` | P |
| 11 | "Performance proxy" entre canales | `youtube-competitor/SKILL.md:76` | P |
| 12 | Sugerencias de autocompletado | `youtube-keyword-ideas/SKILL.md:34,58` | P |
| 13 | Muestra de resultados de búsqueda | `youtube-keyword-ideas/SKILL.md:35`; `youtube-seo-audit/SKILL.md:40` | P |
| 14 | Muestra de videos relacionados | `youtube-seo-audit/SKILL.md:41`; `youtube-competitor/SKILL.md:50` | P |
| 15 | Trending y trending Shorts | `youtube-shorts/SKILL.md:29,42`; `youtube-channel-audit/SKILL.md:46` | P |
| 16 | Ranking por `view_count_int` dentro de un hashtag | `youtube-hashtag/SKILL.md:45,67` | P |
| 17 | Likes y comentarios de posts de Comunidad | `youtube-community/SKILL.md:47` | P |
| 18 | Polaridad de cada comentario | `youtube-sentiment/SKILL.md:25` | L |
| 19 | Etiquetas de intención (question, confusion, request…) | `youtube-sentiment/SKILL.md:26` | L |
| 20 | Temas y "polarity skew" | `youtube-sentiment/SKILL.md:27,74` | L |
| 21 | Componentes de lead (intent, pain, specificity, thread_support, fit) | `youtube-comment-leads/SKILL.md:54-58` | L |
| 22 | Intención de búsqueda, intent_clarity, sample_gap, channel_fit | `youtube-keyword-ideas/SKILL.md:26,42-45` | L |
| 23 | "Hook category" del gancho hablado | `youtube-shorts/SKILL.md:66` (no define taxonomía) | L |
| 24 | Clusters de temas y posicionamiento | `youtube-channel-audit/SKILL.md:25`; `youtube-competitor/SKILL.md:26` | L |
| 25 | Alineación SEO entre metadatos y lo que se dice | `youtube-seo-audit/SKILL.md:25,67-75` | L |
| 26 | "Confidence" y "Expected viewer benefit" en brechas y fixes | `youtube-seo-audit/SKILL.md:88`; `youtube-channel-audit/SKILL.md:82`; `youtube-competitor/SKILL.md:80` | L |
| 27 | Acciones, reply angles y conceptos de título generados | `youtube-sentiment/SKILL.md:77-78`; `youtube-comment-leads/SKILL.md:92-93`; `youtube-keyword-ideas/SKILL.md:77-78` | L |
| 28 | Bandas strong / worth checking / weak para leads | `youtube-comment-leads/SKILL.md:62-66` | R |
| 29 | Bandas para keywords | `youtube-keyword-ideas/SKILL.md:49-53` | R |
| 30 | Prohibido sumar componentes en un puntaje compuesto | `CONTRIBUTING.md:72`; `youtube-comment-leads/SKILL.md:60`; `youtube-keyword-ideas/SKILL.md:47` | R |
| 31 | "Spoken hook" = primer segmento hablado; muestra de 5–10 Shorts | `youtube-shorts/SKILL.md:26` | R |
| 32 | Muestras por defecto: 1 página, 100 comentarios, orden `top` | `youtube-comments/SKILL.md:24,32` | R |
| 33 | Etiquetas Observed/Calculated/Inferred/Unavailable, verificadas con regex | `README.md:93`; `scripts/check_output.py:27-62` | R |
| 34 | La crítica de miniaturas queda [Unavailable] si nadie miró los píxeles | `youtube-video/SKILL.md:44`; `scripts/check_output.py:59-62` | R |
| 35 | Confirmación de gasto antes de cada llamada de comentarios | `youtube-comments/SKILL.md:26-30`; `scripts/check_output.py:55` | R |

**Resumen por tipo**

| Tipo | Conteo | Qué cubre |
|---|---:|---|
| H | 3 | Solo comentarios (texto, likes por comentario, respuestas) |
| P | 14 | Contadores públicos, búsqueda, autocompletado, relacionados, trending, cadencia |
| L | 10 | Todo el análisis cualitativo (sentimiento, intención, temas, ganchos, veredictos), hecho por el LLM del usuario |
| R | 8 | Reglas epistémicas y de gasto. **Ninguna regla creativa** (duración del gancho, ritmo, cortes) |

**Ausentes (HV, por grep):** retención, "most replayed"/heatmap, CTR, impresiones, tiempo de visualización y duración media de visualización. Nada mide qué momento del video retiene o pierde a la audiencia.

## 5. Metodología y evidencia

- **No cita estudios ni datos** para ninguna regla (HV: no hay referencias en README, CONTRIBUTING ni en las skills).
- Las reglas son **epistemológicas, no creativas**: sirven para no sobreinterpretar (un título no es un gancho; una muestra `top` no es representativa; autocompletado no equivale a volumen). Su fundamento es lógico, no empírico, y en eso son correctas.
- Bandas strong/weak y "Hook category": **sin validar** contra resultados (vistas, retención) ni contra anotadores humanos (HV: no existe ese tipo de test).
- `check_output.py` valida **trazabilidad, no verdad**. Lo admiten: "a fabricated paraphrase that quotes nothing and invents no number will pass" (`docs/validation.md:31`).
- Los fixtures son inventados ("Example Channel", `video_get.json:8`). Ningún test usa datos reales (`docs/validation.md:33-39`).

## 6. Calidad y riesgos

| Área | Hallazgo | Etiqueta |
|---|---|---|
| Ejecución de código | Las skills son solo texto. Los scripts usan la biblioteca estándar; `sync_contract.py:26-29` hace `urlopen` a tubealfred.com (solo al sincronizar). Sin `subprocess` ni `eval` | HV |
| Instalación | `npx skills add` ejecuta un instalador de terceros (no evaluado). `.mcp.json` añade al host un **MCP remoto de un servicio comercial** | HV / D (instalador) |
| Credenciales | Buenas instrucciones: la clave va en una variable de entorno y nunca en el chat (`README.md:111`); el validador busca cadenas con forma de credencial (`docs/validation.md:14`) | HV |
| Prompt injection | Indica tratar los comentarios como datos no confiables (`youtube-comments/SKILL.md:56`). Es solo una instrucción al LLM, no una barrera técnica | HV / IF |
| ToS de YouTube | Acceso no oficial a datos públicos; la web pasa la responsabilidad de cumplir los ToS al cliente (data-sources). Riesgo de que el servicio deje de funcionar si YouTube lo bloquea | IF |
| Privacidad | Exporta nombre e ID de canal de cada comentarista (`youtube-comments/SKILL.md:71`); prohíbe inferir datos sensibles (`:59`) | HV |
| Mantenimiento | 2,5 meses de vida, 1 autor, 1 estrella, 14 commits, CI semanal contra el manifiesto (`.github/workflows/validate.yml:8`). Es material de marketing del propio vendedor | HV / IF |
| Inconsistencias | Las tablas de interfaz siguen diciendo costo **"20+"** en 14 filas (p. ej. `youtube-comments/SKILL.md:46-49`), aunque el precio vigente es ≥5. `engagement.replies` (`youtube-comments/SKILL.md:60`) frente a `reply_count` en el fixture. `plugin.json` 2.0.0 frente a VERSION 2.0.2. `pinned_on` 2026-08-18 aunque el contrato se editó hoy | HV |

## 7. Relevancia para nuestra investigación (hipótesis)

| Dimensión | Aporte | Valoración |
|---|---|---|
| Curiosidad humana real | Comentarios reales (H) y la etiqueta de intención `question`/`confusion`/`request` | **Parcial.** H1: la proporción de comentarios con pregunta, confusión o petición de continuación es un proxy de curiosidad despertada o de huecos de explicación. Pero la clasificación es L (sin validar), la muestra `top` está sesgada y no hay vínculo con el momento del video |
| Retención y montaje | Nada | **No sirve.** No ofrece retención ni "most replayed" |
| Storytelling y dirección audiovisual | El "spoken hook" es solo la primera frase de la transcripción; lo visual queda [Unavailable] | **No sirve** para el plano audiovisual |
| Aprendizaje | Nada específico | No sirve |
| Disciplina metodológica | Etiquetas Observed/Calculated/Inferred/Unavailable; "no sumar componentes ordinales en un puntaje"; el juez de trazabilidad con regex | **Útil como idea.** H2: obligar a nuestros informes a etiquetar cada afirmación y a pasar un verificador de números y citas reduce la sobreinterpretación de los LLM. Conviene reimplementarlo (son unas 200 líneas triviales), no ejecutar el suyo |
| Esquema de datos de comentarios | Lista de campos útil como plantilla (`youtube-comments/SKILL.md:67-74`) | Útil como esquema |

**Condiciones para usar los comentarios como señal de curiosidad (H3):** obtenerlos de una fuente propia y barata. La YouTube Data API `commentThreads.list` es gratuita dentro de su cuota (IF por conocimiento externo; no verificado en esta revisión) y yt-dlp también puede descargarlos (ver la memoria del proyecto). Luego hay que (a) extraer las marcas de tiempo citadas en los comentarios para obtener una señal localizada por momento, (b) normalizar por vistas y por antigüedad, (c) validar las etiquetas del LLM contra una muestra anotada a mano. Pagar TubeAlfred solo tendría sentido para transcripciones masivas de terceros sin infraestructura propia, y depende de un acceso no oficial.

## 8. Veredicto

1. Es un **cliente en Markdown de TubeAlfred**, una API comercial y no oficial (15–29 USD/mes; comentarios ≥5 créditos por llamada), que probablemente extrae datos públicos de YouTube. No mide retención ni ningún comportamiento de visionado.
2. Su única señal humana real son los **comentarios** (texto, likes, respuestas). Su análisis de sentimiento, intención y temas lo hace el LLM del usuario, sin validar: 3 H frente a 14 P, 10 L y 8 R, y ninguna regla creativa.
3. Para nosotros vale **como modelo de rigor** (etiquetado de evidencia, no usar puntajes compuestos, verificador de trazabilidad) y como esquema de comentarios; **no aporta nada** sobre storytelling, montaje, retención ni dirección audiovisual.
