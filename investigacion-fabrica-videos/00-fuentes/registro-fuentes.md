# Registro de fuentes (sesión 1, 2026-10-13)

Todas las consultas se hicieron el 2026-10-13 salvo indicación. "Acceso" describe lo que realmente se obtuvo.

## Repositorio y materiales de Hasan Aboul Hasan

| Fuente | URL | Acceso | Notas |
|---|---|---|---|
| Repo `claude-faceless-shorts-creator` | https://github.com/hassancs91/claude-faceless-shorts-creator | Clonado completo (commit `773054b`, 2026-08-18, licencia MIT, 264 MB con media) | Leído archivo por archivo; nada ejecutado. Auditoría en `01-auditoria-repo-hasan/` |
| Video "How to Make Faceless AI Videos with Claude Code" | https://www.youtube.com/watch?v=1JZKKAg3UX8 | Metadatos públicos (título real: "Claude Can Now Make Any Video You Want in Minutes!", 2026-08-01, 9:12, 74.819 vistas) | No se analizó el contenido audiovisual del video; sí la guía escrita y el repo |
| Guía escrita del autor | https://learnwithhasan.com/guide/how-to-make-faceless-youtube-shorts-with-claude-code/ | Texto completo vía WebFetch ("Last verified: July 30, 2026") | Contrastada con el código (ver `evaluacion-critica.md`) |
| Plugin Remotion para Claude Code | https://www.remotion.dev/docs/ai/claude-code-plugin | Texto vía WebFetch | Skills `remotion-create`, `remotion-markup`, `remotion-captions`, `remotion-render` |
| Licencia Remotion | https://raw.githubusercontent.com/remotion-dev/remotion/main/LICENSE.md y https://remotion.pro/license | Texto | Gratis ≤3 personas; Company License desde US$100/mes |

## CuriosaMente

| Fuente | URL | Acceso | Notas |
|---|---|---|---|
| Canal YouTube | https://www.youtube.com/@CuriosaMente (id `UCX16cLWl6dCjlZMgUBxgGkA`) | Listado público: 651 videos + 235 Shorts; 4,66 M suscriptores | Inventario en `02-canales/inventario/` |
| Sitio oficial | https://www.curiosamente.com/ | Texto | Eslogan "Por el placer de aprender"; secciones Temas, Interactivos, Videos; Patreon, membresías, PayPal |
| Equipo | https://www.curiosamente.com/equipo | Texto | 12 personas con rol (ver `02-canales/curiosamente/perfil.md`) |
| Negocios | https://www.curiosamente.com/negocios | Texto | Patrocinios, licencias educativas; clientes: Platzi, 3M, Duolingo, Udemy; "+350 videos" |
| Videos en el sitio | https://www.curiosamente.com/videos | Texto parcial | Cada video tiene página `/videos/<slug>`; no se verificó si incluyen guion |
| Estudio Haini | https://www.haini.com.mx/who-is-studio-haini ; https://en.wikipedia.org/wiki/Estudio_Haini | Texto | Estudio de animación en Guadalajara (México), fundado en 2003 por Tonatiuh Moreno y Ruy Fernando Estrada |
| Favikon (perfil de terceros) | https://app.favikon.com/public/profile/tonatiuh-moreno-639203272d3433e6a8d938d1/ | Solo snippet de búsqueda | Fuente secundaria, no oficial |
| 5 videos observados | ver `03-fichas-audiovisuales/fichas-curiosamente.md` | Fotogramas + subtítulos | — |

Búsquedas sin resultado útil: entrevistas sobre el proceso de producción de CuriosaMente (WebSearch en español, 2 consultas). Queda como DESCONOCIDO el flujo interno de producción.

## TED-Ed

| Fuente | URL | Acceso | Notas |
|---|---|---|---|
| Canal YouTube | https://www.youtube.com/@TEDEd (id `UCsooa4yRKGN_zEE8iknghZA`) | Listado público: 2.363 videos + 24 Shorts; 22,9 M suscriptores | Inventario en `02-canales/inventario/` |
| Programa TED-Ed | https://www.ted.com/about/programs/ted-ed | Texto | +1.600 animaciones; 5.390 M vistas acumuladas; >250.000 espectadores en los primeros 4 días por video (cifras declaradas por TED) |
| About ed.ted.com | https://ed.ted.com/about | Texto | Roles: educadores, animadores, guionistas, directores, editores; nominación de educadores |
| Serie "Making a TED-Ed Lesson" (8 videos) | https://ed.ted.com/search?qs=making+a+ted-ed+lesson | Listado + 3 transcripciones completas (`j8xJs2Yjf8I`, `M21jHWxdI2w`, `P50NcJLSJJY`) | Evidencia directa del proceso contada por sus animadores |
| Páginas de lección (3) | ed.ted.com/lessons/making-a-ted-ed-lesson-{creative-process, concept-and-design, visualizing-complex-ideas} | Texto | Transcripciones en ed.ted.com requieren login (no se intentó) |
| 5 videos observados | ver `03-fichas-audiovisuales/fichas-teded.md` | Fotogramas + subtítulos manuales en inglés | — |

