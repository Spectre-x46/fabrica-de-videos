"""Backends de LLM: el único lugar del motor que habla con un modelo.

Las etapas nunca usan un backend directo: piden por `guionista.llm.estructurado.Gateway`.
"""

import json
from pathlib import Path
from typing import Protocol

from pydantic import BaseModel

from guionista.config import Config, ErrorConfiguracion


class Peticion(BaseModel):
    sistema: str
    mensaje: str
    modelo: str
    max_tokens: int
    etapa: str


class Respuesta(BaseModel):
    texto: str
    modelo: str
    tokens_entrada: int = 0
    tokens_salida: int = 0
    costo_usd: float | None = None
    latencia_s: float = 0.0
    desde_cache: bool = False


class ErrorLLM(Exception):
    """Falló el backend LLM (exit 4)."""


class ErrorReintentable(ErrorLLM):
    """Falla transitoria: el Gateway reintenta."""


class ErrorDefinitivo(ErrorLLM):
    """Falla que no se arregla reintentando."""


class Backend(Protocol):
    nombre: str

    def completar(self, peticion: Peticion) -> Respuesta: ...


class BackendFalso:
    """Respuestas deterministas: la llamada k de una etapa recibe el elemento min(k, n − 1)."""

    nombre = "falso"

    def __init__(self, directorio: Path) -> None:
        self.directorio = directorio
        self.peticiones: list[Peticion] = []
        self._llamadas: dict[str, int] = {}

    def completar(self, peticion: Peticion) -> Respuesta:
        self.peticiones.append(peticion)
        ruta = self.directorio / f"{peticion.etapa}.json"
        if not ruta.is_file():
            raise ErrorDefinitivo(
                f"falso: no hay respuestas para la etapa {peticion.etapa} en {self.directorio}"
            )
        respuestas = json.loads(ruta.read_text(encoding="utf-8"))
        if not isinstance(respuestas, list) or not respuestas:
            raise ErrorDefinitivo(f"falso: {ruta} debe ser un arreglo JSON no vacío")
        k = self._llamadas.get(peticion.etapa, 0)
        self._llamadas[peticion.etapa] = k + 1
        elemento = respuestas[min(k, len(respuestas) - 1)]
        texto = elemento if isinstance(elemento, str) else json.dumps(elemento, ensure_ascii=False)
        return Respuesta(texto=texto, modelo=peticion.modelo)


def crear_backend(nombre: str, config: Config) -> Backend:
    if nombre == "falso":
        return BackendFalso(config.raiz / config.backend("falso")["dir"])
    if nombre == "claude-code":
        from guionista.llm.claude_code import BackendClaudeCode

        datos = config.backend(nombre)
        return BackendClaudeCode(list(datos["comando"]), float(datos["timeout_s"]))
    if nombre == "openai-compatible":
        from guionista.llm.openai_compatible import BackendOpenAICompatible

        datos = config.backend(nombre)
        return BackendOpenAICompatible(
            str(datos["base_url"]), str(datos["api_key_env"]), float(datos["timeout_s"])
        )
    raise ErrorConfiguracion(f"backend desconocido: {nombre}")
