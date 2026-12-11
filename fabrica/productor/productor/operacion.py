"""Tiempo humano observado, banco por hashes y capacidad sin históricos inventados."""

from datetime import datetime
import json
import math
import os
from pathlib import Path

from productor.creditos import Diario
from productor.esquemas import ErrorDatos, exigir, fecha, objeto, ruta, texto
from productor.manifiesto import cargar, evaluar
from productor.voz_peticion import canonico


def segura(archivo, extension):
    archivo = Path(archivo).resolve()
    exigir(
        archivo.suffix == extension and not any(p.startswith(".env") for p in archivo.parts),
        "ruta_operacion_invalida",
    )
    return archivo


def leer(archivo):
    try:
        return json.loads(segura(archivo, ".json").read_text())
    except OSError:
        raise ErrorDatos("operacion_entrada_ausente", 3) from None
    except ValueError:
        raise ErrorDatos("operacion_json_invalido") from None


def sesion(datos):
    objeto(
        datos,
        (
            "schema_version",
            "run_id",
            "episode_id",
            "stage",
            "active_minutes",
            "elapsed_minutes",
            "rework_minutes",
            "category",
            "at",
        ),
    )
    exigir(type(datos["schema_version"]) is int and datos["schema_version"] == 1)
    for campo in ("run_id", "episode_id", "stage", "category"):
        texto(datos[campo])
    fecha(datos["at"])
    for campo in ("active_minutes", "elapsed_minutes", "rework_minutes"):
        exigir(
            type(datos[campo]) in (int, float)
            and math.isfinite(datos[campo])
            and datos[campo] >= 0,
            "duracion_sesion_invalida",
        )
    exigir(
        datos["rework_minutes"] <= datos["active_minutes"] <= datos["elapsed_minutes"],
        "duracion_sesion_incoherente",
    )
    return datos


def identidad(datos):
    return tuple(datos[k] for k in ("run_id", "episode_id", "stage", "at"))


def sesiones(registro):
    archivo = segura(registro, ".jsonl")
    if not archivo.exists():
        return []
    resultado, vistos = [], {}
    try:
        lineas = archivo.read_bytes().splitlines(keepends=True)
        for linea in lineas:
            if not linea.endswith(b"\n"):
                raise ErrorDatos("registro_sesion_incompleto", 3)
            valor = sesion(json.loads(linea))
            clave = identidad(valor)
            if clave in vistos:
                exigir(vistos[clave] == valor, "sesion_contradictoria")
                continue
            vistos[clave] = valor
            resultado.append(valor)
    except OSError:
        raise ErrorDatos("registro_sesion_ilegible", 3) from None
    except (ValueError, TypeError, KeyError):
        raise ErrorDatos("registro_sesion_invalido", 3) from None
    return resultado


def registrar(registro, entrada):
    try:
        valor = sesion(leer(entrada))
        anteriores = sesiones(registro)
        repetidos = [s for s in anteriores if identidad(s) == identidad(valor)]
        if repetidos:
            exigir(repetidos[0] == valor, "sesion_contradictoria")
        else:
            archivo = segura(registro, ".jsonl")
            archivo.parent.mkdir(parents=True, exist_ok=True)
            with archivo.open("ab") as salida:
                salida.write((canonico(valor) + "\n").encode())
                salida.flush()
                os.fsync(salida.fileno())
        return dict(schema_version=1, ok=True, run_id=valor["run_id"])
    except (TypeError, KeyError, AttributeError):
        raise ErrorDatos("sesion_invalida") from None


def banco(episodio):
    documento = evaluar(cargar(episodio), episodio)
    roles = documento.get("metadata", {}).get("roles", {})
    if not isinstance(roles, dict) or not {"master", "packaging"} <= roles.keys():
        return documento["episode_id"], False, "roles_entrega_ausentes"
    if roles["master"] == roles["packaging"]:
        return documento["episode_id"], False, "roles_entrega_no_distintos"
    nodos = {n["id"]: n for n in documento["artifacts"]}
    for rol in ("master", "packaging"):
        nodo = nodos.get(roles[rol])
        if not nodo or nodo["state"] != "vigente":
            return documento["episode_id"], False, rol + "_no_vigente"
        if nodo.get("metadata", {}).get("offline"):
            return documento["episode_id"], False, "fixture_no_entregable"
        revisiones = [
            r
            for r in documento["reviews"]
            if r["artifact_id"] == nodo["id"]
            and r["artifact_hash"] == nodo["sha256"]
            and r["decision"] in {"aprobada", "rechazada"}
        ]
        ultima = max(
            revisiones,
            key=lambda r: datetime.fromisoformat(r["at"].replace("Z", "+00:00")),
            default=None,
        )
        if ultima is None or ultima["decision"] != "aprobada":
            return documento["episode_id"], False, rol + "_revision_pendiente_u_obsoleta"
    return documento["episode_id"], True, None


