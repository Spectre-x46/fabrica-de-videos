"""Backend para cualquier API compatible con `/chat/completions` (Ollama por defecto)."""

import os
import time

import httpx

from guionista.llm import ErrorDefinitivo, ErrorReintentable, Peticion, Respuesta


def _entero(valor: object) -> int:
    return valor if isinstance(valor, int) else 0


class BackendOpenAICompatible:
    nombre = "openai-compatible"

    def __init__(
        self,
        base_url: str,
        api_key_env: str,
        timeout_s: float,
        transport: httpx.BaseTransport | None = None,
    ) -> None:
        self.url = f"{base_url.rstrip('/')}/chat/completions"
        self.api_key_env = api_key_env
        self.timeout_s = timeout_s
        self.transport = transport

    def completar(self, peticion: Peticion) -> Respuesta:
        cabeceras = {}
        clave = os.environ.get(self.api_key_env)
        if clave:
            cabeceras["Authorization"] = f"Bearer {clave}"
        cuerpo = {
            "model": peticion.modelo,
            "messages": [
                {"role": "system", "content": peticion.sistema},
                {"role": "user", "content": peticion.mensaje},
            ],
            "max_tokens": peticion.max_tokens,
        }
        inicio = time.monotonic()
        try:
            with httpx.Client(timeout=self.timeout_s, transport=self.transport) as cliente:
                respuesta = cliente.post(self.url, json=cuerpo, headers=cabeceras)
        except (httpx.TimeoutException, httpx.TransportError) as error:
            raise ErrorReintentable(f"openai-compatible: {error}") from error
        latencia = time.monotonic() - inicio
        if respuesta.status_code == 429 or respuesta.status_code >= 500:
            raise ErrorReintentable(f"openai-compatible: HTTP {respuesta.status_code}")
        if respuesta.status_code >= 400:
            raise ErrorDefinitivo(
                f"openai-compatible: HTTP {respuesta.status_code}: {respuesta.text[:300]}"
            )
        try:
            datos = respuesta.json()
            texto = datos["choices"][0]["message"]["content"]
        except (ValueError, KeyError, IndexError, TypeError) as error:
            raise ErrorDefinitivo(
                "openai-compatible: respuesta sin choices[0].message.content"
            ) from error
        if not isinstance(texto, str):
            raise ErrorDefinitivo("openai-compatible: el contenido no es texto")
        # Los campos de usage de Ollama no están verificados: se leen a la defensiva.
        uso = datos.get("usage") if isinstance(datos.get("usage"), dict) else {}
        return Respuesta(
            texto=texto,
            modelo=peticion.modelo,
            tokens_entrada=_entero(uso.get("prompt_tokens")),
            tokens_salida=_entero(uso.get("completion_tokens")),
            costo_usd=None,
            latencia_s=round(latencia, 3),
        )