## Datos estructurados generados

- `02-canales/inventario/curiosamente_videos_flat.csv` (651 filas), `curiosamente_shorts_flat.csv` (235), `teded_videos_flat.csv` (2.363), `teded_shorts_flat.csv` (24). Columnas: id, url, título, duración (s), vistas. Sin fecha (limitación del listado plano).
- `curiosamente_videos_full.jsonl` / `teded_videos_full.jsonl` (en construcción, scratchpad de la sesión; se copiarán al proyecto cuando terminen): fecha, likes, comentarios, categorías, etiquetas, capítulos, descripción.

## Fuentes pendientes de consultar (etapas siguientes)

- Políticas oficiales de YouTube (monetización, Shorts, contenido infantil, IA): https://support.google.com/youtube/answer/72851 , /1311392 , /9528076 , /13338784 (ETAPA 4).
- Currículum Nacional de Chile: consultado en la Etapa 3 (ver sección "Etapa 3").
- Canales adicionales por descubrir (ETAPA 2).

## Herramientas de análisis audiovisual (extensión 2026-10-13)

| Fuente | URL | Acceso | Notas |
|---|---|---|---|
| video-url-analyzer-mcp | https://github.com/u2n4/video-url-analyzer-mcp | Clonado y leído (v1.5.4, commit c33d3f6 2026-05-21, MIT, 3★) | Sin ejecutar |
| reel-analyzer | https://github.com/ndpvt-web/reel-analyzer | Clonado y leído (1 commit 2026-08-27, sin licencia, 1★) | Sin ejecutar |
| video-analyzer-skill | https://github.com/bsisduck/video-analyzer-skill | Clonado y leído (9 commits, GPL-3.0, 38★) | Sin ejecutar |
| Gemini video understanding | https://ai.google.dev/gemini-api/docs/video-understanding | Texto | URLs YouTube públicas, 1 fps, audio 32 tok/s, modo agentic solo Interactions API |
| Gemini pricing | https://ai.google.dev/gemini-api/docs/pricing | Texto (página fechada 2026-10-09) | Nivel gratuito en Flash |
| Gemini rate limits | https://ai.google.dev/gemini-api/docs/rate-limits | Texto | Límites del nivel gratuito no publicados en la página |
| App de Gemini | https://gemini.google.com/app/116ef875bc9d40d9 | Conversación de prueba en la cuenta del usuario | Respuesta guardada en `03-fichas-audiovisuales/transcripciones/gemini_app_cO7FrGZed5w_prueba1.md` |
| Archivos locales aportados por el usuario | `¿Por qué los planetas son redondos y por qué giran_.mp4`, `¿Guerra Santa en México_ La Cristiada.mp4` (en la raíz de la carpeta de investigación, excluidos de git) | Medidos con ffmpeg y Demucs | No descargados por el agente |
| Referencia musical del usuario | "Transmission (Official Video)" — Esther Abrami e Irene Delgado-Jiménez | Mencionada por el usuario como análogo de la atmósfera de CuriosaMente ("la parte tranquila") | No consultada ni comparada acústicamente |

## Identidad sonora (extensión 2026-10-13, más tarde)

| Fuente | URL / ruta | Acceso | Notas |
|---|---|---|---|
| Descripciones de 286 videos de CuriosaMente (créditos "Música: ...") | `02-canales/inventario/curiosamente_videos_full_PARCIAL.jsonl` (yt-dlp, metadatos públicos) | Texto | 270/286 acreditan música; tabla por año en `06-sonido/identidad-sonora-curiosamente.md` §2 |
| Metadatos completos de TED-Ed (604 videos, con fechas) | `02-canales/inventario/teded_videos_full.jsonl` | Texto | Recuperado del scratchpad de la sesión (segundo pase que corría en segundo plano) |
| Gemini API (audio local, Files API) | `herramientas/gemini_audio_api.py` → `06-sonido/datos/gemini/descripcion_musical_{1,2_retest}.json` | 2 llamadas, nivel gratuito (9,5 k + 5,1 k tokens de entrada) | Escucha de modelo sobre extractos de stems y mezcla; etiquetada como inferencia, no verificación |
| Fuentes web sobre underscore, music bed, neoclásico, mezcla bajo voz, "Transmission", pedagogía | `06-sonido/conceptos-underscore-y-mezcla-bajo-voz.md` (cada afirmación con URL) | Subagente, solo WebSearch/WebFetch | Fecha de consulta 2026-10-13 |

