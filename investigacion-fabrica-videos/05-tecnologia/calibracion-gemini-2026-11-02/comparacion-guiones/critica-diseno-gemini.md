El rechazo a usar LLMs para puntuar y la adopción de reglas deterministas (regex) en su diseño es un acierto técnico; el resto del sistema está sobreingenierizado y parte de premisas equivocadas para la plataforma.

1. Los 5 defectos más graves y por qué fallarán

Confundir intención de búsqueda con curiosidad (Paso 1): YouTube es una plataforma de descubrimiento (Browse), no un buscador de respuestas. La gente busca activamente "cómo arreglar un grifo" (intención), pero hace clic en "¿De dónde viene tu acento?" porque la miniatura le generó una necesidad que no sabía que tenía. Filtrar ideas por autocompletado y volumen de búsqueda lo condenará a hacer videos de SEO aburridos que nadie consumirá por placer.

Entregar la respuesta en el primer tercio (Paso 2 y 4): Si la gran respuesta llega en el minuto 2 de un video de 8 minutos, la retención se desplomará a cero. La "escalera de preguntas" solo funciona si el misterio central muta o se expande, pero resolver la promesa del título tan temprano destruye el incentivo para quedarse.

Bucle de retroalimentación estadísticamente ciego (Paso 7): Usar la API de retención por escena para ajustar el motor es inviable en un canal chico. Con cientos o pocos miles de vistas, las curvas de retención son puro ruido estadístico. Un algoritmo no puede aprender de una caída del 5% en una escena si esa muestra representa a 12 personas.

Sobrecarga narrativa estructural (Paso 2): Exigir que todo tema tenga un "impacto en la vida del espectador" es forzar la máquina. Saber por qué nos salen costras no cambia la vida de nadie, simplemente satisface una picazón intelectual. Forzar al LLM a inventar trascendencia generará guiones moralistas o ridículos.

Desconexión visual pasiva (Paso 6): Un LLM multimodal que solo "describe" lo que hay en pantalla no evalúa el dinamismo ni el ritmo visual. Su problema de fondo es la automatización visual: un excelente guion muere si la ilustración automatizada parece un PowerPoint de recursos genéricos. Describirlo no lo soluciona.

2. Qué de todo esto es teatro de seguridad

El "Contrato de curiosidad" (Paso 2): Generar un documento previo donde el LLM justifica la historia no garantiza que el guion final mantenga esa calidad. Es burocracia para el motor. El LLM alucinará justificaciones perfectas para ideas mediocres.

Los jueces LLM de citas literales (Paso 5): Extraer frases sin emitir juicio solo traslada el trabajo cognitivo de vuelta al dueño del canal. No automatiza decisiones, solo subraya texto.

Revisión multimodal descriptiva (Paso 6): Gastar tokens para que una IA diga "hay un dibujo de un árbol y calza con la voz" no detecta si la escena es mortalmente aburrida.

3. ¿Motor de curiosidad: viable o mala idea?
Es una mala idea si se concibe como una fórmula rígida de variables. La teoría de Loewenstein (brecha de información) es evidencia académica sólida, pero su aplicación algorítmica falla porque la IA carece de intuición sobre la cultura humana compartida para saber qué es verdaderamente sorprendente.

Lo más cercano que sí funciona: El diseño inverso basado en Packaging (Título + Miniatura).

Qué hacen los exitosos (Veritasium, Vsauce): Empiezan por la miniatura y el título antes de escribir una sola palabra. La estructura del video entero se subordina a cumplir la promesa de esa miniatura mediante una demostración física o una paradoja. (Derek Muller de Veritasium ha documentado esto extensamente; esto es práctica comprobada de la industria, no opinión).

4. Señales vs. Ruido en un canal chico

Ruido absoluto: Retención minuto a minuto en videos de menos de 10,000 vistas. Tráfico proveniente de clips/Shorts (es un hecho de la industria que el público de formato corto tiene una tasa de conversión minúscula hacia el formato largo; esos 4,000 espectadores de clips están distorsionando su análisis, ignórelos).

Señal útil: Click-Through Rate (CTR) de las primeras 24 horas y la caída de retención estricta en los primeros 30 segundos. Si el CTR es bajo, falló el empaque o la pregunta; si la caída inicial es mayor al 40%, el gancho del guion es basura o la voz robótica repelió al espectador. Aprenda iterando solo sobre estas dos métricas iniciales.

5. La objeción más fuerte contra el "Héroe, guía y protagonista"
Es condescendiente e infantiliza al espectador. Tratar a la audiencia como el protagonista de una epopeya con un "guía" para explicar la digestión o la gravedad suena a un programa matutino infantil. Un adulto en YouTube busca divulgación conversacional, directa y fascinante, no un juego de rol simulado por una voz clonada.

6. El diseño reescrito (Versión mínima viable)

Empaque primero: Generar pares de Título/Miniatura basados en paradojas o preguntas de la vida diaria (no en autocompletado de SEO). Si no hay un gancho visual obvio, se descarta.

Promesa inmediata: El guion debe responder "de qué trata esto y por qué es raro" en los primeros 15 segundos, sin saludos ni introducciones.

Misterio sostenido: Estructurar mediante causa y efecto continuo. La respuesta definitiva debe llegar en el último 20% del video, no al inicio.

Filtros duros (Regex): Bloquear nombres propios irrelevantes, órdenes, fechas innecesarias y palabras de transición robóticas ("En resumen", "Como dijimos").

Métricas implacables: Medir exclusivamente el CTR y la retención a los 30 segundos. Modificar los prompts de escritura solo en función de la mejora de ese primer medio minuto. Todo lo demás es distracción hasta que el canal crezca.