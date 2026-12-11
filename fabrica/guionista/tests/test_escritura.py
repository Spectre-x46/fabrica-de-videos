"""Paso 8: escritura escena a escena con memoria, y lectura de las intenciones con ast."""

import dataclasses
import json
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

from guionista import RUTA_VOZ_DIRIGIDA
from guionista.config import Config, ErrorConfiguracion, cargar_config
from guionista.etapas.escritura import SIN_MEMORIA, escribir_escenas
from guionista.expediente import leer_expediente
from guionista.intenciones import leer_intenciones
from guionista.llm.estructurado import Gateway
from guionista.modelos import Afirmacion, Biblia, Escaleta, Expediente

APERTURA = "Ayer era la reina de la mesa."


def _primero(respuestas: Path, etapa: str) -> dict:
    return json.loads((respuestas / f"{etapa}.json").read_text(encoding="utf-8"))[0]


@pytest.fixture
def respuestas(tmp_path: Path, dir_fixtures: Path) -> Path:
    destino = tmp_path / "respuestas"
    shutil.copytree(dir_fixtures / "respuestas", destino)
    return destino


@pytest.fixture
def config(respuestas: Path, tmp_path: Path) -> Config:
    base = cargar_config()
    backends = {**base.backends, "falso": {"dir": str(respuestas)}}
    return dataclasses.replace(base, backends=backends, dir_cache=tmp_path / "cache")


@pytest.fixture
def plan(respuestas: Path) -> tuple[Biblia, Escaleta]:
    datos = _primero(respuestas, "biblia")
    datos["hitos"] = _primero(respuestas, "hitos")["hitos"]
    return Biblia.model_validate(datos), Escaleta.model_validate(_primero(respuestas, "escaleta"))


@pytest.fixture
def expediente(episodio_prueba: Path) -> Expediente:
    return leer_expediente(episodio_prueba, episodio_prueba / "narrativa.md")


def escribir(config: Config, expediente: Expediente, plan: tuple[Biblia, Escaleta]):
    gateway = Gateway(config, backend_forzado="falso")
    biblia, escaleta = plan
    guion, resumenes = escribir_escenas(
        gateway, expediente, biblia, escaleta, APERTURA, frozenset({"informa", "apertura"})
    )
    return guion, resumenes, gateway.resolver("escena")[0].peticiones


def test_guion_en_orden_con_cabecera(config: Config, expediente: Expediente, plan) -> None:
    guion, resumenes, _ = escribir(config, expediente, plan)
    biblia, _ = plan
    assert [e.id for e in guion.escenas] == ["S01", "S02", "S03", "S04"]
    assert len(resumenes) == 4
    assert guion.titulo == expediente.meta["titulo_trabajo"]
    assert (guion.pregunta, guion.promesa, guion.forma) == (
        biblia.pregunta,
        biblia.promesa,
        biblia.forma,
    )
    assert guion.antes == biblia.antes and guion.transferencia == biblia.transferencia


def test_memoria_hilos_y_apertura(config: Config, expediente: Expediente, plan) -> None:
    _, resumenes, peticiones = escribir(config, expediente, plan)
    assert [p.etapa for p in peticiones] == ["escena"] * 4
    textos = [p.sistema + p.mensaje for p in peticiones]
    primera, tercera, cuarta = textos[0], textos[2], textos[3]
    assert SIN_MEMORIA in primera
    assert APERTURA in primera
    assert APERTURA not in textos[1]
    memoria = f"S01: {resumenes[0]}\nS02: {resumenes[1]}"
    assert memoria in tercera
    assert f"S03: {resumenes[2]}" not in tercera
    # T01 se abre en S01 y se cierra en S04: abierto para S02–S04, no para S01.
    assert "T01 — ¿Dónde conviene guardar el pan?" in cuarta
    assert "T01 —" not in primera
    assert "apertura, informa" in primera


def test_afirmaciones_id_redaccion_y_cautela(config: Config, expediente: Expediente, plan) -> None:
    ficcion = Afirmacion(
        id="A09",
        redaccion="La marraqueta habla",
        tipo="Ficción didáctica",
        fuentes=["F01"],
        escenas=[],
        estado="verificado",
        es_ficcion=True,
    )
    expediente = expediente.model_copy(update={"afirmaciones": [*expediente.afirmaciones, ficcion]})
    _, _, peticiones = escribir(config, expediente, plan)
    texto = peticiones[0].sistema + peticiones[0].mensaje
    assert "A01 — El pan se pone duro" in texto
    assert "A09 — La marraqueta habla (ficción: organiza, no prueba)" in texto
    assert "[cautela: verificado (sintético)]" in texto, "el estado matizado llega al escritor"
    assert "F01" not in texto


def test_id_distinto_se_reemplaza(
    config: Config, expediente: Expediente, plan, respuestas: Path
) -> None:
    escenas = json.loads((respuestas / "escena.json").read_text(encoding="utf-8"))
    escenas[1]["escena"]["id"] = "S09"
    (respuestas / "escena.json").write_text(json.dumps(escenas), encoding="utf-8")
    guion, _, _ = escribir(config, expediente, plan)
    assert [e.id for e in guion.escenas] == ["S01", "S02", "S03", "S04"]


def test_intenciones_sin_importar_voz_dirigida() -> None:
    codigo = (
        "import sys; from guionista.intenciones import leer_intenciones; "
        "i = leer_intenciones(); "
        "print(sorted({'apertura', 'informa', 'giro', 'cierre'} - i)); "
        "print('numpy' in sys.modules)"
    )
    resultado = subprocess.run(
        [sys.executable, "-I", "-c", codigo], capture_output=True, text=True, check=True
    )
    assert resultado.stdout.splitlines() == ["[]", "False"]
    assert {"apertura", "informa", "giro", "cierre"} <= leer_intenciones(RUTA_VOZ_DIRIGIDA)


def test_intenciones_ausentes(tmp_path: Path) -> None:
    ruta = tmp_path / "otro.py"
    ruta.write_text("OTRA = {'a': 1}\n", encoding="utf-8")
    with pytest.raises(ErrorConfiguracion, match="no se encontró INTENCIONES"):
        leer_intenciones(ruta)
