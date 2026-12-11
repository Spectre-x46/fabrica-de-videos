"""`relato --referencia`: la forma de un video ajeno, sin sus hechos; el escritor nunca la lee."""

import dataclasses
import json
import shutil
from pathlib import Path

import pytest
from pydantic import ValidationError

from guionista import RUTA_CONFIG
from guionista.chequeos.esqueleto import c37_fugas, nombres_propios
from guionista.config import cargar_config
from guionista.etapas.esqueleto import extraer_esqueleto, formatear_esqueleto
from guionista.etapas.relato import escribir_relato
from guionista.expediente import leer_expediente
from guionista.intenciones import leer_intenciones
from guionista.llm import BackendFalso, ErrorDefinitivo
from guionista.llm.estructurado import Gateway
from guionista.modelos import EsqueletoReferencia

# Lo que solo existe en la transcripción: no puede llegar a ningún prompt salvo el de esqueleto.
DE_LA_REFERENCIA = ("Titanic", "Southampton", "remaches", "Edward", "iceberg", "Barco insumergible")


@pytest.fixture
def respuestas(tmp_path: Path, dir_fixtures: Path) -> Path:
    destino = tmp_path / "respuestas"
    shutil.copytree(dir_fixtures / "respuestas", destino)
    return destino


@pytest.fixture
def transcripcion(dir_fixtures: Path) -> str:
    return (dir_fixtures / "referencia.md").read_text(encoding="utf-8")


@pytest.fixture
def esqueleto_base(respuestas: Path) -> dict:
    return json.loads((respuestas / "esqueleto.json").read_text(encoding="utf-8"))[0]


def gateway_falso(respuestas: Path, tmp_path: Path) -> tuple[Gateway, BackendFalso]:
    backend = BackendFalso(respuestas)
    config = dataclasses.replace(cargar_config(), dir_cache=tmp_path / "cache")
    return Gateway(config, backend_forzado="falso", backends={"falso": backend}), backend


def relatar(episodio: Path, respuestas: Path, tmp_path: Path, referencia: str | None):
    gateway, backend = gateway_falso(respuestas, tmp_path)
    expediente = leer_expediente(episodio, episodio / "narrativa.md")
    carpeta, _ = escribir_relato(gateway, expediente, leer_intenciones(), referencia)
    return carpeta, backend


def test_el_fixture_es_valido_y_no_copia(esqueleto_base: dict, transcripcion: str) -> None:
    esqueleto = EsqueletoReferencia.model_validate(esqueleto_base)
    assert c37_fugas(esqueleto, transcripcion) == []
    texto = formatear_esqueleto(esqueleto)
    assert "[55 %] revelación" in texto
    assert esqueleto.titulo_referencia not in texto


@pytest.mark.parametrize(
    ("campo", "cambio"),
    [
        ("que_hace", "Cuenta que en mil novecientos doce " + "pasó algo muy grave " * 8),
        ("que_hace", "El barco llevaba 2224 personas."),
        ("orden", 7),
        ("inicio", 0.01),
    ],
)
def test_un_esqueleto_invalido_se_rechaza(esqueleto_base: dict, campo: str, cambio) -> None:
    esqueleto_base["pasos"][2][campo] = cambio
    with pytest.raises(ValidationError):
        EsqueletoReferencia.model_validate(esqueleto_base)


def test_c37_ve_nombres_y_frases_de_la_referencia(esqueleto_base: dict, transcripcion: str) -> None:
    assert {"titanic", "southampton", "smith"} <= nombres_propios(transcripcion)
    esqueleto_base["pasos"][0]["que_hace"] = "Abre con el Titanic y su pregunta."
    esqueleto_base["cierre"] = "Lo que nadie te contó es que los remaches eran frágiles."
    fugas = c37_fugas(EsqueletoReferencia.model_validate(esqueleto_base), transcripcion)
    assert [v.codigo for v in fugas] == ["C37", "C37"]
    assert all(v.severidad == "error" for v in fugas)


