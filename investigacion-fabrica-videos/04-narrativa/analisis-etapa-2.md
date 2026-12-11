# Análisis de la Etapa 2 — patrones, contraejemplos y estado de las hipótesis

Versión 2, 2026-10-13. Completa para la muestra de la Etapa 2: 15 CuriosaMente, 10 TED-Ed y 2 de cada uno de los otros cinco canales (35 videos observados; las 3 transcripciones de making-of de TED-Ed de la Etapa 1 no cuentan como muestra). Los 12 videos que faltaban se analizaron en local a partir de archivos aportados por el usuario.

Etiquetas: HECHO VERIFICADO (observado en fotograma, subtítulo, medición o catálogo) · INFERENCIA DE MODELO (codificación de la API de Gemini, sin verificar en fotograma) · INFERENCIA FUNDAMENTADA · HIPÓTESIS · DESCONOCIDO.

## Cómo leer este documento (añadido al cerrar la etapa)

1. **Los principios de la sección 7 son referencias e hipótesis, no reglas.** Describen lo que hacen canales concretos en una muestra pequeña. No implican que nuestro canal necesite un número de secciones, una metáfora por sección, una duración, un nivel de humor ni una cantidad de cortes o efectos.
2. **Correlación no es causalidad.** Ninguna asociación de este documento (duración y vistas, humor, personajes, música, montaje) demuestra que ese rasgo cause el rendimiento. Las vistas dependen también del tema, la miniatura, el título, la antigüedad, la audiencia acumulada del canal y el algoritmo, que aquí no se controlan.
3. **Tipos de evidencia, de más a menos firme:**

| Tipo | Qué es | Cuánto confiar |
|---|---|---|
| Catálogo | metadatos públicos (duración, vistas, fechas) | firme como dato; no explica causas |
| Medición directa | ffmpeg sobre el archivo: cortes duros (umbral 0,3; no cuenta fundidos ni zooms), loudness | firme para lo que mide; el umbral deja fuera transiciones suaves |
| Medición sobre separación | métricas sobre stems de Demucs: distancia voz–cama, ducking, bandas | **aproximada**: la separación tiene fugas; valores negativos de ducking son artefacto |
| Fotograma o subtítulo real | visto en un fotograma o leído en subtítulos del canal | firme en el instante observado; entre fotogramas (15 s) no hay observación |
| Transcripción local | Whisper, ≈ 5 % de palabras erradas (calibrado); peor en canto | buena para estructura, citas aproximadas y ritmo |
| Codificación por Claude | gancho, esqueleto, humor, etc. a partir de transcripción + fotogramas | interpretación con fuentes a la vista; criterios pueden diferir de los de Gemini (sección 5.4) |
| Inferencia de modelo (Gemini) | codificación de la API; su autoetiqueta "OBSERVADO" no es fiable | indicio; verificar antes de usar. Sus cortes por minuto se descartaron |
| Escucha de modelo | descripción musical o de SFX por Gemini | no verificada |


## 0. Base empírica

| Fuente | CuriosaMente | TED-Ed | Otros 5 canales |
|---|---|---|---|
| Fichas de la Etapa 1 (fotogramas + subtítulos reales) | 5 | 5 | 0 |
| Codificación por API, Etapa 2 (libro de códigos completo) | 10 (época antigua, 2021-2026) | 3 (2021-2023) por API + 2 (2024-2025) en local | 10 en local (2 por canal) |
| Catálogo con fechas (metadatos públicos) | 285 videos 2021-2026 | 612 videos 2020-2026 | solo listado plano (sin fechas) |
| Audio y montaje medidos (archivos aportados por el usuario) | 5 (2 con análisis musical completo) | 5 | 10 |

Total observado: CuriosaMente 15 videos, TED-Ed 10, otros cinco canales 10. Los datos de la API se citan como INFERENCIA DE MODELO salvo que coincidan con la Etapa 1.

## 1. Resumen en nueve puntos

