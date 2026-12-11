"""Configuración del motor: lee `guionista.toml` con tomllib.

Cambiar el backend o el modelo de una etapa es editar el TOML, nunca el código.
"""

import tomllib
from dataclasses import dataclass
from pathlib import Path

from guionista import RAIZ_REPO, RUTA_CONFIG


class ErrorConfiguracion(Exception):
    """Configuración, plantilla o argumento inválido (exit 2)."""


@dataclass(frozen=True)
class ConfigEtapa:
    backend: str
    modelo: str
    max_tokens: int


@dataclass(frozen=True)
class Config:
    raiz: Path
    dir_cache: Path
    intentos: int
    espera_inicial_s: float
    backends: dict[str, dict]
    etapas: dict[str, ConfigEtapa]
    tolerancia: float
    ruta_casos: Path
    ruta_linea_base: Path

    def etapa(self, nombre: str) -> ConfigEtapa:
        if nombre not in self.etapas:
            raise ErrorConfiguracion(f"etapa desconocida: {nombre}")
        return self.etapas[nombre]

    def backend(self, nombre: str) -> dict:
        if nombre not in self.backends:
            raise ErrorConfiguracion(f"backend desconocido: {nombre}")
        return self.backends[nombre]


def cargar_config(ruta: Path = RUTA_CONFIG, raiz: Path = RAIZ_REPO) -> Config:
    try:
        datos = tomllib.loads(Path(ruta).read_text(encoding="utf-8"))
    except FileNotFoundError as error:
        raise ErrorConfiguracion(f"no existe la configuración {ruta}") from error
    except tomllib.TOMLDecodeError as error:
        raise ErrorConfiguracion(f"{ruta}: TOML inválido: {error}") from error
    try:
        etapas = {
            nombre: ConfigEtapa(
                backend=str(valores["backend"]),
                modelo=str(valores["modelo"]),
                max_tokens=int(valores["max_tokens"]),
            )
            for nombre, valores in datos["etapas"].items()
        }
        return Config(
            raiz=raiz,
            dir_cache=raiz / datos["cache"]["dir"],
            intentos=int(datos["reintentos"]["intentos"]),
            espera_inicial_s=float(datos["reintentos"]["espera_inicial_s"]),
            backends=dict(datos["backends"]),
            etapas=etapas,
            tolerancia=float(datos["evaluacion"]["tolerancia"]),
            ruta_casos=raiz / datos["evaluacion"]["casos"],
            ruta_linea_base=raiz / datos["evaluacion"]["linea_base"],
        )
    except (KeyError, TypeError, ValueError) as error:
        raise ErrorConfiguracion(f"{ruta}: falta o es inválida la clave {error}") from error
