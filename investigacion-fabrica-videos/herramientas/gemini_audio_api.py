#!/usr/bin/env python3
"""Pide a Gemini (API oficial, Files API) una descripción MUSICAL de extractos de audio locales.

Uso:
  venv/bin/python -I gemini_audio_api.py salida.json etiqueta1=ruta1.mp3 etiqueta2=ruta2.mp3 ... [--model gemini-3.8-flash]

Qué devuelve: para cada extracto, un JSON con instrumentación percibida (con grado de certeza), textura, armonía,
movimiento, dinámica, tempo/pulso, sensación, y una comparación entre extractos (¿misma pieza? ¿misma estética?).
La salida es INFERENCIA DE MODELO: un oyente artificial describiendo lo que cree oír. No es verificación.
Se le advierte que los extractos vienen de separación de fuentes (Demucs) y pueden tener artefactos.
Costo: audio = 32 tokens/s (docs audio-understanding); 5 min de extractos ≈ 10k tokens de entrada.
"""
import argparse, json, os, sys, time

PROMPT = """Eres un director musical y mezclador de sonido para documentales. Vas a escuchar varios extractos de audio.
IMPORTANTE: los extractos marcados 'atmo' son la pista de música/ambiente SEPARADA de la voz con Demucs (htdemucs, 2 stems);
pueden contener artefactos de separación (restos de voz en forma de "fantasma", alteraciones de timbre, huecos). Los marcados 'mix' son la mezcla original con voz.
No describas la voz salvo para decir si queda resto de ella. Si algo no se puede determinar, escribe "no determinable". No inventes.

Devuelve SOLO un JSON:
{
 "extractos": {
   "<etiqueta>": {
     "instrumentos_seguros": ["..."], "instrumentos_posibles": ["..."],
     "textura": "colchón sostenido|arpegios|melodía con acompañamiento|dron|rítmica|mixta (explica)",
     "armonia": "estática|progresión lenta|progresión activa; modo mayor/menor/ambiguo; consonante/disonante; describe",
     "movimiento_melodico": "ninguno|motivo breve|melodía clara; describe registro y contorno",
     "dinamica": "plana|swells|crescendos|cambios por bloques; describe",
     "pulso": "sin pulso|pulso implícito|pulso claro, bpm aprox",
     "espacio": "seco|reverb corta|reverb larga; estéreo/mono percibido",
     "sensacion": ["adjetivos (máx 6)"],
     "artefactos_separacion": "qué oyes que sea artefacto",
     "sfx_o_eventos": [{"t_aprox_s": 0, "que": "..."}],
     "certeza_global": "alta|media|baja"
   }
 },
 "comparacion": {
   "misma_pieza_musical": "sí|no|no determinable (explica)",
   "misma_instrumentacion": "...", "misma_estetica": "...", "diferencias_principales": "...",
   "parecido_con_neoclasico_ambient": "describe si encaja en 'neoclassical ambient underscore' (piano/cuerdas/pads lentos) y por qué"
 },
 "descripcion_para_buscar_o_generar": "2-3 frases en inglés tipo brief de biblioteca musical que describan una cama con esta estética, sin nombrar artistas"
}"""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out"); ap.add_argument("pares", nargs="+")
    ap.add_argument("--model", default="gemini-3.8-flash")
    a = ap.parse_args()
    env_path = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), ".env")
    if os.path.exists(env_path):
        for line in open(env_path, encoding="utf-8"):
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                k, v = line.split("=", 1); os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))
    if not os.environ.get("GEMINI_API_KEY"):
        sys.exit(f"Falta GEMINI_API_KEY en {env_path}")
    from google import genai
    client = genai.Client()
    partes = []
    subidos = []
    for par in a.pares:
        et, ruta = par.split("=", 1)
        f = client.files.upload(file=ruta)
        while getattr(f, "state", None) and str(f.state).endswith("PROCESSING"):
            time.sleep(1); f = client.files.get(name=f.name)
        subidos.append(f)
        partes.append({"type": "text", "text": f"Extracto '{et}' ({os.path.basename(ruta)}):"})
        partes.append({"type": "audio", "uri": f.uri, "mime_type": getattr(f, "mime_type", "audio/mpeg")})
    partes.append({"type": "text", "text": PROMPT})
    inter = client.interactions.create(model=a.model, input=partes)
    text = inter.output_text
    try:
        data = json.loads(text[text.find("{"): text.rfind("}") + 1])
    except Exception:
        data = {"raw": text}
    data["_meta"] = {"model": a.model, "extractos": a.pares, "usage": str(getattr(inter, "usage", None)), "fecha": time.strftime("%Y-%m-%d %H:%M")}
    json.dump(data, open(a.out, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    for f in subidos:
        try: client.files.delete(name=f.name)
        except Exception: pass
    print("guardado", a.out, "| uso:", getattr(inter, "usage", None))


if __name__ == "__main__":
    main()
