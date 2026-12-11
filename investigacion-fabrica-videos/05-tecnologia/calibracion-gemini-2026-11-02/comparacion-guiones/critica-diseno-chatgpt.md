Share
You said:
Necesito que destruyas este diseño. No quiero elogios: busca qué está mal, qué sobra, qué falta y qué no va a funcionar. Si algo está bien, dilo en una línea y sigue.

CONTEXTO
Tenemos una fábrica automatizada de videos de divulgación en español de 5 a 10 minutos: animación con ilustraciones, voz clonada, un canal nuevo y chico. El guion lo escribe un motor con modelos de lenguaje, por etapas (biblia, hitos, escaleta, escritura por escena, chequeos, jueces). La meta es automatizar: no queremos paneles de personas en el ciclo. El dueño del canal lee el guion y oye la voz, y decide publicar.

QUÉ NOS PASÓ
- Producimos un video completo que pasó todos los chequeos y puntuó bien. El dueño no lo entendió y no le enganchó. La pregunta («¿de dónde saca un árbol todo lo que pesa?») no le importaba a nadie, y además la escena central le pareció normal.
- Le dimos a un modelo multimodal videos para puntuar «engancha» de 1 a 5. Le puso 4 o 5 a casi todos, incluido el rechazado. No distingue. El juez de guion con LLM también puntuó alto al guion rechazado.
- Sobre el guion, el dueño dijo: es una clase, no una historia; no me des órdenes («guarda esa respuesta»); no pierdas tiempo con nombres propios; lo que me engancha es que lo que oigo le está pasando a alguien que estoy viendo, y que la voz me hable a mí.
- En CuriosaMente, un canal de referencia, los títulos más vistos son del tipo «¿De dónde viene tu acento?» o «¿Por qué nos salen costras?». Una pregunta nueva, «cuando bajas de peso, ¿por dónde se va la grasa?», sí le despertó curiosidad.
- Datos de nuestros clips: se pierde cerca del 60-70 % antes de los 3 segundos; cada clip recibe un solo lote de vistas en unas horas y se frena; más de 4.000 vistas en clips llevaron casi nadie al video largo.

EL DISEÑO: «MOTOR DE CURIOSIDAD»
Teoría de base: la curiosidad nace cuando alguien nota un hueco entre lo que sabe y lo que quiere saber (Loewenstein, 1994), y es máxima con una confianza intermedia (Kang, 2009): si cree saberlo todo o no sabe nada, baja.

1. Datos antes de investigar (herramienta sin LLM). Para cada pregunta candidata: autocompletado de YouTube y Google en español, vistas y antigüedad de los videos que ya la responden, vistas frente a suscriptores del canal. Entrega señales, no un puntaje total. Rechaza si nadie la busca y nada adyacente rinde.

2. Contrato de curiosidad (etapa LLM previa a la biblia, se guarda como archivo): la pregunta como la diría el espectador en menos de 12 palabras; dónde le toca (cuerpo, casa, día); la respuesta que ya cree tener; por qué esa respuesta no le basta; lo que cambia en su vida cuando lo sabe; quién vive la historia (el espectador como protagonista, una persona real como guía que aporta autoridad); una escalera de preguntas: cada respuesta abre la siguiente, y la respuesta principal llega en el primer tercio.

3. Reglas de escritura en los prompts: relato continuo con causas a la vista, una persona a quien seguir, pocas cifras, sin órdenes, sin nombres propios desconocidos, sin anuncios («volvamos», «leamos»), sin aclaraciones de producción.

4. Chequeos sin LLM sobre el guion: órdenes al espectador; anuncios; nombres propios desconocidos; cifras seguidas; exceso de frases sueltas de pocas palabras; la pregunta del espectador en los primeros 15 segundos; respuesta principal en el primer tercio; que el cierre responda.

5. Jueces LLM solo para señalar frases concretas con cita literal, nunca para aprobar. No se usa ningún puntaje de «engancha» para decidir.

