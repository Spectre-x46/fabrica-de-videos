---
name: direccion-locucion
description: Dirección de la narración de los videos de la fábrica. Convierte el guion en un guion de locución por párrafos con intención (informa, sorpresa, lista, remate, pregunta, escalada, giro, aparte, reflexión, cierre), genera la voz con el clon del usuario (ElevenLabs v4) o con Gemini TTS, cuida que el narrador suene continuo, natural y con acento chileno, mide la interpretación frase a frase contra CuriosaMente y guía la escucha del usuario, que decide. Úsala al crear o cambiar la voz de cualquier minuto o episodio, y cuando el usuario diga «la voz suena plana / exagerada / con otro acento / susurrada», «mejora la locución», «que la voz conduzca».
---

# Dirección de locución

**Meta: que la voz no solo explique, sino que conduzca el video, como un narrador envolvente que es siempre la misma persona.** Lo informativo fluye; las preguntas, sorpresas y remates se notan en el dibujo de la frase, no en un cambio de registro; las pausas marcan las ideas. Acelerar el audio en bloque no es dirigir: se acelera también lo que necesita respirar.

**La voz es la del usuario:** clon «Felipe Contando» (`pPL1kwAsGwZXFd98sEPN`, 06-11-2026), chileno, hecho con 2:36 de Felipe **contando** historias (la muestra de «Felipe Nueva Prueba» más un refuerzo de 2 min con preguntas y emociones, `investigacion-fabrica-videos/medidas/pruebas/E4-clon/texto-refuerzo.md`). Ganó a ciegas a los clones anteriores; el B se hizo leyendo el párrafo estándar de ElevenLabs y por eso «leía». Lo que suene a otra persona es un error, aunque mida bien: un acento de España, susurros o entusiasmo de locutor comercial. El juicio final es siempre su oído (§7).

## 1. Referencia medida (CuriosaMente: `investigacion-fabrica-videos/05-tecnologia/medicion-audio/informe-medicion-audio.md` §8 y `12-direccion-audiovisual/locucion-curiosamente.md`)

- **Velocidad:** 145-175 palabras/min. La fluidez viene de micro-pausas regulares (0,5-0,9 s), no de no parar.
- **Pausas estructurales:** 1,2-2 s, solo en los cambios de sección y después de los remates.
- **Entonación:** rango de más de una octava (unos 12,5 semitonos). Los remates suben (+8 a +15 st). Las preguntas suben, o caen si anuncian una sección.
- **Apartes cómicos:** secos (deadpan), con voz plena, unos 3,6 dB más bajos y cayendo unos 12 st al final. **No susurra:** cero susurros en 27 min de cuatro videos.
- **Continuidad del narrador** (medido el 15-10-2026 en cuatro videos):
  - la expresión vive *dentro* de la frase (10-12 st de rango por oración);
  - entre frases, la base apenas se mueve: salto de tono p90 de 3,7-4,6 st y de nivel de 1,5-2,6 dB;
  - los saltos grandes tienen motivo estructural: título, listas, encabezados de sección, marca. Nunca el remate de un dato.
- **Enlace:** oraciones de una misma idea separadas por unos 0,15-0,3 s. 0,5-0,8 s en listas y cambios de idea; más de 1 s, solo en secciones.
- **Acento del usuario** (sus tomas, Chile): seseo (la c/z como s) y **s final aspirada** (−17/−19 dB frente a la s plena). CuriosaMente (México) pronuncia la s final completa; España dice θ (c/z −11/−12 dB). Son huellas que se pueden medir con `analizar_locucion.py`.

Son referencias, no metas ni reglas. Un tema grave pide otra energía. La medición señala dónde escuchar; no decide.

## 2. Flujo

