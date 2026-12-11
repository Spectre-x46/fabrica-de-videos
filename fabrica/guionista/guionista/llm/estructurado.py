"""Gateway: caché, reintentos, salida JSON validada y trazas para toda llamada a un LLM."""

import hashlib
import json
import time
from collections.abc import Callable
from datetime import UTC, datetime
from pathlib import Path

from pydantic import BaseModel

from guionista.config import Config, ErrorConfiguracion
from guionista.llm import (
    Backend,
    ErrorDefinitivo,
    ErrorReintentable,
    Peticion,
    Respuesta,
    crear_backend,
)

MODELOS_CLAUDE = {"opus", "sonnet"}


def extraer_json(texto: str) -> dict:
    """Primer objeto JSON del texto, aunque venga rodeado de prosa o de cercos de código."""
    decodificador = json.JSONDecoder()
    for i, caracter in enumerate(texto):
        if caracter != "{":
            continue
        try:
            valor, _ = decodificador.raw_decode(texto, i)
        except json.JSONDecodeError:
            continue
        if isinstance(valor, dict):
            return valor
    raise ValueError("no hay un objeto JSON en la respuesta")


class Gateway:
    def __init__(
        self,
        config: Config,
        *,
        backend_forzado: str | None = None,
        modelo_forzado: str | None = None,
        ruta_trazas: Path | None = None,
        backends: dict[str, Backend] | None = None,
        dormir: Callable[[float], None] = time.sleep,
    ) -> None:
        self.config = config
        self.backend_forzado = backend_forzado
        self.modelo_forzado = modelo_forzado
        self.ruta_trazas = ruta_trazas
        self.ultima_respuesta: Respuesta | None = None
        self._backends: dict[str, Backend] = dict(backends or {})
        self._dormir = dormir

    def _backend(self, nombre: str) -> Backend:
        if nombre not in self._backends:
            self._backends[nombre] = crear_backend(nombre, self.config)
        return self._backends[nombre]

    def resolver(self, etapa: str) -> tuple[Backend, str, int]:
        conf = self.config.etapa(etapa)
        nombre = self.backend_forzado or conf.backend
        if self.modelo_forzado:
            modelo = self.modelo_forzado
        elif nombre != conf.backend:
            modelo = self.config.backend(nombre).get("modelo", conf.modelo)
        else:
            modelo = conf.modelo
        if nombre == "openai-compatible" and modelo in MODELOS_CLAUDE:
            raise ErrorConfiguracion(
                "openai-compatible necesita --modelo o backends.openai-compatible.modelo"
            )
        return self._backend(nombre), modelo, conf.max_tokens

    def completar(
        self,
        etapa: str,
        sistema: str,
        mensaje: str,
        version_prompt: int,
        *,
        usar_cache: bool = True,
        reparacion: bool = False,
    ) -> Respuesta:
        backend, modelo, max_tokens = self.resolver(etapa)
        cachear = usar_cache and backend.nombre != "falso"
        clave = hashlib.sha256(
            json.dumps(
                [backend.nombre, modelo, sistema, mensaje, version_prompt], ensure_ascii=False
            ).encode("utf-8")
        ).hexdigest()
        ruta_cache = self.config.dir_cache / f"{clave}.json"
        if cachear and ruta_cache.is_file():
            respuesta = Respuesta.model_validate_json(ruta_cache.read_text(encoding="utf-8"))
            respuesta.desde_cache = True
        else:
            peticion = Peticion(
                sistema=sistema, mensaje=mensaje, modelo=modelo, max_tokens=max_tokens, etapa=etapa
            )
            respuesta = self._con_reintentos(backend, peticion)
            if cachear:
                ruta_cache.parent.mkdir(parents=True, exist_ok=True)
                ruta_cache.write_text(respuesta.model_dump_json(), encoding="utf-8")
        self.ultima_respuesta = respuesta
        self._trazar(etapa, backend.nombre, respuesta, version_prompt, reparacion)
        return respuesta

    def _con_reintentos(self, backend: Backend, peticion: Peticion) -> Respuesta:
        for n in range(self.config.intentos + 1):
            try:
                return backend.completar(peticion)
            except ErrorReintentable:
                if n == self.config.intentos:
                    raise
                self._dormir(self.config.espera_inicial_s * 2**n)
        raise AssertionError("inalcanzable")

    def _trazar(
        self, etapa: str, backend: str, respuesta: Respuesta, version: int, reparacion: bool
    ) -> None:
        if self.ruta_trazas is None:
            return
        linea = {
            "ts": datetime.now(UTC).isoformat(timespec="seconds"),
            "etapa": etapa,
            "backend": backend,
            "modelo": respuesta.modelo,
            "latencia_s": respuesta.latencia_s,
            "tokens_entrada": respuesta.tokens_entrada,
            "tokens_salida": respuesta.tokens_salida,
            "costo_usd": respuesta.costo_usd,
            "desde_cache": respuesta.desde_cache,
            "version_prompt": version,
            "reparacion": reparacion,
        }
        self.ruta_trazas.parent.mkdir(parents=True, exist_ok=True)
        with self.ruta_trazas.open("a", encoding="utf-8") as archivo:
            archivo.write(json.dumps(linea, ensure_ascii=False) + "\n")

    def pedir[M: BaseModel](
        self,
        etapa: str,
        salida: type[M],
        sistema: str,
        mensaje: str,
        version_prompt: int,
        *,
        usar_cache: bool = True,
    ) -> M:
        respuesta = self.completar(etapa, sistema, mensaje, version_prompt, usar_cache=usar_cache)
        try:
            return salida.model_validate(extraer_json(respuesta.texto))
        except ValueError as error:
            primer_error = error
        mensaje_reparacion = (
            f"{mensaje}\n\nTu respuesta anterior no cumple el esquema.\nError: {primer_error}\n"
            f"Respuesta anterior:\n{respuesta.texto}\nDevuelve SOLO el objeto JSON corregido."
        )
        reparada = self.completar(
            etapa,
            sistema,
            mensaje_reparacion,
            version_prompt,
            usar_cache=usar_cache,
            reparacion=True,
        )
        try:
            return salida.model_validate(extraer_json(reparada.texto))
        except ValueError as error:
            raise ErrorDefinitivo(
                f"{etapa}: la respuesta no cumple el esquema tras una reparación: {error}"
            ) from error
