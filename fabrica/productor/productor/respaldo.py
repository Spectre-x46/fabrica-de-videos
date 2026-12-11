"""Copias opt-in verificadas y recuperación en destino vacío; jamás subir ni borrar."""

from copy import deepcopy
import json
import os
from pathlib import Path
import shutil
import tempfile

from productor.esquemas import ErrorDatos, exigir, fecha, hash_valido, objeto, ruta, texto
from productor.manifiesto import sha_archivo
from productor.voz_peticion import canonico

MEDIOS = {".wav", ".mp3", ".m4a", ".mp4", ".flac", ".png", ".jpg", ".jpeg", ".webp", ".pcm", ".npy"}
PRIVADOS = {"clon", "clones", "clone", "muestras", "tomas"}


def leer(archivo):
    archivo = Path(archivo).resolve()
    exigir(not any(p.startswith(".env") for p in archivo.parts), "ruta_inventario_protegida")
    try:
        documento = json.loads(archivo.read_text())
    except OSError:
        raise ErrorDatos("inventario_respaldo_ausente", 3) from None
    except ValueError:
        raise ErrorDatos("inventario_respaldo_invalido") from None
    objeto(documento, ("schema_version", "items", "checked_at"))
    exigir(type(documento["schema_version"]) is int and documento["schema_version"] == 1)
    fecha(documento["checked_at"])
    exigir(isinstance(documento["items"], list) and bool(documento["items"]), "seleccion_vacia")
    return documento


def autorizar_privado(item, archivo):
    componentes = [p.casefold() for p in archivo.parts]
    privado = bool(set(componentes) & PRIVADOS) or archivo.stem.casefold().startswith(
        ("muestra-", "muestra_", "toma-", "toma_")
    )
    if privado or item.get("metadata", {}).get("private_sample"):
        autorizacion = item.get("metadata", {}).get("private_sample_authorized")
        if not isinstance(autorizacion, dict) or set(autorizacion) != {"author", "at", "reason"}:
            raise ErrorDatos("muestra_privada_no_autorizada")
        texto(autorizacion["author"])
        texto(autorizacion["reason"])
        fecha(autorizacion["at"])


def seleccionar(documento, origen, recuperar=False):
    seleccion, nombres, copias = [], set(), set()
    # Todas las rutas se autorizan antes de leer el primer medio.
    for item in documento["items"]:
        objeto(item, ("path", "size", "sha256", "license", "origin", "backup_path"))
        archivo = ruta(origen, item["backup_path"] if recuperar else item["path"])
        relativo = Path(item["path"])
        exigir(
            not relativo.is_absolute() and ".." not in relativo.parts and relativo.parts,
            "ruta_medio_invalida",
        )
        exigir(
            not any(
                p.startswith(".env")
                or p.casefold() in {"credentials", "credenciales", ".ssh", ".aws"}
                for p in (*relativo.parts, *archivo.parts)
            ),
            "medio_protegido",
        )
        exigir(
            relativo.suffix.lower() in MEDIOS and archivo.suffix.lower() in MEDIOS,
            "seleccion_no_es_medio",
        )
        autorizar_privado(item, relativo)
        autorizar_privado(item, archivo)
        exigir(item["path"] not in nombres and archivo not in copias, "medio_duplicado")
        nombres.add(item["path"])
        copias.add(archivo)
        exigir(type(item["size"]) is int and item["size"] > 0, "tamano_invalido")
        hash_valido(item["sha256"])
        texto(item["origin"])
        exigir(
            item["license"] is None
            or isinstance(item["license"], str)
            and bool(item["license"].strip())
        )
        if item["backup_path"] is not None:
            ruta(origen, item["backup_path"])
        seleccion.append((item, archivo))
    return seleccion


def vacio(destino):
    destino = Path(destino).resolve()
    exigir(not any(p.startswith(".env") for p in destino.parts), "destino_protegido")
    if destino.exists() and (not destino.is_dir() or any(destino.iterdir())):
        raise ErrorDatos("destino_respaldo_ocupado", 3)
    return destino


def verificar(archivo, item):
    try:
        valido = (
            archivo.is_file()
            and archivo.stat().st_size == item["size"]
            and sha_archivo(archivo) == item["sha256"]
        )
    except OSError:
        valido = False
    if not valido:
        raise ErrorDatos("medio_corrupto_o_ausente", 3)


def copiar(documento, seleccion, destino, recuperar=False):
    destino = vacio(destino)
    destino.parent.mkdir(parents=True, exist_ok=True)
    resultado = deepcopy(documento)
    verificados = []
    with tempfile.TemporaryDirectory(dir=destino.parent, prefix=".respaldo-") as temp:
        contenido = Path(temp) / "contenido"
        contenido.mkdir()
        for indice, (item, original) in enumerate(seleccion):
            verificar(original, item)
            relativa = item["path"] if recuperar else "media/" + item["path"]
            copia = ruta(contenido, relativa)
            copia.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(original, copia)
            verificar(copia, item)
            if not recuperar:
                resultado["items"][indice]["backup_path"] = relativa
            verificados.append(dict(path=item["path"], sha256=item["sha256"]))
        if not recuperar:
            (contenido / "inventario.json").write_text(canonico(resultado) + "\n")
        # Si otro proceso ocupó el destino, no sustituirlo.
        vacio(destino)
        os.replace(contenido, destino)
    return dict(
        schema_version=1,
        ok=True,
        verified=verificados,
        blocked=[],
        metadata=dict(
            inventory_path=str(destino / "inventario.json") if not recuperar else None,
            licenses_pending=[i["path"] for i in resultado["items"] if i["license"] is None],
        ),
    )


def respaldar(episodio, inventario, destino):
    try:
        documento = leer(inventario)
        seleccion = seleccionar(documento, episodio)
        destino = vacio(destino)
        exigir(
            not destino.is_relative_to(Path(episodio).resolve()),
            "respaldo_debe_estar_fuera_del_episodio",
        )
        return copiar(documento, seleccion, destino)
    except (KeyError, TypeError, AttributeError):
        raise ErrorDatos("inventario_respaldo_invalido") from None


def recuperar(inventario, destino):
    try:
        documento = leer(inventario)
        origen = Path(inventario).resolve().parent
        seleccion = seleccionar(documento, origen, recuperar=True)
        destino = vacio(destino)
        exigir(not destino.is_relative_to(origen), "recuperacion_dentro_del_respaldo")
        return copiar(documento, seleccion, destino, recuperar=True)
    except (KeyError, TypeError, AttributeError):
        raise ErrorDatos("inventario_respaldo_invalido") from None
