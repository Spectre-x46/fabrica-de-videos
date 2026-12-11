---
name: produccion-audiovisual
description: Prepara y produce la imagen y el sonido de un episodio de la fábrica cuando el guion y la voz ya están aprobados. Ancla cada evento visual a una palabra de la voz real, escribe el guion técnico como datos, inventaría y genera los recursos por capas (reutilizar, código, Gemini, documento con licencia), arma las escenas por código con HyperFrames escena por escena, planifica el sonido por bloques y ensambla. Se apoya en episodio (texto), direccion-locucion (voz) y revision-audiovisual (antes de cada render). Úsala al pasar un episodio de «guion aprobado» a video, al planificar recursos o escenas, y cuando el usuario diga «prepara la producción», «pasemos a las imágenes», «arma el episodio», «qué recursos faltan».
---

# Producción audiovisual de un episodio

**Meta: que la imagen cuente la historia que la voz ya cuenta bien**, con la gramática medida en CuriosaMente (eventos sobre la voz, quietud, pocos recursos con muchos usos) y nuestra identidad: ilustración pintada, niebla, grano, luz, y todo hecho por código y capas, sin clips de IA. El juicio del usuario es el criterio. Esta skill prepara y produce; la calidad de cada escena la revisa `revision-audiovisual` antes del render.

## Flujo por defecto (calibrado con la grasa v4, aprobada el 06-11-2026)

Felipe no debería tener que pedir por separado la voz, los recursos, las escenas o la revisión. Al pasar un episodio a video se recorren, en orden, sin saltarse ninguno:

1. **Voz** (`direccion-locucion`): el clon vigente, **una sola toma** (Felipe, 06-11-2026: «ya sabes que está funcionando mejor, no deberíamos gastar en comprobar»). Después se mide el acento por párrafo con `acento_locucion.py` y se regeneran solo los párrafos marcados. Las dos tomas con escucha a ciegas (`escucha_tomas.py`) quedan para cuando Felipe oiga acento ajeno. La toma elegida pasa a `voz-N.wav`, y después vienen `palabras_whisper.py` y `anclas.py` (§1).
2. **Mapa visual** (§2): por cada frase, su tipo y qué se ve **pasar**. Modelo: `fabrica/episodios/003-por-donde-se-va-la-grasa/produccion/mapa-visual.md`.
3. **Recursos** (§3): solo los que el mapa pide y el código no puede hacer (en la grasa: las células de grasa).
4. **Sonido** (§4): un fondo continuo más efectos solo donde algo se ve.
5. **Escenas y render** (§5).
6. **Revisión antes de mostrar** (§5c): obligatoria. Se corrige y se vuelve a renderizar hasta que pase.
7. **Entrega** (§6): MP4 liviano al celular y WebM para VS Code.

## 0. Antes de empezar

- **El texto y la voz están aprobados** (skill `episodio`, estado `listo_para_produccion`; skill `direccion-locucion`, escucha aprobada). Si la voz cambia después, se recalculan los tiempos (paso 1) y no hay que rehacer nada a mano.
- **Leer:**
  - `investigacion-fabrica-videos/12-direccion-audiovisual/` (ritmo medido);
  - `06-sonido/guia-direccion-musical.md`;
  - `11-etapa-5/biblioteca-de-recursos-v2.md`;
  - el `produccion/README.md` del último episodio producido (el primero es `fabrica/episodios/001-arqueologos-del-futuro/produccion/`).
- **Costos:** las cifras/cuotas de las pruebas anteriores son históricas. Registrar tiempo, intentos y evidencia del resultado; no asumir precio actual ni atribuir a una corrida el saldo global de la cuenta. Dinero desconocido es null.

### Coordinación del productor

El mantenimiento del motor y sus gates usa fixtures sintéticas y no necesita
aprobar un episodio. La producción de medios reales sigue las decisiones del
usuario y las revisiones del apartado anterior. Ver `fabrica/productor/README.md`.

