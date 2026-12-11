# Verificación en fotogramas de los videos aportados por el usuario (Etapa 2)

Fecha: 2026-10-13. Fuente: mp4 aportados por el usuario (`03-fichas-audiovisuales/archivos-locales.csv`), fotogramas a 0, 5, 15 s y cada 15 s (`herramientas/medir_archivo_local.sh`), hojas de contacto en `03-fichas-audiovisuales/local/<tag>_<id>/hoja.jpg`. Lo que sigue es **HECHO VERIFICADO en fotograma** (observado por Claude en las hojas). Los cortes son **MEDICIÓN** con ffmpeg (cambio de escena > 0,3; cuenta cortes duros, no fundidos, zooms ni barridos).

| Canal | Video | Cortes duros/min | Lo verificado en fotograma |
|---|---|---|---|
| TED-Ed | Ice cream (2024) | 14,0 | Logo 0:00, **epígrafe** 0:05 (Charles Baxter). 2D plano con textura de papel, paleta pastel, objetos aislados sobre fondo liso, mapas-globo. Sin texto salvo rótulos dibujados ("SHARBAT", "FIRST ICE CREAM", "SODA FOUNTAIN"). Sin material real |
| TED-Ed | Antígona (2025) | 16,4 | Logo 0:00, **epígrafe** 0:05 (Sófocles). 2D vectorial de personajes con primeros planos dramáticos, luz cenital teatral. Cierre con friso de cerámica griega. Sin material real |
| Kurzgesagt | Sistema inmune I | 0,9 | Vectorial plano, colores saturados, células como figuras geométricas; rótulos en inglés ("MACROPHAGE", "NEUTROPHIL"); **parodia de videojuego** ("A wild RUSTY NAIL appear", barras de vida). Cierre 6:30-7:45: **publicidad de su propia tienda** (mapa de la evolución) con el **pájaro-mascota del canal** |
| Kurzgesagt | ¿Colapso de la civilización? | 3,9 | Ilustración isométrica muy detallada (ciudades, Roma, mundos-dado), gráficos con fuente ("OWID"), metáfora de juego ("DISASTER HAS STRUCK"). Sin presentador ni personaje fijo en este video |
| OverSimplified | WW1 Parte 1 | 11,9 | Mapas sobre imagen satelital + **monigotes blancos** de trazo tosco con globos de diálogo ("this sucks!!") + **fotos de archivo con flechas** y retrato con nombre. Cierre: enlace a la Parte 2 |
| OverSimplified | Mini-Guerras 3 (1066) | 9,7 | Patrocinio **Skillshare** al inicio (0:00-0:05) y al final (12:00-12:15). Mismos monigotes blancos como extras; reyes con corona; mapas satelitales; batallas con puntos de color; **chistes por literalidad** (letras tachadas þ→th; "HAM" con un jamón) |
| Academia Play | Guerra Fría en 7 minutos | 0,0 | **Pizarra** (whiteboard): una mano dibuja con rotulador sobre un **lienzo continuo** que la cámara recorre; retratos con nombre, mapas, fechas en sellos. Cierre: "Entra en Patreon". El 0 de cortes es real: no hay cortes, hay recorridos |
| Academia Play | Romanos adinerados | 1,4 | **Presentador en cámara** (estantería de libros) alternando con pizarra dibujada (planta de una domus); rótulos en latín ("DOMUS", "COMPLUVIUM"). Cierre: membresía del canal (4,99 €/mes) |
| QuantumFracture | Tierra plana | 1,3 | **Presentador en cámara** (exterior, sofá con taza y peluche, calles de una ciudad) con insertos animados (globo, Eratóstenes, tierra plana 3D), pruebas numeradas 1-5 en círculo, reloj grande. Cierre: concurso y "bases en los comentarios" |
| QuantumFracture | Nivel del mar | 1,8 | Sin presentador hasta el final: **motion graphics** sobre imagen satelital y video real, rótulos grandes ("HIELO POSADO", "DERRITÓMETRO", "565 AÑOS"), **personaje blanco** que reaparece (8:00, 8:45) con globo de diálogo. Cierre: el presentador promociona otros canales y créditos |
| Destripando la Historia | Afrodita | 34,0 | Abre con la **manzana dorada** (objeto-narrador, coincide con la API) y título; personajes míticos como **parodia pop** (gafas de sol, coche con chófer-paloma, nado sincronizado), paleta rosa/turquesa, plano a plano. Cierre 2:45-3:00: **los creadores en cámara** con bandera de México anunciando un concierto (coincide con la API) |
| Destripando la Historia | Ulises | 27,1 | Animación de **estilo anime** de alta producción (expresiones exageradas, fondos pintados, líneas de velocidad). Rótulo de título con tipografía clásica. Cierre: **los creadores en cámara** (estudio) |

Recodificaciones de la Etapa 1 con archivo local (solo medición): CuriosaMente apellido 0,0, aztecas 0,6, primer ser humano 0,9, planetas 0,0, Cristiada 4,5 cortes/min; TED-Ed Perséfone 7,8, Hotel infinito 5,0, gemelos mayas 5,9.

## Lectura

1. **Dos familias de montaje.** "Escenario continuo" (CuriosaMente antiguo, Academia Play, Kurzgesagt, QuantumFracture: 0-4 cortes/min; la cámara recorre, hace zoom o transforma) frente a "plano a plano" (TED-Ed, OverSimplified: 5-16; Destripando: 27-34). MEDICIÓN.
2. **La API sobrestima los cortes** en el estilo continuo: estimó 5-14 cortes/min para CuriosaMente donde la medición da 0-4,5. La columna de cortes del modelo no debe usarse; se reemplaza por la medida.
3. **Mascotas recurrentes existen en el género**, aunque no en TED-Ed: pájaro de Kurzgesagt, personaje blanco de QuantumFracture, monigotes blancos de OverSimplified (estilo de extras, no un personaje). Esto refuerza reabrir H4.
4. **El presentador en cámara** (QuantumFracture, Academia Play) es una forma barata de sostener 8-12 min y crea marca personal; CuriosaMente lo usa solo con invitados.
5. **Todos los canales comerciales cierran vendiendo algo propio o ajeno**: tienda (Kurzgesagt), Skillshare (OverSimplified), Patreon o membresía (Academia Play), concurso y canales amigos (QuantumFracture), patrocinador (CuriosaMente). TED-Ed cierra con tarjeta de lecciones.
