"""Comparar evidencia técnica y preparar pilotos sin inferir causalidad ni gusto."""

import json
import math
from pathlib import Path
import re
import tempfile

from productor.esquemas import ErrorDatos, exigir, fecha, objeto, ruta, texto
from productor.manifiesto import sha_archivo
from productor.media import publicar
from productor.voz_peticion import canonico


def leer(archivo):
    exigir(not any(p.startswith(".env") for p in Path(archivo).resolve().parts), "ruta_protegida")
    try:
        return json.loads(Path(archivo).read_text())
    except OSError:
        raise ErrorDatos("comparacion_input_ausente", 3) from None
    except ValueError:
        raise ErrorDatos("comparacion_json_invalido") from None


def validar_piloto(ficha, episodio):
    objeto(
        ficha,
        (
            "schema_version",
            "episode_id",
            "scene",
            "question",
            "information",
            "emotion",
            "visible_action",
            "sound_pause",
            "evidence_ids",
            "recreation",
            "resource_ids",
            "anchor_ids",
            "state",
        ),
    )
    exigir(type(ficha["schema_version"]) is int and ficha["schema_version"] == 1)
    exigir(ficha["scene"] in {"S01", "S03"})
    exigir(ficha["state"] in {"pendiente", "listo", "bloqueado"})
    exigir(type(ficha["recreation"]) is bool)
    for campo in (
        "episode_id",
        "question",
        "information",
        "emotion",
        "visible_action",
        "sound_pause",
    ):
        texto(ficha[campo])
    for campo in ("evidence_ids", "resource_ids", "anchor_ids"):
        exigir(isinstance(ficha[campo], list) and len(ficha[campo]) == len(set(ficha[campo])))
        for identidad in ficha[campo]:
            texto(identidad)
    metadata = ficha.get("metadata", {})
    exigir(type(metadata.get("factual")) is bool, "ficha_debe_declarar_hechos")
    if metadata["factual"] and not ficha["evidence_ids"]:
        raise ErrorDatos("piloto_hecho_sin_fuente", 3)
    if ficha["evidence_ids"]:
        fuentes = ruta(episodio, "fuentes.md")
        try:
            contenido = fuentes.read_text()
        except OSError:
            raise ErrorDatos("piloto_fuentes_ausentes", 3) from None
        if any(
            not re.search(r"(?<![\w-])" + re.escape(i) + r"(?![\w-])", contenido)
            for i in ficha["evidence_ids"]
        ):
            raise ErrorDatos("piloto_fuente_inexistente", 3)
    recursos = metadata.get("resources", {})
    exigir(isinstance(recursos, dict))
    for identidad in ficha["resource_ids"]:
        recurso = recursos.get(identidad)
        if not isinstance(recurso, dict) or set(recurso) != {"path", "sha256"}:
            raise ErrorDatos("piloto_recurso_faltante", 3)
        if (
            sha_archivo(ruta(episodio, recurso["path"])) != recurso["sha256"]
            or recurso["sha256"] is None
        ):
            raise ErrorDatos("piloto_recurso_obsoleto_o_ausente", 3)
    if ficha["anchor_ids"]:
        tiempos = metadata.get("timing", {})
        exigir(isinstance(tiempos, dict) and set(tiempos) == {"path", "sha256"})
        archivo = ruta(episodio, tiempos["path"])
        if sha_archivo(archivo) != tiempos["sha256"]:
            raise ErrorDatos("piloto_anclas_obsoletas", 3)
        datos = leer(archivo)
        if not set(ficha["anchor_ids"]) <= datos.get("anclas", {}).keys():
            raise ErrorDatos("piloto_ancla_ausente", 3)
    continuidad = metadata.get("continuity", {})
    exigir(
        isinstance(continuidad, dict) and set(continuidad) == {"S04", "S06", "S05"},
        "continuidad_piloto_incompleta",
    )
    for enlace in continuidad.values():
        objeto(enlace, ("path", "sha256", "purpose"))
        texto(enlace["purpose"])
        if (
            sha_archivo(ruta(episodio, enlace["path"])) != enlace["sha256"]
            or enlace["sha256"] is None
        ):
            raise ErrorDatos("continuidad_piloto_obsoleta", 3)
    revision = metadata.get("review")
    if revision:
        objeto(revision, ("path", "sha256", "decision", "author", "at"))
        if (
            revision["sha256"] is None
            or sha_archivo(ruta(episodio, revision["path"])) != revision["sha256"]
        ):
            raise ErrorDatos("revision_piloto_obsoleta", 3)
        exigir(revision["decision"] in {"pendiente", "aprobada", "rechazada"})
        if ficha["state"] == "listo" and revision["decision"] != "aprobada":
            raise ErrorDatos("piloto_revision_pendiente", 3)
        if revision["decision"] in {"aprobada", "rechazada"}:
            texto(revision["author"])
            fecha(revision["at"])
    elif ficha["state"] == "listo":
        raise ErrorDatos("piloto_sin_revision", 3)
    return ficha


