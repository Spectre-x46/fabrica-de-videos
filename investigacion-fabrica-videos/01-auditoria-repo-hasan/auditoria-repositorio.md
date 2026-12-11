# Auditoría del repositorio `hassancs91/claude-faceless-shorts-creator`

Auditoría de solo lectura (sin ejecutar nada del repo) sobre la copia local en
`scratchpad/repos/claude-faceless-shorts-creator`, commit `773054b`. Todas las rutas son relativas a la raíz del repo; `archivo:línea` remite a esa copia.

---

## (a) Ficha del repositorio

| Campo | Valor |
|---|---|
| URL | https://github.com/hassancs91/claude-faceless-shorts-creator |
| Commit auditado | `773054bebbe460de0f31dcfda5315970b1c8b4f2` — 2026-08-18 13:37:31 +0300 — "docs: add UTM tracking to learnwithhasan.com links" |
| Historial | **1 solo commit** (`git log` devuelve una entrada). No hay evolución visible; es un volcado aplanado de un monorepo privado mayor (ver §h y la sección de deuda). |
| Licencia | MIT, © 2026 Hasan Aboul Hasan (`LICENSE`). Los mp3/png/mp4 generados se redistribuyen bajo la nota de `README.md:137-139` (ver evaluación crítica). |
| Tamaño | 264 MB con `.git`; **134 MB sin `.git`**; 241 archivos (sin `.git`). |
| Archivos por tipo | 66 json · 39 mp3 · 31 tsx · 29 png · 26 md · 18 ts · 11 py · 9 jpg · 6 mp4 · 3 mjs · 1 LICENSE · `.gitignore` · `.env.example` |
| Código | `remotion/src/lib/*` 4.825 líneas (15 módulos + `geo/world.ts`) · `remotion/src/shots/*` 2.978 líneas (14 composiciones) · `tools/*.py` 2.399 líneas (11 scripts) · 5 `SKILL.md` + `style-presets.md` 842 líneas · `scripts/*.mjs` 179 líneas |
| Media pesada | `media/projects/blue-man/` 63 MB (6 mp4 1080×1920 **24 fps** h264) · `media/projects/vox-1-coffee/layers/` 15 MB · `media/projects/short-7-kids/` 8 MB (jpg) **+** `shorts/short-7-kids/images/` 26 MB (los mismos frames como "png") · `media/library/music/clips` 7,6 MB · `media/library/sfx/clips` 0,96 MB |
| Stack JS | `remotion` 4.0.486 (resuelto en `package-lock.json`), React 18.3.1, `@remotion/{bundler,cli,renderer,google-fonts,paths,shapes}`, `chroma-js` 3.2, `lucide-react` 1.23, TypeScript 5.9 (`remotion/package.json:12-30`) |
| Stack Python | Python 3.10+, stdlib + `urllib` para todas las APIs; **extras reales**: `google-genai` (`tools/gen_image.py:103`), `pillow` + `rembg` (+`numpy` opcional) (`tools/cutout.py:33,59,70`), `playwright` (`tools/capture_web.py:150`). `ffmpeg`/`ffprobe` obligatorios. |
| Proveedores externos (`.env.example:3-11`) | `ELEVENLABS_API_KEY` (voz, SFX, música) · `GEMINI_API_KEY` (imágenes) · `FAL_KEY` (clips de video, opcional) |
| Tests / CI | **Ninguno** (sin `*test*`, `.github/`, jest, pytest). |

Ejemplos terminados comprobados con `ffprobe`:

| Archivo | Codec | Resolución | fps | Duración | Tamaño |
|---|---|---|---|---|---|
| `media/projects/blue-man/01-desert-door.mp4` | h264 | 1080×1920 | **24/1** | 5,04 s (121 frames) | 7,8 MB |
| `media/projects/blue-man/06-loop-return.mp4` | h264 | 1080×1920 | **24/1** | 7,04 s (169 frames) | 9,8 MB |
| `media/library/music/clips/ambient-pad.mp3` | mp3 44,1 kHz estéreo | — | — | 63,06 s | 1,3 MB |
| `media/library/sfx/clips/whoosh-soft.mp3` | mp3 44,1 kHz estéreo | — | — | 0,73 s | 13 KB |

Nota: los clips de Seedance son 24 fps y la composición Remotion es 30 fps (`Ai1Door.tsx:24`); `OffthreadVideo` remuestrea. No hay ningún render final (`*/output/`, `remotion/out/`) en el repo: están en `.gitignore:14-19`.

---

## (b) Los tres pipelines

Los tres comparten: `beats.json` (contrato) → composición Remotion única → `frames.mjs` (QA por PNG) → `render-all.mjs` → `gen_voice.py` (voz + tiempos por palabra) → re-render + `ffmpeg` mux → `sfx-plan.json` + `mix_sfx.py` → `mix_music.py` opcional. Leyenda de intervención: **AUTO** = lo hace el agente; **HUMANO** = el skill exige al usuario; **AGENTE-JUEZ** = lo verifica el propio agente leyendo imágenes/números.

### b.1 `/make-short` — TSX programático (`.claude/skills/make-short/SKILL.md`, 127 líneas)

