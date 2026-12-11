# Tensión en los largos: de la historia del héroe a preguntas que se abren y cierran (06-11-2026)

**Origen:** el guion del largo del ep. 004 (`historia/v3`, prompt `relato` v3) pasó todos los chequeos, pero Felipe notó que no deja pegado: «primero pensamos en la historia del héroe para hacer los videos largos… ahora hay mucha más investigación detrás». La investigación de cortos (`tension-en-cortos-2026-11-06.md`) se había aplicado solo al modo `cortos`. Aquí se investiga de nuevo, para el largo, y se compara el motor antiguo con el nuevo.

## Lo que cambió en el motor (`relato`, prompt v4)

El modelo escribe primero un **plan de tensión** (`PlanRelato`, en `plan.json`) y luego la prosa, en la misma llamada. El formato de `guion.md` no cambia.

| Campo del plan | Qué obliga | Chequeo (puro, `chequeos/relato.py`) |
|---|---|---|
| `creencia` | Lo que el espectador respondería, dicho como pregunta (nunca orden) | — |
| `escalera` (2-4) | Intentos que fallan, uno por escena, del más obvio al más profundo, cada uno tumbado por un hecho citado | C32 (error: misma escena, fuera de orden, tras la respuesta, hecho inexistente; aviso: sin citar, primero pasado el 40 %) |
| `preguntas` (P1…) | Cada escena salvo la última deja una pregunta pendiente que otra posterior cierra | C30 (error: se cierra antes de abrirse; aviso: escena sin nada pendiente) |
| `enlaces` | De una escena a la siguiente por «pero» o «por eso», con el hecho; nunca «y además» | C31 (error: «y además»; aviso: sin enlace o sin hecho) |
| `respuesta`, `terminos_respuesta`, `escena_respuesta` | No se filtra antes; su escena la dice | C33 (error) |
| — | Tras la respuesta, ningún dato nuevo salvo que cierre una pregunta; el final no trae datos | C34 (aviso) |
| — | Ningún trozo de cinco palabras se repite entre escenas (salvo el inicio en el final) | C35 (aviso) |
| — | Las tres primeras oraciones sin fecha ni lugar | C36 (aviso) |

Ningún chequeo predice la curiosidad (regla 10 del repo): solo impiden errores que se sabe que la matan. La lectura de Felipe y lo publicado deciden.

---

# Parte 1 · Qué sostiene a un espectador en un largo de divulgación (2-10 min)

Investigación web del 06-11-2026 para el motor guionista (flujo `planear`/`escribir`/`relato` largo).
Etiquetas: **[evidencia]** estudio con datos · **[oficio]** consejo de creador · **[inferencia]** deducción mía.
Solo se citan fuentes abiertas en esta sesión. Ninguna cifra de retención de YouTube que aparezca aquí
viene de YouTube salvo donde se dice; las «cifras de referencia» de blogs (30 %, 50 %, 70 %...) no tienen
fuente verificable y se omiten.

## 0. Lo de cortos que se extiende (o no) al largo

- Brecha de información / refutación / predecir antes: se extienden, pero **una sola brecha no dura 8 min**.
  Kang et al. 2009 [evidencia]: la curiosidad es una U invertida de la confianza («Reported curiosity was
  indeed an inverted-U-shaped function of P»): máxima cuando el espectador cree saber a medias. En un largo
  hay que **reabrir** esa incertidumbre varias veces, no estirar una.
  https://neuroecon.berkeley.edu/public/papers/Psychol%20Sci%202009%20Kang.pdf
- Prepreguntas en video [evidencia]: Carpenter y Toftness 2017 (N=85, 3 segmentos de ~2-2,5 min, Isla de
  Pascua): preguntar antes de cada segmento mejoró el aprendizaje, incluso del material no preguntado
  («12% higher»). Es la versión «por segmento» de Brod 2018. Toftness et al. 2018 encontró efectos más
  débiles en clases reales largas (solo leído el resumen en el buscador; no verificado).
  https://www.learningscientists.org/blog/2017/11/2-1
- Documento de MrBeast [oficio, abierto]: su estructura por minutos es justamente del largo (ver §1).
- Ovsiankina/Zeigarnik, spoilers, «but/therefore»: siguen igual; nada nuevo específico del largo.

## 1. Estructura de retención a lo largo del video

