"""Ejecutar DAG por escena, con checkpoints por nodo y presupuesto vigente."""

from copy import deepcopy
import json
import math
from pathlib import Path
import uuid

from productor import adaptadores
from productor.bloqueos import bloquear, propietario
from productor.creditos import Diario, ErrorDiario
from productor.esquemas import ErrorDatos, orden, ruta
from productor.manifiesto import ahora, cargar, evaluar, guardar, plan, registrar_artefacto
from productor.voz_peticion import huella, escribir_atomico


def comprobar_presupuesto(episodio, escena, presupuesto, max_caracteres, max_peticiones):
    if (
        any(type(n) is not int or n <= 0 for n in (max_caracteres, max_peticiones))
        or not presupuesto
    ):
        raise ErrorDatos("presupuesto_y_limites_obligatorios")
    archivo = Path(presupuesto).resolve()
    if any(p.startswith(".env") for p in archivo.parts):
        raise ErrorDatos("ruta_presupuesto_invalida")
    try:
        aprobado = json.loads(archivo.read_text())
    except (OSError, ValueError):
        raise ErrorDatos("presupuesto_ilegible") from None
    if aprobado != plan(episodio, escena):
        raise ErrorDatos("presupuesto_obsoleto", 3)
    if sum(n["estimated_characters"] for n in aprobado["nodes"]) > max_caracteres:
        raise ErrorDatos("presupuesto_supera_limite", 3)


def ejecutar(
    episodio,
    escena=None,
    offline=True,
    run_id=None,
    presupuesto=None,
    max_caracteres=None,
    max_peticiones=None,
    adaptador=None,
):
    documento = cargar(episodio)
    anteriores = {r["id"]: r for r in documento["runs"]}
    reanudando = run_id is not None
    if reanudando:
        if run_id not in anteriores or not anteriores[run_id].get("metadata", {}).get("offline"):
            raise ErrorDatos("run_offline_ausente", 3)
        escena = anteriores[run_id]["metadata"]["scene"]
    run_id = run_id or uuid.uuid4().hex
    with bloquear(episodio, run_id):
        # Releer bajo lock: otro proceso pudo haber terminado antes de adquirirlo.
        documento = cargar(episodio)
        if not offline:
            comprobar_presupuesto(episodio, escena, presupuesto, max_caracteres, max_peticiones)
        seleccion = plan(episodio, escena)
        if not offline and any(
            n.get("metadata", {}).get("offline")
            for n in documento["artifacts"]
            if n["id"] in {v["id"] for v in seleccion["nodes"]}
        ):
            raise ErrorDatos("fixture_offline_no_promovible", 3)
        seleccionados = {n["id"] for n in seleccion["nodes"]}
        estado = evaluar(documento, episodio)
        for entrada in estado["inputs"]:
            if (
                entrada["id"] in {d for n in seleccion["nodes"] for d in n["depends_on"]}
                and entrada["metadata"]["state"] != "vigente"
            ):
                raise ErrorDatos("input_no_registrado_o_modificado", 3)
        # Persistir invalidaciones antes de recalcular: una aprobación no resucita
        # aunque el adaptador produzca después los mismos bytes.
        documento = deepcopy(estado)
        run = (
            deepcopy(anteriores[run_id])
            if reanudando
            else dict(
                id=run_id,
                episode_id=documento["episode_id"],
                stage="escena",
                state="pendiente",
                started_at=ahora(),
                ended_at=None,
                outputs=[],
                lock_owner={k: v for k, v in propietario(run_id).items() if k != "run_id"},
                metadata=dict(scene=escena, offline=offline),
            )
        )
        run.update(state="pendiente", ended_at=None)
        run["metadata"]["plan_hash"] = huella(seleccion)
        documento["runs"] = [r for r in documento["runs"] if r["id"] != run_id] + [run]
        guardar(episodio, documento)
        resultados = []
        try:
            for nodo in orden(estado):
                if nodo["id"] not in seleccionados:
                    continue
                if nodo["state"] == "vigente":
                    resultados.append(dict(id=nodo["id"], state="vigente", reused=True))
                    continue
                original = next(n for n in documento["artifacts"] if n["id"] == nodo["id"])
                config = original.get("metadata", {}).get("config")
                if not isinstance(config, dict):
                    raise ErrorDatos("config_adapter_ausente")
                try:
                    ejecutar_nodo = adaptador or adaptadores.ejecutar
                    evidencia = ejecutar_nodo(
                        episodio, original, offline, run_id, max_caracteres, max_peticiones
                    )
                    documento = registrar_artefacto(
                        documento,
                        episodio,
                        original["id"],
                        original["scene"],
                        original["path"],
                        original["inputs"],
                        config,
                    )
                    actualizado = next(
                        n for n in documento["artifacts"] if n["id"] == original["id"]
                    )
                    actualizado["metadata"].update(offline=offline, execution=evidencia)
                except BaseException as error:
                    original["state"] = (
                        "incierto" if getattr(error, "salida", None) == 4 else "fallido"
                    )
                    raise
                run = next(r for r in documento["runs"] if r["id"] == run_id)
                if original["id"] not in run["outputs"]:
                    run["outputs"].append(original["id"])
                guardar(episodio, documento)
                resultados.append(dict(id=original["id"], state="vigente", reused=False))
            run["state"], run["ended_at"] = "vigente", ahora()
            guardar(episodio, documento)
        except BaseException as error:
            run["state"] = "incierto" if getattr(error, "salida", None) == 4 else "fallido"
            run["ended_at"] = ahora()
            guardar(episodio, documento)
            raise
    return dict(schema_version=1, ok=True, run_id=run_id, nodes=resultados, state=run["state"])