- Inventario y plan no consumen: `productor diagnostico`, `preflight`, `plan`.
- `ejecutar EP --escena Sxx --offline` usa exclusivamente adaptadores sintéticos.
  Sus artefactos no son entregables ni se promueven a producción real.
- Real exige `--real --presupuesto PLAN --max-caracteres N --max-peticiones N`.
  El plan debe coincidir con configuración y hashes actuales antes de consumir.
- Un lock activo devuelve 4. `liberar-lock` requiere run_id y proceso local muerto;
  la edad nunca basta. `reanudar --offline --run-id` reutiliza nodos vigentes.
- Un intento sin resultado confirmado se concilia con evidencia explícita;
  no se repite automáticamente una llamada potencialmente pagada.
- Armado valida todos los recursos y conserva versiones previas. Mezcla produce
  stems, control AAC y niveles; ensamblado mide el AAC final. Silencio es
  no_medible, nunca una normalización infinita ni una aprobación emocional.
- `qa-visual` lee resultados por herramienta, cobertura y evidencia ligada a
  hashes. Las marcas de cámara/quietud requieren motivo; los errores de texto
  deben corregirse. review_state permanece pendiente hasta escucha/revisión.
- `operacion informe` cuenta máster, empaque y revisiones por hash vigentes.
  Sin reposiciones completas medidas, la capacidad semanal es no_estimable.

## 1. Anclas en la voz real

- `produccion/anclas.json`: una entrada por evento visual, en orden: `{"id", "escena", "dice"}`. `dice` son las palabras **como las transcribe Whisper**: números en cifras, nombres como los oyó.
- `python3 -I fabrica/herramientas/anclas.py anclas.json <voz>.palabras.json tiempos.json --locucion ../locucion/guion-locucion.md --segmentos <voz>.segmentos.json` da el tiempo de cada ancla y los límites reales de las escenas. En producción (default) una ancla ausente bloquea; `--modo preview` permite estimaciones identificadas. Una excepción manual requiere autor, motivo y hashes vigentes de voz/transcripción.
- **Whisper omite palabras aisladas entre silencios** (en la grasa, «Tres.»), y entonces el ancla salta a otra aparición de la palabra. `anclas.py` se detiene con `anclas_fuera_de_orden`. La palabra se agrega a `palabras.json` con su tiempo medido por energía y una nota en `anclas-excepciones.json`. Los números van en cifras («4 meses»): si no empareja, se usa una excepción con hashes.
- `tiempos.json`: el final de la última escena se iguala a la duración de la voz después de cada corrida.
- **Densidad:** pauta de 18-36 eventos/min en tramos expositivos (CuriosaMente). Los tramos reflexivos o de peso pueden bajar mucho (Planetas: 7/min). Es una pauta, no una meta.

## 2. Guion técnico como datos

- `produccion/eventos_fuente.py`:
  - por escena: mundo, base, marcador, cue de sonido y quietud;
  - por ancla: qué ocurre en pantalla, recursos y sonido.
- `generar_guion_tecnico.py` produce `eventos.json`, que lee el código, y `guion-tecnico.md`, que se lee. Avisa si un recurso citado no está en el inventario.
- **Mapa visual (obligatorio, antes de escribir escenas):** `produccion/mapa-visual.md`, con una fila por frase de la voz: tiempo, frase, tipo y qué se ve pasar.

  | Tipo de frase | Se ve |
  |---|---|
  | Persona | Personaje con el gesto de lo que le pasa |
  | Hecho | El lugar o la cosa, con su marcador |
  | Mecanismo o sustancia | Esa cosa actuando |
  | Cifra o escala | Dos tamaños, una barra o un contador |
  | Pregunta o remate | Quietud deliberada |

  **Repertorio probado** (grasa v4), con código salvo una imagen:
  - la sustancia de cerca (imagen generada);
  - una gota que se abre en átomos con colores y leyenda, que se agitan y salen;
  - bloques que cuentan una cantidad y viajan a donde van;
  - la ecuación real escrita a mano;
  - una mota frente a un bloque enorme (escala);
  - una barra que se llena con una acción y se vacía con otra, la misma barra en los dos planos;
  - un contador que sube con un cálculo de la fuente;
  - la página del documento que cae;
  - soplos que salen de la boca;
  - temblor y desenfoque para el mareo.

  Cada cifra en pantalla sale de `fuentes.md`. Lo que no tiene fila de mecanismo, cifra o escala puede ser una ilustración con poca cámara; lo que sí tiene, no.
