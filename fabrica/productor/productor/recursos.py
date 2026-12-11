"""Inventario verificable y publicación recuperable de proyectos de escena."""

from contextlib import contextmanager
import hashlib
import json
import os
from pathlib import Path
import shutil
import tempfile
import uuid


class ErrorRecursos(ValueError):
    def __init__(self, codigo, ruta, salida=3):
        super().__init__(codigo)
        self.codigo, self.ruta, self.salida = codigo, str(ruta), salida


def inventariar(produccion, recursos, componentes, gsap):
    produccion, componentes, gsap = map(Path, (produccion, componentes, gsap))
    if not isinstance(recursos, dict):
        raise ErrorRecursos("inventario_invalido", produccion, 2)
    comunes = {}
    for origen in (componentes / "recursos").rglob("*"):
        if origen.is_file():
            if not origen.resolve().is_relative_to(componentes.resolve()):
                raise ErrorRecursos("recurso_externo", origen, 2)
            comunes[origen.relative_to(componentes / "recursos").as_posix()] = origen
    reservados = {"index.html", "escena-meta.json", "recursos-manifiesto.json", "gsap.min.js"}
    if reservados.intersection(comunes):
        raise ErrorRecursos("colision_componentes", componentes, 2)
    copias = dict(comunes)
    for publicado, relativo in recursos.items():
        if not isinstance(publicado, str) or not isinstance(relativo, str):
            raise ErrorRecursos("ruta_invalida", produccion, 2)
        destino, origen = Path(publicado), (produccion / relativo).resolve()
        if (
            not publicado
            or destino.is_absolute()
            or ".." in destino.parts
            or destino.as_posix() in reservados
            or destino.as_posix() in copias
            or Path(relativo).is_absolute()
            or ".." in Path(relativo).parts
            or not origen.is_relative_to(produccion.resolve())
            or any(p.startswith(".env") for p in origen.parts)
        ):
            raise ErrorRecursos("ruta_o_colision", publicado, 2)
        copias[destino.as_posix()] = origen
    nombres = [Path(p) for p in copias]
    for i, nombre in enumerate(nombres):
        if any(nombre.is_relative_to(otro) or otro.is_relative_to(nombre) for otro in nombres[:i]):
            raise ErrorRecursos("colision", nombre, 2)
    for origen in [*copias.values(), gsap, componentes / "base.css", componentes / "base.js"]:
        if not origen.is_file():
            raise ErrorRecursos("recurso_faltante", origen)
    copias["gsap.min.js"] = gsap
    return copias


@contextmanager
def escena_temporal(salida, origenes):
    salida = Path(salida).resolve()
    if any(Path(origen).resolve().is_relative_to(salida) for origen in origenes):
        raise ErrorRecursos("destino_contiene_entradas", salida, 2)
    if salida.exists() and not salida.is_dir():
        raise ErrorRecursos("destino_no_directorio", salida, 2)
    salida.parent.mkdir(parents=True, exist_ok=True)
    temporal = Path(tempfile.mkdtemp(prefix="." + salida.name + "-", dir=salida.parent))
    respaldo = None
    try:
        yield str(temporal)
        archivos = []
        for archivo in sorted(temporal.rglob("*")):
            if archivo.is_file():
                archivos.append(
                    dict(
                        path=archivo.relative_to(temporal).as_posix(),
                        sha256=hashlib.sha256(archivo.read_bytes()).hexdigest(),
                    )
                )
        (temporal / "recursos-manifiesto.json").write_text(
            json.dumps(dict(schema_version=1, archivos=archivos), ensure_ascii=False, indent=2)
            + "\n"
        )
        if salida.exists():
            respaldo = salida.with_name(salida.name + ".anterior-" + uuid.uuid4().hex)
            os.replace(salida, respaldo)
        try:
            os.replace(temporal, salida)
        except OSError:
            if respaldo is not None:
                os.replace(respaldo, salida)
            raise
    finally:
        if temporal.exists():
            shutil.rmtree(temporal)