| Etapa | Qué hace | Entradas → salidas | Herramienta / API | Intervención |
|---|---|---|---|---|
| 1 Script + beats (`SKILL.md:36-53`) | Gramática HOOK→SETUP→QUIZ→REVEAL→TWIST→LOOP, ~100 palabras, 2,7 wps, sin CTA | tema → `shorts/short-N-<niche>/script.md`, `beats.json` (vo[] con start/end estimados, timeline del nicho en segundos) | ninguna (Claude escribe) | AUTO. "Facts must be verified before scripting" lo hace el agente. El skill **no** contiene una orden explícita de pedir aprobación del plan; la gate "plan → say go" aparece en la guía web y en `vidtsx-2d-generator/SKILL.md:15` ("confirm the shot breakdown… in one short message"). |
| 2 Composición (`SKILL.md:55-67`) | Un `.tsx` 1080×1920@30, escenas `<Sequence>` sobre un canvas persistente, `Captions`+`ProgressBar` en raíz; regla frame 0 = thumbnail; loop = reverso del hook | → `remotion/src/shots/short-N/ShortN<Name>.tsx` (+ máx. 1 lib nueva en `lib/`) | Remotion | AUTO |
| 3 QA (`SKILL.md:69-81`) | `npm run gen` (registro), `node scripts/frames.mjs <Id> <frames> --scale=0.5`, "READ every PNG", luego `render-all.mjs --scale=1` | → `remotion/out/qa/*.png`, `remotion/out/<Id>.mp4` | `@remotion/renderer` | AGENTE-JUEZ (lectura multimodal de PNG; checklist en prosa, sin aserciones automáticas) |
| 4 Voz (`SKILL.md:83-97`) | `gen_voice.py --beats … --voice TX3LPaxmHKxFdv7VOQHJ --emit-ts …/vo.gen.ts`; re-render; `ffmpeg` mux | → `voice/line-NN-<hash>.mp3(.words.json)`, `voice/voice.wav`, `beats.json` reescrito, `vo.gen.ts`, `<Id>-voiced.mp4` | **ElevenLabs** TTS `eleven_multilingual_v2`, voz premade "Liam" | AUTO |
| 5 SFX (`SKILL.md:99-115`) | Lee `brand.md §7` + catálogo; autor `sfx-plan.json`; `mix_sfx.py --print` y luego mix | → `shorts/…/sfx-plan.json`, `output/short-N-sfx.mp4`, `catalog.json.used_in` | ElevenLabs Sound Effects solo si falta un clip | **HUMANO**: "The mix is an AUDITION — the user's ear is the audit gate before anything is called final" (`SKILL.md:114`); `suggest-sfx/SKILL.md:64-65` "USER-AUDIT GATE (hard)… get the user's approval/notes BEFORE mixing" |
| 6 Música opcional (`SKILL.md:117-121`) | `mix_music.py --all --base output/short-N-sfx.mp4` → una audición por cama | → `output/short-N-sfx-<bed>.mp4` ×6 | ElevenLabs Music solo para camas nuevas | **HUMANO** elige cama |

Estado "Done" (`SKILL.md:123-127`): mezcla a ~−15,5 LUFS "awaiting the user's ear", `used_in` actualizado, `IDEAS.md` actualizado.

### b.2 `/make-ai-short` — clips generativos con personaje bloqueado (`.claude/skills/make-ai-short/SKILL.md`, 89 líneas)

Tres "reglas de hierro" (`SKILL.md:17-30`): (1) nunca regenerar al personaje desde texto; `character.json`+`character.png` es la referencia y toda imagen usa `gen_image.py --ref character.png`; (2) **declarar el costo antes de gastar**, derivado con la fórmula de tokens de Seedance (`h×w×24×dur/1024` tokens × $1,2/1M ≈ **$0,0583/s** a 1080p sin audio); (3) cerrar el loop por restricción: `end_image_url` del último clip = frame 0 real del primer clip.