**Registro histórico de gasto (18-10-2026; no tarifa vigente).** La decisión del usuario fue «estamos gastando créditos como loco». En esa sesión se observaron unos 330 créditos por minuto y se anotó una cuota Starter de 40.000; ambos valores son históricos y no deben usarse para presupuestar una generación nueva. El gasto grande no es la voz final, sino regenerar el episodio entero en cada versión del texto: el ep. 001 gastó unos 5.900 en tres escuchas completas.
- **Escucha de historia** (ritmo, humor, desenlace): con la voz genérica de Gemini (disponibilidad y cuota no verificadas actualmente), **un bloque por escena** (unas 8 peticiones en la prueba histórica, sin asumir una cuota actual). Aquí el acento no se juzga.
- **Clon una sola vez**, cuando el texto esté aprobado. Las correcciones regeneran solo el párrafo afectado (la caché reutiliza peticiones efectivas sin cambios; los 60-130 créditos por arreglo fueron observaciones históricas).
- **Antes de generar**, reescribir las frases de riesgo de acento: números largos («mil novecientos noventa» → «el año noventa») y nombres extranjeros (mejor en pantalla que en la voz). En el ep. 002 la θ española se oyó justo ahí (0:52), aun con `--seseo`.
- Correr siempre `--estimar` antes de generar y declarar caracteres/peticiones. Si no hay tarifa verificable, dinero y créditos observados son desconocidos (`null`), nunca cero ni una extrapolación histórica. La generación real exige límites explícitos.


1. **Guion de locución** (`<proyecto>/guion-locucion.md`): una línea por **párrafo o idea** (2-4 oraciones), no por frase. Un bloque continuo suena más natural: el modelo enlaza las oraciones, respira y mantiene el acento. En las pruebas históricas Gemini admitía 10 peticiones al día por modelo; no se asume esa cuota actualmente. Los encabezados `## Sxx` marcan escenas.
   ```
   {apertura>informa>sorpresa>lista>remate} Imagina… <short pause> … Un tipo vestido de murciélago. (tempo 1.1)
   {aparte} Bueno, nadie se arrodillaba frente a Batman. <short pause> Al menos, no la mayoría. (ganancia -3.5) (pausa 0.6)
   ```
   - Las intenciones se encadenan en el orden en que ocurren dentro del bloque.
   - En el texto: puntuación, `…`, `<short pause>` y `<long pause>`, que el TTS respeta a medias.
   - Lo que va entre paréntesis lo **garantiza el código**: `tempo` sin cambiar el tono, `ganancia` en dB y `pausa` después del bloque.
   - **La intención se escribe primero en el texto:**
     - frases cortas para el remate;
     - «…» para la duda;
     - el orden de las palabras para la sorpresa;
     - para el aparte, «Ah,» o «Bueno,» seguido de una frase seca.
   - `ganancia` es para casos excepcionales: subir un aparte susurrado para compensarlo produjo saltos de ±6 dB.