1. **La duración de CuriosaMente crece y se asocia con más vistas.** HECHO (catálogo): la mediana pasó de 8,8 min (2022) a 11,6 min (2026). Dentro de cada año, los videos de 10-13 min tienen entre 1,2 y 2,9 veces más vistas que los de 7-10 min. La correlación de rangos duración-vistas es positiva en 2022-2025 (ρ 0,33 a 0,64). Esto **no respalda H5** (5-7 min como rango seguro). Es una asociación, no una causa: los videos largos pueden ser los de temas más atractivos, los de más inversión o los que el algoritmo favorece por tiempo de visionado. Causa DESCONOCIDA.
2. **El gancho de CuriosaMente es estable; el de TED-Ed también.** CuriosaMente abre con afirmación cotidiana, pregunta personal o error ajeno en 12 de 15 videos y dice la pregunta-título hacia el segundo 13 (mediana). TED-Ed abre con logo y epígrafe en 10 de 10 (7 verificados en fotograma) y luego una escena. **H1 se sostiene** como descripción; su valor para un canal nuevo sigue sin probarse.
3. **CuriosaMente no tiene un esqueleto, tiene un repertorio.** En 10 videos nuevos aparecen 6 tipos: lista, cronología, preguntas encadenadas, problema con protagonista, taxonomía y experimento mental. Ningún tipo pasa de 2 de 10. Lo constante es la **segmentación con rótulos** (mediana de 8 secciones, rótulos en pantalla en 10 de 10).
4. **Material real con crédito es firma de CuriosaMente, nunca de TED-Ed.** HECHO + INFERENCIA DE MODELO: fotos o video real en 14 de 15 videos de CuriosaMente y en 0 de 10 de TED-Ed.
5. **Hay un personaje recurrente que la Etapa 1 no vio.** INFERENCIA DE MODELO: una chica de coletas castañas, camiseta blanca y vaqueros abre los videos de 2022 y 2024 como parte de la intro animada. Esto **refuta parcialmente** la conclusión de la Etapa 1 de que el canal no tiene personajes recurrentes. Falta verificarlo en fotogramas.
6. **El humor se apaga con la tragedia en ambos canales.** Es una regla del género, no de un canal: CuriosaMente no bromea en la Cristiada; TED-Ed no bromea sobre los Jemeres Rojos (0 chistes) pero sí sobre inodoros y la Edad Media (0,6-0,8 por minuto).
7. **Las analogías se dibujan de forma literal.** 65 pares concepto-metáfora recogidos en 7 canales (`pares-concepto-metafora.csv`). En CuriosaMente, 25 de 25 dibujados (INFERENCIA DE MODELO a 1 fotograma/s); en los otros canales 24 de 40 confirmados, y el resto sin poder verificarse con un fotograma cada 15 s. Se agrupan en seis familias reutilizables (sección 4, H3).
8. **La mezcla "cama bajo la voz" es del género, no de CuriosaMente.** Seis canales usan el mismo procedimiento (medición aproximada sobre separación Demucs, sección 5.3). Lo propio de CuriosaMente es su material musical, no su mezcla.
9. **Lo que sí distingue a CuriosaMente frente a seis canales:** dice la pregunta-título en los primeros 20 s, usa material real con crédito casi siempre y tiene poco humor comparado con el género.

## 2. CuriosaMente por épocas (15 videos)

| Variable | Antiguos sin fecha (3 + 4 de la Etapa 1) | 2021-2026 (7 + 1 de la Etapa 1) | Lectura |
|---|---|---|---|
| Duración | 2:36-6:36 | 8:09-13:31 | crece; coincide con el catálogo |
| Esqueleto | lista, cronología, taxonomía, comparación por ejes | problema con protagonista, experimento mental, preguntas encadenadas, lista de 13 | más secciones y más formatos "con historia" |
| Voces | 1 locutor | 1 locutor en 4; **3-15 voces** en acentos 2021, Arquímedes 2022 y aranceles 2025 | **contraejemplo** a "una sola voz": personajes que hablan, invitados reales |
| Técnica | 2D plano; **plastilina** en Newton | 2D plano, mixto; **plastilina** en aranceles 2025 | la plastilina no es una época, es un recurso que vuelve |
| Texto en pantalla | 40-75 % | 35-65 % | estable y alto |
| Cierre | CTA + patrocinador | CTA + patrocinador + tarjeta de videos | patrocinador en 8 de 10 videos codificados |
| Cortes duros por minuto | 0-0,9 (4 medidos) | 4,5 (Cristiada, medido) | MEDICIÓN sobre archivos locales; la API había estimado 5-14 y sobrestima. Escenario continuo en la época antigua |

