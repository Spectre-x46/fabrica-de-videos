# Revisión: realiti4/youtube-context-mcp

Revisado el 2026-10-13 con la plantilla `plantilla-revision-repo.md`. Clon de solo lectura (`git clone --depth 1`) en `scratchpad/repos-externos/youtube-context-mcp/`. No se ejecutó, instaló ni importó nada del repositorio. Para ver cómo se obtiene el heatmap también se **leyó** el código de yt-dlp: el paquete del sistema (`/usr/lib/python3/dist-packages/yt_dlp`, v2026.08.19) y el tag `2026.03.17` en GitHub, que es la versión fijada en `uv.lock`.

Etiquetas: **[V]** = HECHO VERIFICADO (archivo:línea) · **[I]** = INFERENCIA FUNDAMENTADA · **[?]** = DESCONOCIDO.

---

## 1. Ficha

| Campo | Valor |
|---|---|
| URL | https://github.com/realiti4/youtube-context-mcp |
| Autor | Onur Cetinkol (`realiti4`) [V] `LICENSE:3`, `pyproject.toml:12` |
| Licencia | MIT. El texto real está en `LICENSE` ("Copyright (c) 2026 Onur Cetinkol") [V] |
| Último commit | `716bc99`, 2026-06-11, "Tidy README tool headings" [V] |
| Historia | 16 commits, repo creado el 2026-06-08 y último push el 2026-06-11: se hizo en 3 días y lleva 4 meses sin cambios [V, API de GitHub] |
| Tamaño | 328 KB sin `.git`; unas 1.500 líneas de código en `src/` y unas 1.450 de tests [V] |
| Lenguaje | Python ≥3.12 [V] `pyproject.toml:6` |
| Estrellas / forks | 3 / 2 [V, API de GitHub] |
| Distribución | PyPI `youtube-context-mcp`, versiones 0.2.0 a 0.6.0 [V, API de PyPI] |

## 2. Qué es y cómo se usa

Es un **servidor MCP** (FastMCP) que da a un agente LLM contexto sobre un video de YouTube. No incluye skills, agentes ni prompts propios. Expone 7 herramientas:

| Herramienta | Qué hace | Código |
|---|---|---|
| `get_transcript` | Subtítulos existentes en texto plano o en bloques `[mm:ss]` de 15 s; puede traducirlos | `server.py:32`, `transcripts.py:129,180` |
| `list_transcripts` | Pistas disponibles (manual o auto, traducibles) | `server.py:82`, `transcripts.py:249-261` |
| `build_video_link` | URL `watch?v=…&t=…`, sin red | `links.py:80` |
| `get_video_metadata` | Título, canal, fecha, duración, vistas, likes, capítulos, tags | `metadata.py:98-114,158-177` |
| **`get_most_replayed`** | Picos del heatmap "most replayed" | `server.py:112`, `metadata.py:117-132,268-350` |
| `get_video_frame` | Un fotograma JPEG en un instante (ffmpeg) | `media.py:215-241` |
| `get_video_preview` | Hoja de contacto de 4 a 24 fotogramas | `media.py:302-382` |

Árbol relevante: `src/youtube_context_mcp/{server,metadata,media,transcripts,proxies,links}.py`, `tests/` (sin red: `conftest.py:3`), `.github/workflows/{ci,publish}.yml`.
Transporte: stdio por defecto. También puede servir por HTTP o SSE (`server.py:202-237`, bind `127.0.0.1` por defecto en `:219`).

## 3. Dependencias y servicios externos

| Elemento | Detalle |
|---|---|
| Paquetes | `mcp>=1.12`, `youtube-transcript-api>=1.2.4,<2`, `requests>=2.32`, `yt-dlp>=2025.1` [V] `pyproject.toml:7-12`. Lock: yt-dlp 2026.3.17, youtube-transcript-api 1.2.4, mcp 1.27.2 [V] `uv.lock:385,942,955`. Extra opcional `imageio-ffmpeg` (ffmpeg estático) [V] `pyproject.toml:34` |
| APIs oficiales | **Ninguna.** No usa la YouTube Data API ni la YouTube Analytics API, y no requiere clave de API [V: no aparecen en el código] |
| Fuentes reales | Las páginas web e Innertube de YouTube vía yt-dlp (metadatos y heatmap), el endpoint de subtítulos vía youtube-transcript-api, y streams `googlevideo` vía ffmpeg (fotogramas) |
| LLM | Ninguno dentro del repo. El LLM es el cliente MCP que consume las herramientas [V] |
| Servicios de pago | Opcional: proxies residenciales Webshare (`WEBSHARE_PROXY_USERNAME/PASSWORD`), pensados para esquivar los bloqueos de IP de YouTube [V] `proxies.py:27-41`, `README.md` (sección Proxies) |
| Costo | 0 € sin proxy. Webshare es de pago [I] |

