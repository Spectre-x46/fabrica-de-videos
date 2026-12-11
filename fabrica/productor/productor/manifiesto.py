"""DAG, procedencia e invalidación selectiva sin tocar el expediente editorial."""

from copy import deepcopy
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path

from productor.esquemas import ErrorDatos, orden, ruta, validar
from productor.voz_peticion import canonico, escribir_atomico, huella


def ahora():
    return datetime.now(timezone.utc).isoformat()


def sha_archivo(archivo):
    try:
        with Path(archivo).open("rb") as entrada:
            return hashlib.file_digest(entrada, "sha256").hexdigest()
    except OSError:
        return None


def nuevo(identidad):
    return dict(
        schema_version=1, episode_id=identidad, inputs=[], artifacts=[], reviews=[], runs=[]
    )


def validar_datos(documento, episodio):
    try:
        return validar(documento, episodio)
    except (TypeError, KeyError, AttributeError):
        raise ErrorDatos("manifiesto_invalido") from None


def ubicacion(episodio):
    return ruta(episodio, "produccion/control/manifiesto.json")


def cargar(episodio):
    archivo = ubicacion(episodio)
    try:
        documento = json.loads(archivo.read_text())
    except FileNotFoundError:
        raise ErrorDatos("manifiesto_ausente", 3) from None
    except OSError:
        raise ErrorDatos("manifiesto_ilegible", 3) from None
    except ValueError:
        raise ErrorDatos("manifiesto_invalido") from None
    return validar_datos(documento, episodio)


def guardar(episodio, documento):
    validar_datos(documento, episodio)
    try:
        escribir_atomico(ubicacion(episodio), (canonico(documento) + "\n").encode())
    except OSError:
        raise ErrorDatos("manifiesto_no_escrito", 3) from None


def registrar_input(documento, episodio, identidad, relativa, tipo, fuente):
    resultado = deepcopy(documento)
    digest = sha_archivo(ruta(episodio, relativa))
    if digest is None:
        raise ErrorDatos("input_ausente", 3)
    nodo = dict(
        id=identidad,
        path=relativa,
        sha256=digest,
        kind=tipo,
        provenance=dict(source=fuente, checked_at=ahora()),
    )
    resultado["inputs"] = (
        [nodo if n["id"] == identidad else n for n in resultado["inputs"]]
        if any(n["id"] == identidad for n in resultado["inputs"])
        else resultado["inputs"] + [nodo]
    )
    return validar_datos(resultado, episodio)


def registrar_artefacto(documento, episodio, identidad, escena, relativa, dependencias, config):
    """Registrar solo después de que el adaptador haya validado su salida."""
    resultado = deepcopy(documento)
    actual = evaluar(documento, episodio)
    por_id = {n["id"]: n for n in actual["inputs"] + actual["artifacts"]}
    if any(
        d not in por_id
        or por_id[d].get("state", por_id[d].get("metadata", {}).get("state")) != "vigente"
        for d in dependencias
    ):
        raise ErrorDatos("dependencia_no_vigente", 3)
    digest = sha_archivo(ruta(episodio, relativa))
    if digest is None:
        raise ErrorDatos("artefacto_ausente", 3)
    nodo = dict(
        id=identidad,
        scene=escena,
        path=relativa,
        sha256=digest,
        config_hash=huella(config),
        inputs=list(dependencias),
        state="vigente",
        metadata=dict(
            config=deepcopy(config), input_hashes={d: por_id[d]["sha256"] for d in dependencias}
        ),
    )
    resultado["artifacts"] = (
        [nodo if n["id"] == identidad else n for n in resultado["artifacts"]]
        if any(n["id"] == identidad for n in resultado["artifacts"])
        else resultado["artifacts"] + [nodo]
    )
    return validar_datos(resultado, episodio)


def evaluar(documento, episodio):
    """Copia evaluada: jamás modifica hashes basales ni aprueba revisiones."""
    validar_datos(documento, episodio)
    resultado = deepcopy(documento)
    estados, hashes = {}, {}
    for entrada in resultado["inputs"]:
        real = sha_archivo(ruta(episodio, entrada["path"]))
        estados[entrada["id"]] = "vigente" if real == entrada["sha256"] else "obsoleto"
        hashes[entrada["id"]] = real
        entrada.setdefault("metadata", {})["observed_hash"] = real
        entrada.setdefault("metadata", {}).update(
            state=estados[entrada["id"]],
            reason=None if estados[entrada["id"]] == "vigente" else "input_modificado_o_ausente",
        )
    for nodo in orden(resultado):
        razon = None
        real = sha_archivo(ruta(episodio, nodo["path"]))
        datos = nodo.setdefault("metadata", {})
        datos["observed_hash"] = real
        if nodo["state"] != "vigente":
            razon = "estado_" + nodo["state"]
        elif any(estados[d] != "vigente" for d in nodo["inputs"]):
            razon = "dependencia_obsoleta"
        elif datos.get("input_hashes") != {d: hashes[d] for d in nodo["inputs"]}:
            razon = "procedencia_modificada_o_incompleta"
        elif "config" not in datos or huella(datos["config"]) != nodo["config_hash"]:
            razon = "config_modificada_o_incompleta"
        elif real is None or real != nodo["sha256"]:
            razon = "artefacto_modificado_o_ausente"
        if razon and nodo["state"] == "vigente":
            nodo["state"] = "obsoleto"
        nodo.setdefault("metadata", {})["reason"] = razon
        estados[nodo["id"]], hashes[nodo["id"]] = nodo["state"], real
    for revision in resultado["reviews"]:
        identidad = revision["artifact_id"]
        if estados[identidad] != "vigente" or hashes[identidad] != revision["artifact_hash"]:
            revision["decision"] = "obsoleta"
            revision.setdefault("metadata", {})["reason"] = "revision_obsoleta"
    return resultado


def plan(episodio, escena=None):
    documento = evaluar(cargar(episodio), episodio)
    nodos = orden(documento)
    seleccionados = {n["id"] for n in nodos if escena is None or n["scene"] == escena}
    if escena is not None and not seleccionados:
        raise ErrorDatos("escena_ausente", 3)
    for nodo in reversed(nodos):
        if nodo["id"] in seleccionados:
            seleccionados.update(nodo["inputs"])
    salida = []
    for nodo in nodos:
        if nodo["id"] not in seleccionados:
            continue
        caracteres = nodo.get("metadata", {}).get("estimated_characters", 0)
        if type(caracteres) is not int or caracteres < 0:
            raise ErrorDatos("estimacion_invalida")
        salida.append(
            dict(
                id=nodo["id"],
                scene=nodo["scene"],
                state=nodo["state"],
                reason=nodo.get("metadata", {}).get("reason"),
                depends_on=nodo["inputs"],
                estimated_characters=0 if nodo["state"] == "vigente" else caracteres,
            )
        )
    return dict(
        schema_version=1,
        ok=True,
        nodes=salida,
        estimated_money=None,
        metadata=dict(
            reviews=documento["reviews"],
            inputs=documento["inputs"],
            manifest_hash=huella(cargar(episodio)),
            observed_hashes={
                n["id"]: n["metadata"]["observed_hash"]
                for n in documento["inputs"] + documento["artifacts"]
            },
        ),
    )
