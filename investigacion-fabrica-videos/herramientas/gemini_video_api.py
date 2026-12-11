#!/usr/bin/env python3
"""Análisis audiovisual de un video público de YouTube con la API oficial de Gemini.

NO EJECUTADO en la sesión del 2026-10-13: no había GEMINI_API_KEY en el entorno.
Para usarlo: crear una clave en https://aistudio.google.com/apikey (nivel gratuito disponible),
`export GEMINI_API_KEY=...`, `pip install google-genai`, y correr:

    python3 gemini_video_api.py https://www.youtube.com/watch?v=cO7FrGZed5w salida.json [--fps 2] [--model gemini-3.8-flash]

Qué hace (según docs/video-understanding, leídas 2026-10-13):
- Modo ESTÁTICO (por defecto en la API): Gemini muestrea el video a `fps` (1 por defecto) y procesa el audio
  (32 tokens/s). Pasamos la URL de YouTube directamente (solo videos públicos; nivel gratuito ≤ 8 h/día).
- Pedimos salida JSON con marcas MM:SS y etiqueta OBSERVADO/INFERIDO por fila.
Costo aproximado (resolución media, fps=1): ~300 tokens/s → 6 min ≈ 108k tokens ≈ US$0,08 en Flash de pago, US$0 en nivel gratuito.
"""
import argparse, json, os, sys

PROMPT = """Eres un analista de lenguaje audiovisual. Analiza la IMAGEN y el AUDIO de este video.
Devuelve SOLO un JSON con esta forma (sin texto fuera del JSON):
{
 "cortes": [{"t":"MM:SS","descripcion":"...","estado":"OBSERVADO|INFERIDO"}],
 "transiciones": [{"t":"MM:SS","tipo":"corte seco|fundido|barrido|zoom|otro","estado":"..."}],
 "sfx": [{"t":"MM:SS","sonido":"...","imagen":"qué ocurre en pantalla","estado":"..."}],
 "musica": [{"desde":"MM:SS","hasta":"MM:SS","caracter":"tempo/instrumentación/ánimo","volumen":"bajo narración|protagonista|silencio","estado":"..."}],
 "narracion": {"voz":"...","wpm_estimado":0,"pausas_mayores_1s":[{"desde":"MM:SS","hasta":"MM:SS"}],"cambios_entonacion":[{"t":"MM:SS","tipo":"chiste|acotación|énfasis|pregunta","cita":"..."}]},
 "sincronizacion": [{"t":"MM:SS","palabra":"...","evento_visual_o_sonoro":"...","estado":"..."}],
 "texto_en_pantalla": [{"t":"MM:SS","texto":"literal","estado":"..."}],
 "movimiento": [{"t":"MM:SS","tipo":"...","ejemplo":"...","estado":"..."}],
 "no_procesado": "qué partes o pistas no pudiste procesar"
}
Reglas: marca OBSERVADO solo lo que viste u oíste; si no puedes determinar algo escribe "no determinable"; no inventes marcas de tiempo."""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("url"); ap.add_argument("out")
    ap.add_argument("--fps", type=float, default=1.0)
    ap.add_argument("--model", default="gemini-3.8-flash")
    ap.add_argument("--start", type=int, default=None, help="segundo inicial (clipping)")
    ap.add_argument("--end", type=int, default=None, help="segundo final (clipping)")
    a = ap.parse_args()
    # Carga /home/neo/VideosAutomatizados/.env si existe (formato CLAVE=valor), sin dependencias extra
    env_path = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), ".env")
    if os.path.exists(env_path):
        for line in open(env_path, encoding="utf-8"):
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                k, v = line.split("=", 1); os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))
    if not os.environ.get("GEMINI_API_KEY") or "pega_aqui" in os.environ["GEMINI_API_KEY"]:
        sys.exit(f"Falta GEMINI_API_KEY: escríbela en {env_path} (crear en https://aistudio.google.com/apikey)")
    from google import genai  # pip install google-genai
    client = genai.Client()
    processing = {"type": "static", "fps": a.fps}
    if a.start is not None: processing["start_offset"] = f"{a.start}s"
    if a.end is not None: processing["end_offset"] = f"{a.end}s"
    interaction = client.interactions.create(
        model=a.model,
        input=[
            {"type": "video", "uri": a.url, "processing": processing},
            {"type": "text", "text": PROMPT},
        ],
    )
    text = interaction.output_text
    try:
        data = json.loads(text[text.find("{"): text.rfind("}") + 1])
    except Exception:
        data = {"raw": text}
    usage = getattr(interaction, "usage", None)
    data["_meta"] = {"model": a.model, "fps": a.fps, "url": a.url, "usage": str(usage)}
    with open(a.out, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    print("guardado", a.out, "| uso:", usage)


if __name__ == "__main__":
    main()