**Lo que dice YouTube (oficial)** [oficio de plataforma, no estudio]: el informe de retención marca
«Intro» (porcentaje que sigue a los 30 s), «Top moments», «Spikes» (revistos o compartidos; también pueden
ser confusión) y «Dips» («viewers are abandoning or skipping at that specific part»). Recomienda: si los
mejores momentos caen tarde, adelantarlos, «since audience size typically shrinks». Requiere ≥60 s y ≥100
vistas; se compara con tus 10 últimos videos de duración parecida. YouTube **no** publica una frecuencia de
re-ganchos ni umbrales de caída. https://support.google.com/youtube/answer/9314415?hl=en

**Caída con la duración** [evidencia, contexto MOOC, no YouTube]:
- Kim et al. 2014 (862 videos edX, datos segundo a segundo): el abandono crece con el log de la duración;
  modelo: 53 % de abandono previsto en un video de 5 min frente a 71 % en uno de 20. 61 % de los picos de
  interacción coinciden con **transiciones visuales**.
  https://pg.ucsd.edu/publications/edX-MOOC-in-video-dropouts-peaks_LAS-2014.pdf
- Guo, Kim y Rubin 2014 (6,9 M sesiones): «median engagement time is at most 6 minutes, regardless of total
  video length»; hablar rápido y con entusiasmo engancha más; recomiendan segmentar en bloques <6 min.
  https://pg.ucsd.edu/publications/edX-MOOC-video-production-and-engagement_LAS-2014.pdf
- Szpunar, Khan y Schacter 2013 (PNAS, clase de 21 min, grupos de ~16): preguntas intercaladas entre
  segmentos bajaron la divagación mental a 19 % de los sondeos frente a 39-41 % sin ellas y triplicaron las
  notas (17 % vs 6 %). Es la mejor evidencia de que **re-ganchar por segmento funciona**; el re-gancho era
  una pregunta, no un espectáculo. https://dash.harvard.edu/server/api/core/bitstreams/f3608457-a87d-4171-8f75-b068482e8233/content
- [inferencia] Bloques de 1,5-3 min, cada uno abierto por una pregunta propia, es coherente con estos tres
  estudios; ningún dato fija «cada 90 s» o «cada 2 min» para YouTube.

**Re-ganchos y su colocación** [oficio]:
- MrBeast (documento interno 2024, PDF abierto): «3 minute re-engagement» y otro «at the 6 minute mark»
  que «needs a little more explanation and will push the story in the back half»; minuto 3-6 = «the most
  exciting and interesting content that is also very simple»; la mitad final es donde «long explanation
  bits can live»; y «Don't ever signal the end of the video unless it's to build hype for the prize or payoff».
  https://cdn.prod.website-files.com/6623b7720b009050313e701c/66ede69453b7bbadcd2f05a8_How-To-Succeed-At-MrBeast-Production%20(2).pdf
  [inferencia] Para nosotros el «re-engagement» no puede ser espectáculo caro: es una pregunta nueva que
  nace de la respuesta anterior o un intento que falla (§3).
- Paddy Galloway (hilos de X, 2022): «The basis is always the story»; cortar lo que se arrastra o repite
  contenido anterior; los huecos de trama y «unanswered questions» echan gente; intro: «Only provide
  absolutely necessary context»; historias de YouTube = pago más grande, cortar momentos que no mueven la
  trama, conflicto/resolución. https://threadreaderapp.com/thread/1510219133895741443.html ·
  https://threadreaderapp.com/thread/1524478326596947968.html
- Mario Joos, «segmentation loss» [oficio, vía secundaria; su post en X no abrió]: se pierde gente justo al
  cerrar un tema y empezar otro; frases como «Moving on to step two» son una señal para irse.
  https://www.lenostube.com/en/youtube-audience-retention-average-good-and-best-benchmarks/
- Johnny Harris (podcast How I Write, resumen automático): la miniatura y el título son una «promise» que
  se cumple al final; sugerir que «there's more to discover» sin decirlo; prefigurar (foreshadowing);
  alternar tramos de cabeza y tramos emotivos; «conclusion energy» al final. https://videohighlight.com/v/zq4b96m1AvM
- José Luis Crespo (QuantumFracture): olvidar introducción-nudo-desenlace y «construirla en anillos»
  alrededor de un núcleo fuerte; «que vayas subiendo y bajando», con humor para «generar esos valles».
  https://mejorconectados.com/quantum-fracture-storytelling/
- Michael Stevens (Vsauce, AMA 2014): explora hasta que aparece una pregunta central; las tangentes que no
  encajan se cortan («TOO tangential»). https://amatranscripts.com/ama/michael_stevens_2014-04-21.html