| Paso (`SKILL.md:47-83`) | Qué hace | Entradas → salidas | Herramienta / API (nombres exactos) | Intervención |
|---|---|---|---|---|
| 0 Hoja de personaje | Una sola generación aprobada "getting the user's eye on it" (`SKILL.md:20-21`) | → `ai-shorts/<char>/character.json`, `character.png` | Gemini `gemini-3-pro-image` (`character.json:27`) | **HUMANO** aprueba (blue-man: `"approved_first_try": true`, `character.json:7`) |
| 1 Script | ~80-100 palabras, tesis que "quiera" el loop | → `script.md`, `beats.json` | — | AUTO |
| 2 Voz PRIMERO | `gen_voice.py … --emit-ts remotion/src/shots/ai-N/vo.gen.ts`; voz George + etiquetas v3 | → tiempos reales que fijan las ventanas de cada shot (Seedance acepta 4-12 s enteros, se redondea arriba) | ElevenLabs `eleven_v3`, voz `JBFqnCBsd6RMkjVDRZzb` ("George") | AUTO |
| 3 Frames de inicio | Una imagen por shot con `--model pro --aspect 9:16 --ref character.png` (+ ref de escena); "QA every PNG before any video call"; regla de geometría caminable (`SKILL.md:58-62`) | → `shots/NN-slug.png` + sidecar `.json` | Gemini `gemini-3-pro-image` | AGENTE-JUEZ |
| 4 Clips | "state the total derived cost", luego `gen_clip.py` por shot en paralelo con `--set image_url=… duration="N" resolution=1080p generate_audio=false`; último shot `--set end_image_url=<frame0>`; subida de refs con `bakeoff_clip.upload_ref` | → `shots/NN-slug.mp4` (gitignored) + sidecar, `shots/upload-urls.json` | **fal.ai** cola `https://queue.fal.run/fal-ai/bytedance/seedance/v1.5/pro/image-to-video` (sidecars `shots/0*.json`) | AUTO tras declarar costo. El skill dice "state", no "ask"; la aprobación explícita del gasto la describe la guía web, no el skill. **Trampa**: el comando del paso 4 no muestra `--model`, y `gen_clip.py:35` tiene `DEFAULT_MODEL = "fal-ai/veo3.1/fast"`. |
| 5 QA de clips | Tiras inicio/medio/fin por clip + comparación último frame vs frame 0; re-rolls ~$0,29 por 5 s | — | ffmpeg | AGENTE-JUEZ |
| 6 Composición | `<Sequence>` de `OffthreadVideo` con cross-fade de 8 frames, `Captions`+`ProgressBar`, `LoopSettle` 10 frames; copiar clips a `media/projects/<name>/`; `frames.mjs`; `render-all --scale=1`; mux | → `remotion/src/shots/ai-N/*.tsx`, `media/projects/<name>/*.mp4` (committed) | Remotion | AGENTE-JUEZ |
| 7 SFX | Flujo `/suggest-sfx` con calibración "VO con huecos" (−7..−8 dB menos) | → `sfx-plan.json`, `output/*-sfx.mp4` | — | **HUMANO** ("awaits the user's ear (hard gate)", `SKILL.md:80-81`) |
| 8 Save back | `used_in`, `beats.json` con tiempos reales, sidecars, "cost ledger in the final report" | → `beats.json.costs_usd` (blue-man: `fal_total: 4.51`) | — | AUTO |

Caso real (`ai-shorts/blue-man/`): 6 clips Seedance (5+6+6+7+8+7 = 39 s generados para 36,4 s de video), costos en `beats.json:536-544`: bakeoff 3 paneles $0,84 + panel Veo Fast $0,40 + primer pase shots 2-6 $1,98 + re-roll shot 5 (clon) $0,47 + re-rolls shot 6 (clon/geometría) $0,82 = **$4,51 fal**, "+ ~9 Gemini pro stills + ElevenLabs VO on their own billing" (no cuantificados).

### b.3 `/make-vox` — documental por capas estilo Vox (`.claude/skills/make-vox/SKILL.md`, 103 líneas; `vox-shorts/DESIGN.md`)

| Etapa | Qué hace | Entradas → salidas | Herramienta / API | Intervención |
|---|---|---|---|---|
| 1 Script + disección (`SKILL.md:39-44`) | Por escena: cámara (x/y/zoom), lista de 2-6 capas con fuente y entrada, anotaciones | → `vox-shorts/vox-N-<topic>/script.md` (y `scenes.json` "opcional" — **no existe** en vox-1) | — | AUTO |
| 2 Producción de capas (`SKILL.md:46-57`) | Fotos/mapas/grabados → `gen_image.py` + `cutout.py` (rembg); charts/UI → HTML + `capture_web.py` (Playwright); flechas/rutas → SVG en TSX | → `media/projects/vox-N-<topic>/layers/*.png` + sidecars | Gemini `gemini-3.1-flash-image` (los 6 sidecars de vox-1), `rembg` u2net | AUTO. `capture_web.py` **no se usó** en vox-1 (ningún layer HTML). |
| 3 Ensamblaje TSX (`SKILL.md:59-75`) | Un `CollageBoard cam={CAM}` raíz; escenas `<Sequence layout="none">` dentro; cam keys en frames globales, `at` locales; regla de contraste `backing` | → `remotion/src/shots/vox-N/VoxN<Name>.tsx` | `lib/collage.tsx` | AUTO |
| 4 QA (`SKILL.md:77-86`) | `frames.mjs` en entradas/llegadas de cámara/transiciones; render; "spot-check frames FROM THE MP4" | PNG | Remotion | AGENTE-JUEZ |
| 5 Voz (`SKILL.md:88-91`) | Igual que make-short; "documentary style often runs caption-free" | vox-1: `beats.json` con palabras reales, pero **sin `vo.gen.ts`** ni `<Captions>` en el TSX | ElevenLabs Liam | AUTO |
| 6 SFX/música (`SKILL.md:93-97`) | Foley de papel, thuds, whooshes; "The user's ear is the audit gate" | `sfx-plan.json` 22 cues (8 opcionales); 6 audiciones de cama | — | **HUMANO**; `vox-1-coffee/script.md:6` "STATUS: production complete 2026-07-14 — AWAITING HASAN'S AUDIT" |

---

## (c) Sincronización voz-imagen

**Generación (`tools/gen_voice.py`)**

