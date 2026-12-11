# Evaluación crítica: ¿sirve este repo para documentales/historias animadas de 6-10 min en 16:9?

El repo está diseñado, probado y medido para **shorts verticales de 34-55 s**. Cambiar a 6-10 minutos horizontales (10.800-18.000 frames a 30 fps frente a ~1.260) no es un cambio de parámetros: cambia la arquitectura de timeline, la gestión de assets, el costo y el modo de revisión. Clasificación por bloque:

## 1. Qué se reutiliza tal cual

| Bloque | Por qué sirve igual | Evidencia |
|---|---|---|
| `tools/gen_voice.py` | Es agnóstico de duración y formato: trabaja línea a línea, cachea por hash, escribe tiempos por palabra globales. Un guion de 1.200 palabras son ~120 líneas; nada en el script asume 40 s salvo `durationSec` del `beats.json`. | `gen_voice.py:178-212` |
| Biblioteca SFX/música + `gen_sfx.py`, `gen_music.py`, `gen_chords.py`, `mix_sfx.py`, `mix_music.py` | Los mezcladores reciben `end_s` y rutas arbitrarias; la normalización −20 LUFS y la disciplina de catálogo con `used_in`/`license` son formato-agnósticas. `mix_music.py` ya hace loop de la cama a cualquier duración (`-stream_loop -1`). De hecho sus docstrings hablan de "video-1/output/video-1-first60-sfx.mp4" y "/assemble": nacieron para vídeos largos. | `mix_sfx.py:15, :88-91`; `mix_music.py:17-21, :77-79` |
| `gen_image.py`, `gen_clip.py`, `bakeoff_clip.py`, `cutout.py` | Herramientas unitarias con sidecars reproducibles; `--aspect 16:9` ya está previsto (`gen_image.py:19`), fal acepta `aspect_ratio` 16:9. | `gen_image.py:86`, `gen_clip.py:98` |
| Reglas de corrección TSX (`vidtsx-2d-generator`) | `interpolate` monótono, `Easing.bezier`, sin `useState`, datos pre-generados a nivel módulo, preset horizontal 1920×1080 ya definido. | `vidtsx-2d-generator/SKILL.md:24-37, :118-215` |
| Scripts de render (`frames.mjs`, `render-all.mjs`, `gen-registry.mjs`) | Funcionan con cualquier `compositionConfig`; `render-all` ya contempla salida ProRes con alfa para componer sobre un master. | `render-all.mjs:43-51` |
| Método de personaje bloqueado (`character.json` + `--ref`) y fórmula de costo | Es exactamente lo que necesita un documental con personaje recurrente. | `make-ai-short/SKILL.md:17-30` |
| Disciplina "computar, no afirmar" (`montyTrials`, Mercator real, Verlet, `contribSeries`) | Para divulgación larga es una ventaja de credibilidad: los números en pantalla salen de la fórmula. | `IDEAS.md:82, :89, :97` |

## 2. Qué se adapta