- Derek Muller (ANU, 11-2026): «You want to get to a mystery. You want to get to a question»; meta: «a
  sudden reveal and it all makes sense». Entrevista: plantear «an interesting conundrum» y la gente «will
  come along with you on that journey». https://www.anu.edu.au/news/all-news/the-science-of-engaging-an-audience ·
  https://www.creatorhandbook.net/inside-veritasium-an-interview-with-dr-derek-muller-12ad2351a4b3/

**Qué causa caídas a mitad** (síntesis):
1. Transición anunciada entre bloques («ahora veamos...», «pasemos a...») [oficio: Joos].
2. Repetir lo ya dicho, resumir a mitad [oficio: Galloway].
3. Detalles interesantes pero ajenos a la cadena causal [evidencia: «seductive details», Rey 2012 d=0,30
   en retención y 0,48 en transferencia, según el resumen del buscador; la fuente primaria no abrió → tratar
   como no verificado]. Más sólido: Trabasso (§2) sobre los «callejones sin salida».
4. Falso final / señal de cierre antes de tiempo [oficio: MrBeast «Don't ever signal the end»; caída al
   «natural wrap up point» en un caso citado por LenosTube].
5. Contexto antes de la imagen/pregunta [oficio: Galloway, Harris «visual anchor before context»].
No encontré ningún análisis público con curvas que mida el efecto de una **lista** a mitad; que las listas
hagan caer es inferencia coherente con 2 y 3.

## 2. Evidencia académica para narración explicativa larga

- **Narrativo vs expositivo** [evidencia]: Mar et al. 2021, metaanálisis de 150 efectos, >33.000
  participantes: los relatos se entienden y recuerdan mejor que los ensayos, g = 0,55 (IC 95 % 0,31-0,79);
  hay heterogeneidad grande y algo de sesgo de publicación; ningún moderador significativo (poca potencia).
  https://www.yorku.ca/mar/Mar%20et%20al%202021_PB&R_Mem%20and%20Comp%20of%20N%20and%20E%20texts%20meta-analysis_Final.pdf
- **Causalidad y recuerdo** [evidencia]: Trabasso y van den Broek 1985 y la revisión de Cevasco y van den
  Broek 2019: lo que está en la cadena causal (tiene causa y consecuencia) se recuerda más, se resume más y
  se juzga más importante; los «dead ends» (sin consecuencia) se olvidan; agregar conexiones causales a un
  texto mejora recuerdo y respuestas en estudiantes. https://journals.copmadrid.org/psed/art/psed2019a8 ·
  https://eric.ed.gov/?id=EJ323878
- **Transporte narrativo** [evidencia]: Green y Brock 2000 (4 experimentos, N=97/69/274/258): el transporte
  = imaginería + afecto + atención; los muy transportados encuentran menos «false notes»; reducir el
  transporte reduce creencias coherentes con el relato; etiquetar «hecho» o «ficción» casi no cambia nada.
  [inferencia] Romper el transporte (aparte metodológico, cifra suelta, cambio de registro) es el costo de
  cada interrupción expositiva. https://www.communicationcache.com/uploads/1/0/8/8/10887248/the_role_of_transportation_in_the_persuasiveness_of_public_narratives.pdf
- **Suspenso, curiosidad, sorpresa** [evidencia]: Brewer y Lichtenstein 1982: suspenso = desenlace pospuesto
  tras un evento iniciador; curiosidad = evento significativo omitido y luego revelado; sorpresa = información
  crítica revelada tarde. Resultado: los textos con curvas afectivas gustan más que los planos, y **«narratives
  with resolved affect were liked better than those in which the affect was not resolved»**; sin evento
  iniciador o sin desenlace no se juzgan «historia». https://files.eric.ed.gov/fulltext/ED222854.pdf
  Sternberg [teoría]: suspenso = prospección (futuro incierto), curiosidad = retrospección («some past mystery
  while we go forward»), sorpresa = reconocimiento que obliga a releer lo anterior; son los tres «master
  effects» de toda narración. https://riviste.unimi.it/index.php/enthymema/article/download/1186/1395/
  [inferencia] Un largo divulgativo histórico usa sobre todo **curiosidad** (¿por qué pasó?) y puede sumar
  **suspenso** (¿lo logrará el siguiente?) si cada caso es un intento con resultado pendiente; la sorpresa
  sirve una vez, cerca del final, si reordena lo anterior.
- **Carga de información** [evidencia indirecta]: Guo 2014 (hablar rápido no perjudica; la segmentación sí
  ayuda) y Trabasso (los datos fuera de la cadena se pierden). No encontré estudio que dé un máximo de cifras
  por minuto; el límite de «pocas cifras» es oficio nuestro.

