"""Vocabulario de intenciones de la locución, leído de `voz_dirigida.py` con `ast`.

Nunca se importa ese módulo: arrastraría numpy al entorno del guionista.
"""

import ast
from pathlib import Path

from guionista import RUTA_VOZ_DIRIGIDA
from guionista.config import ErrorConfiguracion


def leer_intenciones(ruta: Path = RUTA_VOZ_DIRIGIDA) -> frozenset[str]:
    try:
        arbol = ast.parse(Path(ruta).read_text(encoding="utf-8"), filename=str(ruta))
    except (OSError, SyntaxError) as error:
        raise ErrorConfiguracion(f"no se pudo leer {ruta}: {error}") from error
    for nodo in arbol.body:
        if isinstance(nodo, ast.Assign):
            objetivos, valor = nodo.targets, nodo.value
        elif isinstance(nodo, ast.AnnAssign) and nodo.value is not None:
            objetivos, valor = [nodo.target], nodo.value
        else:
            continue
        nombrada = any(isinstance(t, ast.Name) and t.id == "INTENCIONES" for t in objetivos)
        if nombrada and isinstance(valor, ast.Dict):
            return frozenset(
                clave.value
                for clave in valor.keys
                if isinstance(clave, ast.Constant) and isinstance(clave.value, str)
            )
    raise ErrorConfiguracion(f"no se encontró INTENCIONES en {ruta}")