1. Por cada línea de `beats.json.vo[]` llama `POST https://api.elevenlabs.io/v1/text-to-speech/{voice}/with-timestamps?output_format=mp3_44100_128` (`:91-93`) con `voice_settings {stability .5, similarity_boost .75, style .3, speaker_boost}` + `previous_text/next_text` para continuidad (`:70-79`); para `eleven_v3` omite settings y contexto (`:71-73`). Si la API rechaza timestamps (400/404/422) cae a TTS plano con mapa de palabras vacío (`:99-104`).
2. La alineación **por carácter** (`alignment.characters/character_start_times_seconds/…`) se colapsa a palabras separadas por espacios (`chars_to_words`, `:119-134`). Las etiquetas v3 como `[excited]` se filtran del mapa (`:111-112`); el campo `tts` permite un texto distinto al `text` captionado (`:182`).
3. Caché por `sha1(voice|model|texto)[:8]` → `voice/line-NN-<hash>.mp3` (`:183-191`): reescribir una línea solo re-factura esa línea.
4. **Ajuste de tempo**: ventana = inicio de la siguiente línea − inicio − 0,05 s; si el clip excede, `atempo = min(1.3, dur/window)` (`:34, :196-202`); si aun así excede, imprime `OVERFLOW` (`:204`) pero no corrige (las líneas se solapan).
5. Tiempos por palabra globales = `start_línea + t_raw/tempo` (`:207-211`); `line.end` real se escribe; `beats.json` se **reescribe** con `words[]` y `voiceStatus: "elevenlabs:<voice>"` (`:231-233`).
6. Pista única: `adelay` por línea, `amix normalize=0`, `apad`, `atrim`, `loudnorm I=-16 TP=-1.5 LRA=11` → `voice/voice.wav` (`:217-229`). Opcional `--mux` a `<video>-voiced.mp4` con `-c:v copy -c:a aac 192k` (`:239-244`).
7. `--emit-ts` escribe `vo.gen.ts` (`emit_ts`, `:137-151`): `export const VO: VoLine[] = [{ text, start, end, words: [{ w, start, end }, …] }, …]` — **timestamps por palabra, en segundos globales**, no por beat. Ejemplo: `remotion/src/shots/short-1/vo.gen.ts:6-22` (17 líneas, 113 palabras); `ai-1/vo.gen.ts:6-11`.

**Consumo en TSX (`remotion/src/lib/shorts.tsx`)**

- `Captions lines={VO}` (`:65-138`): `chunkLines` parte cada línea en trozos de ≤4 palabras (`:46-60`); el trozo activo se muestra entre `start` y `hold` (= inicio del siguiente o +0,6 s); la palabra activa (`t ∈ [start, end+0.05)`) se pinta en el color de acento y escala +5 % (`:113-128`). `timeWords` cae a una **estimación ponderada por longitud** si `words` está vacío (`:27-40`), de ahí que el pipeline funcione también antes de la voz.
- Importante: **solo las captions consumen `vo.gen.ts`**. Las cues visuales están escritas a mano en constantes del TSX: `Short1Chess.tsx:52-67` (`MOVES` en frames locales con comentario "local frame = global*30 − 96", `:44-47`), `Vox1Coffee.tsx:37-57` (`CUE` con comentarios `// "Ethiopian" 5.49s`, "RETIMED to gen_voice.py's real word times"), `Short9Chords.tsx:21` / `Short8Phish.tsx:54` / `Short10Fees.tsx:34` / `Short11Map.tsx:36` / `Short12Orbit.tsx:42` (`const F = (s) => Math.round(s * 30)` con segundos literales). El "retime" tras la voz es el agente copiando números de `beats.json` al TSX (lección documentada en `IDEAS.md:83`). Ningún shot importa `beats.json`.
- `Ai1Door.tsx:32-40`: los cortes de clip están en frames fijos "cut on the real VO line starts"; cross-fade de 8 frames (`TAIL`), `LoopSettle` funde al PNG `01-desert-door-frame0.png` en los últimos 10 frames (`:42-71`).
- Los `at_s` de `sfx-plan.json` se derivan del TSX: `at_s = (local_frame + sequence_from)/fps` (`suggest-sfx/SKILL.md:25-28`); `short-9` es el único caso con una fuente única de tiempos (`beats.json.piano.schedule`) usada por TSX y SFX (`IDEAS.md:77`).

---

## (d) SFX y música

**Biblioteca** (`media/library/sfx/`): `palette.json` = 29 recetas (id, categoría función: motion/tension/emphasis/snap/foley/texture/reward/impact, duración, tags, prompt) con `defaults {prompt_influence 0.45, target_lufs −20, ceiling_dbfs −1.5, model eleven_text_to_sound_v2}` (`palette.json:3-8`). `catalog.json` = 33 clips (29 generados + 4 acordes `piano-*` de `gen_chords.py`) con `duration_s, peak_dbfs, loudness_lufs, source, model, license, prompt, used_in`. `used_in` registra proyectos **que no están en el repo**: `ch-3-honeypot`, `ch-4-code-driven-logos`, `ch-5-three-skills` (`catalog.json:27,29,37` etc.).

**`tools/gen_sfx.py`**: para cada receta sin mp3 llama `POST https://api.elevenlabs.io/v1/sound-generation` `{text, duration_seconds, prompt_influence, model_id}` (`:117-130`); normaliza a −20 LUFS con techo −1,5 dBFS (si `ebur128` gatea un transitorio <1 s, normaliza a pico) (`:99-114`); reescribe el catálogo con `license: "ElevenLabs generated (text-to-sfx); owner: the generating account, commercial use per the account's ElevenLabs plan"` (`:36-37`). Flags `--dry-run --only --force --renorm`.

