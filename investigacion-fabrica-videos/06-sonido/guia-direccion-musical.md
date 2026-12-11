# Guía de dirección musical para la productora (borrador 1, 2026-10-13)

> **Cómo usar esta guía (nota del cierre de la Etapa 2):** las cifras y reglas de esta guía describen lo que hacen CuriosaMente y otros canales, medido de forma aproximada sobre audio separado con Demucs. Son **referencias de partida y hipótesis**, no requisitos: nuestro canal puede usar otra mezcla, otro tipo de música o ninguna cama, y nada aquí demuestra que estas decisiones causen más audiencia.

Propósito: traducir los **principios** observados en CuriosaMente (`identidad-sonora-curiosamente.md`) y en la literatura de mezcla y pedagogía (`conceptos-underscore-y-mezcla-bajo-voz.md`) en reglas para construir una identidad sonora propia. No se copia el sonido del canal: no se reproducen sus melodías, arreglos ni cues (son obra original acreditada de Mary Camarena, Jorge Verdín, Miguel Solís y Galo Ortiz). Lo que se toma son decisiones de **función, registro, nivel y continuidad**, que no son protegibles y son comunes a todo underscore.

Estado de la evidencia: basada en 2 videos medidos, 2 escuchas de modelo, 1 escucha humana y fuentes secundarias. Cada regla indica de dónde sale. Las cifras son **objetivos de partida** para medir en nuestros propios renders con `herramientas/analizar_musica.py`; se ajustarán cuando haya más muestra.

## 1. Qué sensaciones buscamos transmitir

Objetivo central (de la función observada): **compañía sin protagonismo**. El espectador debe sentir que el narrador está en un lugar cómodo y continuo, y no debe poder tararear la música al terminar.

Paleta de afectos por tipo de contenido (INFERENCIA a partir de los dos videos + escucha de modelo):

| Modo | Para | Sensación buscada | Referencias de vocabulario (inglés, para bibliotecas/generadores) |
|---|---|---|---|
| **Curioso-luminoso** | ciencia, naturaleza, "cómo funciona", humor | curiosidad, ligereza, asombro tranquilo, pulso amable | curious, playful, light, wonder, gentle pulse, plucked, arpeggiated, major/lydian, warm |
| **Reflexivo-grave** | historia, biografías, conflicto, pérdida | solemnidad, melancolía contenida, respeto | reflective, somber, melancholic, chamber, low strings, fingerpicked guitar, minor/modal, slow |
| **Tenso-suspendido** | peligro, dilema, cifras duras, texto en pantalla | tensión sin alarma, suspensión | drone, sustained, dark pad, sparse, static harmony, no pulse, distant bell |
| **Cierre-celebración** | últimos 10-15 s, marca | energía, resolución, sello | upbeat, brass stab, 120-140 bpm, sting, logo, funk/rock, short |

Lo que **no** buscamos: épica, "cinematic trailer", melodía de violín o piano protagonista (compite con la voz; ver conceptos §1.5), beats de hip-hop/lo-fi marcados, canciones con letra.

## 2. Qué tipo de cama musical genera esas sensaciones (especificación)

Estructura en tres capas, común a los dos videos medidos (INFERENCIA):

1. **Capa de sostén** (pad, cuerdas graves, dron): notas largas (2-9 s), armonía casi estática.
2. **Capa de movimiento** (arpegio, punteado, ostinato): notas cortas (0,2-0,6 s), repetitivas, sin melodía memorable; opcional en el modo tenso.
3. **Graves** (bajo/sub) que dan cuerpo sin subir de ~150 Hz.

Parámetros medibles (objetivos de partida; entre paréntesis lo medido en CuriosaMente):

