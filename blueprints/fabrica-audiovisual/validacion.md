# Validación del blueprint audiovisual

21-10-2026 · Resultado: **PASS del plan y de su arranque aislado**.

El validador estático independiente terminó su tercera revisión con **0 BLOCKER, 0 MAJOR y 0 MINOR**, tras 31 barridos. Comprobó estructura, contratos, dependencias entre tareas, paridad entre archivos, verificaciones ejecutables, recuperación y límites brownfield. El bundle conserva sus 18 tareas en `pending`.

## Ejecución comprobada

La prueba de adopción copió el bundle a un repositorio temporal y materializó allí únicamente los cuatro literales del paso1. Creó un HEAD sintético para representar la precondición brownfield; los comandos Git de la tabla se ejecutaron solo en esa copia. El repositorio real ya tiene HEAD y su bootstrap no ejecuta esos comandos.

El bootstrap literal de §10 se ejecutó dos veces con código0. La segunda ejecución conservó los hashes de siete archivos de configuración, instrucciones y manifiestos observados: `bootstrap_idempotent: true`. No se instalaron paquetes; el entorno temporal se creó con stdlib y sin pip. La prueba leyó bytes de la fixture y escribió un informe JSON real con hash SHA256. La copia temporal fue eliminada después.

Los comandos y resultados siguientes se transcriben de `/tmp/smoke-av-result.json`. Todos devolvieron código0:

| Comando exacto | Resultado registrado |
|---|---|
| `git init -q` | Código0; preparación del repositorio temporal exclusivamente. |
| `git -c user.name=Smoke -c user.email=smoke@example.invalid commit -q --allow-empty -m smoke-base` | Código0; preparación del repositorio temporal exclusivamente. |
| `set -euo pipefail ⏎ python3 blueprints/fabrica-audiovisual/workspace/fabrica/herramientas/entornos/preparar_productor.py` | bootstrap_productor_ok |
| `set -euo pipefail ⏎ python3 blueprints/fabrica-audiovisual/workspace/fabrica/herramientas/entornos/preparar_productor.py` | bootstrap_productor_ok |
| `.venv-productor/bin/python -I -m unittest discover -s fabrica/productor/tests -p test_01_base.py -v` | Ran 6 tests in 0.060s; OK |
| `.venv-productor/bin/python -I -m productor --help` | Ayuda CLI con comando preflight; código0. |
| `.venv-productor/bin/python -I -m productor preflight fabrica/productor/fixtures/base.json --salida .cache-productor/preflight-smoke.json` | ok=true; schema_version=1; SHA256 de entrada verificado. |
| `.venv-guionista/bin/ruff check --config fabrica/productor/ruff.toml fabrica/productor/productor fabrica/productor/tests fabrica/herramientas/entornos/preparar_productor.py` | All checks passed! |
| `.venv-guionista/bin/ruff format --check --config fabrica/productor/ruff.toml fabrica/productor/productor fabrica/productor/tests fabrica/herramientas/entornos/preparar_productor.py` | 5 files already formatted |
| `.venv-guionista/bin/python -I -m pytest fabrica/guionista/tests -q` | 125 passed in 4.81s |
| `.venv-guionista/bin/ruff check fabrica/guionista` | All checks passed! |
| `.venv-guionista/bin/ruff format --check fabrica/guionista` | 54 files already formatted |

Salida exacta del primer preflight:
```json
{"inputs": [{"path": "fabrica/productor/fixtures/entrada.txt", "sha256": "af3bf528a3c15a24b7a34abbf366a83707c8d1a1f4dafa7a3392473847a1762c"}], "ok": true, "schema_version": 1}
```

Las seis pruebas del paso1 comprobaron lectura/escritura, entrada faltante con salida previa preservada, rutas sensibles rechazadas, ayuda/uso del CLI, destino protegido y error de escritura con código3 y conservación del informe anterior. Ruff comprobó cinco archivos: cuatro literales y bootstrap. Los gates del guionista existente también quedaron verdes.

## Alcance y límites

Esta validación no ejecutó llamadas a proveedores, no consumió créditos ni utilizó medios privados de Felipe. No instaló la aplicación nueva en el repositorio real ni implementó allí las 18 tareas. No modificó episodios, audio, renders, formatos editoriales ni instrucciones raíz.

El smoke certifica que el arranque documentado funciona en aislamiento. No certifica todavía HyperFrames o browser reales, rendimiento de render, emoción o identidad por escucha, calidad del video002, capacidad semanal, precios/cuotas actuales o licencias. Esas comprobaciones corresponden a la implementación y al checklist de lanzamiento humano definido en el blueprint.

El pin de HyperFrames permanece **UNVERIFIED externamente**: conservar el lock existente y verificarlo antes de una reinstalación futura. No se infiere inexistencia ni se recomienda actualizarlo por esa limitación.

Solo se añadió este informe. `blueprint.md`, `tasks.json`, `epics/` y `workspace/` conservaron sus bytes tras la validación.
