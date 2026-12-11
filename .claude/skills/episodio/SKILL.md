---
name: episodio
description: Investiga y desarrolla episodios de divulgación para este repositorio, desde una pregunta hasta fuentes verificadas, escaleta, guion narrativo y propuesta de piezas verticales. Úsala al preparar un episodio, crear o revisar su guion o transformar un tema en una historia. Se integra con direccion-locucion y revision-audiovisual; no sustituye el render ni autoriza publicar.
---

# Episodio

Convierte una pregunta comprensible en una historia original que ayude a entender algo verdadero. El tema lo decide quien usa el motor (un currículo, una lista propia, lo que sea); esta skill no lo elige, solo lo convierte en guion. YouTube es el producto principal y cada video dura lo que la historia pida, no un minutaje fijo. Las piezas verticales duran lo que pida cada historia: del orden de 30 s en promedio y 60 como máximo es un punto de partida razonable, ajústalo a tu caso.

## Contexto y entrada

Trabaja desde la raíz del repositorio. Lee el expediente existente en `fabrica/episodios/<id-slug>/`. Para títulos, miniaturas y CTA usa la skill local `empaque-youtube`. No uses como vigentes umbrales o recomendaciones de una investigación histórica ajena a tu propio proyecto.

Si el usuario pide solo un brief, investigación, escaleta o revisión, entrega esa parte y actualiza el estado sin producir audio o video. Si pide un guion completo, continúa por las etapas necesarias sin exigir confirmaciones entre cada archivo. Una instrucción para preparar un guion no autoriza publicar, contratar servicios o modificar perfiles.

En ausencia de otro tema, continúa el episodio ya iniciado; no generes otro banco de ideas por defecto. Si falta una preferencia que no bloquea, registra el supuesto y avanza. No inventes datos de Analytics, reacciones humanas ni fuentes para rellenar el expediente.

## Investigación que cambia la historia

0. **Premisa antes que expediente.** Corre `fabrica/herramientas/curiosidad_datos.py` (contexto, nunca veto) y `guionista premisas`. Felipe elige viendo primero título y miniatura, sin la explicación. Antes del video completo se prueban la apertura y la escena decisiva.
   **La pregunta de fondo** (`references/narrativa.md`, «Lo primero»): ¿qué le pasa al espectador o qué ve todos los días, y nunca se ha explicado? Si la pregunta solo nos interesa a nosotros, o la escena que debía sorprender le parece normal a Felipe, se cambia antes de investigar más.
1. Escribe pregunta, promesa y transformación de comprensión en lenguaje cotidiano. Propón título y miniatura provisionales para comprobar la promesa; se cerrarán contra el contenido final.
   **Empaque desde el guion** (aprendido en el ep. 001): elige el **protagonista** (objeto, personaje o escena) pensando a la vez en la historia y en la portada.
   - En la historia: que sostenga la analogía y los chistes.
   - En la portada: que tenga cara o emoción, se reconozca sin haber visto el video y siga legible a 168 px.
   - Si ninguno cumple ambas cosas, decídelo de forma explícita y avisa del desfase.
   - En el ep. 001, la figura con casco sostenía la historia pero no tenía cara. El patito ganó en la portada, pero no aparece en el video: hubo que compensarlo con una prueba A/B.
   - El protagonista de la portada debe verse en los primeros segundos del video. Es la continuidad entre el clic y lo que se encuentra.
2. Consulta la selección y fichas locales relevantes antes de buscar desde cero. Si no hay tema, pídelo al usuario; la fuente de ideas (un currículo, un banco propio, tendencias) es decisión de cada proyecto y no vive en esta skill. Al abrir el expediente, registra de dónde salió la idea.
3. Investiga también **a quién le pasó**: la vida, los obstáculos y el final de las personas del caso, con fuentes y sin inventar. Esa historia es parte del tema, no un adorno.
   Abre fuentes que sostengan las afirmaciones decisivas. Registra URL, autor/institución, fecha de consulta, sección/página y límite. Una cita en otro informe o un resultado de búsqueda es una pista: marca acceso parcial si no leíste el original.
4. Distingue hecho, interpretación, hipótesis, relato mítico y ficción didáctica. La ficción puede organizar la narración, pero no probar hechos. Las analogías deben declarar dónde dejan de funcionar.
5. Mantén IDs de afirmaciones y enlázalos a las escenas. **Para cada cifra narrada, comprueba qué cuenta exactamente la categoría de la fuente** (¿incluye fragmentos?, ¿qué es «exterior»?, ¿cuál es la base?). En el ep. 001, «humanas completas» resultó ser «antropomorfas, fragmentos incluidos». Para una afirmación central discutida busca contraste independiente; si no se sostiene, cambia la premisa, elimina la afirmación o conserva un bloqueo explícito. No exige el mismo número de fuentes un dato elemental que una controversia.
6. Relaciona el episodio con OA concretos: texto, código, fuente y alcance directo/parcial/lateral. No inventes códigos. Un episodio sobre un objeto antiguo no cumple por eso un objetivo sobre lectura de mitos.

## Historia y guion

Lee [criterios narrativos](references/narrativa.md) al construir o revisar la escaleta. Son herramientas apoyadas en la investigación existente, no una receta obligatoria de tiempos ni una predicción de éxito.

Entrega un recorrido causal: algo abre una pregunta; cada pista o explicación modifica lo que entendemos; el desenlace responde a la promesa. Se sigue a quien o lo que cambia a la vista (por defecto el «tú» del espectador o una persona real), con comienzo, desarrollo y final. Héroe y guía sirven para diagnosticar qué falta, no como plantilla. Se relata seguido, y la voz nunca dice aclaraciones de producción.

