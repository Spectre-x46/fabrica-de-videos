---
name: revision-audiovisual
description: Dirección y revisión audiovisual de los videos de la fábrica (fabrica/). Entiende la intención de cada frase de la narración y su encadenamiento con las demás, y juzga si las imágenes cuentan esa historia (no si la nombran o la recorren con la cámara), además de escala, física, continuidad, integración estética, visibilidad y legibilidad de cada texto durante toda su vida en pantalla (herramienta automática), quietudes con o sin sentido, ritmo, fidelidad de lo que la imagen afirma, decisión de recursos (reutilizar, separar, código o generar con Gemini) y el carácter y equilibrio del sonido. Propone correcciones proporcionadas y las aplica. Úsala SIEMPRE antes del render definitivo de cualquier minuto o episodio, y cuando el usuario pida «revisa el video», «¿qué le falta?», «mejora la dirección», «el audio compite», «no se entiende», «hay textos cortados», «falta impacto».
---

# Revisión audiovisual

**Meta: que las imágenes cuenten la historia tan bien como la narración**, con sencillez, automatización y nuestra identidad visual (atmósfera, niebla, luz, grano). No se busca más animación ni más efectos. Muchas veces la mejor corrección es reordenar, quitar o ajustar el audio. Otras veces es **crear el recurso que falta**. La revisión final del usuario es el criterio de calidad: esta skill llega antes que él para que reciba menos errores.

## 1. Principios

- **Criterios, no reglas.** Los casos del piloto (`references/casos-piloto.md`) enseñan **tipos** de error, no soluciones para copiar.
- **Primero la intención, después la imagen** (§3). Sin entender qué afirma cada frase y cómo se encadena con las demás, cualquier revisión mira detalles y se pierde lo importante.
- **La calidad narrativa manda sobre el ahorro de recursos.** Generar imágenes con el motor Gemini web cuesta 0 pesos y unos 20 s. Reutilizar está bien cuando cuenta igual de bien, no cuando empobrece la historia (§5).
- **Las métricas son necesarias, no suficientes.** "No tapa la voz" no significa "suena bien". Un sonido puede medir perfecto y romper la atmósfera.
- **Tú miras; el script solo prepara la vista.** Una línea de evidencia por hallazgo.

## 2. Preparar la vista

```bash
python3 -I .claude/skills/revision-audiovisual/scripts/kit_revision.py fabrica/prueba-motores --salida fabrica/prueba-motores/revision/<version>
```

Produce:
- `intencion.md`: tabla con cada frase y su contexto (anterior y siguiente), para completar §3.
- `guion-grafico-N.jpg`: un fotograma por idea, con la frase debajo. Los PNG grandes están en `fotogramas/`.
- `sonido.md`: margen voz-acompañamiento en 2-5 kHz por tramo y palabra, y el **carácter de cada SFX** (centroide, tonal o ruido).

Para transiciones y movimientos, extrae 3-6 fotogramas seguidos del render o de `hyperframes snapshot --at`.

**Episodios por escenas** (render por escena, skill `produccion-audiovisual`): `scripts/kit_escena.py <produccion/> <Sxx> --video … --mezcla …` hace lo mismo por escena. Y **antes de renderizar**, para cada escena armada:

```bash
node .claude/skills/revision-audiovisual/scripts/revisar_textos.cjs <produccion>/render/Sxx --capturas <dir>
```

Recorre la escena cada 0,2 s y revisa **todo elemento con texto**, sin conocer sus clases: fuera de cuadro, recortado por un contenedor o por su propio revelado, partido en más líneas de las previstas, fuera de su soporte (ficha, placa, tarjeta), tapado por otra capa, tinta cortada (prueba de píxeles con y sin recortes) y poco legible (con y sin el texto). No cuenta lo que está oculto del todo, lo que se desplaza en un paneo ni los fundidos entre planos. Entrega intervalos y una captura marcada por problema. **Cero problemas es la meta antes del render**; lo que quede se justifica.

Y para la **intención de cada movimiento de cámara**:

```bash
node .claude/skills/revision-audiovisual/scripts/revisar_camara.cjs <produccion>/render/Sxx --palabras <voz>.palabras.json
```

