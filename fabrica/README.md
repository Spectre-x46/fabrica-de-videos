# Fábrica audiovisual

El video se hace por código. Recursos en capas (imágenes de Gemini, recortes locales, texturas y sonido hechos por código) se animan con GSAP, se sincronizan con la voz mediante los tiempos de cada palabra y se renderizan con **HyperFrames** (motor principal) o **Remotion** (respaldo).

El minuto de prueba ("Los arqueólogos del año 5000") cerró el MVP el 14-10-2026. Comprobó la cadena completa, desde la voz clonada del usuario hasta el render. Su guion era de prueba: no es un guion para publicar.

Contexto y decisiones: `../investigacion-fabrica-videos/99-registro/checkpoint-2026-10-14.md`.

## Motor completo (02-11-2026)

De una pregunta a aprender de lo publicado. Por qué es así: [caso de la grasa](../investigacion-fabrica-videos/04-narrativa/caso-grasa-02-11-2026.md).

| # | Etapa | Herramienta | Quién decide | Qué deja |
|---|---|---|---|---|
| 1 | Contexto de la pregunta | `herramientas/curiosidad_datos.py` | Nadie: nunca veta | Cómo lo dice la gente y qué ya existe |
| 2 | Premisas **y portada** | `guionista premisas`; luego la receta de portada de `empaque-youtube` | **Felipe** elige la premisa y aprueba la portada | Pregunta, revelación, escena decisiva, protagonista con cara, 3 títulos, riesgo y la portada hecha. **Desde el ep. 005 el video empieza por la portada** (Felipe, 07-11-2026): la portada es lo que llama la atención y tiene el marketing; la historia se escribe para cumplir lo que ella promete, con su protagonista |
| 3 | Expediente | skill `episodio` | Fuentes abiertas | `brief.md` y `fuentes.md`, con cada hecho escrito completo |
| 4 | Historia | `guionista relato` | Chequeos y juez de hechos | `historia/vN/`: guion, lectura y locución |
| 5 | Lectura en frío | `herramientas/chatgpt_consultar.cjs` (dos modelos) | Señala defectos; no aprueba | Dónde se pierde alguien, cambios de frase |
| 6 | Lectura de Felipe | `guion-lectura.md` | **Felipe** | Texto aprobado; `guionista adoptar` |
| 7 | Prueba barata | Skills `direccion-locucion` y `produccion-audiovisual`: solo apertura y escena decisiva | **Felipe** oye y ve | Si no engancha, se detiene aquí |
| 8 | Voz | Skill `direccion-locucion`, `herramientas/escucha_tomas.py` | **Felipe** oye a ciegas por párrafo | Voz con el clon «Felipe Contando», un bloque por párrafo, dos tomas para elegir el acento |
| 9 | Video | Skill `produccion-audiovisual` (flujo por defecto: mapa visual por frase → recursos → escenas), HyperFrames | Revisión obligatoria antes de mostrar: `anclas.py` en orden, `huecos_visuales.cjs`, `hoja_anclas.py`, sonido medido; después **Felipe** desde el celular | Máster y MP4 liviano; `herramientas/gemini_revisar_video.py` solo describe |
| 10 | Empaque y publicación | Skill `empaque-youtube` | **Felipe** publica | Título, miniatura y clips |
| 11 | Aprender | `herramientas/embudo.py` | Lo publicado | Impresiones, clics y retención con márgenes de error |

**Cortos primero (idea de Felipe, 06-11-2026; orientación, no obligación):** se escriben con `guionista cortos "$EP"` (choque contra lo que el espectador cree, «pero» antes del 40 %, respuesta al final; chequeos C21-C28; ver `investigacion-fabrica-videos/04-narrativa/tension-en-cortos-2026-11-06.md`). con la idea del video clara, se hacen primero los 3 cortos y después el largo de YouTube. Cada corto toma una etapa distinta de la historia o del desarrollo: claramente separadas, sin repetir la misma teoría o respuesta en dos cortos, e interesante por sí sola (su propio banner y su propio cierre en bucle). Los 3 cortos funcionan como la prueba barata del paso 7: muestran qué parte engancha antes de gastar el largo. Después corre el motor del largo, que puede reutilizar sus escenas. Lo que lo motivó: en el 003, V1 y V2 terminaban con la misma respuesta (los átomos que salen por los pulmones), porque se cortaron del largo ya hecho.

**Reglas:** ningún puntaje decide; Felipe es el único paso humano, y publicar es siempre suyo; una regla no cambia por un solo video; una hipótesis por video, y antes de publicar se anota dónde se cree que se irá la gente.