def test_una_fuga_pide_corregir_y_si_sigue_falla(
    esqueleto_base: dict, transcripcion: str, respuestas: Path, tmp_path: Path
) -> None:
    con_fuga = json.loads(json.dumps(esqueleto_base))
    con_fuga["pasos"][0]["que_hace"] = "Abre con el Titanic."
    ruta = respuestas / "esqueleto.json"
    ruta.write_text(json.dumps([con_fuga, esqueleto_base]), encoding="utf-8")
    gateway, backend = gateway_falso(respuestas, tmp_path)
    assert extraer_esqueleto(gateway, transcripcion).pasos[0].que_hace.startswith("Abre con un")
    assert "C37" in backend.peticiones[1].mensaje

    ruta.write_text(json.dumps([con_fuga]), encoding="utf-8")
    gateway, _ = gateway_falso(respuestas, tmp_path)
    with pytest.raises(ErrorDefinitivo, match="sigue copiando"):
        extraer_esqueleto(gateway, transcripcion)


def test_el_escritor_nunca_ve_la_transcripcion(
    episodio_prueba: Path, respuestas: Path, tmp_path: Path, transcripcion: str
) -> None:
    carpeta, backend = relatar(episodio_prueba, respuestas, tmp_path, transcripcion)
    etapas = [p.etapa for p in backend.peticiones]
    assert etapas[:2] == ["esqueleto", "relato"]
    extraccion = backend.peticiones[0]
    assert all(t in extraccion.mensaje for t in DE_LA_REFERENCIA[:-1])
    for peticion in backend.peticiones[1:]:
        texto = peticion.sistema + peticion.mensaje
        assert not [t for t in DE_LA_REFERENCIA if t in texto], peticion.etapa
    relato = backend.peticiones[1]
    assert "Forma de referencia" in relato.sistema
    assert "[55 %] revelación" in relato.mensaje
    guardado = json.loads((carpeta / "esqueleto.json").read_text(encoding="utf-8"))
    assert guardado["titulo_referencia"] == "Barco insumergible"
    assert (carpeta / "plan.json").is_file()


def test_sin_referencia_nada_cambia(
    episodio_prueba: Path, respuestas: Path, tmp_path: Path
) -> None:
    carpeta, backend = relatar(episodio_prueba, respuestas, tmp_path, None)
    assert [p.etapa for p in backend.peticiones] == ["relato", "juez_hechos"]
    relato = backend.peticiones[0]
    assert "Forma de referencia" not in relato.sistema
    assert "Esqueleto" not in relato.mensaje
    assert "{{" not in relato.sistema + relato.mensaje
    assert not (carpeta / "esqueleto.json").exists()


def config_para(respuestas: Path, tmp_path: Path) -> Path:
    texto = (
        RUTA_CONFIG.read_text(encoding="utf-8")
        .replace(
            'dir = "fabrica/guionista/tests/fixtures/respuestas"',
            f"dir = {json.dumps(str(respuestas))}",
        )
        .replace('dir = ".cache-guionista"', f"dir = {json.dumps(str(tmp_path / 'cache'))}")
    )
    ruta = tmp_path / "guionista.toml"
    ruta.write_text(texto, encoding="utf-8")
    return ruta


def test_cli_con_referencia(
    correr_cli, episodio_prueba: Path, respuestas: Path, tmp_path: Path, dir_fixtures: Path
) -> None:
    config = config_para(respuestas, tmp_path)
    base = ("relato", episodio_prueba, "--backend", "falso", "--config", config)
    narrativa = ("--narrativa", episodio_prueba / "narrativa.md")
    resultado = correr_cli(*base, *narrativa, "--referencia", dir_fixtures / "referencia.md")
    assert resultado.returncode == 0, resultado.stderr
    assert (episodio_prueba / "historia" / "v1" / "esqueleto.json").is_file()

    vacia = tmp_path / "vacia.md"
    vacia.write_text("  \n", encoding="utf-8")
    for ruta, mensaje in ((tmp_path / "no.md", "no existe"), (vacia, "vacía")):
        resultado = correr_cli(*base, *narrativa, "--referencia", ruta)
        assert resultado.returncode == 2
        assert mensaje in resultado.stderr
    assert not (episodio_prueba / "historia" / "v2").exists()
