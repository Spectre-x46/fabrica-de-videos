#!/usr/bin/env python3
"""Etapa 2: codificación comparable de un video público de YouTube con la API oficial de Gemini (modo estático, fps 1).

Uso:
  venv/bin/python -I gemini_codificar_video.py <video_id> <canal_tag> <salida.json> [--fps 1] [--model gemini-3.8-flash] [--retries 4]

Devuelve un JSON con el LIBRO DE CÓDIGOS de la Etapa 2 (ver 99-registro/plan-etapa-2.md): gancho, esqueleto, protagonista,
analogías (pares concepto→metáfora), personajes, texto en pantalla, material real, humor, cierre, narración, montaje, estilo visual,
línea de tiempo cada 30 s, y lo que el modelo no pudo determinar. Cada campo lleva "estado": OBSERVADO (visto/oído) o INFERIDO.
El modelo es fiable para imagen, estructura y texto en pantalla, y NO fiable para SFX ni música (calibración en
05-tecnologia/prueba-gemini-planetas.md): esos campos se guardan pero se etiquetan como "no verificado" aguas abajo.
Lee GEMINI_API_KEY de /home/neo/VideosAutomatizados/.env. Nivel gratuito: ≤ 8 h de video de YouTube por día.
"""
import argparse, json, os, sys, time

PROMPT = """Eres un analista de lenguaje audiovisual de videos educativos animados. Analiza IMAGEN y AUDIO completos de este video y
devuelve SOLO un JSON (sin texto fuera del JSON) con esta forma. Marca cada campo con "estado": "OBSERVADO" (lo viste u oíste) o
"INFERIDO" (lo deduces). Si no puedes determinar algo escribe "no determinable". No inventes marcas de tiempo. Usa MM:SS.
{
 "idioma_narracion": "...",
 "gancho": {"tipo": "pregunta personal al espectador|afirmacion cotidiana|error ajeno o mito|dato sorprendente|escena narrativa|epigrafe o cita|logo|otro",
            "t_pregunta_titulo_dicha": "MM:SS o no", "primeros_15s_que_pasa": "...", "estado": "..."},
 "esqueleto": {"tipo": "taxonomia con rotulos|comparacion por ejes|cronologia|preguntas encadenadas|mitos vs ciencia|relato lineal|problema con protagonista|pruebas encadenadas|experimento mental|juicio o debate|lista|otro",
               "secciones": [{"desde":"MM:SS","hasta":"MM:SS","titulo_o_tema":"...","rotulo_en_pantalla":"literal o no"}], "estado": "..."},
 "protagonista": {"existe": true, "tipo": "persona real|personaje mitico|personaje inventado|narrador|objeto o concepto|ninguno", "descripcion": "...", "estado": "..."},
 "personajes": [{"descripcion_visual": "rasgos fijos: especie, ropa, color, accesorio", "rol": "...", "apariciones": ["MM:SS"], "habla": false}],
 "analogias": [{"t":"MM:SS","concepto":"...","metafora_u_objeto_cotidiano":"...","se_dibuja_literalmente": true, "estado":"..."}],
 "texto_en_pantalla": {"proporcion_estimada_de_tiempo_con_texto": "0-100 %", "tipos": ["rotulo de seccion","palabra clave","cifra grande","linea de tiempo","mapa","tabla","cita","credito de foto","otro"], "ejemplos": [{"t":"MM:SS","texto":"literal"}], "estado": "..."},
 "material_real": {"usa_fotos_o_video_real": false, "ejemplos": [{"t":"MM:SS","que":"...","credito_visible":"literal o no"}], "estado": "..."},
 "humor": {"chistes_verbales": [{"t":"MM:SS","cita":"..."}], "chistes_visuales": [{"t":"MM:SS","que":"..."}], "estado": "..."},
 "cierre": {"desde":"MM:SS","tipo": ["chiste","frase memorable","llamado a la accion","dato extra","pregunta abierta","tarjeta de videos","patrocinador","creditos"], "cita": "...", "estado": "..."},
 "narracion": {"n_voces": 1, "genero_voz": "...", "ppm_estimado": 0, "tono": "...", "acotaciones_o_cambios_de_voz": [{"t":"MM:SS","que":"..."}], "estado": "..."},
 "montaje": {"n_cortes_estimado": 0, "cortes_por_minuto": 0, "transiciones_tipicas": ["corte seco","fundido","barrido","zoom","camara que se mueve sobre escenario continuo"], "estado": "..."},
 "estilo_visual": {"tecnica": "2D plano|2D con texturas|recortes|3D|pizarra|mixto", "paleta": "...", "fondo_tipico": "...", "personajes_dibujados": true, "camara": "fija|paneos|zooms", "estado": "..."},
 "sonido_no_verificado": {"sfx": [{"t":"MM:SS","que":"...","con_que_imagen":"..."}], "musica": [{"desde":"MM:SS","hasta":"MM:SS","caracter":"...","nivel":"bajo narracion|protagonista|silencio"}], "estado": "INFERIDO"},
 "linea_de_tiempo_30s": [{"t":"MM:SS","imagen":"...","voz":"tema de lo que dice"}],
 "no_procesado": "qué partes o pistas no pudiste procesar"
}"""


