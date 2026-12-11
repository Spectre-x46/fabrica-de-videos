# Medición de audio sobre archivo local — cO7FrGZed5w "¿Por qué los planetas son redondos y por qué giran?"

Fecha: 2026-10-13. Archivo aportado por el usuario: `investigacion-fabrica-videos/00-fuentes/videos-referencia/¿Por qué los planetas son redondos y por qué giran_.mp4` (1280×720, 29,97 fps, AAC 44,1 kHz estéreo, 155,65 s, 18,3 MB). Excluido de git. Herramientas: ffmpeg/ffprobe (ebur128, scene detection, espectrograma) + numpy/scipy (RMS por ventanas, energía por bandas, transitorios). Salidas: `medidas.json`, `medidas2.json`, `medidas3.json`, `timeline_audio.png`, `espectrograma.png`.

Categorías: **MEDICIÓN** (número calculado sobre la señal), **OBSERVACIÓN DIRECTA** (escucha humana de Felipe, `../api-gemini/cO7FrGZed5w_escucha_humana.md`), **INFERENCIA**, **DESCONOCIDO**.

## 1. Sonoridad y dinámica (MEDICIÓN)

| Magnitud | Valor | Lectura |
|---|---|---|
| Sonoridad integrada (EBU R128) | **−24,3 LUFS** | Mezcla silenciosa respecto a la referencia habitual de plataformas (≈ −14 LUFS). YouTube no sube el volumen, así que el video suena más bajo que la media |
| Rango de sonoridad (LRA) | **4,1 LU** | Dinámica muy estrecha: el nivel casi no varía en 2,5 min. Es la medida objetiva del "se siente siempre suave" del oyente |
| RMS por 0,25 s, percentiles 5/50/95 | −32,2 / −25,2 / −20,6 dBFS | Confirma lo anterior: 90 % del video dentro de ±6 dB |
| Nivel medio mientras hay voz | −27,0 dBFS | — |
| Nivel en 0:59,5-1:02,8 ("Mira, qué a gusto") | −29,4 dBFS | **CORREGIDO en §9**: este tramo no es un hueco sin voz, es la acotación dicha en voz baja. La cama real está ~27 dB bajo la voz |
| Nivel en el cierre musical 2:22-2:32 | −24,2 dBFS | El cierre sube ~3 dB sobre la voz: "algo animoso" |
| Silencio digital | 2:32,5-2:35,6 | Cola final |

INFERENCIA: hay compresión/limitación fuerte en la mezcla o una cama diseñada para rellenar; en cualquier caso la **ausencia de huecos de nivel** es una decisión de mezcla, no un accidente.

## 2. Pausas de la narración

- MEDICIÓN: un detector por nivel en la banda de voz (300-3400 Hz) **no encuentra ninguna pausa ≥ 0,7 s** antes de 2:32, porque la cama tiene energía en esa banda y enmascara los huecos. Es decir: **las pausas no se pueden medir por nivel en esta mezcla**; hay que tomarlas de los subtítulos (hueco 0:58,5→1:03,1 de 4,6 s entre líneas, que incluye ~2,5 s sin voz según la banda) o del modelo (que las ubicó en 1:04-1:06 y 2:16-2:18).
- INFERENCIA: el silencio cómico tras "(Mira, qué a gusto)" existe y dura ~2-2,5 s (coincide la bajada de RMS a −29 dBFS con el hueco del guion).

## 3. Efectos sonoros: qué se pudo medir y qué no

Barrido automático de **transitorios graves** (40-250 Hz, ventana 0,1 s, > 12 dB sobre la mediana de ±5 s):

| Tiempo | Salto | Qué pasa en el video | Contraste |
|---|---|---|---|
| 1:05,0 | +12,7 dB | Pregunta "¿Y por qué todos los planetas giran?" (guion 1:05,0) | No preguntado al oyente; la API no lo listó. INFERENCIA: golpe/whoosh suave de puntuación en el cambio de sección. **A confirmar por escucha** |
| **2:06,4** | **+19,9 dB** | "sendos guamazos que los voltearon" (guion 2:02-2:07) | OBSERVACIÓN DIRECTA: "bounce como de pelota pequeña". API: "impacto" (acertó el instante, exageró la intensidad). **Confirmado por los tres métodos** |
| **2:09,0** | **+20,8 dB** | "…de cabeza y de lado, respectivamente" | Segundo guamazo (Urano). Ni la API ni la escucha lo separaron del primero; la medición sí: **dos golpes, 2,6 s aparte** |
| 2:28-2:32 | +14 a +25 dB en 7 pulsos | Cierre musical | Pulsos a **120 bpm** (autocorrelación de la envolvente 2:22-2:32): música rítmica de cierre, como dijo el oyente ("animosa") |

