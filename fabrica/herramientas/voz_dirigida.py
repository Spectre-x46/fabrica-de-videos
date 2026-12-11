#!/usr/bin/env python3
"""Locución DIRIGIDA con Gemini TTS: un segmento por frase, cada uno con su intención; pausas por diseño.

Uso: python3 -I voz_dirigida.py <guion-locucion.md> <salida.wav> [--voz Orus] [--modelo gemini-3.8-flash-tts] [--respaldo MODELO]
- Lee líneas `{intención} texto (pausa N)`; la intención puede encadenarse (`{informa>sorpresa}`) para dirigir un bloque; la interpretación de cada intención está en INTENCIONES
  (resumen operativo de .claude/skills/direccion-locucion/SKILL.md, basado en la medición de CuriosaMente).
- Caché v2 por petición efectiva (audio/voz-cache/v2/<hash>.pcm + sidecar): solo regenera lo que cambió, para no gastar cuota.
- Recorta el silencio que el TTS deja al inicio y al final de cada segmento y une con las pausas de diseño.
- Escribe <salida>.wav y <salida>.segmentos.json (inicio, fin, intención, texto de cada segmento).
- --estimar: no llama a la API; cuenta las frases que faltan en caché y sus caracteres (lo que se pagaría).
- Diario durable por intento; --registro identifica proyecto. Consumo observado desconocido queda pendiente, no cero.
Las credenciales se leen solo al generar; estimación y reutilización v2 son offline. Nivel gratuito: Google puede usar el contenido enviado.
"""
import argparse, base64, io, json, os, re, sys, time, urllib.request, wave, importlib.util, math, tempfile
from pathlib import Path
import numpy as np

RAIZ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
def cargar_helper(nombre="voz_peticion"):
    if nombre not in ("voz_peticion", "creditos", "media"):
        raise ValueError("helper_no_permitido")
    ruta = Path(__file__).resolve().parents[1] / "productor" / "productor" / (nombre + ".py")
    spec = importlib.util.spec_from_file_location("_productor_" + nombre, ruta)
    modulo = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = modulo
    spec.loader.exec_module(modulo)
    return modulo


CACHE = cargar_helper()
CREDITOS = cargar_helper("creditos")
MEDIA = cargar_helper("media")
PERSONA = "warm, curious Latin American Spanish documentary narrator with a spark of humor, natural and conversational, never like a commercial announcer"
# intención → (dirección breve, pausa después en s). Basado en la medición de CuriosaMente (Etapa 2 §8):
# ~175 ppm en lo informativo, micro-pausas 0,5-0,9 s, pausas estructurales 1,2-2 s, remates subiendo, apartes secos y más bajos.
INTENCIONES = {
    "apertura":   ("invite the listener to imagine, with a hint of mystery, unhurried", 0.45),
    "informa":    ("tell it with energy and flow at a brisk conversational pace (about 175 words per minute), ideas linked without long pauses", 0.30),
    "sorpresa":   ("build up to genuine amazement on the key word", 0.55),
    "lista":      ("a quick, crisp list, each item lightly rising", 0.35),
    "remate":     ("deliver the last item as a playful punchline with a smile in the voice, rising", 0.65),
    "pregunta":   ("a genuine, intriguing question to the viewer, rising at the end", 0.85),
    "escalada":   ("escalating: each phrase a bit more intense and faster than the previous one, the last one left open", 0.30),
    "giro":       ("a revealing twist, slightly slower, knowing and complicit, letting the final question land", 1.00),
    "aparte":     ("a dry aside, quieter, deadpan, falling in pitch at the end, with contained humor", 0.40),
    "reflexion":  ("closer and calmer, sincere, like sharing an important idea", 0.45),
    "cierre":     ("the final sentence slow and firm, with weight on the last words, falling", 1.20),
}
SR = 24000
# ElevenLabs v4: la intención se expresa con una etiqueta de actuación al inicio de la frase (audio tags de v3/v4).
ETIQUETAS_11 = {"apertura": "[curious]", "informa": "", "sorpresa": "[excited]", "lista": "", "remate": "[playfully]",
                "pregunta": "[curious]", "escalada": "", "giro": "[thoughtful]", "aparte": "",
                "reflexion": "[thoughtful]", "cierre": "[calm]"}


