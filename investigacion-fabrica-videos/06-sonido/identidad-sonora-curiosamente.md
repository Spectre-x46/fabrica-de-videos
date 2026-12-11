# Identidad sonora de CuriosaMente: la cama musical bajo la voz

Fecha: 2026-10-13. Encargo del usuario: entender la **cama musical atmosférica que acompaña continuamente al narrador** (no el ruido ambiente ni los SFX), su carácter musical, su relación con la narración, su continuidad entre 2018 y 2026, y su función, para derivar una guía de dirección musical propia (`guia-direccion-musical.md`). Vocabulario de referencia: *underscore*, *music bed*, *ambient underscore*, *cinematic ambient*, *neoclassical* (definidos con fuentes en `conceptos-underscore-y-mezcla-bajo-voz.md`).

Etiquetas: **MEDICIÓN** (número calculado sobre la señal; reproducible con `herramientas/analizar_musica.py` y `relacion_voz_musica_fina.py`), **HECHO VERIFICADO** (documento o metadato), **ESCUCHA DEL USUARIO**, **ESCUCHA DE MODELO** (Gemini 3.8 Flash describiendo extractos de audio por la API; es una inferencia de un oyente artificial, no una verificación; dos pasadas con extractos distintos para ver qué es estable), **INFERENCIA**, **HIPÓTESIS**, **DESCONOCIDO**.

Material: dos archivos locales aportados por el usuario (Planetas, ≈2018, 2:36; La Cristiada, 2026-10-11, 13:31), separados en voz / resto con Demucs `htdemucs`; la mezcla original se usa como control de la separación. Datos: `06-sonido/datos/{planetas,cristiada}/musica_medidas.json`, `relacion_fina.json`, `musica.png`; comparación `datos/comparacion_musical.json`, `datos/similitud_croma_planetas_vs_cristiada.png`; escuchas de modelo `datos/gemini/descripcion_musical_{1,2_retest}.json`.

Advertencia metodológica que pidió el usuario: la separación introduce artefactos (el propio modelo reporta "voz fantasma" filtrada y "burbujeo" en los stems). Por eso ningún instrumento se afirma a partir de los stems; los niveles se verificaron en la mezcla original (en las pausas de voz, mezcla − stem = −0,1 / +0,2 dB: el stem no inventa nivel) y los extractos de mezcla original se dieron también al modelo.

## 1. Resumen en seis líneas

1. La música es **original y de autores fijos**: 270 de 286 descripciones (2021-2026) la acreditan; desde 2025 "Galo Ortiz, basado en Mary Camarena y Jorge Verdín", antes "Miguel Solís, Mary Camarena y Jorge Verdín", y el Ep1 (2014-15) ya acreditaba a Camarena y Verdín. HECHO VERIFICADO. Es la explicación más económica de la continuidad que el usuario percibe.
2. **No es la misma música ni la misma instrumentación** en 2018 y 2026 (MEDICIÓN + ESCUCHA DE MODELO), salvo el **cierre**, que sí comparte material (MEDICIÓN).
3. Lo que sí es idéntico es **el lugar de la música en la mezcla**: muy grave (deja casi vacío el rango 2-5 kHz donde vive la inteligibilidad de la voz), a nivel fijo por bloques, **sin ducking** que reaccione a la voz, continua a través de los cortes de imagen, y con la voz entrando a 0,1 s del inicio. MEDICIÓN.
4. El carácter cambia con el tema: Planetas es un patrón **arpegiado luminoso con pulso (~120 bpm) sobre un colchón**, casi inaudible (−53 dBFS, 27 dB bajo la voz); la Cristiada alterna **punteado melancólico en menor** y **dron grave sin pulso**, 14 dB bajo la voz. MEDICIÓN + ESCUCHA DE MODELO.
5. Hay un parentesco tonal: en ambos dominan las clases de altura C, E, G, B (Do mayor / Mi menor, relativos); correlación de perfiles 0,79. HIPÓTESIS: mismo "mundo armónico" de la casa compositora.
6. Función (INFERENCIA): la cama ocupa el registro que la voz no usa, no compite por atención (nivel fijo, armonía casi estática), marca bloques narrativos por silencio o subida, y el cierre rítmico actúa como sello. Eso es lo que hace que "abrace" a la voz sin taparla.

## 2. Quién hace la música (HECHO VERIFICADO, descripciones de los videos)

Fuente: campo `description` de 286 videos (2021-11 a 2026-10) extraídos con yt-dlp (`02-canales/inventario/curiosamente_videos_full_PARCIAL.jsonl`) y los créditos en pantalla de Ep1 (ficha CM-5).

