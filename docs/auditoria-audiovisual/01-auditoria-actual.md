# 01 · Auditoría de la fábrica y de los videos actuales

Fecha: 2026-11-05. Alcance: episodios 001 «¿Qué creerán de nosotros en el año 5000?» (7:39) y 002 «¿Por qué ponerle polerón a una bebida helada?» (9:34), con 003 «la grasa» (2:34) y el árbol descartado (8:29) como casos de control.

## Síntesis ejecutiva

**1. ¿Por qué los videos no sostienen el interés?** Ninguna causa sola lo explica. Se suman cinco, todas comprobadas en los archivos o medidas:

1. **El relato tiene una pregunta, pero casi nada en juego para nadie.** 001 y 002 siguen una investigación (pistas → datos → corrección). Lo que avanza es un argumento, no una persona que quiere algo y paga por equivocarse. En el 002, el único «personaje» con algo en juego es el espectador y su apuesta, y la respuesta se retiene unos 6 minutos (0:58 → 7:36) con recordatorios. Eso es retención por promesa, no por acontecimientos.
2. **La voz no recibe dirección.** El sistema de «intenciones» existe en el código, pero con ElevenLabs no se envía. Medido: la intención explica ≈4 % de la variación del tono entre frases (η² 0,04). Además, la voz se genera en 39-53 segmentos con pausas añadidas entre ellos: 14 % del tiempo en silencio, frente a 1,5-8 % en CuriosaMente.
3. **El sonido deja huecos y suena apagado.** El 002 tiene 9 efectos en 9:34 (0,9 por minuto); el 001, 51 (6,7 por minuto). Toda la música pasa por filtros de paso bajo a 2-3 kHz, y en las pausas el fondo queda ~20-21 dB bajo la voz. Los silencios quedan muertos, no dramáticos.
4. **La imagen es oscura, y en el 002 también es quieta.** La luminosidad media del video es 29-33 (de 0 a 100), contra 35-81 en 20 videos de referencia. En el 002 hay tramos de 35-40 s, y uno de ~2 min (la sala de 1990), sobre la misma imagen de base.
5. **Los controles miden cumplimiento, no experiencia.** El árbol pasó todos los chequeos y Felipe no lo entendió. En la calibración del 02-11-2026, Gemini le dio al árbol rechazado la misma nota de «engancha» que a un video de CuriosaMente con 590 mil vistas.

**2. Comprobado frente a hipótesis.** Comprobado: el origen del tono verde-petróleo y del velo oliva, que la dirección de voz no actúa, la densidad de efectos, el filtrado de la música, la oscuridad de la imagen, las imágenes quietas largas del 002 y la ceguera de los evaluadores. Hipótesis (sin datos de audiencia: el largo 002 tenía 6 vistas): en qué minuto se va la gente, si una apertura distinta retendría más y si la voz con dirección engancharía más.

**3. Qué conservar.** El rigor factual, con cada frase respaldada en `fuentes.md`. Las aperturas concretas que ponen al espectador dentro (la vitrina del 001 es buena). Los hilos visuales que atraviesan el relato (la placa del 001). El anclaje de cada evento a una palabra de la voz. Las mediciones propias. La regla de que ningún puntaje decide. La revisión humana final de Felipe.

**4. Decisiones creativas que perjudican.** El estilo fijo «warm ochre and deep teal palette, cinematic atmospheric lighting» en todos los prompts. La viñeta negra al 72 % y el fondo #0b0d10 en toda escena. El paso bajo permanente en la música y la regla «nada agudo ni tonal». La misma música de biblioteca en 001 y 002 (Kevin MacLeod, «Comfortable Mystery», «Half Mystery», «Wholesome»). El 002 con `--sin-etiquetas`. La estructura «apuesta → retener la respuesta → volver al final» como única forma.

**5-8.** Ver `02-investigacion.md` (fuentes), `03-benchmarks-y-repositorios.md`, `04-propuesta-creativa.md` y `05-roadmap-experimental.md`. Los tres primeros experimentos y lo que no conviene automatizar están al inicio de `05`.

