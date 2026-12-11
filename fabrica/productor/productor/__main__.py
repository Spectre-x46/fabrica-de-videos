"""CLI inicial: preflight offline sobre inventario explícito."""

import argparse
import json
import subprocess

from productor.base import preflight
from productor.operacion import registrar as registrar_sesion, informe as informe_operacion
from productor.respaldo import respaldar, recuperar
from productor.comparacion import comparar
from productor.direccion import preparar as preparar_ab
from productor.bloqueos import liberar
from productor.ejecucion import ejecutar, reconciliar
from productor.esquemas import ErrorDatos
from productor.manifiesto import plan
from productor.visual import comprobar as comprobar_visual
from productor.media import ErrorMedia
from productor.creditos import ErrorDiario
from productor.preflight import comprobar, diagnostico


def construir_parser():
    parser = argparse.ArgumentParser(prog="productor")
    commands = parser.add_subparsers(dest="command", required=True)
    command = commands.add_parser("preflight", help="Inventariar inputs explícitos sin red")
    command.add_argument("inventario")
    command.add_argument("--salida", required=True)
    command.add_argument("--modo", choices=("preview", "produccion"))
    command.add_argument("--json", action="store_true")
    command = commands.add_parser("diagnostico", help="Comprobar herramientas locales sin red")
    command.add_argument("--json", action="store_true")
    for nombre in (
        "plan",
        "ejecutar",
        "reanudar",
        "qa-visual",
        "preparar-ab",
        "respaldo",
        "reconciliar",
        "liberar-lock",
    ):
        command = commands.add_parser(nombre)
        command.add_argument("ep")
        command.add_argument("--json", action="store_true")
        if nombre in ("plan", "ejecutar"):
            command.add_argument("--escena", required=nombre == "ejecutar")
        if nombre in ("ejecutar", "reanudar"):
            modos = command.add_mutually_exclusive_group(required=True)
            modos.add_argument("--offline", action="store_true")
            if nombre == "ejecutar":
                modos.add_argument("--real", action="store_true")
                command.add_argument("--presupuesto")
                command.add_argument("--max-caracteres", type=int)
                command.add_argument("--max-peticiones", type=int)
        if nombre in ("reanudar", "liberar-lock"):
            command.add_argument("--run-id", required=True)
        if nombre == "qa-visual":
            command.add_argument("--informe", required=True)
            command.add_argument("--modo", choices=("preview", "produccion"), default="produccion")
        if nombre == "preparar-ab":
            for opcion in ("pasaje", "referencia", "salida"):
                command.add_argument("--" + opcion, required=True)
            command.add_argument("--semilla", type=int, required=True)
        if nombre == "respaldo":
            command.add_argument("--inventario", required=True)
            command.add_argument("--destino", required=True)
        if nombre == "reconciliar":
            command.add_argument("--attempt-id", required=True)
            command.add_argument("--resultado", required=True)
    command = commands.add_parser("comparar")
    for opcion in ("base", "actual", "salida"):
        command.add_argument("--" + opcion, required=True)
    command.add_argument("--json", action="store_true")
    command = commands.add_parser("recuperar")
    command.add_argument("--inventario", required=True)
    command.add_argument("--destino", required=True)
    command.add_argument("--json", action="store_true")
    command = commands.add_parser("operacion")
    operaciones = command.add_subparsers(dest="operacion", required=True)
    for nombre in ("registrar", "informe"):
        sub = operaciones.add_parser(nombre)
        sub.add_argument("--registro", required=True)
        sub.add_argument("--json", action="store_true")
        if nombre == "registrar":
            sub.add_argument("--sesion", required=True)
        else:
            sub.add_argument("--manifiestos", required=True)
            sub.add_argument("--horas-disponibles", type=float, required=True)
    return parser


def main(argv=None):
    args = construir_parser().parse_args(argv)
    if args.command == "preflight":
        report, code = (
            comprobar(args.inventario, args.salida, args.modo)
            if args.modo
            else preflight(args.inventario, args.salida)
        )
    elif args.command in {
        "plan",
        "ejecutar",
        "reanudar",
        "liberar-lock",
        "reconciliar",
        "qa-visual",
        "preparar-ab",
        "comparar",
        "respaldo",
        "recuperar",
        "operacion",
    }:
        try:
            if args.command == "plan":
                report = plan(args.ep, args.escena)
            elif args.command == "operacion":
                report = (
                    registrar_sesion(args.registro, args.sesion)
                    if args.operacion == "registrar"
                    else informe_operacion(args.registro, args.manifiestos, args.horas_disponibles)
                )
            elif args.command == "respaldo":
                report = respaldar(args.ep, args.inventario, args.destino)
            elif args.command == "recuperar":
                report = recuperar(args.inventario, args.destino)
            elif args.command == "comparar":
                report = comparar(args.base, args.actual, args.salida)
            elif args.command == "preparar-ab":
                report = preparar_ab(
                    args.ep, args.pasaje, args.referencia, args.salida, args.semilla
                )
            elif args.command == "qa-visual":
                report, code = comprobar_visual(args.ep, args.informe, args.modo)
                print(json.dumps(report, ensure_ascii=False, sort_keys=True))
                return code
            elif args.command == "ejecutar":
                report = ejecutar(
                    args.ep,
                    args.escena,
                    args.offline,
                    presupuesto=args.presupuesto,
                    max_caracteres=args.max_caracteres,
                    max_peticiones=args.max_peticiones,
                )
            elif args.command == "reanudar":
                report = ejecutar(args.ep, run_id=args.run_id)
            elif args.command == "liberar-lock":
                report = liberar(args.ep, args.run_id)
            else:
                report = reconciliar(args.ep, args.attempt_id, args.resultado)
            code = 0
        except (ErrorDatos, ErrorMedia, ErrorDiario) as error:
            report, code = (
                dict(ok=False, code=error.codigo, stage=args.command, path=None),
                error.salida,
            )
        except (OSError, subprocess.SubprocessError):
            report, code = dict(ok=False, code="fallo_tecnico", stage=args.command, path=None), 3
    elif args.command == "diagnostico":
        report, code = diagnostico(), 0
    else:
        report, code = (
            dict(ok=False, code="capacidad_no_construida", stage=args.command, path=None),
            3,
        )
    print(json.dumps(report, ensure_ascii=False, sort_keys=True))
    return code


if __name__ == "__main__":
    raise SystemExit(main())
