# Revisión: Heuresis/YouTube-Agency

Revisado el 2026-10-13. Clon superficial (`--depth 1`, commit `2a0291b`) en el scratchpad. Solo se leyó; no se ejecutó ni instaló nada.
Etiquetas: **[H]** = HECHO VERIFICADO (archivo:línea) · **[I]** = INFERENCIA FUNDAMENTADA · **[D]** = DESCONOCIDO. Las rutas son relativas a la raíz del repo.

## 1. Ficha

| Campo | Valor |
|---|---|
| URL | https://github.com/Heuresis/YouTube-Agency |
| Autor | Syed Hussain / Heuresis (`README.md:229`); único contribuidor en GitHub: `Syedhusn` [H] |
| Licencia | **Heuresis Source License 1.0** (propietaria, *source-available*; no es de código abierto) [H] `LICENSE:1-2`. Uso gratis solo personal, educativo, de investigación o de una sola persona (`LICENSE:36-52`). Si lo usa una organización de 2 o más personas, hace falta licencia comercial (`LICENSE:54-60`). Prohíbe redistribuir o renombrar (`LICENSE:94-98`) y avisa de retiradas DMCA y denuncias que acaban en *strikes* (`LICENSE:104-122`). Era MIT hasta el 2026-06-12 (`CHANGELOG.md:11`). |
| Último commit | 2026-06-24, "docs: simplify README…" (13 commits en total; el primero, 2026-05-03) [H] |
| Tamaño | 2.793 KB según la API de GitHub; unos 5,9 MB en disco. 699 archivos: **685 .md**, 4 .sh, 1 .mjs, 3 .png, 3 yaml [H] |
| Lenguaje | GitHub dice Shell, pero en la práctica son prompts en Markdown. El código real son unas 700 líneas: `boot.sh`, `scripts/install.sh`, `scripts/convert.sh`, `scripts/render-package.mjs` [H] |
| Estrellas / forks | 15 / 7 [H] |

## 2. Qué es y cómo se usa

Es un "sistema operativo de canal" hecho solo de prompts. El LLM del usuario lee `SYSTEM.md` + `INVARIANTS.md` + `company.yaml` y hace de "agencia". El repo no incluye ningún programa que mida, descargue o calcule nada [H]. El público al que apunta son coaches o vendedores de infoproductos que usan YouTube como embudo hacia una oferta *high-ticket* (`INVARIANTS.md:53-60`, `SYSTEM.md:23`) [H].

| Componente | Cantidad | Dónde |
|---|---|---|
| Agentes (personas) | 22: 1 CEO, 2 orquestadores, 8 jefes de departamento y 11 especialistas | `agents/`, `agents/_INDEX.md:3` |
| Skills (SKILL.md + adapter + example + interview-prompt) | 35 | `skills/*/SKILL.md` |
| Comandos de Claude Code | 35. Cada uno solo dice "lee SKILL.md y ejecútalo" | `.claude/commands/*.md` |
| Frameworks | 54 archivos (53 frameworks y un índice); 6 son STUB | `reference/frameworks/` |
| Swipe-file | 262 "specimens" anonimizados (ganchos, intros, títulos, miniaturas…) | `reference/swipe-file/_INDEX.md:25` |
| Benchmarks por nicho | 8 | `reference/benchmarks/` |
| Integraciones | 11 "contratos" en Markdown (YouTube Studio, VidIQ, TubeBuddy, Notion, Stripe…). Ninguno está implementado | `reference/integrations/` |
| Disparadores (cron, webhook, evento) | Manifiesto para un *runtime* externo ("Paperclip"), que no viene incluido | `paperclip.manifest.yaml` |
| MCP / servidores | Ninguno [H] | — |

Árbol relevante: `SYSTEM.md` (arranque) · `INVARIANTS.md` (17 reglas) · `ENCODING.md`/`company.yaml` (perfil del canal en 11 compartimentos) · `spec/retention-floor.md` (predicción de AVD) · `reference/canonical/spec/QUALITY.md` (puntuación 40/35/25) · `workspace/published/_ANALYTICS.md` (tabla de resultados que se rellena a mano).