6. Revisión multimodal de borrador con video: solo describe, por tramo, quién está en pantalla, qué le pasa y si calza con la voz.

7. Bucle con datos reales: retención por escena de la API de YouTube, comparada con videos de duración similar; la caída se asocia a la escena; el motor propone cambios de reglas y el dueño aprueba. Además, pruebas A/B de título y miniatura en la plataforma.

RESPONDE
1. Los 5 defectos más graves de este diseño, en orden, y por qué fallaría en la práctica.
2. Qué de todo esto es teatro: parece riguroso pero no cambiaría ningún resultado.
3. ¿Se puede construir de verdad un «motor de curiosidad» o es una mala idea? ¿Qué es lo más cercano que sí funciona? ¿Qué hacen los que lo logran? Si tienes fuentes, cítalas, y di qué es evidencia y qué es opinión.
4. Con pocos videos y un canal chico, ¿qué señales sirven y cuáles son ruido? ¿Cómo aprender sin engañarse con muestras tan pequeñas?
5. La objeción más fuerte contra usar un héroe, un guía y un espectador protagonista en estos videos.
6. Reescribe el diseño en su mínima versión que sí cambiaría resultados: máximo 10 líneas.
Show less
ChatGPT said:
Auditoría crítica: «Motor de curiosidad»

Veredicto: el diseño intenta resolver un problema editorial mediante una arquitectura de validación. Esa es su debilidad fundamental.

Han construido una fábrica capaz de verificar que un video cumple las condiciones que ustedes mismos establecieron. Pero esas condiciones no predicen si alguien querrá verlo.

El video del árbol es la prueba: cumplió las reglas, recibió buenas puntuaciones y fracasó ante su primer espectador crítico.

La nueva propuesta corrige algunos síntomas, pero conserva el supuesto peligroso: que el interés humano puede descomponerse en requisitos, verificarse y ensamblarse automáticamente.

1. Los cinco defectos más graves
1. Confunden curiosidad cognitiva con demanda de entretenimiento

Gravedad: crítica.

La teoría de la brecha de información explica un mecanismo de curiosidad. No demuestra que una pregunta vaya a producir un clic, cinco minutos de atención o satisfacción.

Una persona puede preguntarse de dónde obtiene un árbol su masa y, aun así, no tener ningún deseo de ver ocho minutos sobre ello.

El diseño confunde cuatro fenómenos distintos:

Reconocer que desconozco algo.

Querer conocerlo.

Elegir un video para conocerlo.

Disfrutar del proceso de descubrirlo.

La distancia entre esos fenómenos es enorme.

La pregunta sobre la grasa tiene ventajas que la del árbol no tiene necesariamente: conexión corporal, experiencia cotidiana, posibles creencias equivocadas y una respuesta contraintuitiva.

Pero tampoco garantiza un video interesante.

Por qué fallaría: el motor seleccionaría preguntas que producen brechas de conocimiento, no necesariamente experiencias audiovisuales que las personas desean consumir.

Corrección: no evalúen únicamente la pregunta. Evalúen la combinación pregunta + revelación + demostración visual + promesa de entretenimiento.

2. El filtro de datos puede eliminar precisamente las mejores ideas

Gravedad: crítica.

La regla «rechaza si nadie la busca y nada adyacente rinde» es especialmente peligrosa para un canal de divulgación.

Muchos espectadores no buscan activamente la respuesta a una pregunta porque todavía no saben que esa pregunta existe.

YouTube tiene consumo basado en búsqueda, pero también descubrimiento por recomendaciones. Son comportamientos diferentes.

El autocompletado muestra expresiones de búsqueda, no necesariamente oportunidades de entretenimiento. Las vistas divididas por suscriptores tampoco son una medida limpia de interés: mezclan antigüedad, distribución, reconocimiento del creador, empaque y otras variables.

Además, una idea excelente puede estar formulada de una manera que nadie escribiría en un buscador.

