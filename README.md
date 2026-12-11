# Fábrica de videos — motor abierto

Un motor que convierte una pregunta en un video de divulgación terminado: guion, voz y producción audiovisual por código, dirigido por agentes de IA (Claude Code, y opcionalmente ChatGPT o Gemini por navegador) con una persona aprobando cada paso que importa.

No es un generador de un clic. Es la tubería completa — investigación, guion, chequeos automáticos, locución, escenas animadas por código, render — con un humano en los puntos donde se decide qué contar y qué publicar.

## Qué hace de verdad

A partir de un tema, el motor:

1. Investiga y propone 2-3 premisas (pregunta, revelación, escena decisiva) para que elijas una viendo solo título y miniatura, sin la explicación completa.
2. Escribe el expediente (hechos con fuente, nunca inventados) y el guion, con un juez automático que revisa hechos y narrativa antes de mostrártelo.
3. Pasa el guion por una lectura en frío con otro modelo (ChatGPT o Gemini vía navegador) para encontrar dónde alguien se perdería.
4. Dirige la locución por intención de párrafo (no por SSML plano) sobre un clon de voz o una voz de stock.
5. Construye las escenas por código — capas, animación con GSAP, sincronía con el tiempo exacto de cada palabra — y las renderiza.
6. Revisa el resultado contra criterios medibles (continuidad visual, huecos, sonoridad) antes de proponerlo para publicar.

Todo esto corre con **Claude Code** dirigiendo el proceso; la lectura cruzada usa ChatGPT o Gemini por Playwright cuando quieres una segunda opinión de otro modelo. Nada paga que no autorices: cada etapa cara (voz, imágenes) es una llamada explícita, no un bucle automático.

## Qué NO incluye este repositorio

Este motor es agnóstico al tema. **Cómo decides qué tema contar —tu método de selección de ideas— no viene aquí.** Tú conectas tu propia fuente de temas (un currículo, una lista de la competencia, tendencias, lo que sea) en el paso de "premisas"; el motor no lo impone ni lo asume.

Tampoco incluye: episodios ya producidos, cifras de audiencia o monetización reales, ni material de otros creadores (se auditaron videos de referencia para entender qué funciona, pero esas transcripciones y fotogramas no se redistribuyen — son de sus autores).

## Estructura

| Carpeta | Qué es |
|---|---|
| `fabrica/guionista/` | Motor de guion: investigación → premisas → escaleta → guion → chequeos → locución. CLI en Python. |
| `fabrica/productor/` | Coordinador de la producción audiovisual: escenas, caché, QA, empaque. |
| `blueprints/` | Arquitectura y plan de construcción de ambos motores (para quien quiera entender o extender el diseño). |
| `.claude/skills/` | Las skills que Claude Code usa en cada etapa (episodio, dirección de locución, producción audiovisual, revisión, empaque para YouTube). |
| `docs/auditoria-audiovisual/` | Auditoría técnica del sistema completo, de la idea al archivo final. |
| `investigacion-fabrica-videos/` | Estudios generales sobre qué hace efectivo a un video de divulgación: estructura narrativa, identidad sonora, dirección audiovisual, costos y licencias de herramientas de IA, auditoría de proyectos open source afines. Ver su propio [README](investigacion-fabrica-videos/README.md). |

## Empezar

```bash
bash blueprints/guionista/workspace/fabrica/herramientas/entornos/instalar_guionista.sh
cp fabrica/guionista/.env.example fabrica/guionista/.env   # si vas a usar un backend con clave propia; con Claude Code no hace falta
```

### El prompt de arranque

Con Claude Code en la raíz del repo, el arranque típico es pedirle directamente que recorra la tubería sobre un expediente nuevo:

```
Tema: "<tu pregunta o tema, en una frase que un adulto repetiría en una sobremesa>"

1. Corre `fabrica/herramientas/curiosidad_datos.py "<tema>"` para tener contexto.
2. Propón 3 premisas con `guionista premisas` (pregunta, revelación, escena decisiva,
   protagonista con cara). Muéstrame solo título y miniatura de cada una, sin la
   explicación completa, para que elija a ciegas.
3. Con la que eligió, abre el expediente (skill `episodio`): brief y fuentes
   verificadas, nunca inventadas.
4. Escribe el guion con `guionista relato "$EP"`, corrige con las dos reparaciones
   automáticas si hace falta, y muéstramelo para aprobar antes de seguir a locución
   o producción.
```

Desde ahí, Claude Code encadena las skills (`direccion-locucion`, `produccion-audiovisual`, `revision-audiovisual`, `empaque-youtube`) según lo que pidas. El detalle completo de comandos está en `CLAUDE.md`.

## Por qué esto es público

Esto lo construyó una sola persona dirigiendo agentes de IA, sin saber programar de forma clásica — el motor completo salió de meses de iteración con Claude Code. Si se vuelve útil para otros, lo mejor que puede pasar es que alguien proponga una mejora real: un chequeo que nos faltó, una forma más barata de hacer una etapa, un bug en el render. Pull requests e issues son bienvenidos.

## Licencia

MIT — ver [LICENSE](LICENSE). Usa, modifica y redistribuye el motor libremente. El material en `investigacion-fabrica-videos/` que analiza contenido de terceros (TED-Ed, CuriosaMente, etc.) se ofrece como comentario y análisis, no como licencia sobre esas obras.
