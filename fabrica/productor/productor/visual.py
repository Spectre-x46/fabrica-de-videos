"""QA con procedencia, resultados por herramienta y fotogramas del render vigente."""

import json
from pathlib import Path
import shutil
import subprocess
import tempfile
import uuid

from productor.entornos import diagnosticar
from productor.esquemas import ErrorDatos, exigir, hash_valido, objeto, ruta, texto
from productor.hallazgos import intervalo, parsear
from productor.manifiesto import sha_archivo
from productor.media import duracion, flujo_unico, sondear
from productor.voz_peticion import canonico, escribir_atomico


def sha(archivo):
    valor = sha_archivo(archivo)
    if valor is None:
        raise ErrorDatos("evidencia_ausente", 3)
    return valor


def leer(archivo):
    if any(p.startswith(".env") for p in Path(archivo).resolve().parts):
        raise ErrorDatos("ruta_informe_protegida")
    try:
        return json.loads(Path(archivo).read_text())
    except OSError:
        raise ErrorDatos("informe_qa_ausente", 3) from None
    except ValueError:
        raise ErrorDatos("informe_qa_invalido") from None


def fuentes(documento, episodio, segundos):
    fuentes = documento["metadata"].get("sources")
    exigir(isinstance(fuentes, list) and len(fuentes) == 3, "fuentes_qa_incompletas")
    vistos, hallazgos, coberturas = set(), [], []
    for fuente in fuentes:
        objeto(fuente, ("kind", "path", "sha256"))
        tipo = fuente["kind"]
        exigir(tipo in {"texto", "camara", "quietud"} and tipo not in vistos)
        vistos.add(tipo)
        archivo = ruta(episodio, fuente["path"])
        hash_valido(fuente["sha256"])
        if sha(archivo) != fuente["sha256"]:
            raise ErrorDatos("fuente_qa_obsoleta", 3)
        datos = leer(archivo)
        campo = "render_hash" if tipo == "quietud" else "source_hash"
        esperado = documento["render_hash"] if tipo == "quietud" else documento["config_hash"]
        if datos.get(campo) != esperado:
            raise ErrorDatos("procedencia_qa_obsoleta_o_ausente", 3)
        cobertura = datos.get("coverage")
        objeto(cobertura, ("start", "end", "sample_times"))
        intervalo(cobertura["start"], cobertura["end"], segundos)
        exigir(isinstance(cobertura["sample_times"], list))
        exigir(
            cobertura["start"] == 0 and abs(cobertura["end"] - segundos) < 0.05,
            "cobertura_qa_incompleta",
        )
        tiempos = cobertura["sample_times"]
        for t in tiempos:
            intervalo(t, t, segundos)
        exigir(tiempos == sorted(set(tiempos)))
        if tipo in {"texto", "quietud"}:
            exigir(bool(tiempos), "cobertura_qa_incompleta")
            paso = datos.get("paso", 0.1)
            exigir(type(paso) in (int, float) and 0 < paso <= 0.5)
            bordes = [0, *tiempos, segundos]
            exigir(
                all(b - a <= paso + 0.051 for a, b in zip(bordes, bordes[1:])),
                "cobertura_qa_incompleta",
            )
            coberturas.extend(tiempos)
        hallazgos.extend(parsear(tipo, datos, documento["scene"], segundos))
    return hallazgos, sorted(set(coberturas))


def contexto(documento, episodio):
    objeto(
        documento,
        (
            "schema_version",
            "scene",
            "render_hash",
            "config_hash",
            "coverage",
            "findings",
            "exceptions",
        ),
    )
    exigir(type(documento["schema_version"]) is int and documento["schema_version"] == 1)
    texto(documento["scene"])
    exigir("metadata" in documento)
    hash_valido(documento["render_hash"])
    hash_valido(documento["config_hash"])
    render = ruta(episodio, documento["metadata"].get("render_path"))
    config = ruta(episodio, documento["metadata"].get("config_path"))
    if sha(render) != documento["render_hash"] or sha(config) != documento["config_hash"]:
        raise ErrorDatos("render_o_config_obsoleto", 3)
    inventario = leer(config)
    exigir(
        isinstance(inventario, dict)
        and inventario.get("schema_version") == 1
        and isinstance(inventario.get("archivos"), list),
        "inventario_qa_invalido",
    )
    exigir(
        any(n.get("path") == "index.html" for n in inventario["archivos"]),
        "inventario_qa_incompleto",
    )
    for recurso in inventario["archivos"]:
        if sha(ruta(config.parent, recurso["path"])) != recurso["sha256"]:
            raise ErrorDatos("recurso_qa_obsoleto", 3)
    datos = sondear(render)
    segundos = duracion(datos, flujo_unico(datos, "video"))
    return render, segundos


