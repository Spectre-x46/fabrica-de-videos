# 04 · Propuesta creativa: modelo de producción

Fecha: 2026-11-05. Todo lo de este documento es **recomendación**. Nada se aplicó al pipeline. Cada propuesta indica el hallazgo de `01` o `02` que la justifica.

## Idea central

Hoy la fábrica decide en este orden: **hechos → guion → voz → imagen → sonido**. Cada etapa recibe un texto terminado y lo ilustra. Lo que falta es una decisión previa y explícita sobre la **experiencia del espectador**: qué siente en cada tramo, qué le pasa a quién y qué se oye y se ve para que lo sienta. La propuesta agrega una sola pieza de datos que viaja por todas las etapas, el **mapa de experiencia**, y una compuerta de rechazo barata *antes* de gastar en voz y render.

## 1. Mapa de experiencia (nuevo artefacto, por episodio)

Una tabla corta, de 6 a 10 filas, escrita antes del guion y aprobada por Felipe:

| Tramo | Le pasa a… | Quiere / teme | Qué cambia (pero / por eso) | El espectador siente | Se ve | Se oye |
|---|---|---|---|---|---|---|
| ej. 0:00-0:30 | Los niños de 1990 | Probar que el gorro calienta | El termómetro no sube | «Yo también lo creía» | Termómetro entrando al gorro | Nieve en la ventana, el clic del termómetro |

Reglas:
- Cada fila tiene un **agente con deseo** (persona real, el espectador o un objeto) y un **cambio causal**. Es el punto 3 de `02`: van Laer y Trabasso.
- La columna «siente» usa pocas palabras fijas (sospecha, sorpresa, alivio, incomodidad, risa, asombro, calma) y la heredan la voz, la música y el color.
- Un tramo sin cambio se reescribe o se borra. Es la regla «prohibido rellenar» del `CLAUDE.md`, aplicada a la estructura.

## 2. Guion: estructuras según el tipo de historia (no una plantilla)

| Tipo de historia | Estructura | Apertura | Referente |
|---|---|---|---|
| Investigación histórica (001) | **Misterio con detective**: alguien con nombre quiere saber, se equivoca, otro lo corrige con evidencia | La ironía que el espectador ya entiende (el juguete en la vitrina) | TED-Ed «Ice cream» |
| Idea errónea cotidiana (002) | **Experimento que falla**: alguien prueba lo que todos creemos y falla una y otra vez | El fallo, no la pregunta | Muller 2008; QuantumFracture |
| Concepto abstracto | **Situaciones que se complican**: un personaje enfrenta casos cada vez más difíciles | El primer caso concreto | TED-Ed «Infinite Hotel» |
| Proceso del cuerpo o la naturaleza | **Conflicto con agentes**: las partes quieren cosas | Lo que te está pasando ahora | Kurzgesagt «Immune» |
| Pregunta personal (apellido, grasa) | **Tú → alguien real → tú** (la forma aprobada en la grasa) | Algo que te pasa | Caso grasa |

Reglas transversales, con la evidencia que las respalda:
1. **Sin anuncios de estructura en la voz** («hagamos un trato», «tu apuesta queda anotada», «toca volver»). `oralidad.py` ya detecta varios; falta aplicarlo como error y no como aviso.
2. **Las cifras van en escena o no van.** Un número solo entra si cambia lo que alguien hace o cree. Ejemplo: «de dos mil figuritas, las diosas eran menos de cuarenta» dicho mientras se excava la basura. Nunca cuatro proporciones seguidas (S05 del 001).
3. **No retener como recurso por defecto.** Dar la respuesta temprano funciona (Leavitt & Christenfeld 2011), y el interés queda en el «cómo lo descubrieron» y el «por qué». Si se retiene, que sea con un desenlace que importe a alguien, no con un paño.
4. **Cerrar cambiando algo**: el tono, la creencia o la mirada del espectador (`03`, §3, punto 8). El ejercicio de aplicación va antes del clímax, nunca después.

## 3. Narración: dirección que llegue a la voz

Hallazgo base (`01`, §4.C): la dirección no se envía y las pausas de costura dominan el ritmo.

1. **Dirigir por bloque, no por frase.** Generar párrafos completos de 40-90 s con `previous_text`/`next_text`, y no 40-50 segmentos con pausa fija. Las pausas largas salen del texto (puntuación, frase corta) y se reservan para las 3-5 por video que marca el mapa de experiencia.
2. **Hacer que la intención actúe, y comprobarlo.** El texto mismo lleva la intención: frases más cortas para la sorpresa, una pregunta real, una oración final más lenta. Las etiquetas solo se usan si se demuestra que el modelo las respeta. Toda dirección se valida con el η² de `05`, E2: si la intención no mueve la acústica, no existe.
3. **Contraste entre unidades** (Rodero 2014): que una frase de dato y una de asombro suenen distintas. Meta medible: subir la variación entre frases de 1,7-2,4 st hacia 3+, **sin** subir la velocidad, que ya está en rango.
4. **Identidad:** mantener el clon B y la estabilidad por defecto. Cualquier cambio de `stability` o `style` se prueba primero en un párrafo, con escucha de Felipe.

## 4. Dirección visual: identidad aprobada y resistente a la deriva

