# Alternativas de audio: voz, música, SFX y mezcla (Etapa 4)

Fecha de consulta de todas las fuentes: **2026-10-13** (salvo que se indique otra). Investigación sin instalar nada, sin cuentas y sin llamar APIs con claves. Precios en USD de páginas públicas, sin impuestos. Tipo de cambio usado: 1 USD = 977 CLP = 18,3 MXN (open.er-api.com, 2026-10-12).

Etiquetas: **HV** = HECHO VERIFICADO (página oficial abierta hoy), **IF** = INFERENCIA FUNDAMENTADA (fuente secundaria o cálculo), **DESC** = DESCONOCIDO.

> **Actualización 2026-10-13 (noche):** la §1 tiene datos superados. Gemini 3.8 TTS ya replica la voz propia; Chirp 3 Instant Custom Voice exige allowlist; Fish S2 Pro no es comercial; ElevenLabs v4 admite PVC. La versión vigente está en `../11-etapa-5/voz-y-clonacion.md` (§6, correcciones).

## 0. Qué necesitamos (resumen de las etapas anteriores)

- **Voz** (`05-tecnologia/medicion-audio/`): un solo narrador estable; 145-176 palabras/min según el tema; pausas de 0,5-0,9 s entre oraciones y de 1,2-2 s en cambios de sección; rango de f0 de unos 12,6 semitonos; **apartes cómicos dichos 3-4 dB más bajo y con una caída de unos 12 semitonos**. Para sincronizar la animación hacen falta **timestamps por palabra** (el repo de Hasan los saca de ElevenLabs `/with-timestamps`, `hallazgos-clave.md` §3).
- **Música** (`06-sonido/guia-direccion-musical.md`): cama continua y grave (menos del 5 % de su energía en 2-5 kHz), nivel fijo por bloque **sin ducking**, 16-22 dB por debajo de la voz, 2-4 cues por video más un sting y un cierre. Lo que da identidad es un **tema propio estable** (el procedimiento de mezcla es del género, según `comparacion-sonora-entre-canales.md`). Conviene tener stems separados (pad / plucks / bajo).
- **SFX**: cortos, ligados a objetos que se mueven o aparecen, 7-13 por minuto en ráfagas.
- **Mezcla**: −14 a −16 LUFS integrados, picos por debajo de −1 dBTP, LRA de 3-5 LU.

Supuestos de cálculo usados en todo el documento:

- **S1**: 1 min de narración ≈ 160 palabras ≈ **1.000 caracteres**. Coincide con ElevenLabs, que dice "121.000 créditos ≈ 121 min" (HV).
- **S2**: factor de regeneración ×1,5 (líneas que se rehacen).
- **S3**: 4 videos al mes de 10 min = **40 min de video al mes**.
- **S4**: video de 10 min con 4 cues más sting y cierre.

---

## 1. Voz

### 1a. Locutor humano: tarifas de referencia