Las skills que tocan nuestro tema son `write-hook`, `architect-loops`, `retention-engineer`, `audit-retention`, `write-script`/`authority`/`reach`/`shorts`, `editor-brief`, `thumbnail-brief`, `title-options`, `title-thumbnail-pair`, `idea-farm`, `research-brief`, `library-compound`, `kpi-dashboard` y `leak-audit`. Las demás (VSL, embudo de aplicaciones, guion de ventas, patrocinadores, lead magnet) son de monetización.

## 3. Dependencias y servicios externos

| Elemento | Estado |
|---|---|
| Paquetes (requirements, package.json, pyproject) | No hay [H] |
| LLM | Cualquiera ("runtime-agnostic"). Las skills piden nivel `opus` (14), `sonnet` (18) o `haiku` (3) en el frontmatter [H] |
| YouTube Data API v3 + Reporting API + **YouTube Analytics API** | Solo **documentadas** como contrato, con scopes `yt-analytics.readonly` y `yt-analytics-monetary.readonly` y variables `YOUTUBE_CLIENT_ID/SECRET/REFRESH_TOKEN` (`reference/integrations/youtube-studio.md:5,29-31,51-56`) [H]. **No hay código que las llame** (grep de `googleapis`, `fetch` o `curl` sin resultados; `boot.sh` solo imprime un banner, `boot.sh:20-38`) [H]. El `.env.template` que se promete en `reference/canonical/spec/INTEGRATIONS.md:108` no existe [H], ni tampoco `adapters/youtube-reporting.md`, `1of10.md` o `transcription.md` (`INTEGRATIONS.md:12,15,36`) [H] |
| VidIQ, TubeBuddy, 1of10, Beehiiv, ConvertKit, Calendly, GoHighLevel, Stripe, Notion | Contratos en Markdown con API keys en `.env`. Son servicios de pago y opcionales; costo no indicado [D] |
| `render-package.mjs` | Genera HTML que carga Tailwind Play CDN, React 18 UMD y Babel *standalone* **sin versión fija** (`scripts/render-package.mjs:85,95-97`) [H] |
| `install.sh` | Copia los .md de agentes a `~/.claude/agents/heuresis-*`, `~/.gemini/…`, `~/.config/kimi/…` y otros, y ejecuta `openclaw gateway restart` si existe (`scripts/install.sh:145-148,273-275`) [H] |

Cómo entran los datos de YouTube en la práctica: a mano. El usuario pega una exportación de YouTube Studio en `workspace/published/_ANALYTICS.md` o `_TEMPLATE.md` ("Logged … from YouTube Studio export", `workspace/published/_TEMPLATE.md:56`; "Pipe in actuals — … YouTube Studio exports", `prompts/analytics-prompts.md:21`) [H].

## 4. Inventario de métricas y señales

Tipos: H = comportamiento humano medido · P = dato público agregado · L = puntuación de LLM · R = regla fija del autor.