Lista cada movimiento con la frase que suena y marca tres patrones: **recorrido** (≥ 3 movimientos sobre la misma imagen en 12 s, sin que aparezca nada nuevo), **ida y vuelta** (sentidos opuestos seguidos sin nada nuevo que mostrar) y **salto** (cambio instantáneo de encuadre sobre un plano que ya se veía). Cuando la cámara acompaña una acumulación (fichas que se clavan), no marca. Cada marca se decide con la voz: ¿el movimiento cuenta algo o es la cámara la que «cuenta» paseando por un dibujo?

### Evidencia técnica del productor

La revisión sigue siendo humana. Antes de usar un informe como gate técnico:

1. Armar la escena con el armador actual y conservar `recursos-manifiesto.json`.
   Ejecutar textos y cámara sobre esa carpeta. Sus JSON incluyen `source_hash`
   y cobertura real; los informes antiguos sin procedencia deben regenerarse.
2. Ejecutar `quietud.py VIDEO PALABRAS --salida quietud.json` con
   `.venv-analisis/bin/python -I`. El JSON incluye hash del render, umbral,
   intervalos y tiempos de muestreo. La consola sola no constituye evidencia.
3. Usar `productor.visual.importar(EP, ESCENA, RENDER_RELATIVO,
   INVENTARIO_ESCENA_RELATIVO, REFERENCIAS)`. REFERENCIAS contiene tres objetos
   `{kind, path, sha256}`: `texto`, `camara`, `quietud`, con rutas relativas al
   episodio y hashes de los JSON recién generados. El importador comprueba sus
   formatos, procedencia y cobertura, y crea un kit nuevo bajo
   `produccion/revision/<hash-render>-<id>/`; extrae del render las capturas de
   cada hallazgo y escribe `informe.json`. Nunca trasladar fotogramas de un kit
   anterior sin verificar sus hashes y el render del que proceden.
4. Ejecutar `.venv-productor/bin/python -I -m productor qa-visual "$EP"
   --informe RUTA_INFORME --modo produccion --json`. Un proceso que salió 0
   no sustituye a sus resultados. La falta de herramientas locales, evidencia,
   cobertura o vigencia bloquea; preview muestra los bloqueos sin certificar
   producción.

Los problemas de texto/GSAP bloquean y deben corregirse. Las marcas de cámara y
quietud requieren decisión explícita: `exceptions` admite `finding_id`,
`render_hash`, `author`, `reason`, `start`, `end` exactos del hallazgo. Un motivo
ligado a otro render o intervalo es obsoleto. Una excepción motivada registra la
intención y mantiene `review_state=pendiente`; nunca equivale a aprobación
creativa. Ninguna medida técnica demuestra emoción, fidelidad de voz o calidad
narrativa.

## 3. La intención de cada frase (el corazón de la revisión)

Completa `intencion.md` antes de mirar los fotogramas. Por cada frase:
1. **Qué afirma o qué ocurre**, en pocas palabras ("se excava", "aparecen muchas figuritas", "eran dioses", "les rezábamos", "les construíamos templos").
2. **Cómo se encadena:** ¿amplía la anterior, la contradice, es un remate, una enumeración o una escalada? Las enumeraciones y escaladas son una promesa: cada paso es un hecho nuevo.
3. **Qué tiene que VER el espectador** para entenderla sin audio.

Después compara con el fotograma y responde: **¿la imagen cuenta eso?**

Señales de que no lo cuenta (casos generales, no reglas):
- **Nombrar en vez de mostrar:** una etiqueta, cartel o palabra en pantalla reemplaza a la cosa ("capa" en vez de un hombre con capa). El texto puede acompañar a una imagen que muestra; no puede sustituirla.
- **Enumeración sin correspondencia:** la voz nombra N cosas o acciones distintas y la imagen muestra menos, o la misma cosa N veces.
- **Cámara en lugar de acontecimiento:** mover la cámara sobre la misma imagen no cuenta un hecho nuevo, salvo que ese hecho esté realmente dibujado en esa zona de la imagen. Una escalada narrativa ("dioses → rezar → construir templos") pide imágenes que escalen.
- **Copias en lugar de variedad:** "cientos de figuritas" con la misma figura repetida dice "una figura muchas veces", no "muchas figuritas".
- **Metáfora demasiado literal o equivocada:** un libro titulado "INSTRUCCIONES" no transmite "objetos que llegan sin explicación". Pregunta qué experiencia vive el personaje y muéstrala (lo examina sin entender, lo gira, imagina usos posibles).