| Parámetro | Objetivo | Medido |
|---|---|---|
| Registro espectral de la cama | ≥ 80 % de la energía bajo 700 Hz; **< 5 % en 2-5 kHz**; poco por encima de 5 kHz | 85 % < 673 Hz / 2,4 % (2018); 85 % < 237 Hz / 2,9 % (2026) |
| Estabilidad armónica (coseno de croma entre ventanas de 2 s) | ≥ 0,93 | 0,97 y 0,94 |
| Cambios armónicos | 1-5 por minuto; un solo "acorde-mundo" por bloque en modo curioso | 0,8/min y 5,1/min |
| Tempo | modo curioso 110-125 bpm con ataques suaves; reflexivo 60-80 bpm; tenso sin pulso | ~120 (2018); ~72 y sin pulso (2026, por tramos) |
| Tonalidad | diatónica; mayor o relativo menor; evitar modulaciones dentro de un bloque | Do mayor / Mi menor |
| Proporción armónico/transitorio (HPSS) | ≥ 70 % armónico | 71 % y 97 % |
| Duración de notas de la capa de sostén | p90 ≥ 0,8 s, máximos de varios segundos | hasta 2,4 s y 9 s |
| Melodía | ninguna línea cantable en 300 Hz-3 kHz; motivos de 2-4 notas como máximo | modelo: "motivo breve" / "ninguno" |
| Espacio | reverb media; estéreo ancho en la cama, voz seca y central | modelo: reverb corta-media (2018), media-larga (2026) |
| Instrumentación sugerida | pizzicato de cuerdas o plucks de sinte suaves, guitarra punteada, chelo/violas, pads cálidos, campana lejana; **sin batería** salvo en el cierre | DESCONOCIDA con certeza (ver identidad §7) |

## 3. Cómo debe interactuar con el narrador

Reglas (MEDICIÓN en CuriosaMente + guías de mezcla):

1. **Nivel fijo por bloque, sin ducking automático.** La cama no reacciona a cada frase. Objetivo: correlación voz-música por ventanas ≈ 0 (|r| < 0,15). Lo medido en 2026: −0,04. Razón: el ducking hace audible la música como movimiento; la cama invisible es la que no se mueve.
2. **Distancia voz-cama**: entre **−16 y −22 dB** (RMS de la cama bajo la voz hablando). CuriosaMente usa −27 (2018) y −14 (2026); el consenso profesional es 15-20 dB y la accesibilidad WCAG pide ≥ 20. Empezar en −18 y decidir por escucha.
3. **Carving espectral antes que volumen**: si la voz se enturbia, cortar 3-6 dB en la cama entre 800 Hz y 3 kHz (fuente: Vidpros/QSC en conceptos §2.4), no bajarla entera.
4. **La voz entra primero**: música desde 0:00 pero voz a < 0,5 s. Nada de intro musical.
5. **Compresión de bus suave** (LRA objetivo 3-5 LU) para que voz y cama queden "pegadas"; sonoridad de entrega −16 a −14 LUFS integrada, picos < −1 dBTP (YouTube normaliza hacia abajo; conceptos §2.2).
6. **Voz**: un solo locutor por canal (identidad vocal = la pieza más reconocible de CuriosaMente: f0 idéntico ocho años después); ritmo adaptado al tema (176 ppm ciencia ligera, 145 ppm historia); acotaciones cómicas dichas más bajo, no con SFX.

## 4. Cómo introducir efectos sin romper la atmósfera

1. Los SFX acompañan **objetos que se mueven o aparecen** (caída, giro, iconos, cifras), no los chistes verbales ni los cortes de imagen (MEDICIÓN: en la Cristiada el 72 % de los picos de SFX coinciden con cortes, igual que el 71 % de instantes aleatorios).
2. Cortos (< 0,5 s), en registro medio/agudo (fuera de la cama grave), **+8 a +15 dB sobre la cama** en uso normal y hasta el nivel de la voz solo en 1-2 clímax por video (Planetas: +50 dB en los dos golpes).
3. La cama **no se mueve** cuando entra un SFX. Si un pasaje va a tener muchos SFX (infografía densa), bajar la cama 15-20 dB durante todo el bloque, como hace la Cristiada en 3:00-3:40, en vez de esquivar efecto por efecto.
4. Densidad de referencia: 7-13 eventos/min en total, en ráfagas sobre infografías y casi nada sobre fotos o reflexión.
5. Un **sting de marca** fijo (logo) y un **cierre** fijo: es lo único literalmente repetido entre videos en CuriosaMente.