**Automatizado hoy:** 1, 2, 4 y 5 de punta a punta, con gasto de suscripción. **Sin automatizar:** el paso 7 no tiene comando propio, y el paso 11 se llena a mano porque falta conectar la API de YouTube Analytics.

## Entrada operativa actual (21-10-2026)

[Manual del productor](productor/README.md) · [blueprint y tareas](../blueprints/fabrica-audiovisual/tasks.json).
El motor coordina herramientas existentes y conserva el expediente editorial.
001 y 002: produccion_cerrada; 003 (la grasa): produccion_cerrada el 06-11-2026, con el largo v4 y 3 cortos aprobados; falta el empaque (`episodios/003-por-donde-se-va-la-grasa/publicacion/README.md`).
La disponibilidad actual de medios y aprobaciones por hash se comprueba aparte.
El episodio 002 todavía requiere el piloto de voz/emoción y las revisiones de
producción; aprobar el software no aprueba el video.

Desde la raíz: `.venv-productor/bin/python -I -m productor diagnostico --json`.
El diagnóstico informa capacidades ausentes por etapa; no instala nada ni abre
`.env`. Playwright externo admite `PRODUCTOR_PLAYWRIGHT` y Chrome `HF_CHROME`.
El pin externo de HyperFrames sigue no verificado: conservar la instalación y
lock existentes, sin reinstalarlos ni actualizarlos como parte de los gates.

Las secciones siguientes documentan el MVP histórico y sus herramientas. El
script del minuto conserva ese alcance y puede generar voz con cargo: para
trabajo nuevo, primero plan, estimación y límites del productor.

## Producir el minuto (un comando)

```bash
bash fabrica/prueba-motores/producir_minuto.sh <etiqueta> [voice_id]
```

Hace la narración, la alineación, los tiempos, la escena, la mezcla, la revisión de sonido y el render. El resultado queda en `resultados/<etiqueta>/`, con versión completa, liviana y voz sola. Tarda unos 3 min.

- **Voz base (desde el 06-11-2026): «Felipe Contando»** (`pPL1kwAsGwZXFd98sEPN`), clon de Felipe hecho con 2:36 de él contando historias. Ganó a ciegas a «Felipe Nueva Prueba» (30 s) y al B, que se hizo leyendo y por eso sonaba a lectura. El acento argentino todavía aparece al azar en algunas tomas: se generan dos y Felipe elige (`investigacion-fabrica-videos/medidas/pruebas/README.md`, E4, E6-E8).
- **Voz anterior: B, "Chilean 30' Grave"** (`jtekZclmp9G5uNmtvqRE`), la de los episodios 001-003 y del minuto de prueba; los comandos del minuto de abajo la conservan para reproducir esos resultados.
- **Voz alternativa: A, "Chilean Men 30's"** (`WJueQxWChZYQJBe2M1YW`).
- La narración se guarda frase por frase en `audio/voz-cache/`. La prueba histórica v7-B reutilizó su caché. El flujo actual reutiliza solo peticiones efectivas verificadas (modelo, voz, parámetros y contexto); el texto igual por sí solo no garantiza un acierto. La caché legacy queda preservada y no se certifica automáticamente.
- Con escenas nuevas, antes del render definitivo hay que revisar con imágenes usando la skill `revision-audiovisual` (sin `--sin-imagen`).

## Estructura