| # | Señal | De dónde sale | Tipo |
|---|---|---|---|
| 1 | Curva de retención (cada segundo o cada 30 s) del video propio | Entrada manual o "export". `skills/audit-retention/SKILL.md:53`, `prompts/interview-prompt.md:3`, `adapters/any.md:13` | H |
| 2 | AVD y % visto (APV) | `workspace/published/_ANALYTICS.md:24`, `_TEMPLATE.md:21` | H |
| 3 | Impresiones y CTR | `_ANALYTICS.md:24`, `_TEMPLATE.md:19` | H |
| 4 | Vistas, suscriptores ganados, % de likes | `_ANALYTICS.md:24` | H |
| 5 | Fuentes de tráfico (browse, suggested, search) | `_ANALYTICS.md:40`; `youtube-studio.md:56` | H |
| 6 | % de espectadores nuevos frente a recurrentes | `_ANALYTICS.md:16,46` | H |
| 7 | Comentarios reales (temas y citas) | `audit-retention/SKILL.md:55`; `idea-farm/SKILL.md:28` | H |
| 8 | "Replay hotspots" (*most replayed*) de los 3 mejores videos de la competencia, mirados a mano en la interfaz | `reference/frameworks/engagement-heat-map-method.md:18-25`. **Ninguna skill ni agente lo usa** (grep en `skills/`, `agents/` y `workspace/`: 0 resultados) | H |
| 9 | Resultados de A/B de título o miniatura | `_ANALYTICS.md:54-60` | H |
| 10 | Temas de llamadas de venta y respuestas a emails | `idea-farm/SKILL.md:28` | H (clientes, no espectadores) |
| 11 | Funnel: aplicaciones, llamadas, cierres | `skills/kpi-dashboard/SKILL.md:56` | H (negocio) |
| 12 | Blind Output Test: 3 evaluadores humanos intentan distinguir el texto del sistema del del creador | `reference/canonical/spec/BLIND-OUTPUT-TEST.md:3` | H\* (juicio humano sobre la voz, no comportamiento de la audiencia) |
| 13 | Estadísticas públicas de videos y búsqueda de competencia (`videos.list`, `search.list`) | `youtube-studio.md:38,41`. Solo contrato, no implementado | P |
| 14 | "Top 3 videos de los últimos 12 meses" para un tema | `engagement-heat-map-method.md:24` | P |
| 15 | Volumen de búsqueda y *outliers* de VidIQ, TubeBuddy y 1of10 | `INTEGRATIONS.md:13-15`. Opcional, no implementado | P |
| 16 | **AVD predicho**: "compuesto ponderado" de 10 señales (densidad de gancho 12 %, loops 10 %, cadencia 8 %, "tres cerebros" 8 %…), calculado por el LLM, sin fórmula ejecutable | `spec/retention-floor.md:17-41`; `skills/retention-engineer/SKILL.md:34,67-68` | L |
| 17 | Retención predicha de los primeros 30 s | `skills/write-hook/SKILL.md:92` | L |
| 18 | CTR predicho por título o por par título+miniatura (el framework `ctr-prediction-heuristic` no existe) | `skills/title-options/SKILL.md:56`; `skills/title-thumbnail-pair/SKILL.md:58,92` | L |
| 19 | Puntuación de ideas: 6 criterios de 0 a 10, total sobre 60 | `skills/idea-farm/SKILL.md:64` | L |
| 20 | Triple-Layer Verification 40/35/25 (la capa semántica "require LLM evaluation") | `reference/canonical/spec/QUALITY.md:5,25-37,55-62` | L |
| 21 | SNR ≥ 0,7, especificidad ≥ 3 por cada 100 palabras, "previsibilidad", carga cognitiva | `QUALITY.md:43-47` | L |
| 22 | `signal-check` de 0 a 10 (≥ 7 se publica) | `workspace/prompts/signal-check.md:4,10` | L |
| 23 | Voice gate y sustituto del blind test, de 0 a 10 (≥ 7) | `spec/voice-gates.md:74-76,84-86` | L |
| 24 | Causas atribuidas a cada caída de retención, con "Confidence HIGH/MEDIUM" | `audit-retention/SKILL.md:60-61,95` | L (interpretación sobre el dato H n.º 1) |
| 25 | % de "completitud de compartimentos" que decide si una skill se ejecuta | `INVARIANTS.md:23-31`; `prompts/interview-mode.md:20` | L |
| 26 | Puntuación de nicho de 0 a 10 en 3 vectores | `skills/build-niche/SKILL.md:55` | L |
| 27 | "Expression intensity" de la miniatura, de 1 a 10 | `skills/thumbnail-brief/SKILL.md:102` | L |
| 28 | Tasa de conversión predicha | `skills/lead-magnet-bridge/SKILL.md:97` | L |
| 29 | ≥ 3 "mecanismos de retención" en los primeros 30 s (Shorts: 2 en 3 s) | `INVARIANTS.md:74-77` | R |
| 30 | "Secuencia de tres cerebros": reptiliano 0–3 s, límbico 3–15 s, neocórtex desde 15 s | `reference/frameworks/three-brain-decision-sequence.md:22-34`; `INVARIANTS.md:75` | R |
| 31 | Interrupción de patrón cada 45–60 s; penalización si pasan más de 90 s | `retention-engineer/SKILL.md:39`; `retention-floor.md:25` | R |
| 32 | Re-gancho en cada sección: "without a re-hook loses 5-15% of viewers" | `retention-engineer/SKILL.md:41` | R |
| 33 | Loops: como máximo 3 mayores, cerrarlos al 70–80 %, abrir el primero antes de 0:08 | `the-loop-system.md:41-43`; `agents/hook-writer.md:40` | R |
| 34 | "bottom-quartile hooks lose 40-60% of viewers" | `skills/write-hook/SKILL.md:26` | R |
| 35 | Suelos absolutos de AVD: 35 % en formato largo, 60 % en Shorts, 40 % en VSL ("below this = the algorithm de-promotes") | `spec/retention-floor.md:56-59` | R |
| 36 | AVD objetivo en modo *reach*: 75–85 %, y se rechaza si el predicho baja de 75 % | `skills/write-reach-script/SKILL.md:54,151`; `adapters/any.md:21` | R |
| 37 | AVD de Shorts ≥ 75 % | `skills/write-shorts-script/SKILL.md:117`; `company.yaml:313` | R |
| 38 | CTR objetivo ≥ 6 %, suelo de 4 % | `company.yaml:323-324`; `_ANALYTICS.md:22` | R |
| 39 | Bandas de CTR, APV y RPM por nicho, presentadas como "observed" y sin fuente | `reference/benchmarks/_INDEX.md:7-16`; `tech-explainer.md:3,28-43` | R |
| 40 | Click-and-stay < 60 % = problema de gancho; 0:00–0:08 es la "ventana de confirmación" | `reference/platforms/youtube-long-form.md:72,76` | R |
| 41 | Reparto de títulos 40/30/20/10 y de pilares 50/25/15/10 | `four-pillar-title-formula.md:2`; `skills/content-mix-strategy/SKILL.md:35` | R |
| 42 | Miniatura: 2–5 palabras, jerarquía cara → texto → objeto, "more text = lower CTR usually" | `thumbnail-brief/SKILL.md:35,40` | R |
| 43 | Relato con BUT/THEREFORE; "and then" prohibido | `but-therefore-narrative-engine.md:22-26` | R |
| 44 | Montaje: 4–7 cortes por minuto en *reach*, -14 LUFS | `reference/templates/editor-brief.md:121,140` | R |
| 45 | Niveles "top-1 %" y "top-5 %" en 180 de los 262 specimens: "source-claimed… not fact-checked" | `reference/swipe-file/_INDEX.md:83`; `performance_band` en el frontmatter | R |
| 46 | Pesos de las fuentes de ideas: llamadas de venta 10×, comentarios 5× | `idea-farm/SKILL.md:28` | R |

