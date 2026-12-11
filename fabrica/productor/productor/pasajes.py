"""Pasajes inmutables y recortes ligados a guion, tiempos, voz y aprobación explícita."""

import math
import re
import unicodedata

from productor.esquemas import ErrorDatos, exigir, fecha, hash_valido, objeto, ruta, texto
from productor.manifiesto import sha_archivo
from productor.media import duracion, flujo_unico, sondear


PAUSAS = re.compile(r"<(?:short|long) pause>", re.I)


def tokens(frase):
    """Quitar solo puntuación y marcas admitidas; conservar símbolos, cifras y orden."""
    texto(frase)
    frase = unicodedata.normalize("NFC", PAUSAS.sub(" ", frase)).casefold()
    return "".join(" " if unicodedata.category(c).startswith("P") else c for c in frase).split()


def validar_bloques(bloques):
    exigir(isinstance(bloques, list) and bool(bloques))
    for bloque in bloques:
        objeto(bloque, ("text", "source_ids", "intention", "direction", "pause_after"))
        texto(bloque["text"])
        texto(bloque["intention"])
        exigir(isinstance(bloque["source_ids"], list))
        for fuente in bloque["source_ids"]:
            texto(fuente)
        objeto(bloque["direction"], ("turn", "focus", "air"))
        for campo in ("turn", "focus", "air"):
            texto(bloque["direction"][campo])
        pausa = bloque["pause_after"]
        exigir(type(pausa) in (float, int) and math.isfinite(pausa) and 0 <= pausa <= 5)


def identidad(bloques):
    palabras, fuentes = [], []
    for bloque in bloques:
        palabras.extend(tokens(bloque["text"]))
        fuentes.extend(bloque["source_ids"])
    return palabras, fuentes


def validar_pasaje(documento, episodio):
    objeto(
        documento,
        (
            "schema_version",
            "scene",
            "guion_path",
            "guion_sha256",
            "source_path",
            "source_sha256",
            "blocks",
            "start_block",
            "end_block",
            "variants",
            "timing",
        ),
    )
    exigir(type(documento["schema_version"]) is int and documento["schema_version"] == 1)
    exigir(documento["scene"] == "S03", "pasaje_debe_ser_s03")
    for campo in ("guion", "source"):
        hash_valido(documento[campo + "_sha256"])
        archivo = ruta(episodio, documento[campo + "_path"])
        if sha_archivo(archivo) != documento[campo + "_sha256"]:
            raise ErrorDatos("pasaje_fuente_obsoleta", 3)
    validar_bloques(documento["blocks"])
    inicio, fin = documento["start_block"], documento["end_block"]
    exigir(
        type(inicio) is int and type(fin) is int and 0 <= inicio <= fin < len(documento["blocks"])
    )
    original = documento["blocks"][inicio : fin + 1]
    guion = ruta(episodio, documento["guion_path"]).read_text()
    # Contexto continuo trazable al texto narrado, sin inventar una escena nueva.
    escena = re.search(r"(?ms)^## S03\b[^\n]*\n(.*?)(?=^## S\d+\b|\Z)", guion)
    exigir(escena is not None, "s03_ausente_en_guion")
    narracion = re.sub(r"(?m)^\{[^}]*\}\s*", "", escena.group(1))
    narracion = re.sub(r"\((?:pausa|tempo|ganancia|estabilidad|seseo)\s+[-\d.]+\)", "", narracion)
    exigir(
        tokens(narracion) == identidad(documento["blocks"])[0], "bloques_no_corresponden_al_guion"
    )
    todos = identidad(original)[0]
    for frase in ("agua a punto de hervir", "A la mañana siguiente veinte grados Todos"):
        esperado = tokens(frase)
        exigir(
            any(todos[i : i + len(esperado)] == esperado for i in range(len(todos))),
            "pasaje_no_cubre_remates",
        )
    fuentes = ruta(episodio, documento["source_path"]).read_text()
    for identificador in identidad(documento["blocks"])[1]:
        exigir(
            re.search(r"(?<![\w-])" + re.escape(identificador) + r"(?![\w-])", fuentes) is not None,
            "id_fuente_ausente",
        )
    variantes = documento["variants"]
    exigir(isinstance(variantes, list) and 2 <= len(variantes) <= 3)
    exigir([v.get("id") for v in variantes] == ["A", "B", *(["C"] if len(variantes) == 3 else [])])
    for variante in variantes:
        objeto(variante, ("id", "blocks", "config"))
        validar_bloques(variante["blocks"])
        if identidad(variante["blocks"]) != identidad(original):
            raise ErrorDatos("variante_modifica_tokens_o_fuentes", 3)
        objeto(variante["config"], ("provider", "voice_id", "model", "stability", "seseo", "tags"))
        exigir(variante["config"]["provider"] == "elevenlabs")
        exigir(
            type(variante["config"]["seseo"]) is bool and type(variante["config"]["tags"]) is bool
        )
        exigir(variante["config"]["tags"] is False, "etiquetas_requieren_prueba_aparte")
        texto(variante["config"]["voice_id"])
        texto(variante["config"]["model"])
        estabilidad = variante["config"]["stability"]
        exigir(
            type(estabilidad) in (int, float)
            and math.isfinite(estabilidad)
            and 0 <= estabilidad <= 1
        )
    if variantes[0]["blocks"] != original or variantes[0]["config"] != variantes[1]["config"]:
        raise ErrorDatos("referencia_a_o_config_b_modificada", 3)
    if len(variantes) == 3:
        a, c = variantes[0], variantes[2]
        cambios = sum(a["config"][k] != c["config"][k] for k in a["config"]) + (
            a["blocks"] != c["blocks"]
        )
        exigir(
            cambios == 1 and a["config"]["voice_id"] == c["config"]["voice_id"],
            "c_requiere_una_variable",
        )
    return original