## 4. Las demás lentes

0. **¿A quién o a qué le está pasando?** (lo primero; decisión de Felipe, 02-11-2026). En cada tramo: ¿hay alguien o algo en pantalla viviendo lo que dice la voz, con un cambio a la vista? Si solo hay un fondo con rótulos, es un hallazgo grave aunque todo lo demás esté bien. Ayuda: `fabrica/herramientas/gemini_revisar_video.py` describe cada tramo; no le pidas puntajes de enganche.
1. **Orden y causalidad.** Lo que se encuentra aparece después de buscarlo. Nadie sostiene el objeto antes de hallarlo. Una revelación necesita su preparación.
2. **Escala y física.** Tamaños relativos creíbles; para mostrar algo pequeño en grande, se acerca la cámara o se usa un plano de detalle. Los objetos **están en la escena, no sobre ella**: apoyo, sombra de contacto, luz y color de la escena y, si viene al caso, tierra o polvo encima, semienterrados. Lo que cuelga está atado a algo.
3. **Continuidad.** Personajes y objetos conservan su diseño, lado del cuadro y utilería entre apariciones. Un recurso que representa a un personaje lo representa **solo a él**: nada de restos de otra figura en el recorte. Volver a un lugar es un acercamiento al mismo mundo, no una nueva entrada.
4. **Integración estética.** Rótulos y signos pertenecen al mundo: material, luz, grano. Los globos de interfaz y los signos flotantes delatan una capa pegada encima. Un texto que repite a la voz casi siempre sobra.
5. **Composición.** Un centro de atención por idea; nada importante cortado por el borde.
5b. **Visibilidad y legibilidad de cada elemento, durante toda su vida en pantalla.** No basta con que el texto esté bien escrito ni con que la escena funcione en un fotograma: cada palabra, rótulo, sello, ficha o crédito tiene que **verse entero, leerse y estar integrado** desde que aparece hasta que se va, también durante su animación y los movimientos de cámara. Fallas típicas del ep. 001, que el usuario vio y una revisión por fotogramas sueltos no detectó:
   - la letra manuscrita cortada por su propio efecto de escritura (la tinta de la cursiva sale de su caja);
   - un sello que se parte en dos líneas y se sale de su ficha; sobre fondo oscuro, la tinta multiplicada desaparece;
   - la cámara que se detiene con una línea de la placa a medias en el borde: o se ve entera, o no se ve;
   - un texto que queda medio fuera de cuadro cuando la cámara va a otro objeto: se retira antes;
   - un personaje o un recorte que entra encima de un texto; un crédito sobre una imagen cargada sin fondo que lo separe.
   La herramienta `revisar_textos.cjs` (§2) lo comprueba en toda la escena; esta lente decide qué hacer: mover, achicar, retirar a tiempo o cambiar el encuadre.
