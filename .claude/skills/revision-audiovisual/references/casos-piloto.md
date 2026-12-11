# Casos reales del piloto ("Los arqueólogos del año 5000")

Sirven para entender **qué tipo de error** se busca, no para copiar la solución. Cada caso dice qué se vio, por qué falló y cómo se resolvió en ese momento. Otra escena puede pedir otra solución.

## Señalados por el usuario (2026-10-14, sobre el minuto v2)

| Caso | Tipo de error | Qué se hizo en v3 |
|---|---|---|
| "Cientos de figuritas": primero aparecen personajes enormes (del tamaño de una persona) y después las copias pequeñas | orden del descubrimiento + escala | primero el hallazgo de muchas figuritas pequeñas en la tierra; luego la cámara se acerca a una de ellas (escala respetada) para presentar cada personaje |
| Rótulos y "?" que parecen interfaz superpuesta | integración estética | etiquetas de papel en estacas de excavación clavadas junto al hallazgo; el "?" se eliminó (la postura de la arqueóloga basta); "¿DIOSES?" pasa a ser una inscripción en la piedra del templo |
| La arqueóloga entra deslizándose dos veces, como si fuera otra persona | continuidad | la segunda vez es un acercamiento de cámara al mismo lugar donde ya estaba |
| "Mirar objetos sin instrucciones" con un cartel genérico flotante | voz ↔ imagen poco explícita | un solo encuadre: sus manos con el objeto + un manual en blanco abierto en el suelo, con sombra y perspectiva; una ráfaga mueve la hoja |
| Ficha de museo flotando junto a las figuritas | física | la ficha cuelga de un hilo atado al pedestal donde está la figura y se balancea hasta detenerse; el campo "Significado" se escribe a mano al final |
| En el cine y otros momentos la música compite con la voz en agudos | sonido | el kit mostró que eran sobre todo los SFX (brillo y whoosh) cayendo **sobre la palabra** en 2-5 kHz; se movieron a las respiraciones, se filtraron por debajo de ~2 kHz, se bajó la cama y la cama crece en los respiros |

## Encontrados por la revisión (no señalados)

| Caso | Tipo de error | Qué se hizo |
|---|---|---|
| La arqueóloga queda medio cortada por el borde cuando la cámara se acerca al pozo | composición | origen del acercamiento corregido para que quede entera o salga del cuadro con intención |
| Sostiene un objeto antes del hallazgo | causalidad | la recortada trae el objeto en la mano; se aceptó porque a esa escala casi no se ve, y se usa a favor en "mirar objetos" (anotado para cuando se regenere el personaje) |
| Subtítulo "(al menos, no la mayoría)" repite la voz | texto redundante | eliminado: el silencio y Batman solo bastan |
| Frase final escrita debajo como subtítulo | texto redundante y no integrado | la frase completa el campo vacío de la ficha |
| El recuerdo del cine cubría medio cuadro como una doble exposición | composición, voz ↔ imagen | solo el público, como siluetas en el cielo: "la gente" |
| Tres movimientos de cámara en 5 s (a las manos, al manual, acercamiento extra) | ritmo | un encuadre que reúne todo, quieto |
| Paneos de una figura a otra mientras se nombran | ritmo, movimiento sin significado | quitados; las estacas bastan |
| El MP4 subía el pico a +0,3 dBFS (AAC) | sonido técnico | TP −2 en la mezcla |

## Segunda ronda (sobre v3): errores de criterio, no de detalle

| Caso | Tipo de error general | Qué se hizo en v4 |
|---|---|---|
| "Hombres con capa", "mujeres que vuelan" se mostraban con estacas que decían "capa" y "vuelan" | **nombrar en vez de mostrar** | cada figura aparece cuando se nombra, haciendo lo que dice la voz (la que vuela, vuela) |
| "Cientos de figuritas" eran copias del mismo trío | **copias en lugar de variedad** | plano de detalle con figuritas distintas (imagen nueva) |
| "Dioses → rezar → templos" con la cámara recorriendo la misma imagen | **cámara en lugar de acontecimiento**; escalada aplanada | tres imágenes, una por hecho, con las mismas figuras como referencia |
| Libro "INSTRUCCIONES" para "objetos sin instrucciones" | **metáfora literal** | manos examinando un objeto enigmático, sin texto |
| Batman con el brazo de otra figura | **recurso que no representa solo a su personaje** | figura individual nueva |
| Figuritas "sobre" la escena | **integración**: no están en el mundo | figuras pedidas sucias y semienterradas + máscara y polvareda por código |
| La arqueóloga sostenía un objeto antes del hallazgo | **causalidad** | versión nueva con las manos vacías (referencia de la anterior) |
| Brillo y pop: medían bien pero sonaban "agudos" y rompían la atmósfera | **carácter del sonido** (la métrica no basta) | eliminados; texturas del mundo (tierra, aire) y oleadas musicales graves |
| Se ahorraban imágenes a costa de la historia | **decisión de recursos** | regla de la skill §5: calidad narrativa primero; Gemini cuesta 0 |
| Una "gente del pasado" generada con un tocado de plumas | **estereotipo en lo generado** | regenerada como comunidad neolítica neutra; revisar siempre lo generado por estereotipos |

## Tercera ronda (sobre v4)

| Caso | Tipo de error general | Qué se hizo en v5 |
|---|---|---|
| La arqueóloga miraba su mano como si tuviera algo y no tenía nada | **gesto o mirada sin objeto** | dos poses nuevas (Gemini con referencias): llega mirando hacia la excavación; después del hallazgo sostiene y examina la figura del hombre con capa |
| La voz sonaba lenta ("pasada"); acelerarla en bloque a 1,2× ayudaba un poco | **dirección de voz, no velocidad** | guion de locución por bloques con intención (skill `direccion-locucion`), tempo solo en lo informativo, aparte más bajo, pausas estructurales de diseño |