## 5. Cómo mantener continuidad entre escenas

1. La cama es **independiente del montaje**: no cambiar música en cada plano ni en cada corte (MEDICIÓN: continuidad de croma en cortes igual al control).
2. Cambiar de cue solo en **cambios de bloque narrativo** (introducción, cada sección del guion, reflexión final), y hacerlo coincidir con un corte de imagen y, si se puede, con una pausa de la voz (en la Cristiada el único silencio largo del narrador es la tarjeta de título y ahí la música sube).
3. Las transiciones de cue por **fundido cruzado de 1-3 s** dentro del mismo mundo tonal; el salto brusco se reserva al cierre.
4. Un video de 5-10 min necesita 2-4 cues de cama + sting + cierre. Si se usan loops, que sean ≥ 60 s y sin melodía para que el bucle no se note (conceptos §1.3).
5. Mismo mundo tonal entre cues de un video (p. ej. Do mayor / Mi menor) para que las transiciones sean invisibles.

## 6. Cómo variar el acompañamiento según el tema

| Tema del currículo | Modo | Pulso | Capa de movimiento | Nivel bajo voz |
|---|---|---|---|---|
| Ciencias naturales, matemáticas, tecnología | curioso-luminoso | 110-125 bpm, suave | arpegio/pizzicato | −18 a −22 dB |
| Historia, ciencias sociales, biografías | reflexivo-grave | 60-80 bpm o sin pulso | guitarra punteada / chelo | −16 a −20 dB |
| Conflictos, cifras duras, texto legal en pantalla | tenso-suspendido | sin pulso | ninguna (solo dron) | −20 a −25 dB o silencio |
| Lenguaje, artes, humor | curioso-luminoso con más aire | 100-120 bpm | plucks ligeros | −18 a −22 dB |
| Cierre (todos) | celebración | 120-140 bpm | completa, con batería y metales | protagonista (−6 a −10 dB bajo el nivel de voz anterior) |

La locución se ajusta en la misma dirección (rápida y con remates agudos en el modo curioso; lenta y descendente en el grave). HIPÓTESIS H7.

## 7. Errores que debemos evitar (con la evidencia que los sustenta)

1. **Música con melodía protagonista o letra** bajo la voz: compite por atención y perjudica el aprendizaje (Moreno & Mayer 2000; Lehmann & Seufert 2017).
2. **Ducking agresivo** (bajar 15-24 dB en cada frase): hace que la música "respire" con el narrador y se vuelva audible como movimiento; CuriosaMente no lo usa.
3. **Cama con energía en 1-4 kHz** (pianos brillantes, violines agudos, hi-hats): tapa consonantes. Objetivo < 5 % de energía en 2-5 kHz.
4. **Cambiar de música en cada corte** o cada 20-30 s: rompe el "lugar". La cama es por bloque.
5. **SFX cómicos en los chistes** (boing, trombón): CuriosaMente no los usa; el humor va en la voz y en la imagen literal.
6. **Cama demasiado presente** (< 12 dB bajo la voz) en contenido denso: perjudica inteligibilidad y accesibilidad.
7. **Intro musical antes de la voz**: los referentes entran con la voz en el primer segundo.
8. **Copiar cues o temas de CuriosaMente**: son obra original acreditada. Se compone o se licencia música propia; si se usa biblioteca, licencia comercial con cobertura de YouTube y sin Content ID conflictivo.
9. **Masterizar demasiado fuerte o demasiado bajo**: −14 a −16 LUFS integrada; YouTube solo normaliza hacia abajo.

## 8. Briefs listos para buscar, seleccionar o generar música (en inglés, sin nombrar artistas)

