# Marketing para Shorts, Reels y TikTok

Usar al proponer o revisar piezas cortas que den a conocer un episodio largo. La producción y el render corresponden a las skills audiovisuales; aquí se define la promesa, el guion promocional y el destino.

## Cortos primero, el largo después

Idea de Felipe, 06-11-2026 (orientación, no obligación): con la idea del video clara, se hacen primero los 3 cortos y después el largo de YouTube. Cada corto toma una etapa distinta de la historia o del desarrollo: claramente separadas, sin repetir la misma teoría o respuesta en dos cortos, e interesante por sí sola (su propio banner y su propio cierre en bucle). Los 3 cortos funcionan como la prueba barata del paso 7: muestran qué parte engancha antes de gastar el largo. Después corre el motor del largo, que puede reutilizar sus escenas. Lo que lo motivó: en el 003, V1 y V2 terminaban con la misma respuesta (los átomos que salen por los pulmones), porque se cortaron del largo ya hecho.

Al planear: una tabla con los 3 cortos que nombre para cada uno la etapa de la historia, su pregunta (banner), su respuesta o remate y qué NO cuenta porque le toca a otro corto. Se revisa que dos cortos no compartan respuesta. La skill `episodio` propone las 3 etapas al cerrar el expediente.

## Una superficie distinta

En un feed de reproducción, el primer cuadro y la primera acción hacen parte del trabajo que realiza la miniatura en una superficie de selección. Diseñar también portada/título para los lugares donde sí se muestran, pero no confiar en una portada estática para resolver la apertura del video.

Definir una sola pregunta, una situación reconocible, un avance y un pequeño desenlace. Después abrir una pregunta más amplia que el largo realmente desarrolle. El vertical entrega valor aunque la persona no salga de la aplicación. No prometer una respuesta que solo se entregará después del clic como sustituto de toda la pieza.

El personaje reconocido puede representar la idea del episodio sin tener que aparecer en el máster. Evaluar reconocimiento, asociación, sorpresa y coherencia del conjunto. No convertir la presencia de personajes conocidos en obligación ni la generación con IA en certificación de derechos.

## Guion y producción propuesta

Entregar por pieza: público/situación, primer cuadro, texto hablado, acciones visuales, pregunta que se resuelve, puente al largo, CTA y ruta por plataforma. Separar texto en pantalla de voz y de notas técnicas.

Duración: la que pida cada historia. El usuario fijó, el 15 y 16-10-2026, «treinta en promedio, máximo sesenta» y que «la duración debe responder a cada historia». Si un documento atribuye otra cifra, señalar la discrepancia sin inventar una decisión. Estimar con la lectura real y comprobar el montaje final, incluyendo remate y CTA. Sumar tramos de audio no equivale a duración del video montado. La voz nueva se identifica; no prometer costo cero si el texto no existe grabado.

Si se reutiliza voz, revisar que los cortes no eliminen condiciones o cambien denominadores de cifras. No unir la imagen de una pieza famosa con una estadística de otro conjunto sugiriendo que ese fue su lugar de hallazgo. Corregir nombres propios en subtítulos. Un tiempo negativo en una lista de cortes necesita resolverse contra la fuente antes de ejecutar.

Recomponer en 9:16. Revisar texto y sujeto con la interfaz real de cada app. El montaje puede ser rápido sin imponer una acción cada segundo, subtítulos palabra por palabra, música más fuerte ni un bucle forzado. Elegirlos cuando ayuden a entender y disfrutar.

## Conversión y aprendizaje

Usar una sola acción final y un destino existente. Para YouTube Shorts, comprobar la función de video relacionado y su elegibilidad en la documentación oficial vigente. En Instagram/TikTok comprobar la ruta real del perfil antes de escribir «enlace en mi perfil». Adaptar el cierre por plataforma, aunque la historia central se reutilice.

Registrar lo disponible: retención inicial, tiempo visto/completitud, visitas al perfil, clics o accesos al destino y tráfico observable del largo. No equiparar vistas a conversiones ni sumar plataformas como personas únicas. No atribuir una visita concreta a un Reel si no existe esa medición. Probar un cambio relevante a la vez cuando sea viable: primer cuadro, apertura o CTA.

## Storytelling que engancha (aprendido en el ep. 001, 16-10-2026)

