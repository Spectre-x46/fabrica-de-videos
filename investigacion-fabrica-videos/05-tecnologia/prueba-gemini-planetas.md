# Prueba controlada: app de Gemini sobre un video de CuriosaMente

Fecha: 2026-10-13. Video: `cO7FrGZed5w` "¿Por qué los planetas son redondos y por qué giran?" (2:36). Herramienta: **gemini.google.com** (app de consumidor, modo "Pro", cuenta del usuario, vía Playwright), un solo turno. Respuesta íntegra sin editar: `03-fichas-audiovisuales/transcripciones/gemini_app_cO7FrGZed5w_prueba1.md`. Tiempo de respuesta ≈ 3 min.

Material propio para contrastar (Etapa 1): 12 fotogramas (`frames/cm_cO7F_sheet.png`, t=0,5,15,30,45,60,75,90,105,120,135,149; el de t=18 es un anuncio) y subtítulos **manuales** del canal (`transcripciones/cm_cO7FrGZed5w.tsv`).

## Prompt (literal)

> Analiza directamente la imagen Y el audio de este video público de YouTube: [URL] (CuriosaMente, "¿Por qué los planetas son redondos y por qué giran?", dura 2:36). No quiero un resumen del contenido: quiero una descripción técnica de su lenguaje audiovisual con marcas de tiempo MM:SS comprobables. Responde en español con estas tablas: (1) CORTES Y PLANOS […] (2) TRANSICIONES […] (3) EFECTOS SONOROS […] (4) MÚSICA […] (5) NARRACIÓN […] (6) SINCRONIZACIÓN […] (7) TEXTO EN PANTALLA […] (8) MOVIMIENTO […]. Regla estricta: marca cada fila como OBSERVADO (lo viste u oíste en el video) o INFERIDO (lo deduces). Si no puedes determinar algo, escribe "no determinable" en lugar de inventar. Al final indica qué partes del video no pudiste procesar.

## Categorías de verificación usadas aquí

- **OBSERVACIÓN DIRECTA**: coincide con un fotograma nuestro o con el texto/tiempo de los subtítulos manuales.
- **MEDICIÓN**: calculado por nosotros a partir de los subtítulos (conteo de palabras, huecos entre líneas).
- **INFERENCIA**: plausible pero no comprobable con nuestro material.
- **DESCONOCIDO / NO VERIFICABLE**: no tenemos medio de comprobarlo.
- **CONTRADICHO**: nuestro material dice otra cosa.

## Contraste fila por fila (selección; la tabla completa de Gemini tiene 21 cortes, 11 transiciones, 5 SFX, 4 música, 6 narración, 5 sincronía, 8 textos, 6 movimientos)