Por qué fallaría: optimizarían para demanda expresada, penalizando la curiosidad latente.

Corrección: usen los datos para identificar competencia, formulaciones y antecedentes, nunca como veto automático. Debe existir una vía para preguntas novedosas sin demanda de búsqueda demostrable.

3. El contrato de curiosidad se convierte en otra fábrica de cumplimiento

Gravedad: crítica.

El contrato parece solucionar el problema anterior, pero introduce una nueva lista de requisitos que el modelo puede satisfacer sin producir nada interesante.

Considere estos campos:

«Dónde le toca»: el modelo siempre encontrará alguna conexión cotidiana.

«Qué cambia en su vida»: puede inventar una transformación insignificante.

«La respuesta que ya cree tener»: puede atribuir al público una creencia que nadie tiene.

«Por qué esa respuesta no basta»: puede fabricar una contradicción.

«Escalera de preguntas»: puede producir transiciones artificiales.

El problema no es que esos campos sean inútiles. Es que la capacidad de rellenarlos no constituye evidencia de interés.

Un modelo competente puede fabricar una justificación convincente para una premisa mediocre.

La exigencia de entregar la respuesta en el primer tercio también es arbitraria. Algunas historias necesitan revelarla temprano y explorar consecuencias; otras necesitan construir el descubrimiento. No existe una posición universal.

Por qué fallaría: obtendrían documentos de planificación cada vez más sofisticados, pero seguirían sin distinguir una premisa irresistible de una premisa simplemente coherente.

Corrección: sustituir el contrato por una prueba de concepto audiovisual breve. La premisa debe demostrar su potencial en una escena, no en una ficha.

4. Han eliminado a los jueces defectuosos, pero no han construido una señal alternativa

Gravedad: alta.

Eliminar las puntuaciones de «engancha» es correcto. Sin embargo, limitar los LLM a señalar frases concretas no resuelve el problema de selección.

Un juez puede detectar:

Una explicación incomprensible.

Una contradicción.

Una transición sin causa.

Una imagen que no demuestra lo narrado.

Pero no puede garantizar que una historia provoque interés.

La revisión multimodal propuesta solamente verifica correspondencia entre imagen y voz. Eso no basta.

Una animación puede representar perfectamente lo que se narra y seguir siendo aburrida.

Por ejemplo, si la voz dice que la grasa sale principalmente del cuerpo como dióxido de carbono, mostrar una persona respirando es congruente. Pero una representación visual del recorrido de los átomos podría ser mucho más reveladora.

Por qué fallaría: controlarían errores de ejecución sin medir la fuerza de la experiencia.

Corrección: exigir que cada video tenga al menos una revelación cuya representación visual aporte comprensión o sorpresa que la narración sola no conseguiría.

5. El aprendizaje con retención puede fabricar conclusiones falsas

Gravedad: alta.

La etapa 7 es la más peligrosa si el sistema empieza a modificar reglas automáticamente.

Una caída de retención no identifica su causa.

Puede coincidir con una escena porque:

Terminó una revelación y el espectador quedó satisfecho.

La voz se volvió monótona.

La animación perdió dinamismo.

El título prometía otra cosa.

La audiencia recibida no era la adecuada.

El espectador simplemente fue interrumpido.

Asociar una caída a una escena no demuestra que esa escena la haya causado.

Además, comparar videos de duración similar no controla las diferencias de audiencia, fuente de tráfico, tema ni expectativas.

Con pocas publicaciones, el sistema terminará descubriendo patrones en fluctuaciones aleatorias.

Por qué fallaría: convertirían correlaciones débiles en reglas editoriales permanentes. Eso puede empeorar el canal con cada iteración.

Corrección: tratar las métricas como generadoras de hipótesis, no como diagnósticos. Una regla solo debe cambiar después de observar un patrón repetido y una prueba que realmente lo discrimine.

2. Qué partes son teatro de rigor

