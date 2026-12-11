# 05 · Plan experimental priorizado

> **Estado al 06-11-2026:** los experimentos se ejecutaron (E1-E9) y sus resultados están en `investigacion-fabrica-videos/medidas/pruebas/README.md`. Lo que se adoptó ya está en las skills `direccion-locucion` (clon «Felipe Contando», dos tomas por el acento), `produccion-audiovisual` (estilo de color, mapa visual por frase, «se ve lo que se dice») y en la skill de cortos (`empaque-youtube/references/verticales.md`). Este plan queda como antecedente.

Fecha: 2026-11-05. Nada de esto se ejecutó: son propuestas sin gasto, con guiones breves y criterios de prueba. Los textos de prueba usan **solo hechos que ya están en `fuentes.md` y en los guiones aprobados** del 002; no agregan datos.

## Los tres primeros experimentos

| # | Experimento | Por qué primero | Costo |
|---|---|---|---|
| **E1** | **Apertura del 002 en tres versiones** (§2 y §3): animatic de 30-45 s con las imágenes que ya existen, voz nueva solo para esos segundos y mezcla con ambiente | Ataca la causa más grande (relato sin agente) y es el tramo con la única señal de audiencia (caída cerca de 0:05 en V1) | ~3 × 45 s de voz (≈2.000 créditos de ElevenLabs en total, a confirmar con `--estimar`); sin imágenes nuevas |
| **E2** | **Voz por bloques con dirección comprobada** (§4): un mismo párrafo del 002, en 3 variantes, medido con el η² de intención y con la escucha de Felipe | La dirección hoy no actúa (η² 0,04), y medirlo es gratis | ~3 × 1 min de voz |
| **E3** | **Paleta y luz** (§5): reprocesar *sin generar* 6 imágenes existentes (corrección de neutros y luminosidad) y comparar fotogramas lado a lado con Felipe | Causa ya verificada; solo trabajo local | 0 créditos |

Lo que **no** conviene automatizar todavía:
- La decisión «esto engancha» (calibración fallida del 02-11; Chakrabarty 2024).
- La elección de la paleta y del personaje: es identidad, y la aprueba Felipe una vez.
- La música emocional de los momentos clave: elegirla de oído, con el mapa delante.
- Cualquier regla nueva del motor sacada de un solo video.

## 1. Plan priorizado

| Prioridad | Mejora | Impacto esperado | Esfuerzo | Costo | Incertidumbre | Riesgo | Validación |
|---|---|---|---|---|---|---|---|
| 1 | Mapa de experiencia + estructura por tipo (`04`, §1-2) | Alto | Medio | Bajo | Media | Volverse otra plantilla | E1 y lectura de Felipe |
| 2 | Voz por bloques, sin pausas de costura, con dirección medida | Alto | Bajo | Bajo | Media | Perder naturalidad | E2 |
| 3 | Ambiente de lo que se ve + efectos por acción + música sin paso bajo permanente | Medio-alto | Medio | Bajo (bibliotecas libres) | Baja | Saturar la mezcla | E4 |
| 4 | Paleta decidida, luminosidad meta y corrección automática de neutros | Medio | Bajo | 0 | Baja | Perder la atmósfera | E3 |
| 5 | Compuerta: animatic de apertura y escena decisiva antes de producir todo | Alto (evita producir un árbol) | Bajo | Ahorra | Baja | Retrasa el calendario | Contar videos detenidos a tiempo |
| 6 | Evaluadores de defectos (`04`, §7) con calibración | Medio | Medio | 0 | Media | Falsa seguridad | Distinguir árbol, grasa y 002 |
| 7 | Prueba con espectadores (§7) | Alto para aprender | Bajo | 0 | — | Muestra chica | Ver §7 |
| 8 | API de YouTube Analytics conectada a `embudo.py` | Medio | Medio | 0 | Baja | Leer ruido como señal | §8 |

## 2. Tres enfoques narrativos alternativos para el 002

**A · Experimento que falla (agente: los niños de 1990).**
> Estados Unidos, el año noventa. Un curso está seguro de que los gorros son calientes. Meten termómetros adentro y esperan quince minutos. La columna roja no se mueve. Los dejan toda la noche: veinte grados, lo mismo que la sala. Sellan un gorro en una bolsa. Esconden los chalecos en el clóset. Nada. Tú habrías hecho lo mismo… y tu polerón de esta mañana estaba helado cuando te lo pusiste.

Promesa: ¿qué les faltó a esos niños? Revelación (≈minuto 3): una cabeza adentro. El resto: las latas y el viento como pruebas que *tú* haces.