| Sección | Afirmación de Gemini (tiempo, etiqueta que puso) | Nuestra evidencia | Veredicto |
|---|---|---|---|
| Cortes | 00:04 Tierra esférica girando (OBS.) | Fotograma t005: Tierra ilustrada sobre negro | OBSERVACIÓN DIRECTA (el giro no se ve en un fotograma) |
| Cortes | 00:09 cubo / 00:11 tetraedro (OBS.) | Subtítulo 0:08.6 "ninguno es un cubo o un tetraedro"; sin fotograma entre 5 y 15 s | INFERENCIA (coherente con el guion, no vista) |
| Cortes | 00:13 fragmentos rocosos flotando (OBS.) | Fotograma t015: masa de grumos sobre negro | OBSERVACIÓN DIRECTA |
| Cortes | 00:24 video real de agua (NASA) (OBS.) | Fotograma t030: video real de esfera de agua con rótulo "Video: NASA"; subtítulo 0:24.2 | OBSERVACIÓN DIRECTA |
| Cortes | 00:32 burbuja de jabón verde (OBS.) | Subtítulo 0:28.1 "burbujas de jabón"; sin fotograma (30→45) | INFERENCIA |
| Cortes | 00:45 superficie con montaña (OBS.) | Fotograma t045: esfera grumosa + rótulo "Ajuste isostático"; no se distingue una montaña | PARCIAL (plano sí, detalle no verificable) |
| Cortes | 00:59 Oumuamua, representación artística (OBS.) | Fotograma t060: foto de Oumuamua con crédito | OBSERVACIÓN DIRECTA |
| Cortes | 01:08 nebulosa difusa (OBS.) | Fotogramas t075 y t090: imágenes borrosas de nebulosa | OBSERVACIÓN DIRECTA |
| Cortes | 01:27 silueta de patinadora sobreimpresa (OBS.) | Fotograma t090: círculo morado con figura blanca abajo a la izquierda; subtítulo 1:24.0 "como cuando un patinador…" | OBSERVACIÓN DIRECTA (identidad "patinadora" inferida; el ícono es pequeño) |
| Cortes | 01:43 planetas con flechas azules (OBS.) | Fotograma t105: disco con flechas moradas y rótulo "…momento angular" ya visible a los 105 s | OBSERVACIÓN DIRECTA; **el rótulo aparece antes de 01:43** (al menos a 1:45; nuestro fotograma de 1:45 lo muestra, así que el tiempo es compatible) |
| Cortes | 01:49 planetas alineados sobre fondo claro (OBS.) | Fotogramas t120, t135: planetas sobre fondo beige | OBSERVACIÓN DIRECTA |
| Cortes | 02:17 logo y créditos (OBS.) | Fotograma t149: tarjeta final | OBSERVACIÓN DIRECTA |
| Transiciones | 11 filas, 10 marcadas INFERIDO por el propio Gemini ("corte seco", "fundido") | Sin fotogramas consecutivos no podemos verificar ninguna | NO VERIFICABLE (Gemini fue honesto al etiquetarlas) |
| SFX | 5 filas, todas "no determinable" salvo 02:02 "posibles impactos" (INFERIDO desde la palabra "guamazos") | — | **Gemini no procesó audio**: lo dice al final ("el flujo continuo de audio no pudo procesarse") |
| Música | "pista de fondo ininterrumpida 00:00-02:36" (INFERIDO); carácter y volumen "no determinable" | Ninguna | NO VERIFICABLE; probablemente inferido del género |
| Narración | Voz masculina, registro medio (OBS.) | Créditos del canal: Javier Lacroix | Coherente, pero si no procesó audio, es inferencia |
| Narración | 130-140 ppm (INFERIDO) | MEDICIÓN: 431 palabras en subtítulos / ~2:27 de habla ≈ **175 ppm** | CONTRADICHO (subestima ~25 %) |
| Narración | Pausa 01:04-01:05 (OBS.) | Subtítulos: 1:03.1 "…forma de pepino" → 1:05.0 "Y ¿por qué…": hueco compatible con ~1 s | INFERENCIA plausible |
| Narración | Pausa 02:11-02:16 (OBS.) | Subtítulos: 2:10.6 "En el caso de Venus…" → 2:14.4 "…al Sol, decidió quedarse ¡Curiosamente!" → 2:17.1: habla continua | **CONTRADICHO** |
| Narración | Entonación jocosa 01:01-01:04 "mira qué a gusto… pepino" y 02:00-02:03 "se puso loco… guamazos" (OBS.) | Subtítulos 0:58.5 "(Mira, que a gusto)", 1:03.1 "pepino", 1:56.6-2:02.4 "se puso loco… guamazos": tiempos correctos | OBSERVACIÓN DIRECTA del texto; el tono es INFERENCIA (sin audio) |
| Sincronía | "ajuste isostático" dicho cuando aparece el texto (00:43) | Subtítulo 0:39.0 inicia la frase, término al final de la línea; fotograma t045 muestra el rótulo | OBSERVACIÓN DIRECTA (±3 s) |
| Sincronía | "conservación del momento angular" con rótulo morado (01:43) | Subtítulo 1:43.3; fotograma t105 rótulo visible | OBSERVACIÓN DIRECTA |
| Texto | 00:24 "Video: Nasa + enlace archive.org" | Fotograma t030: "Video: NASA" visible; el enlace archive.org no se lee en nuestra resolución | PARCIAL |
| Texto | 00:37 "Tensión superficial" | Subtítulo 0:32.6 menciona el término; sin fotograma | INFERENCIA |
| Texto | 00:59 "Asteroide interestelar Oumuamua / Representación artística / NASA" | Fotograma t060: "Asteroide interestelar Oumuamua / Representación artística" (NASA no legible) | OBSERVACIÓN DIRECTA |
| Movimiento | 6 tipos (rotación, atracción, deformación, remolino, loop de personaje, rotaciones independientes) (OBS.) | Imposible de verificar con fotogramas fijos; coherentes con el guion | NO VERIFICABLE |

## Resultado

