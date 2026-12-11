"""Las cautelas del estado de cada afirmación llegan al escritor y al juez."""

from guionista.etapas import cautela, formatear_afirmaciones
from guionista.expediente import parsear_afirmaciones

FUENTES = """# Fuentes

## Afirmaciones

| ID | Redacción permitida | Tipo | Fuentes | Escenas | Estado |
|---|---|---|---|---|---|
| A01 | La estación cae todo el tiempo | ciencia | F01 | S01 | verificado |
| A02 | El estómago suelto | ciencia | F02 | S02 | verificado como hipótesis: decir «tal vez» |
| A03 | Newton imaginó una piedra | historia | F03 | S03 | **parcial:** no decir «bala» |
| A04 | Una bala con casco | Ficción didáctica | — | S01 | ficción declarada |
| A05 | El agua no sale del vaso | ciencia | F04 | S04 | **Verificado.** |
"""


def test_estado_liso_no_agrega_cautela() -> None:
    afirmaciones = parsear_afirmaciones(FUENTES)
    assert cautela(afirmaciones[0]) == ""
    assert cautela(afirmaciones[4]) == ""


def test_cautela_viaja_con_la_afirmacion() -> None:
    texto = formatear_afirmaciones(parsear_afirmaciones(FUENTES))
    lineas = texto.splitlines()
    assert lineas[0] == "A01 — La estación cae todo el tiempo"
    assert lineas[1].endswith("[cautela: verificado como hipótesis: decir «tal vez»]")
    assert lineas[2].endswith("[cautela: parcial: no decir «bala»]")
    assert "(ficción: organiza, no prueba)" in lineas[3]
    assert "F0" not in texto, "las fuentes nunca se pasan"


def test_expediente_real_conserva_sus_cautelas() -> None:
    from guionista import RAIZ_REPO

    ruta = RAIZ_REPO / "fabrica/episodios/001-arqueologos-del-futuro/fuentes.md"
    afirmaciones = parsear_afirmaciones(ruta.read_text(encoding="utf-8"))
    texto = formatear_afirmaciones(afirmaciones)
    con_cautela = [a for a in afirmaciones if cautela(a)]
    assert con_cautela, "el ep. 001 trae afirmaciones matizadas"
    for afirmacion in con_cautela:
        assert f"[cautela: {cautela(afirmacion)}]" in texto