5d. **Cada movimiento con intención; cambiar de composición antes que recorrer.** CuriosaMente (p. ej. la Cristiada) cambia de composición para cada información nueva: otra ilustración, un esquema, un personaje, un objeto de cerca. Recorrer con la cámara una misma ilustración para contar hechos distintos (acercarse a uno, pasar al otro, volver) se ve, en el mejor caso, como relleno y, en el peor, como un fallo: así lo vio el usuario en la viñeta del motel del ep. 001 (acercar, ir a un lado, al otro y saltar de encuadre). La corrección de fondo no es mover mejor la cámara, sino que la imagen cuente lo que dice la voz: allí, «el ilustrador imaginó» pasó a ser el dibujo trazándose en tinta, con la cámara quieta. En la pieza del coleccionista, cuatro paseos por un dibujo pasaron a ser tres composiciones: la pieza entera, la caja de cerca que se ilumina y la coleccionista con el paño. Movimientos válidos: acompañar una acción («bajando una escalera»), ir al detalle que la voz nombra y volver, o seguir una acumulación.
5c. **Quietud con sentido.** Medir los tramos de imagen casi inmóvil (≥ 3,5 s) y, además, los tramos con voz en que **solo se mueve la cámara** (`fabrica/herramientas/huecos_visuales.cjs`: `quietud.py` no los ve porque el zoom no es quietud; grasa v3, 06-11-2026) y, por cada uno, preguntar qué dice la voz: si es un remate, una pregunta o algo que pesa, la quietud aporta. Si la voz enumera, describe un proceso o lee un texto largo, falta un acontecimiento visual que lo cuente, no movimiento de adorno. En el ep. 001: «una regla casi obsesiva» pedía decenas de etiquetas, no tres; la placa corregida pedía clavar junto a cada línea la prueba que la respalda.
6. **Ritmo.** Un cambio con sentido por idea (CuriosaMente expositivo: 18-36/min) y quietud entre cambios (47-73 % del tiempo). Hay que borrar los movimientos sin significado y los latigazos de cámara.
7. **Sonido: atmósfera y claridad.**
   - **La voz se entiende:** acompañamiento lejos de 2-5 kHz; cama 14-27 dB bajo la voz (CuriosaMente).
   - **Cada sonido pertenece al mundo:** tierra, aire, piedra, la propia música. Los "endulzantes" sintéticos tonales (campanitas, brillos, pops, chirridos) rompen la atmósfera **aunque no tapen la voz**. CuriosaMente pone pocos SFX, diegéticos y en ráfagas sobre acciones, y deja la emoción a la cama musical.
   - Menos es más: un SFX que no ayuda a sentir una acción concreta se quita.
   - **La voz conduce:** ¿lo informativo fluye, y las preguntas, remates y apartes respiran? ¿Las pausas marcan las secciones? Si no, se dirige la locución con la skill `direccion-locucion`; acelerar en bloque no sirve.
   - **Cada mundo suena distinto:** cuando la historia cambia de época o de lugar (año 5000 ↔ Neolítico ↔ años 60 ↔ 1993 ↔ hoy), la atmósfera sonora cambia con ella; la imagen sola no basta. Revisar con una tabla por escena del acompañamiento (nivel, centroide, pulso) que cada mundo tenga su carácter y que, al **volver** a un mundo, vuelva su tema (en el ep. 001 el regreso al año 5000 sonaba con la música del debate de hoy: se corrigió). Ver `produccion-audiovisual` §4.
   - **Dirección emocional con la música (CuriosaMente):** en los remates y los datos sorprendentes, la cama **se retira justo antes** de la frase clave y vuelve después; en las revelaciones, un soplo o golpe grave suave, uno solo; en las conclusiones cálidas, la cama crece un poco. Antes de agregar un efecto, preguntar si un silencio lo hace mejor. Marcar cada momento en `sonido.json` con su intención (ep. 001: «muñeco de plástico», «apenas siete», «una religión con edad mínima», la Mujer sentada, «no lo sabemos»).
8. **Fidelidad de lo que la imagen afirma.** Una imagen también hace afirmaciones, aunque la frase sea correcta. Revisar que no sugiera más de lo que sostienen las fuentes (`fuentes.md` del episodio):
   - **cantidades y proporciones:** más fichas, barras más altas o columnas más llenas implican números. No mostrar cuántos «dudan» frente a cuántos «defienden» si no hay cifras;
   - **escala y época:** casas, objetos y personas del tamaño y período correctos;
   - **certeza:** sellos y etiquetas definitivos sobre algo discutido; reconstrucciones sin rótulo;
   - **detalles arqueológicos** contrastados con referencias: en Çatalhöyük, puertas en los muros o calles contradicen el acceso por el techo;
   - **personas reales y documentos:** sin retratos inventados; fotos con su crédito y sin alterarlas si la licencia lo pide.
   - Ejemplo del ep. 001: «muchos dudan, aún tiene defensores» dibujado como dos columnas con más y menos fichas inventaba una proporción.
   - Más casos del ep. 001, todos en imágenes generadas que «se veían bien»: juguetes del tamaño de la arqueóloga en el vertedero (escala); cabezas de ciervo con pelaje como trofeos en un «santuario» neolítico (debían ser cuernos de toro empotrados en el enlucido); casas con puertas, ventanas y calles detrás de unos niños jugando (el fondo también afirma). **Mirar el fondo y los bordes**, no solo el sujeto. En los datos: si una categoría no tiene reparto conocido (p. ej. dónde aparecieron los animales), quitarle la identidad visual antes de repartir las fichas.
   - Cuando la fuente da un rango discutido (población de Çatalhöyük: 600-800 frente a 3.500-8.000), ni la voz ni la imagen eligen uno: se quita o se dice que está en disputa.