def clave(nombre="GEMINI_API_KEY"):
    for l in open(os.path.join(RAIZ, ".env"), encoding="utf-8"):
        if l.startswith(nombre + "="):
            return l.split("=", 1)[1].strip().strip('"').strip("'")
    sys.exit(f"Falta {nombre} en .env")


def seseo(t):
    """Ortografía de seseo SOLO para el texto que recibe el TTS: c(e,i) y z → s. Una s escrita no puede salir como θ
    (la c/z de España, que el clon dejaba escapar en algunos párrafos; ver acento_locucion.py). El guion no cambia."""
    def caso(m, r):
        return r.upper() if m.group(0)[0].isupper() else r
    t = re.sub(r"sc(?=[eiéí])", lambda m: caso(m, "s"), t, flags=re.I)        # escena → esena
    t = re.sub(r"c(?=[eiéí])", lambda m: caso(m, "s"), t, flags=re.I)         # hace → hase; acción → acsión
    # Una palabra aguda terminada en z sin tilde (capaz, feliz) pasaría a grave al terminar en s («capas», «CA-pas»,
    # las capas de la cebolla; Felipe lo oyó en el 006, 09-11-2026). Se marca la tilde para conservar el acento:
    # capaz → capás, feliz → felís. Los monosílabos (vez, luz, paz) y las que ya llevan tilde (lápiz) no cambian.
    tilde = str.maketrans("aeiouAEIOU", "áéíóúÁÉÍÓÚ")

    def aguda(m):
        palabra = m.group(0)
        if re.search(r"[áéíóúÁÉÍÓÚ]", palabra) or len(re.findall(r"[aeiouáéíóúü]+", palabra, flags=re.I)) < 2:
            return palabra
        return palabra[:-2] + palabra[-2].translate(tilde) + palabra[-1]

    t = re.sub(r"\b\w+[aeiouAEIOU][zZ]\b", aguda, t)
    return re.sub(r"z", lambda m: caso(m, "s"), t, flags=re.I)               # vez → ves


def cuerpo_11(texto, intencion, modelo, previo="", siguiente="", etiquetas=True, estabilidad=None, sesear=False):
    tags = " ".join(t for t in (ETIQUETAS_11[i] for i in intencion.split(">")[:1]) if t) if etiquetas else ""
    limpio = re.sub(r"<[^>]+>", " ", texto); limpio = re.sub(r"\s+", " ", limpio).strip()
    if sesear: limpio, previo, siguiente = seseo(limpio), seseo(previo), seseo(siguiente)
    body = {"text": (tags + " " + limpio).strip(), "model_id": modelo}
    if estabilidad is not None:   # 0,5 por defecto en la voz; más alto = más cerca de su forma natural de hablar
        body["voice_settings"] = {"stability": estabilidad, "similarity_boost": 0.75}
    if previo: body["previous_text"] = re.sub(r"<[^>]+>", " ", previo)
    if siguiente: body["next_text"] = re.sub(r"<[^>]+>", " ", siguiente)
    return body


