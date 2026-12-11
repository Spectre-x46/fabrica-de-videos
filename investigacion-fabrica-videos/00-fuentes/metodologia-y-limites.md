# Metodología y límites del entorno (ETAPA 0)

Fecha: 2026-10-13. Sesión 1.

## 1. Capacidades verificadas del entorno

| Capacidad | Herramienta | Estado | Uso en esta investigación |
|---|---|---|---|
| Lectura de repositorios | `git clone` + lectura de archivos | OK | Repo de Hasan clonado en scratchpad (solo lectura, nada ejecutado) |
| Páginas web | WebFetch (texto a markdown) | OK, parcial | Sitios de CuriosaMente, TED-Ed, Estudio Haini, Remotion, guía de Hasan. Páginas con contenido dinámico devuelven texto truncado |
| Búsqueda web | WebSearch | OK | Entrevistas, documentación. Resultados en EE. UU., calidad irregular |
| Navegador real | Playwright (Chromium de la caja de esta sesión) | OK | Visualización de videos de YouTube, capturas de fotogramas, subtítulos. **La sesión no está logueada en Google** (aparece "Sign in"); se ven anuncios |
| Metadatos públicos de YouTube | `yt-dlp` solo metadatos (`--skip-download`) | OK para listados; los subtítulos vía yt-dlp fallaron ("no subtitles") | Inventario de catálogos |
| Audio de los videos | ninguna | **NO** | No se descargó audio ni video (términos de YouTube). El diseño sonoro **no se pudo observar directamente** |
| Análisis multimodal | Lectura de imágenes PNG por el modelo | OK | Hojas de contacto de fotogramas |
| Generación IA (Highsfield MCP) | disponible pero **no usada** | — | Consume créditos pagados; prohibido por el encargo |
| ffmpeg/ffprobe, Python 3.13, Node 24 | instalados | OK | ffprobe sobre los mp3/mp4 del repo (solo lectura) |

## 2. Protocolo de observación de videos (lo que realmente se hizo)

1. **Inventario (Nivel A)**: `yt-dlp --flat-playlist -J` sobre `/videos` y `/shorts` de cada canal. Devuelve id, título, duración y vistas, pero **no** fecha de publicación. Un segundo pase (`--print-to-file` por video, 1,5 s entre peticiones) añade fecha, likes, comentarios, categorías, etiquetas, capítulos y descripción; corre en segundo plano y queda parcial al cierre de la sesión (ver `99-registro/estado.md`).
2. **Observación (Nivel B)**: por cada video de la muestra, el navegador abre la página pública de YouTube, espera o salta el anuncio como lo haría un usuario, activa subtítulos y:
   - captura un fotograma a los 0, 5, 15 y 30 s y después cada 30 s (cada 15 s en videos < 200 s) y a 6 s del final. Recorte del elemento `<video>` (≈1000×560 px). Guardados en `03-fichas-audiovisuales/frames/<canal>_<id>_tNNN.png` y resumidos en `<canal>_<id>_sheet.png` (hoja de contacto con marca de tiempo).
   - registra la respuesta de subtítulos que el propio reproductor recibe (`timedtext`, formato json3) y la guarda como TSV con marcas de tiempo en `03-fichas-audiovisuales/transcripciones/`. Se anota si la pista es **manual** (hecha por el canal) o **automática (ASR)**, y si viene traducida.
3. **Lectura de fotogramas**: el modelo lee la hoja de contacto completa y, cuando hace falta, fotogramas individuales. Las observaciones se escriben con la marca de tiempo del fotograma. Lo que ocurre **entre** fotogramas (movimiento, transiciones, gestos) **no se observó** salvo que dos fotogramas consecutivos lo evidencien.

## 3. Límites explícitos

- **Sonido**: sin acceso al audio. Voz, entonación, pausas, efectos y música solo se infieren de (a) el texto de los subtítulos, (b) etiquetas `[Música]` del ASR de YouTube, (c) créditos en pantalla. Toda afirmación sobre audio se etiqueta como INFERENCIA o DESCONOCIDO.
- **Movimiento**: con un fotograma cada 15-30 s no se ve la animación en sí. Se ve el *estilo*, la *composición*, el *uso de texto*, la *relación voz-imagen en ese instante* y la *estructura*.
- **Subtítulos**: YouTube devolvió cuerpos vacíos (HTTP 200, 0 bytes) de forma intermitente; en varios videos el reproductor reintenta y a veces la segunda respuesta sí trae datos. Cobertura final de transcripciones en `99-registro/estado.md`.
- **Idioma del navegador**: en inglés, por lo que YouTube sirve títulos traducidos y a veces la pista de subtítulos en inglés aunque el video sea en español. Se corrigió forzando `lang=es` en yt-dlp y la pista `es` en el reproductor; en un caso (aztecas/mayas) la pista capturada fue la inglesa manual del canal.
- **Anuncios**: la cuenta no está logueada, así que aparecen anuncios pre-roll y mid-roll; algún fotograma puede ser de un anuncio (marcado en la ficha).
- **No se descargó** ningún video ni audio; no se eludió ningún control técnico; no se usaron cookies de la cuenta del usuario en yt-dlp.
- **Métricas**: vistas y suscriptores son los mostrados públicamente el 2026-10-13; YouTube los redondea en los listados (p. ej. "8.9M") y da la cifra exacta en la página del video.
- **Ingresos**: no observables. No se estiman en esta etapa.

## 4. Clasificación de evidencia usada en todos los informes

- **HECHO VERIFICADO**: observado en fotograma/transcripción/código/documento oficial, con referencia.
- **INFERENCIA FUNDAMENTADA**: conclusión razonable a partir de lo observado.
- **HIPÓTESIS**: idea a comprobar en etapas siguientes.
- **DESCONOCIDO**: no se pudo determinar con los medios disponibles.
