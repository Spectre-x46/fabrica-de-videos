# Revisión: khan-ashifur/hooklayer

Revisado el 2026-10-13 siguiendo `plantilla-revision-repo.md`. Clon `--depth 1` en `scratchpad/repos-externos/hooklayer/repo` (commit `823294a`). No se ejecutó, instaló ni importó nada del repositorio.
Fuera del repo, y solo para lectura: descargué páginas públicas de hooklayer.dev (`/docs`, `/tools/score-hook`, `/tools/predict-virality`, `/blog/viral-dna-method`, `/faq`, `/for-teams/researchers`) e hice una llamada `tools/list` sin autenticación a `https://hooklayer.dev/api/mcp`, que el propio README presenta como catálogo público (`README.md:125-128`). No usé credenciales ni llamé a herramientas de pago. Lo que viene de esas fuentes se marca **[web]** o **[tools/list]**. Prueba que el servicio *afirma* algo, no que sea cierto.

Etiquetas: **HV** = hecho verificado · **IF** = inferencia fundamentada · **DESC** = desconocido.

---

## 1. Ficha

| Campo | Valor |
|---|---|
| URL | https://github.com/khan-ashifur/hooklayer |
| Autor | `khan-ashifur` (cuenta creada en 2025-04, 0 seguidores, 12 repos públicos). Producto "Hooklayer", "by the team behind HookMafia" (`CLAUDE.md:43`). Contacto `ashifur@hookmafia.io` (`CONTRIBUTING.md:31`) |
| Licencia | MIT, "Copyright (c) 2026 Hooklayer" (`LICENSE:1-3`). Cubre **solo** los ejemplos y la configuración. El servicio es comercial y de código cerrado (`README.md:228`, `README.md:261`) |
| Último commit | 2026-08-22, "docs: document 12-tool creator monitoring set". En total, 18 commits entre 2026-05-13 y 2026-08-22 |
| Tamaño | 68 KB, 14 archivos |
| Lenguaje | JavaScript (un único script de 83 líneas). El resto es Markdown y ejemplos |
| Estrellas / forks | 0 / 1. Sin issues. Sin descripción ni topics en GitHub |

## 2. Qué es y cómo se usa

**Qué es (HV):** el repo **no contiene el producto**. Es la "vitrina" pública (el `CLAUDE.md:7` la llama "a marketing surface") de **Hooklayer**, un servidor MCP alojado (`https://hooklayer.dev/api/mcp`) que vende "viral-content intelligence" para TikTok, Instagram Reels y YouTube Shorts (`README.md:12`). En el texto, "hook" significa el gancho de apertura de un video corto, no hooks de software.

```
README.md               docs de instalación y lista de herramientas
CHANGELOG.md            describe cambios del servidor (cerrado)
CLAUDE.md               guía interna del repo
server.json, glama.json manifiestos de registros MCP
npm/bin/hooklayer.js    puente stdio → mcp-remote → servidor HTTPS (sin lógica de producto)
npm/package.json        paquete npm "hooklayer", depende de mcp-remote
examples/*.py|.ts|.sh   clientes de ejemplo contra el servidor alojado
```

- No contiene SKILL.md, agentes, prompts, el corpus ni el código de puntuación. "The analysis pipeline is the moat" (`README.md:228`) y "the prompts, the corpus of 100K+ analyzed viral videos is closed source" (`CONTRIBUTING.md:3`) (HV).
- Herramientas MCP: el README lista 12 (`README.md:135-148`). El servidor en vivo expone **17** **[tools/list]**: las 12 del README, más `product_scout` y `analyze_product` (TikTok Shop) y `save_research`/`list_saved_research`/`get_saved_research`/`compare_saved_products`.
- Herramientas relevantes para ganchos:
  - `score_hook`: 1 crédito. Recibe `text`, `platform` (tiktok/reels/shorts) y `niche` opcional. Devuelve una puntuación de 0 a 100, un percentil, el patrón detectado, 3 reescrituras, un desglose y señales **[tools/list]**.
  - `predict_virality`: 2 créditos. Recibe un guion o una URL y devuelve `virality_score`, `viral_dna` y un "retention diagnosis" **[tools/list]**.
  - `analyze_account`: 5 créditos. Puntuaciones de "viral DNA" de un creador más vídeos con transcripción (`README.md:137`).