**Resumen por tipo: H = 12 (incluye 1 juicio humano no conductual, 2 de negocio y 1 nunca conectado a ninguna skill) · P = 3 (ninguna implementada) · L = 13 · R = 18. Total: 46.**
Las señales H existen solo como **campos que rellena el usuario**. El repo no obtiene ni procesa ninguna [H].

## 5. Metodología y evidencia

- **Origen de las reglas de retención y ganchos.** Los 53 frameworks tienen la sección `## Origin archetype` con una descripción anónima, por ejemplo "Senior YouTube script consultant who reverse-engineered the retention curves of educational creators with 7-figure businesses" (`the-loop-system.md:15`) o "Long-form-VSL specialist working on 8-figure educational funnels" (`three-brain-decision-sequence.md:15`) [H]. La anonimización es deliberada: "All operator/brand references in source corpus translated to anonymized archetype descriptors" (`CHANGELOG.md:86`), con un *grep* de una lista de vigilancia de más de 30 nombres (`CHANGELOG.md:84`) [H]. **No se puede rastrear ninguna regla hasta su autor original** [H].
- **Citas.** No hay ni una referencia académica, DOI, estudio con *n* ni dataset en todo el repo (grep de `et al`, `doi`, `journal`, `study`: solo aparecen *case studies* y plantillas) [H]. La ciencia aparece sin nombre: "Zeigarnik effect" (`the-loop-system.md:54`), Cialdini, Kahneman y Schwartz aludidos como "tradiciones" [H]. La secuencia "reptiliano, límbico, neocórtex" es el modelo del cerebro triuno, desacreditado en neurociencia, y aquí lleva cronometrajes inventados (0–3 s, 3–15 s) y una afirmación sin fuente: "decisions resolve in roughly 200ms… down a phylogenetically older-to-newer brain stack" (`three-brain-decision-sequence.md:34`) [I]. El efecto Zeigarnik tiene una replicación débil [I].
- **Corpus de partida.** Hay 82 specimens "corpus-derived" y 180 "world-class-research" [H]. Según el CHANGELOG, esos 180 se aplazaron por un "API rate-limit during v1 build" (`CHANGELOG.md:90`), lo que sugiere que se generaron con un LLM de investigación y no a partir de videos medidos [I]. El propio índice lo reconoce: "Performance bands are source-claimed. No fact-check on the original videos is possible after anonymization" (`swipe-file/_INDEX.md:83`) [H]. El corpus de guiones "proven high-performers" no da métricas ni fuentes (`reference/templates/example-scripts.md:1-3`) [H]. El framework "7 Hook Elements + 11 Strengtheners" admite: "the source corpus… does not enumerate them" (`seven-hook-elements-eleven-strengtheners.md:14,20`) [H].
- **Benchmarks.** Se presentan como "typical structural performance bands observed" (`benchmarks/tech-explainer.md:3`), pero no dicen ni muestra ni fuente. Los benchmarks figuraban como "deferred" en la v1 (`CHANGELOG.md:91`) [H].
- **Validación contra resultados reales.** **No existe.** `retention-floor.md:111` *describe* una recalibración mensual con MAE > 8 pp, y `content-orchestrator.md:59` y `hook-writer.md:67` fijan metas de "±5 %" para el "Cycle 3+". Pero no hay datos, ni código, ni registros de evidencia: `evidence/blind-output-test/` no existe, y `reference/examples/` "ships empty" (`reference/examples/_INDEX.md:9`) [H]. El propio spec admite "not a YouTube-API integration" (`retention-floor.md:121`) [H].
- **Incoherencias internas** (indican que las cifras se escribieron sin datos detrás) [H]:
  - Suelo del 65 % por encima de un objetivo del 50 %, y "56-62% PASS above 65% floor" (`retention-engineer/SKILL.md:114,121`).
  - AVD en *reach*: 75–85 % (`write-reach-script/SKILL.md:54`) contra 55 % (`youtube-long-form.md:41`), y contra "authority beats reach by 5–10 pp" (`benchmarks/_INDEX.md:63`).
  - Shorts: 60 % (`retention-floor.md:58`) contra 75 % (`write-shorts-script/SKILL.md:117`).
  - Loops: cerrar "before 50%-mark" (`retention-floor.md:23`) contra "at 70–80%" (`the-loop-system.md:43`).
  - "Cuts every 45-60s" (`retention-engineer/SKILL.md:39`) contra 4–7 cortes por minuto (`templates/editor-brief.md:121`).
  - 101 de los 118 `[framework: …]` que citan las skills no tienen archivo con ese nombre (algunos existen con otro nombre, p. ej. `four-pillar-title-formula`).