```
fabrica/
├─ costos/             registro.csv · suscripciones.csv · costos.py (saldo, resumen) · README.md (cómo registrar y proyección)
├─ episodios/<id>/      expediente editorial (skill episodio) · locucion/ (guion de locución, escucha) · audio/ [fuera de Git]
├─ herramientas/        voz_dirigida.py (narración dirigida: ElevenLabs o Gemini; --estimar, --hasta, --registro) · voz_elevenlabs.py
│                       cronometrar_locucion.py (duración por escena, comprobación con Whisper, MP3 con capítulos)
│                       palabras_whisper.py · analizar_locucion.py (interpretación frase a frase: continuidad, susurros, acento)
│                       analizar_muestra_voz.py · comparar_voces.py · medir_locucion.py (calidad y parecido de voz)
│                       gemini_imagenes.cjs (motor de imágenes, modo auto) · recortar.py (isnet local)
│                       texturas_atmosfera.py · sonido_sintetico.py · medir_render.sh
│                       recortar_pausas.py (pausas ≤ 0,5 s cortando en el silencio real) · revisar_textos.cjs (textos y sincronía con la voz)
│                       agregar_cierre.py (pega el cierre del canal al final de un largo, sin gastar voz)
├─ canal/cierre/        cierre de La Vuelta Curiosa (seguir + like): voz grabada una vez, escena y guion de locución
├─ herramientas/entornos/   requirements-*.txt · instalar_whisper.sh · README.md (entornos de Python)
└─ prueba-motores/
   ├─ producir_minuto.sh    flujo completo con una voz
   ├─ guion.md              texto narrado con anclas [#…]
   ├─ guion-locucion-clon.md   guion de locución: una frase por línea, con intención (skill direccion-locucion)
   ├─ guion-locucion.md     ídem para Gemini TTS (voz genérica; cuota histórica)
   ├─ escena/               FUENTE ÚNICA de la escena para los dos motores
   │                        construir.js (dirección GSAP) · escena.css · generar.py (marcado y lista de recursos)
   │                        alinear.py (Whisper → palabras.json) · tiempos.py (respiros + 28 anclas → tiempos.json)
   │                        mezclar.py (cama, SFX colocados fuera de las palabras, −14 LUFS) · respiros-*.json
   ├─ assets/               gemini/ (originales; v4/ = recursos actuales) · recortes/ · codigo/ (niebla, grano)
   │                        trabajos*.json y gemini-*.json = prompts y referencias de cada generación
   ├─ audio/                voz-clon-A/B.wav · voz_final.wav · mezcla.wav · stems/ · sint/ · voz-cache/ · clon/   [fuera de Git]
   ├─ hyperframes/          proyecto HyperFrames 0.8.155 (index.html GENERADO por generar.py)
   ├─ remotion/             proyecto Remotion 4.0.535 (src/generado.js GENERADO; adaptador en src/*.jsx)
   ├─ revision/<versión>/   guion gráfico, sonido.md, revision.md (skill revision-audiovisual)
   └─ resultados/           README.md (índice de versiones) · comparacion-motores.md · bench/ · final/ · v2…v7-B
```

**Versiones anteriores de la escena:** están en el historial de Git, no como copias. v1 y v2: `baf19e2` (v1 como `escena/*.v1.*`); v3: `74de195`; v4: `a737dc9`; v5: `9481b16`; v6: `9e45229`. Por ejemplo, `git show a737dc9:fabrica/prueba-motores/escena/construir.js`.

## Entornos

Usar [el instalador offline del productor y el diagnóstico](productor/README.md)
antes de cualquier etapa. [Entornos de Python](herramientas/entornos/README.md)
documenta versiones locales y overrides. Una instalación explícita de Whisper
puede descargar paquetes/modelo; nunca se ejecuta dentro de un gate. No se ha
verificado el pin externo del motor de navegador, por lo que este manual no
indica reinstalarlo como reparación automática.

## Pasos por separado (cuando se cambia una sola parte)

```bash
cd fabrica/prueba-motores
../../.venv-analisis/bin/python -I ../herramientas/voz_dirigida.py guion-locucion-clon.md audio/voz-clon-B.wav --proveedor elevenlabs --voz jtekZclmp9G5uNmtvqRE --modelo eleven_v4 --estimar  # solo estimación; generar requiere límites
../../.venv-whisper/bin/python -I escena/alinear.py audio/voz-clon-B.wav   # → escena/palabras.json
python3 -I escena/tiempos.py audio/voz-clon-B.wav escena/respiros-clon.json   # → audio/voz_final.wav + escena/tiempos.json
python3 -I escena/generar.py                     # → hyperframes/index.html y remotion/src/generado.js
python3 -I escena/mezclar.py audio/voz_final.wav # → audio/mezcla.wav (−14 LUFS) + audio/stems/
(cd ../.. && python3 -I .claude/skills/revision-audiovisual/scripts/kit_revision.py fabrica/prueba-motores --salida fabrica/prueba-motores/revision/<versión>)
cd hyperframes && env -u GEMINI_API_KEY DRI_PRIME=1 npx hyperframes render . -o ../resultados/<versión>/sin-audio.mp4 --fps 30 --crf 18
```

- **Solo cambió la mezcla** (música o SFX): basta `mezclar.py` y volver a unir el audio con el video sin audio (`ffmpeg … -c:v copy`); no hace falta renderizar.
- **Respaldo con Remotion:** `cd remotion && npx remotion render src/index.jsx prueba out.mp4 --codec=h264 --crf=18 --gl=vulkan`, con su navegador propio (`npx remotion browser ensure`).

**Cuidados:**
- `env -u GEMINI_API_KEY`: el `snapshot` de HyperFrames manda fotogramas a Gemini si encuentra la clave.
- `DRI_PRIME=1` hace que Chrome use la RTX vía zink.
- La salida del clon **no se limpia ni se comprime**: se probó y sonó robótica (skill `direccion-locucion` §5).
