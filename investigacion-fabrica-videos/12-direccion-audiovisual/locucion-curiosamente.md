# Locución de CuriosaMente: qué la hace agradable y qué le faltó a nuestra escucha v1

**Fecha:** 15-10-2026.

**Motivo:** el usuario escuchó la narración provisional del episodio 001 (voz B, clon de ElevenLabs v4). Notó cuatro problemas:
- momentos con acento de España;
- susurros donde no corresponden;
- frases exageradas, con cambios bruscos de tono o entusiasmo;
- la sensación de perder un narrador envolvente.

**Pedido:** entender la locución de CuriosaMente sin copiar su voz y mejorar la skill `direccion-locucion`.

**Etiquetas:** **MEDICIÓN** (calculado sobre la señal), **OBSERVACIÓN DEL USUARIO** (su oído), **INFERENCIA** (lectura nuestra, a confirmar escuchando).

Claude no oye el audio. Mide la señal y la cruza con el juicio del usuario. Gemini habría servido como "segundo oído" orientativo, pero respondió 503 (saturado) durante la sesión.

## 1. Material y método

| Grupo | Audio | Fuente |
|---|---|---|
| CuriosaMente (voz de Javier Lacroix) | Planetas (2018, 2,6 min) y Cristiada (2026, 13,5 min), voz separada con Demucs | `05-tecnologia/medicion-audio/` |
| | Aztecas (5,4 min) y Apellido (6,1 min), mezcla con música unos 14-27 dB bajo la voz | `00-fuentes/videos-referencia/` |
| España (control de acento) | Academia Play, *La Guerra Fría* y QuantumFracture, *Tierra plana*: 4 min de mezcla cada uno | ídem |
| El usuario (Chile) | sus dos tomas de 30 s con el teléfono, con las que se hicieron los clones A y B | `fabrica/prueba-motores/audio/clon/telefono/` |
| Nuestra v1 | escucha del episodio 001, 9:37, 97 líneas | `fabrica/episodios/001-…/audio/` |

**Herramientas** (locales, sin costo):
- `fabrica/herramientas/palabras_whisper.py`: palabras con tiempos.
- `fabrica/herramientas/analizar_locucion.py`, frase a frase:
  - tono mediano y rango (pyin);
  - nivel;
  - proporción de voz sonora (para detectar susurros);
  - pausas y respiraciones;
  - dos marcas de acento.
- **Marcas de acento:**
  - **c/z frente a s:** el pico de energía de 4-10,5 kHz en palabras con c(e,i)/z, comparado con palabras con s. Si la c/z queda muy por debajo, se pronuncia θ, la distinción de España.
  - **s final antes de consonante:** débil = aspirada (Chile); plena = México, España o lectura cuidada.

Datos: `datos/locucion/*.analisis.json`.

## 2. Resultados (MEDICIÓN)

| | Salto de tono entre frases, p90 (st) | Salto de nivel entre frases, p90 (dB) | Rango dentro de la frase (st) | Pausa típica entre frases (s) | Susurros | c/z − s (dB) | s final − s (dB) |
|---|---|---|---|---|---|---|---|
| CM Planetas | 3,7 | 2,6 | 11,7 | 0,18 | 0 | +0,1 | −3,5 |
| CM Cristiada | 3,8 | 1,5 | 10,3 | 0,16 | 0 | −0,3 | −3,8 |
| CM Aztecas | 4,6 | 1,6 | 10,5 | 0,22 | 0 | +0,3 | −4,6 |
| CM Apellido | 5,4 | 3,7 | 9,7 | 0,28 | 0 (2 avisos en listas) | −0,6 | −4,3 |
| España: Academia Play | 6,0 | 1,9 | 9,6 | 0,52 | — (mezcla) | **−11,5** | −3,5 |
| España: QuantumFracture | — | — | 15,3 | — | — | **−12,1** | −6,6 |
| **Usuario**, tomas A y B | 2,6 | 3,9-4,0 | 5,0-6,5 | 0,40-0,66 | 0 | −2,6 / +0,1 | **−18,6 / −16,6** |
| **Nuestra v1** (clon B) | **7,2** | **5,7** | 9,5 | 0,42 | **9** | −0,7 (con frases a −6/−11) | −6,8 |

Notas de método:
- La pausa típica se calculó con el mismo corte de frases de Whisper en todos los audios.
- En las mezclas, el detector de susurros no es fiable porque la música se cuela.
- La medida de respiración no distingue el "aire" que el clon pone al final de cada palabra; no se usa para concluir.

## 3. Qué hace CuriosaMente (INFERENCIA apoyada en la medición)

1. **La expresión vive dentro de la frase, no en el salto entre frases.**
   - Cada oración dibuja más de 10 semitonos.
   - La siguiente vuelve a la misma base: la desviación del tono mediano entre frases es de 1,8-1,9 st, y el salto p90 de 3,7-4,6 st.
   - El narrador suena siempre como la misma persona en el mismo lugar, aunque cuente un chiste o una tragedia.