| Período | Crédito literal en la descripción | Videos |
|---|---|---|
| 2014-15 (Ep1, créditos en pantalla) | Música: Maricarmen Camarena & Jorge Verdín | 1 |
| 2021-2024 | "Música: Miguel Solís, Mary Camarena y Jorge Verdín" | 173 (+15 en 2025) |
| 2025-2026 | "Música: Galo Ortiz, basado en Mary Camarena y Jorge Verdín" | 78 (todos los de 2026: 43/43) |
| Varios | sin crédito de música | 17 |
| 1 video (Déjà Vu, 2025-12) | "Música adicional: ... Kevin MacLeod" (biblioteca) | 1 |

Lectura: el canal ha tenido **música propia desde el primer episodio** y el relevo de compositor (Ortiz) se hace "basado en" los autores originales. INFERENCIA fuerte: existe un **material temático de la casa** que se reorquesta; eso produce continuidad de identidad sin repetir piezas. DESCONOCIDO: si cada video recibe una pieza nueva, si hay una biblioteca interna de cues, y quién compuso exactamente la cama de Planetas (video de 2018, fuera del tramo con descripciones extraídas).

Dato lateral: el canal publicó "¿Oír música ayuda a estudiar mejor?" (2025-08, 158 k vistas) y anuncia "Hemos compuesto un tema musical que puede acompañar tus estudios". HECHO. El equipo piensa explícitamente la música como acompañamiento de la atención.

## 3. Carácter musical de cada cama

### 3.1 Planetas (≈2018)

| Dimensión | MEDICIÓN (stem, hasta el fin de la voz) | Lectura |
|---|---|---|
| Nivel | −53 dBFS mediana (1 s); 27 dB bajo la voz | Casi inaudible como "música"; se percibe como atmósfera |
| Registro | centroide 478 Hz; el 85 % de la energía está por debajo de 673 Hz; sub <120 Hz 27 %, 120-300 Hz 23 %, 300 Hz-2 kHz 38 %, **2-5 kHz 2,4 %**, >5 kHz 9 % | Cama grave que deja libre la zona de inteligibilidad de la voz |
| Textura | 71 % energía armónica / 29 % transitoria (HPSS) | Colchón + ataques (notas punteadas y SFX) |
| Armonía | clases dominantes C, E, G, B; tonalidad estimada **Do mayor** (r 0,80; segunda Mi menor 0,76); estabilidad del croma 0,97; **0,8 cambios armónicos/min** (0:02 y 0:56) | Armonía casi estática: un acorde-mundo (Cmaj7 / Em) que apenas se mueve |
| Movimiento | 55 ataques de nota/min; notas cortas (mediana 0,21 s, p90 0,56 s, máx 2,4 s); tempo estimado 117-123 bpm en tres cálculos; fuerza de pulso 0,51 | **Patrón arpegiado/punteado continuo**, no un pad estático |
| Dinámica | p10-p90 de 21 dB (incluye SFX); variación lenta 7,8 dB: bajada de ~10 dB entre 1:50 y 2:12 (antes del clímax de golpes 2:06/2:09) y salto a otro cue a −27 dBFS en 2:24 | Plana durante la exposición; un solo movimiento de bloque |

ESCUCHA DE MODELO (dos pasadas, tres extractos: 0:30-1:30 stem, 0:00-0:30 mezcla, 1:30-2:05 stem): **estable** en "arpegio/patrón rítmico continuo a ~115-118 bpm" + "capa sostenida" + "bajo grave", sensación "curioso, didáctico, reflexivo, espacial", reverb corta-media. **Inestable** en instrumentación (pasada 1: cuerdas pizzicato, guitarra acústica, glockenspiel, percusión tipo reloj, modo mayor; pasada 2: pad y arpegio de sintetizador, sub-bass, modo menor/dórico). Conclusión: la **instrumentación es DESCONOCIDA** (acústica punteada o sintética); el patrón arpegiado con pulso es INFERENCIA fundamentada (dos fuentes independientes: medición de ataques/tempo y escucha de modelo).

ESCUCHA DEL USUARIO: "ambiente suena todo el video, como una atmósfera, muy ligera, como algo de música", "muy cómoda". Es compatible: a −53 dBFS y filtrada en graves, una secuencia arpegiada se percibe como textura. **Verificado por el usuario (ESCUCHA DEL USUARIO, 2026-10-13):** en el stem de atmósfera, entre 0:30 y 1:00 "hay sonidos como de pulsaciones". El patrón arpegiado con pulso pasa de inferencia a observación directa; en la mezcla, a −53 dBFS, se percibe como atmósfera.