| Bloque | Adaptación necesaria |
|---|---|
| `lib/shorts.tsx` | `SAFE` (150/500/160/60) y `Captions` (uppercase, 4 palabras, y≈1300-1500, 58 px) son de vertical. Para 16:9 hay que parametrizar zonas seguras, tamaño y posición (p. ej. 2 líneas inferiores a 1920×1080) y probablemente bajar la agresividad (uppercase + pop por palabra es estética de Shorts, no de documental). `ProgressBar` sobra en YouTube largo. |
| `lib/collage.tsx` | `CollageBoard` ya es independiente de orientación (lee `useVideoConfig`); `PaperBG` y `Grain` también. Lo que no escala es escribir `CAM` como un array literal de keyframes globales y `CUE` como constantes a mano (`Vox1Coffee.tsx:37-73`): para 8 min hay que generar cámara y cues desde datos (ver §3). `DESIGN.md:12-13` declara el motor "format-agnostic… shorts or longs" y deja "Horizontal/long variant + vox-segment flow" **sin hacer** (`:85`). |
| `lib/story.tsx` (Ken Burns) | Sirve para capítulos de stills; hay que añadir más variantes (6 movimientos se repiten rápido en 100 planos) y soportar imágenes 16:9 (hoy asume stills verticales con sangrado de acuarela, `:3-5`). |
| `beats.json` | El contrato actual es plano: `vo[]`, `beats[]`, y una sección por nicho. Necesita jerarquía capítulo → escena → plano, con referencias a assets, y debería ser la **fuente única** de tiempos para TSX y SFX (hoy solo short-9 lo hace: `IDEAS.md:77`). |
| `gen_voice.py` | Añadir por capítulo: pausas explícitas, múltiples voces (hoy una voz por archivo), control de "OVERFLOW" (hoy solo avisa, `:204`) y un modo que **no ancle** cada línea a un `start` escrito a mano sino que concatene con respiraciones (el flujo actual exige adivinar los `start` antes de oír la voz, y retimear después). |
| `gen_clip.py` | Añadir `--model` obligatorio o default Seedance (hoy `fal-ai/veo3.1/fast`, `:35`, contradice el skill), reintentos, y un ledger acumulado de costos por proyecto (hoy solo sidecar por clip; el total lo escribe el agente a mano en `beats.json.costs_usd`). |
| Skills | Las tres `SKILL.md` codifican la gramática de 40 s (hook en 3,4 s, ~100 palabras, loop frame 0 = último). Para largo hace falta una gramática de capítulos (cold open, recap, cliffhanger por sección) que no existe en el repo. |

## 3. Qué se rediseña

1. **Timeline data-driven en lugar de un TSX por video.** Hoy "un TSX = un video" con constantes manuales: `Short1Chess.tsx` tiene 218 líneas para 42 s; `Short8Phish.tsx` 438. Extrapolar a 8 min da 3.000-6.000 líneas de un solo componente con decenas de `<Sequence>` y cientos de cues sueltos; el "recurring bug" de frames locales (`make-short/SKILL.md:63-64`) escala con cada escena. El repo ya intuye la solución pero no la implementa: `scenes.json` "optional machine contract" (`make-vox/SKILL.md:24`) **no existe** en vox-1; `DESIGN.md:69-70` describe `scenes.json` con `layers[] (src, position, depth, entrance{type, at, dur})`. El rediseño es: un componente genérico que renderiza un `timeline.json` (escenas, capas, cámara, cues) y una carpeta de componentes de escena reutilizables; el agente edita datos, no JSX.
2. **Composición por capítulos + render incremental.** Remotion permite `<Series>`/composiciones anidadas; render-all debería renderizar capítulos por separado y concatenar con ffmpeg, para que corregir la escena 7 no re-renderice 14.000 frames. Nada de esto existe.
3. **Continuidad de personajes.** El método `--ref character.png` funcionó para un humanoide sin cara (elegido "because it is the EASIEST… no face to drift, no hands to mangle", `ai-shorts/IDEAS.md:121-125`) y para un zorro de acuarela (9 stills). Un documental de 8 min con 2-4 personajes, vestuario y escenarios recurrentes exige: hojas de personaje multi-ángulo, hojas de **escenario** (el skill ya sugiere "the shot-1 scene still as a 2nd ref", `make-ai-short:56`), paleta/estilo congelados por prompt, y QA de deriva automatizada (hoy es ojo del agente). El propio autor pospone el caso difícil: "Realistic story… Do not attempt before the character-sheet method is proven" (`ai-shorts/IDEAS.md:138-140`).
4. **Consistencia visual y motor de look.** `brand.ts` no lo usa ningún shot; la paleta vive duplicada en cada TSX (`Short1Chess.tsx:32-35`) y `shorts.tsx:405-419`. Para 100+ escenas hace falta un tema único consumido por todos los componentes (tokens → `collage.tsx`/`shorts.tsx`), más tipografía y grano como capa global.
5. **Ritmo.** La gramática del repo es de retención para 40 s (hook en frame 0, quiz, loop). Para 6-10 min hay que diseñar estructura narrativa de capítulos, variación de densidad de cortes, b-roll y silencios; el único dato de ritmo que el repo aporta es 2,7 wps y el "dead air" detectado en short-4 (`short-4-git/script.md:96-99`).
6. **Edición y corrección de secuencias.** Hoy un cambio implica: editar constantes en el TSX, `npm run gen`, `frames.mjs` de los frames afectados, mirar PNG, `render-all` completo, re-mux voz, re-mezclar SFX (`mix_sfx.py` copia el video y re-codifica audio completo) y re-mezclar música. Para 8 min necesitas: render por rango/capítulo, previsualización rápida (Studio), y que SFX/música dependan del `timeline.json` para que un desplazamiento de escena mueva sus cues (hoy `at_s` son números absolutos, y el autor documenta que retimear "sometimes means splitting one animation into two", `IDEAS.md:83`).
7. **Memoria/render.** Un render de 1.260 frames 1080×1920 ya es un bundle con los 14 shots + `world.ts` (todos los shots se importan en `registry.gen.tsx`). A 14.400 frames 1920×1080 con `OffthreadVideo` de decenas de clips y PNG de 2K, hay que medir RAM/tiempo, fijar `concurrency` (hoy `null` auto, `remotion.config.ts:9`) y partir en capítulos. No hay cifra alguna de tiempo de render en el repo.

