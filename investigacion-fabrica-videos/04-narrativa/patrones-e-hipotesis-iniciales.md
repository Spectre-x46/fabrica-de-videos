# Patrones narrativos y audiovisuales — primeras hipótesis (Etapa 1)

Base empírica: 10 videos observados por fotogramas y transcripción (5 CuriosaMente, 5 TED-Ed) + 3 "making-of" de TED-Ed transcritos. **Muestra pequeña: todo lo que sigue son HIPÓTESIS o INFERENCIAS salvo donde se marca HECHO sobre la muestra.** La Etapa 2 debe intentar refutarlas con 30-45 videos más.

## 1. Cómo empiezan (0-15 s)

| | CuriosaMente (5/5) | TED-Ed (5/5) |
|---|---|---|
| HECHO en la muestra | Entra directo a la voz; en 4 de 5 hay una **afirmación cotidiana o universal seguida de la pregunta-título** antes del segundo 40 (apellido 0:12; aztecas 0:36; Ep1 0:10; planetas 0:00; Cristiada: tesis + título 0:16) | **Siempre** logo (0-5 s) + **epígrafe literario** (5-7 s) + inicio del relato a los ~7 s. Ninguno abre con pregunta hablada; el "gancho" es la promesa del título y la primera frase narrativa |
| INFERENCIA | El gancho de CuriosaMente es **el espectador mismo** ("tu apellido", "yo nací de mi mamá") o **un error ajeno** ("las películas confunden") | TED-Ed confía en que el espectador ya hizo clic por el título; no "vende" el video dentro del video |

Hipótesis H1: para un canal nuevo sin marca, el arranque tipo CuriosaMente (pregunta personal/error ajeno en los primeros 15 s) es más seguro que el arranque tipo TED-Ed (que presupone marca). A probar en Etapa 2 con retención no observable → solo podremos comparar vistas relativas, lo cual es débil.

## 2. Esqueletos narrativos observados (HECHO sobre la muestra)

1. **Taxonomía con rótulos** (apellido): pregunta → categorías → ejemplos → chiste.
2. **Comparación por ejes** (aztecas/mayas): A vs B en ubicación, tiempo, religión, lengua, política, ciencia → resumen de dos líneas.
3. **Cronología con metáfora extendida** (Cristiada: Iglesia-Estado como matrimonio y divorcio).
4. **Dos preguntas encadenadas** (planetas).
5. **Mitos → ciencia → esqueleto visual único** (Ep1: el árbol).
6. **Relato mítico lineal con anticipación y objeto cargado** (Perséfone: "una figura observaba", la granada).
7. **Problema de ingeniería con protagonista** (pirámide: Hemiunu y sus 20 años).
8. **Pruebas encadenadas** (gemelos mayas: cada "casa" es un módulo).
9. **Escalada de un experimento mental con alguien que puede perder su trabajo** (Hotel infinito).
10. **Juicio: fiscal vs defensa** (Reina Victoria).

Ninguno de los 10 usa el esqueleto "aventura de un personaje ficticio que viaja y aprende" que imaginábamos para Colón. Los más cercanos son 7 (protagonista histórico real con un problema) y 8 (héroes míticos con pruebas). Hipótesis H2: **la aventura caricaturesca con personaje inventado no es el formato dominante en los referentes exitosos; lo dominante es dar a una persona real o mítica un problema concreto y seguir su resolución.** Esto es compatible con el ejemplo de Colón si Colón es el protagonista con problema (llegar a Asia) y no un personaje inventado.

## 3. Analogías y metáforas visuales

- CuriosaMente: analogías **verbales cotidianas** en 4 de 5 videos, y **siempre se dibujan literalmente** (españoles/alemanes con salchicha; patinador y pizza; matrimonio/divorcio; García-oso). Son chistes y explicación a la vez.
- TED-Ed: en los mitos no hay analogías; en el Hotel, **todo el video es la analogía**; el método explícito de sus animadores (making-of "Visualizing big ideas") es: buscar la **estructura** del concepto en el guion → objeto cotidiano con la misma estructura → estilo de la época del guion.