## 6. Calidad y riesgos

| Riesgo | Detalle |
|---|---|
| Ejecución de código | Bajo. Los scripts solo copian .md y generan HTML. `install.sh` escribe en directorios globales del usuario (`~/.claude/agents`, `~/.gemini`, `~/.config/kimi`) y puede reiniciar `openclaw` (`install.sh:145-148,273-275`) [H]. `render-package.mjs` mete un .jsx arbitrario en el HTML y carga CDN sin versión fija (`render-package.mjs:62,95-97`) [H]. |
| Instrucciones al agente | Si se carga como contexto, `prompts/boot.md:41,100` y `QUALITY.md:16` ordenan **eliminar toda atribución de IA** ("Generated with Claude", "Co-Authored-By") de los commits y entregables [H]. Choca con nuestras normas de atribución y con la transparencia ante la audiencia. Es otra razón para no cargarlo como sistema. |
| Credenciales | Pide un refresh token OAuth de YouTube con scope monetario en `.env` (`youtube-studio.md:5,25`). Como no hay código, no se maneja nada de verdad [H]. |
| ToS | No descarga videos ni hace scraping [H]. El método del *heat map* es inspección manual de la interfaz [H]. Los "webhooks" `youtube.comment.created` y `subscriber.gained` y la analítica "real-time" de la API de Analytics no existen en las APIs públicas de YouTube [I]. |
| Licencia | Propietaria con amenaza activa de DMCA y *strikes*. Ni el código ni los textos se pueden reutilizar fuera del "uso personal o de investigación"; incluir partes en un producto o pipeline de equipo requiere licencia comercial (`LICENSE:54-71`) [H]. |
| Mantenimiento | 13 commits en unas 7 semanas, un solo autor, sin tests ni CI (solo plantillas de issues) [H]. 6 frameworks son STUB [H]. |
| Calidad del contenido | Es un volumen grande de prosa de marketing de respuesta directa ("8-figure", VSL, *high-ticket*), y el tono y los cruces de referencias sugieren generación masiva con LLM [I]. Hay numerosas contradicciones numéricas (§5) [H]. |