def validar_metrica(metrica, episodio, evidencias):
    objeto(metrica, ("name", "value", "unit", "source", "checked_at", "range", "uncertainty"))
    for campo in ("name", "unit", "uncertainty"):
        texto(metrica[campo])
    valor = metrica["value"]
    exigir(valor is None or type(valor) in (int, float) and math.isfinite(valor))
    rango = metrica["range"]
    exigir(
        rango is None
        or isinstance(rango, list)
        and len(rango) == 2
        and all(type(v) in (int, float) and math.isfinite(v) for v in rango)
        and rango[0] <= rango[1]
    )
    if valor is None:
        exigir(metrica["source"] is None and metrica["checked_at"] is None and rango is None)
    else:
        texto(metrica["source"])
        fecha(metrica["checked_at"])
        evidencia = evidencias.get(metrica["name"])
        exigir(
            isinstance(evidencia, dict) and set(evidencia) == {"sha256", "field"},
            "metrica_sin_procedencia",
        )
        archivo = ruta(episodio, metrica["source"])
        if sha_archivo(archivo) != evidencia["sha256"] or evidencia["sha256"] is None:
            raise ErrorDatos("metrica_fuente_obsoleta", 3)
        observado = leer(archivo)
        exigir(isinstance(evidencia["field"], list) and bool(evidencia["field"]))
        for clave in evidencia["field"]:
            observado = observado[clave]
        exigir(
            type(observado) in (int, float) and observado == valor,
            "metrica_no_corresponde_a_fuente",
        )
    return metrica


def preparar_episodio(archivo):
    documento = leer(archivo)
    objeto(documento, ("schema_version", "episode_id", "metrics", "pilots"))
    exigir(type(documento["schema_version"]) is int and documento["schema_version"] == 1)
    texto(documento["episode_id"])
    metadata = documento.get("metadata", {})
    texto(metadata.get("episode_path"))
    episodio = Path(metadata["episode_path"]).resolve()
    exigir(isinstance(documento["metrics"], list) and isinstance(documento["pilots"], list))
    metricas = [
        validar_metrica(m, episodio, metadata.get("metric_evidence", {}))
        for m in documento["metrics"]
    ]
    exigir(len({m["name"] for m in metricas}) == len(metricas), "metrica_duplicada")
    for nombre, unidad in (
        ("human_hours", "h"),
        ("voice_identity", "valoracion_humana"),
        ("voice_emotion", "valoracion_humana"),
    ):
        if nombre not in {m["name"] for m in metricas}:
            metricas.append(
                dict(
                    name=nombre,
                    value=None,
                    unit=unidad,
                    source=None,
                    checked_at=None,
                    range=None,
                    uncertainty="sin_medicion_disponible",
                )
            )
    exigir(
        {f.get("scene") for f in documento["pilots"]} == {"S01", "S03"}
        and len(documento["pilots"]) == 2,
        "pilotos_incompletos",
    )
    fichas = [validar_piloto(f, episodio) for f in documento["pilots"]]
    exigir(all(f["episode_id"] == documento["episode_id"] for f in fichas))
    return dict(
        id=documento["episode_id"], metrics=metricas, pilot_ids=[f["scene"] for f in fichas]
    ), fichas


def comparar(base, actual, salida):
    try:
        a, pilotos_a = preparar_episodio(base)
        b, pilotos_b = preparar_episodio(actual)
        exigir(a["id"] != b["id"], "comparacion_requiere_dos_episodios")
        destino = Path(salida).resolve()
        exigir(
            destino.suffix == ".json"
            and destino not in {Path(base).resolve(), Path(actual).resolve()}
            and not any(p.startswith(".env") for p in destino.parts),
            "salida_comparacion_invalida",
        )
        raices = [Path(__file__).resolve().parents[3] / ".cache-productor"] + [
            (Path(leer(f)["metadata"]["episode_path"]).resolve() / "produccion/control")
            for f in (base, actual)
        ]
        exigir(
            any(destino.is_relative_to(raiz) for raiz in raices), "salida_comparacion_no_tecnica"
        )
        resultado = dict(
            schema_version=1,
            episodes=[a, b],
            causality_claim=False,
            metadata=dict(
                pilots=pilotos_a + pilotos_b,
                creative_review="pendiente",
                note="Temas distintos no aíslan el efecto de las mejoras; A/B del mismo texto permite comparar voz.",
            ),
        )
        destino.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(dir=destino.parent) as temp:
            temporal = Path(temp) / "comparacion.json"
            temporal.write_text(canonico(resultado) + "\n")
            publicar({destino: temporal})
        return resultado
    except (KeyError, TypeError, AttributeError, IndexError):
        raise ErrorDatos("comparacion_contrato_invalido") from None