def tts_11(texto, intencion, voz, modelo, k, previo="", siguiente="", etiquetas=True, estabilidad=None, sesear=False,
           solicitud=None, devolver_peticion=False):
    body = cuerpo_11(texto, intencion, modelo, previo, siguiente, etiquetas, estabilidad, sesear)
    efectiva = solicitud or CACHE.peticion("elevenlabs", f"https://api.elevenlabs.io/v1/text-to-speech/{voz}?output_format=pcm_24000", body, modelo, voz)
    body = efectiva["settings"]["payload"]
    req = urllib.request.Request(efectiva["endpoint"], data=json.dumps(body).encode(),
                                 headers={"xi-api-key": k, "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=180) as respuesta:
        x = np.frombuffer(respuesta.read(), np.int16)
    return (x, efectiva) if devolver_peticion else x


def segmentos(md):
    """Líneas `{intención>…} texto (pausa N) (tempo X) (ganancia dB)`. Las opciones son la parte que el CÓDIGO garantiza:
    el TTS interpreta, pero no obedece con exactitud el ritmo ni el volumen (medido el 14-10-2026)."""
    out = []
    for l in open(md, encoding="utf-8"):
        m = re.match(r"\s*\{([\w>]+)\}\s*(.+)$", l.strip())
        if not m: continue
        ks = m.group(1).split(">")
        for k in ks:
            if k not in INTENCIONES: sys.exit(f"intención desconocida: {k}")
        texto, opc = m.group(2), {}
        while True:
            mo = re.search(r"\s*\((pausa|tempo|ganancia|estabilidad|seseo)\s+(-?[\d.]+)\)\s*$", texto)
            if not mo: break
            opc[mo.group(1)] = float(mo.group(2)); texto = texto[:mo.start()]
        out.append(dict(intencion=m.group(1), texto=texto.strip(), pausa=opc.get("pausa", INTENCIONES[ks[-1]][1]),
                        tempo=opc.get("tempo", 1.0), ganancia=opc.get("ganancia", 0.0), estabilidad=opc.get("estabilidad"), seseo=bool(opc.get("seseo", 0))))
    return out


def aplicar_tempo(x, tempo):
    """Cambia la velocidad sin cambiar el tono (ffmpeg atempo)."""
    if abs(tempo - 1) < 1e-3: return x
    import subprocess, tempfile
    with tempfile.TemporaryDirectory() as d:
        e, sl = os.path.join(d, "e.wav"), os.path.join(d, "s.wav")
        with wave.open(e, "wb") as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(x.tobytes())
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", e, "-af", f"atempo={tempo}", "-ar", str(SR), sl], check=True)
        with wave.open(sl) as w: return np.frombuffer(w.readframes(w.getnframes()), np.int16)


def estilo(intencion):
    ks = intencion.split(">")
    pasos = [INTENCIONES[k][0] for k in ks]
    guion = pasos[0] if len(pasos) == 1 else "; ".join(("first " if i == 0 else "then " if i < len(pasos) - 1 else "finally ") + p for i, p in enumerate(pasos))
    return f"{PERSONA}. {guion}"


def cuerpo_gemini(texto, intencion, voz, modelo):
    body = {"model": modelo, "response_format": {"type": "audio"}, "generation_config": {"speech_config": [{"voice": voz}]},
            "input": [{"type": "user_input", "content": [{"type": "text", "text": texto,
                       "annotations": [{"type": "speech_metadata", "style": estilo(intencion)}]}]}]}
    return body


def tts(texto, intencion, voz, modelo, k, solicitud=None):
    body = solicitud["settings"]["payload"] if solicitud else cuerpo_gemini(texto, intencion, voz, modelo)
    req = urllib.request.Request("https://generativelanguage.googleapis.com/v1beta/interactions",
                                 data=json.dumps(body).encode(), headers={"x-goog-api-key": k, "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=180) as respuesta:
        d = json.load(respuesta)
    aud = next(c for st in d["steps"] for c in st.get("content", []) if c.get("type") == "audio")
    raw = base64.b64decode(aud["data"], validate=True)
    if raw[:4] == b"RIFF":
        with wave.open(io.BytesIO(raw)) as w:
            if w.getframerate() != SR or w.getnchannels() != 1 or w.getsampwidth() != 2:
                raise ValueError("formato_audio_incompatible")
            raw = w.readframes(w.getnframes())
    return np.frombuffer(raw, np.int16)


def recortar(x, umbral_db=-42):
    """Quita el silencio del inicio y el final (deja 40 ms)."""
    f = 240; n = len(x) // f
    if not n: return x
    rms = np.sqrt(np.mean(x[: n * f].astype(float).reshape(n, f) ** 2, axis=1) + 1e-9)
    db = 20 * np.log10(rms / 32768)
    v = np.where(db > umbral_db)[0]
    if not len(v): return x
    a, b = max(0, v[0] * f - int(0.04 * SR)), min(len(x), (v[-1] + 1) * f + int(0.04 * SR))
    return x[a:b]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("guion"); ap.add_argument("salida")
    ap.add_argument("--voz", default="Orus"); ap.add_argument("--modelo", default="gemini-3.8-flash-tts")
    ap.add_argument("--respaldo", help="modelo para los segmentos que falten en caché (el nivel gratuito da 10 peticiones/día por modelo)")
    ap.add_argument("--proveedor", choices=["gemini", "elevenlabs"], default="gemini",
                    help="elevenlabs: --voz es el voice_id (p. ej. el clon del usuario) y --modelo eleven_v4")
    ap.add_argument("--estimar", action="store_true", help="no genera: lista lo que falta en caché y sus caracteres")
    ap.add_argument("--hasta", type=int, help="genera solo las primeras N frases (calibrar el gasto antes del resto)")
    ap.add_argument("--registro", metavar="PROYECTO", help="identifica el proyecto en el diario; créditos observados se concilian por intento")
    ap.add_argument("--etapa", default="locucion", help="etapa para el registro (p. ej. escucha-guion-v1)")
    ap.add_argument("--regeneracion", action="store_true", help="marca el gasto como regeneración (frases rehechas)")
    ap.add_argument("--sin-etiquetas", action="store_true", help="ElevenLabs: no antepone etiquetas de actuación; la intención la llevan el texto y el contexto")
    ap.add_argument("--seseo", action="store_true", help="ElevenLabs: escribe c(e,i)/z como s solo en el texto enviado (evita la θ de España); por línea: (seseo 1)")
    ap.add_argument("--estabilidad", type=float, help="ElevenLabs: stability de la voz para esta generación (la voz trae 0,5)")
    ap.add_argument("--max-caracteres", type=int)
    ap.add_argument("--max-peticiones", type=int)
    ap.add_argument("--run-id")
    ap.add_argument("--diario", help="JSONL local de intentos; nunca contiene claves")
    a = ap.parse_args()
    todos = segmentos(a.guion)
    if not todos or (a.hasta is not None and a.hasta <= 0):
        ap.error("guion vacío o límite inválido")
    if Path(a.salida).suffix != ".wav" or Path(a.salida).resolve() == Path(a.guion).resolve():
        ap.error("salida WAV distinta del guion requerida")
    for estabilidad in [a.estabilidad, *(b["estabilidad"] for b in todos)]:
        if estabilidad is not None and (not math.isfinite(estabilidad) or not 0 <= estabilidad <= 1):
            ap.error("estabilidad inválida")
    for bloque in todos:
        if any(not math.isfinite(bloque[campo]) for campo in ("tempo", "ganancia", "pausa")) or bloque["tempo"] <= 0 or bloque["pausa"] < 0:
            ap.error("opciones locales inválidas")
    segs = todos[:a.hasta] if a.hasta is not None else todos
    cache = CACHE.CacheVoz(Path(a.salida).resolve().parent / "voz-cache")

    def solicitud(i, bloque, modelo):
        if a.proveedor == "elevenlabs":
            cuerpo = cuerpo_11(bloque["texto"], bloque["intencion"], modelo,
                todos[i - 1]["texto"] if i else "", todos[i + 1]["texto"] if i + 1 < len(todos) else "",
                not a.sin_etiquetas, bloque["estabilidad"] if bloque["estabilidad"] is not None else a.estabilidad,
                bloque["seseo"] or a.seseo)
            endpoint = f"https://api.elevenlabs.io/v1/text-to-speech/{a.voz}?output_format=pcm_24000"
        else:
            cuerpo = cuerpo_gemini(bloque["texto"], bloque["intencion"], a.voz, modelo)
            endpoint = "https://generativelanguage.googleapis.com/v1beta/interactions"
        return CACHE.peticion(a.proveedor, endpoint, cuerpo, modelo, a.voz)

    solicitudes = []
    for i, bloque in enumerate(segs):
        req = solicitud(i, bloque, a.modelo)
        if cache.leer(req) is None and a.respaldo:
            req = solicitud(i, bloque, a.respaldo)
        solicitudes.append(req)
    estimacion = CACHE.estimar(solicitudes, cache)
    faltan = [b["index"] for b in estimacion["blocks"] if not b["cached"]]
    if a.estimar:
        print(json.dumps(estimacion, ensure_ascii=False))
        return
    diario = None
    if faltan:
        diario = CREDITOS.Diario(a.diario or cache.legacy / "intentos.jsonl", a.max_caracteres,
                                 a.max_peticiones, a.run_id, a.registro)
        diario.bloquear_inciertos()
        diario.comprobar_limite(len(solicitudes[faltan[0]]["text"]))
    k = clave("ELEVENLABS_API_KEY" if a.proveedor == "elevenlabs" else "GEMINI_API_KEY") if faltan else None
    partes, info, t = [], [], 0.0
    for i, (s, req) in enumerate(zip(segs, solicitudes)):
        registro = cache.leer(req)
        procesamiento = dict(tempo=s["tempo"], ganancia=s["ganancia"], pausa=s["pausa"], recorte_db=-42, sample_rate=SR)
        if registro is not None:
            datos, metadatos = registro
            x = np.frombuffer(datos, np.int16)
        else:
            def enviar(efectiva):
                modelo = efectiva["model"]
                if a.proveedor == "elevenlabs":
                    x, _ = tts_11(s["texto"], s["intencion"], a.voz, modelo, k,
                                   solicitud=efectiva, devolver_peticion=True)
                else:
                    x = tts(s["texto"], s["intencion"], a.voz, modelo, k, solicitud=efectiva)
                return x.tobytes()
            datos, metadatos = CREDITOS.generar(req, enviar, diario, cache, procesamiento, CACHE.huella, CACHE.degradar)
            x = np.frombuffer(datos, np.int16)
            if a.proveedor == "gemini": time.sleep(7)
            print(f"  generado {i + 1}/{len(segs)}", file=sys.stderr)
        x = aplicar_tempo(recortar(x), s["tempo"])
        if s["ganancia"]: x = np.clip(x.astype(float) * 10 ** (s["ganancia"] / 20), -32768, 32767).astype(np.int16)
        info.append(dict(i=i, intencion=s["intencion"], texto=s["texto"], modelo=metadatos["request"]["model"],
                         request_hash=metadatos["key"], processing_hash=CACHE.huella(procesamiento),
                         context_mode=metadatos["request"]["context_mode"], tempo=s["tempo"], ganancia=s["ganancia"],
                         ini=round(t, 3), fin=round(t + len(x) / SR, 3)))
        partes += [x, np.zeros(int(s["pausa"] * SR), np.int16)]
        t += len(x) / SR + s["pausa"]
    y = np.concatenate(partes)
    salida = Path(a.salida).resolve()
    segmentos_salida = salida.with_suffix(".segmentos.json")
    temporales = {}
    try:
        for destino in (salida, segmentos_salida):
            descriptor, nombre = tempfile.mkstemp(dir=destino.parent, suffix=destino.suffix)
            os.close(descriptor); temporales[destino] = Path(nombre)
        with wave.open(str(temporales[salida]), "wb") as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(y.tobytes())
        temporales[segmentos_salida].write_text(json.dumps(info, ensure_ascii=False, indent=1), encoding="utf-8")
        MEDIA.publicar(temporales)
    finally:
        for temporal in temporales.values(): temporal.unlink(missing_ok=True)
    print(f"ok {a.salida}: {len(segs)} segmentos, {len(y) / SR:.1f} s")
    if a.registro and faltan:
        print("Intentos registrados en diario; consumo de créditos pendiente de conciliación, no cero.", file=sys.stderr)


if __name__ == "__main__":
    try:
        main()
    except CREDITOS.ErrorDiario as error:
        print(json.dumps(dict(ok=False, code=error.codigo)), file=sys.stderr)
        raise SystemExit(error.salida)
    except CACHE.ErrorCache as error:
        print(json.dumps(dict(ok=False, code=str(error))), file=sys.stderr)
        raise SystemExit(3)