2. **Generar** (caché por bloque: solo se regenera lo que cambió):
   - **Voz del usuario (clon ElevenLabs, recomendado):**
     - Comando: `.venv-analisis/bin/python -I fabrica/herramientas/voz_dirigida.py guion-locucion.md audio/voz.wav --proveedor elevenlabs --voz pPL1kwAsGwZXFd98sEPN --modelo eleven_v4 --sin-etiquetas --seseo`.
     - **Voz base: «Felipe Contando»** (`pPL1kwAsGwZXFd98sEPN`). «Felipe Nueva Prueba» (`ddFRCaP8XHBLRrtfPghu`) quedó bloqueada pidiendo verificación tras agregarle muestras; B «Chilean 30' Grave» (`jtekZclmp9G5uNmtvqRE`) es la de los episodios 001-003.
     - **El acento argentino aparece al azar** (E6-E8): el clon copia el timbre y la forma de contar, pero cada petición puede derivar al acento rioplatense; más muestra lo reduce, no lo elimina. La estabilidad alta (0,8) y `eleven_v2` lo empeoran. **Por defecto, una sola toma** (Felipe, 06-11-2026: «ya sabes que está funcionando mejor, no deberíamos gastar en comprobar»). Después se mide el acento con `acento_locucion.py` y se regeneran solo los párrafos marcados (c/z cerca de −15 dB, «s» con centroide cerca de 4,7 kHz), cada uno en su propia carpeta para que la caché no repita la petición. Las **dos tomas completas** con escucha a ciegas (`fabrica/herramientas/escucha_tomas.py`) quedan para cuando Felipe oiga acento ajeno. En el 004, las dos tomas solo diferían en un párrafo cada una. Pendiente de probar para no pagar tomas de más: encadenar audio (`previous_request_ids`) a partir de un primer párrafo aprobado, y fijar `seed`.
     - **Para reforzar el clon:** la app del teléfono solo graba segundos; Felipe graba con la grabadora del sistema (2-3 min contando, con preguntas y emociones), lo sube a Drive y se agrega por API (`/v1/voices/add` con todas las muestras; agregar a una voz existente con `/edit` puede dejarla bloqueada en verificación).
     - **Un bloque por párrafo completo, sin `(pausa N)` salvo las 3-5 pausas dramáticas del episodio.** Prueba E2 (05-11-2026): la voz armada por frases con pausas añadidas sonó a «alguien leyendo» y Felipe la descartó; el mismo texto en un solo bloque ganó. Ver `investigacion-fabrica-videos/medidas/pruebas/README.md`.
     - Evitar «…» dentro del bloque: en E2 indujo un susurro casi inaudible.
     - Ni la estabilidad (0-0,5) ni el convertidor voz a voz desde otra voz resolvieron la falta de ánimo (E2b, voz a voz). Lo resolvió regrabar el clon contando.
     - Cada bloque lleva el anterior y el siguiente como contexto (`previous_text`/`next_text`).
     - **Sin etiquetas de actuación por defecto** (`--sin-etiquetas`). En la escucha v1 del ep. 001:
       - `[excited]` y `[playfully]` subieron frases enteras 6-10 st (sonaron exageradas);
       - `[whispers]` rompió la atmósfera y contagió a la frase siguiente por el contexto.
     - Una etiqueta (tabla `ETIQUETAS_11`) solo con una razón narrativa que se pueda decir en una frase, y probada en esa línea.
     - **`--seseo` (recomendado desde el ep. 002, desde la primera generación):** escribe c(e,i)/z como s *solo* en el texto que recibe ElevenLabs. Una s escrita no puede salir como θ. En el ep. 001 corrigió la θ que el usuario oyó a los 0:58. Por línea: `(seseo 1)`.
     - `--estabilidad`: la voz trae 0,5. Más alto = más cerca de su forma natural de hablar y del acento de la muestra, a costa de menos variación. Elegirla con la prueba del paso 2b, no a ciegas.
     - El minuto de prueba conserva su guion frase a frase: `bash fabrica/prueba-motores/producir_minuto.sh <etiqueta> [voice_id]`.
   - **Gemini (voz genérica; cuota y precio actuales no verificados):** `… guion-locucion.md audio/voz-dirigida.wav --modelo gemini-3.8-flash-tts [--respaldo gemini-3.8-flash-lite-tts]`. Un bloque por línea; la cifra histórica de 10 peticiones/día no es un límite vigente verificado.
   - **Antes de gastar** (episodios y textos nuevos):
     - `python3 -I fabrica/costos/costos.py saldo`;
     - `voz_dirigida.py … --estimar` (peticiones efectivas sin caché, caracteres y vecinos afectados; sin API ni lectura de claves);
     - `--hasta N` para calibrar con las primeras frases;
     - `--registro PROYECTO` identifica el proyecto en el diario JSONL de intentos. Ya no atribuye diferencias del saldo global a esa corrida ni escribe consumos ficticios en el CSV histórico.
     - Medido el 15-10-2026: **≈ 0,43 créditos por carácter, ≈ 350 por minuto de audio**. El retraso de 30-90 s fue histórico. El flujo actual registra estimación y resultado por intento, sin esperar un saldo global ni interpretarlo como consumo propio.
   - **2b. Prueba corta antes de un cambio de método** (estabilidad, etiquetas, párrafos o frases):
     - generar 2-3 variantes del mismo párrafo representativo (unos 1.000 caracteres; los 450 créditos por variante fueron una observación histórica);
     - medirlas con `analizar_locucion.py`;
     - dárselas al usuario en un MP3 corto para comparar. Solo entonces regenerar el resto.
   - **Escucha de un episodio** (la historia antes de las imágenes): `fabrica/herramientas/cronometrar_locucion.py <guion-locucion.md> <voz.wav> --transcribir --mp3 escucha.mp3`. Da la duración real por escena (encabezados `##`), las frases donde lo oído difiere de lo escrito y un MP3 con capítulos. Ejemplo: `fabrica/episodios/001-arqueologos-del-futuro/locucion/`.