- **Primero la apertura y la escena decisiva:** se producen solas, con voz y montaje reales, y Felipe las ve antes del resto, escuchando de corrido. Si no funcionan, no se invierte en el video completo. El número de cortes no equivale a ritmo: una imagen sostenida puede crear tensión.
- **Primero, alguien (decisión de Felipe, 02-11-2026):** lo que se oye le está pasando a alguien o a algo que se ve. Cada escena tiene a quién mirar, con cara y gesto que cambian según lo que dice la voz. Un personaje recurrente se genera en muchas poses y emociones, adjuntando su referencia; una sola imagen repetida o un fondo con rótulos no alcanza. Las barras y esquemas acompañan a ese alguien.
- **Gramática (criterios medidos y aprendidos, no reglas fijas):**
  - un plano por hecho narrado; **lo nombrado se muestra** (no una etiqueta en su lugar);
  - **lo que la voz explica se ve pasar** (Felipe, 06-11-2026: «el principio fundamental es que quien mira se mantenga concentrado; mientras escucho, poder ver lo que me están diciendo»). Cuando la voz nombra una sustancia, un mecanismo o una cantidad, el plano muestra esa cosa actuando, no una ilustración con zoom ni un título. En la grasa v3: «saca energía de la grasa» mostraba una línea amarilla y «sus átomos…» no mostraba átomos. En v4 hay células de grasa, una gota que se abre en átomos de C, H y O que suben, una barra que se llena al correr y se vacía con el muffin, una mota diminuta frente a un bloque de 10 kg y un contador de miligramos. No en todo el video: donde la toma lo pide;
  - **dos o más planos seguidos que solo tienen zoom de cámara** mientras la voz da información nueva son un defecto (grasa v3, desde 1:46). Lo detecta `node fabrica/herramientas/huecos_visuales.cjs <produccion/> <palabras.json> --min 5` (tramos con voz y solo cámara o cortes); se revisa cada tramo y se corrige antes de mostrar el video;
  - una base por escena que se llena por capas y se limpia;
  - la imagen quieta entre eventos; cámara casi fija, sin latigazos (tres movimientos en 5 s ya cansan);
  - **reutilizar cuando cuenta igual** (el mismo fondo gradado, el mismo personaje), nunca a costa de la historia;
  - un **elemento persistente** que oriente: el marcador de lugar y tiempo, y la etiqueta como hilo del argumento en el ep. 001;
  - quietudes deliberadas en las preguntas, los remates y lo que pesa.
- **Honestidad visual:**
  - rótulo «escena imaginada», «Recreación», «Dibujo», «imaginada» o «posibilidades» donde corresponda;
  - crédito de personas reales y fuentes;
  - **personas reales sin retrato inventado**: si existe un retrato o documento real con licencia, se muestra (da realismo) y se acredita; pedirle a Gemini «la imagen real» solo inventa una cara. Lo dibujado se rotula en pantalla o en la descripción, **nunca se dice en la voz**;
  - **nada que imite una franquicia**; sin estereotipos.

## 3. Inventario de recursos

`produccion/recursos_fuente.py` genera `recursos.json`, `recursos.md` y `lotes/loteN.json`, listos para `fabrica/herramientas/gemini_imagenes.cjs`.

