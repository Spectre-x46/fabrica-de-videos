"""Validación estricta del manifiesto técnico y sus rutas confinadas."""

from datetime import datetime
import json
from pathlib import Path
import re

ESTADOS = {"pendiente", "vigente", "obsoleto", "fallido", "incierto"}


class ErrorDatos(ValueError):
    def __init__(self, codigo, salida=2):
        super().__init__(codigo)
        self.codigo, self.salida = codigo, salida


def exigir(condicion, codigo="manifiesto_invalido"):
    if not condicion:
        raise ErrorDatos(codigo)


def objeto(valor, campos):
    exigir(isinstance(valor, dict))
    exigir(set(campos) <= valor.keys() and not valor.keys() - set(campos) - {"metadata"})
    exigir(isinstance(valor.get("metadata", {}), dict))


def texto(valor):
    exigir(isinstance(valor, str) and bool(valor.strip()))


def hash_valido(valor):
    exigir(isinstance(valor, str) and re.fullmatch("[a-f0-9]{64}", valor) is not None)


def fecha(valor):
    texto(valor)
    try:
        instante = datetime.fromisoformat(valor.replace("Z", "+00:00"))
        exigir(instante.utcoffset() is not None and instante.utcoffset().total_seconds() == 0)
    except ValueError:
        raise ErrorDatos("fecha_invalida") from None


def ruta(episodio, relativa):
    texto(relativa)
    p = Path(relativa)
    exigir(
        not p.is_absolute()
        and ".." not in p.parts
        and p.parts
        and all(not parte.startswith(".env") for parte in p.parts),
        "ruta_invalida",
    )
    destino = (Path(episodio).resolve() / p).resolve()
    exigir(destino.is_relative_to(Path(episodio).resolve()), "ruta_externa")
    exigir(all(not parte.startswith(".env") for parte in destino.parts), "ruta_protegida")
    return destino


def orden(documento):
    """Orden topológico estable; detecta referencias y ciclos sin recursión."""
    entradas = {n["id"] for n in documento["inputs"]}
    pendientes = {n["id"]: n for n in documento["artifacts"]}
    resultado = []
    while pendientes:
        listos = [n for n in pendientes.values() if set(n["inputs"]) <= entradas]
        exigir(bool(listos), "ciclo_o_referencia_inexistente")
        for nodo in listos:
            resultado.append(nodo)
            entradas.add(nodo["id"])
            del pendientes[nodo["id"]]
    return resultado


def validar(documento, episodio):
    objeto(documento, ("schema_version", "episode_id", "inputs", "artifacts", "reviews", "runs"))
    exigir(type(documento["schema_version"]) is int and documento["schema_version"] == 1)
    texto(documento["episode_id"])
    for lista in ("inputs", "artifacts", "reviews", "runs"):
        exigir(isinstance(documento[lista], list))
    # También rechaza NaN/infinito escondidos dentro de metadata.
    try:
        json.dumps(documento, allow_nan=False)
    except (ValueError, TypeError):
        raise ErrorDatos("numero_o_metadata_invalido") from None
    ids, rutas_entrada, rutas_salida = set(), set(), set()
    for nodo in documento["inputs"] + documento["artifacts"]:
        es_input = nodo in documento["inputs"]
        campos = (
            ("id", "path", "sha256", "kind", "provenance")
            if es_input
            else ("id", "scene", "path", "sha256", "config_hash", "inputs", "state")
        )
        objeto(nodo, campos)
        texto(nodo["id"])
        exigir(nodo["id"] not in ids, "id_duplicado")
        ids.add(nodo["id"])
        destino = ruta(episodio, nodo["path"])
        if es_input:
            hash_valido(nodo["sha256"])
            exigir(nodo["kind"] in {"editorial", "voz", "tiempos", "recurso", "config", "codigo"})
            objeto(nodo["provenance"], ("source", "checked_at"))
            texto(nodo["provenance"]["source"])
            fecha(nodo["provenance"]["checked_at"])
            rutas_entrada.add(destino)
        else:
            exigir(destino not in rutas_salida, "salida_duplicada")
            rutas_salida.add(destino)
            exigir(
                Path(nodo["path"]).parts[0] in {"produccion", "audio", "publicacion"},
                "salida_no_tecnica",
            )
            exigir(
                destino != ruta(episodio, "produccion/control/manifiesto.json"), "salida_reservada"
            )
            if nodo["sha256"] is not None:
                hash_valido(nodo["sha256"])
            hash_valido(nodo["config_hash"])
            exigir(nodo["scene"] is None or isinstance(nodo["scene"], str) and bool(nodo["scene"]))
            exigir(isinstance(nodo["inputs"], list))
            for identidad in nodo["inputs"]:
                texto(identidad)
            exigir(len(set(nodo["inputs"])) == len(nodo["inputs"]))
            exigir(nodo["state"] in ESTADOS)
    exigir(not rutas_entrada & rutas_salida, "salida_sobrescribe_input")
    orden(documento)
    artefactos = {n["id"] for n in documento["artifacts"]}
    for lista in ("reviews", "runs"):
        identidades = set()
        for valor in documento[lista]:
            campos = (
                ("id", "artifact_id", "artifact_hash", "author", "at", "decision", "reason")
                if lista == "reviews"
                else (
                    "id",
                    "episode_id",
                    "stage",
                    "state",
                    "started_at",
                    "ended_at",
                    "outputs",
                    "lock_owner",
                )
            )
            objeto(valor, campos)
            texto(valor["id"])
            exigir(valor["id"] not in identidades, "id_duplicado")
            identidades.add(valor["id"])
            if lista == "reviews":
                exigir(valor["artifact_id"] in artefactos, "revision_sin_artefacto")
                hash_valido(valor["artifact_hash"])
                exigir(valor["decision"] in {"pendiente", "aprobada", "rechazada", "obsoleta"})
                for campo in ("author", "reason"):
                    if valor[campo] is not None:
                        texto(valor[campo])
                if valor["at"] is not None:
                    fecha(valor["at"])
                if valor["decision"] in {"aprobada", "rechazada"}:
                    texto(valor["author"])
                    fecha(valor["at"])
            else:
                exigir(valor["episode_id"] == documento["episode_id"])
                texto(valor["stage"])
                exigir(valor["state"] in ESTADOS)
                fecha(valor["started_at"])
                if valor["ended_at"] is not None:
                    fecha(valor["ended_at"])
                exigir(isinstance(valor["outputs"], list) and set(valor["outputs"]) <= artefactos)
                objeto(valor["lock_owner"], ("pid", "host"))
                exigir(type(valor["lock_owner"]["pid"]) is int and valor["lock_owner"]["pid"] > 0)
                texto(valor["lock_owner"]["host"])
    return documento
