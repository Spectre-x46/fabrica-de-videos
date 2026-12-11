## Productor audiovisual — suplemento de construcción

| Tarea | Comando |
|---|---|
| Bootstrap offline | `python3 blueprints/fabrica-audiovisual/workspace/fabrica/herramientas/entornos/preparar_productor.py` |
| CLI | `.venv-productor/bin/python -I -m productor --help` |
| Prueba individual | `.venv-productor/bin/python -I -m unittest discover -s fabrica/productor/tests -p test_01_base.py -v` |
| Pruebas productor | `.venv-productor/bin/python -I -m unittest discover -s fabrica/productor/tests -v` |
| Gate final (tras paso 18) | `.venv-productor/bin/python -I fabrica/productor/aceptar.py --final` |
| Lint productor | `.venv-guionista/bin/ruff check --config fabrica/productor/ruff.toml fabrica/productor/productor fabrica/productor/tests fabrica/productor/aceptar.py` |
| Formato productor | `.venv-guionista/bin/ruff format --check --config fabrica/productor/ruff.toml fabrica/productor/productor fabrica/productor/tests fabrica/productor/aceptar.py` |

Arquitectura y plan: `blueprints/fabrica-audiovisual/blueprint.md`; estado: `tasks.json` del mismo bundle.
Productor usa stdlib; CLI→módulos de coordinación→herramientas existentes mediante adaptadores.
No importa el motor guionista ni modifica sus límites. Imports absolutos `productor.*`, resueltos por `.pth`.
Root deriva de `Path(__file__).resolve().parents[3]`; no `sys.path` hacks ni rutas fijas.
Reglas adicionales: `.claude/rules/productor-estado.md`, `productor-pruebas.md`, `productor-medios.md`.
Gates offline; .env no se abre ni se registra. Ninguna llamada pagada ni juicio creativo automático.
No modificar formatos editoriales, no rellenar hechos y no promover estado editorial.
Commits por rutas explícitas; conservar dirty ajeno; nunca borrar medios. Checkpoints `av-step-NN-slug`.

Conservar todas las instrucciones preexistentes. Arquitectura completa: CLAUDE.md raíz.