## 4. Inventario de métricas y señales

| # | Señal | De dónde sale | Tipo |
|---|---|---|---|
| 1 | `heatmap[].value` → `relative_intensity` 0–1 por pico | yt-dlp `info["heatmap"]` → `metadata.py:275,290,332` | **H** |
| 2 | `profile`: curva de 12 cubetas (media de intensidad) | `metadata.py:190,210-221,348` | **H** (derivada) |
| 3 | Picos y regiones (`peak_start_seconds`, `region_start/end`) | `metadata.py:292-337` | **H** filtrada por reglas R |
| 4 | `view_count` | `metadata.py:170` | P |
| 5 | `like_count` | `metadata.py:171` | P |
| 6 | Título, canal, URL y miniatura | `metadata.py:165-176` | P |
| 7 | `upload_date` | `metadata.py:168` | P |
| 8 | `duration` | `metadata.py:169` | P |
| 9 | `tags` y `description` | `metadata.py:172-173` | P |
| 10 | Capítulos y capítulo de cada pico | `metadata.py:142-155,193-207,334` | P |
| 11 | Texto de la transcripción (subtítulos existentes) | `transcripts.py:180` | P (contenido, no conducta) |
| 12 | Lista de pistas (manual o auto) | `transcripts.py:260` | P |
| 13 | Fotograma | `media.py:152-212` | P (contenido) |
| 14 | Hoja de contacto | `media.py:302-382` | P (contenido) |
| 15 | Umbral absoluto: intensidad < 0,05 = "aire muerto" | `metadata.py:181` | R |
| 16 | Un pico debe superar el 40 % del pico máximo sin contar t=0 | `metadata.py:185,305` | R |
| 17 | Separación mínima entre picos: 4 % de la línea de tiempo | `metadata.py:189,308` | R |
| 18 | Región del pico = segmentos contiguos ≥ 60 % del pico | `metadata.py:258` | R |
| 19 | Pico en t=0 marcado `is_opening` ("artefacto de inicio de reproducción") | `metadata.py:299,337` | R |
| 20 | Definición de máximo local (meseta → borde izquierdo) | `metadata.py:224-235` | R |
| 21 | `top_n` acotado a 1–20 (8 por defecto) | `metadata.py:289` | R |
| 22 | Bloques de transcripción de 15 s | `transcripts.py:129` | R |
| 23 | Muestreo de fotogramas: punto medio y keyframe; ≤720p | `media.py:42,244-257` | R |

**Conteo: H = 3 · P = 11 · L = 0 · R = 9.**
Las tres señales H son en realidad **una sola medición humana**: el heatmap de YouTube y sus derivados. Ninguna puntuación sale de un LLM.

## 5. Cómo obtiene el heatmap "most replayed"

**Cadena completa [V]:**

1. `metadata.py:91-95`: `YoutubeDL({...skip_download, noplaylist, proxy...}).extract_info("https://www.youtube.com/watch?v=<id>", download=False)`.
2. Dentro de yt-dlp (`yt_dlp/extractor/youtube/_video.py`, v2026.08.19 líneas 3884-3897; el tag 2026.03.17 es idéntico en 3869-3883):
   - descarga el **HTML de la página `watch`** y extrae el JSON embebido `ytInitialData` (regex en `_base.py:708`);
   - si ese JSON viene incompleto, llama al endpoint interno **Innertube `youtubei/v1/next`** (`ep='next'`).
3. `_extract_heatmap` (`_video.py:2364-2372`) recorre `frameworkUpdates.entityBatchUpdate.mutations[]` hasta la mutación con `payload.macroMarkersListEntity.markersList.markerType == "MARKER_TYPE_HEATMAP"`. De cada `marker` produce `start_time = startMillis/1000`, `end_time = (startMillis+durationMillis)/1000` y `value = intensityScoreNormalized`. El resultado queda en `info["heatmap"]` (`_video.py:4412`).
4. El repo solo **postprocesa** esa lista: máximos locales, umbrales, supresión de no máximos y regiones (`metadata.py:268-350`).

