# Comparación medida: "Planetas" (≈2018, 2:36) vs "La Cristiada" (2026, 13:31)

Fecha: 2026-10-13. Dos archivos locales aportados por el usuario (excluidos de git). Misma cadena: ffmpeg (ebur128, scene) → Demucs `htdemucs` (voz / resto) → `herramientas/medir_stems.py` (umbral de evento 8 dB sobre mediana móvil ±5 s). Datos: `stems_medidas.json` en `medicion-audio/` y `medicion-audio/cristiada/`; gráficos `stems.png`.

Observación del usuario que motiva la comparación (OBSERVACIÓN DIRECTA, escucha): "8 años después siguen manteniendo la unión de la atmósfera a lo que habla el locutor". Describe la atmósfera como **música atmosférica** del tipo de la parte tranquila de *Transmission* (Esther Abrami e Irene Delgado-Jiménez): una capa calma, sostenida, sin pulso evidente, pegada a la voz. Esta referencia es del usuario; no la verifiqué ni la comparé acústicamente.

## 1. Mezcla y sonoridad (MEDICIÓN)

| | Planetas 2018 | Cristiada 2026 | Lectura |
|---|---|---|---|
| Sonoridad integrada | −24,3 LUFS | **−17,1 LUFS** | 2026 masteriza 7 dB más fuerte, más cerca del estándar de plataforma |
| Rango de sonoridad (LRA) | 4,1 LU | **2,1 LU** | Aún más comprimido/uniforme en 2026 |
| Voz (media hablando, stem) | −26,7 dBFS | −21,9 dBFS | — |
| Atmósfera (mediana hasta fin de voz, stem) | −53,7 dBFS | **−36,2 dBFS** | |
| **Voz − atmósfera** | **27,0 dB** | **14,3 dB** | En 2026 la cama está **13 dB más presente** bajo la voz. La "unión" que oye el usuario es medible y es más estrecha hoy |
| Correlación de envolventes voz/atmósfera | −0,22 | −0,13 | Sin fuga de separación en ambos |

## 2. La atmósfera: forma y comportamiento

- Planetas: nivel casi constante (−54 dBFS, p90 −45): una cama que no se mueve.
- Cristiada: **la cama respira por secciones** (mediana por 10 s entre −22 y −53 dBFS): sube a −22 en la tarjeta de título (0:20-0:30), se mantiene en −30/−36 durante casi toda la exposición, **baja a −48/−53 en 3:00-3:40** (bloque de los artículos de la Constitución, con SFX aislados encima) y en 7:20-7:40, y vuelve a −31/−33 en el cierre reflexivo (11:40-13:30). INFERENCIA: hay **edición musical por bloques narrativos**; no es un loop.
- Carácter espectral (stem hasta fin de voz): centroide 2,7 kHz / planitud 0,0025 (planetas) vs **1,4 kHz / 0,0002** (Cristiada): la atmósfera de 2026 es más grave y aún más tonal (menos ruido). Pulso: fuerza 0,54 vs 0,66 (tempo estimado 120 vs 117 bpm), valores medios que no demuestran un ritmo audible: DESCONOCIDO si hay pulso; el usuario no lo percibe.
- Cierre tras la última frase: planetas 120 bpm (fuerza 0,50, −33 dBFS); Cristiada **140 bpm, fuerza 0,81** (pulso claramente rítmico), −33 dBFS. Ambos videos terminan con música rítmica a nivel similar.

## 3. Efectos sonoros (eventos ≥ 8 dB sobre la mediana móvil del stem de atmósfera)

| | Planetas | Cristiada |
|---|---|---|
| Eventos | 31 en 2,4 min | 99 en 13,3 min |
| **Por minuto** | **12,7** | **7,5** |
| Nivel pico típico | −30 a −15 dBFS | −40 a −15 dBFS |
| Distribución | repartidos; clímax en 2:06/2:09 (+50 dB) | **en ráfagas**: 2:45-3:30 (33 eventos, bloque de la Constitución: iconos de prohibición y cifras, fotograma t180), 4:02-4:11, 5:29-5:34 (cierre de templos), 6:12-6:25, 6:53-7:07, 8:46-9:08; silencios de SFX largos entre 9:10 y 10:40 |

INFERENCIA: en el video histórico los SFX acompañan **infografías y acciones** (sellos, iconos, dinero, tren, disparos) y se concentran donde hay animación de objetos; en los tramos de foto de archivo y reflexión casi no hay efectos. Esto refina la hipótesis de ayer ("el sonido ilustra la física, no el chiste"): **el sonido ilustra lo que se mueve en pantalla**. A confirmar con escucha de 3 ráfagas (2:45-3:30, 5:29-5:34, 8:46-9:08).

