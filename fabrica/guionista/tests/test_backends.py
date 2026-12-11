"""Paso 4: backends claude-code y openai-compatible y el subcomando diagnostico."""

import json
import os
import sys
from pathlib import Path

import httpx
import pytest

from guionista import RAIZ_REPO, RUTA_CONFIG
from guionista.cli import BACKENDS
from guionista.config import cargar_config
from guionista.llm import ErrorDefinitivo, ErrorReintentable, Peticion
from guionista.llm.claude_code import BackendClaudeCode
from guionista.llm.openai_compatible import BackendOpenAICompatible

# El `claude` falso guarda lo que recibe y responde según GUIONISTA_PRUEBA_MODO.
CLAUDE_FALSO = """\
import json, os, sys
registro = os.environ["GUIONISTA_PRUEBA_REGISTRO"]
argv = sys.argv[1:]
sistema = open(argv[argv.index("--system-prompt-file") + 1], encoding="utf-8").read()
datos = {"argv": argv, "cwd": os.getcwd(), "stdin": sys.stdin.read(), "sistema": sistema,
         "archivos_cwd": os.listdir(os.getcwd())}
open(registro, "w", encoding="utf-8").write(json.dumps(datos))
modo = os.environ.get("GUIONISTA_PRUEBA_MODO", "exito")
if modo == "no-json":
    print("esto no es json")
    sys.stderr.write("fallo raro")
    sys.exit(1)
if modo == "error":
    print(json.dumps({"type": "result", "subtype": "error_during_execution", "is_error": True}))
    sys.exit(0)
print(json.dumps({
    "type": "result", "subtype": "success", "is_error": False, "result": '{"ok": true}',
    "total_cost_usd": 0.0123,
    "usage": {"input_tokens": 10, "cache_creation_input_tokens": 5,
              "cache_read_input_tokens": 2, "output_tokens": 7},
}))
"""