1. **Lo visual, Gemini lo hace bien y con tiempos fiables (±3 s)**: 12 de 12 planos contrastables coinciden con nuestros fotogramas; detectó 9 planos que nuestros fotogramas cada 15 s se perdieron (cubo, tetraedro, burbuja, "Tensión superficial", patinadora). Para cortes, texto en pantalla y sincronía palabra-imagen es **mejor que nuestro método** y sustituye la captura manual.
2. **El audio NO se procesó.** La app lo declara explícitamente al final; los SFX quedaron "no determinable", la música "inferida", y dos afirmaciones sobre narración son erróneas (ritmo subestimado 25 %, una pausa inexistente). Las etiquetas OBSERVADO en voz y pausas son, por tanto, inferencias disfrazadas: **no confiar en la autoetiqueta del modelo; verificar siempre contra transcripción y fotogramas.**
3. **Las transiciones las marcó INFERIDO él mismo**: con 1 fotograma por segundo no distingue corte de fundido. Para transiciones hace falta o bien fps alto (API estática con `fps` 5-10 en segmentos cortos) o bien medición sobre archivo (reel-analyzer-style), que exige tener el archivo.
4. Por tanto, para **SFX, música, entonación y pausas** la app de consumidor no resuelve el problema. Queda por probar la **API oficial** (la documentación afirma que procesa el audio a 1 kbps mono, 32 tokens/s) con el script `herramientas/gemini_video_api.py`, que no se ejecutó por falta de `GEMINI_API_KEY`. Si la API tampoco entrega SFX fiables, la única vía rigurosa es medir (RMS, LUFS, detección de eventos) sobre archivos que tengamos derecho a procesar: nuestros propios renders, o videos con licencia/permiso.

## Clasificación de lo aprendido

- HECHO VERIFICADO: la app de Gemini, con esta cuenta y este video, devolvió una línea de tiempo visual correcta y declaró no haber procesado el audio.
- HECHO VERIFICADO: ritmo de narración ≈175 ppm (medido sobre subtítulos manuales; margen ±10 por conteo de números y signos).
- INFERENCIA: la app usa fotogramas + transcripción para URLs de YouTube, no la pista de audio.
- HIPÓTESIS: la API oficial en modo estático sí entrega observaciones de audio (SFX, música) con tiempos; costo ≈ US$0,05-0,10 por video de 6 min o gratis en nivel gratuito.
- DESCONOCIDO: SFX y música reales de este video.

---

# Parte 2: API oficial de Gemini (misma sesión, tras recibir la clave)

Script: `herramientas/gemini_video_api.py` (Interactions API, modo estático, salida JSON). Modelo `gemini-3.8-flash`. Tres llamadas sobre el mismo video; resultados crudos en `05-tecnologia/api-gemini/`:

| Llamada | Parámetros | Tokens entrada / salida | Costo (nivel gratuito) |
|---|---|---|---|
| A | fps 1, video completo (156 s) | 14.571 (video 14.188) / 2.186 | US$0 (de pago sería ≈ US$0,02) |
| B | idéntica a A (test-retest) | 14.571 / 2.397 | US$0 |
| C | fps 2, recorte 0-70 s | 11.374 / 1.800 | US$0 |

Nota: 14.188 tokens de video / 156 s ≈ 91 tokens/s, coherente con la documentación para resolución por defecto (66/frame + 32/s de audio): **el audio sí entró al modelo**. Los `start_offset`/`end_offset` deben pasarse como cadenas `"70s"` (el SDK 2.30 rechaza enteros).

## Estabilidad entre llamadas (MEDICIÓN sobre las tres salidas)

| Sección | A | B | C | Veredicto |
|---|---|---|---|---|
| Cortes | 00:03 00:11 00:23 00:39 00:44 00:53 00:59 01:03 01:05 01:07 01:48 02:17 | 00:03 00:11 00:23 00:39 00:53 00:58 01:02 01:05 01:08 01:48 02:16 | 00:02.8 00:05.0 00:11.2 00:23.2 00:38.5 00:44.8 00:52.5 00:58.8 01:02.0 01:04.8 | **Estable ±1 s**; con fps 2 aparece un corte adicional a 00:05 y décimas de segundo. Todos los cortes coinciden con nuestros fotogramas donde los hay |
| Texto en pantalla | 7 rótulos | mismos 7, mismos tiempos (±1 s) | mismos 5 del tramo | **Estable**; coincide con fotogramas t030, t045, t060, t105, t149 |
| Pausas > 1 s | 01:04-01:06, 02:16-02:18 | idénticas | 00:02.0-00:03.2, 01:04.2-01:05.4 | **Estable**; la de 00:02 coincide con el hueco 0:00.1→0:03.2 de los subtítulos; la de 02:16 cae tras "¡Curiosamente!" (2:14.4) y antes de la invitación (2:17.1): plausible. Corrige el error de la app (2:11-2:16) |
| Entonación | pregunta 00:00; chiste 01:01; pregunta 01:05; chiste 02:01 | igual (01:02) | igual + "acotación" 01:02.5 | **Estable** y coincide con los paréntesis del guion |
| Ritmo (ppm) | 145 | 135 | 140 | **Subestima**: medición sobre subtítulos ≈ 175 ppm. No usar el ppm del modelo; calcularlo nosotros |
| Música | 00:00-02:17 cama "orquestal ligera, pizzicato" + 02:17-02:35 jingle "electrónico" | 00:00-02:16 "acústica, ukelele/marimba" + jingle "silbido y sintetizador" | 00:00-01:10 "sintetizadores lúdicos, percusión electrónica" | **Estructura estable** (cama bajo narración + jingle de cierre a 02:17); **instrumentación NO fiable** (tres descripciones distintas) |
| SFX | 9 eventos | 7 eventos | 4 eventos (en 70 s) | **Parcialmente estable**: ver tabla siguiente |

