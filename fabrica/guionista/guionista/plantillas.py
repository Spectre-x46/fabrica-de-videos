"""Prompts versionados: `prompts/<nombre>.md` con `version: N`, `# sistema` y `# mensaje`."""

import json
import re
from dataclasses import dataclass
from pathlib import Path

from pydantic import BaseModel

from guionista.config import ErrorConfiguracion

DIR_PROMPTS = Path(__file__).parent / "prompts"
PATRON_VARIABLE = re.compile(r"\{\{([a-z_]+)\}\}")
PATRON_VERSION = re.compile(r"^version: (\d+)$")


@dataclass(frozen=True)
class Plantilla:
    nombre: str
    version: int
    sistema: str
    mensaje: str

    def variables(self) -> set[str]:
        return set(PATRON_VARIABLE.findall(self.sistema)) | set(
            PATRON_VARIABLE.findall(self.mensaje)
        )

    def render(self, **valores: object) -> tuple[str, str]:
        faltan = sorted(self.variables() - valores.keys())
        if faltan:
            raise ErrorConfiguracion(
                f"plantilla {self.nombre}: faltan variables: {', '.join(faltan)}"
            )

        def sustituir(texto: str) -> str:
            return PATRON_VARIABLE.sub(lambda m: str(valores[m.group(1)]), texto)

        return sustituir(self.sistema), sustituir(self.mensaje)


def cargar_plantilla(nombre: str, dir_prompts: Path = DIR_PROMPTS) -> Plantilla:
    ruta = dir_prompts / f"{nombre}.md"
    try:
        lineas = ruta.read_text(encoding="utf-8").splitlines()
    except FileNotFoundError as error:
        raise ErrorConfiguracion(f"no existe la plantilla {ruta}") from error
    coincidencia = PATRON_VERSION.match(lineas[0]) if lineas else None
    if coincidencia is None:
        raise ErrorConfiguracion(f"{ruta}: la primera línea debe ser «version: N»")
    try:
        i_sistema = lineas.index("# sistema")
        i_mensaje = lineas.index("# mensaje")
    except ValueError as error:
        raise ErrorConfiguracion(f"{ruta}: faltan las marcas «# sistema» y «# mensaje»") from error
    if not 0 < i_sistema < i_mensaje:
        raise ErrorConfiguracion(f"{ruta}: «# sistema» debe ir antes de «# mensaje»")
    sistema = "\n".join(lineas[i_sistema + 1 : i_mensaje]).strip("\n")
    mensaje = "\n".join(lineas[i_mensaje + 1 :]).strip("\n")
    if not sistema or not mensaje:
        raise ErrorConfiguracion(f"{ruta}: «# sistema» y «# mensaje» no pueden estar vacíos")
    return Plantilla(nombre, int(coincidencia.group(1)), sistema, mensaje)


def esquema_de(modelo: type[BaseModel]) -> str:
    return json.dumps(modelo.model_json_schema(), ensure_ascii=False, indent=1)