1. **Decidir la paleta, no heredarla.** Hoy el estilo es un sufijo escrito en una prueba técnica (`01`, §4.D). Propuesta: una «hoja de identidad» con 3-4 colores base en hex, la luminosidad media meta (L* 45-60, el rango de los referentes) y 6 imágenes de referencia aprobadas por Felipe. El prompt describe la luz de *cada escena* según la columna «siente» del mapa, sin un «cinematic teal» universal.
2. **Medir y corregir cada imagen al generarla.** Usar la misma medida de este informe (L*, neutros a*/b*) sobre cada imagen nueva. Si los neutros se desvían más de ±3 o L* < 35 sin motivo, se corrige con una transferencia de color hacia la hoja de identidad (Reinhard 2001, con `colour` o `color-matcher`) o se regenera.
3. **Capas comunes más livianas.** La viñeta al 72 % y el fondo #0b0d10 hoy oscurecen todo (L* de 53 a 30). Propuesta: viñeta como recurso por escena, no por defecto.
4. **Variedad con sentido.** La misma base no más de ~20 s salvo que la quietud sea a propósito y esté en el mapa. Contar fondos distintos, no solo eventos (`01`, §3).
5. **Personas reales con imagen real** cuando exista (memoria del proyecto: «imágenes reales donde existan»).

## 5. Dirección sonora: desde la escena, no desde la biblioteca

1. **Cada fila del mapa tiene sonido propio:** el ambiente de lo que se ve (cocina, patio con viento, sala con radiador) y los efectos de lo que pasa en pantalla (gotas en la lata, clic del termómetro, puerta del recreo). La grasa ya lo hace (16 efectos por minuto) y Felipe lo pidió explícitamente.
2. **Música con función, no de relleno** (Moreno & Mayer 2000; Boltz 2001). Pocas entradas, cada una con un papel emocional: tensión del experimento, alivio de la revelación. Que salga del paso bajo permanente (2-3 kHz). Para no tapar la voz, en vez de cortar los agudos se usa un *ducking* suave o un EQ que deje espacio en la banda de la voz.
3. **Que los huecos tengan vida.** Ambiente audible en las pausas: pasar de 20-21 dB bajo la voz a algo como 10-16 dB, que es el rango de varios referentes. Pocos silencios reales, puestos donde el mapa marca asombro.
4. **Biblioteca propia por episodio:** no repetir las mismas pistas de Kevin MacLeod en dos episodios seguidos. Buscar efectos con CLAP en una biblioteca local con licencias claras (`03`).

## 6. Montaje

- **El ritmo lo dicta la causalidad, no un número.** Un corte por cambio de agente, lugar o causa (fronteras de evento, Zacks 2007), y movimiento dentro del plano mientras la voz explica.
- **Imagen y sonido nuevos donde el mapa dice «cambia».** Nada nuevo donde dice «calma».
- **Sin cortes por cuota:** no hay evidencia de una cadencia universal (`02`, §10).

## 7. Evaluación: controles que puedan rechazar, sin fingir que predicen el interés

Principio: **los evaluadores automáticos encuentran defectos describibles; la experiencia la miden personas y la audiencia.** Cada evaluador tiene criterio propio, ve información distinta y puede detener el proceso.

| Evaluador | Ve | Rechaza si… | Momento |
|---|---|---|---|
| **E-estructura** (código) | El mapa de experiencia | Un tramo no tiene agente o cambio; hay más de 2 cifras seguidas sin escena; hay anuncios de estructura | Antes del guion |
| **E-lector en frío** (otro modelo, a ciegas, **no** el que escribió) | Solo el texto | No puede contar con sus palabras qué le pasó a quién; marca dónde dejaría de leer. Se registra, no se puntúa | Guion |
| **E-voz** (código) | Audio y segmentos | Más de 1,5 pausas ≥ 0,7 s por minuto fuera del mapa; voz generada por trozos en vez de por párrafo; frases casi inaudibles (susurro). *El umbral de contraste entre frases se retiró: en la prueba E2 del 05-11 no predijo la preferencia de Felipe* | Tras la prueba de voz |
| **E-color** (código) | Cada imagen y fotogramas | L* medio < 35 sin motivo en el mapa; neutros a*/b* fuera de ±3 | Generación y render |
| **E-sonido** (código) | `sonido.json` y la mezcla | Un tramo con acción visible y sin efecto; huecos con voz − fondo > 18 dB; música filtrada a < 4 kHz durante todo el bloque | Mezcla |
| **E-quietud** (código) | Video | La misma base > 20 s sin marca en el mapa | Render |
| **Felipe** | Animatic de apertura + escena decisiva | No le dan ganas de seguir | **Antes** de gastar en todo |
| **Personas y audiencia** | Video publicado o borrador | Ver `05`: pruebas pequeñas; YouTube Analytics | Después |

Reglas del sistema de evaluación:
- **Ningún puntaje global**, para que no se infle. Cada evaluador entrega una lista de defectos con tiempos, o «sin defectos de este tipo».
- **Separar quien escribe de quien lee**, por la autopreferencia de los LLM (Zheng et al. 2023).
- **Calibrar antes de confiar:** un evaluador nuevo se prueba contra los casos conocidos (el árbol rechazado, la grasa aprobada, el 002). Si no los distingue, queda en modo descriptivo, como ya se hizo con Gemini.
- **Declarar lo que no se sabe:** cada informe termina con «esto solo lo puede decir un espectador».