---

## 1. Método y límites (léase antes de todo)

| Qué se hizo | Cómo | Límite |
|---|---|---|
| Lectura del sistema | Lectura directa de código, prompts, skills, expedientes y `git log` | Los 8 agentes lectores lanzados el 04-11 fallaron por el límite de uso; esta fase la hice yo, de forma más acotada |
| Medición de 24 videos (4 nuestros + 20 de referencia) | Scripts propios, sin servicios externos: color CIELAB por segundo, dinamismo (mismo método que `investigacion-fabrica-videos/herramientas/dinamismo.py`), sonoridad EBU R128, transcripción local con faster-whisper large-v3-turbo y prosodia con librosa (pyin) | **No escuché el audio**: la voz y el sonido se juzgan con mediciones, transcripciones y las notas de escucha de Felipe. La prosodia de los referentes se midió sobre la mezcla (voz + música). En nuestros videos, voz limpia y mezcla dan cifras parecidas (p. ej. desviación del tono 3,85 frente a 4,06 st en el 001), lo que respalda el método |
| Observación visual | Hojas de contacto con un fotograma cada 5 s de los 4 videos nuestros y de 8 referentes | Entre fotogramas no se ve el movimiento; para eso está la medida de dinamismo |
| Datos | `investigacion-fabrica-videos/medidas/` (`color/`, `audio/`, `prosodia/`, `transcripciones/`, `hojas/`, `_scripts/`) | Cuatro mediciones de la primera tanda salieron truncadas por un error mío (`ffmpeg` leía la entrada estándar); se detectaron comparando con la duración real y se rehicieron |
| Audiencia | registro propio de lanzamiento (no incluido en este repositorio) | El largo 002 tenía 6 vistas y 8 impresiones: **no hay retención interpretable de los largos**. Todo lo que digo de caídas de interés es riesgo editorial hipotético |

---

## 2. El sistema, de la idea al archivo final

| # | Etapa | Herramienta / archivo | Quién decide |
|---|---|---|---|
| 1 | Pregunta y tema | fuente de ideas propia del proyecto (no forma parte de este motor), `fabrica/herramientas/curiosidad_datos.py`, `guionista premisas` | El usuario elige; el agente propone |
| 2 | Expediente | skill `episodio`: `brief.md`, `fuentes.md` | Agente investiga; fuentes abiertas |
| 3 | Guion | 001: escrito por Claude con la skill `episodio` (el motor no existía aún); 002: `guionista planear/escribir` + edición a mano (`historia/v2`); 003: `guionista relato` (v1-v9) | Agente escribe; chequeos y juez de hechos; **Felipe** lee y aprueba |
| 4 | Locución | `guion-locucion.md` (intención por párrafo) → `fabrica/herramientas/voz_dirigida.py` → ElevenLabs `eleven_v4`, clon B `jtekZclmp9G5uNmtvqRE` | Agente marca intenciones; **valores por defecto** de la voz (estabilidad propia del clon); **Felipe** oye |
| 5 | Anclas | `fabrica/herramientas/anclas.py`: palabra de la voz → evento (`tiempos.json`; 175 anclas en el 002) | Agente |
| 6 | Imágenes | `recursos_fuente.py` → `lotes/*.json` → `gemini_imagenes.cjs` / `chatgpt_imagenes.cjs` (por navegador) | Agente escribe prompts; **sufijo de estilo fijo** heredado; Felipe aprueba el estilo del lote 1 |
| 7 | Escenas | HTML + CSS + GSAP por escena (`produccion/escenas/Sxx/`), capa común `fabrica/componentes/base.css`, render con **HyperFrames 0.8.155** (`heygen-com/hyperframes`); Remotion 4.0.535 solo de respaldo | Agente; **valores por defecto** de `base.css` |
| 8 | Sonido | `sonido.json` → `fabrica/herramientas/mezclar_escena.py` (cama por bloques, −14 LUFS) | Agente elige pistas de biblioteca; reglas de Felipe («nada agudo ni tonal», «sin respiraciones») |
| 9 | Revisión | skill `revision-audiovisual` (textos, cámara, quietud), `gemini_revisar_video.py` (solo describe) | Código bloquea defectos técnicos; **Felipe** aprueba el máster |
| 10 | Publicación y aprendizaje | skill `empaque-youtube`, `embudo.py` | **Felipe** publica; el aprendizaje se llena a mano (sin API de Analytics) |

