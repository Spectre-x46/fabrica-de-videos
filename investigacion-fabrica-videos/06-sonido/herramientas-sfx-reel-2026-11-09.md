# Tres herramientas de efectos de sonido para Claude (reel del 06-11-2026), analizadas el 09-11-2026

**Fuente:** reel de David Cossio (@davidcossios), https://www.instagram.com/reel/DfYUJ27x201/, de 55 s, transcrito con Whisper local.
Afirma que Claude edita mal el sonido salvo que se le agreguen tres herramientas gratuitas: **Openverse** (buscar sonidos), **earshot** («escucha» y,
si nada sirve, fabrica uno) y **Real SFX** (pone cada efecto en su momento). El prompt lo entrega por mensaje («comenta SFX»); no lo tenemos.

Transcripción completa:
> Claude es horrible editando videos a menos que le agregue estas tres herramientas. Los efectos visuales han mejorado muchísimo, pero los efectos
> de sonido siguen sonando como si fueran generados por IA. Esta combinación de tres herramientas soluciona eso completamente gratis. La primera
> herramienta es Openverse. Le proporciona a Claude 5 millones de sonidos gratuitos que puede buscar y descargar por sí solo. Pero Claude no puede
> escuchar, y ahí es donde entra earshot, nuestra segunda herramienta. earshot escucha cada sonido, selecciona el que realmente funciona, y si
> ninguno funciona genera uno nuevo desde cero. Ahora tienes el sonido, pero ¿cómo sabe Claude dónde colocarlo en el video? Real SFX. Analiza tu
> edición, encuentra cada momento que necesita un sonido, como un efecto de aparición cuando algo aparece en pantalla, y lo coloca exactamente
> en ese punto. Después simplemente dale a Claude este prompt para que integre todos los elementos y estarás listo.

## Nuestros problemas de sonido (registrados)
Están en `fabrica/episodios/003-por-donde-se-va-la-grasa/produccion/README.md` («Sonido v2» y «v3») y en la memoria «Sonido ad hoc»:
1. **Efectos hechos por código que suenan falsos:** «el de respirar para nada, suena muy fuerte».
2. **El fondo no es lo que se ve:** «hay ratas, ¿por qué no ponerlas de fondo?». Hay que buscar grabaciones reales a mano en Wikimedia Commons
   (dominio público, CC0 o CC BY; nunca BY-SA), y es lento.
3. **Claude no escucha:** decide niveles y elecciones midiendo, y aun así se le escapan cosas que Felipe oye.
4. **Poner cada efecto en su momento ya está resuelto:** cada evento visual está anclado a una palabra de la voz (`anclas.json`, `escenas_fuente.py`)
   y `mezclar_escena.py` coloca cada efecto en su ancla, con la música por bloques.

## Las tres herramientas

### 1. Openverse: API de WordPress para medios con licencia libre
- **Qué es:** un buscador de unos 5,2 M de audios de Freesound, Wikimedia y Jamendo. Sin registro ni clave.
  Ejemplo: `https://api.openverse.org/v1/audio/?q=wind+howling&license=cc0,pdm,by&page_size=20`. Cada resultado trae licencia, autor, duración
  y la URL del audio (Freesound entrega un preview mp3 de buena calidad).
- **Prueba del 09-11** con licencias CC0, dominio público y CC BY: 17 resultados para «rats squeaking» (12 CC0), 53 para «chalk writing blackboard»,
  240 para «wind howling», 127 para «crowd murmur» y 240 para «typing keyboard».
- **Encaje:** muy alto y sin costo. Resuelve el problema 2: es el mismo tipo de fuente que ya usamos (Wikimedia), pero con búsqueda automática,
  más catálogo (Freesound) y filtro de licencia. El filtro deja fuera BY-SA y NC, y respeta nuestra regla. Cada CC BY obliga a dar crédito en la descripción:
  va a `sonido/licencias.md`, como la música.
- **Riesgo:** bajo. Hay que guardar autor, licencia y URL de cada archivo, y no subir audio al repo (ya está en `.gitignore`).

### 2. earshot (github.com/Leonxlnx/earshot): «oídos para agentes»
- **Datos:** licencia MIT, unas 4.300 estrellas, creado el 15-10-2026, versión 0.4.0, último cambio el 06-11. Funciona en CPU (sin GPU), como comando,
  API de Python o servidor MCP. Usa dos modelos abiertos que se bajan una vez (unos 1,1 GB): CLAP (texto↔audio) y un etiquetador AudioSet.
- **Lo que nos sirve:**
  - `rank "descripción" archivos…`: ordena los candidatos bajados según cuánto se parecen a lo que se pide. Por ejemplo, de 20 grabaciones de ratas de Openverse,
    cuál suena más a «ratas chillando en un sótano».
  - `find archivo "descripción"`: busca el mejor tramo dentro de una grabación larga (hay ambientes de 8 minutos).
  - `describe` / `match`: qué suena en palabras («chillido corto…»), para no elegir a ciegas por el título.
  - `timeline --video`: la transcripción de escucha de la mezcla entera (eventos, nivel y sincronía con los cortes). Revisa la mezcla antes de que la escuche Felipe.
  - `realness`: si algo suena a grabación real o a sintetizado. Es exactamente la queja 1.
  - `measure`: LUFS y pico real sin modelos. Ya lo hacemos con ffmpeg.
- **Lo que no nos sirve (o poco):**
  - `forge` / `sfx` / `kit`: un banco de 252 efectos **hechos por código** para «films de lanzamiento» (whooshes, pops de interfaz, golpes).
    Es estética de demo tecnológica, y Felipe pidió grabaciones reales de lo que se ve.
  - `critique`: compara contra 7 films de lanzamiento profesionales, otro género.
