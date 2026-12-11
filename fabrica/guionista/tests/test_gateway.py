"""Paso 3: Gateway, backend falso, salida estructurada, caché, reintentos y trazas."""

import dataclasses
import json
from pathlib import Path

import pytest

from guionista.config import Config, ErrorConfiguracion, cargar_config
from guionista.llm import (
    ErrorDefinitivo,
    ErrorReintentable,
    Peticion,
    Respuesta,
    crear_backend,
)
from guionista.llm.estructurado import Gateway, extraer_json
from guionista.modelos import Diagnostico
from guionista.plantillas import DIR_PROMPTS, Plantilla, cargar_plantilla

CLAVES_TRAZA = [
    "ts",
    "etapa",
    "backend",
    "modelo",
    "latencia_s",
    "tokens_entrada",
    "tokens_salida",
    "costo_usd",
    "desde_cache",
    "version_prompt",
    "reparacion",
]


class Doble:
    """Backend de prueba que no es `falso`: sí pasa por la caché."""

    nombre = "doble"

    def __init__(self, textos: list[str], fallos: int = 0) -> None:
        self.textos = textos
        self.fallos = fallos
        self.llamadas = 0

    def completar(self, peticion: Peticion) -> Respuesta:
        self.llamadas += 1
        if self.llamadas <= self.fallos:
            raise ErrorReintentable("fallo transitorio")
        texto = self.textos[min(self.llamadas - self.fallos - 1, len(self.textos) - 1)]
        return Respuesta(texto=texto, modelo=peticion.modelo)


@pytest.fixture
def config(tmp_path: Path) -> Config:
    return dataclasses.replace(cargar_config(), dir_cache=tmp_path / "cache", espera_inicial_s=0.0)


def config_falso(config: Config, tmp_path: Path, respuestas: list[object]) -> Config:
    directorio = tmp_path / "respuestas"
    directorio.mkdir()
    (directorio / "diagnostico.json").write_text(json.dumps(respuestas), encoding="utf-8")
    backends = {**config.backends, "falso": {"dir": str(directorio)}}
    return dataclasses.replace(config, backends=backends)


def test_pedir_extrae_json_entre_prosa_y_traza(config: Config, tmp_path: Path) -> None:
    config = config_falso(config, tmp_path, ['Claro, aquí va:\n```json\n{"ok": true}\n```\nListo.'])
    trazas = tmp_path / "trazas.jsonl"
    gateway = Gateway(config, backend_forzado="falso", ruta_trazas=trazas)
    resultado = gateway.pedir("diagnostico", Diagnostico, "s", "m", 1)
    assert resultado == Diagnostico(ok=True)
    lineas = trazas.read_text(encoding="utf-8").splitlines()
    assert len(lineas) == 1
    traza = json.loads(lineas[0])
    assert list(traza) == CLAVES_TRAZA
    assert traza["backend"] == "falso"
    assert traza["reparacion"] is False


def test_falso_con_configuracion_real() -> None:
    backend = crear_backend("falso", cargar_config())
    respuesta = backend.completar(
        Peticion(sistema="s", mensaje="m", modelo="sonnet", max_tokens=256, etapa="diagnostico")
    )
    assert json.loads(respuesta.texto) == {"ok": True}


def test_una_reparacion_basta(config: Config, tmp_path: Path) -> None:
    config = config_falso(config, tmp_path, ["sin json", {"ok": True}])
    trazas = tmp_path / "trazas.jsonl"
    gateway = Gateway(config, backend_forzado="falso", ruta_trazas=trazas)
    assert gateway.pedir("diagnostico", Diagnostico, "s", "m", 1).ok is True
    backend = gateway.resolver("diagnostico")[0]
    assert len(backend.peticiones) == 2
    assert "no cumple el esquema" in backend.peticiones[1].mensaje
    lineas = [json.loads(linea) for linea in trazas.read_text(encoding="utf-8").splitlines()]
    assert [linea["reparacion"] for linea in lineas] == [False, True]


def test_dos_fallos_de_esquema_son_definitivos(config: Config, tmp_path: Path) -> None:
    config = config_falso(config, tmp_path, [{"otro": 1}, "nada"])
    gateway = Gateway(config, backend_forzado="falso")
    with pytest.raises(ErrorDefinitivo, match="tras una reparación"):
        gateway.pedir("diagnostico", Diagnostico, "s", "m", 1)