### 3.2 La Cristiada (2026)

| Dimensión | MEDICIÓN | Lectura |
|---|---|---|
| Nivel | −35 dBFS mediana; 14 dB bajo la voz | Presente, claramente audible como música |
| Registro | centroide **193 Hz**; 85 % de la energía por debajo de 237 Hz; sub <120 Hz 55 %, 120-300 Hz 30 %, 300 Hz-2 kHz 11 %, **2-5 kHz 2,9 %**, >5 kHz 1 % | Aún más grave: cuerdas graves/dron; la voz (f0 168 Hz, formantes >500 Hz) queda encima sin solaparse |
| Textura | 97 % armónica / 3 % transitoria | Casi todo sostenido |
| Armonía | tonalidad estimada **Mi menor** (r 0,75); por tercios: Mi mayor / Do mayor / Do menor; estabilidad 0,94; **5,1 cambios armónicos/min**, concentrados en 0:18-2:22, 3:28-5:08 y sobre todo en los últimos 2,5 min (10:50-13:15) | Progresiones lentas por secciones; el final es la parte más activa armónicamente |
| Movimiento | 47 ataques/min en promedio, pero **por tramos**: 55-81/30 s en 0:30-2:30, 0-10/30 s en 4:30-8:00, 25-36/30 s en 9:00-13:00; notas sostenidas hasta 9 s; tempo estimado 112 bpm (fuerza 0,57), que el modelo oye como ~72 bpm en los tramos punteados y "sin pulso" en los tramos de dron | Dos modos: **punteado** (guitarra/chelo según el modelo) y **dron** |
| Dinámica | p10-p90 16 dB; variación lenta 5 dB; bloques: título sube a −22 dBFS (0:20-0:30), exposición −30/−36, **bloque de la Constitución baja a −48/−53 (3:00-3:40)**, 7:20-7:40 baja, reflexión final −31/−33 | Edición musical por bloques narrativos |

ESCUCHA DE MODELO (cuatro extractos: 1:00-2:00, 11:40-12:40, 4:30-5:30, 2:55-3:45): en 1:00-2:00 y 11:40-12:40 "guitarra acústica punteada + violonchelo/cuerdas frotadas, modo menor, progresión lenta, ~72 bpm, reverb media-larga, melancólico, solemne, reflexivo"; en 4:30-5:30 y 2:55-3:45 "cuerdas graves frotadas, dron/sub, campana o metal resonante lejano, sin pulso, estática, sombría, tensa" y "percusión tipo reloj a partir de 3:29". Las dos pasadas coinciden entre sí y con los tramos de ataques medidos. Instrumentación: INFERENCIA de modelo (guitarra, chelo, campana), no verificada por oído humano. El modelo encuadra este video en "neoclassical / folk ambient underscore" y "dark neoclassical ambient".

### 3.3 Cierre (ambos videos)

MEDICIÓN: tras la última palabra, Planetas salta **+28 dB en menos de 0,1 s** a un cue distinto (−27 dBFS, ~118 bpm); la Cristiada mantiene la cama (−32 → −34 dBFS), hay una campana (modelo) y a los ~11 s entra el mismo tipo de cue (136-140 bpm, −31 dBFS). Similitud de las dos colas por DTW sobre MFCC+croma: **0,139 frente a un control de 0,259-0,298** (cola de Planetas contra tramos aleatorios del cuerpo de la Cristiada): comparten material. ESCUCHA DE MODELO: "mismo jingle funk/rock con metales, bajo eléctrico, batería" en los dos. Conclusión: **la música de cierre es la misma (o la misma familia) ocho años después**: INFERENCIA fuerte.

## 4. Relación con la narración (evidencia, no suposición)