def costos(seleccion, base):
    estimados_caracteres, estimadas_peticiones = 0, 0
    observados, total_intentos, atribucion = [], 0, "propia"
    diarios = seleccion.get("metadata", {}).get("ledgers", [])
    exigir(isinstance(diarios, list))
    for declarado in diarios:
        objeto(declarado, ("episode_path", "path"))
        episodio = (base / declarado["episode_path"]).resolve()
        archivo = ruta(episodio, declarado["path"])
        if not archivo.is_file():
            raise ErrorDatos("diario_consumo_ausente", 3)
        diario = Diario(archivo)
        if diario.incompleto:
            raise ErrorDatos("diario_consumo_incompleto", 4)
        reservados = [e for e in diario.eventos if e["state"] == "reservado"]
        estimados_caracteres += sum(e["estimated"]["characters"] for e in reservados)
        estimadas_peticiones += len(reservados)
        total_intentos += len(diario.ultimos)
        for evento in diario.ultimos.values():
            if evento["observed"]["credits"] is not None:
                observados.append(evento["observed"]["credits"])
            if evento["attribution"] != "propia" or evento["state"] in {"enviado", "incierto"}:
                atribucion = "incierta"
    return dict(
        estimated_characters=estimados_caracteres if diarios else None,
        estimated_requests=estimadas_peticiones if diarios else None,
        estimated_money=None,
        observed_credits=sum(observados)
        if total_intentos and len(observados) == total_intentos
        else None,
        known_observed_credits=sum(observados) if observados else None,
        attribution=atribucion if total_intentos else "incierta",
        historical_cost=None,
    )


def informe(registro, manifiestos, horas_disponibles=None):
    try:
        exigir(
            horas_disponibles is None
            or type(horas_disponibles) in (int, float)
            and math.isfinite(horas_disponibles)
            and horas_disponibles >= 0,
            "horas_disponibles_invalidas",
        )
        datos = sesiones(registro)
        seleccion = leer(manifiestos)
        objeto(seleccion, ("schema_version", "episodes"))
        exigir(
            type(seleccion["schema_version"]) is int
            and seleccion["schema_version"] == 1
            and isinstance(seleccion["episodes"], list)
        )
        entregas, vistos, rutas = [], set(), set()
        base = Path(manifiestos).resolve().parent
        for declarado in seleccion["episodes"]:
            objeto(declarado, ("path",))
            texto(declarado["path"])
            episodio = (base / declarado["path"]).resolve()
            exigir(episodio not in rutas, "episodio_duplicado")
            rutas.add(episodio)
            try:
                identidad_ep, listo, motivo = banco(episodio)
            except ErrorDatos as error:
                if error.salida != 3:
                    raise
                identidad_ep, listo, motivo = episodio.name, False, error.codigo
            exigir(identidad_ep not in vistos, "episodio_duplicado")
            vistos.add(identidad_ep)
            entregas.append(dict(id=identidad_ep, ready=listo, reason=motivo))
        listos = {e["id"] for e in entregas if e["ready"]}
        observados = {
            s["episode_id"]
            for s in datos
            if s.get("metadata", {}).get("measurement_scope") == "episode_complete"
        } & listos
        minutos = [
            sum(s["active_minutes"] for s in datos if s["episode_id"] == ep) for ep in observados
        ]
        minutos = [m for m in minutos if m > 0]
        capacidad = (
            horas_disponibles * 60 / (sum(minutos) / len(minutos))
            if minutos and horas_disponibles is not None
            else None
        )
        exigir(capacidad is None or math.isfinite(capacidad), "capacidad_fuera_de_rango")
        exigir(
            all(
                math.isfinite(sum(s[c] for s in datos))
                for c in ("active_minutes", "elapsed_minutes", "rework_minutes")
            ),
            "tiempos_agregados_fuera_de_rango",
        )
        return dict(
            schema_version=1,
            ok=True,
            active_minutes=sum(s["active_minutes"] for s in datos),
            elapsed_minutes=sum(s["elapsed_minutes"] for s in datos),
            rework_minutes=sum(s["rework_minutes"] for s in datos),
            bank_ready=len(listos),
            weekly_capacity=capacidad,
            capacity_state="estimable" if capacidad is not None else "no_estimable",
            metadata=dict(
                bank=entregas,
                replacement_episodes_measured=len(minutos),
                costs=costos(seleccion, base),
                target_bank=3,
                target_releases_per_week=1,
                historical_hours=None,
                uncertainty="Estimación basada en reposiciones completas declaradas; no promete una cadencia.",
            ),
        )
    except (TypeError, KeyError, AttributeError):
        raise ErrorDatos("operacion_contrato_invalido") from None