**`tools/mix_sfx.py`**: resuelve `sfx-plan.json` (`master`, `catalog`, `render {preview,out,end_s,duck}`, `events[{at_s, sfx_id, gain_db, optional, shot, cue, note}]`), imprime la hoja de cues (`--print`), y construye un `filter_complex`: por cue `aformat 48k estéreo, adelay=ms, volume=gain_db` (`:140-145`) → `amix normalize=0` bus SFX → **`sidechaincompress threshold=0.15 ratio=2 attack=5 release=200 makeup=2`** keyed por la voz (`:153-158`) → `amix` con la voz → `alimiter limit=0.97` (`:164`) → `-c:v copy -c:a aac 192k`. Rutas de biblioteca relativas al repo, rutas de proyecto relativas al CWD (`:34-42`, de ahí la regla "run from repo root").

**`tools/gen_music.py`**: `POST https://api.elevenlabs.io/v1/music?output_format=mp3_44100_128` `{prompt, music_length_ms, model_id: music_v2, force_instrumental: true}` (`:118-132`); 6 camas de 57-63 s en `music/palette.json` (ambient-pad, tech-pulse, lofi-warm, cinematic-min, lullaby-tender, docu-pluck); `--length` para regenerar a duración completa. **`tools/mix_music.py`**: `-stream_loop -1` de la cama, `highpass 90 Hz`, `bed_gain −7 dB`, `sidechaincompress threshold=0.03 ratio=max(2, duck/3) attack=15 release=450`, fades 1,5 s, limiter 0,97 (`:84-99`); `--all` genera una audición por cama junto al video base.

**`/suggest-sfx`** (`SKILL.md`): flujo función-primero (motion/tension/emphasis/snap), library-first, "layer the 2-3 hero moments", gate humana dura antes de mezclar, y calibraciones medidas: tabla de ganancias para shorts (whooshes −3, pops 0..+3, stamps 0..+7; `:76-79`), verificación de audibilidad por RMS-diff ≥ +4 dB en ventanas de 0,3 s (`:69-71, :85-87`), gotcha de transitorios (catalogan 3-5 dB más bajos, `:72-75`), prohibición de texturas glitch bajo narración (`:88-91`). Densidad real en los planes: de 8 cues (short-7, blue-man) a 27 (short-6, 21 opcionales).

**`tools/gen_chords.py`**: síntesis aditiva determinista (A4 = 440, 5 armónicos, decaimiento exponencial, 2,6 s) → `loudnorm I=-20 TP=-1.5` → 4 mp3 registrados en el catálogo SFX con `source: "gen_chords.py …"` y `function: "content"` (`:178-186`). Cero costo de API.

---

## (e) Identidad visual: `brand.md` → `brand.ts` → uso real

- `brand.md` define paleta exacta (indigo `#6366F1`, violeta, teal, amarillo `#f5d76e`, rosa `#e8879f`, ink, paper `#fffef7`, escala oscura GitHub) (`brand.md:18-35`), 3 fuentes (Space Grotesk / Inter / JetBrains Mono, `:39-45`), radios/sombras, lenguaje de movimiento (fade+rise 7 frames, spring damping 200, `:56-64`), specs de entrega (1080×1920@30, 38-42 s, captions ~y1500, **bottom 340 px** libre, `:66-71`) y §7 sonido.
- `remotion/src/brand.ts` replica la paleta como `COLORS`, `GRADIENT`, `RADIUS`, `SHADOW`, `EASINGS` (`:5-42`).
- **Quién lo importa realmente**: solo `lib/kit.tsx`, `lib/browser.tsx`, `lib/terminal.tsx`. **Ningún shot** importa `brand.ts`. `lib/shorts.tsx` (el kit que usan los 12 shorts) **hardcodea** su propio look: fondo `#0f1216` + glow `#1d2430` (`ShortsBackdrop`, `:405-419`; ninguno de los dos está en brand), acento por defecto `#f5d76e` (coincide con `warn`), `#e8879f` (= `danger`). Cada shot vuelve a declarar `GOLD/RED/GREEN` (`Short1Chess.tsx:32-35`). El kit vox tiene su propia paleta `VOX` (`collage.tsx:12-21`).
- Consecuencia: la identidad compartida de facto es la **tipografía** (`fonts.ts` lo importan los 14 libs y 4 shots) y el patrón de componentes, no la paleta. `brand.md:10` describe un look "light, airy, whitespace… paper" y los 12 shorts TSX son fondo oscuro.
- `lib/kit.tsx` (341 líneas: `BrandBg`, clon de Claude Code, `VSCodeShell`, `ClaudeChatPanel`, `LevelTitleShot`, `ImageRevealShot`) es **código muerto** en este repo: ningún shot lo usa y referencia `library/logos/vscode.webp` que no existe (`kit.tsx:208`). Procede de las "lectures" del monorepo original (`kit.tsx:1`, "video-1 shots").
- Áreas seguras inconsistentes: `brand.md:69` bottom 340 px; `shorts.tsx:13` `SAFE.bottom = 500` con comentario "captions must sit ABOVE ~y1420" (`:9-12`); y los shots colocan `Captions y=` en 1500 (short-1/2/3/5), 1430 (ai-1), 1400, 1390, 1370, 1330, 1310, 1300, 1270.