**Modo curioso-luminoso (ciencia):**
"Gentle, curious explainer underscore. Soft plucked arpeggio (pizzicato strings or warm synth plucks) around 115-120 BPM over a sustained warm pad and a quiet low bass. Static diatonic harmony (one major-seventh chord world), no lead melody, no drums, no energy above 3 kHz. Low dynamics, seamless loop ≥ 60 s, voice-over friendly, light and wondrous."

**Modo reflexivo-grave (historia):**
"Intimate chamber underscore for a historical documentary. Fingerpicked acoustic guitar and low bowed strings (cello, violas) at 65-75 BPM, slow minor-key progression, no lead melody, long sustained notes, medium-long reverb. Somber, respectful, contained melancholy. Leaves the 1-4 kHz range empty for narration. Loopable, 90-120 s."

**Modo tenso-suspendido:**
"Dark sustained drone underscore: low bowed string pad, sub bass, distant metallic bell, no pulse, static modal harmony with slight tension, very slow swells. Sparse, ominous but not aggressive. For passages with on-screen text and sound effects. 60 s, loopable."

**Cierre / sting:**
"Short upbeat outro, 10-15 s, 125-135 BPM, brass stabs, electric bass and drums, bright major resolution, ends on a clean hit. Separate 1-2 s logo sting in the same key."

Para generadores que aceptan referencias técnicas: "instrumental only, no vocals, no drums, low-mid energy, sparse in 1-4 kHz, soft attack, static harmony, loopable, stems (pad / plucks / bass) delivered separately". Los stems separados permiten automatizar en el render (ffmpeg/Remotion) la capa de movimiento por bloque sin recomponer.

## 9. Control de calidad automatizable (para la fábrica)

Sobre cada render, con los stems de voz, cama y SFX que nosotros mismos generamos (no hace falta Demucs):

- Voz − cama (RMS hablando): −16 a −22 dB. Cama: < 5 % de energía en 2-5 kHz; estabilidad de croma ≥ 0,93; sin cambios de cue fuera de los límites de bloque del guion.
- Correlación voz-cama por ventanas: |r| < 0,15 (sin ducking).
- SFX: cada evento alineado a un evento visual del guion (marca de tiempo), +8/+15 dB sobre la cama, ≤ 2 clímax por video.
- Mezcla: −14 a −16 LUFS, picos < −1 dBTP, LRA 3-5 LU; voz desde < 0,5 s; cierre 10-15 s.
- Herramientas ya escritas: `herramientas/analizar_musica.py` (carácter y relación con la voz), `relacion_voz_musica_fina.py` (ducking), `medir_stems.py` (SFX, prosodia), ffmpeg `ebur128`.

## 10. Siguientes pasos para validar esta guía

1. Escucha humana de los stems para fijar la instrumentación (lista cerrada). El pulso de 2018 ya fue confirmado por el usuario ("pulsaciones" en 0:30-1:00 del stem).
2. Medir 3-4 videos más de CuriosaMente (uno de la era Solís 2021-2024, uno de Ortiz 2025) si el usuario aporta archivos.
3. Medir 2 videos de otros canales (TED-Ed y uno en español) con el mismo script para ver si la "cama grave fija sin ducking" es del canal o del género.
4. Prototipo: generar o licenciar 3 cues (uno por modo) + sting + cierre, mezclarlos con una locución de prueba a −18 dB y pasar el control de calidad de §9.

## Actualización tras comparar 6 canales (2026-10-13)

MEDICIÓN en `comparacion-sonora-entre-canales.md`: las reglas de mezcla de esta guía (cama continua y grave, nivel fijo sin ducking, 2-5 kHz vacío) **no son un estilo de CuriosaMente sino la norma del género**: las cumplen también TED-Ed, Kurzgesagt, OverSimplified, Academia Play y QuantumFracture. La distancia voz–cama habitual es 14-22 dB, así que el rango de 16-22 dB de esta guía está dentro de la norma. Lo que da identidad es el **material musical** (tema propio, compositores estables, cierre reconocible). Contraejemplo: Destripando la Historia, que es un musical cantado y no usa cama.