3. **Alinear y pausas de diseño:**
   - `.venv-whisper/bin/python -I escena/alinear.py audio/voz-dirigida.wav`
   - `python3 -I escena/tiempos.py audio/voz-dirigida.wav escena/respiros-<voz>.json`, donde el JSON es `{ancla: segundos}` con los silencios estructurales que el TTS no dejó.
4. **Medir:** `.venv-analisis/bin/python -I fabrica/herramientas/medir_locucion.py audio/voz_final.wav escena/palabras_final.json --aparte INI FIN`. Compara palabras por minuto, pausas, rango y nivel del aparte con §1.
   - **Acento por sonido:** `.venv-analisis/bin/python -I fabrica/herramientas/acento_locucion.py voz.wav palabras.json --segmentos voz.segmentos.json`. Por párrafo:
     - c/z frente a s: θ de España ≈ −15 dB; tú ≈ 0;
     - color de la s: apical de España ≈ 4,7 kHz; tú ≈ 5,8 kHz;
     - s final aspirada.
     - Calibrado con las tomas del usuario, CuriosaMente, Academia Play y QuantumFracture.
     - Para confirmar un caso, ver el perfil de la palabra: un tramo fricativo fuerte de unos 60 ms es s.
     - **Falsos positivos conocidos:** «aparecer» y sus formas; «vez» ante vocal (es la aspiración chilena); s graves que en realidad son aspiradas («hasta», «nuestras»).
   - **Interpretación frase a frase:** `.venv-whisper/bin/python -I fabrica/herramientas/palabras_whisper.py voz.wav palabras.json` y luego `.venv-analisis/bin/python -I fabrica/herramientas/analizar_locucion.py voz.wav palabras.json --segmentos voz.segmentos.json --frases`. Mide:
     - saltos de tono y nivel entre frases;
     - susurros (poca voz sonora);
     - pausas;
     - marcas de acento por línea: c/z como θ, s final plena o aspirada.
     - Compararlo con §1 y con `investigacion-fabrica-videos/12-direccion-audiovisual/datos/locucion/` (CuriosaMente, España, tomas del usuario).
5. **Escuchar (§7):** la medición no reemplaza al oído. El usuario decide.

## 3. Intenciones (dirección corta para el TTS + pausa después)

| Intención | Cómo se dice | Pausa |
|---|---|---|
| apertura | invita a imaginar, algo de misterio, sin prisa | 0,45 |
| informa | energía y fluidez, unas 175 palabras/min, ideas encadenadas | 0,30 |
| sorpresa | el asombro crece y se abre en la palabra clave | 0,55 |
| lista | elementos nítidos y breves, cada uno subiendo levemente | 0,35 |
| remate | último elemento con gracia, una sonrisa en la voz, subiendo | 0,65 |
| pregunta | pregunta genuina, con intriga, sube al final | 0,85 |
| escalada | cada frase un poco más intensa que la anterior; la última, abierta | 0,30 |
| giro | revelador, algo más lento, cómplice; deja caer la pregunta | 1,00 |
| aparte | seco, con voz plena, apenas más bajo, cae al grave; humor contenido. **Nunca susurrado** | 0,40 |
| reflexion | más cercano y pausado, sincero | 0,45 |
| cierre | lento y firme, peso en las últimas palabras | 1,20 |

La tabla vive en `voz_dirigida.py` (`INTENCIONES`). Si cambias una intención, cambia ahí.

- **Gemini** recibe la columna «cómo se dice» como estilo.
- **ElevenLabs sin etiquetas** solo usa la pausa. La intención la llevan el texto y el contexto, así que sirve sobre todo para escribir y revisar el guion de locución: ¿esta frase, escrita así, ya suena a sorpresa?
- **Sorpresa y remate:** se notan dentro de la frase (subida en la palabra clave, una pausa antes), no subiendo la frase entera.

## 4. Aprendido (14-10-2026)

