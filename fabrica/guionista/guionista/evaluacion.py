"""Evaluación contra una línea base: conteos de errores por código y puntajes por criterio.

Detecta regresiones al cambiar prompts, modelos o chequeos.
Solo escribe en `fabrica/guionista/evals/`.
"""

import json
import tomllib
from collections import Counter
from dataclasses import dataclass
from pathlib import Path

from guionista.chequeos import errores
from guionista.chequeos.guion import revisar_archivo
from guionista.config import Config, ErrorConfiguracion
from guionista.expediente import parsear_afirmaciones
from guionista.intenciones import leer_intenciones
from guionista.jueces import juzgar_hechos, juzgar_rubrica
from guionista.llm.estructurado import Gateway

BACKEND_POR_DEFECTO = "claude-code"


@dataclass(frozen=True)
class Caso:
    nombre: str
    guion: Path
    fuentes: Path


def cargar_casos(ruta: Path, raiz: Path) -> list[Caso]:
    try:
        datos = tomllib.loads(Path(ruta).read_text(encoding="utf-8"))
    except FileNotFoundError as error:
        raise ErrorConfiguracion(f"no existe el archivo de casos {ruta}") from error
    except tomllib.TOMLDecodeError as error:
        raise ErrorConfiguracion(f"{ruta}: TOML inválido: {error}") from error
    try:
        return [
            Caso(str(c["nombre"]), raiz / c["guion"], raiz / c["fuentes"]) for c in datos["casos"]
        ]
    except (KeyError, TypeError) as error:
        raise ErrorConfiguracion(f"{ruta}: caso mal formado: {error}") from error


def medir(gateway: Gateway, caso: Caso, intenciones: frozenset[str]) -> dict:
    guion, violaciones = revisar_archivo(caso.guion, caso.fuentes, intenciones)
    afirmaciones = parsear_afirmaciones(caso.fuentes.read_text(encoding="utf-8"), caso.fuentes.name)
    violaciones += juzgar_hechos(gateway, guion, afirmaciones)
    puntajes, avisos_rubrica = juzgar_rubrica(gateway, guion, None)
    violaciones += avisos_rubrica
    conteos = Counter(v.codigo for v in errores(violaciones))
    return {
        "errores": dict(sorted(conteos.items())),
        "puntajes": {p.criterio: p.valor for p in puntajes},
    }


def comparar(base: dict, actual: dict, tolerancia: float) -> list[str]:
    regresiones = []
    for codigo, n in sorted(actual["errores"].items()):
        antes = base.get("errores", {}).get(codigo, 0)
        if n > antes:
            regresiones.append(f"{codigo}: {antes} → {n} errores")
    for criterio, valor in sorted(base.get("puntajes", {}).items()):
        ahora = actual["puntajes"].get(criterio)
        if ahora is None:
            regresiones.append(f"{criterio}: el puntaje desapareció (base {valor})")
        elif valor - ahora > tolerancia:
            regresiones.append(f"{criterio}: {valor} → {ahora}")
    return regresiones


def _resumen(medicion: dict) -> str:
    errores_txt = ", ".join(f"{c} {n}" for c, n in medicion["errores"].items()) or "sin errores"
    return f"{errores_txt} · {len(medicion['puntajes'])} puntajes"


def evaluar(
    config: Config,
    gateway: Gateway,
    backend: str | None,
    *,
    actualizar: bool,
    ruta_casos: Path | None = None,
) -> int:
    clave = backend or BACKEND_POR_DEFECTO
    casos = cargar_casos(ruta_casos or config.ruta_casos, config.raiz)
    intenciones = leer_intenciones()
    ruta_base = config.ruta_linea_base
    base_completa = json.loads(ruta_base.read_text(encoding="utf-8")) if ruta_base.is_file() else {}
    if not actualizar and clave not in base_completa:
        raise ErrorConfiguracion(
            f"no hay línea base para el backend {clave} en {ruta_base}: "
            "corre evaluar --actualizar-linea-base"
        )

    mediciones: dict[str, dict] = {}
    for caso in casos:
        if not caso.guion.is_file():
            print(f"omitido {caso.nombre}: no existe {caso.guion}")
            continue
        mediciones[caso.nombre] = medir(gateway, caso, intenciones)
        print(f"caso {caso.nombre}: {_resumen(mediciones[caso.nombre])}")

    if actualizar:
        base_completa.setdefault(clave, {}).update(mediciones)
        ruta_base.parent.mkdir(parents=True, exist_ok=True)
        ruta_base.write_text(
            json.dumps(base_completa, ensure_ascii=False, indent=1, sort_keys=True) + "\n",
            encoding="utf-8",
        )
        print(f"línea base actualizada: {clave} ({len(mediciones)} casos)")
        return 0

    total = 0
    for nombre, medicion in mediciones.items():
        base = base_completa[clave].get(nombre)
        if base is None:
            print(f"caso {nombre}: sin línea base, no se compara")
            continue
        for regresion in comparar(base, medicion, config.tolerancia):
            print(f"regresión {nombre}: {regresion}")
            total += 1
    if total:
        print(f"evaluación: {total} regresiones")
        return 1
    print("evaluación: sin regresiones")
    return 0
