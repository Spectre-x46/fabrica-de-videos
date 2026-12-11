"""Chequeos del guion: C01, C02, C06, C07, C10 y C11.

Todas las funciones son puras salvo `revisar_archivo`, que lee el guion, `fuentes.md` y los archivos
hermanos; ninguna llama a un LLM ni escribe archivos.
"""

import re
from pathlib import Path

from guionista.chequeos import avisos, errores, tabla_markdown
from guionista.chequeos.oralidad import chequear_oralidad
from guionista.expediente import ErrorExpediente, ids_fuentes, parsear_afirmaciones
from guionista.modelos import Alcance, Guion, Puntaje, Violacion
from guionista.parser import parsear_guion, parsear_locucion

# Mismo valor que `etapas.PALABRAS_POR_MINUTO`: los chequeos no importan etapas (CLAUDE.md, capas).
PALABRAS_POR_MINUTO = 169
PATRON_DIGITOS = re.compile(r"\d+")
PATRON_SECCION_LECTURA = re.compile(r"^### (S\d{2})\b")
MARCAS_LECTURA = ("[A", "{", "(pausa", "**")


def contar_palabras(texto: str) -> int:
    return len(texto.split())


def _error(
    codigo: str,
    detalle: str,
    alcance: Alcance,
    escena: str | None = None,
    bloque: int | None = None,
) -> Violacion:
    return Violacion(
        codigo=codigo,
        severidad="error",
        escena=escena,
        bloque=bloque,
        detalle=detalle,
        alcance=alcance,
    )


def c01_citas(guion: Guion, ids_validos: set[str]) -> list[Violacion]:
    resultado = []
    for escena in guion.escenas:
        for i, bloque in enumerate(escena.bloques, start=1):
            for identificador in bloque.afirmaciones:
                if identificador not in ids_validos:
                    resultado.append(
                        _error(
                            "C01",
                            f"cita {identificador}, que no está en fuentes.md",
                            "frase",
                            escena.id,
                            i,
                        )
                    )
    return resultado


def c02_escenas_y_anclas(guion: Guion) -> list[Violacion]:
    resultado = []
    vistas: set[str] = set()
    for escena in guion.escenas:
        if escena.id in vistas:
            resultado.append(_error("C02", f"el id {escena.id} se repite", "escena", escena.id))
        vistas.add(escena.id)
        narracion = escena.narracion().lower()
        palabras: set[str] = set()
        for palabra, _ in escena.anclas:
            clave = palabra.lower()
            if clave in palabras:
                resultado.append(_error("C02", f"ancla repetida: {palabra}", "escena", escena.id))
            palabras.add(clave)
            if clave not in narracion:
                resultado.append(
                    _error(
                        "C02", f"el ancla «{palabra}» no está en la narración", "escena", escena.id
                    )
                )
    return resultado


def c06_intenciones(
    guion: Guion, validas: frozenset[str], *, exigir: bool = True
) -> list[Violacion]:
    resultado = []
    for escena in guion.escenas:
        for i, bloque in enumerate(escena.bloques, start=1):
            if exigir and not bloque.intenciones:
                resultado.append(_error("C06", "bloque sin intención", "frase", escena.id, i))
            for intencion in bloque.intenciones:
                if intencion not in validas:
                    resultado.append(
                        _error("C06", f"intención desconocida: {intencion}", "frase", escena.id, i)
                    )
    return resultado


def c06_locucion(texto: str, validas: frozenset[str]) -> list[Violacion]:
    resultado = []
    for n, (escena, intenciones, _) in enumerate(parsear_locucion(texto), start=1):
        for intencion in intenciones:
            if intencion not in validas:
                resultado.append(
                    _error(
                        "C06",
                        f"locución, línea {n}: intención desconocida: {intencion}",
                        "frase",
                        escena,
                    )
                )
    return resultado


def c07_digitos(guion: Guion) -> list[Violacion]:
    resultado = []
    for escena in guion.escenas:
        for i, bloque in enumerate(escena.bloques, start=1):
            digitos = PATRON_DIGITOS.findall(bloque.texto)
            if digitos:
                resultado.append(
                    _error(
                        "C07",
                        f"dígitos en la narración ({', '.join(digitos)}): se escriben en palabras",
                        "frase",
                        escena.id,
                        i,
                    )
                )
    return resultado