Ventanas que la API había marcado como SFX y el oyente negó (0:08-0:10, 0:22, 0:27-0:30, 1:03, 1:27): **ninguna presenta transitorio grave ni agudo por encima de lo que produce la propia voz** (z < 2,6 en todas las bandas). La medición es compatible con la escucha humana y no con la API.

Ventana 0:12-0:16 ("piedras juntándose", confirmada por el oyente): **no es separable por medición** en una mezcla mono con voz encima (ruido de banda media, sin transitorio grave). Límite del método: sin pistas separadas, los SFX de textura quedan solo para el oído humano.

## 4. Música / atmósfera (MEDICIÓN + OBSERVACIÓN)

- Continua desde 0:00 hasta 2:22 por debajo de la voz (no hay ningún tramo con nivel < −33 dBFS salvo el final). Espectrograma: energía estable y difusa en graves-medios, sin pulsos rítmicos hasta 2:22 → "atmósfera" más que "música con tempo" (coincide con el oyente).
- 2:22-2:32: pieza rítmica a 120 bpm, +3 dB sobre la voz: la "finalización animosa".
- Las descripciones de la API ("orquestal con pizzicato", "ukelele/marimba", "sintetizadores con percusión") no se sostienen: no hay pulsos periódicos medibles antes de 2:22.

## 5. Cortes (MEDICIÓN de video, ffmpeg `scene`)

Umbral 0,3: **ningún corte**. Umbral 0,2: solo **0:30,9** y **0:39,0**. INFERENCIA: el video casi no usa cortes secos con cambio total de imagen; la mayoría de los cambios son animados o sobre el mismo fondo negro (la métrica de ffmpeg mide diferencia entre fotogramas consecutivos). Los 12 "cortes secos" que la API etiquetó como OBSERVADO son en su mayoría cambios de contenido suaves. Para catalogar transiciones hace falta mirar fotogramas a ±0,5 s de cada cambio reportado (posible ahora con el archivo local: `ffmpeg -ss`).

## 6. Qué cambia para el método (decisiones)

1. **Con el archivo local, la medición resuelve lo que ni la API ni la escucha resolvían bien**: sonoridad, dinámica, nivel de la cama respecto a la voz, transitorios graves (golpes), tempo del cierre, y cortes duros.
2. **La escucha humana sigue siendo necesaria** para SFX de textura (rocas, roces) y para identificar instrumentos.
3. **La API queda para la línea de tiempo visual y verbal** y como generadora de hipótesis de audio que la medición o el oído confirman.
4. Con archivo local también podemos extraer fotogramas a cualquier fps (p. ej. 10 fps alrededor de cada corte) sin depender de YouTube.
5. Condición: solo con archivos que el usuario aporte. Esta sesión no descargó nada; el archivo lo colocó el usuario.

## 7. Hallazgo sobre CuriosaMente (este video), listo para contrastar con más videos

Diseño sonoro **mínimo y plano**: −24 LUFS, LRA 4 LU, cama atmosférica continua a solo ~2,4 dB bajo la voz, **2 golpes graves en todo el video** (los "guamazos", 2:06 y 2:09) + posible puntuación en 1:05, texturas discretas (rocas 0:12-0:16, piedra 0:51), y cierre rítmico a 120 bpm que sube 3 dB. Es un lenguaje sonoro de "no estorbar a la voz", opuesto al de los Shorts con SFX en cada corte. HIPÓTESIS: es rasgo del canal; se comprueba midiendo 3-4 videos más (necesita archivos).

---

## 8. Separación voz / atmósfera y prosodia del locutor (segunda pasada, tras la escucha del usuario)

Corrección aportada por el usuario (OBSERVACIÓN DIRECTA): el sonido de 1:05 existe, **se repite en 1:18 y es parte del ambiente** ("una atmósfera muy cómoda"), no un efecto puntual.

**Separación** (`stem_voz.wav`, `stem_atmosfera.wav`): compuerta espectral estacionaria (`noisereduce`) usando como perfil de ruido el tramo 0:59,5-1:02,8. Es una separación **aproximada**: la atmósfera es casi estacionaria y la voz no, pero hay fuga mutua (el stem de atmósfera queda a −30,3 dBFS y el de voz a −34,8 dBFS, lo que indica que parte de la voz se fue al stem de atmósfera). Sirve para análisis, no para producción. Para una separación limpia haría falta un modelo de separación de fuentes (p. ej. Demucs, ~1 GB de dependencias): pendiente de autorización.

MEDICIÓN sobre el stem de atmósfera: en 1:04-1:06 y 1:17-1:19 el nivel sube +6 dB sobre su contexto (−22 vs −29 dBFS): coincide con el oyente (evento de ambiente repetido). Los dos golpes de 2:06 y 2:09 también aparecen en este stem (+5 y +7 dB).