## Efectos sonoros: solo cuentan los que aparecen en ≥ 2 de 3 llamadas

| Tiempo | A | B | C | Imagen (fotogramas/guion) | Veredicto |
|---|---|---|---|---|---|
| 00:08-00:10 | "pop" de transformación + golpe seco | pop / elástico | deformación cómica + whoosh/chasquido | Tierra → cubo → tetraedro (guion 0:08.6) | **SFX confirmado** (3/3) |
| 00:12-00:14 | impactos y crujidos rocosos | golpeteos secos / clics | impactos rocosos | Fragmentos juntándose (fotograma t015) | **SFX confirmado** (3/3) |
| 00:22 | destello / brillo mágico | — | — | masa se vuelve esfera | 1/3: no confirmado |
| 00:27-00:30 | goteo / inyección líquida | succión / inyección | — | Video NASA del agua (t030) | 2/3 con descripción coherente: **probable** (C no lo reporta pese a cubrir el tramo) |
| 00:46-00:49 | — | fricción / movimiento mecánico | piedras rodando | "los fragmentos… se caen o empujan" (0:44.9-0:49.6) | 2/3: **probable** |
| 01:03 | deslizamiento / chirrido cómico | — | — | asteroide pepino | 1/3: no confirmado |
| 01:27 | silbido de giro rápido | whoosh / aceleración | (fuera del recorte) | ícono de patinadora (t090) | 2/2 posibles: **confirmado** |
| 02:06 | golpe de impacto cómico | golpes contundentes | (fuera) | "sendos guamazos" (2:02-2:07) | 2/2: **confirmado** |
| 02:17 | campana/arpa de marca | jingle / acorde final | (fuera) | logo (t149) | 2/2: **confirmado** (audio de marca) |

## Conclusiones de la prueba (etiquetadas)

- HECHO VERIFICADO: la API procesa el audio (tokens de video coherentes con 32 tok/s de audio) y devuelve eventos sonoros con tiempos; la app de consumidor no lo hizo.
- MEDICIÓN: entre llamadas idénticas, los cortes, rótulos, pausas y cambios de entonación se repiten con ±1 s; los SFX se repiten en 6 de 9 posiciones; las descripciones de instrumentación musical no se repiten.
- INFERENCIA: para SFX conviene **votar con 3 llamadas** (o 2 llamadas + fps 2 en tramos cortos) y aceptar solo coincidencias; las descripciones del sonido deben tratarse como categoría gruesa ("golpe", "whoosh", "pop", "jingle"), no como identificación precisa.
- INFERENCIA: el modelo subestima el ritmo de habla de forma sistemática (135-145 vs 175 medidos); calcularlo desde subtítulos.
- DESCONOCIDO: si los SFX "confirmados" existen realmente (no hay verdad de referencia sin escuchar el audio). Propuesta de control: pedir al usuario que escuche solo los 9 instantes de la tabla (≈30 s en total) y marque sí/no; eso calibra la precisión del método con costo mínimo.
- HIPÓTESIS: este protocolo (API estática fps 1 ×3 + fps 2 por tramos para transiciones + subtítulos + fotogramas propios) es suficiente para describir el lenguaje audiovisual de la muestra de Etapa 2 a costo ≈ US$0 (gratuito) o ≈ US$0,05-0,10 por video de 6 min en nivel de pago.