**Dónde una evaluación mediocre se vuelve un resultado aprobado.** Los controles automáticos de las etapas 3, 7 y 9 solo pueden bloquear defectos verificables: hechos sin fuente, textos cortados, cámaras bruscas. Nada en la cadena puede rechazar por «aburrido», «no se entiende» o «esto no emociona». Esa decisión recae entera en una sola escucha de Felipe al final, con el video ya pagado y armado. Es el peor momento para rechazar, y la memoria del proyecto lo registra («aprobado: Excelente super bien» el 22-10; el árbol rechazado recién al verlo completo).

**Dónde se pierden decisiones creativas.**
- El estilo visual se fijó en una prueba técnica de motores (13-10-2026) y nunca se volvió a decidir (§4.D).
- La «intención» de cada frase se escribe en la locución y se pierde al llamar a ElevenLabs (§4.C).
- Las reglas de sonido nacieron como correcciones puntuales («nada agudo») y quedaron como reglas generales (§4.E).
- El brief describe hechos, pero no qué debe *sentir* el espectador en cada tramo. Ninguna etapa recibe una meta emocional que pueda verificar.

---

## 3. Mediciones comparadas

Valores de todo el video (los referentes van agrupados por canal; detalle por video en `investigacion-fabrica-videos/medidas/`).

| | 001 | 002 | Grasa | Árbol | CuriosaMente (5) | TED-Ed (5) | Kurzgesagt (2) | OverSimplified (2) | QuantumFracture (2) |
|---|---|---|---|---|---|---|---|---|---|
| Luminosidad media L* | **30** | **30** | **30** | **29** | 21-77 (4 de 5 > 55) | 35-65 | 54-71 | 39-62 | 36-37 |
| Croma medio C* | 14 | 20 | 18 | 12 | 7-44 | 25-29 | 25-45 | 22-24 | 12-24 |
| Neutros b* (amarillo +) | +6,5 | +2,5 | +5,9 | +6,1 | 0 a +8 | −1,7 a +4,2 | −1,3 a 0 | 0 | 0 a +1 |
| Neutros a* (verde −) | −0,9 | −0,3 | **−5,0** | −1,1 | −1,2 a +1,6 | −2,4 a +1,1 | 0 | −0,5 a 0 | 0 a +0,7 |
| % tiempo imagen quieta | 45 | 48 | 23 | 50 | 38-72 | 17-46 | 12-24 | 59-62 | 9-22 |
| Eventos visuales/min | 22 | 22 | 9 | 14 | 5-30 | 11-26 | 16-23 | 36-39 | 8-16 |
| Cortes/min | 7,2 | 10,6 | 3,9 | 2,8 | 0-12 | 7-16 | 8-17 | 13-21 | 5-6 |
| Desviación del tono, st | 4,1 | 4,6 | 4,2 | 4,7 | 4,3-5,8 | 3,9-5,5 | 5,1-5,2 | 4,8-6,3 | 5,2-7,0 |
| Variación entre frases (sd de la mediana de tono, st) | 1,7 | 2,4 | 2,1 | 2,2 | 1,9-2,7 | 1,9-3,9 | 3,1-4,0 | 3,7-4,6 | 3,7-6,6 |
| Palabras/min | 143 | 158 | 147 | 148 | 137-174 | 123-165 | 148-166 | 204-232 | 181-184 |
| Pausas ≥ 0,7 s por min | **2,4** | **3,2** | 3,2 | 4,0 | **0,2-0,8** | 0,9-3,3 | 1,7-3,0 | 1,2-2,1 | 0,4-1,5 |
| % del tiempo en pausas ≥ 0,3 s | **13,9** | **14,3** | 13,8 | 16,1 | 1,5-8,1 | 6,8-12,4 | 11-12 | 7-9 | 6-9 |
| Voz sobre el fondo en las pausas, dB | **20,5** | **21,5** | 19,9 | 21,3 | −0,7 a 16,5 | 3,9-32 | 9,4-9,5 | 11-14 | 3,5-15,6 |
| Sonoridad integrada, LUFS | −14,2 | −14,3 | −14,3 | −14,2 | −17 a −21 | −14,5 a −19 | −13 a −16 | −16 a −27 | −15 a −19 |
| Efectos de sonido/min (según `sonido.json`) | 6,7 | **0,9** | 16,4 | — | — | — | — | — | — |