## Etapa 2, vía local (2026-10-13, tarde)

| Fuente | Ruta | Acceso | Notas |
|---|---|---|---|
| 20 mp4 aportados por el usuario (12 de la muestra de la Etapa 2 + 8 ya estudiados) | carpeta del proyecto; mapa en `03-fichas-audiovisuales/archivos-locales.csv` | archivos locales | excluidos de git (`*.mp4`) |
| Transcripciones locales Whisper (faster-whisper 1.2.1, large-v3-turbo) | `03-fichas-audiovisuales/transcripciones-locales/` | local, sin cuota | error ≈ 4,6 % calibrado con subtítulos manuales; canto transcrito sobre la voz separada |
| Separación Demucs y comparación sonora de 6 canales | `06-sonido/datos/comparacion_sonido_canales.json` | local | medición aproximada |

## Etapa 3 — currículo y creatividad (2026-10-13)

| Fuente | URL / ruta | Acceso | Notas |
|---|---|---|---|
| Literatura sobre curiosidad, narrativa, aprendizaje multimedia y refutación de errores (Kang 2009, Gruber 2014, St. Hilaire 2024, Mar 2021, Davis 2020, Muller 2008, Mayer 2017, Sundararajan y Adesope 2020, entre otros) | (cada una con URL o DOI, ver fuentes citadas en `04-narrativa/`) | artículos y resúmenes; los leídos solo en resumen están marcados | |
| Making-of de CuriosaMente (2017) | https://www.youtube.com/watch?v=h-htRQxfSPg | transcripción por navegador | análisis en `04-narrativa/` (la transcripción literal no se redistribuye aquí) |

## Infraestructura externa (2026-10-13)

| Fuente | URL | Acceso | Notas |
|---|---|---|---|
| Heuresis/YouTube-Agency | https://github.com/Heuresis/YouTube-Agency | clonado y leído, sin ejecutar | licencia propietaria |
| ninestonelee/youtube-video-analyst-skill | https://github.com/ninestonelee/youtube-video-analyst-skill | clonado y leído | MIT |
| realiti4/youtube-context-mcp | https://github.com/realiti4/youtube-context-mcp | clonado y leído | MIT; heatmap "most replayed" vía yt-dlp |
| tubealfred/youtube-skills | https://github.com/tubealfred/youtube-skills | clonado y leído | MIT; API de pago |
| khan-ashifur/hooklayer | https://github.com/khan-ashifur/hooklayer | clonado y leído | MIT (solo ejemplos); servicio cerrado |

Listado completo de URLs citadas en la Etapa 3 y en la revisión de repositorios: `00-fuentes/urls-etapa-3.md`.

## Etapa 4 — tecnología, costos, monetización y propiedad intelectual (2026-10-13)

Precios, licencias y políticas consultados en páginas oficiales el 2026-10-13; cada dato con su URL dentro de: `09-tecnologia-y-costos/alternativas-imagen-y-animacion.md` (Remotion, Revideo, Gemini/Nano Banana, Recraft, Midjourney, FLUX, Seedance, Veo, Kling, archivos CC0, Google Fonts), `09-tecnologia-y-costos/alternativas-audio.md` (ElevenLabs, Azure, Google, Gemini TTS, Polly, TTS abiertos, Epidemic, Artlist, YouTube Audio Library, Suno, Udio, Stable Audio, Freesound, Zapsplat, BBC) y `09-tecnologia-y-costos/monetizacion-y-propiedad-intelectual.md` (Programa de Socios de YouTube, contenido no auténtico, contenido alterado o sintético, COPPA/FTC, RPM, Fondo Audiovisual, US Copyright Office, Ley 17.336, INAPI). Sin cuentas ni gastos.

## Etapa 5 — motores, recursos en capas, rig y lip-sync (2026-10-13)

Documentación oficial, código, licencias, model cards y papers consultados ese día; cada dato con URL dentro de `11-etapa-5/motores-de-composicion.md` y `11-etapa-5/pipeline-de-recursos-en-capas.md` (Remotion, HyperFrames, Revideo, Motion Canvas, skia-python, MoviePy, Blender, Godot, Spine, Rive, Live2D, DragonBones, Lottie, Rhubarb, MFA, Polly/Azure visemas, Kokoro, ToonOut, BiRefNet, rembg, SAM 2/3, Qwen-Image-Layered, See-through, LayerD, MI-GAN, LaMa, Depth Anything, vtracer, Nano Banana, GPT Image, FLUX.2, Recraft, Ideogram, Seedream, IPTC/C2PA, Git LFS). Fotogramas de estudio de referentes: `11-etapa-5/hoja_*.jpg` (uso interno).
