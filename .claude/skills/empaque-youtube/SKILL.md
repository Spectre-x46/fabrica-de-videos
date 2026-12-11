---
name: empaque-youtube
description: Investiga y desarrolla títulos, miniaturas, CTA y guiones promocionales cortos para los episodios de YouTube de este repositorio. Úsala para el empaque del largo, su promoción en Shorts/Reels/TikTok o el aprendizaje de audiencia; no sustituye la investigación del guion largo ni el render.
---

# Empaque de YouTube

Trabaja desde la raíz del repositorio. Diseña publicidad editorial que consiga atención e interés por una promesa que el episodio cumple. Equilibra reconocimiento, emoción, curiosidad y claridad; documenta por qué se propone cada pieza sin predecir viralidad.

## Partir de lo que existe

Lee el expediente vigente en `fabrica/episodios/<id-slug>/`: manifest, guion, fuentes y carpeta `publicacion/`. Distingue borrador de contenido terminado. Revisa visualmente las miniaturas individuales; una hoja conjunta puede estar desactualizada. Si no reproduces el video, identifica que la revisión se apoya en guion/subtítulos y recursos, sin afirmar un visionado completo.

Sus ejemplos y funciones de plataforma tienen fecha; revísalos contra la versión actual de cada red antes de aplicarlos. No heredes propuestas de marca descartadas en un proyecto anterior como si estuvieran aprobadas en el tuyo.

Para explicar de dónde viene este procedimiento o revisar sus límites, consulta `investigacion-fabrica-videos/13-marketing-empaque/fundamento-skill.md`: separa fuentes externas, observación de referentes, decisiones creativas e instrucciones del usuario.

## Investigar antes de recomendar

Define audiencia, superficie de descubrimiento y pregunta que responde el episodio. Busca referencias locales pertinentes y contrasta una muestra razonable con publicaciones reales. Registra selección, fecha, URL, título y descripción de la miniatura que efectivamente viste. No inferir la miniatura desde un fotograma, título, transcripción o número de vistas.

Incluye ejemplos recientes y contraejemplos cuando ayuden; no seleccionar solamente ganadores. Las vistas públicas no revelan CTR, impresiones, retención por variante ni permisos de uso. Etiqueta observación, inferencia y prueba pendiente. Consultar documentación oficial actual cuando una función o norma afecte la decisión.

## Construir el paquete

La miniatura puede ser una escena publicitaria creada para representar la idea, no necesariamente un fotograma o un recurso que aparezca en el video. Un personaje conocido puede servir como ejemplo reconocible de la categoría explicada. No exigir su aparición literal ni asumir automáticamente que usarlo promete una historia sobre su franquicia: revisar el conjunto de imagen, título y expectativa concreta. Tampoco prometer una aparición, participación o revelación específica que el episodio no entrega.

Define el mecanismo de atención antes de componer: reconocimiento cultural, recuerdo personal, humor, sorpresa, contraste o consecuencia. Diferencia «reconozco que es un juguete» de «reconozco a ese personaje y me importa». Explica qué asociación puede activar en el público elegido, qué situación inesperada lo transforma en pregunta y cómo esa pregunta conecta con el título. Una composición legible puede seguir teniendo poco atractivo publicitario.

Cuando el reconocimiento sea la hipótesis central, comparar recursos propios y personajes familiares manteniendo razonablemente estables texto, situación y jerarquía. No asumir que un personaje famoso ganará ni obligar a usarlo en todos los episodios. Separar la exploración visual de la decisión de publicación y su base de uso. Cambiar unos rasgos no garantiza independencia respecto de un personaje protegido.

Escribe la promesa en una frase y ubica dónde se introduce, desarrolla y cumple. Conserva la diferencia entre hecho, hipótesis y ficción. Una pregunta también puede insinuar algo falso; revisa qué concluiría alguien al ver la imagen sin leer las precisiones de la descripción.

Prepara las alternativas necesarias con hipótesis distintas: por ejemplo, objeto cotidiano frente a pregunta amplia. Cada propuesta incluye título, imagen/concepto, expectativa, relación con la apertura, respaldo y limitaciones. Recomienda con razones; no inventes puntuaciones o resultados de comprensión. Repetir una palabra puede ser útil; repetir todo suele desperdiciar espacio, pero no es una prohibición universal.

Lo que funcionó en el ep. 001 como exploración, todo como hipótesis:
- **Diagnosticar el protagonista:** ¿tiene cara? ¿Expresa algo? ¿Lo reconoce alguien que no vio el video? Un objeto sin rostro deja la miniatura clara pero fría.
- **Reconocimiento sin franquicia:**
  - un objeto universal con cara (un patito de goma);
  - un arquetipo del cine reconocible sin rostro ni nombre (el explorador de sombrero ante el ídolo);
  - una cara propia con emoción.
