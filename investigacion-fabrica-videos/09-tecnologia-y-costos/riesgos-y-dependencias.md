# Riesgos y dependencias (Etapa 4, paso D)

Fecha: 2026-10-13. Consolidado de `alternativas-imagen-y-animacion.md`, `alternativas-audio.md`, `monetizacion-y-propiedad-intelectual.md`, las auditorías anteriores y lo vivido en esta investigación. Severidad = juicio (INFERENCIA), no medición.

## 1. Riesgos

| Área | Riesgo | Severidad | Mitigación |
|---|---|---|---|
| **Negocio** | Que YouTube clasifique videos como **"creados para niños"**: sin anuncios personalizados, comentarios, notificaciones ni membresías; en el estudio de referencia, -22 % vistas y -29 % suscriptores nuevos | **Alta** | Apuntar a público general y adolescente en guion, diseño y metadatos. CuriosaMente y TED-Ed no están marcados así (comentarios abiertos en 285/286 y 610/612 videos) |
| Negocio | Ingresos por anuncios muy bajos el primer año (RPM 0,5-2 USD en Latinoamérica; 8.000 h para entrar al Programa de Socios desde feb-2027) | Alta | Planificar ingresos por licencias, encargos y fondos; doblaje al inglés para mercados de mayor RPM |
| **Plataforma** | Política de contenido "no auténtico": plantillas repetidas o producción masiva pueden quitar la monetización a todo el canal | Media-alta | Cada video con relato y dirección propios; nada de lotes con plantilla; la IA acelera, la identidad es humana |
| Plataforma | Reclamos de Content ID por música o archivo | Media | Biblioteca con suscripción activa o Audio Library; contrato con compositor sin registro en Content ID; registrar la licencia de cada recurso |
| **Derechos** | Personajes o música hechos **solo** con IA no son protegibles (EE. UU.; en Chile la ley exige autor persona natural) | Media | Aporte humano demostrable en personajes, guion y selección; hoja de personaje humana; guardar registro del proceso |
| Derechos | Usar personajes, marcas o voces ajenas (superhéroes de Marvel o DC en el piloto; parecerse a CuriosaMente en nombre, logo, paleta, música o voz) | Alta si se ignora | Superhéroes inventados; comparación lado a lado con CuriosaMente antes de lanzar |
| Derechos | Voz: clonar a una persona sin cesión escrita; modelos TTS con licencia no comercial (XTTS-v2, F5-TTS oficial) | Alta si se ignora | Voces de biblioteca con licencia del plan, o locutor con contrato de cesión |
| Derechos | Música de IA en litigio (Suno, demandado de nuevo en sep-2026; Udio sin descargas) | Media-alta | No usarlos en el MVP |
| Derechos | Material de archivo con licencia por ítem; ESA no permite uso comercial; NASA prohíbe su logo junto a imágenes IA | Media | Lista de fuentes permitidas (CC0 de Smithsonian, Met, AIC, Rijksmuseum; Natural Earth) y registro por recurso |
| **Tecnología** | Modelos que se retiran (Imagen, Gemini 2.5 Flash Image, API de Sora 2, todos en 2026) | Media | El modelo es un parámetro; guardar modelo, prompt, referencias y fecha de cada recurso |
| Tecnología | Consistencia de personajes 2D con IA **no demostrada** | Media-alta | Prueba barata antes del piloto (experimento E2) |
| Tecnología | Tiempo de render en CPU **desconocido** | Media | Medirlo (E1) |
| Tecnología | Cuotas y bloqueos de servicios (vivido: cuota diaria de Gemini, bloqueo 429 de YouTube por ráfagas) | Media | Vía local primero; pocas peticiones espaciadas; sondear cuotas antes de un lote |
| **Calidad** | Errores de datos en el guion (los evaluadores encontraron varios en la Etapa 3) | Media | Verificación de fuentes por un evaluador distinto + documento público de fuentes |
| Calidad | Que el atractivo no se confirme fuera de una persona (escucha n = 1) | Media | Lectores de edad escolar y de fuera de Chile; métricas reales del piloto |
| **Operación** | El tiempo humano por video es el costo dominante y no está medido | Alta | Medir horas por tarea en el piloto (E5) |

## 2. Dependencias

| Dependencia | Para qué | Alternativa si falla |
|---|---|---|
| YouTube (plataforma y políticas) | publicación y monetización | ninguna equivalente; diversificar ingresos fuera de AdSense |
| Claude Code | investigación, guion asistido, composición por código | otro asistente; trabajo manual |
| Motor de composición (Remotion o Revideo) | animación programática | el otro motor (los dos funcionan en Linux con CPU) |
| Proveedor de imágenes IA (p. ej. Nano Banana 2.1, sin nivel gratuito) | ilustración | otros modelos con referencias de personaje; artista |
| Proveedor de voz (ElevenLabs, Azure o Gemini) | narración | otro proveedor; TTS local con licencia comercial (Chatterbox, Qwen3-TTS) si se instala el driver de GPU; locutor |
| Biblioteca musical o compositor | cama y tema propio | YouTube Audio Library |
| Herramientas locales ya probadas (ffmpeg, Demucs, Whisper) | medición y control de calidad | — (sin costo ni cuota) |
| curriculumnacional.cl | anclaje de cada video a un OA | copia local de los OA usados |