La primera versión de los verticales no despertó curiosidad en el usuario. La que menos funcionó fue «Una religión con edad mínima»: el gancho costaba entenderlo. Diagnóstico y corrección (hipótesis de oficio, no resultados medidos):
- **La primera frase dicha es el gancho, y se entiende sola:** una pregunta o una afirmación absurda pero cierta, sin preparación («¿Quién bota una diosa a la basura?», «Imagina una ciudad sin calles»). «Año 5000. Un museo.» es contexto, no gancho.
- **Cada corto es una sola historia** (Felipe, 06-11-2026, ep. 004): la pregunta en los primeros segundos con el espectador dentro («tú», «imagina que…»), luego lo que le pasó a **una** persona o cosa, y una frase final que vuelve a la pregunta para el bucle. Tres casos seguidos (un alquimista, Newton, un químico) se leen como tres mini historias: se reparten entre cortos o se dejan para el largo.
- **Texto escrito o subtítulo, nunca los dos diciendo lo mismo** (Felipe, 06-11-2026, ep. 004): si la pantalla ya escribe la palabra clave de casi cada frase (C1 y C2 del 004, V3 de la grasa), el corto va **sin subtítulos**. Esconderlos solo donde repiten (`U.subtitula({ …, callar: [[ini, fin], …] })`, en `fabrica/componentes/base.js`) se probó y no sirvió: aparecían y desaparecían cada 2-3 s, con dos letras distintas en dos alturas. `callar` queda para cortos con pocos textos escritos, donde el subtítulo es lo principal.
- **El texto nunca tapa lo que se está mostrando** (Felipe, 06-11-2026, ep. 004): si la voz habla de un objeto que está en pantalla (la barra de oro, el crisol), el texto escrito y los sellos van arriba (bajo el banner) o abajo, en el espacio libre. Revisarlo en la hoja de cuadros.
- **Cada texto se lee al menos 1,2 s y en una franja fija** (ep. 004, C3): un texto de 0,4 s se ve como un salto; los textos de un corto van en la misma franja (arriba, bajo el banner) salvo que tapen el objeto.
- **Revisión obligatoria antes de mostrar un corto** (ep. 004, 06-11-2026; Felipe: «no quiero estar diciéndote uno por uno los detalles»): `node fabrica/herramientas/revisar_textos.cjs <verticales/> Vn --palabras Vn/voz.palabras.json --texto <guion-locucion.md>` debe dar 0 problemas. Recorre la línea de tiempo cada 0,1 s y marca:
  - textos o cajas que **saltan** (menos de 1,2 s);
  - los que quedan **pegados** (más de 6 s sobre cambios de plano; el banner, más de 8 s);
  - los que **chocan** entre sí y los que salen de la zona segura;
  - **sincronía con la voz** (Felipe: «lo que se ve con lo que se escucha… no son los mismos cortes»): un cambio de plano **a destiempo** (a más de 0,5 s del comienzo de una frase o cláusula, con las comas del guion) y la oración que empieza sin que nada cambie en pantalla (**frase_quieta**).

  **La regla:** el plano cambia cuando empieza la frase o la cláusula; dentro de ella, lo que se nombra aparece como gráfico, sin cortar. Los soplos van en los mismos cortes. Después se mira la hoja del video entero a dos cuadros por segundo.