## 4. Qué rompe directamente

- **Loop frame 0 == último frame** y "frame 0 es el thumbnail": irrelevantes o contraproducentes en largo; están cableados en los skills, en `BigTitle warm`, `HookScene`/`LoopScene`, `LoopSettle`.
- **Clips de 4-12 s de Seedance** (`bakeoff_clip.py:76`): un documental de 8 min cubierto 100 % con video IA son 40-120 clips; el flujo actual gestiona 6 con `upload-urls.json` y sidecars manuales.
- **Captions a 4 palabras en mayúsculas** y `maxWords` como único control: formato de Shorts.
- **`gen-registry` por regex**: `durationInSeconds` debe ser literal numérico (`:39`); un video largo que calcule su duración desde el timeline no se registra.
- **24 fps vs 30 fps**: los clips fal salen a 24 fps; sobre 30 fps `OffthreadVideo` duplica frames de forma irregular. En 40 s pasa inadvertido; en 8 min de video IA se notará (o se renderiza a 24 fps y se pierde la convención del repo).
- **Clips Gemini "png" que son JPEG**: 23 de 29 `.png` del repo son JPEG (`file` lo confirma), incluido `character.png`. Funciona porque Chromium ignora la extensión, pero `cutout.py` espera alfa real y cualquier pipeline que confíe en PNG (máscaras, transparencia) fallará.

## 5. Costos de generación (con los números del repo)

- Video IA: Seedance 1.5 Pro 1080p **$0,0583/s** sin audio (`make-ai-short:23-26`). Costo **efectivo** real de blue-man: $4,51 fal para 36,4 s finales = **$0,124/s** incluyendo bakeoff y re-rolls; sin bakeoff ($3,27) = $0,09/s (`beats.json:536-544`). Extrapolación lineal a 8 min (480 s) **si todo fuera video IA**: ~$28 por pase limpio, **~$43-60 reales** con re-rolls al ritmo observado (re-rolls = 39 % del gasto de shots). Con Veo 3.1 Fast ($0,10/s) ~$48 limpio; con Kling ($0,07/s) ~$34. Un documental mixto (collage + stills + 20-30 % video IA) bajaría a $10-20 de fal.
- Imágenes: el repo no da cifras ("~9 Gemini pro stills… on their own billing"). Un largo collage/stills necesita 100-300 imágenes 2K (`--size 2K` por defecto, `gen_image.py:87`) — el coste depende del plan Gemini; **desconocido** en el repo.
- Voz: ElevenLabs "per character of narration" (guía web); 8 min ≈ 1.200 palabras ≈ 7.000 caracteres + re-rolls. Sin cifra en el repo.
- SFX/música: cada receta nueva es una llamada; la biblioteca de 33 clips + 6 camas ya cubre bastante; camas de 63 s hay que regenerarlas a duración completa (`gen_music.py --length`), coste no cuantificado.
- Tiempo de máquina y tokens de Claude: no medidos en ninguna parte del repo.