def test_cache_evita_la_segunda_llamada(config: Config) -> None:
    doble = Doble(['{"ok": true}'])
    gateway = Gateway(
        config, backend_forzado="doble", modelo_forzado="x", backends={"doble": doble}
    )
    primera = gateway.completar("diagnostico", "s", "m", 1)
    segunda = gateway.completar("diagnostico", "s", "m", 1)
    assert doble.llamadas == 1
    assert primera.desde_cache is False
    assert segunda.desde_cache is True
    archivos = list(config.dir_cache.glob("*.json"))
    assert len(archivos) == 1
    assert len(archivos[0].stem) == 64
    gateway.completar("diagnostico", "s", "m", 2)
    assert doble.llamadas == 2


def test_falso_nunca_usa_cache(config: Config, tmp_path: Path) -> None:
    config = config_falso(config, tmp_path, [{"ok": True}])
    gateway = Gateway(config, backend_forzado="falso")
    gateway.completar("diagnostico", "s", "m", 1)
    gateway.completar("diagnostico", "s", "m", 1)
    assert not config.dir_cache.exists()


def test_reintentos(config: Config) -> None:
    esperas: list[float] = []
    doble = Doble(['{"ok": true}'], fallos=2)
    gateway = Gateway(
        config,
        backend_forzado="doble",
        modelo_forzado="x",
        backends={"doble": doble},
        dormir=esperas.append,
    )
    assert gateway.completar("diagnostico", "s", "m", 1, usar_cache=False).texto == '{"ok": true}'
    assert doble.llamadas == 3
    assert len(esperas) == 2

    siempre = Doble(['{"ok": true}'], fallos=3)
    gateway = Gateway(
        config,
        backend_forzado="doble",
        modelo_forzado="x",
        backends={"doble": siempre},
        dormir=esperas.append,
    )
    with pytest.raises(ErrorReintentable):
        gateway.completar("diagnostico", "s", "m", 1, usar_cache=False)
    assert siempre.llamadas == 3


def test_resolver(config: Config) -> None:
    with pytest.raises(ErrorConfiguracion, match="etapa desconocida"):
        Gateway(config).resolver("no-existe")
    with pytest.raises(ErrorConfiguracion, match="openai-compatible necesita"):
        Gateway(config, backend_forzado="openai-compatible").resolver("biblia")
    with pytest.raises(ErrorConfiguracion, match="backend desconocido"):
        Gateway(config, backend_forzado="otro").resolver("biblia")


def test_extraer_json() -> None:
    assert extraer_json('a [1] {"x": {"y": 2}} b') == {"x": {"y": 2}}
    assert extraer_json('{roto {"ok": true}') == {"ok": True}
    with pytest.raises(ValueError):
        extraer_json("[1, 2]")


@pytest.mark.parametrize("ruta", sorted(DIR_PROMPTS.glob("*.md")), ids=lambda r: r.stem)
def test_cada_prompt_carga(ruta: Path) -> None:
    plantilla = cargar_plantilla(ruta.stem)
    assert plantilla.version >= 1
    assert plantilla.sistema and plantilla.mensaje
    assert "# mensaje" not in plantilla.sistema


def test_render_exige_variables() -> None:
    plantilla = Plantilla("x", 1, "hola {{nombre}}", "{{dato}} y {{nombre}}")
    assert plantilla.render(nombre="A", dato="B", sobra=1) == ("hola A", "B y A")
    with pytest.raises(ErrorConfiguracion, match="faltan variables: dato"):
        plantilla.render(nombre="A")


def test_plantilla_mal_formada(tmp_path: Path) -> None:
    (tmp_path / "mala.md").write_text("version: x\n# sistema\na\n# mensaje\nb\n", encoding="utf-8")
    with pytest.raises(ErrorConfiguracion, match="mala.md"):
        cargar_plantilla("mala", tmp_path)


def test_config_ausente(tmp_path: Path) -> None:
    with pytest.raises(ErrorConfiguracion):
        cargar_config(tmp_path / "no.toml")
