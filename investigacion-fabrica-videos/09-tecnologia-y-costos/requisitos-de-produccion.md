# Requisitos de producción de un video (Etapa 4, paso A)

Fecha: 2026-10-13. Qué necesita un video de la lista corta para tener una calidad comparable a CuriosaMente, traducido a **cantidades** que permitan comparar tecnologías y costos. Las cifras de los referentes son **referencias, no reglas** (`../04-narrativa/analisis-etapa-2.md`, "Cómo leer").

## 1. Supuesto de trabajo para costear

Video de **8 minutos** (mediana del catálogo de CuriosaMente: 8,1 min; HECHO, catálogo). Se costean también 5 y 12 min. **No es una decisión de duración**: la duración se probará en los pilotos.

## 2. Componentes y cantidades

| Componente | Cantidad por video de 8 min | De dónde sale | Evidencia |
|---|---|---|---|
| **Investigación y fuentes** | 1 tema con lo fascinante, 2-4 errores documentados, 5-15 fuentes; documento público de fuentes | práctica de Kurzgesagt | práctica documentada |
| **Guion** | ≈ 1.100-1.400 palabras (136-178 palabras/min en CuriosaMente) en unas 6-10 secciones | subtítulos reales de la Etapa 1 | MEDICIÓN |
| **Voz** | 8 min de narración de un locutor; acotaciones en voz más baja; voces extra opcionales | prosodia medida (`../05-tecnologia/medicion-audio/`) | MEDICIÓN (2 videos) |
| **Composiciones visuales distintas** | **mínimo 32** (≥ 4 por minuto) y probablemente 50-80 | en 7 canales, entre el 83 % y el 100 % de los intervalos de 15 s muestran una imagen distinta; entre fotogramas no hay observación | MEDICIÓN (cota inferior) + INFERENCIA (rango superior) |
| **Recursos dibujados** (lo que hay que crear) | fondos o lienzos continuos (3-8), personajes (CuriosaMente: mediana 5 por video), objetos de analogías (2-5), íconos | codificación de 25 videos | INFERENCIA DE MODELO + codificación |
| **Rótulos y gráficos** | 6-10 rótulos de sección; mapas, líneas de tiempo, cifras grandes según el tema; texto en pantalla ≈ 40 % del tiempo en CuriosaMente | codificación | INFERENCIA DE MODELO |
| **Material real** | 2-10 fotos o clips con crédito (CuriosaMente lo usa en 14 de 15 videos) | fotogramas + codificación | HECHO en muestra |
| **Movimiento** | familia "escenario continuo": cámara que recorre o transforma, 0-4 cortes duros/min (CuriosaMente, Kurzgesagt, Academia Play, QuantumFracture) | MEDICIÓN de cortes | MEDICIÓN |
| **Música** | cama continua bajo la voz (80-100 % del tiempo), grave, 14-22 dB bajo la voz; un tema propio reconocible; cierre | `../06-sonido/comparacion-sonora-entre-canales.md` | medición aproximada |
| **SFX** | pocos, ligados a objetos animados (en Planetas, unos pocos transitorios en 2:36) | `../05-tecnologia/medicion-audio/` | MEDICIÓN (1 video) |
| **Mezcla** | −14 LUFS integrado, LRA 3-5 LU, voz siempre inteligible | guía musical | referencia |
| **Subtítulos** | español (y quizá inglés) sincronizados | — | requisito de accesibilidad |
| **Empaque** | título, miniatura, descripción con fuentes, capítulos | — | se investiga aparte |
| **Control de calidad** | rigor (fuentes verificadas), audio medido (`medir_archivo_local`), revisión visual | herramientas ya probadas | — |

## 3. Requisitos del primer piloto: "Los arqueólogos del año 5000" (LE07 OA 06)

| Necesidad | Detalle | Riesgo o decisión |
|---|---|---|
| Superhéroes del siglo XXI vistos como "dioses" | deben ser **inventados**: personajes de Marvel o DC están protegidos por derechos y marca | crear 3-4 superhéroes genéricos propios |
| Exposición del museo del futuro | escenario continuo ideal: la cámara recorre la exposición | se presta al "escenario continuo" |
| Un mito real en su contexto | p. ej. los hombres de maíz del *Popol Vuh* (texto antiguo de dominio público) o un mito griego | imágenes de arte antiguo de dominio público (museos con acceso abierto) |
| Rasgos del mito (origen, seres sobrehumanos, tiempo primordial, versiones) | rótulos y comparación lado a lado | gráficos programáticos |
| Fuentes de rigor | Eliade (1963); Miner (1956), "Body Ritual among the Nacirema" | verificar antes del guion |

## 4. Qué parte puede automatizarse (hipótesis para comparar en B y C)

| Tarea | Humano | Asistida (Claude + herramientas) | Notas |
|---|---|---|---|
| Elegir lo fascinante y aprobar el tema | **sí** (decisión editorial) | propuesta de opciones con fuentes | la curiosidad la decide una persona |
| Investigación y documento de fuentes | revisión | sí | evaluador LLM como filtro de errores, no de atractivo |
| Guion | revisión y voz propia | primer borrador | |
| Voz | locutor o aprobación de TTS | TTS con timestamps por palabra | ver `alternativas-audio.md` |
| Diseño de personajes y estilo | **sí** (o artista contratado) | variaciones | consistencia es el punto débil de la IA |
| Composición y animación | dirección | sí (código tipo Remotion) | ver `alternativas-imagen-y-animacion.md` |
| Música propia | composición o selección | variaciones | ver `alternativas-audio.md` |
| Mezcla y QA de audio | escucha final | sí (medición local ya probada) | |
| Empaque | decisión | propuestas | se mide con clics reales |
