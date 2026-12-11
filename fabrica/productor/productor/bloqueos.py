"""Exclusión por episodio: dueño explícito y recuperación sin caducidad por edad."""

from contextlib import contextmanager
import json
import os
import socket

from productor.esquemas import ErrorDatos, ruta, texto
from productor.voz_peticion import canonico


def archivo_lock(episodio):
    return ruta(episodio, "produccion/control/ejecucion.lock")


def propietario(run_id):
    texto(run_id)
    return dict(run_id=run_id, pid=os.getpid(), host=socket.gethostname())


@contextmanager
def bloquear(episodio, run_id):
    archivo = archivo_lock(episodio)
    archivo.parent.mkdir(parents=True, exist_ok=True)
    datos = (canonico(propietario(run_id)) + "\n").encode()
    try:
        descriptor = os.open(archivo, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
    except FileExistsError:
        raise ErrorDatos("episodio_bloqueado", 4) from None
    try:
        with os.fdopen(descriptor, "wb") as salida:
            salida.write(datos)
            salida.flush()
            os.fsync(salida.fileno())
        yield
    finally:
        # Nunca retirar un lock que otro dueño haya reemplazado.
        if archivo.is_file() and archivo.read_bytes() == datos:
            archivo.unlink()


def liberar(episodio, run_id):
    archivo = archivo_lock(episodio)
    try:
        datos = json.loads(archivo.read_text())
    except (OSError, ValueError):
        raise ErrorDatos("lock_ilegible", 4) from None
    if not isinstance(datos, dict) or datos.get("run_id") != run_id:
        raise ErrorDatos("lock_de_otro_run", 4)
    if (
        datos.get("host") != socket.gethostname()
        or type(datos.get("pid")) is not int
        or datos["pid"] <= 0
    ):
        raise ErrorDatos("propietario_no_verificable", 4)
    try:
        os.kill(datos["pid"], 0)
    except ProcessLookupError:
        pass
    except (PermissionError, OSError):
        raise ErrorDatos("propietario_no_verificable", 4) from None
    else:
        raise ErrorDatos("proceso_activo", 4)
    # Comprobar que no cambió entre la lectura y la decisión.
    if json.loads(archivo.read_text()) != datos:
        raise ErrorDatos("lock_modificado", 4)
    archivo.unlink()
    return dict(schema_version=1, ok=True, run_id=run_id)
