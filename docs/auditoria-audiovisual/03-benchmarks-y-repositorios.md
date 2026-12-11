# 03 · Referentes, repositorios y técnicas transferibles

Fecha: 2026-11-05. Datos: `investigacion-fabrica-videos/medidas/` (los 20 videos de `investigacion-fabrica-videos/00-fuentes/videos-referencia/`, medidos con el mismo método que los nuestros).

**Qué se observó y qué no.** Por cada referente observé su transcripción local (faster-whisper), sus mediciones de imagen, voz y sonido y, en ocho, hojas con un fotograma cada 5 s (`medidas/hojas/`). No vi el movimiento continuo ni escuché el audio. Las afirmaciones sobre interpretación vocal o música salen de mediciones; las de intención del autor son inferencias. Las cifras de popularidad no se volvieron a consultar.

## 1. Selección (8 referentes)

Criterio: formato cercano al nuestro (narración ilustrada o animada de 3-13 min), mezcla de idiomas y **estrategias narrativas distintas**, no popularidad.

| # | Video (enlace) | Canal | Estrategia de apertura | Por qué está |
|---|---|---|---|---|
| 1 | [¿Guerra Santa en México? La Cristiada](https://www.youtube.com/watch?v=SS4AKi9vvFg) | CuriosaMente | Tesis y valor moral: «vale la pena recordar… para que no se vuelva a repetir» | Largo narrativo (13:31) del referente explícito del proyecto |
| 2 | [¿De dónde viene tu apellido? (Parte 1)](https://www.youtube.com/watch?v=B3SL_4TvsSQ) | CuriosaMente | Pregunta personal («tu apellido») y descarte explícito («no haremos un estudio genealógico») | Pregunta sobre «tú», como la nuestra |
| 3 | [How did ancient civilizations make ice cream?](https://www.youtube.com/watch?v=7K3KdgDcdYc) | TED-Ed | Escena con personas y peligro: agentes de la CIA y una píldora envenenada en el batido de Castro (1963) | Tema cotidiano (frío) contado desde un acontecimiento |
| 4 | [The Infinite Hotel Paradox](https://www.youtube.com/watch?v=Uj3_KqkI9Zo) | TED-Ed | Problema con personaje: un gerente y un hotel lleno ante un nuevo huésped | Explicación abstracta convertida en situaciones |
| 5 | [The Immune System Explained I](https://www.youtube.com/watch?v=zQGOcOUBi6s) | Kurzgesagt | «Every second of your life you are under attack» y luego metáfora de ejército | Ciencia como conflicto con agentes |
| 6 | [WW1 – Oversimplified (Part 1)](https://www.youtube.com/watch?v=dHSQAEam2yc) | OverSimplified | Ironía: «Truly the height of civilization. Let's have a war.» | Humor y personajes con deseos |
| 7 | [Puedo convencerte de que la Tierra es plana](https://www.youtube.com/watch?v=YxELlBMP6W4) | QuantumFracture | Toma la creencia errónea del espectador y la defiende | Estructura de «idea errónea primero» (Muller 2008) |
| 8 | [La Guerra Fría en 7 minutos](https://www.youtube.com/watch?v=EXijvhBQ-u8) | Academia Play | Definición de manual, sin gancho | Contraejemplo: canal grande con apertura plana |

## 2. Qué hace cada uno (observado en transcripción y mediciones)

| # | Motivo para seguir | Dosificación | Imagen (quieto % · cortes/min · L*) | Voz (sd tono st · pausas ≥0,7 s/min) | Fondo en pausas (voz − fondo, dB) | Cierre |
|---|---|---|---|---|---|---|
| 1 Cristiada | Cronología de un conflicto con bandos | Alta, muchos nombres | 38 · 12,4 · 55 | 4,4 · 0,2 | −0,4 (la música sube al nivel de la voz en los huecos) | Anécdota final («pero no pegó») |
| 2 Apellido | Tu propio apellido | Media; reglas lingüísticas | 72 · 1,7 · 77 | 4,3 · 0,7 | 16,5 | Pregunta al espectador y llamado a comentar |
| 3 Helado | Cómo se hacía helado sin refrigerador; la escena de Castro | Media | 17 · 13,2 · 65 | 5,0 · 0,9 | 3,9 | Datos curiosos y otros videos |
| 4 Hotel | Cada huésped nuevo complica el problema | Baja: un concepto, muchas situaciones | 43 · 10,5 · 35 | 3,9 · 1,6 | 32 | Chiste que retoma al gerente |
| 5 Inmune | Batalla con giros (las bacterias se multiplican, llegan los refuerzos) | Alta, pero con roles visuales fijos | 24 · 7,7 · 71 | 5,2 · 1,7 | 9,4 | Agradecimiento |
| 6 WW1 | Personajes nacionales con deseos y rencores | Alta, sostenida por el humor | 59 · 21 · 39 | 6,3 · 2,1 | 11,0 | Horror de las trincheras: cambio de tono |
| 7 Tierra plana | ¿Me va a convencer? | Argumento por argumento | 9 · 4,7 · 37 | 5,2 · 1,5 | 15,6 | Reto al espectador para la semana siguiente |
| 8 Guerra Fría | Ninguno explícito; búsqueda escolar | Alta, de manual | 30 · 8,8 · 81 | 4,2 · 4,1 | 14,9 | «Gracias por ver el video» |
| — | **001** | Media-alta | 45 · 7,2 · **30** | 4,1 · **2,4** | **20,5** | Placa corregida y chiste |
| — | **002** | Media | 48 · 10,6 · **30** | 4,6 · **3,2** | **21,5** | Ejercicio del helado |

## 3. Principios transferibles (no fórmulas)

1. **No hay una apertura universal.** El 8 abre con una definición y aun así es un canal grande. El 2 abre con una pregunta tibia y un descarte. El 3 abre con un acontecimiento con personas. Lo que retiene depende del público que llega (búsqueda escolar frente a recomendación) más que de la técnica. **Inferido**, coherente con YouTube oficial (`02`, §8).
2. **Cuando el tema es cotidiano, se entra por un acontecimiento con personas** (3: CIA y Castro; 4: el gerente). Nuestro 002 entra por un objeto (las latas) y una pregunta, y la gente aparece después (los niños de 1990, al minuto 2).
3. **La explicación avanza por situaciones que complican, no por datos que se suman** (4: cada huésped nuevo; 5: cada fase de la infección). Es la causalidad de Trabasso (`02`, §2).
4. **Personajes con deseo, aunque sean naciones o células** (5, 6). Nuestras personas reales son rótulos.
5. **El fondo musical está presente en los huecos.** En CuriosaMente la música sube casi al nivel de la voz cuando esta calla (−0,4 a 16,5 dB). En nuestros videos queda 20-21 dB abajo. **Medido.**
6. **La voz encadena en vez de pausar.** CuriosaMente: 0,2-0,7 pausas largas por minuto; nosotros, 2,4-3,2. **Medido.**
7. **Luminosidad.** Casi todos los referentes animados trabajan con L* de 35-81; nosotros, 30. La excepción es Planetas de CuriosaMente (L* 21, fondo espacial). **Medido.**
8. **El cierre cambia el tono o devuelve algo al espectador** (6: el horror; 7: el reto). Nuestro 002 cierra con un ejercicio y el 001 con un chiste: el 001 está más cerca.

## 4. Repositorios (verificados con la API de GitHub el 05-11-2026)

Estrellas y actividad medidas con `gh api repos/…`. Popularidad ≠ capacidad demostrada de hacer videos entretenidos: **ninguno muestra evidencia de retención de audiencia**.

| Repositorio | ★ | Último push | Licencia | Qué resolvería para nosotros | Veredicto |
|---|---|---|---|---|---|
| [heygen-com/hyperframes](https://github.com/heygen-com/hyperframes) | 79.389 | 2026-11-05 | Apache-2.0 | Es nuestro motor (v0.8.155 instalada). Revisar las versiones nuevas antes de actualizar | Conservar |
| [remotion-dev/remotion](https://github.com/remotion-dev/remotion) | 70.985 | 2026-11-05 | Propia (gratis para individuos; licencia de empresa según tamaño) | Respaldo ya instalado (4.0.535) | Conservar como respaldo |
| [remotion-dev/skills](https://github.com/remotion-dev/skills) | 6.404 | 2026-11-05 | — | Skills oficiales: best-practices, captions, multimedia, render… Patrones para audio y subtítulos aplicables a HyperFrames | Aprender patrón |
| [calesthio/OpenMontage](https://github.com/calesthio/OpenMontage) | 76.994 | 2026-11-03 | **AGPL-3.0** | Producción agéntica completa. Lo más útil: análisis de un video de referencia (ritmo, escenas, estilo) antes de producir, y **el storyboard como compuerta de aprobación escena por escena antes de generar** | Aprender patrón; no integrar (AGPL, alcance enorme) |
| [WyattBlue/auto-editor](https://github.com/WyattBlue/auto-editor) | 5.780 | 2026-11-05 | Unlicense | Corta silencios y tramos sin movimiento: sirve para **medir** pausas muertas de nuestra voz | Probar como medidor |
| [Breakthrough/PySceneDetect](https://github.com/Breakthrough/PySceneDetect) | 5.390 | 2026-11-02 | BSD-3 | Detección de cortes y de planos que se repiten: medir «misma base durante N s» | Probar |
| [showlab/Code2Video](https://github.com/showlab/Code2Video) | 2.277 | 2026-08-24 | MIT | Videos educativos con Manim; evalúa con preguntas de comprensión («TeachQuiz») | Aprender patrón de evaluación |
| [TIGER-AI-Lab/TheoremExplainAgent](https://github.com/TIGER-AI-Lab/TheoremExplainAgent) | 1.513 | 2025-07-27 | MIT | Ídem, con evaluación multimodal | Vigilar |
| [harry0703/MoneyPrinterTurbo](https://github.com/harry0703/MoneyPrinterTurbo) | 139.672 | 2026-11-05 | MIT | Shorts por plantilla con stock | Descartar: produce justamente el video genérico que queremos evitar |
| [m-bain/whisperX](https://github.com/m-bain/whisperX) | 25.104 | 2026-10-22 | BSD-2 | Alineación por palabra más precisa | Vigilar (faster-whisper ya alcanza) |
| [YannickJadoul/Parselmouth](https://github.com/YannickJadoul/Parselmouth) | 1.297 | 2026-10-13 | GPL-3.0 | Praat en Python: prosodia más fina que librosa | Probar como medidor (uso local, no distribuido) |
| [audeering/opensmile](https://github.com/audeering/opensmile) | 857 | 2026-01-26 | Propia (no comercial sin licencia) | Rasgos eGeMAPS | Descartar por licencia |
| [resemble-ai/chatterbox](https://github.com/resemble-ai/chatterbox) | 27.586 | 2026-11-04 | MIT | TTS abierto con control de exageración emocional | Vigilar; no reemplaza el clon |
| [index-tts/index-tts](https://github.com/index-tts/index-tts) | 24.953 | 2026-09-29 | Propia | TTS con control de emoción y duración | Vigilar |
| [facebookresearch/audiocraft](https://github.com/facebookresearch/audiocraft) | 23.824 | 2026-03-03 | MIT (código); **pesos no comerciales** | Música a medida | Descartar para un canal que monetiza |
| [hkchengrex/MMAudio](https://github.com/hkchengrex/MMAudio) | 2.305 | 2026-02-23 | MIT (código; revisar pesos) | Sonido a partir del video: propuestas de efectos | Vigilar |
| [LAION-AI/CLAP](https://github.com/LAION-AI/CLAP) | 2.329 | 2025-05-15 | CC0 | Buscar efectos en una biblioteca local con texto («gotas en lata fría») | **Probar**: ataca el déficit de efectos |
| [facebookresearch/demucs](https://github.com/facebookresearch/demucs) | 10.406 | 2024-04 | MIT, **archivado** | Separar voz y música de referentes para medir mejor | Usar el modelo ya en caché solo para medir |
| [csteinmetz1/pyloudnorm](https://github.com/csteinmetz1/pyloudnorm) | 790 | 2026-01-04 | MIT | Sonoridad por tramo en Python | Opcional |
| [colour-science/colour](https://github.com/colour-science/colour) | 2.682 | 2026-11-03 | BSD-3 | Medir y corregir color con rigor (CIELAB, adaptación cromática) | **Probar**: control de paleta |
| [hahnec/color-matcher](https://github.com/hahnec/color-matcher) | 703 | 2026-02-24 | GPL-3.0 | Igualar cada imagen generada a una paleta de referencia (Reinhard, histogramas) | Probar como herramienta local |
| [QwenLM/Qwen2.5-Omni](https://github.com/QwenLM/Qwen2.5-Omni) | 4.096 | 2025-06-12 | Apache-2.0 | Modelo abierto que ve y oye: descripción local de tramos | Vigilar; no juez de interés |
| [yt-dlp/yt-dlp](https://github.com/yt-dlp/yt-dlp) | 205.477 | 2026-11-04 | Unlicense | Metadatos públicos, incluido el «heatmap» de «Más repetidos» | Ya instalado; usar solo metadatos |
| [ManimCommunity/manim](https://github.com/ManimCommunity/manim) · [motion-canvas](https://github.com/motion-canvas/motion-canvas) | 42.266 · 19.700 | 2026-11 · 2026-07 | MIT | Animación explicativa por código | No cambiar de motor |

**Patrones que conviene copiar como idea, no como código:**
1. **Compuerta de storyboard antes de gastar** (OpenMontage): la hoja de contacto de cada escena, con prompt y costo, se aprueba antes de generar voz o render. Coincide con el «paso 7» que el propio `fabrica/README.md` declara sin comando.
2. **Análisis del referente antes de escribir** (OpenMontage): qué conserva y qué cambia, por escrito.
3. **Evaluar por comprensión con preguntas** (Code2Video): mide si se entiende, no si engancha. Útil y limitado.
4. **Medir en vez de opinar:** auto-editor y PySceneDetect para pausas y planos repetidos; colour para la paleta.