def c10_lectura(texto: str) -> list[Violacion]:
    secciones: dict[str, list[str]] = {}
    actual: str | None = None
    for linea in texto.splitlines():
        m = PATRON_SECCION_LECTURA.match(linea)
        if m:
            actual = m.group(1)
            secciones.setdefault(actual, [])
        elif actual:
            secciones[actual].append(linea)
    resultado = []
    for escena, lineas in secciones.items():
        cuerpo = "\n".join(lineas)
        marcas = [marca for marca in MARCAS_LECTURA if marca in cuerpo]
        if marcas:
            resultado.append(
                _error("C10", f"guion-lectura con marcas: {' '.join(marcas)}", "escena", escena)
            )
    return resultado


def _segundos(palabras: int) -> int:
    return round(palabras / PALABRAS_POR_MINUTO * 60)


def c11_duracion(guion: Guion) -> list[Violacion]:
    resultado = []
    for escena in guion.escenas:
        palabras = contar_palabras(escena.narracion())
        resultado.append(
            Violacion(
                codigo="C11",
                severidad="aviso",
                escena=escena.id,
                detalle=f"{palabras} palabras ≈ {_segundos(palabras)} s a "
                f"{PALABRAS_POR_MINUTO} palabras/min (informativo)",
                alcance="escena",
            )
        )
    return resultado


def chequear_guion(
    guion: Guion,
    ids_validos: set[str],
    intenciones: frozenset[str],
    *,
    lectura: str | None = None,
    locucion: str | None = None,
    exigir_intenciones: bool = True,
) -> list[Violacion]:
    resultado = [
        *c01_citas(guion, ids_validos),
        *c02_escenas_y_anclas(guion),
        *c06_intenciones(guion, intenciones, exigir=exigir_intenciones),
    ]
    if locucion is not None:
        resultado += c06_locucion(locucion, intenciones)
    resultado += c07_digitos(guion)
    if lectura is not None:
        resultado += c10_lectura(lectura)
    resultado += c11_duracion(guion)
    resultado += chequear_oralidad(guion)
    return resultado


def _leer(ruta: Path) -> str:
    if not ruta.is_file():
        raise ErrorExpediente(f"no existe {ruta}")
    return ruta.read_text(encoding="utf-8")


def revisar_archivo(
    ruta_guion: Path, ruta_fuentes: Path, intenciones: frozenset[str]
) -> tuple[Guion, list[Violacion]]:
    guion = parsear_guion(_leer(ruta_guion))
    texto_fuentes = _leer(ruta_fuentes)
    # Un guion escrito a mano puede citar la fuente (F01) junto a la afirmación (A07).
    ids = {a.id for a in parsear_afirmaciones(texto_fuentes, ruta_fuentes.name)}
    ids |= ids_fuentes(texto_fuentes)
    carpeta = ruta_guion.parent
    lectura = carpeta / "guion-lectura.md"
    locuciones = [carpeta / "guion-locucion.md", carpeta / "locucion" / "guion-locucion.md"]
    locucion = next((r for r in locuciones if r.is_file()), None)
    violaciones = chequear_guion(
        guion,
        ids,
        intenciones,
        lectura=lectura.read_text(encoding="utf-8") if lectura.is_file() else None,
        locucion=locucion.read_text(encoding="utf-8") if locucion else None,
        exigir_intenciones=False,
    )
    return guion, violaciones


def _duracion(guion: Guion) -> str:
    total = _segundos(sum(contar_palabras(e.narracion()) for e in guion.escenas))
    return f"{total // 60} min {total % 60} s"


def informe_revision(
    ruta: Path | str,
    guion: Guion,
    violaciones: list[Violacion],
    puntajes: list[Puntaje] | None = None,
    *,
    con_jueces: bool = False,
) -> str:
    lineas = [
        f"# Revisión de {ruta}",
        "",
        f"Errores: {len(errores(violaciones))} · Avisos: {len(avisos(violaciones))} · "
        f"Duración estimada: {_duracion(guion)} ({PALABRAS_POR_MINUTO} palabras/min, informativo)",
        "",
        tabla_markdown(violaciones),
    ]
    if con_jueces:
        lineas += ["", "## Puntajes", ""]
        if puntajes:
            lineas += ["| Criterio | Valor | Cita | Justificación |", "|---|---|---|---|"]
            for p in puntajes:
                cita = p.cita.replace("|", "\\|")
                justificacion = p.justificacion.replace("|", "\\|")
                lineas.append(f"| {p.criterio} | {p.valor} | «{cita}» | {justificacion} |")
        else:
            lineas.append("Sin puntajes válidos.")
    return "\n".join(lineas) + "\n"
