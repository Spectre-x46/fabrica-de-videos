*[English version](README.en.md)*

# Fábrica de videos — motor abierto

Un motor que convierte una pregunta en un video de divulgación terminado: guion, voz y producción audiovisual por código, dirigido por agentes de IA con una persona aprobando cada paso que importa.

**La idea de uso es literal: le das el tema a tu agente de IA y empieza a trabajar.** Él encadena investigación, guion, voz y producción solo; te pregunta cuando hay que elegir (qué premisa, qué toma de voz, si publicar) y se detiene ahí a esperarte.

No es un generador de un clic. Es la tubería completa, con chequeos automáticos en cada etapa y un humano en los puntos donde se decide qué contar y qué publicar.

## Requisitos antes de empezar

1. **Un agente de IA con acceso a herramientas** (coding agent) en el PATH, con tu sesión iniciada — es quien dirige todo el proceso. Se construyó y se probó con Claude Code; el diseño (skills en `.claude/skills/`, instrucciones en `CLAUDE.md`) sigue su convención, pero cualquier agente compatible funciona. No hace falta ninguna clave de IA para las etapas de texto.
2. **Un Chromium abierto con depuración remota, con tu cuenta de Google y de OpenAI ya iniciadas sesión**, para dos cosas que se hacen por navegador, no por API:
   - **Las imágenes**: `fabrica/herramientas/gemini_imagenes.cjs` genera los fondos y personajes pidiéndoselos a Gemini por la web, con tu cuenta (gratis o Pro, lo que tengas).
   - **La lectura en frío del guion**: `fabrica/herramientas/chatgpt_consultar.cjs` le muestra el guion a ChatGPT por la web para que señale defectos, como una segunda opinión de otro modelo.

   Para abrir ese Chromium: `chromium --remote-debugging-port=9222 --user-data-dir=<tu-perfil>` (o el navegador que ya uses con Playwright), entra una vez a Gemini y a ChatGPT con tu cuenta, y déjalo abierto. Los scripts se conectan a ese puerto (`9222` en el ejemplo) por `playwright.chromium.connectOverCDP`; nunca guardan ni piden tu contraseña.