### Cómo puntúa un gancho (`score_hook`)

| Aspecto | Qué declaran | Fuente |
|---|---|---|
| Motor | `"scoring_model": "Claude Sonnet (PRO tier)"` | [web] /docs, ejemplo de respuesta |
| Rúbrica | "Viral-pattern matcher across 11 archetypes; 5-category breakdown". Arquetipos: Knowledge Gap, Receipt, Mid-Action Drop, Identity Call, Contrarian Strike, Confession, Result First, Status Threat, Pattern Interrupt, Curiosity Escalation, Generic | [web] /docs, /tools/score-hook |
| Anclas de "calibración" | Ejemplos de ganchos fijados por el autor en 10/30/50/70/85/95. El modelo debe nombrar el ancla más cercana en `why`. La temperatura bajó de 0.5 a 0.2 | `CHANGELOG.md:36`; [web] |
| "Determinismo" | Caché por hash SHA-256 de 24 h: la misma entrada devuelve la misma salida. **Esto no lo hace determinista: solo repite la primera respuesta del LLM** (IF) | `CHANGELOG.md:37`; [web] |
| Señales | 6 señales de 0 a 10, cada una con una cita del propio gancho como "evidencia": specificity, emotional_stake, scroll_stop_velocity, credibility_signal, pattern_freshness, share_trigger | `CHANGELOG.md:26`; [web] |
| Percentil | "Rank against a representative feed of 100 hooks for the same platform/niche". No dicen cómo se puntúa ese feed | [web] /tools/score-hook |
| Contrafactual | `would_fail_because`. Ejemplo publicado: "share rate drops roughly 40%". El número lo escribe el LLM y no hay dato que lo respalde | `CHANGELOG.md:27`; [web] |
| Umbral de uso | "Reject anything below 70. Auto-rewrite to 85+" | [web] /tools/score-hook, home |

**Incoherencias del esquema (HV):** el desglose aparece con tres formas distintas según la fuente:
- **[tools/list]:** curiosity, specificity, urgency, emotional_pull, pattern_alignment, cada una de 0 a 100.
- **/tools/score-hook:** hook_strength, structure, retention, CTA, shareability, cada una de 0 a 20.
- **Ejemplo de /docs:** suma 45 y anuncia `score: 42`.

El mismo gancho de ejemplo ("3 things…") aparece con ~50 en una página y con 42 en otra.

`predict_virality` [web] usa dos pasadas de Claude:
- **Optimista:** el "upstream analyzer".
- **Adversarial:** "your job is to BREAK this script".

Encima añade otras anclas (25/45/65/80/95), una taxonomía de 9 "attack vectors" (skip_at_3s, anti_climax…) y un veredicto SHIP/REWORK/NO-GO calculado con una regla fija. Los propios autores admiten "cardinal coupling": el mismo LLM que genera los guiones puntuaba siempre ~87 a los suyos (`CHANGELOG.md:32-34`).

## 3. Dependencias y servicios externos

| Elemento | Detalle | Fuente |
|---|---|---|
| npm | `mcp-remote ^0.1.38`. El script lo vuelve a descargar con `npx -y mcp-remote@0.1.38`, así que la dependencia declarada no se usa (IF) | `npm/package.json:40-42`, `npm/bin/hooklayer.js:62` |
| Ejemplos | Python `mcp`; TS `@modelcontextprotocol/sdk`; curl + jq | `examples/*` |
| Servicio Hooklayer | Se necesita clave `hl_live_*` u OAuth 2.1 | `README.md:61`, `server.json:16-21` |
| Pipeline declarado | "ScrapeCreators + Whisper + Sonnet pipeline" sobre "100K+ analyzed viral videos". `analyze_account` = 1 scrape de TikTok + 5 transcripciones Whisper + 2 llamadas a Sonnet | `README.md:224-225`; [web] /faq |
| Fuente de datos | "ScrapeCreators TikTok API (public profile data)". En YouTube, "Data API + caption extraction" | [web] /docs |
| Costes | Gratis: 100 créditos de por vida (`README.md:199`; la web dice 25). Starter 49 $/mes (5.000 créditos), Pro 149 $, Agency 499 $, PAYG 25 $ por 5.000 | `README.md:197-203` |

