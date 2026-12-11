#!/usr/bin/env python3
"""Gate offline reproducible. Construcción comprueba 17 checkpoints; final exige 18."""

import argparse
import hashlib
import json
from pathlib import Path
import re
import shlex
import subprocess
import sys

from productor.voz_peticion import escribir_atomico

RAIZ = Path(__file__).resolve().parents[2]


class ErrorGate(ValueError):
    pass


def validar_suite(codigo, salida):
    encontrados = re.findall(r"Ran ([0-9]+) tests?", salida)
    if (
        codigo
        or len(encontrados) != 1
        or int(encontrados[0]) == 0
        or re.search(r"\bskipped\b", salida, re.I)
        or not re.search(r"^OK\b", salida, re.M)
    ):
        raise ErrorGate("suite_fallida_vacia_o_con_skips")
    return int(encontrados[0])


def ejecutar(argumentos):
    try:
        return subprocess.run(
            argumentos, cwd=RAIZ, capture_output=True, text=True, timeout=240, check=False
        )
    except (OSError, subprocess.SubprocessError):
        raise ErrorGate("comando_no_disponible_o_timeout") from None


def checkpoints(tareas, final):
    if len(tareas) != 18 or len({t["id"] for t in tareas}) != 18:
        raise ErrorGate("blueprint_incompleto")
    resultado = []
    for indice, tarea in enumerate(tareas, 1):
        if indice == 18 and not final:
            if tarea["status"] not in {"in_progress", "done"}:
                raise ErrorGate("integracion_no_iniciada")
            continue
        if tarea["status"] != "done" or not tarea["checkpoint"].startswith(
            f"av-step-{indice:02d}-"
        ):
            raise ErrorGate("tarea_o_checkpoint_incompleto")
        referencia = "refs/tags/" + tarea["checkpoint"]
        revision = ejecutar(["git", "rev-parse", "--verify", referencia + "^{commit}"])
        if (
            revision.returncode
            or ejecutar(["git", "merge-base", "--is-ancestor", referencia, "HEAD"]).returncode
        ):
            raise ErrorGate("checkpoint_ausente_o_ajeno")
        archivos = ejecutar(
            ["git", "show", "--format=", "--name-only", referencia]
        ).stdout.splitlines()
        if not archivos or not set(archivos) <= set(tarea["files"]):
            raise ErrorGate("checkpoint_fuera_del_alcance")
        resultado.append(
            dict(task=tarea["id"], tag=tarea["checkpoint"], commit=revision.stdout.strip())
        )
    return resultado


def preservar_editoriales():
    """Baseline local opcional del arranque; no congela futuros guiones en Git."""
    archivo = RAIZ / ".cache-productor/baseline-inicio.json"
    if not archivo.is_file():
        return dict(state="baseline_local_no_registrada", checked_files=0)
    baseline = json.loads(archivo.read_text())
    comprobados = 0
    for relativa, esperado in baseline.items():
        if not relativa.startswith("fabrica/episodios/"):
            continue
        destino = (RAIZ / relativa).resolve()
        if not destino.is_relative_to(RAIZ / "fabrica/episodios") or any(
            p.startswith(".env") for p in destino.parts
        ):
            raise ErrorGate("baseline_invalida")
        if hashlib.sha256(destino.read_bytes()).hexdigest() != esperado:
            raise ErrorGate("expediente_editorial_modificado")
        comprobados += 1
    if not comprobados:
        raise ErrorGate("baseline_editorial_vacia")
    return dict(state="preservados", checked_files=comprobados)


