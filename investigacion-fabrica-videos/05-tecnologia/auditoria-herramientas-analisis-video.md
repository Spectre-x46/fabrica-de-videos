# Auditoría de herramientas para análisis audiovisual (extensión de Etapas 0-1)

Fecha: 2026-10-13. Problema a resolver: en la Etapa 1 no pudimos escuchar el audio ni ver el movimiento de los videos (solo fotogramas cada 15-30 s + subtítulos). Necesitamos narración, entonación, SFX, música, cortes, transiciones, composición y sincronización, con marcas de tiempo comprobables, sin descargar videos ni consumir créditos no autorizados.

Método: los tres repos se clonaron en el scratchpad y se leyeron (README, SKILL.md, scripts, dependencias, metadatos de GitHub vía `gh api`). **No se instaló ni ejecutó nada de ninguno de ellos.** La documentación de Gemini se leyó el mismo día (video-understanding, pricing, rate-limits).

## 1. Resumen ejecutivo

| | u2n4/video-url-analyzer-mcp | ndpvt-web/reel-analyzer | bsisduck/video-analyzer-skill |
|---|---|---|---|
| Tipo | Servidor MCP (Python, FastMCP) | 2 skills de Claude Code (bash + Python) | 1 skill de Claude Code (bash) |
| ¿Procesa audio y video genuinos? | **Sí**: pasa la URL de YouTube a Gemini (`FileData(file_uri=url)`), que procesa imagen y audio nativamente | **Sí, midiendo**: descarga el video y mide RMS/LUFS/beats con ffmpeg + librosa; transcribe con faster-whisper; 1 fotograma/s a un modelo de visión | **No** para YouTube: solo archivos locales; fotogramas + detección de escenas (ffmpeg) + Whisper + silencio/volumen |
| ¿Descarga el video de YouTube? | No para analizar (sí para extraer clips/frames: `yt-dlp -g` + ffmpeg) | **Sí** (yt-dlp o grabación del `<video>` con MediaRecorder) | Requiere que tú tengas el archivo |
| ¿Modo agentic de Gemini? | **No**: usa `generate_content` estático con `MEDIA_RESOLUTION_HIGH` y thinking HIGH; sin `processing`, sin `interactions` | No usa Gemini (gateway tipo OpenRouter con Claude Sonnet/Opus) | No usa LLM externo (los subagentes de Claude Code leen las imágenes) |
| Costo | API Gemini (nivel gratuito posible) | API de visión de pago (OpenRouter u otro) + CPU local | Solo CPU local |
| Mantenimiento | v1.5.4, 25+ commits, CI (ruff+pytest), SECURITY.md, último push 2026-06-22; **3 estrellas**, 6 issues abiertos | **1 commit** (2026-08-27), 1 estrella, **sin licencia** | 9 commits, 38 estrellas, 7 forks, GPL-3.0, último push 2026-05-04 |
| Riesgos principales | Archivo único de 5.758 líneas; herramienta que **ejecuta comandos de shell** extraídos de videos (`execute_tutorial_steps`, con gate `confirm`); opción de leer **cookies de Chrome** para yt-dlp; usa API de terceros `tikwm.com` y suplantación de navegador (`curl_cffi impersonate="chrome"`) | Descarga/graba videos (contrario a los Términos de YouTube para nuestro uso); instala paquetes con `--break-system-packages`; instala ffmpeg estático en `~/.local/bin`; depende de un CLI `browser` propietario ("Capy") que no tenemos | Bajo riesgo: scripts cortos de ffmpeg; `rm -rf` del directorio de trabajo al final |
| Veredicto para nosotros | **Útil como referencia de código**, no como dependencia: lo que hace para YouTube son ~20 líneas con el SDK oficial | **Útil como referencia de medición de audio** (RMS por ventana, LUFS, beats, detección de eventos) si algún día tenemos archivos propios o con licencia; no para YouTube ajeno | **Útil para nuestros propios renders** (QA de videos que produzcamos); no resuelve el problema de YouTube |

## 2. Detalle por herramienta

### 2.1 u2n4/video-url-analyzer-mcp (MIT)