def comprobar_tiempos(documento, episodio, audio):
    tiempos = documento["timing"]
    if tiempos is None:
        return None
    objeto(tiempos, ("path", "sha256", "audio_sha256"))
    hash_valido(tiempos["sha256"])
    hash_valido(tiempos["audio_sha256"])
    archivo = ruta(episodio, tiempos["path"])
    if sha_archivo(archivo) != tiempos["sha256"] or sha_archivo(audio) != tiempos["audio_sha256"]:
        raise ErrorDatos("tiempos_o_audio_obsoletos", 3)
    import json

    segmentos = json.loads(archivo.read_text())
    exigir(isinstance(segmentos, list) and len(segmentos) == len(documento["blocks"]))
    previo = 0
    for segmento, bloque in zip(segmentos, documento["blocks"]):
        exigir(
            isinstance(segmento, dict) and tokens(segmento.get("texto")) == tokens(bloque["text"]),
            "segmentos_no_corresponden",
        )
        ini, fin = segmento.get("ini"), segmento.get("fin")
        exigir(all(type(n) in (int, float) and math.isfinite(n) for n in (ini, fin)))
        exigir(0 <= previo <= ini < fin)
        previo = fin
    inicio = segmentos[documento["start_block"]]["ini"]
    fin = segmentos[documento["end_block"]]["fin"]
    datos = sondear(audio)
    total = duracion(datos, flujo_unico(datos, "audio"))
    exigir(fin <= total + 0.01 and 30 <= fin - inicio <= 45, "recorte_fuera_de_rango")
    return dict(
        start=inicio,
        end=fin,
        duration=fin - inicio,
        timing_hash=tiempos["sha256"],
        audio_hash=tiempos["audio_sha256"],
    )


def referencia_valida(referencia, episodio, variante):
    if referencia is None:
        return None
    objeto(
        referencia,
        (
            "schema_version",
            "approved",
            "author",
            "at",
            "audio_path",
            "audio_sha256",
            "blocks_hash",
            "config",
        ),
    )
    exigir(type(referencia["schema_version"]) is int and referencia["schema_version"] == 1)
    if referencia["approved"] is not True:
        return None
    texto(referencia["author"])
    fecha(referencia["at"])
    from productor.voz_peticion import huella

    if (
        referencia["blocks_hash"] != huella(variante["blocks"])
        or referencia["config"] != variante["config"]
    ):
        raise ErrorDatos("referencia_no_corresponde", 3)
    hash_valido(referencia["audio_sha256"])
    audio = ruta(episodio, referencia["audio_path"])
    if sha_archivo(audio) != referencia["audio_sha256"]:
        raise ErrorDatos("referencia_audio_obsoleta", 3)
    return audio