---

## (f) Biblioteca reutilizable `remotion/src/lib/`

| Módulo (líneas) | Qué hace |
|---|---|
| `shorts.tsx` (428) | Kit vertical: `SAFE`, `prog`, tipos `VoLine/TimedWord`, `timeWords`, `chunkLines`, `Captions` (palabra activa), `ProgressBar`, `Kicker`, `BigTitle` (prop `warm` para frame 0), `Stamp`, `PauseCard` (anillo cuenta atrás), `StatChip`, `ShortsBackdrop`, `SafeAreaGuides`. |
| `collage.tsx` (455) | Motor Vox: `CollageBoard` (cámara por keyframes + contexto de paralaje), `Layer` (entradas pop/place/slide/rise/fade/wipe + deriva idle), `Cutout` (borde sticker + sombra), `ArchivalPhoto` (sepia, cinta, pie), `PaperBG`, `Grain` (feTurbulence), `LabelChip`, `SerifStatement` (palabras que suben + barrido marcador, `backing`), `RubberStamp`, `SketchArrow` (evolvePath, punta rotada, punteado por máscara). |
| `chess.tsx` (277) | Tablero SVG: `fenBoard`, `sqCenter`, `ChessBoard` con `moves[]` scriptados (from/to/at/dur/restore), highlights, flechas; piezas desde `staticFile('library/chess/<code>.svg')` (`:213`) — **carpeta ausente**. |
| `math.tsx` (267) | `DigitTile` (dígito con rodado de acarreo), `EqRow`, `TimesElevenDemo` (coreografía del truco ×11 por cues). |
| `algo.tsx` (165) | `seededShuffle` (LCG), `bubbleSteps`/`quickSteps` instrumentados (cada op real), `raceState`, `BarPanel`. |
| `prob.tsx` (327) | `mulberry32`, `montyTrials` (sim determinista), `Door`, `ProbChip`, `Brace`, `TallyGrid`, `BigPct`, `usePulse`. |
| `sheet.tsx` (458) | Clon Excel/Sheets temable: `SheetGrid`, `FormulaBar`, `KeyCombo`, `flashFillCol` (inferencia real de patrón). |
| `piano.tsx` (217) | `toMidi/toHz` (misma temperación que `gen_chords.py`), `Keyboard`, `Lit`, `ChordChip`, `SongStamp`, `strike`. |
| `chart.tsx` (514) | `contribSeries` (anualidad mensual recomputada en render), `slicePts`, escala datos→px, curvas, gap sombreado, `Ticker`, `ShareBar`. |
| `map.tsx` (283) | Mercator real (`mercY`, `makeMapScale`), transporte de país con corrección cos(φ)/cos(φ′), área por shoelace. |
| `geo/world.ts` (188) | Contornos Natural Earth 110m (dominio público) autogenerados; `WORLD`, `byName`, `AFRICA`. |
| `orbit.tsx` (608) | Constantes SI, `gAt/vCirc/vEsc/period/sagitta`, integrador velocity-Verlet, globo ortográfico sobre `world.ts`. |
| `story.tsx` (59) | `KenBurnsImage` (6 presets de movimiento, escala ≥1,12) y `StoryVignette` para shorts de stills IA. |
| `terminal.tsx` (124) | `TerminalWindow`/`TermLine` oscura con tipeo y colores por tipo; usa `brand.ts`. |
| `browser.tsx` (114) | `WebBrowserFrame` (chrome con pestaña/URL bar, `uiScale`, URL como ReactNode), `CHROME`. |
| `kit.tsx` (341) | Heredado de "lectures": clones de Claude Code / VS Code, title cards; no lo usa ningún shot. |

---

## (g) Revisión visual: cómo "ve" el agente

- `remotion/scripts/frames.mjs` (37 líneas): `bundle()` una vez con `publicDir ../media` (`:28`), `selectComposition`, y por cada frame pedido `renderStill` PNG a `--scale` (0,5 por defecto) en `out/qa/<Id>-f<NNNN>.png` (`:31-35`). No corre `gen-registry` (`SKILL make-short:72`).
- `remotion/scripts/render-all.mjs` (59 líneas): recorre `src/shots.manifest.json`; `renderMedia` h264 `crf 18` `yuv420p` jpeg, o ProRes 4444 con alfa si `transparent` (`:43-51`); `--still` renderiza el frame al 60 % de la duración (`:38`). **Escala por defecto 2** ("author 1080p → 4K output… composite over the 4K master", `:6, :17`): herencia del monorepo; los skills pasan `--scale=1`.
- `remotion/scripts/gen-registry.mjs` (83 líneas): recorre `src/shots/**/*.tsx`, **extrae `compositionConfig` por regex** (no importa el módulo; `:34-50`), escribe `registry.gen.tsx` y `shots.manifest.json`; `--type=` filtra por prefijo de carpeta (`video-`→channel-longs, `short-`→faceless, `ch-`/`cover`→channel, `bwa-`/`ebq`→lectures; `:15-21`) — rastro del monorepo. `Root.tsx` monta una `<Composition>` por entrada.
- El agente "ve" leyendo los PNG con su herramienta de lectura de imágenes (Claude Code multimodal): los skills dicen "READ every PNG (phone scale)" con una checklist en prosa (`make-short:75-77`, `make-vox:83-85`, `vidtsx:257-266`). No hay comparaciones automáticas, diff de frames, OCR ni umbrales; el único check numérico es el de audio (RMS-diff). Para clips IA se piden tiras inicio/medio/fin y "side-by-side" último frame vs frame 0 (`make-ai-short:69-71`).
- Referencias rotas que el QA visual habría detectado en un render limpio: `lib/chess.tsx:213` carga `library/chess/<code>.svg` y `media/library/` solo contiene `sfx/ music/ logos/` → **Short1Chess renderiza sin piezas** desde este repo (a menos que el usuario aporte los SVG cburnett citados en `short-1-chess/script.md:36-37`).