- **Qué hace de verdad** (`src/video_url_analyzer_mcp/server.py`): 18 herramientas MCP. Para YouTube, `_analyze_youtube` (línea 3388) construye `types.Part(file_data=types.FileData(file_uri=url))` + el prompt y llama `generate_content` con `MEDIA_RESOLUTION_HIGH` y `ThinkingLevel.HIGH` (`_build_analysis_config`, l. 472). Modelo por defecto `gemini-3.5-flash`; "deep" `gemini-3.1-pro-preview`. El prompt por defecto (l. 3455) pide resumen, visual, audio, puntos clave, transcripción aproximada, tono, calidad técnica y audiencia: **orientado a resumir, no a describir lenguaje audiovisual**; el prompt es sustituible.
- **Audio y video genuinos**: sí, porque Gemini procesa el video completo (1 fps + audio) en el servidor de Google; la herramienta no toca el archivo.
- **Lo que NO hace**: no usa la Interactions API ni `processing: "agentic"`; no usa `fps` personalizado ni `start_offset/end_offset` para YouTube (solo para archivos subidos, l. 3686-3717); no devuelve mediciones (dB, LUFS, cortes detectados): todo es texto del modelo.
- **Seguridad**: `execute_tutorial_steps` ejecuta pasos de shell extraídos de un video (`subprocess.run(..., shell=False)` tras `confirm=true`, l. 5508-5620): superficie de inyección si un video malicioso "enseña" comandos. `VIDEO_ANALYZER_COOKIES=true` activa `cookiesfrombrowser: chrome` (l. 1422-1425): lectura de cookies del navegador. Descargas de TikTok/Instagram por `tikwm.com` y scraping con suplantación de Chrome: zona gris de términos de servicio. Instalador PowerShell `irm | iex`. Dependencias: fastmcp, google-genai, yt-dlp, curl-cffi, platformdirs, python-dotenv. CI con ruff y pytest; política de seguridad publicada. Un solo mantenedor; 3 estrellas: **adopción mínima**.
- **Costo**: el de la API de Gemini (ver §3). Con `MEDIA_RESOLUTION_HIGH` un video de 2,6 min ≈ 156 s × ~300 tokens/s ≈ 47.000 tokens de entrada.

### 2.2 ndpvt-web/reel-analyzer (sin licencia → todos los derechos reservados por defecto)

- **Qué hace**: `reel-hook-analyzer` descarga (`download_reel.sh`: yt-dlp con `cookies.txt` si existe; si falla, `browser_capture.sh` graba el `<video>` con MediaRecorder desde un CLI `browser` que no tenemos), extrae audio 48 kHz, **mide** RMS por ventanas de 0,5 s (`asetnsamples` + `astats`), LUFS integrado (`ebur128`), espectrograma, transcripción con faster-whisper, 1 fotograma/s a "Claude Sonnet 4.6" vía gateway `AI_GATEWAY_*`, y síntesis con "Claude Opus 4.8". `reel-audio-sync` añade detección de beats y eventos con librosa, alineación corte-beat y separación armónico/percusivo.
- **Es el único de los tres que produce mediciones objetivas** (dB, LUFS, beats, cortes) en vez de descripciones de un modelo. Esa parte (`analyze_audio.py`, `detect_beats.py`, `detect_events.py`, `map_frame_sync.py`) es reutilizable sobre archivos que tengamos derecho a procesar.
- **Problemas**: descarga o graba videos de terceros (para YouTube, contrario a sus Términos salvo permiso); pensado para Reels/Shorts verticales de <60 s; 1 commit, sin licencia, sin tests, instala paquetes con `pip --break-system-packages`; prompts y "psicología" de la atención sin fuentes (`references/audio-psychology.md`); depende de un gateway de pago.

### 2.3 bsisduck/video-analyzer-skill (GPL-3.0)

- **Qué hace**: `video-info.sh` (ffprobe, elige "tier" por duración), `extract-frames.sh` (fotogramas a 2/1/0,1/0,05 fps según duración, cuadrículas 4×4, detección de cambio de escena con umbral 0,3, key frames), `extract-audio.sh` (WAV 16 kHz, `silencedetect`, `volumedetect`, Whisper CLI). Los subagentes de Claude Code leen las cuadrículas y escriben un markdown.
- **Es exactamente lo que hicimos a mano en la Etapa 1, pero sobre archivos locales**, más detección de escenas y silencios. No descarga nada; no usa Gemini.
- **Riesgos**: bajos. GPL-3.0 obliga a licenciar derivados bajo GPL si se redistribuyen (no afecta a uso interno).

