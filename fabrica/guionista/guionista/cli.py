"""Línea de comandos del guionista: `python -I -m guionista <subcomando>`."""

import argparse
import sys
from pathlib import Path

from guionista import RAIZ_REPO, RUTA_CONFIG, RUTA_NARRATIVA, __version__
from guionista.adopcion import ErrorAdopcion, adoptar
from guionista.chequeos import avisos, errores
from guionista.chequeos.guion import informe_revision, revisar_archivo
from guionista.config import ErrorConfiguracion, cargar_config
from guionista.etapas.cortos import escribir_cortos
from guionista.etapas.escritura import escribir
from guionista.etapas.esqueleto import leer_referencia
from guionista.etapas.planificacion import planear
from guionista.etapas.premisas import CANTIDAD_POR_DEFECTO, SIN_DATOS, proponer
from guionista.etapas.relato import escribir_relato
from guionista.evaluacion import evaluar
from guionista.expediente import (
    ErrorExpediente,
    leer_expediente,
    parsear_afirmaciones,
    resumen,
)
from guionista.intenciones import leer_intenciones
from guionista.jueces import juzgar_hechos, juzgar_rubrica
from guionista.llm import ErrorLLM
from guionista.llm.estructurado import Gateway
from guionista.modelos import Diagnostico
from guionista.plantillas import cargar_plantilla, esquema_de

BACKENDS = ("falso", "claude-code", "openai-compatible")


def _cmd_validar_entrada(args: argparse.Namespace) -> int:
    expediente = leer_expediente(args.dir_episodio, args.narrativa)
    print(resumen(expediente))
    return 0


def _cmd_diagnostico(args: argparse.Namespace) -> int:
    config = cargar_config(args.config)
    gateway = Gateway(config, backend_forzado=args.backend, modelo_forzado=args.modelo)
    plantilla = cargar_plantilla("diagnostico")
    sistema, mensaje = plantilla.render(esquema=esquema_de(Diagnostico))
    resultado = gateway.pedir(
        "diagnostico", Diagnostico, sistema, mensaje, plantilla.version, usar_cache=False
    )
    if not resultado.ok:
        print("diagnostico: el backend respondió ok=false")
        return 1
    backend, modelo, _ = gateway.resolver("diagnostico")
    latencia = gateway.ultima_respuesta.latencia_s if gateway.ultima_respuesta else 0.0
    print(f"diagnostico: ok (backend {backend.nombre}, modelo {modelo}, latencia {latencia:.1f} s)")
    return 0


def _cmd_planear(args: argparse.Namespace) -> int:
    expediente = leer_expediente(args.dir_episodio, args.narrativa)
    config = cargar_config(args.config)
    gateway = Gateway(config, backend_forzado=args.backend, modelo_forzado=args.modelo)
    carpeta, violaciones = planear(gateway, expediente)
    print(f"plan: {carpeta}")
    print(f"errores: {len(errores(violaciones))} · avisos: {len(avisos(violaciones))}")
    return 3 if errores(violaciones) else 0


def _cmd_premisas(args: argparse.Namespace) -> int:
    config = cargar_config(args.config)
    gateway = Gateway(config, backend_forzado=args.backend, modelo_forzado=args.modelo)
    narrativa = (args.narrativa or RUTA_NARRATIVA).read_text(encoding="utf-8")
    datos = args.datos.read_text(encoding="utf-8") if args.datos else SIN_DATOS
    ruta, premisas = proponer(gateway, args.tema, narrativa, args.salida, datos, args.cantidad)
    print(f"premisas: {ruta} ({len(premisas.premisas)})")
    return 0


def _cmd_revisar(args: argparse.Namespace) -> int:
    guion, violaciones = revisar_archivo(args.ruta_guion, args.fuentes, leer_intenciones())
    if args.sin_jueces:
        informe = informe_revision(args.ruta_guion, guion, violaciones)
        informe += "\n## Puntajes\n\nNo se corrieron jueces (--sin-jueces).\n"
    else:
        config = cargar_config(args.config)
        gateway = Gateway(config, backend_forzado=args.backend, modelo_forzado=args.modelo)
        afirmaciones = parsear_afirmaciones(
            args.fuentes.read_text(encoding="utf-8"), args.fuentes.name
        )
        violaciones += juzgar_hechos(gateway, guion, afirmaciones)
        puntajes, avisos_rubrica = juzgar_rubrica(gateway, guion, None)
        violaciones += avisos_rubrica
        informe = informe_revision(args.ruta_guion, guion, violaciones, puntajes, con_jueces=True)
    print(informe, end="")
    return 3 if errores(violaciones) else 0


