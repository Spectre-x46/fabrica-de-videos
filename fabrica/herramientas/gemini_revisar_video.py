#!/usr/bin/env python3
"""Hace que Gemini vea y oiga un video y describa, tramo por tramo, quién está en pantalla, qué le pasa y si calza con la voz.

Uso: python3 -I gemini_revisar_video.py <archivo.mp4 | URL de YouTube> <salida.json> [--modelo M] [--repeticiones 1] [--prompt archivo]
Sale JSON con una lista de respuestas, una por repetición. La clave se toma de GEMINI_API_KEY en .env y nunca se imprime.
Solo describe y señala defectos concretos. No puntúa: el 02-11-2026, al pedirle «engancha» de 1 a 5, le puso 4 o 5 a casi todo,
incluido un video que el dueño rechazó (investigacion-fabrica-videos/05-tecnologia/calibracion-gemini-2026-11-02/). El sonido
(efectos y música) se probó poco fiable el 13-10-2026 (investigacion-fabrica-videos/05-tecnologia/prueba-gemini-planetas.md).
"""
import argparse, json, mimetypes, os, re, sys, time, urllib.error, urllib.request

RAIZ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
API = "https://generativelanguage.googleapis.com"
PROMPT = """Mira y escucha este video completo y describe lo que hay. No lo evalúes ni digas si es bueno.

Divide el video en tramos de unos 30 segundos (o de unos 5 si dura menos de 1 minuto) y responde solo con un objeto JSON, sin texto antes ni después:
{
 "tramos": [{"desde": "MM:SS", "hasta": "MM:SS",
   "quien_o_que_esta_en_pantalla": "con su gesto o acción; «nada que cambie» si solo hay fondo, esquemas o rótulos",
   "que_le_pasa_o_cambia": "lo que ocurre a la vista",
   "que_dice_la_voz": "resumen de una frase",
   "calza_con_la_voz": "si|parcial|no",
   "la_imagen_aporta_algo_que_la_voz_no_dice": "qué, o «no»",
   "voz_le_habla_al_espectador": "si|no"}],
 "tramos_sin_cambio_visual": ["MM:SS-MM:SS"],
 "frases_confusas": [{"tiempo": "MM:SS", "cita": "cita textual de la voz", "por_que": "..."}],
 "escena_decisiva": {"tiempo": "MM:SS", "que_se_ve": "la imagen que más explica o sorprende; «ninguna» si no la hay"}
}
No inventes efectos de sonido ni describas la música."""


def clave():
    for l in open(os.path.join(RAIZ, ".env"), encoding="utf-8"):
        if l.startswith("GEMINI_API_KEY="):
            return l.split("=", 1)[1].strip().strip('"').strip("'")
    sys.exit("Falta GEMINI_API_KEY en .env")


def pedir(url, datos=None, cabeceras=None, metodo=None, intentos=6):
    for i in range(intentos):
        req = urllib.request.Request(url, data=datos, headers=cabeceras or {}, method=metodo)
        try:
            with urllib.request.urlopen(req, timeout=600) as r:
                return r.read(), r.headers
        except urllib.error.HTTPError as e:
            if e.code in (429, 500, 502, 503, 504) and i < intentos - 1:
                time.sleep(min(120, 15 * 2**i))
                continue
            sys.exit(f"HTTP {e.code}: {e.read().decode('utf-8', 'replace')[:300]}")
        except (urllib.error.URLError, TimeoutError):
            if i < intentos - 1:
                time.sleep(20)
                continue
            raise


def subir(ruta, k):
    tam = os.path.getsize(ruta)
    tipo = mimetypes.guess_type(ruta)[0] or "video/mp4"
    _, h = pedir(f"{API}/upload/v1beta/files", json.dumps({"file": {"display_name": "video"}}).encode(),
                 {"x-goog-api-key": k, "X-Goog-Upload-Protocol": "resumable", "X-Goog-Upload-Command": "start",
                  "X-Goog-Upload-Header-Content-Length": str(tam), "X-Goog-Upload-Header-Content-Type": tipo,
                  "Content-Type": "application/json"})
    with open(ruta, "rb") as f:
        cuerpo, _ = pedir(h["X-Goog-Upload-URL"], f.read(), {"X-Goog-Upload-Command": "upload, finalize",
                                                             "X-Goog-Upload-Offset": "0"})
    arch = json.loads(cuerpo)["file"]
    while arch["state"] == "PROCESSING":
        time.sleep(5)
        arch = json.loads(pedir(f"{API}/v1beta/{arch['name']}", cabeceras={"x-goog-api-key": k})[0])
    if arch["state"] != "ACTIVE":
        sys.exit(f"Archivo en estado {arch['state']}")
    return arch["uri"], tipo


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("video"); ap.add_argument("salida")
    ap.add_argument("--modelo", default="gemini-3.8-flash"); ap.add_argument("--repeticiones", type=int, default=1); ap.add_argument("--prompt", help="archivo con otra pregunta (calibraciones)")
    a = ap.parse_args()
    k = clave()
    if a.video.startswith("http"):
        parte = {"file_data": {"file_uri": a.video}}
    else:
        uri, tipo = subir(a.video, k)
        parte = {"file_data": {"file_uri": uri, "mime_type": tipo}}
    cuerpo = json.dumps({"contents": [{"parts": [parte, {"text": open(a.prompt, encoding="utf-8").read() if a.prompt else PROMPT}]}],
                         "generationConfig": {"responseMimeType": "application/json"}}).encode()
    salida = []
    for _ in range(a.repeticiones):
        r, _h = pedir(f"{API}/v1beta/models/{a.modelo}:generateContent", cuerpo,
                      {"x-goog-api-key": k, "Content-Type": "application/json"})
        d = json.loads(r)
        texto = "".join(p.get("text", "") for p in d["candidates"][0]["content"]["parts"])
        m = re.search(r"\{.*\}", texto, re.S)
        salida.append({"respuesta": json.loads(m.group(0)) if m else texto, "uso": d.get("usageMetadata")})
        json.dump({"modelo": a.modelo, "repeticiones": salida}, open(a.salida, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("ok", a.salida, len(salida))


if __name__ == "__main__":
    main()