- **Comparar mecanismos, no solo imágenes:** cada variante debe probar una hipótesis distinta.

Revisa imagen sola, título solo y conjunto a tamaño grande y reducido. Para decidir con el usuario, una página que muestre cada portada dentro de un feed móvil simulado, junto a su título, y otra vez a 168 px, más los primeros cuadros de los verticales dentro de un teléfono, se evalúa mejor que una hoja de imágenes (ep. 001: `publicacion/comparador/`; si se publica como artifact, incrustar las imágenes como data URI, porque el visor no cargó las imágenes enlazadas como archivos aparte). Revisa también la fidelidad del texto de portada: singular o plural, «algunas» o «todas», y distancias temporales. Comprueba protagonista, contraste, cantidad de focos, significado y zonas tapadas por interfaz. Los tamaños de prueba son referencias de diseño, no garantía de legibilidad en todos los dispositivos. Si produces variantes, conserva originales y entrega archivos editables y una comparación visual comprobada.

Para personajes, famosos, memes, marcas o fotos ajenas, consulta `investigacion-fabrica-videos/13-marketing-empaque/reconocimiento-y-derechos.md`. Distingue familiaridad, pertinencia y base de uso. Dibujar o generar con IA un personaje conocido no elimina automáticamente derechos; una miniatura no queda exenta por estar fuera del video. No bloquear recursos originales por riesgos ajenos a ellos.

CTA: una acción adecuada al momento. El comentario puede invitar a aplicar lo aprendido; el vertical debe llevar al largo pertinente; la pantalla final no debe enviar accidentalmente a contenido histórico de otra temática. No cambiar narración ni render si bastan metadatos o diseño.

## Receta de portada (la que dio el patito y la lata; puesta al día el 06-11-2026)

Es el «motor» de portadas: imagen pintada por Gemini, texto compuesto en HTML y captura. Los ejemplos están en `fabrica/episodios/001-arqueologos-del-futuro/publicacion/miniaturas/c1c-halo.*` y `002-poleron-que-no-calienta/publicacion/miniaturas/portada-a.*`.

00. **Orden desde el ep. 005: primero la portada, después la historia** (Felipe, 07-11-2026). La portada se hace con la premisa, antes del guion, y el guion la cumple.
0. **El protagonista viene de la premisa:** la portada usa el mismo personaje que lleva la historia, definido antes del guion (`narrativa.md`, «Protagonista y portada nacen en la premisa»). Si un personaje de la portada funciona mejor que el de la historia, es una señal para rehacer la historia, no para resignarse.
1. **Mecanismo antes que imagen:** decir en una frase qué hace detenerse a alguien que no conoce el canal. Puede ser una cosa conocida en una situación absurda (el patito con halo, la lata con polerón), una contradicción que se ve o una persona conocida haciendo algo inesperado. Debe ser fiel a lo que el video cumple, aunque el protagonista de la portada no aparezca en el video, como el patito.
2. **Composición probada:**
   - un solo protagonista con cara y emoción, grande, en el 45 % izquierdo;
   - fondo oscuro y calmo a la derecha;
   - arriba a la derecha, una etiqueta corta (`.chip`, 2 o 3 palabras de contexto: «AÑO 5000», «CON POLERÓN»);
   - debajo, una pregunta de 2 o 3 palabras gigante (`.t`, unos 180 px sobre 1280; una palabra en el acento `#e8a543`).

   La portada no repite el título: el título declara el tema y la portada abre la pregunta.
3. **Imagen:**
   - un lote para `fabrica/herramientas/gemini_imagenes.cjs`, en 16:9 y con el personaje del episodio adjunto («the SAME character as in the attached image»);
   - el prompt pide el lado derecho vacío para el texto, alto contraste y lectura a tamaño chico, y nada de texto;
   - el estilo de cierre es el vigente de `produccion-audiovisual` §3, sin la paleta retirada «warm ochre and deep teal» que todavía tiene el lote del 002; para una portada se puede pedir más saturación y contraste que en el video;
   - destino: `publicacion/miniaturas/escenas/`.
4. **Texto:**
   - `publicacion/miniaturas/portada-x.html` con el `base.css` del 002 (Barlow Condensed);
   - captura con `ESCALA=3 node fabrica/herramientas/capturar_html.cjs 1280 720 portada-x.html`, que da 3840×2160, lo recomendado por YouTube en 11-2026 (mínimo 640 de ancho; JPG o PNG; hasta 50 MB desde el computador y 2 MB desde el celular).