## 3. Casos históricos que escalan (no «y además»)

- [oficio] Sanderson (clase 3, 2025): «multiple failures, each more challenging than the last»; los fracasos
  muestran los límites del personaje, la fuerza del obstáculo o huecos de conocimiento; «The conflict and the
  struggle make the story, not the sequence of events»; el clímax debe ser «inevitable and surprising».
  «Yes, but / No, and» (atribuido a Kowal): cada intento logra algo con complicación, o falla y empeora.
  https://www.brandonsanderson.com/blogs/blog/brandon-sandersons-2025-overview-of-story-structure-lecture-3
- [evidencia] Trabasso: un caso que no causa nada del siguiente es un callejón sin salida y se olvida.
- [inferencia] Receta para N casos (N ≤ 3-4 en 8 min):
  1. Un solo problema que atraviesa todo (el del «tú» del inicio).
  2. Cada caso = alguien intenta resolverlo → resultado parcial → **la razón del fallo es más profunda que la
     del caso anterior** (técnica → material → física/biología → supuesto equivocado que tenía el espectador).
  3. El fallo deja una pregunta que solo el caso siguiente puede contestar (puente «por eso/pero»).
  4. Sube lo que está en juego: más gente, más dinero, más tiempo perdido, o más cerca del espectador.
  5. El último intento usa lo aprendido de los fallos: la respuesta principal se gana, no se anuncia.
  6. Prueba de supresión: si se quita un caso y el siguiente se entiende igual, ese caso sobra o está en mal orden.

## 4. Cierres

- [evidencia] Brewer y Lichtenstein: el afecto resuelto gusta más que el no resuelto → la pregunta del inicio
  se contesta explícitamente.
- [evidencia] Fredrickson y Kahneman 1993 (N=32 y 96, clips de cine): la evaluación retrospectiva depende de
  «snapshots» (pico y final), casi no de la duración → el final y el momento más fuerte pesan más que el
  minutaje; alargar no compra valoración. http://bear.warrington.ufl.edu/brenner/mar7588/Papers/fredr-kahneman-jpsp1993.pdf
- [oficio] MrBeast: no señalar el final salvo para anticipar el pago. Crespo: toda historia «tenga un cierre».
  Harris: la promesa del título se cumple y luego un tramo breve de sentido. Vsauce (análisis de terceros, no
  verificado): volver a la pregunta original con el contexto ganado.
- [inferencia] Un solo final: respuesta → vuelta al «tú» con la imagen del inicio transformada → corte. Nada
  de resumen, segunda moraleja, «en conclusión» ni lista de datos extra después de la respuesta.

## 5. Reglas para el prompt de guion largo (6-10, comprobables)

R1. **Una pregunta madre** en los primeros ~30 s, ligada al «tú», y respondida explícitamente solo en el
    último ~20 % del guion. *Programa:* sí parcial (posición de la primera «?» y del bloque marcado como
    respuesta; detectar con marcas de la escaleta).
R2. **Bloques de 1,5-3 min (≈200-450 palabras a ~150 ppm), cada uno abre con una pregunta nueva** que nace de
    lo anterior y cierra dejando otra abierta. *Programa:* sí (contar palabras por bloque; exigir «?» o marca
    de pregunta en las primeras 2 frases de cada bloque).
R3. **Cada caso termina en «pero/por eso» hacia el siguiente**, nunca en «además/también/otro caso».
    *Programa:* sí (lista negra de conectores al inicio de bloque: «además», «también», «otro ejemplo»,
    «por otro lado»; presencia de «pero/por eso/así que/entonces» en la frase puente).
R4. **La razón del fallo se profundiza**: el plan declara para cada caso «por qué falló» en una línea y las
    líneas no se repiten. *Programa:* parcial (campos no vacíos y distintos en la escaleta; la profundidad la
    juzga Felipe).
R5. **Sin transiciones anunciadas ni señales de cierre antes del final** («veamos ahora», «pasemos a»,
    «en resumen», «en conclusión», «para terminar», «antes de terminar»). *Programa:* sí (regex).
R6. **Sin callejones sin salida**: cada dato o personaje reaparece o causa algo después; los nombres y cifras
    que no vuelven se cortan. *Programa:* parcial (nombres propios y cifras con una sola aparición → aviso).
R7. **Sin repetición ni resumen a mitad**: ninguna frase reformula otra anterior. *Programa:* parcial
    (similitud de n-gramas/Jaccard entre frases > umbral → aviso).