## 4. Inventario de métricas y señales

Criterio: **H** = un contador de comportamiento humano que se entrega tal cual. **P** = un contador público transformado en indicador derivado. Ninguna señal procede de analíticas del propietario: no hay retención, watch time, CTR ni "most replayed" (HV: no aparecen en el repo ni en [tools/list]).

| # | Señal | De dónde sale | Tipo |
|---|---|---|---|
| 1 | views, likes, shares, saves y comments por vídeo (`search_videos`, `recent_videos`) | [tools/list] outputSchema; `README.md:138` | **H** (contadores públicos scrapeados) |
| 2 | followers y total_likes del perfil | [tools/list] `analyze_account.profile` | P |
| 3 | `engagement_score` (ranking de búsqueda); fórmula DESC | [tools/list] `search_videos` | P |
| 4 | `consistency_score`: varianza del engagement en el top 5, "not AI-generated" | [web] blog viral-dna-method | P |
| 5 | `audience_fatigue`: rendimiento reciente frente a la media | [web] blog; [tools/list] | P |
| 6 | `avg_views` de las plantillas y filtro `min_views` | [tools/list] `find_viral_template`; [web] /docs | P |
| 7 | Deltas y "outlier videos" en `get_changes` | [tools/list] | P |
| 8 | `headline_insight`: mayor brecha de rendimiento por duración, gancho, formato o cadencia | [tools/list] | P (+L en `so_what`) |
| 9 | `score` 0-100 de `score_hook` | [web] /docs `scoring_model: Claude Sonnet` | **L** |
| 10 | `percentile` frente a un "feed de 100 ganchos" | [web] /tools/score-hook | L (IF: el feed también lo puntúa el LLM; DESC) |
| 11 | `breakdown`: 5 subpuntuaciones | [tools/list]; [web] | L |
| 12 | `signals[]`: 6 señales de 0 a 10 con "evidencia" | `CHANGELOG.md:26` | L |
| 13 | `pattern_match`: uno de los 11 arquetipos | [web] | L (clasificación dentro de una taxonomía R) |
| 14 | `would_fail_because`, con efectos cuantificados inventados ("-40 % share rate") | `CHANGELOG.md:27`; [web] | L |
| 15 | `rewrites` "at higher quality" | `README.md:139` | L |
| 16 | `optimistic_score` de `predict_virality` | `CHANGELOG.md:34` | L |
| 17 | `virality_score` / `adversarial_score` | `CHANGELOG.md:34` | L |
| 18 | `attack_vectors`: presencia y gravedad | [web] /tools/predict-virality | L |
| 19 | "Retention diagnosis": `weak_seconds`, `drop_off_risk`, "payoff at 0:14 too late". Se infiere **del texto**, sin datos de retención | [web] /docs; [tools/list] | L |
| 20 | `viral_dna_score`, `replicability_score`, `originality_score`: "AI-synthesized from transcripts" | [web] blog; `README.md:137` | L |
| 21 | `trend_pulse`: rising/saturated, `growth`, `signal_strength` | `CHANGELOG.md:53-55`; [tools/list] | L |
| 22 | `brief_to_blueprint`: `trend_still_alive`, `why_this_will_land` y veredicto GO/NO_GO (cómo se calcula: DESC) | [tools/list] | L |
| 23 | Anclas de calibración (10/30/50/70/85/95 y 25/45/65/80/95) | `CHANGELOG.md:36`; [web] | **R** |
| 24 | Taxonomía de 11 arquetipos de gancho | [web] | R |
| 25 | Taxonomía de 9 attack vectors | [web] | R |
| 26 | Umbral "<70 rechazar, reescribir hasta 85+" | [web] | R |
| 27 | Regla del veredicto SHIP/REWORK/NO-GO: adversarial_score + número de vectores por gravedad | [web] /tools/predict-virality | R |
| 28 | Regla "si la diferencia es > 15, usar la puntuación adversarial" | [web] | R |
| 29 | `hook_reuse_rate`: similitud de Jaccard entre frases de apertura | [web] blog | R |
| 30 | `voice_metrics`: type-token ratio, muletillas por 100 palabras, longitud de frase, n-gramas | `CHANGELOG.md:29` | R |
| 31 | 26 frases prohibidas ("AI-tells") en `match_voice` | `CHANGELOG.md:59` | R |
| 32 | `ugc_authenticity` por regex (p. ej. "hook is 22 words", CTA de tipo comment-gate) | [tools/list] `viral_remix` | R |
| 33 | `confidence` de `recommended_chain`, "derived deterministically from signals" | `CHANGELOG.md:45` | R |