- **Con `generateContent`, el TTS leyó en voz alta las instrucciones.** El estilo va en `speech_metadata.style` del endpoint **Interactions**; ahí el texto se trata como transcripción literal.
- **El TTS interpreta, pero no obedece con exactitud.** Con la dirección sola, el ritmo apenas subió (124 → 132 palabras/min) y el aparte no bajó (−0,2 dB). Con tempo por bloque, ganancia del aparte y pausas de diseño: 136-140 palabras/min con las pausas incluidas, aparte a −3,1 dB y tres pausas estructurales de hasta 1,6 s.
- **Cuota gratuita:** 10 peticiones/día por modelo. Para un episodio de 10 min (unos 30-40 bloques) hará falta el nivel de pago (unos 0,15 USD por video según el precio de lista) o repartir la generación en varios días.
- La voz es **provisional** (Gemini, voz Orus). Con un clon de la voz del usuario o con Ignacio de ElevenLabs, el guion de locución y el código de §2 son los mismos; solo cambia el generador.

## 5. Clon de la voz del usuario (14-10-2026)

- **Clon:** "Chileno +30" (`Zz9DwrzZpou33eWB1sYS`), clonación instantánea en ElevenLabs Starter.
- **Parecido** (`fabrica/herramientas/comparar_voces.py`, misma frase dicha por él y por el clon, escala de 0 % = otra persona a 100 % = él mismo en otro tramo): **Eleven v4 88 %**, Multilingual v2 81 % (más opaco en 3-8 kHz).
- **Muestra** (`fabrica/herramientas/analizar_muestra_voz.py`): ruido −54 dB (relación voz/ruido 45 dB), sin sala ni recortes, banda hasta 16 kHz. Pero el nivel es muy alto (−9,7 LUFS) y está comprimida (LRA 3,3 LU, probable control automático de ganancia del navegador), y el texto leído era un relato con jerga mexicana.
- **Locución dirigida del minuto:** 132 palabras/min, rango de 12,4 st (CuriosaMente: 12,5), aparte a −4,9 dB (CuriosaMente: −3,6). Costó unos 340 créditos de 40.000.
- **La saturación que oyó el usuario era la muestra:** demasiado fuerte y comprimida, sin recortes. El clon anterior entrega −12 LUFS con picos de −0,3 dBFS: hereda el nivel de la muestra.
- **Tomas con el teléfono** (dos clones, A "Chilean Men 30's" `WJueQxWChZYQJBe2M1YW` y B "Chilean 30' Grave" `jtekZclmp9G5uNmtvqRE`, 30 s del texto de prueba de ElevenLabs cada uno):
  - nivel correcto (−18/−19 LUFS, picos −0,9), sin recortes y más dinámica (LRA 4-5 LU);
  - los clones salen a −18/−21 LUFS con 2-4 dB de margen;
  - parecido contra las tomas nuevas: A, de 89 % a 112 %; B, de 101 % a 112 % (cada uno favorece su propia toma); el anterior, de 78 % a 83 %;
  - el usuario las oyó "bastante mejor" y muy parecidas entre sí. La A trae algo menos de aire (medido y oído).
  - Prueba: `fabrica/prueba-motores/resultados/v7-voz-telefono/`.
- **Elección (14-10-2026):** con el minuto completo en las dos voces (`resultados/v7-A`, `v7-B`), el usuario eligió **B como base** y deja A como alternativa.
- **No limpiar la salida del clon.** Se probó restar el "aire" que el clon copia de la toma (una cola brillante tras cada palabra), emparejar el nivel entre tramos y comprimir. Las mediciones mejoraban (−3 a −8 dB de aire; tono ±1 dB), pero **al oído del usuario la voz quedó robótica**: prefirió las originales. El aire es parte de lo que suena humano. Si molesta, se corrige en la grabación de la muestra, no después.
- **Para mejorar el clon:** grabar 2-3 min con el teléfono o un micrófono a un palmo de la boca, en una pieza con muebles o telas. Que los picos queden cerca de −6 dB, sin control automático de ganancia (en el teléfono, la app de grabadora y no una llamada). Leer en su forma natural un texto **del tipo de narración del canal** (divulgación, con preguntas, asombro y algún aparte de humor), no un relato con jerga ajena.