Componente

	

Problema

	

Decisión




Contrato de curiosidad con múltiples campos

	

Permite racionalizar casi cualquier tema

	

Reducir drásticamente




Límite de 12 palabras

	

Precisión arbitraria sin relación demostrada con el interés

	

Eliminar




Respuesta en el primer tercio

	

Confunde una estructura posible con una ley narrativa

	

Eliminar




Pregunta en los primeros 15 segundos

	

Puede incentivar introducciones mecánicas

	

Sustituir por promesa clara




Detector de nombres propios

	

Penaliza detalles que podrían aportar credibilidad o interés

	

Convertir en advertencia




Detector de frases cortas

	

Confunde ritmo narrativo con longitud sintáctica

	

Eliminar como regla




Vistas/suscriptores

	

Métrica muy contaminada para inferir demanda

	

Solo contexto




Jueces con citas literales

	

Detectan defectos locales, no interés global

	

Conservar con alcance limitado




Multimodal que comprueba correspondencia

	

Puede validar ilustraciones correctas pero irrelevantes

	

Rediseñar




Motor que modifica reglas por caídas de retención

	

Sobreajuste y atribución causal injustificada

	

Bloquear automatización

El mayor teatro no es un chequeo específico. Es la suma de todos ellos.

Veinte verificaciones débiles no se convierten en una validación fuerte por estar automatizadas.

Hay algo rescatable en una línea: separar generación, verificación factual y revisión editorial reduce ciertos errores, pero no resuelve la selección creativa.

3. ¿Se puede construir realmente un motor de curiosidad?

Sí, pero no como lo han definido.

No construiría un sistema que determine si algo es interesante. Construiría un sistema que genere, contraste y descarte hipótesis editoriales antes de gastar recursos en producirlas.

Qué respalda la evidencia

Evidencia científica: Loewenstein (1994) propone que percibir una brecha de conocimiento puede generar curiosidad. 
DOI

La relación entre curiosidad y confianza intermedia también cuenta con evidencia experimental. Pero un estudio de replicación de 2023 encontró un matiz importante: la relevancia percibida de la información modifica esa relación. Cuando la información importa, puede despertar mucha curiosidad incluso con poca confianza inicial. 
PMC

Esto cuestiona el uso de la confianza intermedia como principio de selección universal.

Lo que esa evidencia no demuestra: que podamos predecir qué pregunta funcionará en YouTube, cuánto tiempo permanecerá alguien mirando o qué historia tendrá éxito comercial.

Qué hacen los creadores que consiguen mantener la atención

Mi interpretación editorial, no una ley científica, es que los buenos divulgadores suelen combinar tres operaciones:

1. Promesa reconocible

La audiencia entiende inmediatamente qué descubrimiento le ofrecen y por qué podría importarle.

2. Demostración que transforma la comprensión

No se limitan a entregar datos. Hacen visible un mecanismo, una contradicción o una consecuencia que el espectador no había comprendido.

3. Progresión con recompensa

Cada tramo aporta algo nuevo. La historia no depende exclusivamente de retrasar una respuesta hasta el final.

La diferencia fundamental entre una clase y una historia no es que una entregue conocimientos y la otra no.

Es que en una historia cambia algo que el espectador puede seguir: una expectativa, una situación, un problema, una interpretación.

El sistema más cercano que sí construiría

Un motor de desarrollo editorial experimental, con tres filtros:

Filtro A: potencial de la premisa. Generar muchas preguntas y buscar un descubrimiento verificable, sorprendente y visualizable. Usar antecedentes externos sin descartar automáticamente ideas inéditas.

Filtro B: prototipo audiovisual. Producir únicamente 30–60 segundos de la escena decisiva. Si la mejor parte de la idea no funciona, no invertir en ocho minutos.

Filtro C: comportamiento observado. Publicar, estudiar los resultados y formular hipótesis específicas para la siguiente producción.