INFERENCIA FUNDAMENTADA: el canal pasó de "explicador corto con una voz" a "episodio largo con elenco": personajes que hablan, invitados en recuadro real y experimentos mentales con pueblos inventados. Para nuestra productora, el formato antiguo es más barato y el reciente rinde más vistas por video.

## 3. CuriosaMente frente a TED-Ed (15 y 8 videos)

| Rasgo | CuriosaMente | TED-Ed | Fuente |
|---|---|---|---|
| Apertura | afirmación, pregunta o error ajeno; pregunta-título ≈ 0:13 | logo + epígrafe; no dice la pregunta | E1 fotogramas + API |
| Esqueleto | repertorio de 6 tipos, segmentado con rótulos | cronología o relato; mitos frente a ciencia | API |
| Protagonista | ninguno en 5 de 10; persona real 2; inventado 2 | ninguno o personaje-guía de episodio | API |
| Material real | 14 de 15 | 0 de 8 | E1 + API |
| Texto en pantalla | mediana 40 % | mediana 25 % | API |
| Técnica | 2D plano, mixto, plastilina | 2D con texturas, dirección de arte por episodio | E1 + API |
| Humor | 0,2-0,8 chistes/min; ninguno en tragedia | 0 en tragedia; 0,6-0,8 en temas ligeros | API |
| Cierre | CTA + patrocinador + tarjeta | frase o pregunta + tarjeta + créditos | API |
| Duración del catálogo | mediana 8,1 min, creciendo | mediana 5,2 min, estable (5,2-5,9) | catálogo |
| Ritmo de locución | 136-178 ppm en español (subtítulos reales) | 128-165 ppm en inglés | E1 subtítulos |

En TED-Ed, el rango de 5-7 min también es el de más vistas por año, pero la diferencia es pequeña. El rango sí es una norma del canal, no un óptimo general.

## 4. Estado de las hipótesis

| H | Enunciado (Etapa 1) | Evidencia nueva | Estado |
|---|---|---|---|
| H1 | Gancho tipo CuriosaMente es más seguro para un canal sin marca | 12 de 15 en CuriosaMente; TED-Ed epígrafe + escena; los otros cinco canales abren con escena, dato o saludo de marca y parafrasean el tema tarde | **descriptivamente confirmada como rasgo propio de CuriosaMente**, no del género; el "más seguro" sigue sin datos de retención |
| H2 | Lo dominante es una persona real o mítica con un problema concreto | CuriosaMente: protagonista con problema en 2 de 10; "ninguno" en 5 de 10 | **refutada para CuriosaMente**; vale para TED-Ed y para los videos de historia con héroe (Arquímedes) |
| H3 | concepto → estructura → objeto cotidiano → dibujo literal | 30 pares, 30 dibujados. Seis familias: (a) juguete o demostración física, (b) objeto o comida cotidiana (pizza, Lego, foco, bola de cristal), (c) micro-mundo inventado (Pelotitlán y Silla-Huen), (d) modismo visual (nubes negras, marioneta, burbuja), (e) sensación corporal (flotar en la alberca), (f) **parodia de cultura pop** (Luffy, Homero, Moana, Countryballs) | **sostenida y refinada**. La familia (f) es la más barata para ellos y la más riesgosa para nosotros por derechos de marca |
| H4 | Personaje recurrente posible: director + guionista | API: chica de coletas en intro 2022 y 2024; chica de plastilina morada como conductora en 2025 | **reabierta y reforzada**: Kurzgesagt (pájaros), QuantumFracture (figura blanca) y OverSimplified (monigotes) tienen figuras recurrentes verificadas en fotograma; en CuriosaMente falta verificar la chica de intro |
| H5 | 5-7 min es el rango seguro | Catálogo 2021-2026: 10-13 min se asocia con más vistas dentro de cada año | **no respaldada** en CuriosaMente; en TED-Ed 5-7 min es la norma del canal. Ninguna de las dos asociaciones demuestra que la duración cause las vistas |
| H6 | Abrazo voz-atmósfera, sin SFX cómicos | 12 videos de 6 canales medidos: cama continua, grave, fija y sin ducking en 11 | **reformulada**: el procedimiento es del género; la identidad de CuriosaMente está en su material musical |
| H7 | Locución más rápida en ciencia ligera (176) que en historia (145). Entre canales: OverSimplified 204-231, QuantumFracture 181-186, Kurzgesagt 146-172, TED-Ed 124-165 | Subtítulos reales: apellido 136, aztecas 146, Ep1 151, Cristiada 145, planetas 178 | **debilitada**: planetas es la excepción, no la regla. Más probable: ≈ 140-150 ppm estable y planetas acelerado por durar 2:36 |
| H8 | Casa compositora como mecanismo de continuidad | Sin audio nuevo | sin cambios; necesita un mp4 de 2021-2024 |