| Pregunta del usuario | Planetas 2018 | Cristiada 2026 | Etiqueta |
|---|---|---|---|
| ¿Se atenúa cuando habla el narrador (ducking)? | Correlación voz-música por ventanas de 15 s a 50 ms: mediana **−0,24** (29 % de ventanas < −0,3); a 1 s: −0,15. La música está 3 dB más baja bajo la voz fuerte que bajo la voz suave (−54,9 vs −52,0 dBFS) | Mediana **−0,04** a 50 ms y **+0,02** a 1 s; 0 % de ventanas < −0,3. Música bajo voz fuerte = bajo voz suave (−35,9 vs −36,3) | 2026: **no hay ducking**. 2018: efecto leve, compatible con la compresión del bus (LRA 4,1 LU) más que con un sidechain. INFERENCIA |
| ¿Permanece constante? | Sí durante la exposición (−52/−55); una bajada de bloque de 10 dB en 1:50-2:12 | Constante dentro de cada bloque; 4 movimientos de bloque en 13 min (título ↑, Constitución ↓, 7:20 ↓, final ↑) | MEDICIÓN |
| ¿Sube en las pausas? | Única pausa larga detectada: +18 dB (es el cambio a la cola) | 8 pausas ≥0,4 s: mediana +7,7 dB pero muy dispersas (p25 −1,4, p75 +11,2); las subidas grandes coinciden con la tarjeta de título (pausa de 2 s con la música a −22) | Las "subidas" son **edición por bloques en momentos sin voz**, no un automatismo. INFERENCIA |
| ¿Continúa entre escenas / cortes? | Sin cortes detectables | 61 cortes: continuidad del croma a través del corte **0,95 vs 0,93 en instantes aleatorios**: la música no cambia con el corte de imagen. El nivel musical salta >3 dB en el 46 % de los cortes (sin control; muchos cambios de bloque coinciden con cortes) | La música es **independiente del montaje**; se edita por bloques narrativos, no por plano. INFERENCIA |
| ¿Se modifica en los momentos dramáticos? | Baja 10 dB antes de los golpes 2:06/2:09 (deja espacio al clímax de SFX) | Baja 15-20 dB bajo el bloque de los artículos de la Constitución (texto en pantalla + SFX de iconos); sube en el título; los últimos 2,5 min (reflexión) son el tramo más activo armónicamente | **Sí, por sustracción**: en los momentos de peso la música se retira o se mueve, no sube de volumen. INFERENCIA |
| ¿Desaparece en pasajes? | No del todo (mínimo −63 dBFS) | Casi (−53 dBFS en 3:00-3:40, 7:20-7:40) | MEDICIÓN |
| ¿Los SFX rompen la cama? | SFX cortos de +8 a +50 dB sobre la cama; la cama no se mueve con ellos | 99 eventos; su pico coincide con un corte de imagen en el 72 % de los casos, pero también en el 71 % de instantes aleatorios: **los SFX no van con los cortes**, van con los objetos animados | MEDICIÓN |
| ¿Cómo entra? | Música desde 0:00, voz a 0,1 s | Igual | No hay introducción musical: la voz manda desde el primer segundo. MEDICIÓN |
| ¿Reacciona al humor? | 0,8 cambios armónicos/min y nivel plano: la música **no comenta** los chistes (cubo, pepino, patinador) | Sin chistes | INFERENCIA |

## 5. Comparación entre épocas: ¿misma estética o similitud subjetiva?

| Nivel de comparación | Resultado | Etiqueta |
|---|---|---|
| Misma pieza / reutilización literal (cuerpo) | Matriz de similitud de croma por segmentos de 4 s: sin diagonal; mejor diagonal de 16 s 0,981 frente a 0,964 del control barajado (diferencia no concluyente, el croma de camas graves es parecido en todas partes). Modelo: "no, dos bandas sonoras distintas". | **No hay evidencia** de reutilización. INFERENCIA |
| Misma pieza de cierre | DTW 0,139 vs control ≥0,259; modelo: mismo jingle | **Sí** (INFERENCIA fuerte) |
| Misma instrumentación | Timbre distinto: centroide 478 vs 193 Hz; distancia MFCC (sin energía) 54; modelo: pizzicato/sinte+arpegio vs guitarra+chelo+dron | **No**, salvo la estructura en capas: una capa punteada/arpegiada + una capa sostenida + graves. INFERENCIA |
| Mismos procedimientos de mezcla | Cama grave (2-5 kHz = 2,4 % y 2,9 % de la energía), nivel fijo sin ducking, continuidad a través de cortes, edición por bloques, voz desde 0,1 s, mezcla comprimida, mismo cierre | **Sí, en todo** | MEDICIÓN |
| Misma "identidad emocional" | Modelo: "curioso, didáctico, reflexivo, espacial" vs "melancólico, solemne, sombrío, tenso". Usuario: "cómoda" en ambos. Perfil tonal C/E/G/B dominante en ambos (r 0,79) | Afecto distinto (se adapta al tema), **comodidad y mundo tonal parecidos** | ESCUCHA + HIPÓTESIS |
| Nivel respecto de la voz | 27 dB → 14 dB | La cama se acercó 13 dB a la voz en 8 años | MEDICIÓN |

Respuesta a la pregunta del usuario ("¿comparten estética o es subjetivo?"): lo que oye es real, pero **no es la música: es el sistema**. Misma casa compositora (créditos), misma posición espectral (grave, fuera de la voz), misma política de nivel (fijo, sin reaccionar), misma continuidad entre planos, mismo cierre, y un mundo tonal cercano. La parte "subjetiva" es la instrumentación y el afecto, que sí cambian con el tema.

