---
description: Convenciones del código del motor guionista
paths:
  - "fabrica/guionista/guionista/**"
  - "fabrica/guionista/guionista.toml"
---

# Motor del guionista

- `guionista/llm/` es el único lugar que llama a `subprocess` o `httpx`. Las etapas piden con
  `Gateway.pedir(etapa, Modelo, sistema, mensaje, version_prompt)`; nunca llaman a un backend directo.
- Ninguna ruta absoluta fija: todo deriva de `guionista.RAIZ_REPO`, calculada desde `__file__`.
- Cada prompt vive en `guionista/prompts/<nombre>.md`, con `version: N` en la primera línea y las
  secciones `# sistema` y `# mensaje`. Si cambias su texto, sube N en el mismo commit: la versión
  entra en la clave de caché y en las trazas.
- Las variables de un prompt van como `{{nombre}}`; `plantillas.Plantilla.render` falla si falta una.
- `narrativa.md` de la skill episodio se lee en tiempo de ejecución (`guionista.RUTA_NARRATIVA`);
  nunca se copia dentro de un prompt.
- Modelos: alias de Claude Code (`opus`, `sonnet`) en `guionista.toml`; nunca IDs completos en código.
- `claude -p` corre con cwd en un directorio temporal vacío, prompt por stdin, `--tools ""`,
  `--disallowedTools "mcp__*"`, `--max-turns 1`, `--no-session-persistence`. Nunca `--bare`.
- Plantilla y etapa no siempre se llaman igual: los archivos usan guion y las etapas guion bajo.
  `juez-seleccion` → `juez_seleccion`, `juez-rubrica` → `juez_rubrica`, `juez-hechos` → `juez_hechos`,
  `reparar` → `reparar_escaleta`/`reparar_ficha`/`reparar_escena`/`reparar_bloque`; las demás, igual.
- Chequeos: `chequeos/plan.py`, cada función `c0x_*`/`c1x_*` de `chequeos/guion.py` e
  `informe_revision` son puros (sin I/O ni LLM); pueden importar `modelos`, `parser`
  (`c06_locucion` usa `parsear_locucion`) y `chequeos` (`informe_revision` usa `tabla_markdown`). La
  única excepción es `chequeos/guion.py::revisar_archivo`, que lee el guion, `fuentes.md` y sus archivos
  hermanos e importa además `expediente`; nunca llama a un LLM ni escribe archivos.
- `etapas/escritura.py` orquesta `escribir` y por eso puede importar `render`, `jueces`, `reparacion`
  e `intenciones`; las demás etapas no.
- El motor escribe solo en `<episodio>/historia/vN/`; solo `adoptar` toca el expediente, y respalda.
- Errores tipados: `ErrorExpediente`, `ErrorConfiguracion`, `ErrorAdopcion` → exit 2; `ErrorLLM` →
  exit 4; violaciones con severidad `error` → exit 3; regresión de `evaluar`, o `diagnostico` con
  `ok=false` → exit 1.
- No importes `fabrica/herramientas/voz_dirigida.py` (importa numpy): las intenciones se leen con `ast`.
- Máximo ~300 líneas por módulo. Identificadores en español.
