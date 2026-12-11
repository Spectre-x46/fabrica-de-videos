"""Diagnóstico local y comprobaciones de entradas, sin cuentas ni servicios."""

from productor.base import preflight
from productor.entornos import diagnosticar


def diagnostico(raiz=None):
    return diagnosticar(raiz)


def comprobar(inventario, salida, modo):
    """Conservar el inventario inicial y añadir diagnóstico de bloqueo por etapa."""
    informe, codigo = preflight(inventario, salida)
    if codigo:
        informe["stage"] = "preflight"
        if codigo == 3:
            informe["blocks"] = [
                dict(stage="preflight", path=informe.get("path"), code=informe["code"])
            ]
    return informe, codigo


def contrato_cli(parser):
    """Enumerar comandos/flags sin ejecutar capacidades aún no construidas."""
    import argparse

    contratos = {}

    def recorrer(actual, prefijo=""):
        contratos[prefijo or "productor"] = sorted(
            opcion for accion in actual._actions for opcion in accion.option_strings
        )
        for accion in actual._actions:
            if isinstance(accion, argparse._SubParsersAction):
                for nombre, hijo in accion.choices.items():
                    recorrer(hijo, (prefijo + " " + nombre).strip())

    recorrer(parser)
    return contratos