## 5. Comparación entre los siete canales

Base: 2 videos por canal adicional y 2 TED-Ed nuevos, codificados **en local** (transcripción Whisper + fotogramas cada 15 s + cortes medidos; `03-fichas-audiovisuales/codificacion-claude/`), más las mediciones de sonido (`06-sonido/comparacion-sonora-entre-canales.md`) y la verificación en fotogramas (`03-fichas-audiovisuales/verificacion-fotogramas-etapa-2.md`). Con 2 videos por canal, lo que sigue describe **la muestra**, no al canal entero.

### 5.1 Catálogo (HECHO, listado público del 2026-10-13)

| Canal | Videos | Mediana duración | % > 10 min | Mediana de vistas |
|---|---|---|---|---|
| CuriosaMente | 651 | 8,1 min | 27 % | 454 k |
| TED-Ed | 2.363 | 5,2 min | 14 % | 857 k |
| Kurzgesagt (inglés) | 253 | 9,5 min | 44 % | 11 M |
| OverSimplified (inglés) | 33 | 17,9 min | 79 % | 39 M |
| Academia Play | 625 | 10,3 min | 52 % | 290 k |
| QuantumFracture | 316 | 11,3 min | 58 % | 830 k |
| Destripando la Historia | 167 | 3,2 min | 23 % | 1,95 M |

La duración no explica las vistas entre canales: el canal de videos más largos (OverSimplified, 18 min) y el de más cortos (Destripando, 3 min) son los dos con más vistas por video en español e inglés respectivamente.

### 5.2 Rasgos por canal