**B · Tú, ahora (agente: el espectador).**
> Esta mañana tu polerón estaba colgado en la silla. Te lo pusiste y estaba helado: «uy». Unos minutos después ya estabas calentito: «obvio que calienta». Si llegó helado, ¿quién puso ese calor?

Revelación temprana (≈0:40): tú. El video cuenta cómo lo descubrió un curso que buscó el calor durante tres días. Cierre: el helado envuelto, contado como una apuesta que ahora sí ganas.

**C · Misterio de cocina, sin retener (agente: la lata).**
> Dos latas heladas sobre la mesa; a una le pusimos polerón. Al rato, la desnuda chorrea gotitas y la del polerón sigue helada. El polerón no la calentó: la mantuvo fría. ¿Cómo puede abrigar y enfriar la misma ropa?

El resultado se muestra en 15 s (Leavitt & Christenfeld 2011: saberlo no quita el disfrute). El interés pasa al *por qué*: el aire quieto entre las fibras como un freno que funciona hacia los dos lados.

## 3. Variantes de los primeros 30 segundos (para E1)

| Variante | 0-10 s | 10-20 s | 20-30 s | Qué pone a prueba |
|---|---|---|---|---|
| A | Niños meten termómetros en los gorros (sala de 1990, imagen existente) | La columna no se mueve; «toda la noche» | «Veinte grados. Todos.» | Un acontecimiento con personas |
| B | Primer plano del polerón en la silla, vaho | «Uy, está helado» → «obvio que calienta» | «¿Quién puso ese calor?» | El espectador como agente |
| C | Las latas; la desnuda empieza a gotear | Se muestra el resultado | «¿Cómo puede abrigar y enfriar…?» | Respuesta temprana y paradoja |

Las tres usan **imágenes que ya existen** en `produccion/recursos/` y entre 2 y 3 cambios de plano en 30 s. Criterio de éxito: §7 (pregunta «¿seguirías viendo?») y, si se publican como Shorts, la retención a 3, 5 y 15 s con su intervalo (§8).

## 4. Propuesta para dirigir mejor la voz (E2)

Párrafo de prueba: S05 del 002 («Afuera, en el patio… contesta otra pregunta»).

| Variante | Cómo se genera | Hipótesis |
|---|---|---|
| V0 | Como hoy: segmentos, sin etiquetas | Línea base |
| V1 | El párrafo entero en una petición, con `previous_text` y `next_text`; sin pausas añadidas | Menos caídas; más continuidad |
| V2 | Como V1, pero con el texto reescrito para dirigir: la pregunta sola en su línea, el dato en una frase corta, el remate («contesta otra pregunta») al final de la oración | La intención aparece porque está en el texto |

Medición: η² de intención, variación entre frases (st), pausas ≥ 0,7 s/min (script `_scripts/prosodia.py`). Luego escucha de Felipe a ciegas (V0/V1/V2 en orden aleatorio). Éxito: η² ≥ 0,10, variación ≥ 2,5 st y que Felipe prefiera V1 o V2. Si Felipe prefiere V0, gana V0: la medición orienta, no decide.

## 5. Dirección visual y corrección de color (E3)

- **Concepto:** «luz de la escena». Luz de día cálida para el presente del espectador (cocina, patio). Una luz fría, pero *clara*, para la sala de 1990 con nieve. Penumbra solo donde el mapa dice misterio. Paleta base propuesta para que Felipe la apruebe o cambie: crema #f6ead2 (ya es de la marca), ámbar #e8a543 (ya es de la marca), un azul de cielo en vez del petróleo, y rojo de sello solo para acentos.
- **Prueba sin gasto:** tomar 6 imágenes del 002 (cocina, `tu_pieza`, sala 1990, patio, felpa, calle) y producir dos versiones de cada una: (1) neutros llevados a a* = b* = 0; (2) además L* medio subido a ~50. Montarlas lado a lado con la original en una hoja. Medir L* y neutros antes y después.
- **Para lo nuevo:** quitar «deep teal» y «cinematic atmospheric lighting» del sufijo fijo. Cualquier cambio de estilo se aprueba en la hoja de identidad (`04`, §4).

## 6. Esquema de sonido para un fragmento (E4: 002, S03-S04, ≈1:50-4:10)