def cargar_env():
    env_path = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), ".env")
    if os.path.exists(env_path):
        for line in open(env_path, encoding="utf-8"):
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                k, v = line.split("=", 1); os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("video_id"); ap.add_argument("canal"); ap.add_argument("out")
    ap.add_argument("--fps", type=float, default=1.0)
    ap.add_argument("--model", default="gemini-3.8-flash")
    ap.add_argument("--archivo", default=None, help="archivo local aportado por el usuario (se sube por Files API y se borra al terminar) en vez de la URL de YouTube")
    ap.add_argument("--retries", type=int, default=2)
    a = ap.parse_args()
    cargar_env()
    if not os.environ.get("GEMINI_API_KEY"):
        sys.exit("Falta GEMINI_API_KEY")
    from google import genai
    from google.genai import types
    client = genai.Client(http_options=types.HttpOptions(timeout=600000, retry_options=types.HttpRetryOptions(attempts=1)))  # sin reintentos silenciosos: un 429 de cuota debe verse
    url = f"https://www.youtube.com/watch?v={a.video_id}"
    subido = None
    if a.archivo:  # vía local: no usa la cuota de video de YouTube por URL
        subido = client.files.upload(file=a.archivo)
        while str(getattr(subido, "state", "")).endswith("PROCESSING"):
            time.sleep(3); subido = client.files.get(name=subido.name)
        fuente = {"type": "video", "uri": subido.uri, "mime_type": subido.mime_type}
        fuente["processing"] = {"type": "static", "fps": a.fps}
    else:
        fuente = {"type": "video", "uri": url, "processing": {"type": "static", "fps": a.fps}}
    espera = 65  # el límite por minuto se libera en ~60 s; esperar menos gasta peticiones del cupo diario
    for intento in range(a.retries):
        try:
            t0 = time.time()
            inter = client.interactions.create(model=a.model, input=[
                fuente,
                {"type": "text", "text": PROMPT}])
            break
        except Exception as e:  # 429 / 5xx: espera y reintenta, salvo cuota diaria agotada
            print(f"intento {intento + 1} falló: {str(e)[:200]}", file=sys.stderr)
            if "RESOURCE_EXHAUSTED" in str(e) or "quota" in str(e).lower():
                sys.exit("CUOTA AGOTADA para " + a.model)
            if intento == a.retries - 1:
                raise
            time.sleep(espera if "503" not in str(e) else 120); espera *= 2  # 503 = alta demanda: esperar más
    if subido is not None:
        try: client.files.delete(name=subido.name)
        except Exception: pass
    text = inter.output_text
    try:
        data = json.loads(text[text.find("{"): text.rfind("}") + 1])
    except Exception:
        data = {"raw": text}
    data["_meta"] = {"video_id": a.video_id, "canal": a.canal, "url": url, "fuente": ("archivo local: " + os.path.basename(a.archivo)) if a.archivo else "URL de YouTube", "model": a.model, "fps": a.fps,
                     "usage": str(getattr(inter, "usage", None)), "segundos": round(time.time() - t0, 1), "fecha": time.strftime("%Y-%m-%d %H:%M")}
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    json.dump(data, open(a.out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("guardado", a.out, "|", data["_meta"]["segundos"], "s |", data["_meta"]["usage"][:160])


if __name__ == "__main__":
    main()