R8. **Un solo final**: después de la respuesta, como máximo ~3 frases (vuelta al «tú») y corte; ninguna
    pregunta nueva ni dato nuevo tras la respuesta. *Programa:* sí (contar frases y cifras después de la
    marca de respuesta).
R9. **Densidad de cifras baja y espaciada**: ≤1 cifra por bloque y nunca dos en la misma frase.
    *Programa:* sí (extender `c07_digitos` por bloque). (Umbral = oficio nuestro, sin estudio que lo fije.)
R10. **Un cambio de imagen por idea nueva** (61 % de picos con transiciones visuales en Kim 2014): cada frase
    con hecho nuevo lleva su indicación visual. *Programa:* sí si el formato del guion tiene marca visual
    por párrafo.

Revisables sin LLM: R2, R3, R5, R8, R9, R10 completas; R1, R6, R7 como avisos; R4 solo forma.
Ninguna regla predice curiosidad (No negociable 10): son filtros de descarte barato, no aprobaciones.

## Huecos y advertencias

- No hay datos públicos de YouTube sobre frecuencia óptima de re-ganchos; todo «cada X segundos» es oficio.
- Los estudios MOOC miden clases, no divulgación narrativa; sirven para la forma (segmentar, preguntar), no
  para umbrales.
- No pude abrir: Hoeken y van Vliet 2000, Rey 2012, post original de Mario Joos, ningún material de
  CuriosaMente o Lemmino sobre su proceso, ni charlas de Tom Scott o Kurzgesagt sobre estructura.

---

# Parte 2 · Guiones largos con tensión y curiosidad: qué hay en GitHub y en la literatura (06-11-2026)

Alcance: lo que sirve para el modo `relato` (historia completa de una vez, JSON con escenas → bloques →
`afirmaciones`). Leí el código y los prompts de los repos marcados con «(leído)». Ya conocidos y no repetidos:
Xie y Riedl 2024, fable-teller, shuohao-skills, stickman-video-director, short-drama-factory, zack-d-films,
Spoiler Alert (2604.09854).

## Conclusión corta

1. Ningún sistema publicado muestra con evaluación humana que un LLM *escriba* curiosidad sostenida. Lo que tiene
   evidencia es: (i) plan explícito con estructura de datos (DOC, grafo narrativo), (ii) filtros de programa contra
   repetición, comentario y desvío del plan, (iii) búsqueda o elección sobre candidatos.
2. Lo mejor para nosotros es una idea nueva de un repo de 1 estrella: **cada evento declara qué preguntas del lector
   abre (`raises`) y cuáles cierra (`resolves`), y un validador exige que cada pregunta se abra y se cierre una sola
   vez**. Es lo que ya hace `c03_hilos` en el flujo largo, pero falta en `relato`.
3. La evidencia en contra de los jueces LLM se acumuló: no siguen el suspenso relativo, no ven la diferencia que los
   humanos sí ven, y prefieren estilo a contenido. Respalda la regla 10 del repo.

## Fuentes, una por una

### Planificación jerárquica y coherencia
**Re3** — github.com/yangkevin2/emnlp22-re3-story-generation · 257★ · último push 12-2022 · EMNLP 2022.
Premisa → plan (escenario, personajes, esquema) → borrador por trozos con rerankers → edición de contradicciones.
Humanos: trama coherente +14 pts absolutos y relevancia a la premisa +20 frente a la generación continua.
Adoptable: poco ya, porque escribir por trozos es justo lo que nos infló. Límite: GPT-3, los rerankers están entrenados.

**DOC / doc-storygen-v2** (leído) — github.com/yangkevin2/doc-story-generation · 161★ · 10-2023; versión para modelos
de chat en github.com/facebookresearch/doc-storygen-v2 · 94★ · 05-2026 · ACL 2023.
Esquema en árbol: cada nodo es `evento (10-20 palabras) + Scene: lugar + Characters: 1-3`. Humanos frente a Re3:
+22,5 pts coherencia, +28,2 relevancia al esquema, +20,7 interés (Surge AI). En código hay tres cosas útiles:
- `rewrite_module/heuristics.py::calculate_repetition_length_penalty`: castiga cada **5-grama repetido** dentro del
  texto o copiado del prompt, cada **oración con razón Levenshtein > 0,8** frente a una oración anterior, cada palabra
  larga duplicada seguida y una **lista de palabras de «comentario»** («this story», «the author», «passage»,
  «summar», «chapter», «narrat»…) que delatan cuando el modelo pasa de contar a analizar.
- `plan_module/outline.py::simple_outline_section_check`: un evento no puede ser pregunta ni imperativo, ni repetir un
  hermano; descarta candidatos «demasiado repetitivos».
