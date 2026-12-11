# Costos por video bajo supuestos explícitos (Etapa 4, paso C)

Fecha: 2026-10-13. Precios públicos consultados ese día (detalle y fuentes en `alternativas-imagen-y-animacion.md` y `alternativas-audio.md`). Tipo de cambio supuesto 1 USD ≈ 950 CLP (no verificado). **Ninguna cifra de tiempo humano está medida**: son hipótesis que el piloto debe medir.

## 1. Supuestos

| Supuesto | Valor | Fuente / estado |
|---|---|---|
| Duración del video | 8 min (se muestran 5 y 12 en §4) | mediana de CuriosaMente; no es decisión |
| Ritmo de producción | 4 videos al mes (32 min) | supuesto para repartir suscripciones |
| Imágenes | 12-25 utilizables por minuto, 2-2,5 intentos cada una (25-60 generaciones/min) | `alternativas-imagen-y-animacion.md` §7; coherente con ≥ 4 composiciones/min medidas (`requisitos-de-produccion.md`) |
| Motor de composición | Remotion o Revideo en la CPU propia; Remotion gratis con ≤ 3 empleados | licencia publicada |
| Claude Code | plan que el usuario ya tiene; costo marginal por video **DESCONOCIDO** (tokens por video sin medir) | medir en el piloto |
| Tiempo humano | rangos por tarea (§3); **HIPÓTESIS** | medir en el piloto |

## 2. Dinero por video de 8 minutos (sin tiempo humano)

| Escenario | Visual | Voz + música + SFX + mezcla | Suscripciones repartidas | **Total en dinero por video** |
|---|---|---|---|---|
| **S1. Austero**: composición programática + imágenes IA en lote + TTS barato (Azure/Gemini) + YouTube Audio Library + ffmpeg | 5-12 USD | ≈ 0,4 USD | 0 | **≈ 6-13 USD** |
| **S2. Calidad MVP**: S1 con TTS premium (ElevenLabs) + biblioteca Epidemic + hasta 25 % de la pantalla en video IA | 5-27 USD | ≈ 5-7 USD | ElevenLabs 22 + Epidemic ≈ 9 USD/mes ÷ 4 ≈ 8 USD | **≈ 18-42 USD** |
| **S3. Mixto con artista**: un artista define estilo y personajes (kit 2.000-6.000 USD amortizado en 20 videos) y retoca; la máquina compone | ≈ 280-960 USD | ≈ 5-7 USD | ≈ 8 USD | **≈ 300-1.000 USD** |
| **S4. S2 o S3 con locutor humano** | — | + 300-1.000 USD | — | **+ 300-1.000 USD** |
| *Referencia: animación externalizada completa* | 4.000-64.000 USD | — | — | *4.000-64.000 USD* |

**Lectura:** con IA, el dinero por video es bajo (decenas de dólares). Lo que cambia el costo en un orden de magnitud son dos decisiones humanas: **¿quién dibuja el estilo y los personajes?** y **¿quién pone la voz?**

## 3. Tiempo humano por video (HIPÓTESIS, a medir)

| Tarea | Horas por video, una vez aprendido | Primer piloto | Base de la estimación |
|---|---|---|---|
| Elegir lo fascinante, investigar y verificar fuentes (con Claude) | 3-6 | 6-10 | experiencia de la Etapa 3 (un concepto con fuentes tomó a un agente 10-20 min; la verificación humana es más lenta) |
| Revisar y ajustar el guion | 2-4 | 4-6 | — |
| Voz: elegir tomas, corregir pronunciación | 1-2 | 2-4 | — |
| Dirección visual: aprobar estilo, personajes y recursos | 3-8 | 8-15 | la consistencia de personajes es el punto débil de la IA |
| Composición y animación con Claude (código), revisión de fotogramas | 3-8 | 8-20 | auditoría de Hasan: varios shorts de 40 s por día, con iteraciones humanas |
| Música, mezcla y control de audio (herramientas locales ya probadas) | 1-2 | 2-4 | medición local existente |
| Empaque: título, miniatura, descripción con fuentes | 1-2 | 2-3 | — |
| **Total** | **≈ 14-32 h** | **≈ 32-62 h** | **todo por medir** |

## 4. Sensibilidad a la duración (escenario S2)

| Duración | Dinero por video | Horas, una vez aprendido |
|---|---|---|
| 5 min | ≈ 13-28 USD | ≈ 10-22 h |
| 8 min | ≈ 18-42 USD | ≈ 14-32 h |
| 12 min | ≈ 25-60 USD | ≈ 19-45 h |

Supone que el dinero y las horas de visual y composición escalan con los minutos, y que la investigación casi no cambia.

## 5. Costos fijos y únicos

| Ítem | Costo | Cuándo |
|---|---|---|
| Registro de marca en INAPI, clase 41 (educación) | 3 UTM por clase, 10 años | antes de publicar, tras buscar anterioridad |
| Kit de estilo y personajes con artista (S3) | 2.000-6.000 USD (estimación) | solo si se elige S3 |
| Hoja de personaje humana como referencia para la IA | 100-400 USD | prueba del MVP |
| Tema musical propio con compositor (compra total, sin Content ID) | 600-4.000 USD | postergado hasta validar el formato |
| Licencia de Remotion si se superan 3 empleados | 25 USD por puesto al mes | improbable en el MVP |
| Driver de GPU (RTX 3060 sin driver) para TTS local o render | 0 USD; es un cambio de sistema que requiere tu autorización | opcional |

## 6. Ingresos frente a costos (orientativo)

- **Anuncios:** RPM orientativo de 0,5-2 USD por mil vistas en Latinoamérica (fuentes de baja calidad; el dato real solo saldrá del propio canal). 10.000 vistas ≈ 5-20 USD. Además, desde el 1-feb-2027 el Programa de Socios exige 1.000 suscriptores y 8.000 horas de visualización en un año. **Los anuncios no financiarán el primer año** (`monetizacion-y-propiedad-intelectual.md`).
- **Fuentes más realistas al inicio:** licencias y encargos (como CuriosaMente), y el Fondo Audiovisual de webseries (hasta CLP 50 M por proyecto, mínimo 3 capítulos, máximo 120 min); fechas de la convocatoria 2027 por confirmar.
- **Conclusión de costos:** el MVP en S1-S2 cuesta poco dinero; el recurso escaso es el **tiempo humano**, y la primera métrica del piloto debe ser medirlo.