**Prosodia** (pyin sobre el stem de voz; `prosodia_pausas.json`, `separacion_prosodia.json`, `prosodia_f0.png`):

| Magnitud | Valor | Lectura |
|---|---|---|
| f0 mediana | 169 Hz (p10 128, p90 263) | Voz masculina media-aguda |
| Rango p10-p90 | **12,5 semitonos** | Entonación muy amplia (más de una octava en el 80 % central): locución expresiva, no neutra |
| ¿Una voz o dos? | f0 mediana 168,7 Hz en la primera mitad y 166,8 en la segunda; histograma unimodal | INFERENCIA: **un solo locutor** (compatible con el crédito "Voz: Javier Lacroix") |
| Velocidad | 793 sílabas aprox. / tiempo sonoro → **8,8 sílabas/s** sobre voz sonora; 175 ppm sobre el total | Rápido; la sensación de "fluidez" viene de pausas cortas y regulares, no de hablar lento |
| Pausas sin voz sonora ≥ 0,5 s (hasta 2:22) | 22 pausas; mediana 0,67 s; solo 6 superan 1 s | Casi todas entre oraciones (0,5-0,9 s). Las largas son **estructurales**: 1,23 s tras "trayectorias geodésicas" (1:23), 1,21 s antes de "Excepto Venus" (1:53), 1,39 s tras "respectivamente" (2:09), **1,45 s tras "¡Curiosamente!" (2:15)** y 1,95 s antes de "¡Y a suscribirte!" (2:22) |
| Pausa cómica tras "(Mira, qué a gusto)" | **No hay pausa**: el detector de f0 no encuentra silencio entre 0:58,5 y 1:03 | Lo que parecía pausa en la pasada 1 era **la acotación dicha más bajo**: nivel −29 dBFS (2,4 dB menos que la voz normal) y pendiente final de **−12,5 semitonos** (cae al grave). Es un "aparte" en voz baja, no un silencio |

Entonación por frase (pendiente del último 30 % de cada línea, en semitonos; ver tabla completa en `separacion_prosodia.json`):
- **Preguntas suben fuerte**: título 0:00 +10,7 st; "¿Y por qué todos los planetas giran?" 1:05 termina **cayendo −12,6** (pregunta enunciada como anuncio de sección, no como duda).
- **Chistes y acotaciones caen al grave y bajan el volumen**: "(Mira, qué a gusto)" −12,5 st; "se puso loco…" (1:56) −11,5 st; "…sendos guamazos" (2:02) −12,1 st. INFERENCIA: el humor se entrega *deadpan*, en descenso, en vez de con subida cómica.
- **Remates suben**: "pepino" 1:03 **+14,8 st** (el remate del chiste sube, el preámbulo baja); "¡Curiosamente!" 2:14 +8,3; "¡Y a suscribirte a nuestro canal!" se dice **11 semitonos por encima de la mediana** (la frase más aguda del video).
- Rango dentro de una sola frase: 10-25 semitonos; media ≈ 18 st. La voz "dibuja" cada oración.

**Qué aporta esto al proyecto** (INFERENCIA): la "fluidez" que percibe el oyente es medible y reproducible como especificación de locución: 170-180 ppm, pausas de 0,5-0,9 s entre oraciones y de 1,2-2 s en cambios de sección, rango de más de una octava, preguntas y remates en ascenso, acotaciones humorísticas en descenso y a menor volumen, cama sonora a −2,4 dB de la voz. Esto es exactamente lo que habría que exigir a un TTS o a un locutor para imitar el registro; los TTS actuales suelen fallar precisamente en los apartes en voz baja y en la amplitud del rango (HIPÓTESIS a probar en Etapa 4).

---

## 9. Separación real con Demucs (htdemucs, CPU) — CORRIGE §1 y §8

El usuario confirmó que la separación por compuerta espectral de §8 dejaba la voz audible en la atmósfera. Se instaló Demucs 4.1 (modelo `htdemucs` de Meta, gratuito, en el venv del scratchpad, 1,6 GB con torch CPU) y se separó `vocals` / `no_vocals` en ~1 min. Pistas: `stem_voz_demucs.wav`, `stem_atmosfera_demucs.wav` (las de §8 se eliminaron). Medidas: `stems_demucs_medidas.json`, gráfico `stems_demucs.png`.

**Calidad de la separación (MEDICIÓN):** correlación de envolventes voz/atmósfera en 0:03-0:58 = **−0,22** (sin fuga apreciable); la atmósfera queda con mediana **−53,5 dBFS** frente a la voz **−26,7 dBFS**. Pendiente: que el usuario la escuche y confirme.

