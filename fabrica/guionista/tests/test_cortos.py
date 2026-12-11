"""Etapa cortos: tres cortos con choque, «pero» y respuesta al final; chequeos C21-C28."""

import json
import shutil
from pathlib import Path

import pytest

from guionista import RUTA_CONFIG
from guionista.chequeos.cortos import chequear_corto, chequear_cortos
from guionista.modelos import Corto, Cortos


@pytest.fixture
def respuestas(tmp_path: Path, dir_fixtures: Path) -> Path:
    destino = tmp_path / "respuestas"
    shutil.copytree(dir_fixtures / "respuestas", destino)
    return destino


@pytest.fixture
def config_toml(respuestas: Path, tmp_path: Path) -> Path:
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


@pytest.fixture
def cortos_ok(dir_fixtures: Path) -> Cortos:
    datos = json.loads((dir_fixtures / "respuestas" / "cortos.json").read_text(encoding="utf-8"))
    return Cortos.model_validate(datos[0])


def con_texto(corto: Corto, bloques: list[str], **cambios: object) -> Corto:
    escena = corto.guion.escenas[0]
    nuevos = [
        b.model_copy(update={"texto": t}) for b, t in zip(escena.bloques, bloques, strict=False)
    ]
    guion = corto.guion.model_copy(
        update={"escenas": [escena.model_copy(update={"bloques": nuevos})]}
    )
    return corto.model_copy(update={"guion": guion, **cambios})


def codigos(corto: Corto) -> set[str]:
    return {v.codigo for v in chequear_corto(corto, 1)}


def correr(correr_cli, episodio: Path, config_toml: Path):
    return correr_cli(
        "cortos",
        episodio,
        "--backend",
        "falso",
        "--narrativa",
        episodio / "narrativa.md",
        "--config",
        config_toml,
    )


def test_el_ejemplo_pasa_todos_los_chequeos(cortos_ok: Cortos) -> None:
    assert chequear_cortos(cortos_ok, {"A01", "A02", "A03"}) == []


def test_escribe_los_tres_cortos_en_historia(
    correr_cli, episodio_prueba: Path, config_toml: Path
) -> None:
    resultado = correr(correr_cli, episodio_prueba, config_toml)
    assert resultado.returncode == 0, resultado.stderr
    carpeta = episodio_prueba / "historia" / "v1"
    texto = (carpeta / "cortos.md").read_text(encoding="utf-8")
    assert sum(1 for linea in texto.splitlines() if linea.startswith("## C") and "·" in linea) == 3
    assert "**Contradice:**" in texto
    etapas = [
        json.loads(t)["etapa"]
        for t in (carpeta / "trazas.jsonl").read_text(encoding="utf-8").splitlines()
    ]
    assert etapas == ["cortos", "juez_hechos", "juez_hechos", "juez_hechos"]


def test_si_no_se_arregla_repara_dos_veces_y_sale_3(
    correr_cli, episodio_prueba: Path, config_toml: Path, respuestas: Path
) -> None:
    datos = json.loads((respuestas / "cortos.json").read_text(encoding="utf-8"))
    datos[0]["cortos"][0]["banner"] = "El almidón endurece el pan"
    for nombre in ("cortos.json", "reparar_cortos.json"):
        (respuestas / nombre).write_text(json.dumps(datos, ensure_ascii=False), encoding="utf-8")
    resultado = correr(correr_cli, episodio_prueba, config_toml)
    assert resultado.returncode == 3
    texto = (episodio_prueba / "historia" / "v1" / "cortos.md").read_text(encoding="utf-8")
    assert "| C21 | error |" in texto
    assert "Rondas de reparación: 2" in texto


def test_c21_el_banner_no_dice_la_respuesta(cortos_ok: Cortos) -> None:
    corto = cortos_ok.cortos[1].model_copy(
        update={"banner": "El refrigerador lo endurece más rápido"}
    )
    assert "C21" in codigos(corto)


def test_c23_la_explicacion_fallida_cae_temprano_y_con_un_hecho(cortos_ok: Cortos) -> None:
    corto = cortos_ok.cortos[0]
    tarde = corto.model_copy(
        update={"fallidas": [corto.fallidas[0].model_copy(update={"bloque": 6})]}
    )
    assert "C23" in codigos(tarde)
    inventado = corto.model_copy(
        update={"fallidas": [corto.fallidas[0].model_copy(update={"hecho": "A99"})]}
    )
    assert "C23" in {v.codigo for v in chequear_corto(inventado, 1, {"A01", "A02", "A03"})}


def test_c29_el_giro_sin_su_hecho_es_aviso(cortos_ok: Cortos) -> None:
    corto = cortos_ok.cortos[0]
    sin_cita = corto.model_copy(
        update={"fallidas": [corto.fallidas[0].model_copy(update={"bloque": 2})]}
    )
    violaciones = chequear_corto(sin_cita, 1)
    assert [v.severidad for v in violaciones if v.codigo == "C29"] == ["aviso"]


def test_c24_la_respuesta_no_llega_antes(cortos_ok: Cortos) -> None:
    corto = con_texto(
        cortos_ok.cortos[0],
        ["El almidón endurece la marraqueta, pero nadie lo sabe."] + ["Sigue."] * 5,
    )
    assert "C24" in codigos(corto)


def test_c22_y_c26_son_avisos(cortos_ok: Cortos) -> None:
    corto = con_texto(
        cortos_ok.cortos[2],
        ["Hace mil años un pan duro parecía perdido. Pero no lo está."]
        + [b.texto for b in cortos_ok.cortos[2].guion.escenas[0].bloques[1:-1]]
        + ["Fin de la historia."],
    )
    violaciones = chequear_corto(corto, 3)
    assert {v.codigo for v in violaciones} >= {"C22", "C26"}
    assert all(v.severidad == "aviso" for v in violaciones if v.codigo in ("C22", "C26"))


def test_c28_tope_de_palabras(cortos_ok: Cortos) -> None:
    largo = " ".join(["palabra"] * 120) + "."
    assert "C28" in codigos(con_texto(cortos_ok.cortos[0], [largo]))


def test_c27_dos_cortos_no_comparten_respuesta(cortos_ok: Cortos) -> None:
    segundo = cortos_ok.cortos[1].model_copy(update={"terminos_respuesta": ["almidón"]})
    cortos = cortos_ok.model_copy(
        update={"cortos": [cortos_ok.cortos[0], segundo, cortos_ok.cortos[2]]}
    )
    assert any(v.codigo == "C27" for v in chequear_cortos(cortos))


@pytest.mark.parametrize(
    ("primera", "aviso"),
    [
        ("Un papiro egipcio de hace unos mil setecientos años traía recetas.", True),
        ("La mano toca el metal y lo siente frío.", False),
        ("En dos mil veinticinco convirtieron plomo en oro.", True),
        ("Por fin convirtieron plomo en oro, y no queda ni un gramo.", False),
    ],
)
def test_c22_ve_el_contexto_al_comienzo(cortos_ok: Cortos, primera: str, aviso: bool) -> None:
    bloques = [b.texto for b in cortos_ok.cortos[0].guion.escenas[0].bloques]
    corto = con_texto(
        cortos_ok.cortos[0], [primera + " Pero por dentro sigue húmeda.", *bloques[1:]]
    )
    assert ("C22" in codigos(corto)) is aviso