3. **La voz, opcional y es tuya.** Para que el narrador suene a una persona real (no obligatorio, pero es lo que mejor funcionó en la práctica):
   - Crea una cuenta en [elevenlabs.io](https://elevenlabs.io) y clona tu propia voz en **Voice Lab** (2-3 minutos leyendo o, mejor, contando algo — leído de corrido suena "a lectura"). Clona solo tu propia voz, o la de alguien que te dio permiso explícito por escrito: clonar la voz de otra persona sin su consentimiento tiene problemas legales y éticos reales (detalle en `investigacion-fabrica-videos/09-tecnologia-y-costos/monetizacion-y-propiedad-intelectual.md`).
   - Copia el **voice_id** que te da ElevenLabs y pásalo con `--voz <tu-voice-id>` donde las skills usan `VOICE_ID_EJEMPLO_*` (son solo marcadores de ejemplo, reemplázalos por el tuyo).
   - Pon tu clave en `fabrica/guionista/.env` (copia `fabrica/guionista/.env.example`).
   - Si no quieres clonar nada: usa una voz de la biblioteca de ElevenLabs (gratis, de stock), o Gemini TTS, o tu propio backend de voz. El motor funciona igual, solo cambia el generador.

Con (1) y (2) ya puedes pedirle a tu agente que te haga un video de punta a punta.

## Qué hace de verdad

A partir de un tema, el motor:

1. Investiga y propone 2-3 premisas (pregunta, revelación, escena decisiva) para que elijas una viendo solo título y miniatura, sin la explicación completa.
2. Escribe el expediente (hechos con fuente, nunca inventados) y el guion, con un juez automático que revisa hechos y narrativa antes de mostrártelo.
3. Pasa el guion por la lectura en frío con ChatGPT (por navegador) para encontrar dónde alguien se perdería.
4. Dirige la locución por intención de párrafo (no por SSML plano) sobre un clon de voz o una voz de stock.
5. Construye las escenas por código — capas, imágenes de Gemini, animación con GSAP, sincronía con el tiempo exacto de cada palabra — y las renderiza.
6. Revisa el resultado contra criterios medibles (continuidad visual, huecos, sonoridad) antes de proponerlo para publicar.

Nada paga ni se publica solo: cada etapa cara (voz, imágenes) es una llamada explícita que tú o tu agente disparan, nunca un bucle automático, y publicar siempre lo decide una persona.

## Qué NO incluye este repositorio

Este motor es agnóstico al tema. **Cómo decides qué tema contar —tu método de selección de ideas— no viene aquí.** Tú conectas tu propia fuente de temas (un currículo, una lista de la competencia, tendencias, lo que sea) en el paso de "premisas"; el motor no lo impone ni lo asume.

Tampoco incluye: episodios ya producidos, cifras de audiencia o monetización reales, ni material de otros creadores (se auditaron videos de referencia para entender qué funciona, pero esas transcripciones y fotogramas no se redistribuyen — son de sus autores).

## Estructura

| Carpeta | Qué es |
|---|---|
| `fabrica/guionista/` | Motor de guion: investigación → premisas → escaleta → guion → chequeos → locución. CLI en Python. |
| `fabrica/productor/` | Coordinador de la producción audiovisual: escenas, caché, QA, empaque. |
| `fabrica/herramientas/` | Los scripts que de verdad conectan todo: Gemini e imágenes por navegador, lectura en frío con ChatGPT, anclas de voz, cortes, mezcla de audio. |
| `blueprints/` | Arquitectura y plan de construcción de ambos motores (para quien quiera entender o extender el diseño). |
| `.claude/skills/` | Las skills que tu agente usa en cada etapa (episodio, dirección de locución, producción audiovisual, revisión, empaque para YouTube). |
| `docs/auditoria-audiovisual/` | Auditoría técnica del sistema completo, de la idea al archivo final. |
| `investigacion-fabrica-videos/` | Estudios generales sobre qué hace efectivo a un video de divulgación. Ver su propio [README](investigacion-fabrica-videos/README.md). |

## Empezar

```bash
bash fabrica/herramientas/entornos/instalar_guionista.sh
cp fabrica/guionista/.env.example fabrica/guionista/.env   # solo si usarás un backend con clave propia
```

### El prompt de arranque

Con tu agente de IA en la raíz del repo, y tu Chromium con Gemini/ChatGPT iniciados sesión en el puerto que elegiste:

```
Tema: "<tu pregunta o tema, en una frase que un adulto repetiría en una sobremesa>"
Puerto de mi navegador para Gemini/ChatGPT: <9222 o el que uses>

1. Corre `fabrica/herramientas/curiosidad_datos.py "<tema>"` para tener contexto.
2. Propón 3 premisas con `guionista premisas` (pregunta, revelación, escena decisiva,
   protagonista con cara). Muéstrame solo título y miniatura de cada una, sin la
   explicación completa, para que elija a ciegas.
3. Con la que eligió, abre el expediente (skill `episodio`): brief y fuentes
   verificadas, nunca inventadas.
4. Escribe el guion con `guionista relato "$EP"`, corrige con las dos reparaciones
   automáticas si hace falta, pásalo por `chatgpt_consultar.cjs` con mi puerto, y
   muéstramelo para aprobar antes de seguir a locución o producción.
```

Desde ahí, tu agente encadena las skills (`direccion-locucion`, `produccion-audiovisual`, `revision-audiovisual`, `empaque-youtube`) según lo que pidas. El detalle completo de comandos está en `CLAUDE.md`.

## Por qué esto es público

Esto lo construyó una sola persona dirigiendo agentes de IA, sin saber programar de forma clásica — el motor completo salió de meses de iteración con Claude Code. Si se vuelve útil para otros, lo mejor que puede pasar es que alguien proponga una mejora real: un chequeo que nos faltó, una forma más barata de hacer una etapa, un bug en el render. Pull requests e issues son bienvenidos.

## Licencia

MIT — ver [LICENSE](LICENSE). Usa, modifica y redistribuye el motor libremente. El material en `investigacion-fabrica-videos/` que analiza contenido de terceros (TED-Ed, CuriosaMente, etc.) se ofrece como comentario y análisis, no como licencia sobre esas obras.