| Momento (voz) | Ambiente | Efectos | Música | Silencio |
|---|---|---|---|---|
| «Estados Unidos, el año noventa…» | Sala: radiador, nieve contra la ventana (−16 dB bajo la voz) | — | Tema de «experimento» nuevo, sin paso bajo, a ~−14 dB bajo la voz | — |
| «termómetros adentro» | igual | Clic del termómetro, roce de lana | igual | — |
| «Pasan quince minutos. La columna roja no se mueve.» | baja | Tictac de reloj de pared (solo aquí) | se retira | **1 s** tras «no se mueve» |
| «Veinte grados. Todos.» | — | Un golpe seco y suave | — | 0,5 s |
| «Uno mete su gorro en una bolsa plástica y la sella» | Sala | Plástico, cierre | Vuelve más tensa | — |
| «Tercer día… celebran» | Sala con niños | Risas y aplausos cortos | Sube 2-3 dB | — |
| «La puerta se cierra.» | Recreo afuera, que se corta | Puerta | Corte | 1 s |

Criterio: que cada acción visible tenga su sonido (E-sonido) y que Felipe lo oiga como «coherente con lo que se ve» (su queja del 03-11). Fuentes: grabaciones con licencia CC0 o CC BY, nunca BY-SA (regla ya registrada).

## 7. Prueba con espectadores reales

Una advertencia, por única vez. El 02-11-2026 Felipe pidió no poner paneles de personas *en el ciclo de producción*. Esta prueba no entra al ciclo: es una calibración puntual para saber si los evaluadores automáticos y las hipótesis de este informe se parecen a lo que siente un espectador. Si no se quiere hacer, se reemplaza por la lectura de Analytics (§8), que es más lenta.

- **Quiénes:** 6-10 personas que no hayan visto los videos y que no trabajen en el proyecto; idealmente 11-16 años más algunos adultos (el público del currículo).
- **Qué ven:** las tres aperturas de E1, en orden distinto para cada persona, y luego un video completo (001 o 002).
- **Cómo:** en el teléfono, sin pausa ni explicación previa. Marcar el minuto en que se aburrirían (dedo arriba / abajo, o anotarlo después).
- **Preguntas abiertas** (después, sin guiar):
  1. ¿De qué se trataba? Cuéntamelo como a un amigo.
  2. ¿Hubo un momento en que te dieron ganas de saber qué venía? ¿Cuál?
  3. ¿Hubo un momento en que te aburriste o te perdiste? ¿Qué estaba pasando?
  4. ¿Qué imagen o sonido recuerdas?
  5. ¿Hubo algo que no se entendió o que no calzaba con lo que se veía?
  6. ¿Lo seguirías viendo si te apareciera en YouTube? ¿Por qué?
  7. ¿La voz te hablaba a ti o te leía algo?
- **Análisis:** contar respuestas iguales (si 4 de 6 se pierden en S05 del 001, es una señal), no promediar puntajes. Comparar con las predicciones de `01`, §4.B: cuántos riesgos predichos aparecen y cuántos no.

## 8. Contrastar con YouTube Analytics

- **Tamaño de muestra.** Con menos de ~100 visualizaciones de una pieza, cualquier porcentaje tiene un margen enorme. El script `_scripts/wilson.py` calcula el intervalo de Wilson: con 20 de 316 que llegan a 30 s, el intervalo va de 4 % a 10 %. Publicar siempre el porcentaje con su intervalo.
- **Fuente de tráfico.** Leer la retención por separado según de dónde llega la gente: búsqueda, sugeridos, Shorts, externos. Quien llega desde un Short espera otro ritmo que quien busca «por qué el polerón no calienta».
- **Antes de publicar**, anotar dónde se cree que se irá la gente (la regla ya existe en `fabrica/README.md`). Después, comparar con la curva de «Retención de la audiencia» y con «momentos clave». Una predicción que falla tres veces seguidas indica que el modelo editorial está mal, no la audiencia.
- **Satisfacción, no solo retención:** me gusta / no me gusta, comentarios y, cuando aparezcan, las encuestas de YouTube (`02`, §8: «valued watchtime»).
- **Un cambio por video** y un registro de qué cambió. Si cambian el tema, la apertura y la voz a la vez, no se aprende nada.

## 9. Datos y herramientas que deja esta auditoría

- `investigacion-fabrica-videos/medidas/`: mediciones de 24 videos (color, dinamismo, sonoridad, prosodia, transcripciones) y hojas de contacto. Sirve de línea base para medir cada experimento con el mismo método.
- `investigacion-fabrica-videos/medidas/_scripts/`: `medir_video.py`, `prosodia.py`, `sonoridad.py`, `transcribir.py`, `hojas.sh`, `wilson.py` y verificadores de citas (`cr.py`, `oa.py`). Solo leen; no tocan el pipeline.
