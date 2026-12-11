#!/usr/bin/env python3
"""Narración con ElevenLabs (endpoint with-timestamps). Lee ELEVENLABS_API_KEY de /home/neo/VideosAutomatizados/.env.

Uso: python3 -I voz_elevenlabs.py <guion.md> <salida_sin_ext> [--voz ID] [--modelo eleven_v4]
- Toma el texto narrado del guion: quita las anclas [#…] y deja las etiquetas de actuación ([whispers], …).
- Guarda <salida>.mp3, <salida>.alineacion.json (tiempos por carácter) y <salida>.texto.txt (lo enviado).
- Imprime los créditos usados (antes/después) para no gastar a ciegas.
"""
import argparse, base64, json, os, re, sys, urllib.request

RAIZ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

def clave():
    for l in open(os.path.join(RAIZ, ".env"), encoding="utf-8"):
        if l.startswith("ELEVENLABS_API_KEY="):
            return l.split("=", 1)[1].strip().strip('"').strip("'")
    sys.exit("Falta ELEVENLABS_API_KEY en .env")

def pedir(url, k, datos=None):
    req = urllib.request.Request(url, data=json.dumps(datos).encode() if datos else None,
                                 headers={"xi-api-key": k, "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=300) as r:
        return json.load(r)

def texto_narrado(md):
    # párrafos separados por línea en blanco: la voz hace una pausa mayor entre ellos
    parrafos = [p.strip() for p in open(md, encoding="utf-8").read().split("\n\n")]
    parrafos = [p for p in parrafos if p and not p.startswith("#") and not p.startswith("Texto narrado")]
    parrafos = [re.sub(r"\s+", " ", re.sub(r"\[#[^\]]+\]\s*", "", p)).strip() for p in parrafos]
    return "\n\n".join(parrafos)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("guion"); ap.add_argument("salida")
    ap.add_argument("--voz", default="NDx3GTwfaeouBvRv4NrB")
    ap.add_argument("--modelo", default="eleven_v4")
    a = ap.parse_args()
    k = clave()
    antes = pedir("https://api.elevenlabs.io/v1/user/subscription", k)["character_count"]
    texto = texto_narrado(a.guion)
    r = pedir(f"https://api.elevenlabs.io/v1/text-to-speech/{a.voz}/with-timestamps?output_format=mp3_44100_128", k,
              {"text": texto, "model_id": a.modelo})
    os.makedirs(os.path.dirname(os.path.abspath(a.salida)), exist_ok=True)
    open(a.salida + ".mp3", "wb").write(base64.b64decode(r["audio_base64"]))
    json.dump({"voz": a.voz, "modelo": a.modelo, "alignment": r.get("alignment"), "normalized_alignment": r.get("normalized_alignment")},
              open(a.salida + ".alineacion.json", "w", encoding="utf-8"), ensure_ascii=False)
    open(a.salida + ".texto.txt", "w", encoding="utf-8").write(texto + "\n")
    despues = pedir("https://api.elevenlabs.io/v1/user/subscription", k)["character_count"]
    print(f"guardado {a.salida}.mp3 | {len(texto)} caracteres enviados | créditos usados {despues - antes} (total {despues})")

if __name__ == "__main__":
    main()