- **Cada acción que dice la voz, un plano que la muestra** (ep. 004, C1): «fundieron, mezclaron con mercurio, calentaron días» no se cuenta con un brillo sobre el mismo dibujo, sino con planos cercanos de cada acción (crisol que funde, mercurio que cae, horno día y noche, crisol frío), uno cada 1,5-2,5 s.
- **El gancho no presupone lo que el corto todavía no dijo** (ep. 003, V3, 06-11-2026): «Si la grasa se va respirando, ¿no basta con respirar más rápido?» no enganchó al usuario, porque quien no vio el largo no sabe que la grasa se respira. Cuando la pregunta depende de un dato, el dato sorprendente va primero y se ve pasar («más de 8 de cada 10 kilos salen por los pulmones», con los bloques volando a la boca), y la pregunta viene después.
- **Ritmo y gráficos de la guía de reels** (aprobado por Felipe en el ep. 003, 06-11-2026; guía de @santiremedio, análisis en `fabrica/episodios/003-por-donde-se-va-la-grasa/publicacion/verticales/plan.md`):
  - **Pausas:** ninguna de más de 0,5 s en la voz montada; `pausa` de 0,3 s entre tramos. Si hay un silencio natural largo dentro de un tramo, se divide el tramo ahí, solo donde haya silencio real.
  - **Subtítulos:** de 1 a 3 palabras (`U.subtitula({ top, palabras: 3, hasta })`), cuando el corto los lleva. Si la imagen es lo bastante fluida, se pueden quitar: V3 de la grasa va sin subtítulos.
  - **Un gráfico animado por idea:** números que cuentan, íconos o listas. Ningún tramo de 2,5 s o más con voz y solo cámara, salvo el título del gancho. Se comprueba con `node fabrica/herramientas/huecos_visuales.cjs <verticales/> Vn/voz.palabras.json --min 2.5 --cambios 3` después de `armar.py Vn`; los subtítulos no cuentan como gráfico.
  - **Un cambio visual cada 2-3 s:** `--cambios 3` debe dar 0 tramos.
  - **Zoom suave en la frase clave.**
  - **Audio:** un efecto suave en cada cambio de plano (soplo `aire.wav` a −28 dB, filtrado), menos en el empalme del bucle. Cada efecto queda por debajo de la voz del mismo segundo. Fondo unos 16 dB bajo la voz y mezcla a −14 LUFS.
  - **No se aplica** el «1,1x» de la guía: la regla del repo prohíbe cambiar la velocidad global.
- **El «banner»: la pregunta u objetivo del video, siempre escrito, una vez, en los primeros segundos** (técnica de Felipe en sus reels, 06-11-2026): aparece escrita en pantalla la pregunta de la que trata el corto, aunque la voz parta con otro dato o contexto. **Cuándo lo decide la percepción:** el banner aparece cuando el oído lo encuentra, es decir, cuando la voz habla de esa pregunta (la dice o empieza a plantearla), o cuando la imagen ya la muestra. Ojalá al principio, dentro de los primeros 5-6 s; no hace falta forzarlo a los 2-3 s si el relato parte con un dato que lo prepara (en la V3 de la grasa entra hacia los 4 s, cuando la voz termina el dato de los pulmones). Si nada en el audio ni en la imagen lo plantea en los primeros 5-6 s, el problema es el montaje de la voz: se reordena el relato, no se pega el texto antes de tiempo. Sirve para que el espectador sepa desde el inicio de qué va, y la historia sigue. Es la misma pregunta que el final responde. Nunca dos preguntas distintas en pantalla al inicio, ni la misma pregunta cambiando de lugar (se lee como dos títulos): un solo título, fijo, hasta que la historia avanza.
- **No cortar la voz montada entre dos palabras pegadas** (ep. 003, V3): si en `palabras.json` el `fin` de una palabra es igual al `ini` de la siguiente, Whisper no vio la pausa y el tramo siguiente arrastra la cola de la anterior (se oyó «rápido-do»). Se corta donde hay silencio real, o no se corta.
- **El remate no puede depender de 20 s de preparación.** Si el chiste necesita que se entienda la premisa entera («religión con edad mínima»), sirve en el largo, no en el feed.
- **Escalar de a tres y rematar con lo más absurdo:** cartel, tina, televisor… y el inodoro.
- **Una imagen nueva por idea**, cada 2-3 s. La imagen tiene que **hacer** lo que dice la voz: la figurita cae en la basura, la cabeza sale, la luz se enciende.
- **Cerrar con la pregunta abierta en la voz**, no con «te lo cuento en el episodio», que suena a anuncio. La tarjeta final hace el CTA en silencio.
- **El titular es solo el gancho del primer cuadro:** a los 2 s se va y el protagonista queda solo en pantalla, con la cámara acercándose. Un titular que se queda le quita protagonismo a la imagen. Le pasó al inodoro de V3: lo señaló el usuario.
- **Terminar con el objeto real.** El puente al largo funciona mejor con la foto documental del objeto real que con un dibujo: hace concreto lo que el episodio investiga. Para que conviva con las ilustraciones, se puede recortar de su fondo y darle el mismo halo y borde que los demás protagonistas (en el ep. 001, la estatuilla junto al patito). Si la foto es CC BY-SA: indicar «recortada» en pantalla y en la descripción, y compartir la versión recortada con la misma licencia (detalle en `produccion/recursos/documentos/LICENCIAS.md`). Los subtítulos no deben tocar la figura. Fidelidad: no se cierra con una pieza que el relato asocia a un contexto que no fue el suyo (en V2 la foto habría sugerido que la Mujer sentada estaba en la basura).
- **Voz nueva para el vertical:** los tramos del largo vienen con el ritmo y el contexto del largo. Montarlos sirve solo cuando el tramo ya es una microhistoria completa.