def reconciliar(episodio, attempt_id, resultado):
    with bloquear(episodio, "conciliacion-" + uuid.uuid4().hex):
        return _reconciliar(episodio, attempt_id, resultado)


def _reconciliar(episodio, attempt_id, resultado):
    """Ingesta explícita de evidencia; jamás reenvía una petición incierta."""
    archivo = Path(resultado).resolve()
    if any(p.startswith(".env") for p in archivo.parts):
        raise ErrorDatos("ruta_conciliacion_invalida")
    try:
        datos = json.loads(archivo.read_text())
    except (OSError, ValueError):
        raise ErrorDatos("conciliacion_ilegible") from None
    if not isinstance(datos, dict) or set(datos) != {"state", "source", "observed"}:
        raise ErrorDatos("conciliacion_invalida")
    if (
        datos["state"] not in {"completado", "fallido"}
        or not isinstance(datos["source"], str)
        or not datos["source"].strip()
    ):
        raise ErrorDatos("conciliacion_invalida")
    observados = datos["observed"]
    if (
        not isinstance(observados, dict)
        or set(observados) != {"credits", "account_balance"}
        or any(
            v is not None and (type(v) not in (int, float) or not math.isfinite(v) or v < 0)
            for v in observados.values()
        )
    ):
        raise ErrorDatos("consumo_observado_invalido")
    try:
        diario = Diario(ruta(episodio, "produccion/control/intentos.jsonl"))
        if diario.incompleto:
            if diario.ultimos.get(attempt_id, {}).get("state") not in {"enviado", "incierto"}:
                raise ErrorDatos("cola_no_conciliable", 4)
            original = diario.ruta.read_bytes()
            respaldo = diario.ruta.with_name("intentos.truncado-" + uuid.uuid4().hex + ".jsonl")
            escribir_atomico(respaldo, original)
            escribir_atomico(diario.ruta, b"".join(original.splitlines(keepends=True)[:-1]))
            diario = Diario(diario.ruta)
        if diario.ultimos.get(attempt_id, {}).get("state") == "enviado":
            diario.cambiar(attempt_id, "incierto", "conciliacion_explicita_tras_interrupcion")
        diario.conciliar(
            attempt_id, datos["state"], {"source": datos["source"], "observed": datos["observed"]}
        )
    except ErrorDiario as error:
        raise ErrorDatos(error.codigo, error.salida) from None
    return dict(schema_version=1, ok=True, attempt_id=attempt_id)