Lectura: en movimiento y en variedad del tono estamos dentro del rango de los referentes. Donde no lo estamos es en **luminosidad, pausas y fondo en las pausas**: ahí quedamos fuera de todo el rango de CuriosaMente, que es el referente explícito del proyecto. La medida de «eventos por minuto» no distingue un fondo nuevo de un rótulo que aparece sobre el mismo fondo: el 002 empata con CuriosaMente en esa cifra y aun así se ve quieto (§4.D).

---

## 4. Análisis por video

### A. Narrativa

**001 · Año 5000.**
- **Qué sostiene el relato:** una pregunta con forma de misterio («¿por qué la llamaron diosa?») y una ironía que el espectador ya entiende (el juguete en la vitrina). Es la mejor idea de los dos: el espectador sabe algo que la arqueóloga no sabe, la ironía dramática que Brewer y Lichtenstein asocian al suspenso y la curiosidad (ver `02`).
- **Progresión:** placa (0:00) → razones de la arqueóloga (0:45) → Çatalhöyük (1:20) → Mellaart y la Diosa Madre (2:00) → los números de Meskell (≈2:50) → la tentación del juguete (≈4:00) → dos casas (≈5:30) → placa corregida (≈6:30).
- **Qué falla:** S03-S05 (≈1:20-4:00) son exposición: lugar, fechas, nombres, porcentajes («un tercio», «siete de cada cien», «menos de dos de cada cien», «dos de cada tres»). Son cuatro cifras seguidas en S05, justo donde el relato debería tener su revelación. La revelación existe (las diosas estaban en la basura), pero llega como estadística y no como escena: nadie descubre nada frente a nosotros.
- **Personajes:** Mellaart, Hodder y Meskell aparecen como nombres con rótulo, sin deseo ni costo. La arqueóloga del futuro es el único personaje con arco (se equivoca y corrige), pero desaparece entre S02 y S07, casi 4 minutos.
- **Final:** satisface intelectualmente («¿dónde lo encontraron?»), y el remate del secreto en la caja es bueno.

Clasificación: alta calidad literaria y buena claridad pedagógica; entretenimiento medio-alto al inicio y al final, bajo en el centro (hipótesis editorial).