## Producción en esta fábrica (ep. 001, 16-10-2026)

Cada vertical es un proyecto de escena en `publicacion/verticales/`, con el mismo motor que el largo:
1. **Voz:**
   - Montada de la locución del episodio con `fabrica/herramientas/montar_voz.py`: los tramos se buscan por frase en `palabras.json` y se reescriben las palabras re-temporizadas. Cuesta 0 créditos.
   - O nueva con ElevenLabs (`voz_dirigida.py`, con `(seseo 1)` y `--sin-etiquetas`), transcrita después con `palabras_whisper.py`.
   - Una voz montada necesita conectores: si un tramo empieza a mitad de idea, buscar en el episodio una frase que lo enlace («Y, con suerte, …»).
2. **Anclas:** con `anclas.py`, de frase a segundo, se escribe `tiempos.json`. Cada pieza es una sola escena, de 0 a voz + cola.
3. **Escena:** `escenas/Vn/{escena.json con "subtitulos", marcado.html, construir.js}`. Se arma con `armar_escena.py . Vn --ancho 1080 --alto 1920`.
   - La `.camara` mide 1210×2150.
   - `U.subtitula({top: 1250})` quema los subtítulos palabra por palabra.
   - En `base.css` están `.titular`, `.etiqueta`, `.halo`, `.sello.vivo` y `.cierre`.
   - Zona útil: y entre 150 y 1500, con 150 px libres a la derecha para los botones.
   - Las imágenes 16:9 se recortan al 31 % central: elegir `object-position` para el sujeto, o generar en 9:16.
4. **Primer cuadro = gancho:** titular y sujeto visibles en el segundo 0 (`tl.set`, no `fromTo`). La voz empieza en el cuadro 0.
5. **Sonido:** un `sonido-Vn.json` por pieza; `mezclar_escena.py . Vn salida.wav --sonido sonido-Vn.json [--sin-musica]`. Dos entregas:
   - `Vn-shorts.mp4`, con música CC BY: el crédito va en la descripción;
   - `Vn-sin-musica.mp4`, para Reels y TikTok, donde la música se elige en la app.
   - Un silencio de música bien puesto (en «¿Absurdo?») vale más que un efecto.
6. **Cierre en bucle** (decisión de Felipe, 06-11-2026; reemplaza la tarjeta «La historia completa»): en redes la gente quiere seguir mirando, y una tarjeta que manda al largo sin un enlace que tocar no ayuda. El corto tiene inicio, desarrollo y final, y **el último cuadro es idéntico al primero**: misma imagen, encuadre y titular, comprobado con una diferencia de píxeles igual a 0. Así la repetición no tiene salto.
   - La última frase empalma con el gancho: en la grasa, «…unos miligramos a la vez» → «Cuando bajas de peso, ¿por dónde se va la grasa?».
   - La música sigue hasta el último cuadro, sin fundido.
   - La cola dura unos 0,75 s después de la voz.
   - El largo se menciona en el texto de la publicación, no en el video.
   - Para revisarlo se arma una copia con tres vueltas seguidas (`ffmpeg -stream_loop 2`).
7. **Revisión:** `revisar_textos.cjs` y `revisar_camara.cjs`, que ya leen el tamaño del cuadro de `escena-meta.json`; `snapshot` y un render de prueba. Los avisos de «tapado» durante el fundido de la tarjeta final son esperables.

Aplicación: ep. 001, en `fabrica/episodios/001-arqueologos-del-futuro/publicacion/verticales/` (proyectos V1-V4) y `lanzamiento.md` (títulos, textos y créditos por plataforma).