No prometería predicción fiable de viralidad. Prometería reducir el coste de probar ideas y eliminar errores repetibles.

Hay una limitación inevitable: sin espectadores humanos antes de publicar, no existe una validación independiente del interés previo a la publicación. El dueño puede servir como filtro editorial, pero no como representación estadística de la audiencia.

La automatización puede conservarse; lo que no puede hacerse es presentar la autocrítica entre modelos como si fuera una prueba de mercado.

4. Con pocos videos y un canal pequeño, ¿qué señales sirven?

La primera separación imprescindible es entre distribución, elección y consumo.

Embudo diagnóstico

Impresiones

¿YouTube mostró el video?

Clics / CTR

¿La promesa hizo que lo eligieran?

Retención inicial

¿El comienzo cumplió la expectativa?

Tiempo visto y retorno

¿La experiencia sostuvo el interés y motivó a volver?

Cada etapa puede fallar por razones distintas. No se puede inferir la calidad del guion únicamente a partir de las vistas.

Señales que conservaría

Señal

	

Utilidad real




Impresiones y fuente de tráfico

	

Contexto imprescindible para interpretar cualquier resultado




CTR por fuente

	

Indicio de atractivo del empaque para la audiencia alcanzada




Retención a 30 segundos

	

Diagnóstico del inicio y de la expectativa creada




Caídas grandes y repetidas

	

Localización de posibles problemas narrativos




Duración media y porcentaje visto

	

Medidas complementarias de consumo




Espectadores recurrentes

	

Señal de valor sostenido, cuando exista suficiente historial




Comentarios específicos

	

Hipótesis cualitativas sobre comprensión, sorpresa o decepción

YouTube confirma que sus informes de retención permiten identificar abandonos, repeticiones y comparaciones con videos de duración similar. También advierte que un pico puede significar interés o dificultad de comprensión. 
YouTube Help

Señales que trataría como ruido o evidencia muy débil

Que un video obtenga 300 vistas y otro 600, sin conocer impresiones ni procedencia.

Que el CTR pase de 4 % a 5 % con pocas impresiones.

Que tres comentarios elogien una escena.

Que un LLM prediga viralidad.

Que un Short consiga 4.000 vistas.

Que un video deje de recibir distribución después de unas horas.

Sobre los Shorts: perder 60–70 % antes de tres segundos es una señal operativa preocupante, pero no demuestra por sí sola que el tema sea malo. Puede indicar problemas de apertura, formato o correspondencia con la audiencia.

Tampoco se puede concluir que YouTube esté limitando deliberadamente la distribución por entregar un único lote de vistas.

Y 4.000 vistas en Shorts sin conversiones significativas al largo sugieren que la estrategia de Shorts como adquisición para videos largos no está demostrando valor todavía. No asumiría que más Shorts resolverán ese problema.

Cómo aprender sin engañarse

Propongo cuatro restricciones metodológicas.

Primera: antes de publicar, registrar una hipótesis concreta. Por ejemplo: «El inicio tarda demasiado en presentar el fenómeno; eliminar esa explicación debería mejorar la retención inicial».

Segunda: no cambiar cinco variables narrativas a la vez si después se pretende atribuir el resultado a una sola.

Tercera: conservar los resultados negativos. Si una regla funcionó una vez y fracasó cuatro, el motor debe poder cuestionarla.

Cuarta: distinguir exploración de confirmación. Una observación sugiere una hipótesis; no la valida.

Un ejemplo numérico: con 100 impresiones y 5 clics, el CTR observado es 5 %, pero un intervalo binomial aproximado del 95 % es de 2,2 % a 11,2 %. Esa incertidumbre impide interpretar diferencias pequeñas como victorias claras.

La función A/B oficial de YouTube permite probar hasta tres títulos, miniaturas o combinaciones en videos elegibles y utiliza tiempo de reproducción, no solamente CTR, para elegir ganadores. También puede declarar una prueba inconclusa por falta de evidencia. 
YouTube Help