**Qué no es:** no usa la API oficial (la YouTube Data API v3 no expone este dato), no usa navegador y no descarga video para obtenerlo. Es **scraping de un campo interno no documentado** que hace yt-dlp. Consecuencia práctica [I]: **este MCP no hace falta para obtener el heatmap.** Nuestro `yt-dlp -J --skip-download` ya trae el campo `heatmap` en crudo, con los 100 puntos completos, sin la pérdida que introduce el filtrado de picos del repo.

**Resolución:**
- [V] 100 segmentos de igual anchura. Lo dicen los tests de yt-dlp (`'heatmap': 'count:100'`, p. ej. `_video.py:238`) y el docstring del repo (`metadata.py:269`).
- [I] Resolución = duración / 100: 3 s en un video de 5 min, 6 s en 10 min, 12 s en 20 min y 36 s en 60 min. En videos largos no sirve para analizar cortes de montaje concretos.
- [V] El repo degrada esa resolución: devuelve segundos enteros (`metadata.py:321-322`), un perfil de solo 12 cubetas (`:190`) y hasta 8 picos por defecto.

**Qué significa:**
- [V, por la normalización] `intensityScoreNormalized` es **relativo dentro del video** (1,0 = el segmento más alto). No es un conteo absoluto ni se puede comparar entre videos; el propio repo lo advierte (`server.py:121-122`).
- [I] Mide **repeticiones y reproducciones concentradas en un tramo** ("most replayed"). **No es retención:** no dice cuánta gente abandona ni en qué punto. Un tramo plano puede haberlo visto el 100 % de la audiencia una sola vez.
- [I] Un pico es ambiguo. Puede indicar interés o deleite, pero también confusión ("no entendí, vuelvo"), información densa (una cifra o un mapa), saltos de gente que busca un momento concreto o tráfico que entra con `&t=` desde enlaces externos.
- [?] Qué cuenta exactamente YouTube como "replay" (seeks, re-visionados del mismo usuario, inicios con `t=`) y cómo suaviza los datos. No hay documentación técnica pública.
- [I, afirmación del autor] El pico en t=0 se debe a que la reproducción arranca ahí, no a re-visionados (`metadata.py:296-299`).

**En qué videos existe:**
- [V] Si no hay heatmap, el repo devuelve `has_data: False` (`metadata.py:276-287`).
- [I/?] YouTube lo muestra solo en videos con "suficientes vistas"; el umbral no es público. Según el autor, falta a menudo en videos nuevos, en los de poco tráfico y en algunos Shorts. En los directos en curso no hay [I].
- [I] En nuestro corpus de referencia (TED-Ed, OverSimplified, Destripando la Historia, etc.) lo más probable es que exista, porque son videos muy vistos. Hay que comprobarlo video a video.
- [I, por nuestra memoria de proyecto] yt-dlp sin runtime JS puede fallar por "no formats" si no se usa `ignore_no_formats_error`, y este repo **no** pone esa opción (`metadata.py:76-88`). En nuestra caja, `get_most_replayed` podría fallar donde un `yt-dlp --skip-download --ignore-no-formats-error -J` sí funciona.

## 6. Metodología y evidencia

- Los umbrales (0,05; 40 %; 4 %; 60 %; 12 cubetas) son elecciones de ingeniería del autor, justificadas en comentarios (`metadata.py:180-190`). **No citan estudios ni validación** [V].
- Los tests (`tests/test_metadata.py:155-300`) usan heatmaps sintéticos y solo comprueban el comportamiento del algoritmo, no si los picos corresponden a algo real [V].
- No se valida contra retención, vistas ni ningún resultado humano. Tampoco lo pretende: es un adaptador, no un modelo de engagement [V].

## 7. Calidad y riesgos