Hipótesis H3: una "gramática" reutilizable es: *concepto → estructura (crece, se bifurca, se acumula, compite, se transforma) → objeto cotidiano con esa estructura → dibujo literal del objeto haciendo lo que hace el concepto*. Es formalizable para un LLM; la Etapa 2 debe recolectar 30+ pares concepto→metáfora de los videos para ver si el patrón se sostiene.

## 4. Personajes recurrentes: evidencia en contra de nuestra premisa

- HECHO sobre la muestra: **ningún personaje del canal reaparece** en los 5 videos de CuriosaMente ni en los 5 de TED-Ed. Los personajes son del episodio (el oso-García, el bávaro, el botones, Hemiunu). Lo recurrente en CuriosaMente es la **voz** (Javier Lacroix), el logo, el tono y el formato; en TED-Ed, el logo, el epígrafe, los narradores y la tarjeta final.
- Posible excepción a verificar: la pareja "director con megáfono + guionista con laptop" del gancho de aztecas/mayas (`cm_9yc4_t005`, `t015`) podría ser un recurso recurrente del canal para "lo que otros hacen mal". HIPÓTESIS H4, a comprobar barriendo 30 videos de CuriosaMente con 3 fotogramas cada uno.
- Implicación: la premisa del encargo ("personajes que aparecen repetidamente") no se sostiene en esta muestra. Un personaje fijo no es condición necesaria de éxito. Puede seguir siendo una ventaja de **marca** (reconocimiento en miniaturas, Shorts, merchandising) y de **costo** (reutilización de assets), pero esa es una hipótesis de negocio/ingeniería, no una observación de los referentes.

## 5. Humor

- CuriosaMente: humor **verbal** (acotaciones entre paréntesis en el guion: "Mira, qué a gusto", "se puso loco", "¡Glup!", "Ejem… ¡CuriosaMente!") y **visual por literalidad** (oso). Dosis: 1 chiste cada ~60-90 s en los videos cortos; casi ninguno en la Cristiada (tema trágico).
- TED-Ed: humor seco solo en el Hotel infinito; ausente en mitos e historia.
- INFERENCIA: el humor es rasgo de **identidad de CuriosaMente**, no requisito del género. Para nuestro proyecto es una decisión editorial, no un hallazgo.

## 6. Texto en pantalla e infografía

- CuriosaMente usa **rótulos de sección**, palabras clave, líneas de tiempo, mapas coloreados, tablas y cifras grandes. En la Cristiada hay texto en ~40 % de los fotogramas.
- TED-Ed casi no usa texto (mapas, fórmulas en tarjetas, documentos de prueba).
- INFERENCIA de ingeniería: el estilo CuriosaMente es **mucho más programable** (Remotion hace rótulos, líneas de tiempo, mapas, tablas) que el de TED-Ed (animación de personajes con dirección de arte).

## 7. Material real (fotografía, video, documentos)

- HECHO: 4 de 5 videos de CuriosaMente insertan fotografías o videos reales con crédito en pantalla (museo, NASA, archivo histórico, Warner Bros). TED-Ed: 0 de 5.
- INFERENCIA: es una decisión de **costo y autoridad**: la foto sustituye ilustración y da credibilidad. Para temas históricos del currículo (Colón, independencia, pueblos originarios) hay abundante material de dominio público (grabados, mapas, códices). Riesgo: licencias.

## 8. Cierres

- CuriosaMente: chiste o frase memorable + **llamado a la acción comercial** (suscribir, Patreon, libro, comentar) en 4 de 5; "dato extra si llegaste al final" en 1.
- TED-Ed: frase que conecta con el presente o pregunta abierta; tarjeta con dos lecciones relacionadas; en 1 de 5, mensaje de patrocinador.

## 9. Duración y densidad

