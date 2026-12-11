# Investigación: qué hace efectivo a un video de divulgación

Carpeta de investigación, no de código de producción. Principio: primero evidencia, después conclusiones, al final decisiones de ingeniería. Esto es un subconjunto del cuaderno de investigación original: se excluyó todo lo que dependía de un método propio de selección de temas, todo contenido de otros canales que no nos pertenece redistribuir (videos, fotogramas, transcripciones completas) y cualquier curso o material pagado de terceros.

## Índice

- `01-auditoria-repo-hasan/` — auditoría de ingeniería de un repositorio open source de generación de shorts con IA (`claude-faceless-shorts-creator`) y evaluación crítica para videos largos.
- `02-canales/` — inventarios de catálogo (CSV) de canales de referencia como CuriosaMente y TED-Ed: qué publican, cuándo, con qué duración.
- `03-fichas-audiovisuales/` — fichas por video de referencia (estructura, lenguaje visual, audio, ingeniería estimada, aprendizajes). No incluye los fotogramas ni las transcripciones completas de esos videos: son de sus autores.
- `04-narrativa/` — hipótesis y análisis sobre qué estructura narrativa sostiene la tensión en videos cortos y largos.
- `05-tecnologia/` — pruebas con la API de Gemini y mediciones de audio sobre archivos locales.
- `06-sonido/` — identidad sonora de un canal de referencia (cama musical, relación con la voz), conceptos de underscore/mezcla con fuentes, y guía de dirección musical.
- `08-infraestructura-externa/` — revisión de código de varios repositorios de "análisis de YouTube": qué miden comportamiento humano de verdad y qué son solo puntajes de LLM.
- `09-tecnologia-y-costos/` — requisitos de producción, alternativas de imagen, animación y audio, costos por minuto de varios servicios de IA, riesgos, monetización y propiedad intelectual (con fuentes y fecha de consulta).
- `12-direccion-audiovisual/` — por qué un canal de referencia logra dinamismo visual con pocos recursos (medición propia de dinamismo por fotograma) y análisis de dirección por eventos.
- `herramientas/` — scripts propios usados para las mediciones anteriores (sonoridad, dinamismo, transcripción local).
- `00-fuentes/` — registro de fuentes con fechas y metodología/límites de la investigación.

## Qué falta a propósito

- **Cómo elegimos de qué hablar.** Ese método es propio y no está documentado aquí; el motor (`fabrica/guionista/`) es agnóstico al tema y acepta cualquier fuente de ideas.
- **Videos, fotogramas y transcripciones completas de otros canales.** Se analizaron para entender patrones, no se redistribuyen.
- **Un curso pagado de terceros** que se auditó como referencia de mercado: tampoco se redistribuye.
- **Cifras reales de audiencia o monetización propias.**