| Rasgo | CuriosaMente | TED-Ed | Kurzgesagt | OverSimplified | Academia Play | QuantumFracture | Destripando |
|---|---|---|---|---|---|---|---|
| Arranque | afirmación, pregunta o error ajeno; **pregunta-título ≈ 0:13** | logo + epígrafe + escena; tema parafraseado (0:06-0:49) | dato o escena; tema a 1:02-1:53 | escena irónica; tema tarde (hasta 10:13) | definición directa | mito ajeno o afirmación, en cámara | saludo de marca + "hoy os vamos a hablar de…" |
| Esqueleto | repertorio de 6 tipos | cronología, relato | relato o preguntas encadenadas | relato lineal | cronología, taxonomía | debate, preguntas encadenadas | relato cantado por episodios |
| Protagonista | ninguno o concepto | mítico o ninguno | concepto | **personas reales y países que dialogan** | ninguno, presentador | **el presentador** | personaje mítico |
| Material real | 14 de 15 | 0 de 10 | solo en anuncios | fotos de archivo con flechas | presentador grabado | **abundante** (11 en un video) | creadores al cierre |
| Chistes por minuto | 0,2-0,8 | 0-1,4 | 0,3-1,7 | 1,5-2,2 | 0-0,4 | 0,7-1,2 | 3,0-5,6 |
| Palabras por minuto | 136-178 | 124-165 | 146-172 | **204-231** | 154-166 | 181-186 | ≈ 100-108 (cantado) |
| Cortes duros por minuto | 0-4,5 | 5-16 | 1-4 | 10-12 | 0-1,4 | 1-2 | **27-34** |
| Técnica | 2D plano, mixto, plastilina | 2D con dirección de arte | vectorial plano e isométrico | monigotes + mapas satelitales | **pizarra** (mano que dibuja) | presentador + motion graphics | anime |
| Mascota o figura recurrente | posible chica de intro (por verificar) | no | **pájaros** del canal | monigotes blancos como extras | no | **figura blanca** | los dos creadores |
| Cierre | CTA + patrocinador + tarjeta | frase + tarjeta | frase + tienda propia | chiste + Skillshare | Patreon o membresía | concurso, canales amigos | concierto o gira |

Fuentes: cortes y sonido = MEDICIÓN; arranque, esqueleto, humor, cierre = codificación (transcripción + fotogramas); ppm = transcripción (Whisper ≈ 5 % de error; CuriosaMente con subtítulos reales de la Etapa 1). Las cifras de idiomas distintos no son comparables palabra a palabra (el inglés tiene palabras más cortas).

### 5.3 Qué es de CuriosaMente y qué es del género

| Rasgo | ¿Del género o del canal? | Evidencia |
|---|---|---|
| Cama musical continua, grave, a nivel fijo, sin ducking, 14-22 dB bajo la voz | **del género** (12 de 12 videos hablados medidos, 6 canales) | medición sobre separación Demucs (aproximada) |
| Rango 2-5 kHz vacío en la música | **del género** (14 de 14 medidos) | medición sobre separación Demucs (aproximada) |
| Cerrar vendiendo algo (patrocinio, tienda, membresía, gira) | **del género** (6 de 7; TED-Ed no) | fotograma + transcripción |
| Decir la pregunta-título en los primeros 20 s | **de CuriosaMente** (y en parte QuantumFracture); los demás parafrasean el tema tarde | transcripción |
| Material real con crédito como recurso habitual | CuriosaMente y QuantumFracture | fotograma |
| Escenario continuo sin cortes (cámara que recorre) | familia: CuriosaMente, Kurzgesagt, Academia Play, QuantumFracture | MEDICIÓN |
| Humor | escala propia de cada canal: CuriosaMente está en la **parte baja** (0,2-0,8/min), lejos de OverSimplified y Destripando | codificación |
| Locución | CuriosaMente es de ritmo medio; OverSimplified es el extremo rápido | transcripción |
| Mascota recurrente | común en el género (Kurzgesagt, QuantumFracture, OverSimplified); no en TED-Ed | fotograma |

### 5.4 Advertencia de método

Los 13 primeros videos los codificó la API de Gemini y los 12 de esta sección los codificó Claude con transcripción y fotogramas. Hay diferencias de criterio entre codificadores: en TED-Ed, Gemini anotó el gancho como "epígrafe" y Claude como "escena narrativa" (la que viene tras el epígrafe). Ambos son correctos: el epígrafe es un preámbulo fijo y la escena es el gancho real. Los cortes por minuto de la API no se usan (sobrestiman); se usan los medidos.

## 6. Contraejemplos encontrados