### Corrección importante a §1
La afirmación "la cama está solo 2,4 dB por debajo de la voz" era **falsa**: el tramo 0:59,5-1:03 que usé como "hueco sin voz" no era un hueco, era la acotación "(Mira, qué a gusto)" dicha en voz baja. Con los stems limpios: **la atmósfera está ~27 dB por debajo de la voz** (−54 vs −27 dBFS de media; LUFS integrados de los stems −20,9 y −21,8 no son comparables porque la atmósfera incluye el cierre musical y los golpes). La mezcla es "suave" por la compresión (LRA 4,1 LU) y por una cama muy discreta, no por una cama alta.

### Eventos en la pista de atmósfera (MEDICIÓN; salto sobre la mediana móvil de ±5 s)

| Tiempo | Salto | Qué es (contraste con oído/guion) |
|---|---|---|
| 0:00,3-0:02,7 | +17 a +30 dB | **Sonido de apertura** bajo el título (no preguntado al oyente; la API no lo listó) |
| **0:12,1-0:16,4** | **+25 a +30 dB** | **Rocas juntándose** — OBSERVACIÓN DIRECTA del oyente; ahora también medido (antes no era separable) |
| 0:22,2 / 0:29,6 | +6 dB | Pequeños; la API los llamó "destello" y "goteo", el oyente no oyó nada: por debajo del umbral de atención |
| 0:40,0-0:43,7 | +12 a +22 dB | Durante "ajuste isostático… las montañas tengan un límite" — **evento no listado por nadie**; a escuchar |
| **0:51,5** | **+21,5 dB** | **Piedra rodando** — OBSERVACIÓN DIRECTA del oyente (0:51), medido |
| 1:04-1:06 / 1:17-1:19 | +4 / +5,6 dB | Evento suave y repetido del **ambiente** — OBSERVACIÓN DIRECTA del oyente; medido como leve |
| 1:57,1 | +11,7 dB | "Urano, que se puso loco" — a escuchar |
| 2:04,3-2:05,0 | +7 a +9 dB | Preámbulo de los golpes |
| **2:06,3 / 2:09,0** | **+50 / +49 dB** (pico −15 dBFS) | Los dos "guamazos": **los sonidos más fuertes del video**, 12 dB por encima de la voz media. El oyente los percibió como "bounce suave" porque son breves |
| 2:16,5-2:17,3 | +17 / +12 dB | Golpe de marca con "¡Curiosamente!" |
| 2:22-2:32 | — | Cierre musical a **120 bpm** (confirmado sobre el stem) |
| 0:08-0:10 (API) | +2,9 dB | **Nada** (API equivocada, confirmado por tercera vía) |
| 1:27 (API) | +0,6 dB | **Nada** |

Carácter de la atmósfera 0:05-2:20 (MEDICIÓN): centroide espectral ~2,7 kHz, planitud 0,002 (muy tonal, no ruido), nivel −54 dBFS. El estimador de tempo devuelve 123 bpm con fuerza de pulso 0,53, pero puede deberse a los eventos aislados; el oyente no percibe ritmo: DESCONOCIDO si hay pulso real.

### Voz limpia (MEDICIÓN)
- f0 mediana **168 Hz**, p10-p90 127-262 Hz, rango **12,6 semitonos** (igual que en §8: la prosodia no dependía de la separación).
- La acotación "(Mira, qué a gusto)" está a **−29,6 dBFS** frente a −26,0 de la voz normal: **3,6 dB más baja**, confirmado sobre voz limpia.
- Pausas: el stem de voz nunca cae por debajo de −45 dBFS durante ≥0,3 s antes de 2:21 (suelo p10 = −43,5 dBFS: cola de sala/respiración que Demucs asigna a la voz). Por tanto las pausas se siguen midiendo por **ausencia de sonoridad (f0)**, §8: 22 pausas ≥0,5 s, mediana 0,67 s, 6 mayores de 1 s, máxima 1,95 s. INFERENCIA: el locutor no deja silencios largos; el ritmo lo marcan micro-pausas de 0,5-0,9 s.

### Qué cambia en las conclusiones
1. El diseño sonoro de este video **no es tan "plano" como decía §7**: hay una cama casi inaudible (−54 dBFS), 6-8 efectos diegéticos claros (apertura, rocas, 0:40, piedra, Urano, dos golpes, sting de marca) y un cierre musical. Lo que sí se mantiene: **ningún efecto en los cortes "cómicos" que la API esperaba** (cubo, pepino, patinador): los SFX acompañan **procesos físicos** (rocas, piedra, impactos), no chistes verbales. HIPÓTESIS para el canal: el sonido ilustra la física, el humor va solo en la voz.
2. Los dos golpes de 2:06/2:09 son el clímax sonoro del video (+50 dB sobre la cama, 12 dB sobre la voz).
3. Método: **Demucs + ffmpeg + escucha** resuelve SFX, cama y mezcla; la API solo sirve para imagen y guion.