## 6. Episodio largo con el clon (15-10-2026)

- **Escucha del ep. 001** (97 frases, 9:37): 138 palabras/min, rango de 10,5 st (más plano que en el minuto) y 15 pausas estructurales; costó 3.363 créditos.
- **Números en palabras y nombres escritos como se dicen** («Chatal-juyúk»): Whisper reconoció Çatalhöyük.
- **Juicio del usuario sobre la escucha v1** (15-10-2026):
  - el clon se parece a su voz, aunque no es idéntico;
  - la interpretación a veces suena natural y a veces con **acento de España**;
  - hay **susurros** donde no corresponden;
  - hay frases **exageradas**, con cambios bruscos de tono o entusiasmo, y se pierde el narrador envolvente;
  - prefiere quitar los susurros salvo que haya una razón narrativa clara;
  - quiere variaciones de intención (misterio, drama, humor, asombro, más bajo o con más energía), pero naturales y al servicio de la historia.
- **Lo que midió `analizar_locucion.py`** (detalle en `investigacion-fabrica-videos/12-direccion-audiovisual/locucion-curiosamente.md` §4):
  - saltos de tono p90 de 7,2 st (CuriosaMente: 3,7-4,6);
  - saltos de nivel p90 de 5,7 dB (CM: 1,5-2,6);
  - 9 líneas susurradas, con contagio a la siguiente;
  - líneas sueltas con c/z a −6/−11 dB (como θ);
  - s final a −6,8 dB (el usuario: −17).
- **Cambios:**
  - por párrafos y sin etiquetas;
  - apartes con voz plena;
  - estabilidad elegida con una prueba corta.
- **Prueba de estabilidad** (S05 v2, por párrafo y sin etiquetas: 0,35, 0,5 y 0,7; `fabrica/episodios/001-…/locucion/comparacion-voz-v2.md`):
  - el timbre se parece igual en las tres (101-102 % frente a 96 % de la v1);
  - la θ de la v1 («centímetro», «avanzaba») desapareció en las tres;
  - la s final sigue sin aspirarse en ninguna. Probablemente se corrige con una muestra más larga, no con ajustes;
  - con 0,5, el modelo susurró solo dos preguntas, sin etiqueta;
  - **elección del usuario** (a ciegas): 0,5 como base y 0,35 como alternativa (las dos «naturales» y con su voz); la v1 «se oye española, la diferencia es evidente». Para mezclarlas sin gastar, `(estabilidad X)` por línea reutiliza la caché de la prueba.
- **Escucha v2** (39 párrafos, 7:39, 2.107 créditos):
  - salto de tono p90 de 4,2 st (CuriosaMente: 3,7-4,6);
  - ninguna frase entera en registro alto; 0 susurros reales;
  - bordes entre párrafos tan suaves como el interior.
- **Susurro o final grave:** la «voz sonora» baja no basta para decidir. El susurro real tiene la energía de 80-500 Hz 9-16 dB bajo el total y planitud espectral de 0,01 o más; un final grave o soplado conserva el grave (de 0 a −5 dB). Medirlo antes de regenerar.
- **Escucha v2.1** (el usuario: «casi 10 de 10»; aún oía acento de España a los 0:58 y en 2-3 momentos):
  - `acento_locucion.py` ubicó la θ en «tazas, luces, especiales» (0:58) y en «quizás»;
  - con `(seseo 1)` se regeneraron solo esos párrafos (383 créditos), y la θ desapareció;
  - la medida anterior (`analizar_locucion.py`, palabra entera) no veía las palabras que mezclan c y s («luces», «especiales»). Para el acento, usar la herramienta por sonido.
- **Tope de la clave de API:** «fabrica-videos-piloto» tiene un tope propio por período de créditos (**21.000** desde el 02-11-2026, autorizado por Felipe; el 14-11-2026 el tope figuraba en 60.000), aparte del saldo de la cuenta. Se edita con el menú «…» → Edit, con clics de ratón por coordenadas: el clic normal de Playwright se queda esperando que la página esté estable. Si se agota, ElevenLabs responde `401 quota_exceeded` y `voz_dirigida.py` se detiene con instrucciones. Se sube en elevenlabs.io → Developers → API keys. **Vencimiento:** la clave vence cada 30 días y entonces responde `401` sin más detalle (`proveedor_http_401`); se renueva en el mismo menú «…» → Editar → «Caduca después de» → 30 días, entrando con Google en el navegador de la sesión (14-11-2026: renovada hasta el 14-12-2026). No hace falta tocar `.env`.