Advertencia técnica adicional: la API de YouTube Analytics documenta métricas de retención como audienceWatchRatio, pero la granularidad y disponibilidad deben comprobarse antes de diseñar todo el sistema alrededor de ellas. No presupongan que recibirán una causa de abandono ni una segmentación suficiente por escena. 
Google for Developers

5. La objeción más fuerte contra héroe, guía y espectador protagonista

Están imponiendo una estructura dramática a contenidos que no necesariamente necesitan personajes.

Y eso puede destruir precisamente lo que intentan conseguir.

La divulgación de fenómenos científicos puede funcionar mediante un objeto, un misterio, una transformación física o una cadena causal.

Considere la pregunta:

«Cuando baja de peso, ¿por dónde sale la grasa?»

No hace falta inventar un héroe, introducir un experto ni convertir al espectador en protagonista.

Se puede mostrar un cuerpo, una reducción de tejido adiposo, el recorrido de los átomos y el destino del carbono.

El protagonista narrativo puede ser la propia materia.

Forzar una persona que vive la historia añade costes:

Tiempo dedicado a presentar un personaje.

Mayor complejidad de animación y continuidad visual.

Riesgo de situaciones ficticias artificiales.

Explicaciones adicionales para justificar al guía.

Menos tiempo para la demostración científica.

Además, dirigirse al espectador no exige convertirlo en personaje.

La segunda persona es un recurso lingüístico; el protagonismo es una función narrativa. No son equivalentes.

Mi regla alternativa: seguir aquello que cambia y que el espectador necesita comprender. Puede ser una persona, un objeto, una molécula, una creencia o una situación.

El protagonista debe surgir del fenómeno, no de una plantilla.

6. Diseño mínimo que sí podría cambiar resultados

MOTOR EDITORIAL EXPERIMENTAL — v1

Copiar

1. Generar 20 preguntas y formular para cada una una promesa de descubrimiento.
2. Investigar demanda y competencia como contexto, nunca como veto automático.
3. Identificar la revelación verificable y su demostración visual decisiva.
4. Descartar premisas sin revelación clara o sin representación audiovisual viable.
5. Producir un prototipo de 30–60 segundos de la escena más potente.
6. El dueño evalúa comprensión, interés y claridad; rechaza antes de producir el largo.
7. Escribir el video alrededor de transformaciones observables, sin personajes obligatorios.
8. Ejecutar verificaciones automáticas de hechos, claridad y sincronía audiovisual.
9. Publicar y registrar impresiones, fuente, CTR, retención y tiempo visto.
10. Modificar una hipótesis editorial por ciclo; no convertir correlaciones aisladas en reglas.

Esta versión conserva al dueño como único humano en el ciclo y mantiene automatizado el resto.

Conclusión

El problema más importante de la fábrica no es la calidad de sus modelos, la cantidad de jueces ni la sofisticación de sus prompts.

Es que la decisión editorial más costosa ocurre demasiado tarde.

Actualmente pueden gastar recursos en escribir, ilustrar, animar, narrar y montar un video cuya premisa nunca mereció producirse.

La intervención de mayor valor no sería añadir otro juez. Sería trasladar el rechazo al momento anterior a la producción completa.

Y hay una distinción final que conviene mantener:

Un motor de verificación determina si una pieza cumple especificaciones.

Un motor editorial genera y descarta propuestas creativas.

Un sistema de experimentación acumula evidencia sobre el comportamiento de la audiencia.

Pueden construir los tres. Lo que no pueden justificar todavía es que su combinación prediga la curiosidad humana.

Mi recomendación es dejar de intentar automatizar la certeza de que algo enganchará y automatizar, en cambio, la producción barata de hipótesis que puedan fracasar pronto.

Esa es una arquitectura más modesta, pero también más útil para un canal nuevo.

ChatGPT can make mistakes. Check important info.
Latest response




Thinking effort
Instant