---

## (h) Persistencia entre videos

| Artefacto | Dónde | Quién lo escribe |
|---|---|---|
| Banco de ideas + lecciones por short (retime, bugs, series semilla) | `IDEAS.md` (170 líneas; cola de 12 + "next slate" de 8 motores nuevos) | agente al cerrar cada short (`make-short:127`) |
| Costos/modelos del track generativo, registro del bakeoff, slate por riesgo | `ai-shorts/IDEAS.md` | agente |
| Personaje bloqueado | `ai-shorts/blue-man/character.json` + `character.png` | una vez; "never re-derived" |
| Biblioteca SFX/música (recetas, clips normalizados, `used_in`, licencia) | `media/library/{sfx,music}/{palette,catalog}.json` + `clips/` | `gen_sfx.py`, `gen_music.py`, `gen_chords.py`; `used_in` a mano |
| Media por video (clips fal, capas, stills) + sidecars de generación | `media/projects/<proj>/`, `ai-shorts/*/shots/*.json`, `shorts/short-7-kids/images/*.json` | `gen_clip.py`, `gen_image.py`, `bakeoff_clip.py` |
| Contrato con tiempos reales | `*/beats.json` (sobrescrito con `words[]`, `voiceStatus`) y `remotion/src/shots/*/vo.gen.ts` | `gen_voice.py` |
| Registro de composiciones | `remotion/src/registry.gen.tsx`, `shots.manifest.json` | `npm run gen` |
| Hojas de cues | `*/sfx-plan.json` | agente |
| **No persiste** | `*/voice/`, `*/output/`, `remotion/out/`, `ai-shorts/*/shots/*.mp4`, `bakeoff/*.mp4` (incl. `grid.mp4`) | `.gitignore:14-24` |

Todo el "estado" son archivos de texto en git; no hay base de datos, ni índice de videos publicados (README: "links to published versions will be added", `:55-56`), ni métricas.

---

## (i) Scripts Python (`tools/`)