## 3. Documentación oficial de Gemini (leída 2026-10-13)

HECHOS (citas de ai.google.dev/gemini-api/docs/video-understanding, pricing, rate-limits):

- **URLs de YouTube**: soportadas en preview, "You can only upload public videos (not private or unlisted videos)"; en el nivel gratuito "you can't upload more than 8 hours of YouTube video per day"; sin límite en el nivel de pago; hasta 10 videos por petición con Gemini 2.5+.
- **Procesamiento estático (por defecto)**: 1 fps; "Audio is processed at 1Kbps (single channel)"; marcas de tiempo cada segundo; tokens: 66/frame en resolución baja o 258 en las demás, + 32 tokens/s de audio → ≈100 tokens/s (baja) o ≈300 tokens/s (alta). Parámetros `fps`, `start_offset`, `end_offset` solo en modo estático. Referencias temporales en prompts con formato `MM:SS`.
- **Modo agentic**: `"processing": "agentic"` en la parte de video de la **Interactions API** (`client.interactions.create`, `POST /v1beta/interactions`); el modelo "explora la línea de tiempo", pide segmentos y transcripciones con pasos `processing_call`/`processing_result`; solo Gemini 3.8 Flash, 3.6 Flash y 3.5 Flash-Lite; hasta 88 % menos tokens en contenido largo; no admite clipping ni fps; para clips < 5 min puede ser más lento y la guía recomienda estático "cuando necesitas precisión a nivel de frame en todo el clip".
- **Precios** (página actualizada 2026-10-09, USD por 1 M tokens): 3.8/3.6 Flash entrada 0,75 (1,50 desde 2027), salida 3,75; 3.5 Flash-Lite 0,30 / 2,50; 3.1 Pro 2,00-4,00 / 12-18; todos los Flash tienen **nivel gratuito** ("sin cargo", con uso de datos para mejorar productos); Pro no. Límites exactos del nivel gratuito no aparecen en la página pública (remite a AI Studio).
- **Costo estimado por video** (modo estático, alta resolución, Flash 3.8): 6 min ≈ 108.000 tokens ≈ US$0,08 de entrada + salida (~3.000 tokens ≈ US$0,01). 35 videos ≈ US$3-4. Baja resolución: un tercio. En nivel gratuito: US$0 dentro de las 8 h/día de YouTube.

Ninguno de los tres repos usa el modo agentic. Para nuestro caso (videos de 3-14 min, precisión por segundo deseada) **la propia documentación recomienda el modo estático**, que es lo que el MCP hace. Conclusión: el MCP no aporta nada que no se consiga con ~20 líneas del SDK oficial `google-genai`, y añade superficie de riesgo. **Recomendación: usar la API oficial directamente desde un script propio** (clave `GEMINI_API_KEY`, nivel gratuito para validar; de pago solo si se autoriza), con nuestro propio prompt orientado a lenguaje audiovisual y salida JSON con marcas de tiempo.

## 4. La vía "app de Gemini por Playwright" (pregunta del usuario)

HECHO: el Chromium de la caja **sí** tiene la sesión de Google del usuario en gemini.google.com (plan "Pro"), aunque YouTube aparezca sin sesión. La app acepta una URL de YouTube y responde sobre imagen y audio. Ventajas: costo cero adicional (incluido en la suscripción), sin clave de API, mismo método ya usado por el usuario para imágenes. Desventajas frente a la API: no se controla modelo ni resolución ni fps; respuestas largas se truncan (ocurrió en la prueba: entregó 2 de 8 secciones y hubo que pedir "continúa"); sin salida JSON garantizada; tiempos de 2-4 min por respuesta; límites de uso no documentados; automatizar la UI es frágil. Es adecuada para **validación exploratoria** (como la prueba de §5) y no para procesar 35+ videos de forma reproducible.

## 5. Prueba controlada

Ver `prueba-gemini-planetas.md` (video `cO7FrGZed5w`, 2:36, con fotogramas y subtítulos manuales ya recopilados en la Etapa 1).