- **Límites que el propio autor declara:** sus modelos pueden «quedar conformes» sin que el sonido mejore. Las pruebas a ciegas tienen un solo oyente.
  Es **evidencia para elegir, no un juez**: la escucha de Felipe sigue decidiendo (regla 10 del repo).
- **Costo:**
  - Disco: unos 2 GB (PyTorch CPU + modelos).
  - Tiempo: cada llamada por comando carga los modelos en 20-40 s, así que conviene un solo script de Python o el MCP.
  - Memoria: hay que limitar los hilos (`EARSHOT_THREADS=3`) y cerrar el proceso al terminar, por la regla de procesos huérfanos.
- **Encaje:** alto en lo de escuchar para elegir (problema 3). Va en su propio entorno (`.venv-earshot`, con versión fija), como `.venv-whisper`,
  sin tocar el guionista ni el productor.

### 3. Real SFX (Clipwing/skills, skill `real-sfx`)
- **Datos:** skill de Claude Code (Python + FFmpeg). El README dice que los scripts son MIT, pero **el repositorio no tiene archivo de licencia**.
  Unas 99 estrellas, último cambio hoy.
- **Qué hace:**
  - Saca los momentos de una lista de eventos, de una composición HyperFrames (`data-start`) o de la imagen.
  - Elige sonidos de **tu propia biblioteca indexada** (sin biblioteca solo trae 78 sonidos de interfaz, CC0 pero sintetizados).
  - Los pone en el cuadro exacto, protege la voz y quita los efectos sintetizados que venían horneados en el render.
  - Entrega el MP4, una pista WAV de efectos y una autocrítica: momentos planeados que quedaron mudos, sonidos sin plan, efectos fuera de cuadro y efectos que se tapan.
- **Encaje:** bajo. Su parte fuerte, colocar cada sonido, **ya la tenemos mejor resuelta**: anclamos a la palabra de la voz real, no a la imagen,
  y ya mezclamos con la música por bloques y medimos contra la voz. Integrarla duplicaría `mezclar_escena.py` y además exige armar una biblioteca indexada a su manera.
  Lo único útil es una idea de su autocrítica: **avisar cuando un momento planeado se queda sin sonido o cuando un efecto no tiene ancla**. Se puede agregar a nuestra revisión en pocas líneas.

## Recomendación
1. **Openverse: sí, ya.** Una herramienta pequeña `fabrica/herramientas/buscar_sonido.py "<qué se oye>"`:
   - consulta la API filtrando CC0, dominio público y CC BY;
   - baja los candidatos a `produccion/sonido/candidatos/` (fuera de Git);
   - anota autor, licencia y URL en `sonido/licencias.md`.
   Reemplaza la búsqueda a mano en Wikimedia y los efectos sintetizados de lo que se ve en pantalla (ratas, tiza, viento, gente, teclas).
2. **earshot: sí, como piloto.** Se instala en `.venv-earshot` con versión fija y solo se usan `rank`, `find`, `describe` y `realness` para elegir entre
   los candidatos de Openverse, más `timeline` para revisar la mezcla antes de mostrarla. Sus efectos sintetizados (`forge`, `sfx`, `kit`) no se usan.
   Se mide en el próximo episodio: cuántos efectos rechaza Felipe con earshot y cuántos sin él.
3. **Real SFX: no se integra.** Solo se lleva la idea del aviso de momentos mudos y efectos sin ancla a la revisión audiovisual.
4. **El orden en nuestro motor no cambia:** el plan de sonido sale de las anclas y la mezcla la hace `mezclar_escena.py`.
   Cambia de dónde vienen los sonidos (grabaciones reales con licencia) y cómo se eligen (escuchados por earshot antes de que los escuche Felipe).

Fuentes: [earshot](https://github.com/Leonxlnx/earshot) · [Clipwing/skills](https://github.com/Clipwing/skills) · [real-sfx](https://clipwing.pro/skills/real-sfx) ·
[Openverse API](https://api.openverse.org/v1/) · [artículo que compara las tres](https://vivian.hobbyland-group.com/en/article/free-sound-effects-claude-video-openverse-real-sfx-earshot).

## Integración y primera prueba (09-11-2026, con el visto bueno de Felipe)

- `fabrica/herramientas/buscar_sonido.py` (Openverse) bajó 8 candidatos para «rats squeaking», cada uno con autor, licencia y crédito.
  Openverse sin cuenta acepta hasta 20 resultados por página: con más devuelve el error 401.
- earshot quedó en `.venv-earshot` (instalador `fabrica/herramientas/entornos/instalar_earshot.sh`, versiones en `requirements-earshot.txt`).
  `fabrica/herramientas/escuchar_sonido.py rank "real rats squeaking in a dark cellar"` los ordenó en 66 s, sin dejar procesos colgados:
  - arriba, las tres grabaciones de ratas: z 3,2-3,6, «strong», reales con 0,95-0,99, y AudioSet «Mouse» o «Rodents, rats, mice»;
  - abajo, como «no match», el chillido de dibujo animado (AudioSet «Cat», realness «uncertain»), el de videojuego y uno con voz humana.
  - Coincide con lo que uno esperaría por los títulos, pero sin leerlos. Falta la escucha de Felipe para saber si el primero es el mejor.
- `fabrica/herramientas/revisar_sonido.py` sobre la mezcla vigente del 003: 11 efectos, 64 anclas, 0 errores y 57 momentos mudos (para revisar, no para llenar).