## 6. Calidad de audio

- Voz: `loudnorm I=-16 TP=-1.5` (`gen_voice.py:226`) sobre una suma de líneas; `atempo` hasta 1,3× es audible ("1.3× squeeze… audible", `make-short:50-52`) y para largo debería ser ≤1,05 o cero (reescribir en lugar de acelerar).
- Mezcla: SFX con ducking suave y limitador a 0,97; música con ducking fuerte (−9 dB). No hay master final: los skills lo llaman "AUDITION… final polished mix / loudness normalization is /assemble's job later" (`mix_sfx.py:11-12`) y **`/assemble` no existe en el repo**. Para YouTube largo falta una etapa de master (−14 LUFS integrado, true peak −1), EQ de voz y de-esser; hoy la voz va directa de ElevenLabs.
- Una sola voz por archivo y sin SSML/pausas: para documental con citas o diálogo hay que extender `gen_voice.py` (varias `--voice` por línea).
- El autor mismo recomienda en el video "NOT use the default AI voice" (descripción de YouTube, capítulo 7:59 "why you should use your own voice"); el repo no tiene flujo de voz propia (DESIGN.md:86 lo deja como TODO: "Own-voice flow (record → transcribe → word-align)").

## 7. Deuda y riesgos

**Dependencia de proveedores / IDs hardcodeados**
- Voces: `TX3LPaxmHKxFdv7VOQHJ` (Liam) ×22 apariciones, `JBFqnCBsd6RMkjVDRZzb` (George) ×4, `EXAVITQu4vr4xnSDxMaL` (Sarah) ×1, `BTq6sz7H4zXMYN9OUp1X` (short-4, sin documentar: `shorts/short-4-git/beats.json:11` dice esa voz, `script.md:96` dice "Liam").
- Modelos: `eleven_text_to_sound_v2`, `music_v2`, `eleven_multilingual_v2`, `eleven_v3`, `gemini-3-pro-image`, `gemini-3.1-flash-image`, `gemini-3.1-flash-lite-image`, 6 endpoints fal. Cualquier renombrado de modelo rompe scripts y `character.json`.
- Precios cableados en `bakeoff_clip.py:68-116` con fecha 2026-07-14; el repo advierte que ya estaban mal una vez (`ai-shorts/IDEAS.md:82-87`).
- fal `billed_cost_usd` siempre `null` (clave sin scope admin): los costos son **estimaciones**, nunca facturación verificada.

**Monorepo aplanado / referencias rotas (código que menciona cosas que no están)**
- `media/library/chess/*.svg` **ausente** → `lib/chess.tsx:213` no puede pintar piezas; `short-1-chess/script.md:37` las sitúa en `remotion/public/chess/`, carpeta que tampoco existe.
- `lib/kit.tsx:208` → `library/logos/vscode.webp` ausente; `kit.tsx` no lo usa nadie.
- Menciones a `core/.env`, `core/venv`, `MIGRATION.md`, `ai-video/`, `faceless-shorts/`, `channel-longs/`, `/assemble`, `/channel-short`, `yt_upload.py`, `gen_thumbnail.py`, `lib/vscode.tsx`, `lib/screencast.tsx`, `remotion/public/bwa-1`, `vidtsx_transcribe`, `AssemblyAI` — ninguno existe (`bakeoff_clip.py:25,45,377`; `ai-shorts/IDEAS.md:6,19,20`; `IDEAS.md:44,148,169`; `capture_web.py:7,21`; `gen-registry.mjs:13-21`).
- `catalog.json.used_in` lista `ch-3-honeypot`, `ch-4-code-driven-logos`, `ch-5-three-skills`: videos de otro proyecto.
- Rutas Windows en sidecars (`shorts\\short-7-kids\\images\\pip-ref.png`, `..\\ai-video\\blue-man\\character.png`, `bakeoff\\grid.mp4`), `C:/Windows/Fonts` y `taskkill` en scripts. El autor declara "I build on Windows 11, so that is what I have actually tested" (guía).
- Único commit: sin historial, sin posibilidad de bisect ni de ver qué se probó.