@pytest.fixture
def claude_falso(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> tuple[Path, Path]:
    ejecutable = tmp_path / "claude"
    ejecutable.write_text(f"#!{sys.executable} -I\n{CLAUDE_FALSO}", encoding="utf-8")
    os.chmod(ejecutable, 0o755)
    registro = tmp_path / "registro.json"
    monkeypatch.setenv("GUIONISTA_PRUEBA_REGISTRO", str(registro))
    return ejecutable, registro


def peticion(etapa: str = "diagnostico", modelo: str = "sonnet") -> Peticion:
    return Peticion(sistema="sé breve", mensaje="hola", modelo=modelo, max_tokens=256, etapa=etapa)


def test_claude_code_flags_cwd_y_usage(claude_falso: tuple[Path, Path]) -> None:
    ejecutable, registro = claude_falso
    respuesta = BackendClaudeCode([str(ejecutable)], 30).completar(peticion(modelo="opus"))
    datos = json.loads(registro.read_text(encoding="utf-8"))
    argv = datos["argv"]
    assert argv[0] == "-p"
    assert argv[argv.index("--output-format") + 1] == "json"
    assert argv[argv.index("--model") + 1] == "opus"
    assert argv[argv.index("--tools") + 1] == ""
    assert argv[argv.index("--disallowedTools") + 1] == "mcp__*"
    assert argv[argv.index("--max-turns") + 1] == "1"
    assert "--no-session-persistence" in argv
    assert "--bare" not in argv
    assert datos["sistema"] == "sé breve"
    assert datos["stdin"] == "hola"
    assert Path(datos["cwd"]).resolve() != RAIZ_REPO
    assert datos["archivos_cwd"] == []
    assert respuesta.texto == '{"ok": true}'
    assert respuesta.tokens_entrada == 17
    assert respuesta.tokens_salida == 7
    assert respuesta.costo_usd == pytest.approx(0.0123)


def test_claude_code_errores(
    claude_falso: tuple[Path, Path], monkeypatch: pytest.MonkeyPatch
) -> None:
    ejecutable, _ = claude_falso
    backend = BackendClaudeCode([str(ejecutable)], 30)
    monkeypatch.setenv("GUIONISTA_PRUEBA_MODO", "error")
    with pytest.raises(ErrorReintentable, match="error_during_execution"):
        backend.completar(peticion())
    monkeypatch.setenv("GUIONISTA_PRUEBA_MODO", "no-json")
    with pytest.raises(ErrorDefinitivo, match="no es JSON"):
        backend.completar(peticion())


def test_claude_code_sin_ejecutable(tmp_path: Path) -> None:
    with pytest.raises(ErrorDefinitivo):
        BackendClaudeCode([str(tmp_path / "no-existe")], 30).completar(peticion())


def test_nombres_de_backends_coinciden_con_la_config() -> None:
    assert (
        set(BACKENDS)
        == set(cargar_config().backends)
        == {
            "falso",
            "claude-code",
            "openai-compatible",
        }
    )


def transporte(estado: int, recibidas: list[httpx.Request]) -> httpx.MockTransport:
    def responder(solicitud: httpx.Request) -> httpx.Response:
        recibidas.append(solicitud)
        if estado != 200:
            return httpx.Response(estado, text="mal")
        return httpx.Response(
            200,
            json={
                "choices": [{"message": {"content": '{"ok": true}'}}],
                "usage": {"prompt_tokens": 3, "completion_tokens": 4},
            },
        )

    return httpx.MockTransport(responder)


def test_openai_compatible_200_con_y_sin_clave(monkeypatch: pytest.MonkeyPatch) -> None:
    recibidas: list[httpx.Request] = []
    backend = BackendOpenAICompatible(
        "http://local/v1/", "GUIONISTA_CLAVE_PRUEBA", 10, transporte(200, recibidas)
    )
    monkeypatch.delenv("GUIONISTA_CLAVE_PRUEBA", raising=False)
    respuesta = backend.completar(peticion(modelo="llama"))
    assert respuesta.texto == '{"ok": true}'
    assert respuesta.tokens_entrada == 3 and respuesta.tokens_salida == 4
    assert respuesta.costo_usd is None
    assert str(recibidas[0].url) == "http://local/v1/chat/completions"
    assert "authorization" not in recibidas[0].headers
    cuerpo = json.loads(recibidas[0].content)
    assert cuerpo["model"] == "llama"
    assert cuerpo["max_tokens"] == 256
    assert [m["role"] for m in cuerpo["messages"]] == ["system", "user"]

    monkeypatch.setenv("GUIONISTA_CLAVE_PRUEBA", "secreta")
    backend.completar(peticion(modelo="llama"))
    assert recibidas[1].headers["authorization"] == "Bearer secreta"


def test_openai_compatible_errores() -> None:
    with pytest.raises(ErrorReintentable):
        BackendOpenAICompatible("http://local/v1", "X", 10, transporte(429, [])).completar(
            peticion()
        )
    with pytest.raises(ErrorReintentable):
        BackendOpenAICompatible("http://local/v1", "X", 10, transporte(503, [])).completar(
            peticion()
        )
    with pytest.raises(ErrorDefinitivo):
        BackendOpenAICompatible("http://local/v1", "X", 10, transporte(400, [])).completar(
            peticion()
        )


def test_diagnostico_falso_por_cli(correr_cli) -> None:
    resultado = correr_cli("diagnostico", "--backend", "falso")
    assert resultado.returncode == 0, resultado.stderr
    assert resultado.stdout.startswith("diagnostico: ok")


def test_diagnostico_error_llm_sale_4(
    correr_cli, claude_falso: tuple[Path, Path], tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    ejecutable, _ = claude_falso
    texto = RUTA_CONFIG.read_text(encoding="utf-8")
    texto = texto.replace('comando = ["claude"]', f"comando = [{json.dumps(str(ejecutable))}]")
    texto = texto.replace("espera_inicial_s = 2.0", "espera_inicial_s = 0.0")
    config = tmp_path / "guionista.toml"
    config.write_text(texto, encoding="utf-8")
    monkeypatch.setenv("GUIONISTA_PRUEBA_MODO", "error")
    resultado = correr_cli("diagnostico", "--config", config)
    assert resultado.returncode == 4
    assert resultado.stderr.startswith("error:")