Antes del texto final comprueba que cada bloque produce un avance. Define qué debe verse para entenderlo y cómo conecta con el siguiente. El humor necesita preparación, relación con la idea y un remate; «poner un chiste» no es una instrucción suficiente.

El guion distingue narración de indicaciones visuales y IDs de fuentes. El texto enviado a TTS excluye notas y citas. Usa IDs únicos de escena y anclas únicas; no heredes las anclas de `prueba-motores/escena/tiempos.py` sin adaptarlas.

Estima duración con palabras habladas, ritmo y tiempo sin voz. Después cronometra una lectura o usa el audio real. Antes de pasar a `listo_para_produccion`, una **escucha provisional** con la voz base (skill `direccion-locucion`, sin imágenes) permite juzgar ritmo, humor y desenlace como espectador; estima y registra su gasto en `fabrica/costos/`. No declares que «1.200 palabras = ocho minutos» ni rellenes para llegar a diez. Corrige el contenido si la duración queda corta; si la pregunta se resuelve mejor en menos tiempo, explica la decisión.

**Los puntajes del motor no aprueban un guion.** El ep. 003 puntuó alto y no se entendió. Antes de gastar voz, Felipe lee el texto.

**Motor guionista.** Para escribir o reescribir el guion de un expediente ya investigado, usa la skill `guionista`: `.venv-guionista/bin/python -I -m guionista relato "$EP"` escribe la historia completa de una vez en `historia/vN/`, y `adoptar` la pasa al expediente cuando Felipe la apruebe. `planear` y `escribir` (biblia, escaleta, escena por escena) quedan para cuando Felipe pida un video largo con esa estructura. Los criterios de esta sección siguen siendo la referencia: el motor lee `references/narrativa.md` en cada corrida. `revisar` sirve también para guiones escritos a mano.

**Una hipótesis por video.** El brief registra antes de publicar una sola hipótesis concreta, qué dato la pondría a prueba y dónde cree Felipe que se perderá gente; después se compara con los datos. Así se ve si su gusto predice al público: con el tiempo, no con un video. No se cambian cinco cosas a la vez. Después de publicar, `fabrica/herramientas/embudo.py` lee distribución, elección y consumo con su margen de error.

## Entregables y estados

Usa [expediente](references/expediente.md) como contrato mínimo, adaptando sus secciones al trabajo solicitado. No crees documentos vacíos para simular avance.

Estados de trabajo: `investigacion` → `listo_para_borrador` → `guion_en_revision` → `listo_para_produccion` → `en_produccion` → `listo_para_publicar` → `publicado` → `aprendido`. La última transición registra observación y decisión; no quiere decir que haya dejado de medirse.

- `listo_para_borrador`: premisa viable, fuentes suficientes para el arco y límites visibles; puede haber cotejos secundarios pendientes.
- `listo_para_produccion`: afirmaciones narradas respaldadas, promesa resuelta, escaleta comprensible, duración estimada y bloqueos editoriales cerrados.
- `listo_para_publicar`: requiere además QA audiovisual, evidencia de recursos/derechos, subtítulos, empaque, clasificación de audiencia y comprobaciones del canal. La skill editorial sola no puede darlo por cumplido.

## Cortos primero

Con la idea clara, proponer **3 cortos con etapas distintas de la historia**: separadas, sin repetir teoría ni respuesta, cada uno interesante por sí solo. Se producen antes del largo, que no es obligatorio y viene después con el motor de YouTube (idea de Felipe, 06-11-2026; detalle en `.claude/skills/empaque-youtube/references/verticales.md`, «Cortos primero»).

## Entrega a producción

Reutiliza las skills locales `direccion-locucion`, `produccion-audiovisual` y `revision-audiovisual` cuando el alcance incluya esas etapas. Voz base: clon «Felipe Contando» (`pPL1kwAsGwZXFd98sEPN`, desde el 05-11-2026); motor: HyperFrames. Lee `fabrica/README.md` antes de ejecutar comandos: el productor actual es específico del minuto de prueba.

Entrega por escena intención, **quién está en pantalla y qué le está pasando**, acción visible, relación con la voz, recursos necesarios y fuente cuando sea relevante. Separa «reutilizar» de «generar» con razones narrativas. No impongas cierto número de eventos por minuto ni una plantilla visual única.

Para verticales coordina el guion promocional con `empaque-youtube` y su referencia `references/verticales.md`.
- Ya en la escaleta, marca 3 o 4 **microhistorias con un gancho que se entienda solo**: una frase que no necesite contexto, un desarrollo de dos o tres pasos y una pregunta abierta.
- Se escriben como guion propio, con voz nueva. Un chiste del largo que necesita 20 s de preparación no es un vertical; ese fue el caso de «Una religión con edad mínima» en el ep. 001. Propón ideas distintas cuando el episodio las tenga: pregunta, explicación breve, respuesta y puente al largo. Recomponer en 9:16; no asumir que un recorte entrega una pieza comprensible. El guion vertical debe funcionar aunque no se visite YouTube. La historia y los límites factuales vienen de este expediente; gancho, CTA y ruta de conversión se revisan desde marketing.

Tras el episodio, registra tiempos/costos, correcciones y qué se repitió. Solo propone extraer componentes cuando haya usos concretos. El resultado de audiencia se incorpora a futuras decisiones sin convertir correlaciones en causas.

## Revisión de salida

Antes de entregar, comprueba: pregunta respondida; ninguna ficción presentada como dato; fuentes vinculadas a afirmaciones; incertidumbre conservada; texto oral legible; cada bloque avanza; imágenes explican; OA no sobreprometido; título fiel; pendientes y estado honestos. Resume qué quedó listo y cuál es la siguiente acción ejecutable.