**Documentación vs código**
- README:99-100 y `make-short/SKILL.md:13`: "stdlib-only… the only pip installs in the repo" — falso: `gen_image.py:103` requiere `google-genai` (lo admite su propio docstring `:22`). CLAUDE.md:38 repite "core pipeline is stdlib-only".
- `make-ai-short` paso 4 no pasa `--model`; `gen_clip.py` por defecto llama a Veo 3.1 Fast (1,7× más caro), contradiciendo "Seedance default".
- `brand.md` (claro, paper) vs 12 shorts oscuros; `brand.ts` no importado por shots; safe-area 340 vs 500 vs captions a y=1500.
- `scenes.json` prometido (make-vox, DESIGN.md) no existe; vox-1 no usa `vo.gen.ts` ni captions pese a tener palabras en `beats.json`.
- `render-all.mjs` renderiza a escala 2 (4K) por defecto; los skills lo sobreescriben.

**Ausencia de pruebas**
- Cero tests, cero CI, cero lint configurado. `gen-registry` parsea TSX por regex. La única verificación es el ojo del agente sobre PNG y el RMS-diff de SFX. Ningún check automatizado de "caption dentro de safe area", "frame 0 ≈ último frame" o "cue dentro de ventana de palabra".

**Licencias de media**
- Los 39 mp3 (33 SFX + 6 camas) fueron generados por el autor con ElevenLabs Sound Effects/Music y se redistribuyen con la nota: *"ElevenLabs generated (text-to-sfx); generated by the repo author, redistributed with this repo; commercial use per the generating account's ElevenLabs plan"* (`catalog.json:21`, `music/catalog.json:24`). **No es una licencia**: los derechos dependen del plan de la cuenta del autor y de los términos de ElevenLabs, que el repo no cita; el MIT del código **no cubre** estos archivos de forma clara (README:137-139 solo dice que la procedencia está registrada). Un tercero que publique un video con estos clips depende de la cadena de derechos del autor.
- Clips de video (Seedance vía fal) y stills (Gemini) también redistribuidos; sidecars registran prompt/modelo/request_id pero no términos de uso.
- Piezas de ajedrez: se declaran cburnett "GPL/BSD/GFDL" (`chess.tsx:3-4`) pero no están incluidas (quizá precisamente por la licencia).
- Natural Earth (dominio público) sí está bien atribuido (`world.ts:1`).
- Fuentes Google Fonts vía `@remotion/google-fonts` (OFL), sin problema.
- Remotion: licencia propia. Según `LICENSE.md` oficial (fetch 2026-10-13): gratis para individuos, organizaciones con ≤3 empleados, non-profits y evaluación; "Company License" obligatoria para el resto; remotion.pro/license publica Company License desde **$100/mes** ("Remotion for Automators": $0,01/render con mínimo $100/mes, o "Creators" $25/seat/mes) y Enterprise desde $500/mes. Para una "fábrica de videos" automatizada con 4+ personas, el término "Automators… building video creation tools and applications" aplica.

## 8. Qué dice el autor vs. qué está realmente en el repo