- `scripts/story/prompts.json` (v2): jueces sí/no de una línea: «¿Ocurrió este evento en el pasaje?» (relevancia
  al plan) y «¿Esto es la historia o un comentario sobre la historia?».
Adoptable: el detector de repetición y el de «comentario» (en español: «en este video», «la historia de», «veremos»,
«como dijimos», «en resumen», «es decir»). Límite: el interés sube por el plan, no se mide; los sí/no son LLM.

**Dramatron** (leído) — github.com/google-deepmind/dramatron · 1.142★ · 07-2024 · CHI 2023.
Logline → título → personajes → escenas con `Place:` / `Plot element:` (etapa del viaje del héroe) / `Beat:` →
lugares → diálogo; cada escena se genera con `Summary:` + `Previous beat:` como contexto. `detect_loop` corta si un
párrafo idéntico aparece más de N veces. Evidencia: entrevistas con 15 profesionales de teatro y cine (cualitativa,
útil para coescribir, no mide tensión). Adoptable: etiquetar cada escena con su función en la estructura
(`Plot element`) para que un chequeo vea si la etapa avanza. Límite: diseñado para ficción con diálogo.

**StoryWriter** (leído) — github.com/THU-KEG/StoryWriter · 47★ · 06-2025 · arXiv 2506.16445.
Agentes AutoGen: cada evento con `Setting / Character / Action / Conflict / Plot Twist`; luego divide cada evento
en 3 subeventos y los **reparte entre capítulos** «para construir suspenso» (intercalado no lineal). Revisor que
reescribe si el capítulo se desvía del esquema. Adoptable: el campo `Conflict` obligatorio por escena. Límite:
código de prueba, revisor sin criterios, evaluación humana de un benchmark propio de 10.000 palabras.

**Agents' Room** — arXiv 2410.02603 (Huot, Lapata et al., DeepMind, ICLR 2025). Agentes de planificación
(conflicto, personaje, escenario, trama) escriben en un **scratchpad compartido**; escritores por tramo
(exposición, acción ascendente, clímax, desenlace). Humanos y LLM lo prefieren a extremo a extremo; los agentes
ajustados superan a los de cero ejemplos. Solo publicaron el dataset (github.com/google-deepmind/tell_me_a_story).
Adoptable: el scratchpad como campos *antes* de la prosa dentro de una sola llamada. Límite: sin código; ganancia
mayor con ajuste fino.

**CritiCS** (leído) — github.com/EMNLP-2024-CritiCS/Collective-Critics-for-Creative-Story-Generation · 14★ · EMNLP 2024.
Sobre el plan de DOC, críticos con persona (originalidad de trama, de estructura, de final inusual) proponen
cambios y un líder elige. Humanos: más creatividad y enganche sin perder coherencia. Límite: es juicio LLM; para
nosotros solo sirve como generador de alternativas que Felipe descarta, nunca como aprobación.

**SWAG** — github.com/jonnypei/swag-storytelling · 1★ · EMNLP Findings 2024. Un LLM discriminador elige la
siguiente «acción» de una lista cerrada (añadir giro, subir suspenso…). Mejor que extremo a extremo en GPT-4 y
humanos. Adoptable: la lista cerrada de movimientos como vocabulario por escena. Límite: necesita entrenar el
discriminador; el repo está casi vacío.

### Preguntas del lector, suspenso y orden de lo contado
**LLM-nonlinear-storytelling** (leído) — github.com/Starscream-11813/LLM-nonlinear-storytelling · 1★ · 10-2026 ·
arXiv 2610.21468. 83 obras anotadas (1.221 escenas, 657 hilos de preguntas del lector). Cada evento:
`core` (sujeto-verbo-objeto), `pre`/`post` (estado del mundo), `learns` (qué aprende cada personaje **y el lector**),
`raises`/`resolves`/`questions` (IDs de preguntas). Aristas `CAUSES`, `FORESHADOWS`, `REVEALS` (la explicación
llega después en lo contado que en la cronología), `SHARES`. El constructor **comprueba que cada pregunta se abra y
se cierre exactamente una vez** y reproduce el estado del mundo en orden. Evidencia humana (71 lectores, 3.528
juicios ciegos): prefieren historias escritas desde el grafo frente a las forzadas al orden publicado (72 % de los
juicios decisivos), **el juez automático no detecta esa diferencia**; y prefieren la historia cronológica del modelo
a la no lineal que se le pidió (la no lineal fue más difícil de seguir en el 81 %). Adoptable: el esquema
`abre/cierra/aprende_el_espectador` por escena y su validador; la advertencia de no forzar flashbacks. Límite:
ficción; las ablaciones por capa (A4 sin preguntas) están en los datos, no resumidas.