5. **Dos variantes** con mecanismos distintos (por ejemplo, objeto que se transforma frente a persona conocida) y una hoja que muestre cada una a tamaño completo, en el feed y a 168 px. Felipe elige; la otra queda para la prueba A/B.
6. **Revisión antes de mostrar:**
   - ¿se entiende a 168 px?;
   - ¿el texto tapa la cara o el objeto?;
   - ¿la pregunta la responde el video?;
   - ¿la portada contradice al título o promete algo que no está?
7. **Control de salida en Studio:** después de programar o publicar, abrir la página del video en Studio y **mirar** la miniatura. No basta con que otra herramienta diga que se subió: el 06-11-2026 el 003 estaba programado con un fotograma automático aunque se había informado «con portada». Las miniaturas personalizadas exigen la cuenta verificada, y hay un límite diario de subidas.

## Capacidad comercial reutilizable

Con lo aprendido en el ep. 001, cada nuevo episodio puede producir su paquete sin rehacer el método:
- **Portadas:** cuando el usuario elige una favorita, refinarla variando **una** cosa: el contexto (icono con halo, altar con fieles, vitrina de museo), el tamaño del protagonista o el arquetipo acompañante. Así cada variante prueba una hipótesis. Componer el texto en HTML (`miniaturas/*.html`, capturado a 1280×720) para editar sin regenerar la imagen.
- **Títulos:** tres formas distintas de la misma promesa:
  - personal y condicional («¿Y si confundieran tus juguetes…?»);
  - concreta con fecha o cifra («¿… en el año 5000?»);
  - promesa de explicación («Por qué…»).
  Descartar los que nombran algo que el video no muestra o afirman lo que el episodio deja abierto.
- **Etiquetas (obligatorio en todo paquete, desde el 09-11-2026):**
  - Se generan con `python3 -I fabrica/herramientas/etiquetas_episodio.py "<pregunta>" --personas "<personas reales del episodio>" --conceptos "<conceptos>"`.
  - Juntan cuatro cosas: las 5 fijas del canal, la pregunta, las personas y los conceptos (sacados de `fuentes.md`), y el autocompletado de YouTube y de Google para Chile, que es cómo busca la gente.
  - Antes de entregarlas, revisarlas a mano y quitar lo que no trate del episodio.
  - Van en `publicacion/lanzamiento.md`, en la tabla del largo (fila «Etiquetas») y en cada corto.
  - Origen: curso System Academy, fase 01, y el canal Giro Imposible; ver `investigacion-fabrica-videos/14-curso-system-academy/ORDEN-DE-TRABAJO.md`. Las palabras clave del canal se configuran en Studio una sola vez y no van por vídeo.
- **Comparador:** `publicacion/comparador/construir.py` arma la página de decisión: feed móvil, 168 px, títulos y A/B, verticales en video liviano y temas pendientes, con todo incrustado. Cambiar sus listas y volver a ejecutarlo.
- **Prueba A/B:** primero la miniatura, con el título fijo; después el título, con la portada ganadora. Nunca las dos a la vez.
- **Verticales:** ver [verticales](references/verticales.md), sección «Producción en esta fábrica».
- **Evaluación posterior:** usar la plantilla de [evaluación](references/evaluacion-posterior.md). Un resultado se anota como resultado solo cuando viene de Studio o Analytics.

## Validar y aprender

Si el encargo incluye videos promocionales en redes sociales, lee [verticales](references/verticales.md). Distingue portada de selección y primer cuadro del feed; entrega guion autónomo y puente verificable al largo. No aplicar al corto la escaleta completa del largo ni convertirlo automáticamente en un recorte.

Para pruebas humanas, recoger expectativas antes de explicar la intención. No confundir preferencias declaradas con CTR real. Sin participantes, dejarlo pendiente.

Si existe A/B nativo, distinguir prueba de título, de miniatura y de paquete. La última no aísla el efecto de cada componente. Consultar elegibilidad y criterio vigente de Studio; no convertir cambios manuales en distintos días en un experimento causal. Registrar variantes exactas, fechas y resultado, incluido inconcluso. No fijar un CTR universal ni inventar métricas por variante que Studio no ofrece.

Entregar `publicacion/revision-marketing.md` o actualizar el equivalente existente: decisión, evidencia, archivos, prueba y pendientes concretos. La investigación y preparación local no autorizan publicar, cambiar perfiles o contactar personas. Escalar la documentación solo cuando el episodio lo necesite; no crear un nuevo sistema de marketing por cada video.
