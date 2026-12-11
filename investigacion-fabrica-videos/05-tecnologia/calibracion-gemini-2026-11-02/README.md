# Calibración de Gemini como juez de videos (02-11-2026)

Modelo `gemini-3.8-flash` por API, con `fabrica/herramientas/gemini_revisar_video.py --prompt prompt-puntajes.txt`. Videos en 360p con nombres neutros. Sufrir (CuriosaMente) quedó sin medir porque se agotó la cuota de la API. El polerón largo tiene dos repeticiones.

| Video | Alguien | Imagen y voz | Se entiende | Fluido | Engancha | Me toca | Me quedaría | Me iría en |
|---|---|---|---|---|---|---|---|---|
| Planetas (CuriosaMente, 590 mil vistas) | 2/1/1 | 5/5/5 | 5/5/5 | 5/4/5 | 4/3/4 | 3/3/3 | 3.5 | 02:16 · 02:16 · 02:17 |
| Polerón largo (aprobado por Felipe) | 4/4 | 5/5 | 5/5 | 5/5 | 4/5 | 4/5 | 3.8 | ninguno · ninguno |
| Árbol (rechazado por Felipe) | 3/3/4 | 5/5/5 | 5/5/5 | 5/5/5 | 5/4/5 | 4/4/4 | 3.9 | ninguno · ninguno · ninguno |
| Clip V2 (mayor alcance) | 3/3/3 | 5/5/5 | 5/5/5 | 4/5/5 | 4/4/4 | 4/4/4 | 3.8 | ninguno · 00:30 · 00:29 |
| Clip V1 | 4/4/4 | 5/5/5 | 5/5/5 | 5/5/5 | 4/4/4 | 4/4/4 | 3.9 | ninguno · ninguno · 00:34 |
| Clip V3 | 4/4/3 | 5/5/5 | 5/5/5 | 5/5/5 | 4/4/4 | 4/4/4 | 3.9 | ninguno · 00:40 · 00:40 |

**Lectura:** «engancha» no distingue: el árbol, rechazado, saca notas iguales o mejores que Planetas, un video con 590 mil vistas. «Se entiende» es 5 en todos. Por eso `gemini_revisar_video.py` quedó en modo descriptivo y ningún puntaje decide. Son 6 videos: sirve para descartar este uso, no para concluir nada más.

## ChatGPT (GPT-6 y GPT-5.6 Sol, en high)

Con V2 adjunto, los dos describen fotogramas y dicen que no pueden oír ni transcribir el audio. Prueba a ciegas de cuatro guiones (`comparacion-guiones/guion-gpt6.md`, `guion-sol.md`, clave en `clave-guiones.txt`), una sola corrida: los dos dejan último al árbol y entienden mejor la grasa con el físico. GPT-6 aprueba la versión que Felipe llamó «clase» y GPT-5.6 Sol, la del físico. Los dos dejan en tercer lugar al polerón, que Felipe aprobó. Sirve como lector en frío de texto, no como juez.
