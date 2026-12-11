# Inventario de catálogos (Nivel A) — estado al 2026-10-13

Método: listado público de las pestañas `/videos` y `/shorts` de cada canal con `yt-dlp --flat-playlist` (solo metadatos; sin descargar nada). Vistas y suscriptores tal como YouTube los muestra ese día (redondeados en el listado). Las fechas de publicación no vienen en el listado plano; se están obteniendo video a video en un segundo pase (parcial, ver `99-registro/estado.md`).

## Cobertura

| Canal | Videos largos listados | Shorts listados | Suscriptores | ¿Catálogo completo? |
|---|---|---|---|---|
| CuriosaMente | 651 | 235 | 4,66 M | Probablemente sí para contenido público (`playlist_count` = 651). No incluye videos privados, eliminados ni listas |
| TED-Ed | 2.363 | 24 | 22,9 M | Probablemente sí (`playlist_count` = 2.363). TED declara "+1.600 animaciones": la diferencia son videos no-lección (making-of, riddles, recopilaciones, charlas de estudiantes, etc.) |

## Estadísticas descriptivas (HECHO VERIFICADO sobre el listado)

| Métrica | CuriosaMente videos | CuriosaMente Shorts | TED-Ed videos | TED-Ed Shorts |
|---|---|---|---|---|
| n | 651 | 235 | 2.363 | 24 |
| Duración mediana | 8,1 min | (no disponible en listado) | 5,2 min | — |
| Duración p10 / p90 | 4,0 / 12,1 min | — | 3,9 / 13,9 min | — |
| Duración mín / máx | 27 s / 92,8 min | — | 35 s / 27,1 min | — |
| Vistas mediana | 454.000 | 524.000 | 857.000 | 126.500 |
| Vistas media | 791.000 | 1.980.000 | 1.970.000 | 163.000 |
| Vistas p25 / p75 | 212.000 / 950.000 | 169.000 / 2.300.000 | 262.000 / 2.300.000 | 103.000 / 197.000 |
| Vistas máx | 8.900.000 | 22.000.000 | 37.000.000 | 551.000 |
| Vistas totales | 512,6 M | 465,3 M | 4.651 M | 3,9 M |

Observaciones:

1. **Los Shorts de CuriosaMente acumulan casi tantas vistas (465 M) como sus 651 videos largos (513 M), con un tercio de las piezas.** Los 6 Shorts más vistos superan al video largo más visto. (HECHO VERIFICADO en el listado; la implicación comercial es otra cosa: los Shorts monetizan distinto, ver ETAPA 4.)
2. En TED-Ed los Shorts son marginales (24 piezas, 3,9 M vistas): su negocio es el video de 4-6 min.
3. La duración típica de CuriosaMente (8 min) es mayor que la de TED-Ed (5 min). Los videos recientes de CuriosaMente son más largos (10-14 min) que los clásicos (5-6 min). HIPÓTESIS: el canal alargó sus videos con los años; se confirmará con las fechas.
4. Los 15 videos más recientes de CuriosaMente tienen entre 84.000 y 1.000.000 de vistas; los clásicos de 2015-2018 tienen millones. Parte es acumulación temporal; no se puede concluir un declive sin normalizar por antigüedad (DESCONOCIDO).

## Top 8 por vistas

CuriosaMente (largos): ¿De dónde viene tu apellido? (Parte 1) 8,9 M · ¿Qué diferencia a los aztecas de los mayas? 8,4 M · Meditación para principiantes 7,2 M · ¿Capitalismo o socialismo? 6,8 M · ¿Quién fue el primer ser humano? 6,0 M · 7 extrañas partes de tu cuerpo 5,8 M · Por qué existe la homosexualidad 5,8 M · ¿De dónde viene tu acento? 5,3 M.

CuriosaMente (Shorts): ¿Por qué las mujeres paren acostadas? 22 M · ¿Por qué la muralla china no está pintada? 20 M · ¿Me tengo que quitar el apéndice para ir a la Antártida? 17 M · Napoleón ¿secuestrador de papas? 14 M · ¿Papas ilegales? 13 M · ¿Cuál es el animal más rudo? 13 M.

TED-Ed: Can you solve the prisoner hat riddle? 37 M · Questions No One Knows the Answers to 29 M · How do solar panels work? 26 M · What is depression? 26 M · The Infinite Hotel Paradox 25 M · Can you solve the bridge riddle? 24 M.

Nota: en TED-Ed los acertijos ("riddles") dominan el top; no son el formato que nos interesa pero muestran que la **participación activa del espectador** (resolver algo) es un motor de vistas (INFERENCIA).

## Anomalías detectadas

- CuriosaMente tiene el mismo episodio dos veces: `qOBcblzIQFU` "¿Quién fue el primer ser humano? - CuriosaMente Ep1" (132.000 vistas, el más antiguo del canal) y `Ktew-qY8qlU` (6,0 M). La versión resubida es la que despegó (HECHO). Causa DESCONOCIDA (¿remasterización?, ¿cambio de miniatura?).
- Títulos del listado llegan traducidos al inglés si el cliente está en inglés; se forzó `lang=es`. Los CSV tienen los títulos originales en español.

## Archivos

- `curiosamente_videos_flat.csv`, `curiosamente_shorts_flat.csv`, `teded_videos_flat.csv`, `teded_shorts_flat.csv`.
- Pendiente: `*_full.jsonl` con fechas, likes, comentarios, etiquetas, capítulos y descripciones (en curso).
