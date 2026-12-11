"""Validación temporal y excepciones documentadas sin dependencia de Whisper."""

import hashlib
import math
from pathlib import Path


class ErrorAnclas(ValueError):
    def __init__(self, codigo, salida=2):
        super().__init__(codigo)
        self.codigo, self.salida = codigo, salida


def numero(valor):
    return isinstance(valor, (int, float)) and not isinstance(valor, bool) and math.isfinite(valor)


def validar_palabras(palabras):
    if not isinstance(palabras, list) or not palabras:
        raise ErrorAnclas("palabras_vacias")
    anterior = -1
    for palabra in palabras:
        if (
            not isinstance(palabra, dict)
            or not isinstance(palabra.get("p"), str)
            or not palabra["p"].strip()
            or not numero(palabra.get("ini"))
            or not numero(palabra.get("fin"))
            or not 0 <= palabra["ini"] < palabra["fin"]
            or palabra["ini"] < anterior
        ):
            raise ErrorAnclas("palabras_invalidas")
        anterior = palabra["ini"]


def validar_tiempos(tiempos, modo="produccion", carpeta=None):
    if (
        not isinstance(tiempos, dict)
        or not tiempos.get("escenas")
        or not isinstance(tiempos["escenas"], dict)
        or not isinstance(tiempos.get("anclas"), dict)
    ):
        raise ErrorAnclas("tiempos_invalidos")
    for tiempo in tiempos["anclas"].values():
        if not numero(tiempo) or tiempo < 0:
            raise ErrorAnclas("ancla_invalida")
    fin_anterior = 0
    for intervalo in tiempos["escenas"].values():
        if (
            not isinstance(intervalo, list)
            or len(intervalo) != 2
            or not all(numero(t) for t in intervalo)
            or not 0 <= intervalo[0] < intervalo[1]
            or intervalo[0] < fin_anterior - 0.002
        ):
            raise ErrorAnclas("limites_invalidos")
        fin_anterior = intervalo[1]
    if modo == "produccion" and tiempos.get("interpoladas"):
        raise ErrorAnclas("anclas_estimadas", 3)
    if tiempos.get("excepciones"):
        if carpeta is None or set(tiempos.get("evidencias", {})) != {"voz", "transcripcion"}:
            raise ErrorAnclas("excepcion_sin_evidencia", 3)
        limite = Path(carpeta).resolve().parent
        for evidencia in tiempos["evidencias"].values():
            ruta = (Path(carpeta) / evidencia["path"]).resolve()
            if (
                not ruta.is_relative_to(limite)
                or any(p.startswith(".env") for p in ruta.parts)
                or not ruta.is_file()
                or hashlib.sha256(ruta.read_bytes()).hexdigest() != evidencia["sha256"]
            ):
                raise ErrorAnclas("excepcion_obsoleta", 3)


def aplicar_excepciones(tiempos, documento, voz, transcripcion, carpeta_salida):
    if (
        not isinstance(documento, dict)
        or type(documento.get("schema_version")) is not int
        or documento.get("schema_version") != 1
        or not isinstance(documento.get("items"), list)
    ):
        raise ErrorAnclas("excepciones_invalidas")
    if not voz or not Path(voz).is_file():
        raise ErrorAnclas("voz_requerida_para_excepcion", 3)
    if any(
        part.startswith(".env")
        for ruta in (voz, transcripcion)
        for part in Path(ruta).resolve().parts
    ):
        raise ErrorAnclas("ruta_protegida")
    hashes = {
        "voz": hashlib.sha256(Path(voz).read_bytes()).hexdigest(),
        "transcripcion": hashlib.sha256(Path(transcripcion).read_bytes()).hexdigest(),
    }
    vistos = set()
    for excepcion in documento["items"]:
        if not isinstance(excepcion, dict):
            raise ErrorAnclas("excepciones_invalidas")
        identificador = excepcion.get("anchor_id")
        instante = excepcion.get("time")
        if (
            identificador in vistos
            or identificador not in tiempos["interpoladas"]
            or not numero(instante)
            or not 0 <= instante <= tiempos["fin"]
            or not isinstance(excepcion.get("reason"), str)
            or not excepcion["reason"].strip()
            or not isinstance(excepcion.get("author"), str)
            or not excepcion["author"].strip()
            or excepcion.get("voice_hash") != hashes["voz"]
            or excepcion.get("transcript_hash") != hashes["transcripcion"]
        ):
            raise ErrorAnclas("excepcion_invalida_o_obsoleta", 3)
        escena = tiempos.get("escenas_de_anclas", {}).get(identificador)
        if (
            escena
            and not tiempos["escenas"][escena][0] <= instante <= tiempos["escenas"][escena][1]
        ):
            raise ErrorAnclas("excepcion_fuera_de_escena", 3)
        vistos.add(identificador)
        tiempos["anclas"][identificador] = instante
    if vistos:
        import os

        tiempos["interpoladas"] = [i for i in tiempos["interpoladas"] if i not in vistos]
        tiempos["excepciones"] = documento["items"]
        tiempos["evidencias"] = {
            clave: dict(
                path=os.path.relpath(Path(ruta).resolve(), Path(carpeta_salida).resolve()),
                sha256=hashes[clave],
            )
            for clave, ruta in (("voz", voz), ("transcripcion", transcripcion))
        }