**El inventario no es un límite** (decisión del usuario, 15-10-2026):
- Gemini y el motor por capas permiten generar, separar o adaptar todo lo que haga falta.
- No se fuerza la reutilización cuando perjudica la narración.
- Tampoco se generan recursos por obligación: cada uno tiene que mejorar su momento.

**Orden de decisión** (calidad narrativa primero, de `revision-audiovisual`):

| | Cuándo |
|---|---|
| **Reutilizar** | Si cuenta igual |
| **Código** | Rótulos, cifras, mapas, diagramas, sellos, fichas, placas, luz, polvo |
| **Gemini** | Fondos, personajes y objetos pintados |
| **Documento real** | Retrato, página, foto o mapa con licencia verificada y crédito visible. Buscarlo antes de pintar cuando lo nombrado existe de verdad |

**Prompts:**
- Estilo común al final de cada prompt. **Usar este texto, no el del episodio anterior** (vigente desde el 05-11-2026):
  `Style: hand-painted digital illustration for an animated science documentary, flat shapes with subtle paper grain and soft painterly brush texture. Natural, clean colors with true neutral whites and grays and no overall color cast (no teal or green tint). Bright, readable image with clear midtones. No text, no letters, no logos, no watermark, no trademarked characters.`
  - **La luz y la paleta se describen en cada prompt según la escena** (mañana de invierno, cocina de tarde, sala con nieve…), no con una fórmula fija.
  - **Retirado:** «warm ochre and deep teal palette, cinematic atmospheric lighting». Lo escribió un agente en la prueba de motores (13-10-2026) y se copió de episodio en episodio sin que nadie lo eligiera. Era la causa medida del velo verde-oliva y de la imagen oscura (`docs/auditoria-audiovisual/01-auditoria-actual.md` §4.D). Tampoco se escribe «azul petróleo» en personajes u objetos salvo que la escena lo pida.
  - Corregir el color después de generar no sirve como arreglo (prueba E3): solo como alarma.
- Los recursos que se van a recortar van aislados sobre #D9D9D9 y luego pasan por `fabrica/herramientas/recortar.py` (isnet).
- La consistencia se logra adjuntando referencias («The SAME character / toy as in the attached image»).

**Lote 1 = fotogramas de estilo:** el personaje u objeto recurrente más 3-4 mundos. **Se aprueban con el usuario antes de generar el resto**, porque son la referencia de los demás.

## 4. Sonido por bloques

- **Cama (desde el 09-11-2026, a pedido de Felipe):**
  - **Un tema principal que suena de principio a fin y une todo el video.**
    Felipe: «viéndolo en la tele con la familia solo escuchas la voz… lo ideal es sentirse en atmósfera con el video».
    Medido en el 006: el fondo iba 18 dB bajo la voz, y en cerca de un cuarto del video quedaba bajo −40 dBFS.
  - Las variaciones por mundo van en cruce suave (3-5 s) y en la misma tonalidad, nunca con huecos.
  - Nivel: 12-14 dB bajo la voz mientras habla, y 6-8 dB bajo la voz en pausas, transiciones y cierre.
    Corte de 3-6 dB entre 800 Hz y 3 kHz en la cama para que no tape la voz. Casi sin energía en 2-5 kHz.
  - Control antes de mostrar:
    - acompañamiento ≈ −30/−31 LUFS (con voz a −18);
    - LRA del acompañamiento ≤ 8 LU;
    - ningún segundo bajo −45 dBFS sin justificar.
- **Momentos de peso** (preguntas, remates): la cama **baja** unos 6 dB durante 1-2 s; ya no se quita.
  El silencio total solo cabe donde la historia lo pide (el espacio), y aun ahí queda un dron grave del tema.