def aceptar(final=False):
    tareas = json.loads((RAIZ / "blueprints/fabrica-audiovisual/tasks.json").read_text())
    resultado = dict(
        schema_version=1,
        ok=False,
        build_ready=False,
        production_approved=False,
        mode="final" if final else "construccion",
        checks=[],
        producer_tests=0,
        guionista_tests=0,
        pending_human=[
            "escucha_identidad_emocion_naturalidad",
            "pilotos_S01_S03",
            "QA_real_browser",
            "licencias_creditos",
            "subtitulos_empaque",
        ],
    )
    try:
        resultado["checkpoints"] = checkpoints(tareas, final)
        resultado["editorial_preservation"] = preservar_editoriales()
        for indice in range(1, 19):
            if len(list((RAIZ / "fabrica/productor/tests").glob(f"test_{indice:02d}_*.py"))) != 1:
                raise ErrorGate("suite_requerida_ausente_o_ambigua")
        comandos = []
        for tarea in tareas:
            for comando in tarea["verify"]:
                if "fabrica/productor/aceptar.py" not in comando and comando not in comandos:
                    comandos.append(comando)
        comandos += [
            ".venv-guionista/bin/python -I -m pytest fabrica/guionista/tests -q",
            ".venv-guionista/bin/ruff check fabrica/guionista",
            ".venv-guionista/bin/ruff format --check fabrica/guionista",
            ".venv-guionista/bin/ruff check --config fabrica/productor/ruff.toml fabrica/productor/productor fabrica/productor/tests fabrica/productor/aceptar.py",
            ".venv-guionista/bin/ruff format --check --config fabrica/productor/ruff.toml fabrica/productor/productor fabrica/productor/tests fabrica/productor/aceptar.py",
            "git diff --check",
        ]
        suites = set()
        for comando in comandos:
            print("gate: " + comando, file=sys.stderr, flush=True)
            proceso = ejecutar(shlex.split(comando))
            registro = dict(
                command=comando,
                exit_code=proceso.returncode,
                stdout=proceso.stdout,
                stderr=proceso.stderr,
            )
            resultado["checks"].append(registro)
            if "-m unittest" in comando:
                resultado["producer_tests"] += validar_suite(
                    proceso.returncode, proceso.stdout + proceso.stderr
                )
                suites.add(comando)
            elif "-m pytest" in comando:
                encontrados = re.findall(r"([0-9]+) passed", proceso.stdout)
                if (
                    proceso.returncode
                    or not encontrados
                    or int(encontrados[-1]) == 0
                    or "skipped" in proceso.stdout
                ):
                    raise ErrorGate("guionista_fallido_vacio_o_con_skips")
                resultado["guionista_tests"] = int(encontrados[-1])
            elif proceso.returncode:
                raise ErrorGate("verificacion_fallida")
        if len(suites) != 18:
            raise ErrorGate("faltan_suites_del_blueprint")
        resultado.update(ok=True, build_ready=True)
    except (ErrorGate, OSError, ValueError, KeyError, TypeError) as error:
        resultado["error"] = str(error) if isinstance(error, ErrorGate) else "entrada_gate_invalida"
    destino = (
        RAIZ
        / ".cache-productor"
        / ("aceptacion-final.json" if final else "aceptacion-construccion.json")
    )
    escribir_atomico(destino, (json.dumps(resultado, ensure_ascii=False, indent=2) + "\n").encode())
    resumen = {k: v for k, v in resultado.items() if k not in {"checks", "checkpoints"}}
    resumen.update(
        report_path=str(destino),
        checks_run=len(resultado["checks"]),
        checkpoints_verified=len(resultado.get("checkpoints", [])),
    )
    print(json.dumps(resumen, ensure_ascii=False, sort_keys=True))
    return 0 if resultado["build_ready"] else 3


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    modos = parser.add_mutually_exclusive_group(required=True)
    modos.add_argument(
        "--sin-checkpoints",
        action="store_true",
        help="gate construcción: omite solo checkpoint propio del paso18",
    )
    modos.add_argument("--final", action="store_true", help="exige las 18 tareas y checkpoints")
    return aceptar(parser.parse_args().final)


if __name__ == "__main__":
    raise SystemExit(main())