def comprobar(episodio, informe, modo="produccion"):
    try:
        documento = leer(informe)
        render, segundos = contexto(documento, episodio)
        esperados, muestras = fuentes(documento, episodio, segundos)
        objeto(documento["coverage"], ("start", "end", "sample_times"))
        exigir(
            documento["coverage"] == dict(start=0, end=segundos, sample_times=muestras),
            "cobertura_qa_no_corresponde",
        )
        exigir(
            isinstance(documento["findings"], list) and isinstance(documento["exceptions"], list)
        )
        observados = []
        for hallazgo in documento["findings"]:
            objeto(
                hallazgo,
                (
                    "id",
                    "kind",
                    "severity",
                    "start",
                    "end",
                    "rule",
                    "evidence_path",
                    "evidence_hash",
                ),
            )
            hash_valido(hallazgo["evidence_hash"])
            evidencia = ruta(episodio, hallazgo["evidence_path"])
            if sha(evidencia) != hallazgo["evidence_hash"]:
                raise ErrorDatos("evidencia_qa_obsoleta", 3)
            observados.append(
                {k: hallazgo[k] for k in ("id", "kind", "severity", "start", "end", "rule")}
            )
        exigir(observados == esperados, "hallazgos_qa_omitidos_o_alterados")
        excepciones = {}
        for excepcion in documento["exceptions"]:
            objeto(excepcion, ("finding_id", "render_hash", "author", "reason", "start", "end"))
            texto(excepcion["author"])
            texto(excepcion["reason"])
            identidad = excepcion["finding_id"]
            exigir(identidad not in excepciones and identidad in {h["id"] for h in esperados})
            hallazgo = next(h for h in esperados if h["id"] == identidad)
            exigir(hallazgo["severity"] == "marca_intencion", "error_tecnico_no_excepcionable")
            if excepcion["render_hash"] != documento["render_hash"] or [
                excepcion["start"],
                excepcion["end"],
            ] != [hallazgo["start"], hallazgo["end"]]:
                raise ErrorDatos("excepcion_qa_obsoleta", 3)
            excepciones[identidad] = excepcion
        bloques = [h for h in documento["findings"] if h["id"] not in excepciones]
        if modo == "produccion":
            capacidades = diagnosticar()["capabilities"]
            requeridas = {"node", "browser", "hyperframes", "playwright_externo"}
            disponibles = {c["name"] for c in capacidades if c["available"]}
            if not requeridas <= disponibles:
                bloques.append(dict(id="herramienta_qa_no_disponible"))
        resultado = dict(
            schema_version=1,
            ok=not bloques,
            scene=documento["scene"],
            blocks=bloques,
            observations=documento["findings"],
            review_state="pendiente",
            metadata=dict(
                exceptions=documento["exceptions"],
                render_hash=documento["render_hash"],
                source_report_hash=sha(informe),
            ),
        )
        return resultado, 3 if bloques and modo == "produccion" else 0
    except (TypeError, KeyError, AttributeError):
        raise ErrorDatos("informe_qa_invalido") from None


def importar(episodio, escena, render, config, referencias):
    """Crear kit NUEVO por hash. Consume reportes reales, no salida de consola."""
    render_path, config_path = ruta(episodio, render), ruta(episodio, config)
    documento = dict(
        schema_version=1,
        scene=escena,
        render_hash=sha(render_path),
        config_hash=sha(config_path),
        coverage={},
        findings=[],
        exceptions=[],
        metadata=dict(render_path=render, config_path=config, sources=referencias),
    )
    _, segundos = contexto(documento, episodio)
    hallazgos, muestras = fuentes(documento, episodio, segundos)
    documento["coverage"] = dict(start=0, end=segundos, sample_times=muestras)
    padre = ruta(episodio, "produccion/revision")
    padre.mkdir(parents=True, exist_ok=True)
    carpeta = padre / (documento["render_hash"] + "-" + uuid.uuid4().hex)
    with tempfile.TemporaryDirectory(dir=padre) as temporal:
        temporal = Path(temporal)
        for hallazgo in hallazgos:
            nombre = hallazgo["id"] + ".png"
            evidencia = temporal / nombre
            instante = min((hallazgo["start"] + hallazgo["end"]) / 2, max(0, segundos - 0.05))
            try:
                subprocess.run(
                    [
                        "ffmpeg",
                        "-v",
                        "error",
                        "-y",
                        "-ss",
                        str(instante),
                        "-i",
                        str(render_path),
                        "-frames:v",
                        "1",
                        str(evidencia),
                    ],
                    capture_output=True,
                    check=True,
                    timeout=30,
                )
            except (OSError, subprocess.SubprocessError):
                raise ErrorDatos("captura_qa_fallida", 3) from None
            hallazgo.update(
                evidence_path=(carpeta / nombre).relative_to(Path(episodio).resolve()).as_posix(),
                evidence_hash=sha(evidencia),
            )
        documento["findings"] = hallazgos
        escribir_atomico(temporal / "informe.json", (canonico(documento) + "\n").encode())
        shutil.copytree(temporal, carpeta)
    return carpeta / "informe.json"