**002 · El polerón.**
- **Qué sostiene el relato:** una apuesta (¿cuál lata se entibia antes?) y una promesa explícita: «no te lo vamos a mostrar todavía» (0:42). El texto anuncia y gestiona su propia estructura: «hagamos un trato», «tu apuesta queda anotada», «¿y tu apuesta sigue en pie?» (≈3:00), «Toca volver a la lata» (≈7:10). Esa es exactamente la clase de frase que `chequeos/oralidad.py` hoy marca como anuncio. El relato se explica a sí mismo en vez de dejar que pasen cosas.
- **Lo mejor:** S03-S04, los niños de 1990 con termómetros que no suben, el sospechoso «aire frío» y el gorro en una caja de metal por un año. Son acontecimientos con consecuencias: el experimento falla, los niños cambian de jugada y otra vez falla. Es el único tramo con causalidad «pero / por eso» sostenida. Y el desenlace de esa línea se retira: «Lo que marcaron esos termómetros, no lo sabemos» (≈5:05 y ≈6:30). El relato abre la pregunta más dramática que tiene y luego declara que no la puede cerrar.
- **Revelación central** (≈6:20: «el ingrediente que faltaba eras tú»): está bien construida, pero llega después de 6 minutos. Antes, la idea clave ya se anticipó dos veces («la columna tiene una buena razón para no moverse», 2:45).
- **Final:** la lata se queda helada más rato y guiña (7:36). Muchos adultos lo anticipan desde el principio. El remate del helado (S09, 8:05-9:34) es una aplicación correcta, pero pedagógica: un ejercicio, no un clímax.

Clasificación: claridad pedagógica alta; entretenimiento sostenido solo por la promesa, con un tramo central (S03-S04) que sí funciona como historia.

**Patrón común (comprobado en el texto).** En los dos guiones la tensión viene de **información retenida**, no de **personas en conflicto**. La investigación sobre curiosidad dice que el vacío de información atrae, pero también que retenerlo demasiado o anunciarlo frustra (ver `02`, §1). El motor y las skills empujan en esa dirección: `narrativa.md` pide pregunta, respuesta temprana, giro y vuelta al espectador; no pide que alguien quiera algo, lo intente y pague un precio.

### B. Atención: primeros 30 segundos y progresión

**001, 0-30 s (observado en hojas y transcripción).**

| t | Voz | Imagen |
|---|---|---|
| 0-5 s | «Año cinco mil. Un museo. En esta vitrina hay algo tuyo.» | Vitrina con el juguete |
| 5-12 s | La placa: «Deidad protectora…» | Placa en primer plano |
| 12-20 s | «un muñeco de plástico» | Primer plano del juguete, luego silueta |
| 20-30 s | «puede que este error ya lo hayamos cometido… figuritas de barro de nueve mil años» | La figurilla en la misma vitrina, fichas «DIOSA» |

Una promesa clara en menos de 25 s, con dos mundos enlazados. Es una buena apertura.

**002, 0-30 s.**

| t | Voz | Imagen |
|---|---|---|
| 0-7 s | Dos latas, una con polerón: «¿Cuál se va a entibiar antes?» | Las dos latas en la cocina |
| 7-15 s | «no eres el único… Y tiene lógica» | Igual |
| 15-30 s | «una pregunta incómoda: ¿de dónde sacaría calor…?», «Hagamos la prueba» | Igual, con un leve acercamiento |

Unos 35 s sobre la misma imagen; luego ~20 s sobre el paño. Pregunta clara, pero visualmente estática, y el texto anuncia una prueba en vez de mostrarla. En el clip V1 (el mismo material en vertical), Facebook señaló abandono cerca de 0:05. Es una sola pieza y no prueba la causa, pero coincide.

**Riesgos de caída a lo largo del video** (hipótesis editoriales, sin datos de retención):

| Video | Tramo | Riesgo | Motivo |
|---|---|---|---|
| 001 | 1:20-2:50 (S03-S04) | Medio | Exposición de lugar y fechas; personajes nuevos sin deseo; la arqueóloga sale de escena |
| 001 | ≈2:50-4:00 (S05) | Alto | Cuatro proporciones seguidas como revelación |
| 001 | ≈4:00-5:30 (S06) | Medio | Matiz honesto («el mismo error, al revés»), pero vuelve a abrir lo que parecía cerrado: puede leerse como anticlímax |
| 002 | 0:58-1:50 (S02) | Medio-alto | Segunda persona reflexiva («acuérdate de una mañana…») tras una promesa recién hecha; imagen fija del niño ~40 s |
| 002 | 1:50-3:48 (S03) | Medio | La historia es buena, pero la sala de 1990 se ve casi idéntica durante ~2 min (hoja `cada-5s`, 1:35-3:48) |
| 002 | 4:07-5:40 (S05) | Medio | Explicación de conducción (metal/madera) en un patio sin acción |
| 002 | 8:05-9:34 (S09) | Alto | Ejercicio de aplicación tras el desenlace: la promesa ya se cumplió |

