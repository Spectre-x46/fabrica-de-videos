"""Peticiones efectivas y caché PCM versionada, sin bibliotecas ni red."""

from copy import deepcopy
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import re
import tempfile


class ErrorCache(ValueError):
    pass


def canonico(valor):
    return json.dumps(
        valor, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False
    )


def huella(valor):
    return hashlib.sha256(canonico(valor).encode()).hexdigest()


def peticion(proveedor, endpoint, cuerpo, modelo, voz, contexto="full"):
    if proveedor not in ("elevenlabs", "gemini") or contexto not in ("full", "degraded"):
        raise ErrorCache("peticion_invalida")
    if proveedor == "elevenlabs":
        texto = cuerpo["text"]
    else:
        texto = cuerpo["input"][0]["content"][0]["text"]
    return dict(
        schema_version=2,
        provider=proveedor,
        endpoint=endpoint,
        model=modelo,
        voice_id=voz,
        text=texto,
        previous_text=cuerpo.get("previous_text", ""),
        next_text=cuerpo.get("next_text", ""),
        settings={"payload": deepcopy(cuerpo)},
        context_mode=contexto,
    )


def degradar(solicitud):
    resultado = deepcopy(solicitud)
    resultado["previous_text"] = resultado["next_text"] = ""
    resultado["context_mode"] = "degraded"
    cuerpo = resultado["settings"]["payload"]
    cuerpo.pop("previous_text", None)
    cuerpo.pop("next_text", None)
    return resultado


def escribir_atomico(destino, contenido):
    destino = Path(destino)
    destino.parent.mkdir(parents=True, exist_ok=True)
    temporal = None
    try:
        with tempfile.NamedTemporaryFile("wb", dir=destino.parent, delete=False) as archivo:
            temporal = Path(archivo.name)
            archivo.write(contenido)
            archivo.flush()
            os.fsync(archivo.fileno())
        os.replace(temporal, destino)
    finally:
        if temporal is not None:
            temporal.unlink(missing_ok=True)


def leer_ficha(ruta):
    try:
        valor = json.loads(Path(ruta).read_text())
        if not isinstance(valor, dict):
            raise ErrorCache("ficha_cache_invalida")
        return valor
    except (OSError, ValueError):
        raise ErrorCache("ficha_cache_invalida") from None


class CacheVoz:
    def __init__(self, carpeta):
        self.legacy = Path(carpeta)
        self.raiz = self.legacy / "v2"

    def legado(self):
        return [
            dict(path=str(p), state="legacy_no_verificado")
            for p in sorted(self.legacy.glob("*.npy"))
        ]

    def leer(self, solicitud):
        pretendida = huella(solicitud)
        clave = pretendida
        alias = self.raiz / (pretendida + ".alias.json")
        if alias.exists():
            referencia = leer_ficha(alias)
            clave = referencia.get("key", "")
            if (
                referencia.get("intended_request_hash") != pretendida
                or not isinstance(clave, str)
                or not re.fullmatch(r"[a-f0-9]{64}", clave)
                or clave != huella(degradar(solicitud))
            ):
                raise ErrorCache("alias_cache_invalido")
        audio, ficha = self.raiz / (clave + ".pcm"), self.raiz / (clave + ".json")
        if not audio.exists() and not ficha.exists():
            if alias.exists():
                raise ErrorCache("alias_cache_incompleto")
            return None
        if not audio.is_file() or not ficha.is_file():
            raise ErrorCache("cache_incompleta")
        metadatos = leer_ficha(ficha)
        efectiva = degradar(solicitud) if clave != pretendida else solicitud
        if (
            metadatos.get("schema_version") != 2
            or metadatos.get("key") != clave
            or metadatos.get("request") != efectiva
            or huella(efectiva) != clave
        ):
            raise ErrorCache("procedencia_cache_invalida")
        datos = audio.read_bytes()
        if (
            not datos
            or len(datos) % 2
            or hashlib.sha256(datos).hexdigest() != metadatos.get("audio_sha256")
        ):
            raise ErrorCache("audio_cache_corrupto")
        return datos, metadatos

    def guardar(self, solicitud, datos, pretendida=None, procesamiento=None):
        if not datos or len(datos) % 2:
            raise ErrorCache("pcm_invalido")
        pretendida = pretendida or solicitud
        clave, intencion = huella(solicitud), huella(pretendida)
        if clave != intencion and solicitud != degradar(pretendida):
            raise ErrorCache("peticion_efectiva_no_corresponde")
        metadatos = dict(
            schema_version=2,
            key=clave,
            request=solicitud,
            intended_request_hash=intencion,
            config_sources={
                "request": "payload_real_enviado",
                "voice_settings": "explicitos"
                if solicitud["settings"]["payload"].get("voice_settings")
                else "defaults_proveedor_no_verificados",
            },
            audio_sha256=hashlib.sha256(datos).hexdigest(),
            processing_hash=huella(procesamiento or {}),
            created_at=datetime.now(timezone.utc).isoformat(),
        )
        existente = self.leer(solicitud)
        if existente is not None and existente[0] != datos:
            raise ErrorCache("toma_existente_no_sobrescribir")
        if existente is None:
            escribir_atomico(self.raiz / (clave + ".pcm"), datos)
            escribir_atomico(self.raiz / (clave + ".json"), (canonico(metadatos) + "\n").encode())
        else:
            metadatos = existente[1]
        if clave != intencion:
            escribir_atomico(
                self.raiz / (intencion + ".alias.json"),
                (canonico(dict(intended_request_hash=intencion, key=clave)) + "\n").encode(),
            )
        return metadatos


def estimar(solicitudes, cache):
    bloques = []
    for indice, solicitud in enumerate(solicitudes):
        registro = cache.leer(solicitud)
        bloques.append(
            dict(
                index=indice,
                request_hash=huella(solicitud),
                cached=registro is not None,
                effective_request_hash=registro[1]["key"] if registro else None,
                characters=0 if registro else len(solicitud["text"]),
            )
        )
    return dict(
        schema_version=2,
        blocks=bloques,
        requests=sum(not b["cached"] for b in bloques),
        characters=sum(b["characters"] for b in bloques),
        legacy=cache.legado(),
        estimated_money=None,
    )