- **Mundos sonoros** (aprendido en el ep. 001, a pedido del usuario): cada mundo o época de la historia tiene su atmósfera, no solo su cue. En el ep. 001:
  - año 5000: *Decoherence*, y **vuelve** cada vez que la historia regresa al futuro (tema recurrente);
  - Neolítico: *Shadows and Dust* más un **viento** grave hecho por código (`sonido/sfx/viento.wav`), firma diegética que reaparece en la mano neolítica del final;
  - años 60: *Half Mystery*, con pulso de investigación y la misma tonalidad que la anterior (Do), para que el fundido no se note;
  - 1993: casi sin cama; hoy: curiosa; cierre: cálido.
  - **El cambio de cue coincide con el cambio de bloque**, con un corte y una pausa de la voz (Cristiada), y cada **salto de época** lleva un soplo suave, siempre el mismo (`sonido/sfx/epoca.wav`, código), que funciona como firma de identidad, no como efecto de corte.
  - Verificar con una tabla por escena del acompañamiento (nivel, centroide, pulso) que los mundos se distingan sin subir el volumen.
- **SFX:** solo sobre objetos que se mueven; ninguno sobre chistes; nada agudo ni tonal (decisión del usuario, minuto v4).
- **Ambientes y efectos de lo que se ve: grabaciones reales primero** (desde el 09-11-2026; análisis en `investigacion-fabrica-videos/06-sonido/herramientas-sfx-reel-2026-11-09.md`):
  1. **Buscar:** `python3 -I fabrica/herramientas/buscar_sonido.py "<qué se oye, en inglés>" produccion/sonido/candidatos/<nombre>`.
     Consulta Openverse (Freesound, Wikimedia y Jamendo) **solo con licencia CC0, dominio público o CC BY**. Nunca BY-SA ni NC.
     Baja hasta 12 candidatos (fuera de Git) con `candidatos.md`, donde están el autor, la licencia y el crédito de cada uno.
  2. **Elegir escuchando:** `.venv-earshot/bin/python -I fabrica/herramientas/escuchar_sonido.py rank "<descripción en inglés>" <carpeta>/*`.
     Ordena los candidatos por parecido con lo que se busca y dice si cada uno suena real o sintetizado.
     `find` saca el mejor tramo de una grabación larga y `describe` dice qué suena en palabras.
     Es evidencia para elegir, no un juez: la escucha de Felipe decide.
  3. **Recortar** el elegido a `sonido/amb/` o `sonido/sfx/` y copiar su fila a `sonido/licencias.md`. Cada CC BY lleva su crédito en la descripción.
  4. Solo si no hay grabación real que sirva, se hace por código (`sonido_fuente.py`), y se anota por qué.
- **Revisar el plan antes de mezclar:** `python3 -I fabrica/herramientas/revisar_sonido.py produccion/`.
  Da **error** si un efecto no tiene ancla o falta su archivo. Avisa de los **momentos mudos** (anclas sin efecto a ±0,4 s) y de los efectos a menos de 80 ms entre sí.
  Cada momento mudo se mira y se decide: no todo necesita sonido. La idea viene de la autocrítica de real-sfx.
- **Escuchar la mezcla antes de mostrarla:** `escuchar_sonido.py timeline <mezcla.wav> --video <render.mp4>` da los eventos, los niveles y si cada sonido cae con su corte.
- **Mezcla:** −14/−16 LUFS, pico ≤ −1 dBTP.
- **Fuente de la música:** la investiga y elige Claude por momento narrativo (decisión del usuario, 15-10-2026), de fuentes con licencia verificada (CC BY 4.0 de Scott Buckley y Kevin MacLeod en el ep. 001), midiendo cada pista contra CuriosaMente (energía bajo 700 Hz, poco 2-5 kHz, poco pulso). Registrar licencia y texto de créditos en `sonido/licencias.md`; Content ID exige el crédito en la descripción al subir.

## 5. Escenas por código y render por escena

- **Una composición de HyperFrames por escena**, con sus anclas relativas a su inicio. Las escenas se unen con ffmpeg (mismo códec), y la voz y la mezcla entran al final.
  - Evita el render largo de una vez (riesgo de perder el navegador y de unos 25 GB/min de disco).
  - Permite rehacer una escena sola.