def _cmd_escribir(args: argparse.Namespace) -> int:
    expediente = leer_expediente(args.dir_episodio, args.narrativa)
    config = cargar_config(args.config)
    gateway = Gateway(config, backend_forzado=args.backend, modelo_forzado=args.modelo)
    carpeta, violaciones, puntajes = escribir(gateway, expediente, args.version, leer_intenciones())
    print(f"guion: {carpeta / 'guion.md'}")
    print(
        f"errores: {len(errores(violaciones))} · avisos: {len(avisos(violaciones))} · "
        f"puntajes: {len(puntajes)}"
    )
    return 3 if errores(violaciones) else 0


def _cmd_relato(args: argparse.Namespace) -> int:
    expediente = leer_expediente(args.dir_episodio, args.narrativa)
    config = cargar_config(args.config)
    gateway = Gateway(config, backend_forzado=args.backend, modelo_forzado=args.modelo)
    referencia = leer_referencia(args.referencia) if args.referencia else None
    carpeta, violaciones = escribir_relato(gateway, expediente, leer_intenciones(), referencia)
    print(f"guion: {carpeta / 'guion.md'}")
    print(f"errores: {len(errores(violaciones))} · avisos: {len(avisos(violaciones))}")
    return 3 if errores(violaciones) else 0


def _cmd_cortos(args: argparse.Namespace) -> int:
    expediente = leer_expediente(args.dir_episodio, args.narrativa)
    config = cargar_config(args.config)
    gateway = Gateway(config, backend_forzado=args.backend, modelo_forzado=args.modelo)
    carpeta, violaciones = escribir_cortos(gateway, expediente, leer_intenciones())
    print(f"cortos: {carpeta / 'cortos.md'}")
    print(f"errores: {len(errores(violaciones))} · avisos: {len(avisos(violaciones))}")
    return 3 if errores(violaciones) else 0


def _cmd_adoptar(args: argparse.Namespace) -> int:
    for accion in adoptar(args.dir_episodio, args.version, forzar=args.forzar):
        print(accion)
    return 0


def _cmd_evaluar(args: argparse.Namespace) -> int:
    config = cargar_config(args.config)
    gateway = Gateway(config, backend_forzado=args.backend, modelo_forzado=args.modelo)
    return evaluar(
        config, gateway, args.backend, actualizar=args.actualizar_linea_base, ruta_casos=args.casos
    )