- **Listas** en CuriosaMente (Newton antiguo; 10 mentiras de 2024, con 13 secciones y el montaje más rápido) y en TED-Ed (6 mitos de la Edad Media, 2023).
- **Plastilina** en dos épocas de CuriosaMente (Newton y aranceles 2025): la técnica visual no es fija.
- **Varias voces e invitados reales** en recuadro (Arquímedes con Math2Me, 2022): rompe el "un solo locutor".
- **Personaje-guía de episodio en TED-Ed** (una caca animada conduce la historia de los inodoros): TED-Ed también usa guías, pero no los repite entre episodios.
- **Musical cantado** (Destripando la Historia): sin cama bajo la voz, 27-34 cortes por minuto y el humor más denso de la muestra; es otro formato, con 1,95 M de vistas medianas.
- **Presentador en cámara** como columna del video (QuantumFracture, Academia Play) y **creadores en cámara al cierre** (Destripando): marca personal en vez de mascota.
- **Videos cortos de bajo rendimiento** en CuriosaMente: muchos son saludos, avisos o apoyo al canal, no contenido. Hay que excluirlos al comparar duraciones.

## 7. Referencias de dirección para el sistema propio (hipótesis, no reglas)

Cada punto dice qué se observó, qué hipótesis sugiere y qué **no** implica. Sirven como repertorio de opciones para las etapas 3-5; ninguno es una restricción para nuestro canal.

| # | Observación (fuente) | Hipótesis que sugiere | No implica |
|---|---|---|---|
| 1 | CuriosaMente usa al menos 6 esqueletos distintos; cada canal tiene los suyos (codificación) | el esqueleto puede elegirse según el contenido | que existan esqueletos "correctos" ni que haya que usar estos |
| 2 | CuriosaMente segmenta con rótulos en pantalla (mediana 8 secciones; codificación) | la segmentación visible podría ayudar a seguir videos largos | un número de secciones |
| 3 | CuriosaMente dice la pregunta-título antes del segundo 20; los otros cinco canales nombran el tema más tarde (transcripción) | hay arranques muy distintos que funcionan | que un arranque sea mejor; no hay datos de retención |
| 4 | Las analogías se dibujan de forma literal; seis familias de metáfora (codificación) | la metáfora visual literal es un recurso reutilizable | una metáfora por sección ni por video |
| 5 | Material real con crédito en CuriosaMente y QuantumFracture, nunca en TED-Ed (fotograma, codificación) | es una opción de costo y autoridad | que sea necesario |
| 6 | El humor baja o desaparece en temas trágicos en todos los canales; la densidad va de 0 a 5,6 chistes/min (codificación) | el registro de humor es una decisión de marca | una dosis de humor |
| 7 | La duración se asocia con vistas en CuriosaMente, no entre canales (catálogo) | la duración debe probarse, no fijarse | una duración objetivo |
| 8 | Figuras recurrentes en Kurzgesagt, QuantumFracture y OverSimplified; posible en CuriosaMente (fotograma) | una figura recurrente es una opción de marca | que haga falta una mascota |
| 9 | Cama musical continua, grave, fija, 14-22 dB bajo la voz, en 6 canales (medición aproximada) | es una convención técnica disponible | que la mezcla deba ser así ni que la música sea obligatoria; Destripando no usa cama |
| 10 | Dos familias de montaje: escenario continuo (0-4 cortes duros/min) y plano a plano (5-34) (medición) | el escenario continuo podría ser más fácil de automatizar (INFERENCIA, sin probar) | una cantidad de cortes, transiciones o efectos |
| 11 | Ritmo de locución de 124 a 231 palabras/min según canal e idioma (transcripción) | el ritmo es parte del estilo | un ritmo objetivo |
| 12 | Cara de marca: mascota, presentador en cámara o creadores al cierre (fotograma) | hay varias formas de dar rostro al canal | cuál elegir: es una decisión de la Etapa 5 |

## 8. Pendiente

- Verificar H4 en CuriosaMente con fotogramas de los primeros 15 s de `S6Zxmc1sQnA` y `JGI0nWTK1zE` (no hay archivo local de esos dos).
- Transcribir los 10 CuriosaMente nuevos para medir su ritmo con datos (H7). Necesita archivo local o cuota de la API.
- Audio de la era 2021-2024 de CuriosaMente (H8), si el usuario aporta un archivo.
- Nada de lo pendiente bloquea la Etapa 3.
