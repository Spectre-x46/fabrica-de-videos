# Fábrica de videos — motor abierto

Motor para producir videos de divulgación de punta a punta: investigación → premisas → guion → locución → producción audiovisual por código. Agnóstico al tema: tú decides qué contar; esto escribe, revisa y produce.

**Navegador requerido para imágenes y lectura en frío.** `fabrica/herramientas/gemini_imagenes.cjs` (imágenes) y `chatgpt_consultar.cjs` (segunda opinión sobre el guion) no usan API: se conectan por Playwright (`connectOverCDP`) a un Chromium ya abierto, con sesión iniciada en Gemini y ChatGPT, en el puerto que te pasen. Ábrelo antes con `chromium --remote-debugging-port=<puerto> --user-data-dir=<perfil>` e inicia sesión una vez. Ver prerrequisitos completos en `README.md`.

## Comandos — guionista

Todos desde la raíz del repo. `EP` es la carpeta de un expediente, por ejemplo
`EP=fabrica/episodios/001-mi-primer-tema`.

| Tarea | Comando |
|---|---|
| Instalar o reparar el entorno | `bash fabrica/herramientas/entornos/instalar_guionista.sh` |
| Versión | `.venv-guionista/bin/python -I -m guionista --version` |
| Contexto de YouTube para una pregunta | `python3 -I fabrica/herramientas/curiosidad_datos.py "<pregunta>" --salida datos.md` |
| Proponer premisas (antes del expediente) | `.venv-guionista/bin/python -I -m guionista premisas "<tema>" --datos datos.md` |
| Leer un video publicado, con márgenes de error | `python3 -I fabrica/herramientas/embudo.py --impresiones N --clics N --inicios N --siguen-30s N` |
| Lectura en frío de un guion (otro modelo vía navegador) | `node fabrica/herramientas/chatgpt_consultar.cjs <puerto-cdp> "<modelo>" prompt.txt salida.md` |
| Validar un expediente | `.venv-guionista/bin/python -I -m guionista validar-entrada "$EP"` |
| Los tres cortos de una idea, antes del largo | `.venv-guionista/bin/python -I -m guionista cortos "$EP"` |
| Escribir la historia de una vez (por defecto) | `.venv-guionista/bin/python -I -m guionista relato "$EP"` |
| La historia con la forma de un video ajeno que funcionó (solo su forma, nunca sus hechos) | `.venv-guionista/bin/python -I -m guionista relato "$EP" --referencia ref.md` |
| Planear un largo (biblia, hitos, escaleta, aperturas) | `.venv-guionista/bin/python -I -m guionista planear "$EP"` |
| Escribir un largo sobre un plan | `.venv-guionista/bin/python -I -m guionista escribir "$EP" --version v1` |
| Revisar cualquier guion | `.venv-guionista/bin/python -I -m guionista revisar "$EP/guion.md" --fuentes "$EP/fuentes.md"` |
| Revisar sin LLM | agrega `--sin-jueces` al comando anterior |
| Pasar una versión al expediente | `.venv-guionista/bin/python -I -m guionista adoptar "$EP" v1` |
| Evaluar contra la línea base | `.venv-guionista/bin/python -I -m guionista evaluar --backend falso` |
| Probar la conexión con Claude Code | `.venv-guionista/bin/python -I -m guionista diagnostico --backend claude-code` |
| Pruebas (todas) | `.venv-guionista/bin/python -I -m pytest fabrica/guionista/tests -q` |
| Lint / formato | `.venv-guionista/bin/ruff check fabrica/guionista` · `.venv-guionista/bin/ruff format fabrica/guionista` |

**Gate:** pruebas + `ruff check` + `ruff format --check` en verde antes de dar por terminado cualquier cambio en `fabrica/guionista/`.

Opciones comunes: `--backend falso|claude-code|openai-compatible` fuerza un backend para todas las etapas; `--modelo` fuerza un modelo; `--config` usa otro `guionista.toml`; `--narrativa` usa otros criterios narrativos.

**Códigos de salida:** 0 bien · 1 regresión en `evaluar`, o `diagnostico` con `ok=false` · 2 entrada o configuración inválida · 3 quedan violaciones con severidad error · 4 falló el backend LLM.

## Stack

Python 3.13 · argparse · pydantic · httpx · tomllib · pytest · ruff · Claude Code (`claude -p`, suscripción).

## Arquitectura (resumen)

`python -I -m guionista relato "$EP"` → investigación de premisas → guion completo en una llamada (plan de tensión → prosa) → chequeos automáticos + juez de hechos → hasta dos reparaciones → se guarda en `"$EP"/historia/vN/`. El flujo largo (`planear` → `escribir`) pasa por biblia, hitos y escaleta antes de escribir. Detalle completo, límites de importación entre módulos y dónde vive cada cosa: ver `fabrica/guionista/` y `blueprints/guionista/blueprint.md`.

## Reglas de código

1. Identificadores, mensajes y documentación en español, como el resto del repo.
2. Ninguna ruta absoluta fija (`/home/...`): todo deriva de `guionista.RAIZ_REPO`.
3. Imports absolutos; el paquete se importa por el `.pth` que escribe el instalador. Nada de `sys.path.append`.
4. Toda salida de un LLM se valida contra un modelo pydantic antes de usarse.
5. Cambiar el texto de un prompt obliga a subir su `version:` en el mismo commit.
6. Máximo ~300 líneas por módulo; si crece, se divide por responsabilidad.
7. Ninguna dependencia nueva sin pin exacto y razón en el commit.

## Entorno

| Variable | Requerida | La usa |
|---|---|---|
| `GUIONISTA_API_KEY` | no — solo con `--backend openai-compatible` contra un proveedor con clave propia | `guionista/llm/openai_compatible.py` |

Con Claude Code (recomendado) usa tu sesión iniciada (`claude` en el PATH); no hay claves en el repo. `.env` nunca se lee salvo que configures ese backend.

## No negociable

1. No inventar datos: toda frase factual se respalda con una fuente; la ficción organiza, no prueba.
2. Prohibido rellenar para alargar.
3. El motor escribe solo en `historia/vN/`; solo `adoptar` toca el expediente, respalda antes.
4. Commits con `git add <rutas explícitas>`: nunca `git add -A` ni `git add .`.
5. Nunca se commitean `.env`, `.venv-*`, caché ni audio o renders.
6. Ninguna tarea se marca terminada con un gate en rojo.
7. **La duración es un tope, no una meta.** Dura lo que la historia pida.
8. **Ningún filtro automático predice qué engancha de verdad.** Los puntajes de jueces o modelos no aprueban nada por sí solos: se descarta temprano y se aprende de lo publicado.

## Productor audiovisual — construcción

| Tarea | Comando |
|---|---|
| Bootstrap offline | `python3 fabrica/herramientas/entornos/preparar_productor.py` |
| CLI | `.venv-productor/bin/python -I -m productor --help` |
| Pruebas | `.venv-productor/bin/python -I -m unittest discover -s fabrica/productor/tests -v` |
| Gate final | `.venv-productor/bin/python -I fabrica/productor/aceptar.py --final` |

Arquitectura y plan: `blueprints/fabrica-audiovisual/blueprint.md`. Productor usa solo stdlib; no importa el motor guionista ni modifica sus límites. Gates offline; ninguna llamada pagada ni juicio creativo automático. No modifica formatos editoriales ni borra medios.