def construir_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="guionista",
        description="Motor de ingeniería narrativa: de un expediente investigado a un guion.",
    )
    parser.add_argument("--version", action="version", version=f"guionista {__version__}")
    parser.add_argument(
        "--config",
        type=Path,
        default=RUTA_CONFIG,
        help="otro guionista.toml (por defecto, el del motor)",
    )
    # La misma opción también vale después del subcomando; SUPPRESS evita pisar la global.
    comun = argparse.ArgumentParser(add_help=False)
    comun.add_argument("--config", type=Path, default=argparse.SUPPRESS, help=argparse.SUPPRESS)
    sub = parser.add_subparsers(dest="subcomando", metavar="SUBCOMANDO")

    validar = sub.add_parser(
        "validar-entrada", parents=[comun], help="resume el expediente de un episodio"
    )
    validar.add_argument("dir_episodio", type=Path, help="fabrica/episodios/<id>-<slug>")
    validar.add_argument(
        "--narrativa",
        type=Path,
        default=None,
        help="criterios narrativos (por defecto, los de la skill episodio)",
    )
    validar.set_defaults(funcion=_cmd_validar_entrada)

    diagnostico = sub.add_parser(
        "diagnostico", parents=[comun], help="prueba la conexión con un backend LLM"
    )
    diagnostico.add_argument("--backend", choices=BACKENDS, default=None)
    diagnostico.add_argument("--modelo", default=None)
    diagnostico.set_defaults(funcion=_cmd_diagnostico)

    premisas_p = sub.add_parser(
        "premisas", parents=[comun], help="propone qué video merece existir, antes del expediente"
    )
    premisas_p.add_argument("tema", help="tema o punto de partida, en palabras comunes")
    premisas_p.add_argument("--cantidad", type=int, default=CANTIDAD_POR_DEFECTO)
    premisas_p.add_argument(
        "--datos",
        type=Path,
        default=None,
        help="salida de fabrica/herramientas/curiosidad_datos.py",
    )
    premisas_p.add_argument(
        "--salida",
        type=Path,
        default=RAIZ_REPO / "banco-ideas" / "premisas",
        help="carpeta de salida",
    )
    premisas_p.add_argument("--backend", choices=BACKENDS, default=None)
    premisas_p.add_argument("--modelo", default=None)
    premisas_p.add_argument("--narrativa", type=Path, default=None)
    premisas_p.set_defaults(funcion=_cmd_premisas)

    relato = sub.add_parser(
        "relato", parents=[comun], help="escribe la historia completa de una vez en historia/vN/"
    )
    relato.add_argument("dir_episodio", type=Path, help="fabrica/episodios/<id>-<slug>")
    relato.add_argument("--backend", choices=BACKENDS, default=None)
    relato.add_argument("--modelo", default=None)
    relato.add_argument(
        "--narrativa",
        type=Path,
        default=None,
        help="criterios narrativos (por defecto, los de la skill episodio)",
    )
    relato.add_argument(
        "--referencia",
        type=Path,
        default=None,
        help="transcripción (.md/.txt) de un video ajeno: se toma solo su forma, nunca sus hechos",
    )
    relato.set_defaults(funcion=_cmd_relato)
    cortos = sub.add_parser(
        "cortos",
        parents=[comun],
        help="los tres cortos de una idea (choque, pero, respuesta al final) en historia/vN/",
    )
    cortos.add_argument("dir_episodio", type=Path, help="fabrica/episodios/<id>-<slug>")
    cortos.add_argument("--backend", choices=BACKENDS, default=None)
    cortos.add_argument("--modelo", default=None)
    cortos.add_argument(
        "--narrativa",
        type=Path,
        default=None,
        help="criterios narrativos (por defecto, los de la skill episodio)",
    )
    cortos.set_defaults(funcion=_cmd_cortos)

    plan = sub.add_parser(
        "planear", parents=[comun], help="biblia, hitos, escaleta y aperturas en historia/vN/"
    )
    plan.add_argument("dir_episodio", type=Path, help="fabrica/episodios/<id>-<slug>")
    plan.add_argument("--backend", choices=BACKENDS, default=None)
    plan.add_argument("--modelo", default=None)
    plan.add_argument(
        "--narrativa",
        type=Path,
        default=None,
        help="criterios narrativos (por defecto, los de la skill episodio)",
    )
    plan.set_defaults(funcion=_cmd_planear)

    escribir_p = sub.add_parser(
        "escribir", parents=[comun], help="escribe el guion sobre un plan de historia/vN/"
    )
    escribir_p.add_argument("dir_episodio", type=Path, help="fabrica/episodios/<id>-<slug>")
    escribir_p.add_argument("--version", required=True, help="versión del plan: v1, v2…")
    escribir_p.add_argument("--backend", choices=BACKENDS, default=None)
    escribir_p.add_argument("--modelo", default=None)
    escribir_p.add_argument(
        "--narrativa",
        type=Path,
        default=None,
        help="criterios narrativos (por defecto, los de la skill episodio)",
    )
    escribir_p.set_defaults(funcion=_cmd_escribir)

    adoptar_p = sub.add_parser(
        "adoptar", parents=[comun], help="pasa una versión de historia/ al expediente, con respaldo"
    )
    adoptar_p.add_argument("dir_episodio", type=Path, help="fabrica/episodios/<id>-<slug>")
    adoptar_p.add_argument("version", help="versión de historia/: v1, v2…")
    adoptar_p.add_argument(
        "--forzar", action="store_true", help="adopta aunque el estado del episodio no lo permita"
    )
    adoptar_p.set_defaults(funcion=_cmd_adoptar)

    evaluar_p = sub.add_parser(
        "evaluar", parents=[comun], help="mide los casos y los compara con la línea base"
    )
    evaluar_p.add_argument(
        "--casos", type=Path, default=None, help="otro casos.toml (por defecto, el de [evaluacion])"
    )
    evaluar_p.add_argument("--backend", choices=BACKENDS, default=None)
    evaluar_p.add_argument("--modelo", default=None)
    evaluar_p.add_argument(
        "--actualizar-linea-base",
        action="store_true",
        help="reescribe la línea base de este backend",
    )
    evaluar_p.set_defaults(funcion=_cmd_evaluar)

    revisar = sub.add_parser(
        "revisar", parents=[comun], help="chequea (y juzga) cualquier guion.md"
    )
    revisar.add_argument("ruta_guion", type=Path, help="ruta a un guion.md")
    revisar.add_argument("--fuentes", type=Path, required=True, help="fuentes.md del episodio")
    revisar.add_argument("--backend", choices=BACKENDS, default=None)
    revisar.add_argument("--modelo", default=None)
    revisar.add_argument(
        "--sin-jueces", action="store_true", help="solo chequeos deterministas, sin LLM"
    )
    revisar.set_defaults(funcion=_cmd_revisar)
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = construir_parser()
    args = parser.parse_args(argv)
    if args.subcomando is None:
        parser.print_help(sys.stderr)
        return 2
    try:
        return int(args.funcion(args))
    except (ErrorExpediente, ErrorConfiguracion, ErrorAdopcion) as error:
        print(f"error: {error}", file=sys.stderr)
        return 2
    except ErrorLLM as error:
        print(f"error: backend: {error}", file=sys.stderr)
        return 4