Sobre la referencia *Transmission* (Esther Abrami): según la prensa es violín solista + orquesta sinfónica (Sony Classical, 2025), con una apertura "light and airy, nostalgic" de violín y piano (ver conceptos §Tarea 3). La cama de CuriosaMente no tiene melodía solista ni orquesta (ESCUCHA DE MODELO, dos pasadas), así que el parecido que oye el usuario está en la **sensación** (calma, sostén, nostalgia, reverb) y no en la instrumentación. Registrado como ESCUCHA DEL USUARIO; no comparado acústicamente (no hay archivo de la pieza).

## 6. Por qué esa cama hace agradable escuchar al narrador (INFERENCIA fundamentada)

1. **No compite por el espectro.** La voz de Lacroix tiene f0 ≈ 168 Hz y su inteligibilidad vive en 1-4 kHz; la cama pone 97-98 % de su energía fuera de 2-5 kHz y el 85 % por debajo de 700 Hz (2018) o 240 Hz (2026). Es la misma razón por la que un bajo "abraza" a una voz sin taparla. Las guías de mezcla (conceptos §Tarea 2) recomiendan exactamente eso: cortar en la música 800 Hz-3 kHz antes que bajar el volumen.
2. **No compite por la atención.** Nivel fijo (sin ducking) y armonía casi estática (0,8 cambios/min en 2018) significan que la música nunca "pide" que la escuchen; cumple la definición de Eno de ambient ("tan ignorable como interesante"). El ducking, al contrario, hace audible la música como algo que se mueve.
3. **Da un lugar y un tiempo.** El pulso suave (≈120 bpm en 2018 bajo 176 palabras/min; ≈72 bpm percibidos en 2026 bajo 145 ppm) y la continuidad a través de los cortes convierten una sucesión de planos e infografías en un solo espacio. HIPÓTESIS: el pulso de la cama y el ritmo de locución se eligen juntos (rápido/luminoso para ciencia ligera, lento/grave para historia trágica).
4. **Puntúa por sustracción.** Los momentos de peso se marcan retirando la música (bloque de la Constitución, antes de los golpes de Planetas) o moviéndola de bloque (título, reflexión final), no subiéndola. La ausencia se nota más que la presencia y no roba protagonismo.
5. **Los SFX viven en otra capa.** Son cortos, medios/agudos y sincronizados con objetos animados, no con cortes ni con chistes; la cama grave y sostenida no se interrumpe. Por eso 99 efectos en 13 min no rompen la atmósfera.
6. **El cierre es la única "canción".** El contraste (+28 dB, metales, 120-140 bpm) funciona como recompensa y sello de marca; que sea el mismo material ocho años después es la pieza más literal de la identidad.
7. **Coste pedagógico.** La literatura (conceptos §Tarea 5) dice que la música bajo narración puede perjudicar retención y transferencia, sobre todo con letra, fuerte o con melodía prominente. La cama de 2018 (−27 dB) cumple incluso la norma de accesibilidad WCAG (≥20 dB bajo la voz); la de 2026 (−14 dB) está en el rango profesional habitual (12-20 dB) pero por encima de WCAG. DESCONOCIDO: el efecto real sobre el aprendizaje de los espectadores del canal.

## 7. Lo que no sabemos (DESCONOCIDO) y cómo saberlo

- Instrumentación real de ambas camas (modelo inestable en 2018; no verificado en 2026). Cómo saberlo: escucha humana de los stems con una lista cerrada (cuerdas pizzicato / guitarra / sinte / piano / chelo / campana).
- Si cada video tiene música nueva o hay biblioteca interna; qué significa exactamente "basado en".
- Reverb, panorama y espacio estéreo (medido en mono).
- Efecto sobre aprendizaje y retención del público.
- Generalidad: solo 2 videos. Hipótesis H6 revisada (en `04-narrativa/patrones-e-hipotesis-iniciales.md` §12) a contrastar con 3-4 archivos más, idealmente uno de 2021-2024 (era Solís) y otro de 2025 (Ortiz).

**Actualización (2026-10-13, comparación con 6 canales, `comparacion-sonora-entre-canales.md`):** el procedimiento de mezcla descrito aquí (cama grave, fija, sin ducking, 2-5 kHz vacío) es compartido por TED-Ed, Kurzgesagt, OverSimplified, Academia Play y QuantumFracture. Lo específico de CuriosaMente es el material musical y su continuidad (autores fijos, mismo cierre), no la mezcla.