| Fuente | Tarifa | Qué incluye | Etiqueta |
|---|---|---|---|
| Gravy For The Brain, EE. UU., "Corporate/Explainer" | **35 / 50 / 100 USD por minuto terminado** (bajo / medio / alto); mínimo típico de 300 USD | Uso web durante 1 año, sin anuncios pagados | HV ([rates.gravyforthebrain.com, en_US](https://rates.gravyforthebrain.com/?view=1&country=en_US)) |
| Gravy For The Brain, EE. UU., e-learning | 15 / 35 / 50 USD por minuto terminado (0,10-0,30 USD por palabra) | Sin pago por uso | HV (misma página) |
| Gravy For The Brain, México (incluye la tabla AMELOC) | E-learning: 25-30 USD/min, o 300 USD por 5 min y 600 USD por 15 min. **Uso en YouTube (3-5 min): 240-300 USD por 6 meses**, que se suma a la grabación y se duplica para un año o para canales con mucho tráfico | Hay que negociar uso y renovación | HV ([es_MX](https://rates.gravyforthebrain.com/?view=1&country=es_MX)) |
| Chile | 20.000-100.000 CLP por minuto de audio (≈ 20-100 USD) | Sin detalle de uso | IF (fragmento de búsqueda de 2x3.cl; la página devuelve 403). **No encontré un tarifario gremial chileno vigente**: DESC |
| Argentina (SAL) | Sin tarifario freelance 2026 publicado; los convenios que aparecen son de radio | — | DESC |
| GVAA Rate Guide 2026 | Requiere registro y aceptar términos | — | DESC ([globalvoiceacademy.com](https://globalvoiceacademy.com/gvaa-rate-guide-2/)) |
| Fiverr / Voices.com | Fiverr pidió captcha (403) y Voices.com respondió 403 | — | DESC |
| Gravy For The Brain, "TTS / AI Voice" (vender la voz para entrenar un modelo) | 10.000 / 20.000 / 40.000 USD como compra total | Referencia si se quiere clonar al locutor | HV (es_MX, pestaña TTS) |

**Lectura (IF):** en Latinoamérica, un video de 10 min con un locutor cuesta unos **300-1.000 USD** (grabación más uso en YouTube) y en EE. UU. 350-1.000 USD. El uso suele licenciarse **por plazo** (6-12 meses), así que hay que pedir **compra total perpetua** para un canal que vive de su archivo.

### 1b. TTS comercial

| Servicio | Precio de lista | Costo por min de narración (S1) | Español latino / chileno | Timestamps por palabra | Pausas / énfasis / apartes | Uso comercial | Clonación |
|---|---|---|---|---|---|---|---|
| **ElevenLabs** (Multilingual v2, v3, v4) | API: 0,08 USD por 1.000 caracteres (Flash/Turbo: 0,04). Planes: Starter 6 USD, Creator 22 USD (121.000 créditos), Pro 99 USD (600.000) | **0,08 USD** por API; 0,18 USD con Creator usado al 100 % | Voces de la biblioteca en muchos acentos; cuántas son chilenas: DESC | **Sí**, alineación por carácter que se colapsa a palabras (HV en docs; el repo de Hasan lo usa con v2 y v3) | `<break>` hasta 3 s solo en modelos anteriores; **v3 y v4 no admiten break**. Usan puntuación, MAYÚSCULAS y *audio tags* tipo `[whispers]`; velocidad 0,7-1,2 | Solo planes pagos (Términos §1(c)); los usuarios gratis no pueden usarlo comercialmente | PVC (clon profesional) **solo de la propia voz**: "Even with their consent, you cannot clone someone else's voice"; hay verificación y piden 30-180 min de audio. IVC (clon instantáneo) exige consentimiento explícito (Use Policy §3) |
| **Azure Speech** | Neural 15 USD/1M; **Neural HD 22 USD/1M**; Custom Neural 24 USD/1M + entrenamiento 52 USD/h + hosting 4,032 USD/h (≈ 2.940 USD/mes si el endpoint está siempre activo); 0,5M caracteres gratis al mes | **0,015** (Neural) / **0,022** (HD) | 22 locales en español. **es-CL: solo 2 voces estándar** (Catalina, Lorenzo). es-MX: 15 estándar + 2 Multilingual + 2 DragonHD + 2 MAI-Voice-2 (con estilos como *whispering*) | **Sí**, eventos `WordBoundary` con offset y duración | SSML completo (`break`, `prosody`, estilos) | De pago, sí (IF: términos generales de Azure, no leídos hoy) | Custom Neural Voice: el acceso limitado y el consentimiento grabado del locutor son IF, no verificados hoy |
| **Google Cloud TTS** | Chirp 3 HD 30 USD/1M; Studio 160 USD/1M; Neural2 16 USD/1M; voz personalizada instantánea 60 USD/1M. Gemini TTS: **3.8 Flash, 0,50 USD por 1M de tokens de entrada + 9 USD por 1M de tokens de audio hasta el 31-12-2026 (18 USD desde 2027)**, a 25 tokens de audio por segundo | Chirp 3 HD **0,03**; Gemini 3.8 Flash **≈ 0,014** (0,027 en 2027) | Chirp 3 HD: **solo es-ES y es-US** | Chirp 3 HD: `<mark>`/timepoints **no documentados** (HV: "tags not on this list will be ignored"). Gemini TTS: DESC, probablemente no; habría que alinear aparte | Chirp 3 HD: `[pause short/long]` y `speaking_rate` 0,25-2,0. Gemini: estilo por prompt | De pago, sí (IF) | Voz personalizada instantánea (consentimiento: DESC) |
| **Amazon Polly** | Neural 16 USD/1M; Generative 30 USD/1M; Long-Form 100 USD/1M | 0,016 / 0,03 / 0,10 | Voces es-MX y es-US (lista exacta: DESC) | **Speech marks por palabra en Standard, Neural y Long-Form; no en Generative** (HV) | SSML | De pago, sí (IF) | Brand Voice solo por contrato (DESC) |
| **OpenAI** | tts-1 15 USD/1M caracteres; tts-1-hd 30 USD/1M; gpt-4o-mini-tts 0,60 USD por 1M de tokens de texto + 12 USD por 1M de tokens de audio | 0,015 / 0,03 / DESC (no publican tokens por minuto) | Voces multilingües sin acento regional garantizado (IF) | **No** (IF): hay que hacer alineación forzada | Instrucciones de estilo en gpt-4o-mini-tts | Sí (IF) | No ofrece clonación pública (IF) |
| **Epidemic Sound "Voiceovers"** (incluido en la suscripción) | Hasta 5 h al mes con el plan Creator (≈ 5,1 USD/mes) | ≈ 0 marginal | DESC | DESC | DESC | Licencia de Epidemic | "Voice replicas": 1 en Creator, 3 en Pro, 5 en Pro Plus |

Fuentes: [elevenlabs.io/pricing](https://elevenlabs.io/pricing), [/pricing/api](https://elevenlabs.io/pricing/api), [terms-of-use](https://elevenlabs.io/terms-of-use), [use-policy](https://elevenlabs.io/use-policy), [docs: with-timestamps](https://elevenlabs.io/docs/api-reference/text-to-speech/convert-with-timestamps), [docs: controls](https://elevenlabs.io/docs/best-practices/prompting/controls), [docs: PVC](https://elevenlabs.io/docs/product-guides/voices/voice-cloning/professional-voice-cloning); Azure: API pública de precios [prices.azure.com](https://prices.azure.com/api/retail/prices) (eastus), [idiomas](https://learn.microsoft.com/en-us/azure/ai-services/speech-service/language-support?tabs=tts), [WordBoundary](https://learn.microsoft.com/en-us/azure/ai-services/speech-service/how-to-speech-synthesis); [Google precios](https://cloud.google.com/text-to-speech/pricing), [Chirp 3 HD](https://docs.cloud.google.com/text-to-speech/docs/chirp3-hd); [Polly precios](https://aws.amazon.com/polly/pricing/), [speech marks](https://docs.aws.amazon.com/polly/latest/dg/speechmarks.html); [OpenAI precios](https://developers.openai.com/api/docs/pricing); [Epidemic precios](https://www.epidemicsound.com/pricing/).

**Observaciones clave:**

1. **HV + IF: el control de pausas no tiene por qué depender del motor.** Si se genera **oración por oración** (como `gen_voice.py` del repo de Hasan) y los silencios se insertan con ffmpeg, cualquier TTS cumple la especificación de pausas (0,5-0,9 s / 1,2-2 s) y el aparte puede bajarse −3,6 dB por código. Lo que **no** se resuelve por código es la **entonación del aparte** (la caída de unos 12 semitonos) ni el rango de una octava. Eso es lo que hay que comparar entre motores (HIPÓTESIS de la Etapa 3, sin probar).
2. **IF: los timestamps tampoco son un requisito duro del motor.** La alineación forzada local con WhisperX (BSD-2-Clause, activo en 2026-09, HV vía GitHub API) da tiempos por palabra sobre cualquier audio. Así entran OpenAI, Gemini y los TTS locales.
3. **HV: el acento chileno está mal cubierto.** Azure solo tiene 2 voces es-CL estándar y Google Chirp 3 HD solo tiene es-ES/es-US. Un español neutro mexicano o estadounidense es lo realista; una voz chilena exige locutor humano o clon.
4. **HV: para una versión en inglés**, ElevenLabs v3/v4 (70-90+ idiomas) mantiene la misma voz; Azure y Google usarían otra voz por idioma.

### 1c. TTS abiertos / locales

| Modelo | Licencia de pesos | ¿Comercial? | Español | Hardware (IF) | Etiqueta |
|---|---|---|---|---|---|
| **XTTS-v2** (Coqui) | Coqui Public Model License: "allows only non-commercial use of a machine learning model **and its outputs**" | **No.** Coqui cerró a comienzos de 2024 (IF), así que no hay licencia comercial que comprar | Sí (17 idiomas), clona con unos segundos de audio | GPU de ~4-6 GB | HV ([LICENSE](https://huggingface.co/coqui/XTTS-v2)) |
| **F5-TTS** | Código MIT; **pesos CC-BY-NC-4.0** (datos Emilia) | **No** con los pesos oficiales | Pesos oficiales en inglés y chino; existen finetunes comunitarios en español (DESC) | GPU | HV ([HF](https://huggingface.co/SWivid/F5-TTS)) |
| **Kokoro-82M** | Apache-2.0 | Sí | Solo 3 voces (dora, alex, santa) **sin nota de calidad**; el propio autor advierte que el soporte no inglés "may be absent or thin" | CPU basta (82M parámetros) | HV ([VOICES.md](https://huggingface.co/hexgrad/Kokoro-82M/blob/main/VOICES.md)) |
| **Piper** | Código GPL-3.0 (el proyecto se mudó a OHF-Voice/piper1-gpl y busca mantenedores); cada voz tiene su propia licencia | Depende de la voz (DESC) | es_MX, es_AR, es_ES | CPU, incluso Raspberry Pi | HV ([repo](https://github.com/OHF-Voice/piper1-gpl), [voces](https://huggingface.co/rhasspy/piper-voices/tree/main/es)). Calidad "robótica" para narración: IF |
| **Chatterbox Multilingual V3** (Resemble AI) | **MIT** | Sí | Sí, incluido un **finetune específico de español latino** | 0,5B parámetros: GPU de 6-8 GB | HV ([HF](https://huggingface.co/ResembleAI/chatterbox)). Toda salida lleva la marca de agua PerTh |
| **Qwen3-TTS** (Alibaba, enero 2026) | **Apache-2.0** | Sí | Sí (10 idiomas); clonación con 3 s de audio | 0,6B (2,5 GB) o 1,7B (4,5 GB) | HV (licencia vía GitHub API); idiomas y tamaños: IF (fuentes secundarias) |
| **Fish-Speech / OpenAudio** | "Fish Audio Community License" (versión del 13-10-2026) | **Sí mientras los ingresos anuales sean < 500.000 USD**; entregar solo audio a clientes está permitido | Sí (DESC calidad) | GPU | HV ([LICENSE](https://github.com/fishaudio/fish-speech)) |
| IndexTTS2 (bilibili) | "bilibili Model Use License" | DESC (no leída entera) | DESC | GPU | HV solo sobre el nombre de la licencia |

**Hardware disponible (IF):** `lspci` muestra una **RTX 3060 Mobile** (normalmente 6 GB de VRAM), 16 hilos y 30 GB de RAM, pero **no hay driver NVIDIA activo** (`nvidia-smi` no existe). Sin instalarlo, solo Kokoro y Piper corren razonablemente en CPU. La calidad en español de Chatterbox LatAm y Qwen3-TTS para narración larga **no está medida: DESC**.

---

## 2. Música

### 2a. Bibliotecas con licencia

| Biblioteca | Precio (público) | YouTube monetizado | Content ID | Tras cancelar | Etiqueta |
|---|---|---|---|---|---|
| **Epidemic Sound** | Precio en CLP con facturación anual: **Creator CLP 4.990/mes (≈ 5,1 USD)**, Pro CLP 8.990 (≈ 9,2 USD), Pro Plus CLP 21.100 (≈ 21,6 USD). 55.000 temas y 250.000 SFX | Sí. **Creator: 1 canal por plataforma; Pro: 3** (necesario si hay canal en inglés) | "Publish and monetize… safe from copyright claims"; incluye indemnización | "Any content you publish while you have a free trial or plan is protected, even after you cancel" | HV ([pricing](https://www.epidemicsound.com/pricing/)). El precio mensual sin compromiso anual es DESC |
| **Artlist** | Music & SFX "Starting at" **9,99 USD/mes**; plan Max 50,66 USD/mes (anual) | "You can monetize your videos with any paid plan" | Liberación vía "SyncID" (DESC el detalle) | "All projects you create and publish while your subscription is active are covered forever" | HV ([pricing](https://artlist.io/page/pricing/max?tab=creative-assets)). Límite de canales: IF (Social = 1 canal por plataforma, según fuentes secundarias) |
| **Musicbed** | "View Pricing" (precio no visible) | Individual: incluye monetización en YouTube, cuentas de hasta 1M seguidores | No menciona whitelisting | DESC | HV / DESC ([pricing](https://www.musicbed.com/pricing)) |
| **YouTube Audio Library** | Gratis | Sí, dentro del Programa de Socios; algunas pistas CC piden atribución | "Copyright-safe music… won't be claimed… through Content ID" | — | HV ([support 3376882](https://support.google.com/youtube/answer/3376882)). Uso fuera de YouTube: no cubierto |

**Riesgo de Content ID con bibliotecas (IF):** las bibliotecas registran sus temas en Content ID y liberan el reclamo cuando el canal está vinculado a la suscripción. El riesgo real es publicar **después** de que la suscripción vence, o desde un canal no vinculado. Además, **cualquiera puede usar los mismos temas**: no dan identidad propia.

### 2b. IA musical

| Servicio | Precio | Derechos sobre la salida | Litigios / acuerdos | Riesgo de Content ID | Etiqueta |
|---|---|---|---|---|---|
| **ElevenLabs Music** | 0,15 USD/min por API; en planes ≈ 900 créditos/min | "You retain any and all rights… in Output". Uso comercial online permitido salvo cine, TV, radio y juegos. Prohíbe usar la salida para crear una biblioteca musical y prohíbe nombrar artistas en el prompt. Free exige atribución; la página de precios dice que Free no incluye uso comercial de música (contradicción con el anexo: tratar Free como no comercial) | Entrenado con acuerdos con **Merlin y Kobalt** (lanzado en agosto de 2025) | Los términos no mencionan Content ID | HV ([music-terms](https://elevenlabs.io/music-terms)); acuerdos: IF (prensa) |
| **Stable Audio** (Stability) | Free (no comercial), **Solo 12 USD/mes con licencia comercial**, Session 30, Producer 90, Studio 199. Genera **multipista (stems)** de hasta 6 min | Licencia comercial en los planes pagos | Entrenado con datos licenciados (AudioSparx en versiones anteriores; en 2.5 sin confirmar) | DESC | HV ([pricing](https://stableaudio.com/pricing)); datos: IF |
| **Suno** | Pro 8 USD/mes (20 descargas), Premier 24 USD/mes (60 descargas) | Planes pagos: "Commercial use rights", sujeto a los términos. Tras el acuerdo con Warner se pasa de "propiedad" a "derechos de uso" (IF) | WMG llegó a un acuerdo (nov 2025); v6 está licenciado por WMG, BMG y Believe. **Sony y UMG demandaron de nuevo el 18-09-2026 por v6** ("fruit of the same poisoned tree", 60.202 grabaciones) y el juicio de 2024 sigue | Alto/medio (IF): sin indemnización, y otros usuarios pueden registrar salidas parecidas | HV ([pricing](https://suno.com/pricing), [Variety](https://au.variety.com/2026/music/news/sony-music-universal-music-sue-suno-label-backed-model-40495/)) |
| **Udio** | Standard 10 USD/mes, Pro 30 USD/mes | La página de precios **no menciona descargas ni derechos comerciales**. Según la prensa, las descargas se cortaron tras los acuerdos con UMG (29-10-2025) y WMG (19-11-2025) | Plataforma "licenciada" anunciada para 2026, sin confirmar su lanzamiento | No aplica mientras no se pueda exportar | HV ([pricing](https://www.udio.com/pricing)); el resto IF ([MBW](https://www.musicbusinessworldwide.com/universal-music-settles-udio-lawsuit-strikes-deal-for-licensed-ai-music-platform)) |

**Cuestiones transversales:**

- **HV:** Content ID exige "exclusive rights to a substantial body of original material" y excluye la "music… licensed, but without exclusivity" ([1311402](https://support.google.com/youtube/answer/1311402)). Con música de IA o de biblioteca **no podemos registrar nuestro tema**. Sí podría hacerlo otro usuario que suba una salida casi idéntica (IF), y entonces el reclamo llegaría a nosotros.
- **IF:** en EE. UU. una pieza generada por IA sin autoría humana sustancial puede no tener copyright. Un tema de IA da uso, **no exclusividad**.
- **HV:** divulgación en YouTube: no hace falta divulgar el contenido no realista (animación). La música de IA solo hay que divulgarla si es "the main focus" ([14328491](https://support.google.com/youtube/answer/14328491)).

### 2c. Compositor por encargo: el modelo "tema propio + variaciones"

- **Tarifas (IF, fuentes secundarias de baja calidad):** 100-500 USD por minuto terminado (indie/freelance), 500-1.000 USD (nivel medio) y 1.500-3.500 USD o más (cine/juegos). Para un tema corto lo habitual es precio por paquete. La propiedad exige **obra por encargo / compra total**, que cuesta más que una licencia limitada ([twine](https://twine.net/blog/music-composer-prices-and-commissions), [soundverse](https://www.soundverse.ai/blog/article/ai-music-vs-hiring-a-composer-cost-and-speed-comparison-0134)). No encontré tarifarios latinoamericanos publicados: DESC.
- **Paquete tipo CuriosaMente (IF):** tema principal de 60-90 s + 3 camas (curioso, reflexivo, tenso) en el mismo mundo tonal, con stems, de 60-120 s y loopeables + sting de 1-2 s + cierre de 10-15 s ≈ **6-8 min de música → 600-4.000 USD una vez**. Amortizado en 50 videos son 12-80 USD por video (**1,2-8 USD por minuto de video**).
- **Cláusulas imprescindibles (IF):** cesión o licencia exclusiva perpetua; **prohibición de subir esos temas a bibliotecas, distribuidoras o Content ID** (la fuente principal de reclamos falsos contra el propio canal); entrega de stems; derecho a crear variaciones.
- **Híbrido barato (IF):** generar el tema y las variaciones con IA (ElevenLabs Music o Stable Audio multipista) siguiendo los briefs de la guía §8, y pagar a un compositor solo para **arreglar o regrabar el tema** y así tener autoría humana y exclusividad.

---

## 3. SFX

| Fuente | Condiciones comerciales | Etiqueta |
|---|---|---|
| **Freesound** | CC0 (libre) y CC BY 4.0 (comercial con atribución) sirven. **CC BY-NC y Sampling+ no sirven** para un canal monetizado. Hay que filtrar por licencia y guardar las atribuciones | HV ([FAQ](https://freesound.org/help/faq/)) |
| **Zapsplat** | Gratis: uso comercial, en emisión y perpetuo, **con atribución "ZapSplat"** y solo mp3. Premium: sin atribución, wav, licencia vitalicia para lo descargado mientras dura la suscripción (precio: DESC). Prohíbe usarlos para entrenar IA. Compromete ayuda si llega un reclamo de Content ID (licencia actualizada el 8-5-2026) | HV ([licencia](https://www.zapsplat.com/license-type/standard-license/)) |
| **BBC Sound Effects (RemArc)** | **Solo uso no comercial, personal, de investigación o de educación formal**. Prohíbe subirlos a redes y ganar dinero con ellos. La licencia comercial se compra a **Pro Sound Effects** (precio: DESC) | HV ([licensing](https://sound-effects.bbcrewind.co.uk/licensing)) |
| **Epidemic / Artlist** | Incluidos en la suscripción (Epidemic: 250.000 SFX) | HV |
| **YouTube Audio Library** | SFX "copyright-safe" dentro de YouTube | HV |
| **ElevenLabs SFX** (`eleven_text_to_sound_v2`, el que usa el repo de Hasan) | 0,12 USD/min por API; ≈ 200 créditos por generación. Uso comercial en planes pagos. No es una licencia transferible (la "licencia" del repo de Hasan es la de su cuenta) | HV (precios y términos); IF (transferencia, `hallazgos-clave.md` §11) |

**Costo de SFX (IF):** con 10 eventos/min y una biblioteca interna reutilizable de unos 40 clips (como la de 33 del repo), el costo marginal por video tiende a 0. Generar 40 clips con ElevenLabs cuesta ≈ 8.000 créditos (≈ 1,5 USD dentro del plan Creator).

---

## 4. Mezcla y masterización

| Opción | Costo | Qué cubre | Etiqueta |
|---|---|---|---|
| **ffmpeg** (`loudnorm` en dos pasadas I=−14, TP=−1, más `equalizer`, `acompressor`, `amix`, `ebur128` para verificar) | 0 | Todo el objetivo de la guía §9: cama a nivel fijo, EQ que recorta 800 Hz-3 kHz en la cama, compresión de bus suave, −14 LUFS y −1 dBTP. Ya existe en el repo de Hasan (`loudnorm I=-16`) y en `herramientas/` | HV (repo) / IF (receta) |
| **ffmpeg-normalize** (envoltorio de loudnorm por lotes) | 0 | Normalización en lote; actualizado el 2026-10-11 | HV (GitHub API) |
| **SoX / Audacity** | 0 | Limpieza o inspección manual | IF |
| **Auphonic** (servicio) | **2 h gratis al mes**; planes de 9 a 250 h/mes y créditos de pago único (precio en USD: DESC) | Nivelado y reducción de ruido para voz humana grabada en casa; tiene "loudness specifications" | HV ([pricing](https://auphonic.com/pricing)) |
| LANDR, iZotope y similares | DESC | Masterización musical. No hace falta para voz + cama | IF |

**IF:** con stems propios (voz TTS limpia, cama y SFX) la mezcla es determinista y **no justifica un servicio pago**. Auphonic solo sirve si la voz es humana y viene de un estudio casero. El objetivo de −14 LUFS se debe a que YouTube solo normaliza hacia abajo (ya documentado en `06-sonido/conceptos-underscore-y-mezcla-bajo-voz.md` §2.2). La guía acepta −14 a −16.

---

## 5. Costo por minuto de video (S1-S4: 40 min de video al mes)

| Escenario | Voz | Música | SFX | Mezcla | **Total por min de video** | **Por video de 10 min** |
|---|---|---|---|---|---|---|
| **A. TTS premium + biblioteca** (ElevenLabs Creator 22 USD + Epidemic Pro 9,2 USD) | 0,55 (22 USD / 40 min; caben 60 min con ×1,5) | 0,23 | incluido | 0 | **≈ 0,8 USD** | ≈ 8 USD |
| **B. TTS barato por API + Audio Library** (Azure HD o Gemini Flash) | 0,02-0,03 ×1,5 ≈ 0,04 | 0 | 0 (Freesound CC0 / YouTube) | 0 | **≈ 0,05 USD** | ≈ 0,5 USD |
| **C. TTS + música IA propia** (ElevenLabs Creator; 4 cues + sting + cierre ≈ 7 min × 3 intentos ≈ 19.000 créditos, compartidos con la voz) | 0,55 | dentro del plan (si no alcanza, Pro 99 USD) o 0,15 USD/min por API ≈ 3 USD por video | ElevenLabs SFX | 0 | **≈ 0,6-0,9 USD** | ≈ 6-9 USD |
| **D. TTS + tema de compositor** (paquete de 600-4.000 USD amortizado en 50 videos) | 0,55 | 1,2-8 | biblioteca | 0 | **≈ 2-9 USD** | ≈ 20-90 USD |
| **E. Locutor humano latino + biblioteca** | 30-100 (grabación más uso en YouTube; véase 1a) | 0,23 | incluido | 0 (Auphonic gratis hasta 2 h) | **≈ 30-100 USD** | ≈ 300-1.000 USD |
| **F. TTS local** (Qwen3-TTS, Chatterbox) + Audio Library + Freesound | ≈ 0 marginal (requiere driver GPU y horas de ajuste) | 0 | 0 | 0 | **≈ 0 USD** + tiempo humano | — |

Nota (IF): en A-D el costo de audio es despreciable frente al de imagen (el repo de Hasan estima unos 28-60 USD por 8 min de video con IA, `hallazgos-clave.md` §14). La decisión de audio debe tomarse por **calidad de la voz y riesgo de derechos**, no por precio.

---

## 6. Riesgos principales

| Riesgo | Dónde | Severidad (IF) | Mitigación |
|---|---|---|---|
| Reclamo de Content ID por música de terceros | Biblioteca usada fuera del periodo de suscripción o sin vincular el canal; IA cuyos temas parecidos registró otro usuario; compositor que sube el tema a una distribuidora | Media | Publicar solo con suscripción activa (Epidemic y Artlist cubren lo publicado para siempre); contrato con el compositor que prohíba registrar en Content ID; guardar prueba de cada generación (URL, fecha, prompt) |
| Litigio sobre el modelo musical | Suno (demanda de Sony y UMG, sep 2026); Udio (sin descargas) | Media-alta | Evitarlos en el MVP; preferir ElevenLabs Music (Merlin/Kobalt) o Stable Audio (datos licenciados), sabiendo que eso tampoco da exclusividad |
| Derechos de voz | Clonar a un locutor sin consentimiento escrito; PVC de ElevenLabs solo para la propia voz; XTTS y F5 no comerciales | Alta si se ignora | Usar voces de biblioteca con licencia del plan, o contratar al locutor con cesión expresa para TTS (Gravy For The Brain: 10.000-40.000 USD como compra total); no usar XTTS-v2 ni los pesos oficiales de F5 |
| Monetización: política de "inauthentic content" (desde el 15-07-2025) | Canal "hecho con plantilla" y voz IA genérica | Media | "The final product must still demonstrate your creative vision": voz consistente, guion original y valor educativo; la voz IA en sí no está prohibida (HV, [1311392](https://support.google.com/youtube/answer/1311392)) |
| Divulgación de IA | Voz o música IA en animación | Baja | No es obligatoria para contenido no realista; clonar la propia voz cuenta como uso menor (HV, [14328491](https://support.google.com/youtube/answer/14328491)) |
| Licencias de SFX mezcladas | Clips CC BY-NC o BBC en un video monetizado | Media | Catálogo con un campo `license` por clip (como `catalog.json` del repo) y filtrar solo CC0, CC BY, Zapsplat y bibliotecas pagas |
| Dependencia de un proveedor de voz | Cambian el modelo o la voz de la biblioteca desaparece | Media | Guardar el WAV maestro por línea; tener una voz de respaldo evaluada |

---

## 7. Qué recomendaría probar en el MVP (hipótesis, no decisión)

1. **Voz: comparación a ciegas con un guion de prueba de 90 s** que incluya pregunta, remate, **aparte en voz baja**, cifra, nombre propio y cambio de sección. Candidatos:
   - ElevenLabs: voz latina de la biblioteca, en v3/v4 y en Multilingual v2.
   - Azure es-MX MAI-Voice-2 o DragonHD (estilos *whispering*, WordBoundary, 0,02 USD/min).
   - Gemini 3.8 Flash TTS (0,014 USD/min, estilo por prompt).
   - Opcional, si se instala el driver: un modelo local con licencia comercial (Chatterbox LatAm o Qwen3-TTS).
   - Como referencia, pedir cotización y muestra a 1-2 locutores, sin contratar.

   Se generaría **por oración, con los silencios y el −3,6 dB del aparte puestos por código**, y con timestamps del motor o de WhisperX. Las tomas se medirían con `medir_stems.py` (ppm, pausas, rango de f0 ≥ 12 st, caída del aparte) más una escucha humana a ciegas.
   - Hipótesis: ElevenLabs gana en expresividad y Azure en costo y control.
   - Por verificar: si alguna voz TTS hace bien el aparte.
2. **Música: dos rutas en paralelo con los briefs de la guía §8.**
   - (a) Epidemic Sound Pro (≈ 9 USD/mes; 3 canales para la versión en inglés) o YouTube Audio Library para tener camas seguras ya.
   - (b) 3 cues + sting + cierre generados con ElevenLabs Music y Stable Audio (stems multipista), pasados por el control de calidad §9: 2-5 kHz por debajo del 5 %, croma ≥ 0,93, |r| < 0,15.
   - **No usar Suno ni Udio** mientras sigan los litigios y la falta de descargas.
   - El **tema propio con compositor** se cotiza (2-3 presupuestos con compra total, stems y sin Content ID) pero **se posterga** hasta validar el formato. Hipótesis: el híbrido "IA + arreglo humano" da identidad y exclusividad a un costo bajo.
3. **SFX:** biblioteca interna de unos 40 clips ligados a objetos, con fuentes Epidemic (si se contrata), ElevenLabs SFX y Freesound CC0/CC BY. Cada clip con licencia y uso registrados.
4. **Mezcla:** ffmpeg local con niveles fijos por bloque (cama −18 dB), EQ que recorta 800 Hz-3 kHz en la cama, compresión de bus suave y loudnorm en dos pasadas a −14 LUFS / −1 dBTP, verificado con `ebur128`. Sin servicios pagos. Auphonic solo si se graba voz humana.
5. **Presupuesto del MVP (IF):** unos 30-35 USD/mes (ElevenLabs Creator + Epidemic Pro), más unos centavos de Azure/Gemini para la comparación, que caben en sus capas gratuitas. Esto supone abrir cuentas y gastar créditos, **algo que requiere la aprobación del usuario** y no se hizo en esta etapa.

## Pendientes (DESC)

Precio de Zapsplat Premium, de Musicbed y de la licencia de Pro Sound Effects para BBC; tarifas de Fiverr, Voices.com y GVAA; tarifario de locución en Chile; voces es-CL/latinas exactas en ElevenLabs y Polly; calidad real en español de Chatterbox, Qwen3-TTS y Gemini TTS; si Gemini TTS entrega timestamps; precio mensual sin compromiso anual de Epidemic.
