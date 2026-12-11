"""Backend Claude Code: `claude -p` con la suscripción del usuario, sin herramientas ni sesión."""

import json
import subprocess
import time
from pathlib import Path
from tempfile import TemporaryDirectory

from guionista.llm import ErrorDefinitivo, ErrorReintentable, Peticion, Respuesta


def _entero(valor: object) -> int:
    return valor if isinstance(valor, int) else 0


class BackendClaudeCode:
    nombre = "claude-code"

    def __init__(self, comando: list[str], timeout_s: float) -> None:
        self.comando = list(comando)
        self.timeout_s = timeout_s

    def completar(self, peticion: Peticion) -> Respuesta:
        # Dos temporales: uno para el prompt de sistema y otro vacío como cwd, para que
        # `claude` no cargue el CLAUDE.md del repo en cada llamada.
        with TemporaryDirectory() as dir_sistema, TemporaryDirectory() as vacio:
            ruta_sistema = Path(dir_sistema) / "sistema.md"
            ruta_sistema.write_text(peticion.sistema, encoding="utf-8")
            argv = [
                *self.comando,
                "-p",
                "--output-format",
                "json",
                "--model",
                peticion.modelo,
                "--system-prompt-file",
                str(ruta_sistema),
                "--tools",
                "",
                "--disallowedTools",
                "mcp__*",
                "--max-turns",
                "1",
                "--no-session-persistence",
            ]
            inicio = time.monotonic()
            try:
                proceso = subprocess.run(
                    argv,
                    input=peticion.mensaje,
                    capture_output=True,
                    text=True,
                    cwd=vacio,
                    timeout=self.timeout_s,
                    check=False,
                )
            except FileNotFoundError as error:
                raise ErrorDefinitivo(
                    f"no se encontró el ejecutable {self.comando[0]!r}"
                ) from error
            except subprocess.TimeoutExpired as error:
                raise ErrorReintentable(f"claude no respondió en {self.timeout_s} s") from error
            latencia = time.monotonic() - inicio
        try:
            datos = json.loads(proceso.stdout)
        except json.JSONDecodeError:
            datos = None
        if not isinstance(datos, dict):
            cola = proceso.stderr.strip()[-500:]
            raise ErrorDefinitivo(
                f"claude devolvió algo que no es JSON (exit {proceso.returncode}): {cola}"
            )
        if datos.get("is_error") or datos.get("subtype") != "success":
            raise ErrorReintentable(f"claude: {datos.get('subtype')}")
        if not isinstance(datos.get("result"), str):
            raise ErrorDefinitivo("claude: la respuesta no trae «result»")
        uso = datos.get("usage") if isinstance(datos.get("usage"), dict) else {}
        costo = datos.get("total_cost_usd")
        return Respuesta(
            texto=datos["result"],
            modelo=peticion.modelo,
            tokens_entrada=_entero(uso.get("input_tokens"))
            + _entero(uso.get("cache_creation_input_tokens"))
            + _entero(uso.get("cache_read_input_tokens")),
            tokens_salida=_entero(uso.get("output_tokens")),
            costo_usd=float(costo) if isinstance(costo, int | float) else None,
            latencia_s=round(latencia, 3),
        )