Limitación que persiste: las **transiciones** (corte vs fundido) siguen sin verificación independiente; con fps 2 el modelo reporta décimas de segundo pero no tenemos manera de comprobarlas salvo grabar más fotogramas alrededor de cada corte (posible con nuestra rutina de Playwright: capturar t-0,5 s, t, t+0,5 s para cada corte reportado).

---

# Parte 3: calibración con escucha humana (OBSERVACIÓN DIRECTA)

El usuario escuchó los 9 instantes propuestos (`api-gemini/cO7FrGZed5w_escucha_humana.md`). Resultado frente a las tres llamadas a la API:

| Instante | API (votos de 3) | Humano | Veredicto |
|---|---|---|---|
| 0:08-0:10 pop/chasquido | 3/3 | **NO hay sonido** | **Falso positivo pese a unanimidad** |
| 0:12-0:16 rocas | 3/3 | SÍ | Verdadero positivo |
| 0:22 destello | 1/3 | NO | Falso positivo (descartado por votación) |
| 0:27-0:30 goteo/succión | 2/3 | NO | **Falso positivo con mayoría** |
| 0:46-0:49 fricción/piedras | 2/3 | NO (pero SÍ a 0:51, piedra rodando) | Verdadero con desfase de 2-5 s |
| 1:03 chirrido | 1/3 | NO | Falso positivo (descartado) |
| 1:27 whoosh | 2/2 | NO | **Falso positivo con mayoría** |
| 2:06 impacto | 2/2 | SÍ ("bounce" de pelota pequeña) | Verdadero; la descripción "golpe contundente" exagera: es suave |
| 2:17 jingle | 2/2 | SÍ (cierre "animoso") | Verdadero |

Métricas (MEDICIÓN sobre 9 instantes): la API acertó en 4 (uno con desfase) y se equivocó en 5. Con la regla "≥2 de 3 votos" quedan 7 candidatos, de los cuales 4 son reales: **precisión ≈ 57 %**; la unanimidad no protege (0:08 fue 3/3 y falso). No hay dato de exhaustividad (el humano solo escuchó los instantes propuestos; pueden existir SFX que la API no listó).

Música: el humano describe "una atmósfera muy ligera, como algo de música, todo el video, siempre suave". Ninguna de las tres descripciones de la API (orquestal con pizzicato; ukelele/marimba; sintetizadores con percusión) corresponde a eso. **La caracterización musical de la API es inservible** para este video.

## Conclusión revisada (sustituye a la hipótesis de la Parte 2)

- HECHO VERIFICADO: para **imagen, estructura, texto en pantalla, pausas y entonación** la API es fiable y reproducible; para **SFX** inventa eventos "cómicos" donde no los hay (parece completar lo que el guion sugiere: "cubo", "pepino", "patinador") y describe mal la intensidad; para **música** no es fiable.
- INFERENCIA: el modelo tiende a proyectar el diseño sonoro que *esperaría* en un video educativo animado, no el que hay. Riesgo grave para nuestro objetivo, porque es exactamente la capa que queremos aprender.
- DECISIÓN METODOLÓGICA para la Etapa 2: la API se usa para la línea de tiempo visual y verbal (sustituye y mejora la captura de fotogramas cada 15-30 s); el diseño sonoro (SFX, música, mezcla) se documenta con **escucha humana guiada**: por video, el usuario escucha 60-90 s en 4-5 instantes elegidos por nosotros (cortes clave, chistes, cierre) y responde una lista de sí/no + 3 preguntas abiertas. Las respuestas de la API sobre audio se guardan solo como HIPÓTESIS a confirmar.
- HALLAZGO sobre CuriosaMente (este video; OBSERVACIÓN DIRECTA del usuario): diseño sonoro **minimalista**: una cama atmosférica muy ligera continua, 3-4 efectos diegéticos discretos en 2,5 min (rocas, piedra rodando, un "bounce"), y un cierre más animoso. Es lo contrario de lo que sugieren los repos de "faceless videos" (SFX en cada corte). HIPÓTESIS a comprobar en más videos del canal.

---

# Parte 4: medición sobre el archivo local

Ver `medicion-audio/informe-medicion-audio.md`. Resumen: la medición coincide con la escucha humana (golpes solo en 2:06 y 2:09; nada medible en 0:08, 0:22, 0:30, 1:03, 1:27) y desmiente las descripciones musicales de la API; añade lo que ni el modelo ni el oído dan con precisión: −24,3 LUFS, LRA 4,1 LU, cama a −2,4 dB de la voz, cierre a 120 bpm, dos golpes separados 2,6 s, y solo 2 cortes duros detectables en todo el video.
