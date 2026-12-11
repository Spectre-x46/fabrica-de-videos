# Síntesis de la Etapa 4 — evaluación técnica y económica

Versión 1.1, 2026-10-13.

> **Corrección del usuario:** el proyecto es una **fábrica audiovisual automatizada con Claude Code al menor costo posible**, que reutiliza código, herramientas y servicios ya conocidos o locales. Ilustradores, locutores y producción tradicional aparecen **solo como comparación**; no son decisiones del MVP ni lo bloquean. Canal de publicación: **@ModoProgreso** (cuenta personal existente).
 Investigación con información pública y herramientas locales; sin cuentas, sin gastos y sin instalaciones. Documentos: `requisitos-de-produccion.md`, `alternativas-imagen-y-animacion.md`, `alternativas-audio.md`, `costos-por-video.md`, `riesgos-y-dependencias.md`, `monetizacion-y-propiedad-intelectual.md`, `experimentos-mvp.md`.

## 1. Lo esencial

1. **Con IA, un video cuesta poco dinero y mucho tiempo humano.** En dinero, un video de 8 min cuesta unos 6-13 USD en el escenario austero y 18-42 USD con voz y música premium. El tiempo humano estimado es de 14-32 h por video, y 32-62 h en el primer piloto. **Esas horas son hipótesis: medirlas es la primera tarea del piloto.**
2. **Dos decisiones humanas cambian el costo en un orden de magnitud:**
   - Quién dibuja el estilo y los personajes: la IA, o un artista con un kit de 2.000-6.000 USD que lleva el video a unos 300-1.000 USD.
   - Quién pone la voz: TTS por menos de 1 USD por minuto, o un locutor por 300-1.000 USD por video.
3. **Tecnología viable en esta máquina**:
   - **Composición:** Remotion o Revideo, que componen por código en Linux con CPU.
   - **Imágenes:** IA con referencias de personaje; la opción más barata cuesta unos 0,025 USD por imagen.
   - **Voz:** ElevenLabs, Azure o Gemini, con tiempos por palabra.
   - **Música:** YouTube Audio Library, Epidemic o música generada con ElevenLabs o Stable Audio (no Suno ni Udio).
   - **Control de calidad:** herramientas locales ya probadas (ffmpeg, Demucs, Whisper).
   - **Video IA:** no hace falta para el escenario continuo y es lo más riesgoso.
4. **El mayor riesgo de negocio es "creado para niños".** Si YouTube lo clasifica así, el video pierde anuncios personalizados, comentarios y notificaciones. La salida es hablarle a un público general y adolescente: el curso escolar no va en títulos ni metadatos, y el vínculo con el currículo vive en un sitio aparte para docentes. CuriosaMente y TED-Ed no están marcados como "para niños".
5. **Los anuncios no financiarán el primer año.** El RPM orientativo es de 0,5-2 USD por mil vistas en Latinoamérica, y desde febrero de 2027 se exigen 8.000 horas para entrar al Programa de Socios. Las fuentes realistas al inicio son licencias, encargos y el Fondo Audiovisual de webseries, con hasta CLP 50 M por proyecto.
6. **La IA no está prohibida en YouTube, pero las plantillas repetidas sí se castigan.** Cada video necesita relato y dirección propios. Esto coincide con nuestra visión editorial.
7. **Para que personajes y música sean nuestros, hace falta autoría humana demostrable.** Lo generado solo con IA no es protegible. Además, la marca se registra en INAPI (clase 41) y hay que tomar distancia de los signos distintivos de CuriosaMente.

## 2. Verificación contra el plan original de la Etapa 4

| Objetivo del encargo | Cumplimiento | Documento |
|---|---|---|
| Contrastar alternativas tecnológicas | Cumplido (imagen, animación, voz, música, SFX, mezcla, archivo, fuentes) | `alternativas-*.md` |
| Estimar costos bajo supuestos transparentes | Cumplido: dinero con precios públicos fechados; tiempo humano como hipótesis explícita | `costos-por-video.md` |
| Identificar riesgos y dependencias | Cumplido | `riesgos-y-dependencias.md` |
| Evaluar monetización, originalidad y propiedad intelectual | Cumplido; RPM con fuentes de baja calidad y ley chilena leída en versión 2010, ambos marcados | `monetizacion-y-propiedad-intelectual.md` |
| Diseñar experimentos para validar la oportunidad | Cumplido (E1-E8, sin ejecutar) | `experimentos-mvp.md` |

## 3. Línea base del MVP (definida por el usuario) y decisiones que quedan

**Línea base:** escenario austero o de calidad con IA (S1/S2): composición por código con Claude Code, imágenes con IA, voz sintética, música con licencia o generada, y control de calidad local. Artista, locutor y animación externalizada quedan solo como referencia de costo.

| # | Decisión pendiente | Opciones | Efecto |
|---|---|---|---|
| D3 | Autorizar los experimentos E1-E4 | cuentas y gastos pequeños (en total menos de 50 USD); instalar el motor de composición después de auditarlo | permite el piloto |
| D4 | Público declarado en YouTube | público general y adolescente (recomendado) · "creado para niños" | monetización y comentarios |
| D5 | Marca | el canal ya existe (@ModoProgreso); registrar el nombre en INAPI es opcional | protección |

## 4. Lo que sigue sin saberse

Tiempo humano real por video; tiempo de render en CPU; consistencia de personajes 2D con IA; calidad de los TTS en los apartes en voz baja; RPM real del canal; fechas del Fondo Audiovisual 2027; texto vigente de la Ley 17.336; tokens de Claude por video.

## 5. Paso a la Etapa 5

La Etapa 5 del encargo pide: conclusiones, identidad y estrategia editorial, arquitectura técnica, un piloto definido y criterios para continuar, modificar o descartar. Con las decisiones D1-D5 y los resultados de E1-E4 se puede definir la arquitectura y el piloto "Los arqueólogos del año 5000".