Las herramientas de TikTok Shop (`product_scout`, `analyze_product`: ventas, reseñas) quedan fuera del alcance y no se cuentan.

**Resumen por tipo**

| Tipo | Nº | Comentario |
|---|---|---|
| H | 1 | Solo contadores públicos (views, likes, shares, saves, comments). Sin retención, watch time ni CTR |
| P | 7 | Agregados de esos contadores (varianza, medias, deltas) |
| L | 14 | Todas las puntuaciones de calidad de gancho y guion, la "viralidad" y el "diagnóstico de retención" |
| R | 11 | Anclas, taxonomías, umbrales y métricas textuales deterministas |

## 5. Metodología y evidencia

- **Validación contra resultados reales: no hay ninguna.** No encontré correlaciones, backtests, precisión ni comparaciones de `score_hook` o `predict_virality` con vistas o retención, ni en el repo ni en las páginas públicas revisadas (grep de *correlat, accura, validat, backtest, ground truth, outcome*: 0 resultados relevantes) (HV para lo revisado; DESC para el resto del servicio).
- **"Calibración" = coherencia interna, no validez.** Las anclas son ejemplos de ganchos elegidos por el autor. El modelo se obliga a "nombrar el ancla más cercana" (`CHANGELOG.md:36`). Eso reduce la dispersión de la nota, pero no la vincula al comportamiento de la audiencia (IF).
- **"Deterministic rubric" es un término engañoso:** la determinación sale de la caché y de la temperatura 0.2, no de una fórmula (`CHANGELOG.md:37`; [web] /for-teams/researchers: "6-signal deterministic rubric") (IF).
- **"Evidence" es una cita del propio texto de entrada,** no un dato externo (`CHANGELOG.md:26`) (HV).
- **Indicios de maquillaje de cifras:** el `CHANGELOG.md:55` documenta que se obligó a los porcentajes de tendencia a llevar un decimal y a evitar múltiplos de 5 o 10 porque "+50% reads as fabricated". Más tarde el esquema en vivo admite que "the upstream does not compute '+178%'-style" porcentajes **[tools/list]**. Esto sugiere que esos números los generaba el LLM (IF fuerte).
- **Origen de reglas y arquetipos:** no cita estudios ni literatura. "Knowledge Gap" y "Curiosity Escalation" recuerdan la teoría de la brecha de información (Loewenstein, 1994), pero el producto no la menciona (IF).
- **Corpus "100K+ analyzed viral videos":** es una afirmación que no se puede verificar. Además, "analyzed" parece significar que los procesó el pipeline Whisper+Sonnet, no que se midieran resultados (IF).
- Lo único que hay de positivo en el método: los autores reconocen el sesgo de autoevaluación ("cardinal coupling", `CHANGELOG.md:32-35`) y dejaron de dejar que `viral_remix` se autopuntúe. Sin embargo, la corrección es **otro LLM**, no datos.

## 6. Calidad y riesgos

