# Infraestructura externa para estudiar curiosidad, retención y storytelling: qué existe y qué falta

Fecha: 2026-10-13. Cinco repositorios revisados **solo leyendo su código** (clonados en una carpeta aislada; nada instalado ni ejecutado). Informes completos en esta carpeta (`repo-*.md`), con `archivo:línea` para cada afirmación. Tipos de señal: **H** = comportamiento humano medido · **P** = dato público agregado · **L** = puntuación o juicio de un LLM · **R** = regla fija del autor.

## 1. Comparación

| Repositorio | Qué es realmente | Licencia | H | P | L | R | ¿Mide comportamiento humano? | ¿Valida sus puntajes contra resultados? |
|---|---|---|---|---|---|---|---|---|
| Heuresis/YouTube-Agency | 685 prompts en Markdown (22 agentes, 35 skills) para canales de venta *high-ticket*; sin código que mida | **Propietaria** (Heuresis Source License; era MIT hasta jun-2026); uso comercial de equipos requiere licencia | 12 | 3 | 13 | 18 | No: los datos de YouTube Studio se pegan a mano; la integración solo está descrita | **No**. Reglas de "consultores" anonimizados, sin citas; cifras contradictorias; usa el modelo del "cerebro triuno", que la neurociencia descarta |
| ninestonelee/youtube-video-analyst-skill | Un prompt que "deconstruye" un video leyendo **solo la transcripción** | MIT | 0 | 0 | 22 | 9 | No | **No**. Siete notas /10 inventadas por el modelo; además su script de transcripción no funciona con la versión actual de la librería |
| realiti4/youtube-context-mcp | Adaptador MCP sin LLM: transcripción, metadatos y **heatmap "most replayed"** vía yt-dlp | MIT | 3 (una medición y dos derivados) | 11 | 0 | 9 | **Sí, una señal**: el heatmap de repeticiones | No aplica (no puntúa); sus umbrales de "pico" no están validados |
| tubealfred/youtube-skills | 15 skills que llaman a una **API de pago** (TubeAlfred, 15-29 USD/mes) | MIT (las skills); servicio cerrado | 3 (comentarios) | 14 | 10 | 8 | **Sí, comentarios reales** | Etiquetas de sentimiento e intención hechas por el LLM sin validar; pero exige etiquetar cada dato como observado, calculado, inferido o no disponible |
| khan-ashifur/hooklayer | Escaparate de un **servicio de pago cerrado** que puntúa ganchos de videos cortos con Claude | MIT (solo ejemplos) | 1 (contadores públicos) | 7 | 14 | 11 | Solo contadores públicos | **No**. Su propio historial admite que maquillaban porcentajes para que no "parecieran inventados" |

**Total de las cinco: 19 señales humanas** (casi todas campos que hay que rellenar a mano o contadores), **59 juicios de LLM** y **55 reglas fijas sin fuente verificable**. Ninguno compara sus puntuaciones con lo que la gente realmente hizo.

## 2. Herramientas que miden comportamiento humano frente a herramientas que solo puntúan

| Señal humana real | Qué mide | Disponible para | Cómo se obtiene | Límites |
|---|---|---|---|---|
| **Retención, AVD, CTR, fuentes de tráfico** (YouTube Analytics) | cuánto ven y dónde abandonan | **solo videos propios** | API de YouTube Analytics o exportación de Studio | requiere publicar; ningún repo lo implementa |
| **Heatmap "most replayed"** | intensidad relativa de **repeticiones** en 100 tramos del video | videos ajenos **con suficientes vistas** | yt-dlp lee un campo interno de la página (no hay API oficial) | no es retención; relativo dentro del video; un pico puede ser interés, confusión o datos densos; zona gris de términos de servicio; riesgo de bloqueo 429 (ya lo sufrimos) |
| **Comentarios reales** | preguntas, confusión, peticiones de continuación, momentos citados ("4:32") | videos ajenos y propios | API de datos de YouTube o yt-dlp; TubeAlfred lo cobra | muestra sesgada (quien comenta); el etiquetado por LLM debe validarse con una muestra a mano |
| **Contadores públicos** (vistas, likes) | rendimiento global | todos | ya los usamos (catálogos) | no dicen *qué momento* funcionó; mezclan tema, miniatura y algoritmo |
| **Prueba con personas antes de producir** | si una premisa despierta curiosidad | nuestros conceptos | encuesta corta a lectores reales (Chile y fuera) | muestra pequeña; intención declarada ≠ conducta |
| **Medición de aprendizaje** antes y después | si el video enseña el OA | nuestros pilotos | 3-5 preguntas sobre el OA | requiere voluntarios |

