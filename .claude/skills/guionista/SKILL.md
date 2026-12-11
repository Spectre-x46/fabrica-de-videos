---
name: guionista
description: Escribe o reescribe el guion de un episodio con el motor guionista (la historia completa de una vez, con chequeos y juez de hechos; o biblia y escaleta si se pide un largo) o revisa un guion existente. Úsala cuando Felipe pida un guion nuevo o más profundo, con más tensión, giros, atmósfera, personajes o humor, para un expediente ya investigado, o pida revisar un guion.
---

# Guionista

Convierte un expediente ya investigado (`brief.md` + `fuentes.md`) en un guion con historia, sin
inventar datos y con dirección de locución. No investiga: si faltan afirmaciones, vuelve a la skill
`episodio`. No cambia el estado del episodio más allá de `guion_en_revision`: la escucha de Felipe
decide.

## Cuándo usarla

- El expediente tiene `brief.md` y un `fuentes.md` con la tabla `## Afirmaciones`, y Felipe quiere
  un guion (nuevo o reescrito).
- Felipe pide revisar un guion, aunque esté escrito a mano: usa solo el paso `revisar`.
- **Cortos primero:** con la idea clara, `guionista cortos "$EP"` escribe los tres cortos (30-40 s) en `historia/vN/cortos.md`, antes del largo. Cada uno: choque contra lo que el espectador cree → apuesta → «pero» antes del 40 % → respuesta en el último tercio → remate que retoma la primera frase. Los chequeos C21-C28 rechazan el banner que dice la respuesta, la falta de «pero», la respuesta temprana y dos cortos con la misma respuesta. Felipe lee `cortos.md` antes de gastar voz. Por qué: `investigacion-fabrica-videos/04-narrativa/tension-en-cortos-2026-11-06.md`.

## Pasos

Desde la raíz del repo, con `EP` apuntando al expediente, por ejemplo
`EP=fabrica/episodios/002-poleron-que-no-calienta`.

**Corridas largas:** con `--backend claude-code`, `planear` y `escribir` hacen muchas llamadas a `opus`
y pueden pasar los 10 minutos que permite una llamada de la herramienta Bash. Córrelas **en segundo
plano** (Bash con `run_in_background: true`), espera a que terminen y luego lee `informe-plan.md` o
`informe.md` de `"$EP"/historia/vN/` y el código de salida. Si se cortan, la siguiente corrida crea
`vN+1` y la caché devuelve gratis lo ya obtenido. `validar-entrada`, `revisar --sin-jueces` y
`adoptar` son rápidos y corren en primer plano.

**Camino por defecto: `relato`.** Escribe la historia completa de una sola vez, sin biblia ni escaleta.
Desde el prompt v4 (06-11-2026), primero escribe un **plan de tensión** (`plan.json`):
- la creencia del espectador, dicha como pregunta;
- una escalera de 2-4 intentos que fallan cada vez más hondo;
- preguntas P1… que una escena abre y otra posterior cierra;
- enlaces «pero/por eso» con su hecho, nunca «y además».

Los chequeos C30-C36 lo comprueban. Base: `investigacion-fabrica-videos/04-narrativa/tension-en-largos-2026-11-06.md`. Probado en el ep. 004: Felipe prefirió el v4 al v3 («suena bien»). Vicio conocido: todas las escenas terminan en «¿Y si…?»; varía algunos cierres con un hueco sin pregunta.
Cuesta menos de un dólar valorado y unos minutos.

1. `.venv-guionista/bin/python -I -m guionista validar-entrada "$EP"` — debe salir 0.
2. `.venv-guionista/bin/python -I -m guionista relato "$EP"` — crea `"$EP"/historia/vN/`. Exit 3 significa
   que quedaron errores, en `informe.md`. Lee los C12 con criterio: el juez todavía da falsos positivos
   y las reparaciones pueden aplanar el texto. `duracion_objetivo_segundos` es un tope, no una meta.
3. Léelo tú antes que nadie: ¿lo que queda después de la revelación sigue siendo historia, o una lista de cifras?
4. Lectura en frío (abajo), corrige lo que resista contra `fuentes.md`, y muéstrale `guion-lectura.md` a Felipe.
5. Cuando Felipe apruebe: `adoptar "$EP" vN`, y después la escucha provisional con `direccion-locucion`.