2. **No cambia el volumen para actuar.**
   - Entre frases, el nivel casi no se mueve: desviación de 0,7-1,3 dB.
   - Lo único más bajo es el aparte cómico, unos 3,6 dB y **con voz plena**, cayendo al grave (medido en Planetas). **No susurra:** cero susurros en 27 minutos.
3. **Los saltos grandes de tono tienen motivo estructural:**
   - la pregunta del título y su respuesta;
   - las enumeraciones, donde la melodía sube y baja por elemento;
   - los encabezados de sección («Apellidos patronímicos»);
   - el sello de marca («¡Curiosamente!»).
   - Nunca son el remate de un dato.
4. **Las frases de una misma idea van enlazadas.**
   - Entre oraciones hay unos 0,15-0,3 s. Las pausas de 0,5-0,8 s quedan para listas y cambios de idea; las de más de 1 s, para secciones y para la marca.
   - Esa continuidad es lo que el usuario oye como "envolvente".
5. **El ritmo se adapta al tema, no a la frase:**
   - 5,1-5,7 sílabas/s;
   - la Cristiada, más grave, va más lenta y con menos remates agudos que Planetas.
6. **Acento:**
   - **seseo:** la c/z suena como s, igual que en el usuario;
   - **s final plena:** es mexicano, no chileno.
   - El usuario aspira la s final (−17/−19 dB). Esa es una de las huellas más claras de su identidad vocal.

## 4. Por qué la v1 sonó como sonó (causas)

| Lo que oyó el usuario | Medición | Causa probable |
|---|---|---|
| **Cambios bruscos y entusiasmo innecesario** | Saltos de tono p90 de 7,2 st (CM: 3,7-4,6). Las frases marcadas `sorpresa` y `remate` suben **toda la frase** 6-10 st sobre sus vecinas: «apenas siete de cada cien» (+8,6), «Ninguno en Italia» (+9,0), «yo también» (+9,8) | Las etiquetas `[excited]` y `[playfully]` cambian de registro en vez de dibujar la frase, y cada frase se genera por separado, como si fuera otra actuación |
| **Susurros que rompen la atmósfera** | 9 líneas con poca voz sonora: todos los apartes. **El susurro contagia:** «Nueva etiqueta: juguete» y «Hasta que excava otra casa» salen medio susurradas, porque la frase anterior susurrada entra como contexto | Etiqueta `[whispers]` en la intención `aparte`, más +3 dB de ganancia para compensar, lo que crea un salto de nivel de ±6 dB |
| **Pérdida del narrador envolvente** | Saltos de nivel p90 de 5,7 dB (CM: 1,5-2,6). Pausas entre líneas de unos 0,7 s con silencio digital | Frase por frase, cada línea queda aislada; las pausas de diseño separan oraciones que CM enlaza |
| **Acento de España en algunos momentos** | La c/z cae a −6/−11 dB, como θ, en algunas líneas informativas: «centímetro a centímetro» (3:37), «aparecería» (5:58), «aleación… doce» (7:13), «pozo» (7:58). La s final, −6,8 dB frente a −17 del usuario: el clon aspira poco | INFERENCIA: con estabilidad 0,5 y frases cortas, el modelo tiene más margen para alejarse de la muestra. La documentación de v4 dice que una estabilidad mayor mantiene la voz "más cerca de su base". Probar antes de afirmar |

## 5. Qué cambia en la dirección

Está llevado a la skill `.claude/skills/direccion-locucion/SKILL.md` (§1 y §7), como criterios y no como reglas fijas:
- **Un registro base:** la intención cambia el dibujo de la frase, no la altura de toda la frase.
- **Sin etiquetas de actuación por defecto.** La intención la llevan el texto (puntuación, orden, frases cortas) y el contexto.
- **Nada de susurros:** el aparte va seco y con voz plena, ligeramente más bajo y bajando, sin ganancia agregada. Una etiqueta solo si hay una razón narrativa que se pueda decir en una frase.
- **Generar por párrafo** (una idea, 2-4 oraciones), para que el modelo enlace, respire y mantenga el acento. Pausas de diseño solo entre ideas.
- **Antes de regenerar todo, una prueba corta** con 2-3 variantes del mismo párrafo, medida con `analizar_locucion.py` y **oída por el usuario**.
- **Escucha guiada** (§7 de la skill): qué oír primero (acento, susurros, saltos, continuidad) y qué dejar para después.

## 6. Límites

- **Una voz de referencia.** CM es un solo locutor. «Agradable» es el juicio del usuario y del público; las cifras describen, no prescriben.
- **Marcas de acento:** calibradas solo con 2 voces de España, 1 de México y 1 de Chile, sobre palabras cortas con tiempos de Whisper (±50 ms). Sirven para señalar líneas a escuchar, no para decidir.
- **Mezclas:** en Aztecas, Apellido y las referencias de España no se separó la voz. El tono y las pausas aguantan bien, los susurros no.
- **La prueba de variantes de la v2 quedó pendiente:** la clave de API de ElevenLabs llegó a su tope de 5.000 créditos (ver `fabrica/costos/README.md`).