**Steering Readerly Dynamics** — arXiv 2611.00469 (11-2026). Predice una trayectoria de respuesta del lector
(suspenso, humor) por segmento y escoge entre 6 muestras la más cercana. Variante textual en el apéndice: tras cada
tramo, «READER QUESTIONS AFTER» con cinco preguntas y estado «STILL OPEN / ANSWERED». Señala que el
post-entrenamiento (RLVR/DPO) aplana la dinámica dramática. Límite: depende de un medidor LLM; sin código público.

**QUDsim** (leído) — github.com/AlliteraryAlligator/QUDsim · 6★ · 05-2025 · COLM 2025; también en
github.com/cshaib/diversity (33★). Segmenta en temas atómicos, genera las «preguntas en discusión» (QUD) que cada
tramo responde y mide cuánto un documento responde las QUD del otro. Hallazgo: los LLM **reutilizan la misma
progresión discursiva** entre textos distintos, más que los humanos. Adoptable: medir si nuestros guiones de
episodios distintos tienen el mismo esqueleto («suena a clase»). Límite: GPT-4 y costo; es diagnóstico, no gate.

**Matlin, Riedl et al., «Do LMs agree with human perceptions of suspense?»** — arXiv 2508.15794, COLM 2025.
Replican cuatro estudios psicológicos: los LM distinguen si un texto *busca* suspenso, pero **no estiman cuánto sube
o baja** dentro de la secuencia, y siguen puntuando alto con texto revuelto. Evidencia directa contra un juez de
tensión.