## 7. Relevancia para nuestra investigación (hipótesis)

**Aprovechable (como idea, sin copiar texto por la licencia):**
1. **Hipótesis H1, ciclo de retroalimentación.** Separar un registro de resultados (`_ANALYTICS.md`) con lecturas fijas: CTR frente a % visto (promesa contra entrega), retención a 0:30 frente a 3:00 (gancho contra planteamiento), nuevos frente a recurrentes (`_ANALYTICS.md:36-50`). Es un buen esqueleto para nuestro diario de experimentos si lo alimentamos con **YouTube Analytics real** (retención relativa y *audienceWatchRatio*), no con predicciones.
2. **H2, auditoría de curva con causa y arreglo.** El formato tiempo → caída → causa candidata → componente a corregir (`audit-retention/SKILL.md:86-108`) sirve como plantilla de *post-mortem* si la atribución de causas se trata como **hipótesis a probar con A/B**, no como diagnóstico.
3. **H3, separar planificación de narración.** La doctrina de `planning-vs-spoken-language.md` (anotaciones estructurales en el guion técnico y nunca en la locución) encaja con un pipeline de animación: guion técnico con loops, re-ganchos y beats, frente a un texto de narración natural.
4. **H4, *most replayed* como señal de curiosidad real.** La idea de `engagement-heat-map-method.md` (minar los picos de *most replayed* de los mejores videos de un tema y lo que dicen los comentarios en esos momentos) es la única fuente de **comportamiento humano ajeno** en el repo. Habría que automatizarla nosotros con datos públicos y comprobarla, porque un pico puede deberse a confusión o a que la gente salta a esa parte, no solo a interés.
5. Lista de vocabulario prohibido y anti-*engagement bait* (`INVARIANTS.md:46-49,104-107`), útil como filtro de estilo.

**No sirve o hay que descartar:**
- Cualquier "AVD/CTR predicho", puntuación 0–10 o Triple-Layer: son juicios del LLM sin validar (L). No hay que usarlos como métrica.
- Los umbrales de retención (45–60 s, ≥ 3 mecanismos/30 s, 0–3–15 s "tres cerebros", 75–85 % de AVD) y los benchmarks por nicho: reglas sin fuente y contradictorias entre sí (R). Como mucho, son hipótesis a contrastar con datos.
- Los niveles "top-1 %" del swipe-file: el propio repo dice que no están verificados.
- No hay nada sobre aprendizaje (retención de conocimiento, carga cognitiva medida, rigor), animación ni dirección de arte más allá de reglas genéricas de miniaturas y montaje. El enfoque es convertir espectadores en compradores de una oferta de alto precio.

## 8. Veredicto

1. Es una biblioteca de 685 prompts en Markdown (22 agentes, 35 skills) para canales de embudo *high-ticket*. No tiene código que mida nada, y la integración con YouTube Analytics solo existe en papel; los datos reales se pegan a mano.
2. Sus reglas de retención y ganchos vienen de un corpus anonimizado de "consultores" y copywriting de respuesta directa: sin citas, sin validación, con cifras que se contradicen y con neurociencia popular (cerebro triuno). Todas sus "predicciones" son puntuaciones de LLM.
3. Para nosotros vale como **plantilla conceptual**: el registro de resultados con lecturas diagnósticas, la auditoría de curva → arreglo, la separación entre planificación y narración y la idea de *most replayed*. Hay que alimentarla con datos reales y probarla con A/B. La licencia propietaria impide reutilizar su texto.