| Área | Valoración |
|---|---|
| Ejecución de código | Solo lanza `subprocess.run` con ffmpeg usando una lista de argumentos (sin `shell=True`) [V] `media.py:198,293`. La URL de entrada se valida contra los hosts de YouTube y un ID de 11 caracteres [V] `transcripts.py:70-105`. Riesgo bajo |
| Red | Hace peticiones directas a YouTube y googlevideo, más el proxy opcional [V] |
| Credenciales | Las del proxy van por variables de entorno. Hay cuidado explícito de no mostrarlas en los errores [V] `metadata.py:376-378`, `media.py:207`. Queda un resquicio: el error genérico incluye `{exc}` (`metadata.py:379`) [I, menor] |
| Exposición | El README recomienda `--host 0.0.0.0` para WSL2. Eso deja expuesto en la red un servidor sin autenticación que descarga de YouTube y ejecuta ffmpeg [V README, I riesgo] |
| **Términos de servicio** | [I] Los ToS de YouTube prohíben acceder al servicio por medios automatizados (scrapers) sin permiso y descargar contenido no autorizado. (1) El heatmap sale de un **campo interno no documentado** mediante scraping (yt-dlp). (2) `get_video_frame` y `get_video_preview` **leen el stream de video** de googlevideo, es decir, descarga parcial de contenido de terceros: es el riesgo de ToS y de copyright más claro. (3) El uso recomendado de **proxies residenciales para esquivar bloqueos** agrava el incumplimiento. (4) Riesgo operativo ya vivido en este proyecto: un 429 de YouTube bloqueó también el Chromium de la caja |
| Fragilidad | Depende de la estructura interna de `ytInitialData`. Si YouTube la cambia, el heatmap desaparece hasta que yt-dlp se actualice [I] |
| Mantenimiento | Proyecto de 3 días, 3 estrellas y sin commits desde junio. Tiene CI (ruff, pytest en 3.12-3.14) y publica en PyPI mediante trusted publishing [V] |
| Calidad del código | Buena: limpio, tipado, con docstrings precisos, módulos sin acoplamiento a MCP y tests sin red [V] |

## 8. Relevancia para nuestra investigación (hipótesis)

**Aprovechable:**
- **H1. Dato:** el heatmap es la **única señal de comportamiento humano a nivel de momento** que se puede obtener de videos ajenos sin ser su dueño. La retención real (YouTube Analytics API, `audienceWatchRatio`) solo existe para canales propios [I]. *Condición:* obtenerlo con nuestro yt-dlp directamente (`-J --skip-download --ignore-no-formats-error`, campo `heatmap`), en lotes pequeños y espaciados, y guardar los 100 puntos crudos.
- **H2. Uso analítico:** cruzar los picos del heatmap con nuestras fichas audiovisuales (`03-fichas-audiovisuales`) y con la estructura narrativa (`04-narrativa`): giros, revelaciones, chistes, mapas o cifras, cambios de montaje. Si los picos caen sistemáticamente en ciertos tipos de beat, eso es evidencia (correlacional) de qué momentos hacen que la gente vuelva atrás.
- **H3. Lectura cauta:** tratar un pico como "momento re-visto" y no como "momento que retiene". Para separar curiosidad de confusión, hay que mirar qué ocurre en el pico (densidad informativa frente a remate narrativo).
- **H4. Código:** el algoritmo de picos (`metadata.py:180-350`) sirve como **idea** (supresión de no máximos y descarte de t=0), reimplementable en pocas líneas. No hace falta instalar el MCP.

**No sirve:**
- Como medida de retención, abandono o calidad comparable entre videos (está normalizado dentro de cada video).
- Para videos nuevos o con pocas vistas, como los nuestros al publicar: no tendrán heatmap.
- Las herramientas de fotogramas y hojas de contacto: ya tenemos captura por Playwright y `hoja_contacto.py`, y además añaden riesgo de ToS.

## 9. Veredicto

1. Es un adaptador MCP pequeño y bien hecho, sin LLM ni puntuaciones inventadas. Su única señal humana es el heatmap "most replayed" de YouTube, que obtiene **yt-dlp por scraping** de `ytInitialData` o de Innertube `/next` (`MARKER_TYPE_HEATMAP`), no una API oficial.
2. Ese heatmap tiene 100 segmentos (duración/100), está normalizado dentro de cada video, mide **repeticiones, no retención**, y solo existe en videos con tráfico suficiente.
3. No instalarlo. Hay que obtener el heatmap crudo con nuestro yt-dlp, con moderación por el riesgo de ToS y 429, y usarlo para cruzar picos con beats narrativos y de montaje en el corpus de referencia.