**Dramatis** (O'Neill y Riedl, AAAI 2014) y **Suspenser** (Cheong y Young, IEEE TCIAIG 2015). Modelos de
planificación: el suspenso sube cuando el protagonista tiene menos salidas ante un desenlace malo (Gerrig y
Bernardo 1994); Dramatis busca el mejor plan de escape y su curva se correlaciona con lectores. Adoptable como
idea de datos: por escena, «qué salidas quedan» (explicaciones que el espectador aún cree posibles) y que ese número
baje. Límite: dominios STRIPS, sin código vigente.

**Wilmot y Keller 2020** — arXiv 2004.14905; github.com/dwlmt/Story-Untangling · 10★. Suspenso como reducción
esperada de incertidumbre sobre estados futuros (Ely, Frankel y Kamenica 2015); se correlaciona con juicios humanos
en cuentos cortos. Adoptable: la definición operativa «cada escena cambia lo que el espectador cree sobre la
respuesta». Límite: modelos GPT-2, inglés.

### Lo que hacen los LLM mal en historias largas (evidencia)
- **StoryScope** — arXiv 2604.03136: 304 rasgos narrativos en 61.608 cuentos; la IA hace tramas pulcras de una sola
  línea, explica los temas en vez de dejarlos implícitos, cronología lineal; **Claude con escalada de eventos plana**.
- **ConStory-Bench** — arXiv 2603.05890: las contradicciones se concentran **a mitad del relato** y en hechos y tiempo.
- **Spoiler Alert** (ya leído): los LLM resuelven las preguntas casi de inmediato (23 % de picos locales sostenidos
  frente a 52 % en The New Yorker), mientras los jueces de rúbrica los califican por encima de humanos.

### Repetición y muletillas medibles
**EQ-Bench longform** (leído) — github.com/EQ-bench/longform-writing-bench · 47★ · 10-2025; slop-forensics
(372★). `core/metrics.py`: **palabras sobrerrepresentadas** respecto de `wordfreq` y que aparecen en ≥2 textos
distintos (tics del modelo), listas de bigramas y trigramas «slop», e **índice staccato** (oraciones y párrafos
cortos por 1.000 caracteres). Adoptable sin LLM y con nuestro propio corpus de guiones. Límite: los puntajes
de su rúbrica son de juez LLM; usar solo las métricas de conteo.

### Repos de «YouTube script» largo (anuncio, sin evaluación)
- superz1402/documentary-agent-kit (0★, 11-2026, leído `skills/s2-write-script/SKILL.md`): bloques JSON
  `{id, chapter, text, words, visual}`, gate de hechos contra `02_facts.md`, lista prohibida («little did she know»,
  «but here's the thing», **apilar preguntas retóricas**), duración ±3 %. Parecido a lo nuestro; sin medición.
- Dima911-png/longform-video-generator (0★, leído `prompts/1_script_generator.md`): capítulos con «Opening Hook» y
  «Closing Transition» que lleva al siguiente; nada verificable.
- Ambikagupta0807/youtube-scripts (1★, leído `prompts.py`): el LLM se pone nota «Curiosity & Hook Retention x/10».
  Justo lo que no hay que hacer.
- rahulanand1103/youtube-script-writer (40★), Cesium1377/youtube-documentary-automation (4★, n8n),
  tanishpatel165/youtube-script-maker-agent: investigación → estructura → escritura. Sin chequeos de tensión.
- No encontré ninguna herramienta que etiquete «pero / por eso / y además» entre escenas. Lo más cercano son grafos
  causales extraídos por LLM (R², arXiv 2503.15655, que borra ciclos y enlaces débiles con Prim).

## Propuestas para `relato` (prompt + campos + chequeos puros)

1. **Preguntas con ID en el guion** (de nonlinear-storytelling y nuestro `c03_hilos`). Añadir a `Guion`
   `preguntas: [{id: "P01", texto}]` y a `EscenaGuion` `abre: [P..]`, `cierra: [P..]`. Chequeo C30: toda pregunta
   se abre una vez y se cierra una vez en una escena posterior; la pregunta del video (P01) se cierra en el último
   tercio; ninguna escena intermedia termina sin al menos una pregunta abierta pendiente («hay algo que esperar»);
   la última escena no abre nada nuevo.
2. **Respuesta guardada, medida en palabras** (Spoiler Alert + nuestros `terminos_respuesta` de cortos). Llevar
   `respuesta` y `terminos_respuesta` al largo; C31: la primera aparición de esos términos cae después del 60-70 %
   de las palabras, salvo que la forma lo declare («respuesta temprana» de CuriosaMente, que ya usamos: entonces se
   exige otra pregunta abierta, la del «por qué», que sí se guarde).
3. **Enlace tipado entre escenas** (Parker y Stone; aristas `CAUSES`/`REVEALS`). Convertir `enlace` en
   `{tipo: "por_eso" | "pero" | "y_ademas", hecho: ID}`, donde `hecho` es la afirmación que provoca el giro o la
   consecuencia. C32: ningún `y_ademas` dos veces seguidas; `pero` exige un ID que contradiga una creencia
   declarada; estructural, no léxico, para no premiar el «pero» de muletilla.
4. **Lo que el espectador cree, escena por escena** (Dramatis/Wilmot: suspenso = cambio de creencia o salidas que
   se cierran). Campo `cree_ahora` (una frase) por escena y `fallidas` como en cortos, pero repartidas: cada
   explicación fallida se abre en una escena y cae en otra con su ID. C33: dos escenas seguidas con el mismo
   `cree_ahora` (normalizado) son estancamiento; las fallidas caen en orden y la última antes de la respuesta.
5. **Detector de lista de datos** (nuestra regla 3b). C34 sin LLM: más de N bloques seguidos con intención
   `informa`/`lista` y con afirmaciones nuevas, o más de K IDs distintos en una escena sin `abre` ni `cierra`
   → aviso; después de la escena que cierra P01, cualquier ID nuevo que no cierre otra pregunta → aviso.
6. **Repetición y comentario** (DOC + EQ-Bench). C35: 5-gramas repetidos entre escenas, oraciones con razón de
   similitud > 0,8 (`difflib.SequenceMatcher`, stdlib), mismo ID de afirmación usado en dos escenas no
   contiguas, y lista de frases de comentario en español («en este video», «como vimos», «en resumen», «es decir»,
   «la respuesta es»). C36 (diagnóstico, fuera del gate): palabras sobrerrepresentadas del motor frente al corpus de
   guiones aprobados por Felipe, para encontrar los tics que lo hacen sonar a clase.
7. **Plan dentro de la misma llamada, antes de la prosa** (Agents' Room/DOC, sin volver a escribir por escenas).
   Pedir primero en el JSON `preguntas`, `fallidas`, `respuesta` y, por escena, `conflicto` + `abre/cierra` +
   `enlace`, y después los `bloques`. Instrucción explícita del prompt: «cada escena termina con algo que el
   espectador aún no sabe y quiere saber; la siguiente lo responde a medias o lo complica». Subir `version:`.
8. **Sin flashbacks ni intercalado forzado** (nonlinear-storytelling: 81 % más difícil de seguir) y **ningún juez
   de tensión** (Matlin 2025, StoryScope, Spoiler Alert): los campos de 1-6 se validan por programa; si se quiere
   un LLM, solo como detector sí/no que marca para Felipe («¿esto cuenta o comenta?»), nunca como aprobación.