| Afirmación (guía web 2026-07-30 / video 2026-08-01 / README) | Realidad en `773054b` |
|---|---|
| Guía: galería de 15 ejemplos incl. "Traffic: The jam with no cause" y "Perception: Both squares are the same grey"; texto dice "fourteen examples" y setup "all sixteen example compositions". Video: "15 video styles inside". README: "12 complete productions" + blue-man + vox-1. | El repo tiene **14 composiciones**: 12 TSX + Ai1Door + Vox1Coffee. Traffic y Perception son los #13 y #14 del "next slate" de `IDEAS.md:123-127`, **sin código**. El autor tiene una versión más avanzada que no publicó (o los contó desde IDEAS). |
| Guía: Claude "writes the plan first… tell it to go"; "states the cost before it spends… you must approve". | Los skills dicen "state the cost" (no "ask"); la gate explícita de plan no está en `make-short/SKILL.md`; sí hay gates duras en SFX ("user's ear", `make-short:114`; `suggest-sfx:64-66`). El comportamiento "plan → go" depende de Claude, no del repo. |
| Guía: Claude "renders frames at phone size and reads them back to check the picture matches the words". | Cierto como mecanismo (`frames.mjs` + lectura de PNG) pero es revisión por ojo del modelo, sin aserción automática; el autor mismo cuenta el caso en que el jam "looked half formed" hasta mirar el frame exacto. |
| Guía: "the only pip installs… everything else is stdlib". | `gen_image.py` necesita `google-genai`. |
| README: "frame-by-frame QA", "seamless frame-0==last-frame loops" en los tres tracks. | Vox: la guía misma admite "the frame-0 rule does not apply here" (abre en papel vacío). |
| README: "Every track shares… ElevenLabs voice with word-exact synced captions". | vox-1 no tiene captions ni `vo.gen.ts` (`script.md:3`: "no burned captions"). |
| README: "model bake-off records (Seedance vs Kling vs Veo, with derived per-second costs)". | Cierto, con `billed_cost_usd: null` en todos; el grid comparativo no está committed. |
| Guía: "the author declines to give a per-short figure". | El repo sí lo da para blue-man: $4,51 fal + Gemini + ElevenLabs sin cifra. Para TSX el único costo es ElevenLabs (no cuantificado). |
| Video (552 s, 74.819 vistas al 2026-10-13): "Claude Can Now Make Any Video You Want in Minutes!"; "directing it, not generating… layers on one timeline". | Lo de "minutes" no se sostiene con la evidencia interna: short-4 necesitó un "tight timing pass" posterior (`script.md:96-99`), short-11 un bug de proyección (`IDEAS.md:91`), blue-man dos rondas de re-rolls y vox-1 quedó "AWAITING HASAN'S AUDIT" el mismo día. Todo el pipeline es supervisado por humano en SFX/música y por ojo del agente en imagen. El autor es honesto en el capítulo "The faceless trap" (7:59) recomendando voz propia, cosa que el repo no soporta. |
| README: "links to published versions will be added here as they go live". | No hay ningún enlace; no hay evidencia de que los shorts se hayan publicado ni de su rendimiento. |
| Guía: Remotion "Free for individuals and teams of up to 3. Companies of 4 or more need a paid licence". | Coincide con `LICENSE.md` de Remotion y remotion.pro (≥$100/mes). |
| Fecha del guía "Last verified: July 30, 2026" y commit del repo 2026-08-18, pero todas las fechas internas de producción son 2026-07-10 a 2026-07-14 (sidecars, IDEAS.md, character.json). | Los 14 videos se produjeron en ~5 días (10-14 jul) sobre una base previa (`ch-3…ch-5`, lectures) y se publicó un corte limpio un mes después. |

**Veredicto para el objetivo largo**: reutilizable ~40 % (herramientas Python, biblioteca de audio, disciplina de sidecars/costos, reglas TSX, kit collage como base); el otro 60 % (un TSX por video con constantes manuales, gramática de 40 s, captions verticales, loops, QA por ojo, un solo commit sin tests, assets con licencia difusa) hay que rediseñarlo hacia un timeline declarativo por capítulos antes de intentar 6-10 minutos.
