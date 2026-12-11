"""Paso 11: jueces con citas verificadas y juez de hechos."""

import dataclasses
import json
import shutil
from pathlib import Path

import pytest

from guionista.config import Config, cargar_config
from guionista.jueces import cita_valida, juzgar_hechos, juzgar_rubrica, normalizar
from guionista.llm.estructurado import Gateway
from guionista.modelos import CRITERIOS, EscenaEscrita, Guion


@pytest.fixture
def respuestas(tmp_path: Path, dir_fixtures: Path) -> Path:
    destino = tmp_path / "respuestas"
    shutil.copytree(dir_fixtures / "respuestas", destino)
    return destino


@pytest.fixture
def gateway(respuestas: Path, tmp_path: Path) -> Gateway:
    base = cargar_config()
    backends = {**base.backends, "falso": {"dir": str(respuestas)}}
    config: Config = dataclasses.replace(base, backends=backends, dir_cache=tmp_path / "cache")
    return Gateway(config, backend_forzado="falso")


@pytest.fixture
def guion(dir_fixtures: Path) -> Guion:
    datos = json.loads((dir_fixtures / "respuestas" / "escena.json").read_text(encoding="utf-8"))
    return Guion(titulo="Pan", escenas=[EscenaEscrita.model_validate(d).escena for d in datos])


def leer(ruta: Path) -> list:
    return json.loads(ruta.read_text(encoding="utf-8"))


def escribir(ruta: Path, datos: list) -> None:
    ruta.write_text(json.dumps(datos, ensure_ascii=False), encoding="utf-8")


def test_normalizar_y_cita_valida(guion: Guion) -> None:
    assert normalizar("  a \n b\t c ") == "a b c"
    assert cita_valida("Hoy, la marraqueta   golpea\nel plato", guion)
    assert not cita_valida("   ", guion)
    assert not cita_valida("una frase inventada", guion)


def test_rubrica_conserva_los_diez(gateway: Gateway, guion: Guion) -> None:
    puntajes, violaciones = juzgar_rubrica(gateway, guion, None)
    assert [p.criterio for p in puntajes] == list(CRITERIOS)
    assert violaciones == []
    peticiones = gateway.resolver("juez_rubrica")[0].peticiones
    assert len(peticiones) == 1
    assert "no disponible" in peticiones[0].mensaje


def test_cita_inventada_se_reintenta_y_descarta(
    gateway: Gateway, guion: Guion, respuestas: Path
) -> None:
    rubrica = leer(respuestas / "juez_rubrica.json")
    rubrica[0]["puntajes"][0]["cita"] = "una frase que nadie dijo"
    escribir(respuestas / "juez_rubrica.json", [rubrica[0], rubrica[0]])
    puntajes, violaciones = juzgar_rubrica(gateway, guion, None)
    assert len(puntajes) == 9
    assert "gancho" not in {p.criterio for p in puntajes}
    assert [(v.codigo, v.severidad) for v in violaciones] == [("C13", "aviso")]
    assert "gancho" in violaciones[0].detalle
    peticiones = gateway.resolver("juez_rubrica")[0].peticiones
    assert len(peticiones) == 2
    assert "gancho: «una frase que nadie dijo»" in peticiones[1].mensaje


def test_segunda_respuesta_rescata_la_cita(
    gateway: Gateway, guion: Guion, respuestas: Path
) -> None:
    rubrica = leer(respuestas / "juez_rubrica.json")
    mala = json.loads(json.dumps(rubrica[0]))
    mala["puntajes"][0]["cita"] = "inventada"
    escribir(respuestas / "juez_rubrica.json", [mala, rubrica[0]])
    puntajes, violaciones = juzgar_rubrica(gateway, guion, None)
    assert len(puntajes) == 10 and violaciones == []


def test_criterio_sin_puntaje(gateway: Gateway, guion: Guion, respuestas: Path) -> None:
    rubrica = leer(respuestas / "juez_rubrica.json")
    rubrica[0]["puntajes"] = rubrica[0]["puntajes"][1:]
    escribir(respuestas / "juez_rubrica.json", rubrica)
    puntajes, violaciones = juzgar_rubrica(gateway, guion, None)
    assert len(puntajes) == 9
    assert [v.detalle for v in violaciones] == ["el juez no puntuó gancho"]


def test_hechos_frase_presente_y_ausente(gateway: Gateway, guion: Guion, respuestas: Path) -> None:
    escribir(
        respuestas / "juez_hechos.json",
        [
            {
                "frases": [
                    {
                        "escena": "S01",
                        "frase": "Lo raro es que  por dentro sigue húmeda.",
                        "motivo": "x",
                    },
                    {
                        "escena": "S02",
                        "frase": "Lo raro es que por dentro sigue húmeda.",
                        "motivo": "y",
                    },
                ]
            }
        ],
    )
    violaciones = juzgar_hechos(gateway, guion, [])
    assert [(v.codigo, v.severidad, v.alcance, v.escena, v.bloque) for v in violaciones] == [
        ("C12", "error", "frase", "S01", 2),
        ("C13", "aviso", "plan", "S02", None),
    ]
    assert violaciones[0].detalle == "«Lo raro es que  por dentro sigue húmeda.»: x"


def test_hechos_sin_frases(gateway: Gateway, guion: Guion) -> None:
    assert juzgar_hechos(gateway, guion, []) == []


def test_revisar_con_backend_falso_ep001(correr_cli, episodio_001: Path) -> None:
    resultado = correr_cli(
        "revisar",
        episodio_001 / "guion.md",
        "--fuentes",
        episodio_001 / "fuentes.md",
        "--backend",
        "falso",
    )
    assert resultado.returncode in (0, 3), resultado.stderr
    lineas = resultado.stdout.splitlines()
    assert "## Puntajes" in lineas
    assert "| C11 | aviso | S01 |" in resultado.stdout


def test_revisar_sin_jueces_lo_dice(correr_cli, episodio_001: Path) -> None:
    resultado = correr_cli(
        "revisar",
        episodio_001 / "guion.md",
        "--fuentes",
        episodio_001 / "fuentes.md",
        "--sin-jueces",
    )
    assert "No se corrieron jueces (--sin-jueces)." in resultado.stdout


def test_juez_de_hechos_descarta_frases_sin_dato_que_falte() -> None:
    from guionista.jueces import _sin_dato_que_falte

    assert _sin_dato_que_falte("ninguno.")
    assert _sin_dato_que_falte("")
    assert not _sin_dato_que_falte(None)
    assert not _sin_dato_que_falte("la fecha del estudio")
