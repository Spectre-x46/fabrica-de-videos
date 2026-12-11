---
name: guionista
description: Escribe o reescribe el guion de un episodio con el motor guionista (biblia, hitos, escaleta, variantes, escritura escena a escena, chequeos y jueces) o revisa un guion existente. Úsala cuando Felipe pida un guion nuevo o más profundo, con más tensión, giros, atmósfera, personajes o humor, para un expediente ya investigado, o pida revisar un guion.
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

## Pasos

Desde la raíz del repo, con `EP` apuntando al expediente, por ejemplo
`EP=fabrica/episodios/002-poleron-que-no-calienta`.

**Corridas largas:** con `--backend claude-code`, `planear` y `escribir` hacen muchas llamadas a `opus`
y pueden pasar los 10 minutos que permite una llamada de la herramienta Bash. Córrelas **en segundo
plano** (Bash con `run_in_background: true`), espera a que terminen y luego lee `informe-plan.md` o
`informe.md` de `"$EP"/historia/vN/` y el código de salida. Si se cortan, la siguiente corrida crea
`vN+1` y la caché devuelve gratis lo ya obtenido. `validar-entrada`, `revisar --sin-jueces` y
`adoptar` son rápidos y corren en primer plano.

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