| Script (líneas) | Propósito | API / endpoint exacto | Parámetros clave | Costo mencionado |
|---|---|---|---|---|
| `gen_voice.py` (248) | TTS por línea con timestamps, ajuste de tempo, pista única, escribe `beats.json` + `vo.gen.ts` | ElevenLabs `POST /v1/text-to-speech/{voice}/with-timestamps` (`:91-93`), fallback sin timestamps | `--beats --voice (def. TX3LPaxmHKxFdv7VOQHJ Liam) --model (def. eleven_multilingual_v2) --emit-ts --mux --force --dry-run`; `MAX_ATEMPO 1.3`; `loudnorm I=-16` | "cached by text-hash: rewriting one line only re-bills that line" |
| `gen_sfx.py` (240) | Genera recetas faltantes de `palette.json`, normaliza, escribe catálogo | ElevenLabs `POST /v1/sound-generation`, `model_id eleven_text_to_sound_v2` | `--dry-run --only --force --renorm`; `prompt_influence 0.45`, −20 LUFS/−1,5 dBFS | "never re-billed unless --force" |
| `gen_music.py` (247) | Camas instrumentales de `music/palette.json` | ElevenLabs `POST /v1/music?output_format=mp3_44100_128`, `model_id music_v2`, `force_instrumental` | `--only --length <ms> --force --dry-run --renorm` | ídem |
| `gen_chords.py` (199) | Acordes sintetizados exactos (I, V, vi, IV en C) → catálogo SFX | ninguna (stdlib `wave/math/array` + ffmpeg loudnorm) | `--force --only --dry-run`; `DUR 2.6` | "zero API cost" |
| `mix_sfx.py` (178) | Mezcla de audición: cues + duck + limiter sobre el preview | ffmpeg `adelay/volume/amix/sidechaincompress/alimiter` | `<plan> --print --no-optional --no-duck --end --out --preview` | — |
| `mix_music.py` (167) | Cama en loop, HPF 90 Hz, duck fuerte, fades | ffmpeg | `--bed <id> | --all --base --bed-gain −7 --duck 9 --fade 1.5 --end --print` | — |
| `gen_image.py` (153) | Stills con refs opcionales + sidecar | Google **`google-genai` SDK**, `client.models.generate_content` con `ImageConfig(aspect_ratio, image_size)`; presets `pro→gemini-3-pro-image`, `fast→gemini-3.1-flash-image` (def.), `lite→gemini-3.1-flash-lite-image` (`:31-36`) | `--prompt|--prompt-file --model --aspect (9:16) --size (2K) --seed --ref (repetible) --out --dry-run` | no cuantificado ("cheaper/cheapest" relativo) |
| `gen_clip.py` (162) | Un clip de video vía cola fal, sidecar reproducible | `POST https://queue.fal.run/<model>` + polling `status_url` cada 5 s (`:121-141`); `DEFAULT_MODEL fal-ai/veo3.1/fast` (`:35`) | `--model --prompt --aspect (9:16) --set k=v (repetible, JSON) --timeout 900 --out --dry-run` | "Costs are per-model on fal's pricing page — check before generating; state the cost" |
| `bakeoff_clip.py` (439) | Mismo prompt+ref a N modelos en paralelo (threads), grid etiquetado con costo | fal cola; `rest.fal.ai/storage/upload/initiate?storage_type=fal-cdn-v3` (`:60`); `api.fal.ai/v1/models/usage` (403 sin clave admin) | `--models seedance,kling,veo-lite[,veo-fast,wan] --duration 5 --resolution 1080p --ref|--image-url --set [model:]k=v --dry-run` | Registro de costos derivados (`:38-43`): seedance 5 s $0,29 · kling 5 s $0,35 · veo-lite 4 s $0,20 · veo-fast 4 s $0,40 · wan 5 s $0,75; fórmula Seedance `h·w·24·dur/1024` tokens × $1,2/1M |
| `cutout.py` (143) | Fondo blanco → PNG transparente (die-cut), borde sticker opcional | `rembg` (u2net) o white-key numpy/PIL | `in out --method auto|rembg|key --tol 34 --soft 26 --feather 1 --border 0 --pad 16 --no-trim` | — |
| `capture_web.py` (223) | Screenshots de estados de una web o de VS Code `serve-web` según un spec JSON | Playwright Chromium; `code serve-web` | `--spec <json> --headed --keep-server` | — (hereda rutas `remotion/public/bwa-1/…`, `taskkill` Windows) |

Todos los scripts leen `.env` en la raíz con un parser propio (`load_env`) y usan `urllib` (sin `requests`).

---

## (j) Bakeoff de modelos de video (`ai-shorts/blue-man/bakeoff/`)

- Entrada única: prompt del paseo por el desierto + `shot-door.png` (2K, 9:16, `gemini-3-pro-image` con ref `character.png`; `shot-door.json`). 1080p, audio off, 2026-07-14 (`bakeoff.json`).

| Panel | Endpoint fal | Duración | Costo derivado | Tiempo | Facturado |
|---|---|---|---|---|---|
| seedance | `fal-ai/bytedance/seedance/v1.5/pro/image-to-video` | 5 s | $0,2916 | 87,5 s | `null` |
| kling | `fal-ai/kling-video/v2.5-turbo/pro/image-to-video` | 5 s | $0,35 | 83,8 s | `null` |
| veo-lite | `fal-ai/veo3.1/lite/image-to-video` | 4 s | $0,20 | 92,6 s | `null` |
| veo-fast (añadido 6 min después) | `fal-ai/veo3.1/fast/image-to-video` | 4 s | $0,40 | 92,0 s | `null` |

Total derivado $1,24; `billed_cost_usd` siempre `null` porque el endpoint de uso necesita clave admin ("panels say est", `IDEAS.md:108-109`). Wan 2.5 **no se ejecutó** (quedó "one `--models` flag away").

- **Conclusiones escritas** (`ai-shorts/IDEAS.md:97-110`): Wan 2.5 es por tramo de resolución ($0,05/0,10/0,15 por s en 480p/720p/1080p), no $0,05 plano; Veo 3.1 Lite existe, es más barato que Seedance 1080p ($0,05/s) con el mismo condicionamiento por frame inicial pero **sin end-frame**; elección "by eye, 2026-07-14, from the 4-panel grid… **Seedance 1.5 Pro** — the default earned it. `end_image_url` loop-pinning is therefore live". No queda escrito ningún criterio cualitativo (qué falló en Kling/Veo visualmente); `grid.mp4` está gitignored, así que la evidencia visual **no está en el repo**; el clip ganador de Seedance se reutilizó como shot 1 del video (`script.md:34-35`).
- Tabla de precios recomputada (`IDEAS.md:53-64`, 40 s sin audio): Seedance 1.5 Pro 720p $0,026/s ($1,04) · Wan 2.5 $0,05 (luego corregido) · **Seedance 1.5 Pro 1080p $0,058/s ($2,33) ← default** · Kling 2.5 Turbo Pro $0,07 ($2,80) · Veo 3.1 Fast 1080p $0,10 ($4,00) · Seedance 1.0 Pro $0,124 ($4,96) · Seedance 2.0 Fast 720p $0,242 ($9,68, "disputed") · Veo 3 $0,40 ($16). Lección registrada: "Do not trust a docs page or a blog for pricing: derive it from the token formula and validate it against the vendor's own worked example" (`:86-87`).