Lo que **no** es medición, aunque se presente así: "hook score", "retención predicha", "viral DNA", "CTR predicho", "diagnóstico de retención" a partir del guion. En los cinco repositorios son juicios del modelo o reglas sin fuente.

## 3. Frente a nuestra investigación

| Tenemos | Nos falta |
|---|---|
| Etiquetas de evidencia y separación medición / inferencia (más estrictas que cualquiera de los cinco) | **Una señal humana por momento del video**: hoy no sabemos *dónde* se engancha o se pierde la gente en los referentes |
| Catálogos con vistas y percentiles por área y formato (asociaciones) | **Prueba humana de las premisas** antes de producir |
| Medición local de montaje y sonido; codificación con transcripción y fotogramas | Comentarios como señal de curiosidad o confusión |
| Literatura con evidencia sobre curiosidad, refutación de errores y detalles seductores | Retención real de **nuestros** videos (solo existirá al publicar pilotos) |
| Evaluadores de conceptos independientes de los generadores | Validación de esos evaluadores contra personas (efecto techo detectado en la Etapa 3) |

## 4. Qué aprovechar (como idea o método; nada instalado)

1. **Heatmap "most replayed"** (youtube-context-mcp, MIT): el método de obtención ya está en el yt-dlp que usamos. Con pocas peticiones espaciadas se puede cruzar con nuestra codificación de los 35 videos de referencia: ¿los picos coinciden con revelaciones, refutaciones de errores, chistes o cambios de escena? Requiere tu decisión por la zona gris de términos de servicio y el riesgo de bloqueo.
2. **Disciplina de evidencia de youtube-skills** (MIT): cada número etiquetado como observado, calculado, inferido o no disponible; no sumar componentes en un puntaje único; no evaluar una miniatura que nadie miró. Coincide con nuestra práctica y conviene escribirla como regla de las skills futuras.
3. **Lista de fallos de guion de hooklayer** como lista de revisión, sobre todo *anti_climax*: el final no cumple lo que prometió el gancho. Es una categoría para anotar, no una medición.
4. **Registro de resultados con lectura diagnóstica** (idea de YouTube-Agency; su texto no se puede reutilizar por la licencia): por cada video publicado, curva de retención → caídas → hipótesis → cambio en el siguiente.
5. **Categorías de anotación** (bucles abiertos, recompensas, arco emocional) de video-analyst-skill, para etiquetar guiones y luego contrastar con heatmaps o retención.

## 5. Qué tendríamos que construir nosotros (sin construirlo ahora)

| # | Pieza | Señal | Por qué no existe en los repositorios |
|---|---|---|---|
| 1 | **Heatmap × codificación**: unir picos de repetición de los videos de referencia con lo que pasa en ese momento (transcripción, fotograma, tipo de recurso) | H (repeticiones) | ninguno cruza la señal humana con el contenido |
| 2 | **Comentarios con tiempo**: extraer preguntas, confusiones y momentos citados, normalizados por vistas, con una muestra anotada a mano para validar | H (comentarios) | TubeAlfred no extrae marcas de tiempo ni normaliza |
| 3 | **Prueba de premisas con personas**: 5 preguntas simples por concepto, respondidas por lectores de Chile y de fuera, en español e inglés | H (declarado) | todos sustituyen a la persona por un LLM |
| 4 | **Bucle de pilotos**: publicar 2-3 videos, leer retención y CTR reales y medir aprendizaje antes y después | H (conducta + aprendizaje) | YouTube-Agency lo describe pero no lo implementa ni lo valida |
| 5 | **Calibración de evaluadores LLM** contra los resultados de 3 y 4: ¿los puntajes del modelo predicen algo? | validación | ninguno lo hace |

## 6. Respuesta a la duda sobre Whistler

Tu sospecha coincide con lo que encontramos: los puntajes de los evaluadores en la Etapa 3 son **juicios de un LLM** (tipo L), igual que los "hook scores" de estos repositorios. Que el concepto de Whistler sacara 24 de 24 no dice nada sobre si a alguien le interesa; además, el área de artes es la de peor rendimiento en los catálogos (dato P). Solo una prueba con personas (pieza 3) o el comportamiento de una audiencia real (piezas 1 y 4) puede resolverlo.