- CuriosaMente: mediana 8,1 min en el catálogo; la muestra va de 2:36 a 13:31. Guiones muy densos (≈150 palabras/min estimadas a partir de los subtítulos).
- TED-Ed: mediana 5,2 min; la muestra 4:57-6:20; guiones de ~700-900 palabras.
- HIPÓTESIS H5: para un canal nuevo, 5-7 min es el rango que ambos referentes usaron en sus videos más vistos (apellido 6:05, aztecas 5:27, Hotel 6:00, Perséfone 5:33). Los videos de 13 min de CuriosaMente son recientes y rinden peor en vistas, pero la antigüedad confunde el dato.

## 10. Contraejemplos y advertencias

- Un mismo video de CuriosaMente tuvo 132 k vistas y luego 6 M al resubirse: **el contenido no determina las vistas**; miniatura, título, momento y algoritmo pesan (HECHO; causa DESCONOCIDA).
- Los Shorts de CuriosaMente igualan en vistas a sus 651 videos largos. Un canal "largo" puede vivir de Shorts como embudo; la monetización de Shorts es distinta (Etapa 4).
- Los videos más vistos de TED-Ed son acertijos (participación activa), no historias.
- La Cristiada (13 min, sin humor, casi sin personajes, muy informativa) existe y el canal la produce en 2026: el propio referente **no** sigue siempre su fórmula.

## 11. Qué hace falta para convertir esto en una "gramática"

1. Ampliar a ≥20 CuriosaMente y ≥15 TED-Ed, estratificando por año y vistas (necesita las fechas del segundo pase de metadatos).
2. Codificar cada video con las variables de las tablas comparativas (gancho, esqueleto, protagonista, analogías, texto, foto real, humor, cierre) para contar frecuencias en vez de intuir.
3. Recolectar pares concepto→metáfora visual (H3).
4. Barrido de personajes recurrentes en CuriosaMente (H4) con 3 fotogramas por video sobre 30 videos.
5. Resolver el audio: sin escucharlo no podemos decir nada sobre ritmo, pausas, SFX ni música (ver `99-registro/estado.md`, decisiones pendientes).

## 12. Sonido (añadido tras medir dos archivos locales de CuriosaMente, 2026-10-13)

HECHO (2 videos, 2018 y 2026, medidos con Demucs + ffmpeg; detalle en `05-tecnologia/medicion-audio/`): un mismo locutor (f0 mediana 167,8 Hz en ambos), atmósfera tonal continua pegada a la voz (a −27 dB en 2018, a −14 dB en 2026), mezcla muy comprimida (LRA 4,1 → 2,1 LU), SFX que acompañan objetos animados e infografías y no los chistes verbales, cierre musical rítmico (120-140 bpm). Hipótesis H6: el "abrazo" voz-atmósfera y la ausencia de SFX cómicos son rasgos estables del canal; H7: la locución se ajusta al tema (176 ppm ciencia ligera, 145 ppm historia trágica). Contraejemplo a buscar: un video del canal con SFX en chistes o con cama rítmica.

**Revisión de H6 tras el análisis musical (`06-sonido/identidad-sonora-curiosamente.md`, misma fecha):** lo estable no es "una atmósfera" sino un **sistema**: (a) música original de autores fijos (HECHO: 270/286 descripciones; "Galo Ortiz, basado en Mary Camarena y Jorge Verdín" desde 2025); (b) cama muy grave que deja vacío el rango 2-5 kHz (2,4 % y 2,9 % de su energía); (c) nivel fijo por bloque **sin ducking** (r voz-música ≈ 0 en 2026); (d) continuidad a través de los cortes de imagen; (e) voz desde 0,1 s; (f) misma música de cierre en 2018 y 2026. Lo que cambia con el tema: instrumentación, modo (mayor arpegiado ~120 bpm en ciencia; menor punteado/dron en historia), nivel (−27 → −14 dB) y afecto. Nueva H8: la "casa compositora" con material temático reorquestado es el mecanismo de continuidad de identidad sonora; a contrastar con un video de la era Solís (2021-2024).