### C. Voz

**Qué se usa (observado en `fabrica/herramientas/voz_dirigida.py` y `audio/*.segmentos.json`).**
- Modelo y voz: `eleven_v4`, clon B «Chilean 30' Grave». 001: 39 peticiones; 002: 53, con `previous_text` y `next_text` (`context_mode: full`) y seseo.
- Ajustes: ninguno explícito (`voice_settings` vacío), así que se usa la estabilidad propia del clon (el código anota 0,5).
- Intenciones: el diccionario `INTENCIONES` (líneas 36-48) trae direcciones detalladas en inglés, pero **solo se envían a Gemini TTS**. Para ElevenLabs, la intención se reduce a una etiqueta al inicio (`[curious]`, `[thoughtful]`, `[excited]`; nada para «informa», «escalada», «aparte»), y el 002 se generó con `--sin-etiquetas` (`fabrica/episodios/002-poleron-que-no-calienta/produccion/README.md`).
- La documentación vigente de ElevenLabs (elevenlabs.io/docs/models, consultada el 05-11-2026) lista las *audio tags* para `eleven_v4_turbo` y `eleven_v3_conversational`, no para `eleven_v4`. Que el 001 se generara con etiquetas no garantiza que tuvieran efecto.

**Qué se oye, según medición.** Por intención (frases de la voz limpia, cruzadas con los segmentos):

| Intención (002) | n | Tono medio (st re 100 Hz) | Rango en la frase (st) | Sílabas/s |
|---|---|---|---|---|
| informa | 40 | 3,96 | 9,0 | 5,5 |
| giro (debía ir más lento) | 31 | 3,56 | 8,9 | 5,5 |
| sorpresa (debía subir) | 7 | **2,96** | 9,5 | **6,3** |
| cierre (debía ir lento y bajar) | 12 | **4,63** | 7,8 | 5,5 |

η² (cuánto de la variación explica la intención): tono 0,04, velocidad 0,03 y rango 0,04 en el 002; 0,04, 0,16 y 0,05 en el 001. **La interpretación no sigue la dirección escrita**: las sorpresas suenan más graves y rápidas que la media, y los cierres más agudos. En el 001, los giros son las frases más rápidas.

**Ritmo.** La voz está dentro del rango de los referentes en velocidad (143-158 palabras/min) y en variedad global del tono. Las diferencias son tres:
1. **Pausas largas frecuentes:** 2,4-3,2 por minuto (≥ 0,7 s), frente a 0,2-0,8 en CuriosaMente. Las pone el propio diccionario: 0,30 a 1,20 s después de *cada* segmento según su intención (`INTENCIONES`, segundo valor). Al coser 40-50 segmentos, cada párrafo cae y se reinicia.
2. **Variación entre frases más baja** que en los narradores en inglés (1,7-2,4 st frente a 3-6,6). Cada frase empieza en un registro parecido: falta contraste entre frases, que es lo que Rodero (2014) asocia a la coherencia prosódica distintiva y contrastiva en radio (ver `02`, §6).
3. **Pronunciación:** el seseo forzado y el control de acento (`acento_locucion.py`) resolvieron la θ española. En la escucha del árbol, las diferencias de Whisper son de escritura de números, no de pronunciación.

Lo que **no** se puede afirmar sin escuchar: si suena «actuada» o «leída». Felipe lo describió como «reconocible pero no siempre interesante»; las mediciones explican parte de esa impresión (dirección inerte, pausas de costura), no toda.

### D. Dirección audiovisual

**Origen de la dominante verdosa: causas verificadas.**