9. **Gestos y miradas con objeto.** Si un personaje mira o sostiene algo, ese algo tiene que estar ahí. Si mira, que se entienda hacia dónde. Y que el objeto llegue cuando la historia lo permite (después del hallazgo, no antes).

## 5. Decidir el recurso (calidad primero)

Ante cada imagen que falta o no cuenta bien, elige con este orden de preguntas:
1. ¿Un recurso existente lo cuenta **igual de bien**, reencuadrado o recortado **limpio**? Si sí, reutiliza.
2. ¿Es geometría, tipografía, luz, partículas o un objeto simple (hilo, estaca, pedestal)? Hazlo **con código**.
3. ¿Es un personaje u objeto que se mostrará **solo** (con su propia acción) o una escena con su propio acontecimiento? **Genéralo con Gemini**:
   - **Recursos individuales** sobre fondo plano uniforme (gris claro #D9D9D9: el recorte isnet funciona bien), recortados con `fabrica/herramientas/recortar.py`.
   - **Escenas completas** en 16:9 cuando el hecho necesita su propio lugar.
   - **Consistencia:** adjunta como referencia los recursos ya aprobados (personaje, figuras) y pide "el mismo personaje / la misma figura".
   - **Integración en el prompt** cuando la escena lo pide ("cubierto de polvo y tierra", "misma luz cálida de amanecer"). Termina de integrar con código: sombra, máscara de semienterrado, color.
   - **Diseños originales,** sin personajes ni logos con marca registrada. Revisa también **estereotipos** (culturas, épocas, oficios) en lo generado: la verdad por delante también es no caricaturizar.
4. Antes de cerrar, revisa que los recursos nuevos tengan continuidad entre sí (mismo diseño de figura en el hallazgo, en el altar y en el cine) y que no se repita el mismo recurso en escenas que cuentan cosas distintas.

Comando del motor de imágenes: `GEMINI_MODO=auto node fabrica/herramientas/gemini_imagenes.cjs $(caja-navegador puerto) <trabajos.json>`. **Respaldo** cuando Gemini rechaza («third-party content», p. ej. estampar nuestra figura en objetos) o falla: `node fabrica/herramientas/chatgpt_imagenes.cjs $(caja-navegador puerto) <trabajos.json>` (ChatGPT web del usuario; aclarar en el prompt que el diseño es nuestro). Los dos comparten la ventana de la caja: uno a la vez, y si aparece `VENTANA_SIN_PINTAR`, la ventana quedó tapada o minimizada. El formato del archivo `trabajos.json` está en la cabecera del script. Genera primero los recursos que servirán de referencia (personajes, figuras) y después las escenas que los usan.

## 6. Formato de la revisión

`revision/<version>/revision.md`:
1. La tabla de intención (§3), una fila por frase con veredicto: **cuenta / no cuenta / débil**.
2. Los hallazgos, ordenados por lo que más nota el espectador:

```
### H1 · <momento: tiempo y ancla> · <lente>
Qué pasa: <lo que se ve u oye, con evidencia>
Por qué perjudica: <efecto en el espectador o en la historia>
Corrección: <la mínima que lo resuelve: quitar, reordenar, código, reutilizar o generar> · Recurso: <existente / código / Gemini (prompt breve)>
```

3. Al final: qué se deja como está y por qué, y qué queda para el juicio del usuario.

## 7. Aplicar y verificar

1. Genera los recursos decididos y revisa cada uno a tamaño útil: diseño, recorte limpio, marcas registradas.
2. Corrige en la fuente (`escena/`), nunca en archivos generados.
3. Regenera, vuelve a correr el kit, **vuelve a completar la tabla de intención** y compara.
4. Render definitivo; después `dinamismo.py`. Entrega al usuario con 3-5 líneas: qué cambió y qué quedó pendiente.

## 8. Qué NO hacer

- Agregar efectos, partículas o movimientos "para que haya más".
- Dar por revisado un texto porque se lee bien en un fotograma: hay que verlo en toda su vida en pantalla (`revisar_textos.cjs`).
- Resolver con una etiqueta lo que la imagen debería mostrar.
- Recorrer con la cámara la misma imagen para "contar" hechos distintos.
- Ahorrar una imagen a costa de que la historia se entienda peor.
- Copiar el estilo de CuriosaMente: se adopta su gramática, no su apariencia.