**Camino largo: `planear` + `escribir`,** solo si Felipe pide un video largo con esa estructura. Alargó
la grasa a diez minutos y repitió lo ya dicho (`investigacion-fabrica-videos/04-narrativa/caso-grasa-02-11-2026.md`).

1. `.venv-guionista/bin/python -I -m guionista validar-entrada "$EP"` — debe salir 0. Si sale 2, el
   mensaje dice qué falta; arréglalo en el expediente (skill `episodio`), no en el motor.
2. `.venv-guionista/bin/python -I -m guionista planear "$EP"` — crea `"$EP"/historia/vN/` y lo
   imprime. Con exit 3, lee `informe-plan.md` antes de seguir.
3. Muéstrale a Felipe `biblia.md`, `escaleta.md` y `aperturas.md` de esa versión y pide su visto
   bueno. Si pide cambios de fondo, corre `planear` otra vez (crea vN+1). Un ajuste puntual se hace
   editando `historia/vN/escaleta.json` o `biblia.json` a mano.
4. `.venv-guionista/bin/python -I -m guionista escribir "$EP" --version vN` — escribe `guion.md`,
   `guion-lectura.md`, `guion-locucion.md` e `informe.md` en `historia/vN/`. Exit 3 significa que
   quedaron violaciones: están en `informe.md`.
5. Muéstrale a Felipe `guion-lectura.md` y el resumen de `informe.md` (puntajes, violaciones,
   duración estimada, costo).
6. Cuando Felipe apruebe el texto: `.venv-guionista/bin/python -I -m guionista adoptar "$EP" vN`.
   Respalda el guion anterior y deja `estado: "guion_en_revision"`.
7. Escucha provisional con la skill `direccion-locucion`, usando `"$EP"/locucion/guion-locucion.md`.

Para revisar un guion existente:
`.venv-guionista/bin/python -I -m guionista revisar "$EP/guion.md" --fuentes "$EP/fuentes.md"`
(agrega `--sin-jueces` para una revisión sin LLM y sin costo).

**Antes de esta skill:** `guionista premisas` para elegir qué video merece existir.

**Criterio:** los puntajes y los chequeos en verde no aprueban un guion: el video del árbol pasó todo y no se entendió. C13-C15 (órdenes, anuncios, aclaraciones) son errores; C16-C18 (nombres, cifras, mucha voz por evento visual) solo avisan. En `relato`, además, C19 avisa de una apertura sin «tú» o sin pregunta, y C20 es error si pasa del tope de duración. Estos chequeos limpian vicios conocidos; aún no está demostrado que elijan mejores videos. Comprueba tú primero que haya alguien a quien seguir, que se relate seguido y que la voz no diga aclaraciones (`.claude/skills/episodio/references/narrativa.md`, «Lo primero»), y muestra el texto antes de generar voz.

**Lectura en frío, después de los chequeos y antes de mostrárselo a Felipe:** pasa el texto, a ciegas y junto con versiones anteriores si las hay, por `fabrica/herramientas/chatgpt_consultar.cjs` con GPT-6 y con GPT-5.6 Sol en high, con el contexto completo en un solo mensaje. Pide: dónde se pierde alguien sin conocimientos, dónde lo dejaría y por qué (cita literal), si es historia, conversación o clase, y cambios de frase de antes y después. Corrige lo que resista una revisión contra `fuentes.md`. No sirve para aprobar: en la prueba del 02-11-2026 los dos dejaron último el guion del árbol, pero también bajaron al polerón que Felipe aprobó, y no coincidieron en cuál producir (`investigacion-fabrica-videos/05-tecnologia/calibracion-gemini-2026-11-02/comparacion-guiones/`). No oye la voz: eso lo revisa Felipe.

## Verify

```bash
.venv-guionista/bin/python -I -m guionista diagnostico --backend claude-code   # expect: «diagnostico: ok», exit 0
.venv-guionista/bin/python -I -m guionista validar-entrada "$EP"               # expect: exit 0
```

## No hagas

- Editar `fuentes.md` para que un guion pase: un dato sin afirmación se quita del guion.
- Subir el estado del episodio más allá de `guion_en_revision`.
- Correr `planear` o `escribir` con `--backend falso` sobre un expediente real: es solo para pruebas.
- Copiar `historia/vN/` al expediente a mano: eso es `adoptar`, que respalda y actualiza `episodio.json`.