1. **El prompt la pide.** Todos los prompts de imagen terminan con el mismo sufijo: *«…warm ochre and deep teal palette, cinematic atmospheric lighting»*. Conteo en `produccion/lotes/*.json`: «teal» 140 veces en el 001, 30 en el 002, 21 en la grasa y 20 en el árbol. Lo escribió un agente el 13-10-2026 a las 23:14, en los prompts de la prueba de motores (commit `baf19e2`, `fabrica/prueba-motores/assets/gemini-resultado.json`). Desde ahí se copió como «lo heredado del minuto v7» (`fabrica/episodios/001-arqueologos-del-futuro/produccion/README.md`, §2) a cada `recursos_fuente.py`. No hay registro de que Felipe lo eligiera. Ocre y petróleo es la convención «teal & orange» de la corrección de color comercial.
2. **El modelo lo amplifica y la referencia lo hereda.** Medido en las imágenes de origen (`produccion/recursos/gemini/`): los neutros ya salen desplazados (001: a* −2,4, b* +3,5; grasa: a* −5,6, b* +5,0). En el 002, cuyos lotes 3-4 salieron de ChatGPT, quedan casi en 0. La skill pide adjuntar imágenes aprobadas como referencia de personaje, así que la paleta de la primera generación se propaga a las siguientes. El personaje «Tú» del 002 viste «polerón azul petróleo» y la figura del 001 lleva «a teal jumpsuit»: el color también se escribió en los personajes.
3. **La composición oscurece y no corrige.** `fabrica/componentes/base.css` aplica a todas las escenas: fondo #0b0d10, viñeta `rgba(0,0,0,.72)` en los bordes, grano en `overlay` y dos nieblas en `screen`. Medido: las nieblas son blanco cálido (RGB 235, 228, 215) y el grano gris neutro, así que **no tiñen**. Pero la luminosidad cae de 53 (origen) a 30 (video) en el 001 y de 49 a 30 en el 002. En penumbra, las sombras petróleo y los grises oliva se leen como «verdoso».
4. **La codificación no es la causa.** Los masters están marcados bt709 en matriz, primarios y transferencia (`ffprobe`), y los neutros del video reproducen los de origen. No hay indicio de un error de matriz.

Por qué el número de «píxeles verdes» es bajo (1-5 %) y aun así se percibe verde: el tinte está en zonas oscuras de croma bajo (C* < 12), que la medida por familias no cuenta, y en los neutros desplazados (b* +5 a +6,5; en la grasa además a* −5). Es un **velo oliva sobre una imagen oscura**, no un verde saturado.

**Relación imagen-narración** (observado en hojas):
- El 001 hace cosas bien: la vitrina y la placa como hilo; el marcador de lugar y tiempo; «Edad: 4+».
- El 002 ilustra con la misma imagen muchas frases distintas: la cocina ~55 s, el niño ~40 s, la sala ~2 min.
- El 001 muestra una tarjeta en blanco cerca de 1:05.
- Donde la voz habla de conceptos (conducción, aire quieto), la imagen pasa a diagramas o macros genéricas de felpa (6:39-6:58 en el 002): la idea se ilustra pero no le pasa a nadie.

### E. Sonido

