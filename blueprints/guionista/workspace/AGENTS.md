# VideosAutomatizados — instrucciones para agentes

Fábrica de videos de divulgación en español. El motor de guiones vive en `fabrica/guionista/`.

## Comandos (desde la raíz del repo)

| Tarea | Comando |
|---|---|
| Instalar o reparar el entorno | `bash fabrica/herramientas/entornos/instalar_guionista.sh` |
| Pruebas | `.venv-guionista/bin/python -I -m pytest fabrica/guionista/tests -q` |
| Lint | `.venv-guionista/bin/ruff check fabrica/guionista` |
| Formato | `.venv-guionista/bin/ruff format --check fabrica/guionista` |
| Motor | `.venv-guionista/bin/python -I -m guionista --help` |

## No negociable

1. No inventar datos: toda frase factual narrada se respalda con un ID de `fuentes.md`; la ficción organiza, no prueba.
2. Prohibido rellenar para alargar.
3. Los formatos de `guion.md`, `guion-lectura.md`, `locucion/guion-locucion.md` y `episodio.json` no cambian.
4. El motor escribe solo en `historia/vN/`; solo `adoptar` toca el expediente y nunca sube el estado más allá de `guion_en_revision`.
5. Commits con `git add <rutas explícitas>`: nunca `git add -A` ni `git add .`.
6. Nunca se commitean `.env`, `.venv-*`, `.cache-guionista/` ni audio o renders.
7. Ninguna tarea se marca terminada con un gate en rojo.

Arquitectura completa, límites entre capas y reglas por área: `CLAUDE.md` en esta carpeta.