## 4. El locutor, ocho años después (MEDICIÓN sobre stems de voz)

| | Planetas | Cristiada | Lectura |
|---|---|---|---|
| f0 mediana | **167,8 Hz** | **167,8 Hz** | Idéntica. Mitades: 165,8/168,7 vs 169,7/166,8. INFERENCIA fuerte: **el mismo locutor** (crédito 2015: Javier Lacroix) |
| Rango p10-p90 | 12,6 st | 10,9 st | Algo menos amplio en el tema trágico |
| Finales de frase que suben > 3 st / bajan < −3 st | 32 % / 38 % | 18 % / 32 % | 2026: menos remates ascendentes (menos chiste, más gravedad) |
| Ritmo | 176 ppm, 7,0 síl/s | **145 ppm, 6,4 síl/s** | Un 18 % más lento en 2026 |
| Pausas ≥ 0,5 s (por f0) | 2,9 / min, mediana 0,77 s | 2,3 / min, mediana 0,62 s, máx 2,0 s | Pocas y cortas en ambos; la única pausa larga de la Cristiada es la **tarjeta de título** (0:23-0:27, 2 s, con la música subiendo a −22 dBFS) |
| Tono de la voz | fluido, muchos agudos | fluido, más plano | Coherente con el registro del guion |

Nota sobre pausas: el método es "ausencia de sonoridad ≥ 0,5 s" en el stem de Demucs, que conserva cola de sala; es conservador (cuenta menos pausas que el oído). Es comparable entre videos porque es el mismo método.

## 5. Cortes de imagen (MEDICIÓN de video, ffmpeg scene)

Planetas: 0 cortes a umbral 0,3; 2 a 0,2. Cristiada: **61 cortes a 0,3; 65 a 0,2** (≈ 4,8 por minuto, uno cada 12,5 s). El video histórico sí se edita con cortes francos (cambio de foto de archivo, de infografía, de tarjeta); el de ciencia era animación continua sobre fondo negro.

## 6. Qué se sostiene y qué cambia (etiquetado)

- HECHO (2 videos): un mismo locutor, misma altura de voz, atmósfera tonal continua bajo la voz, cierre con música rítmica a ~−33 dBFS, mezcla muy comprimida.
- HECHO (2 videos): lo que cambió en 8 años: +7 dB de sonoridad, cama 13 dB más presente y editada por bloques, locución 18 % más lenta con menos remates agudos, 2,4 veces más cortes de imagen y más SFX por acción en pantalla.
- HIPÓTESIS para contrastar con 3-4 videos más: (a) "la atmósfera a −15 dB de la voz" es el estándar actual del canal; (b) los SFX siguen a los objetos animados (densidad alta en infografías, nula en fotos y reflexión); (c) el ritmo de locución se ajusta al tema (ciencia ligera rápido, historia grave lento) y no a la época.
- DESCONOCIDO: si la atmósfera tiene pulso; instrumentación real (el oído del usuario la asimila a "Transmission", cuerdas/piano ambient); autoría de la música (créditos no leídos).
- ACTUALIZACIÓN (misma fecha, más tarde): el análisis musical completo está en `06-sonido/identidad-sonora-curiosamente.md`. Autoría resuelta por las descripciones (Galo Ortiz basado en Camarena y Verdín, 2026; Solís/Camarena/Verdín 2021-2024). Pulso: en 2018 la medición de ataques (55/min, notas de 0,2 s) y dos escuchas de modelo indican patrón arpegiado a ~120 bpm; en 2026 alterna punteado ~72 bpm y dron sin pulso. Ducking: no hay en 2026 (r ≈ 0), leve en 2018. Las dos colas de cierre comparten material (DTW 0,139 vs control ≥ 0,259).

## 7. Para la productora propia (INFERENCIA de ingeniería)

Especificación mínima de mezcla que reproduce lo medido: voz a −20/−22 dBFS RMS, cama tonal sin pulso a −14/−16 dB bajo la voz (2026) o −27 dB (2018) según cuánto quieras que "abrace", LRA ≤ 4 LU (compresión de bus), SFX cortos sincronizados con objetos animados a 10-15 dB sobre la cama con picos hasta la voz en los clímax, sting de marca en el logo, cierre rítmico 120-140 bpm a −33 dBFS. Todo esto es automatizable con ffmpeg/FFmpeg filters o en Remotion con pistas separadas.