- **Música** (observado en `sonido.json`): pistas de biblioteca (Kevin MacLeod «Comfortable Mystery», «Half Mystery», «Wholesome»; «Computations», «Hymn to the Dawn», «Shadows and Dust»), **las mismas en 001 y 002**. Todas con paso bajo a 2.000-3.000 Hz (p. ej. `lowpass=f=2400,lowpass=f=2400` en la C1 del 002) y cama 18-23 dB bajo la voz por bloques, sin *ducking*.
- **Efecto del filtrado** (inferido de la acústica y de `02`, §5): un paso bajo doble a 2,4 kHz deja la música sin brillo ni ataque, justo donde se percibe el carácter emocional (timbre, articulación). Protege la inteligibilidad, pero la vuelve neutra. Con la voz ~21 dB por encima en las pausas, en la práctica muchos silencios son silencio.
- **Efectos:** 001: 51 (6,7/min), solo sobre objetos que se mueven. 002: **9 en 9:34**: aire, golpe, «época», foco, oleada, papel, sello, viento. Ninguno en la cocina con las latas goteando, en el termómetro, en el recreo ni en la baranda de metal, aunque la voz pide tocarla. La grasa, tras la queja de Felipe del 03-11, subió a 42 (16,4/min) con ambientes por lugar. Eso confirma que el déficit era de planificación, no de herramientas.
- **Silencios con sentido:** el 001 retira la música en «concluirías», «¿Notas algo?» y «en la basura», y es una buena decisión. Que funcionen requiere que el resto tenga presencia: si todo está bajo, el silencio no contrasta.
- **Sonidos que sobran:** la queja de Felipe por las respiraciones de la grasa («suena muy fuerte»). Un efecto decorativo fuerte compite con la voz; eliminarlo es mejor que agregar otro.

### F. Controles de calidad

| Control | Qué mide | ¿Puede rechazar? | Qué no ve |
|---|---|---|---|
| Chequeos C01-C20 (`fabrica/guionista/guionista/chequeos/`) | Formato, fuentes, longitud, oralidad (`oralidad.py`: anuncios, órdenes), apertura, tope | Sí, por severidad «error», solo por forma | Interés, emoción, causalidad |
| Juez de hechos (`prompts/juez-hechos.md`) | Que cada afirmación tenga fuente | Sí | En el 002 no detectó que el motor inventara predicciones (memoria `aprendizajes-produccion-ep002`) |
| Juez de rúbrica (`juez-rubrica.md`) | Puntajes con cita textual obligatoria (`jueces.py`, línea 3) | No decide desde el 02-11 | Mismo modelo que escribe: autopreferencia documentada (ver `02`, §8) |
| `revision-audiovisual` (textos, cámara, quietud) | Legibilidad, cámara, quietudes | Sí, defectos técnicos | Aburrimiento, relación emocional imagen-voz |
| Gemini sobre el video | Descripción | No (descriptivo) | Calibración: «engancha» 4-5 para todo; «se entiende» 5 para todo |
| ChatGPT a ciegas | Lectura en frío del guion | No | No oye el audio; ordenó el 002 aprobado en tercer lugar |
| **Felipe** | Todo | **Sí**, pero al final | Llega cansado, con el gasto hecho y viendo su propio trabajo |

Caso del árbol (8:29): pasó chequeos, juez de hechos, revisión audiovisual y obtuvo la nota más alta de Gemini. Felipe no lo entendió. Es la prueba directa de que los controles actuales miden lo que se puede medir y no lo que importa.

---

## 5. Riesgos

1. **Optimizar lo medible.** Las métricas que la fábrica sabe calcular (eventos/min, quietud, LUFS, palabras/min) ya están en rango y aun así el video no engancha. Agregar más métricas de ese tipo no resolverá el problema.
2. **Imitar a un solo referente.** Medir a CuriosaMente fijó cifras («25 eventos/min», «cama 18 dB») que este informe muestra mal transferidas: CuriosaMente pausa mucho menos y su música suena casi al nivel de la voz en los huecos.
3. **Reglas por un solo video.** «Nada agudo ni tonal» y «cama 18-23 dB» vinieron de correcciones puntuales y se generalizaron. El `CLAUDE.md` ya lo prohíbe («una regla del motor nunca cambia por un solo video»), pero las reglas de sonido de las skills no pasaron por ese filtro.
4. **Sin datos de audiencia de los largos.** Cualquier cambio grande antes de tener retención real corre el riesgo de corregir lo equivocado. Por eso `05` propone pruebas pequeñas.
5. **Derechos:** logo de Coca-Cola en el 002 (pedido de Felipe). Es un riesgo comercial, no creativo; queda fuera de esta auditoría.