- **Código:** `produccion/escenas/Sxx/` (marcado y construcción con GSAP) sobre los componentes comunes de `fabrica/componentes/`:
  - encuadre, entra, sale y funde;
  - sello, ficha, placa y marcador;
  - pictograma, mapa y crédito.
  - Las piezas repetidas se escriben una vez.
- **Primero una escena piloto completa** (render, revisión y medida de tiempo y memoria). Se muestra al usuario antes de producir el resto.
- **Antes de cada render, `revision-audiovisual`:** tabla de intención, guion gráfico con imágenes y sonido, y **`revisar_textos.cjs` y `revisar_camara.cjs` en cada escena armada** (todo texto visible, entero, legible y dentro de su soporte durante toda su vida en pantalla; meta: cero problemas).
- **Después del ensamblado:** `quietud.py` sobre el episodio (tramos quietos con su texto) y una pasada de dirección emocional del sonido (lente 7 de `revision-audiovisual`).

## 5c. Revisión antes de mostrar (obligatoria, en este orden)

Ningún video llega a Felipe sin pasar por estas siete revisiones. Cada hallazgo se corrige en la fuente (`escenas_fuente.py`, `sonido_fuente.py`), se vuelve a renderizar solo la escena afectada y se repite la revisión.

1. **Anclas en orden:** `anclas.py` sin `anclas_fuera_de_orden` ni anclas estimadas.
2. **Huecos visuales:** `node fabrica/herramientas/huecos_visuales.cjs <produccion/> <palabras.json> --min 5`. Cada tramo con voz y solo cámara se acepta con un motivo (pregunta, remate, gesto que cambia) o se corrige según el mapa visual.
3. **Hoja por ancla:** `python3 -I fabrica/herramientas/hoja_anclas.py <produccion/> render/episodio-NNN.mp4 <carpeta>`, y se mira cada fotograma:
   - lo nombrado o explicado ¿se ve pasar?;
   - textos enteros, legibles y sin taparse entre sí;
   - nada fuera de su escena (en la grasa, el «solo 3» quedaba sobre la revista);
   - elementos anclados al cuerpo en su lugar cuando cambió una imagen.
   Si Felipe señaló un tramo, se agrega `--cada-segundo`.
4. **Cerca, a tamaño real:** los fotogramas dudosos se miran a 960 px o más; a escala de hoja no se ve si un texto chico se lee.
5. **Textos y cámara:** `revisar_textos.cjs` y `revisar_camara.cjs` (§5).
6. **Sonido medido** desde los stems: voz frente a fondo (unos 26 dB al inicio y 11-18 dB después) y cada efecto entre 10 y 20 dB bajo la voz. Un efecto por debajo de unos −35 dB rms probablemente no se oye: se avisa.
7. **Al mostrarlo:** decir qué no ha escuchado nadie todavía (por ejemplo, los párrafos no oídos de una toma).

## 5b. Trampas del código por capas (aprendido produciendo el ep. 001)