| Riesgo | Detalle | Fuente |
|---|---|---|
| Ejecución con shell | `spawn('npx', [...], {shell: true})` con la clave API interpolada en los argumentos. La clave queda visible en la lista de procesos, y una clave con metacaracteres podría inyectar órdenes (bajo: la controla el usuario) | `npm/bin/hooklayer.js:57`, `:62-65` |
| Descarga en tiempo de ejecución | `npx -y` descarga `mcp-remote` en cada arranque (versión fijada, dependencia de terceros) | `npm/bin/hooklayer.js:62` |
| Cadena automática | Los ejemplos ejecutan automáticamente el `recommended_chain` que devuelve el servidor (`python-example.py:62-75`, `typescript-example.ts:63-89`), en contra del "advisory only" del `README.md:185`. `CHANGELOG.md:78` decía antes "chains the next 3 tools automatically" | HV |
| Documentación incoherente | `CLAUDE.md:36` y `npm/README.md:50` dicen "7 tools, readOnlyHint: true", pero el servidor en vivo declara `readOnlyHint: False` y tiene 17 herramientas. El número de herramientas aparece como 7, 8, 12, 14 y 17 según la fuente. Créditos gratis: 100 o 25 | HV + [tools/list]/[web] |
| ToS de terceros | Scraping de TikTok/Instagram mediante ScrapeCreators y transcripción con Whisper de vídeos ajenos. `viral_remix` y `steal_map` invitan a copiar la estructura de otros creadores | `README.md:225`; [web] |
| Datos | Todo lo que se envía (guiones, handles) va a un servicio cerrado que guarda snapshots y telemetría | `README.md:251` |
| Mantenimiento | Un solo autor, 0 estrellas, 18 commits, sin issues | GitHub API |
| Calidad del código | Trivial (83 líneas). No hay nada que auditar sobre el motor | HV |

## 7. Relevancia para nuestra investigación (hipótesis)

**Qué no sirve**
- Como **medición de curiosidad, retención o aprendizaje**: no la hay. Las 14 puntuaciones relevantes son juicios de Claude, sin validar contra el comportamiento.
- El "retention diagnosis" sale del texto, no de curvas reales.
- Ámbito equivocado: TikTok de marketing y TikTok Shop, no vídeo educativo. El blog del autor admite que "deep storytelling… slow-burn series" quedan fuera de su método.
- Pagar el servicio no aporta datos que no podamos generar con nuestro propio LLM.

**Qué podría aprovecharse, y con qué condiciones**
- **H1. Taxonomía de 11 arquetipos de gancho como esquema de codificación.** Sirve para etiquetar los ganchos de un corpus propio de vídeos educativos y después comprobar, con retención real (YouTube Analytics de nuestros vídeos o "most replayed"), si algún arquetipo predice la retención en los primeros 30 s. Solo como hipótesis de categorías, no como verdad.
- **H2. Taxonomía de "attack vectors" como checklist de revisión de guiones.** Sobre todo `anti_climax` (el payoff no cumple lo que promete el gancho), `skip_at_3s` y `credibility_collapse`. Encaja con la promesa y el pago en storytelling. Hay que validarla con pruebas A/B o curvas de retención antes de darle peso.
- **H3. La lección de "cardinal coupling".** Un LLM que genera y luego juzga su propio guion da notas infladas y planas (~87). Nuestro pipeline debe separar al generador del evaluador y anclar la evaluación en datos humanos (retención, pruebas con espectadores, quizzes de aprendizaje), no en un segundo LLM.
- **H4. Métricas deterministas reproducibles sin el servicio:** `hook_reuse_rate` (Jaccard entre aperturas) y `consistency_score` (varianza del engagement). Son fáciles de recalcular con datos públicos de YouTube para describir canales educativos de referencia. Son descriptivas, no causales.
- **H5. Contraejemplo metodológico** para nuestra clasificación H/P/L/R: es un caso típico de herramienta que vende puntuaciones L con lenguaje de "evidencia", "calibración" y "determinismo".

## 8. Veredicto

1. Hooklayer es un SaaS cerrado de puntuación de ganchos y "viralidad" para TikTok/Reels/Shorts. El repo solo contiene documentación, un puente npm y ejemplos: no hay motor, prompts ni datos que inspeccionar.
2. `score_hook` es un juicio de Claude Sonnet (temperatura 0.2, anclas escritas por el autor, caché de 24 h). No hay validación contra vistas ni retención reales: 14 señales L frente a 1 H (contadores públicos), y ninguna retención medida.
3. No sirve como infraestructura para estudiar la curiosidad o la retención humana reales. Como mucho aporta taxonomías (arquetipos de gancho, attack vectors) que hay que validar con nuestros propios datos, más la advertencia de no dejar que un LLM se evalúe a sí mismo.