## 7. Escucha guiada (el usuario decide)

La medición encuentra dónde mirar; el oído decide si está bien. Cada escucha se hace en este orden y se anota con tiempo, qué se oye, causa probable y arreglo:

1. **De corrido, como espectador** (sin parar ni mirar el guion). ¿Dónde se va la atención? ¿Dónde el narrador «se convierte en otra persona»? ¿Qué momento dio gusto? Esto es lo más importante y no se puede medir.
2. **Identidad** (antes de escuchar, correr `acento_locucion.py` y llevar los párrafos marcados):
   - ¿suena a mí?
   - ¿hay momentos con acento de España (c/z como θ, s muy marcada) o de locutor neutro?
   - Comparar con las tomas originales del usuario, no con CuriosaMente.
3. **Interpretación:**
   - ¿alguna frase exagera (sube entera, grita, sonríe de más)?
   - ¿algún susurro o cambio de volumen que rompa la atmósfera?
   - ¿las sorpresas y los chistes se notan sin que la voz cambie de persona?
4. **Continuidad:**
   - ¿las frases de una idea se enlazan o suenan pegadas una a una?
   - ¿las pausas largas están en los cambios de idea o cortan una frase?
5. **Detalles:** pronunciación de nombres y números, palabras perdidas (`cronometrar_locucion.py --transcribir` las lista).

**Arreglo según la causa:**

| Causa | Arreglo |
|---|---|
| Del texto | Reescribir la frase. Es lo más barato y lo primero |
| De dirección | Etiqueta, estabilidad o división en párrafos |
| Del azar del modelo | Regenerar solo esa línea. La caché conserva el resto. Registrar el gasto como regeneración |

**No limpiar la voz después (§5):** se arregla en la generación o en la muestra.


## Preparar A/B trazable sin generar audio

`productor preparar-ab EP --pasaje pasaje.json --referencia referencia.json
--salida EP/produccion/control/ab.json --semilla 42` prepara un kit local. Usa
`.venv-productor/bin/python -I -m productor`; la estimación llama al runtime
`.venv-analisis/bin/python -I` con `voz_dirigida.py --estimar`, jamás a un proveedor.

El contrato ejecutable está en `productor/pasajes.py`: pasaje continuo S03 que
incluya «agua a punto de hervir» y «A la mañana siguiente: veinte grados. Todos»;
texto original y fuentes ligados a hash; bloques A y B con la misma secuencia de
palabras, cifras e IDs. B permite puntuación, agrupación y pausas. Cada bloque
incluye giro, palabra foco y aire para el espectador. La referencia A lleva
autor/fecha de aprobación explícita, hash de audio, hash de bloques y config.
La identidad elegida del clon vigente («Felipe Contando») se mantiene: nunca reemplazarla por un narrador
genérico durante esta comparación. C es opcional y cambia una sola variable.

Los tiempos provienen de segmentos ligados por hash al audio y texto. Solo un
recorte medido de 30–45 s habilita la preparación: si falta, estado
`pendiente_de_recorte`; sin referencia aprobada, `referencia_faltante`. No inferir
duración de palabras/minuto ni aprobar una referencia en nombre del usuario.

El kit conserva A recortada y prepara textos/configuración B/C para generación
posterior. Incluye vecinos del pasaje en la estimación y reutiliza la caché
versionada del episodio; estimar no crea caché ni lee `.env`. La clave técnica
con la correspondencia de muestras queda separada del formulario ciego. La
semilla fija el orden; identidad, emoción y naturalidad permanecen sin puntaje
hasta la escucha humana. La invariancia léxica no es fact-check semántico.
Todas las configuraciones de modelos/cuotas citadas arriba son históricas,
no una comprobación de disponibilidad o precio actual.