- **`fromTo` de GSAP se aplica en el segundo 0** («immediateRender»): si el «desde» tiene opacidad > 0 o un desplazamiento, el elemento aparece o se corre antes de tiempo. Para un elemento que ya se animó antes, usar `tl.set(…, t − 0,01)` + `tl.to(…)`; para partículas u ondas, `immediateRender: false`.
- **No combinar `scaleX(0)` con `rotate()` en el mismo elemento** (GSAP no puede descomponer la matriz y el elemento no aparece): la rotación va en un contenedor.
- **Trazos SVG:** con el trazo «vacío» igual se ve el extremo redondeado como un punto; `U.traza` ya oculta el elemento hasta su momento.
- **Filtros:** dar un valor inicial explícito (`blur(0px) brightness(1)`); desde «none», GSAP interpola mal y la capa puede volverse negra.
- **Revisar con `hyperframes snapshot --at t1,t2,…`** antes de renderizar: es rápido y muestra estos errores sin gastar el render.
- **Texto que se escribe:** `U.escribe` revela con margen para la tinta que sobresale y al final quita el recorte; las clases propias que se revelan parten de `clip-path: inset(-40% 115% -40% -15%)`, nunca de `inset(0 100% 0 0)`, que corta las cursivas.
- **Sellos y etiquetas:** en una línea (`white-space: nowrap`, ya en `.sello`) y con un tamaño que quepa en su ficha; la tinta en modo multiplicar desaparece fuera del papel.
- **Créditos:** llevan su propio fondo oscuro degradado (`.credito`), porque caen sobre imágenes de cualquier tipo.
- **Una composición por información nueva:** antes de mover la cámara sobre una ilustración para contar dos cosas, preguntar si la segunda cosa merece su propia imagen, esquema o personaje, o si la imagen puede **hacer** lo que dice la voz (un dibujo que se traza cuando «el ilustrador imaginó»). `revisar_camara.cjs` señala los recorridos.
- **Encuadres de llegada:** si la cámara se detiene cerca de un texto del mundo (una placa), que quede entero o fuera; nunca a medias en el borde.
- **Integrar el texto al mundo:** una placa o etiqueta montada en su objeto (la cámara baja hasta ella, sin corte) se lee mejor que un plano aparte con texto plano (la placa de S01, corregida por el usuario).
- **Sonido:** medir voz frente a cama por ventanas de 1 s con habla (2-5 kHz ≥ 15 dB); las camas con piano eléctrico o cuerdas brillantes necesitan paso bajo de 2,4-3,5 kHz.

- **Verticales 9:16:** el mismo motor, con `armar_escena.py --ancho 1080 --alto 1920` (la `.camara` pasa a 1210×2150), subtítulos con `U.subtitula` y piezas de `base.css` (`.titular`, `.etiqueta`, `.halo`, `.sello.vivo`, `.cierre`). El flujo completo (voz montada o nueva, anclas, dos mezclas y cierre) está en la skill `empaque-youtube`, en `references/verticales.md`.

## 5d. Cierre del canal (obligatorio en todo largo; Felipe, 06-11-2026)

Todo largo termina con el cierre de La Vuelta Curiosa: logo, nombre, @lavueltacuriosa, «Suscribirse» y «Me gusta», con la voz del clon («…Síguenos para la próxima, y si te gustó, deja tu like»). Sirve para medir cómo responde la gente y para sumar suscriptores. La voz se grabó una vez en `fabrica/canal/cierre/` y no se vuelve a generar. Va después de `anclas.py` y del ajuste del final: `python3 -I fabrica/herramientas/agregar_cierre.py <produccion/> <voz-sin-cola.wav> <voz-N.wav>`. Esto agrega la escena S(n+1) y sus anclas (`sNN_preguntas`, `_vuelta`, `_siguenos`, `_proxima`, `_like`); después se arma, se renderiza esa escena, se mezcla y se ensambla. Es la única excepción a «sin órdenes al espectador», y va fuera de la historia.

## 6. Entregar

- **Video para revisar:** `render/episodio-NNN-liviano.mp4` (H.264/AAC, unos 14 MB) enviado con SendUserFile, porque Felipe lo ve en el celular. Además, una copia WebM VP9/Opus en `investigacion-fabrica-videos/medidas/pruebas/` o junto al render para VS Code, que no reproduce AAC.
- Pedir lo que note con el minuto («1:20, el efecto está muy fuerte»).

Por cada etapa, 3-5 líneas:
- qué quedó listo;
- qué se decidió y por qué;
- qué necesita del usuario: aprobar el estilo, la música, las licencias;
- el costo registrado.

Para el primer episodio, el expediente completo está en `fabrica/episodios/001-arqueologos-del-futuro/produccion/`.
