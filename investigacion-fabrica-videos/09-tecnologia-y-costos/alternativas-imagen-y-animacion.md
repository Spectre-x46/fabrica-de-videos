# Alternativas de imagen y animación (Etapa 4, paso B1)

Fecha de consulta de **todas** las fuentes: **2026-10-13**. Sin cuentas, sin créditos, sin instalar nada y sin llamar a APIs. Los precios se tomaron de páginas públicas y están en USD salvo que se indique otra moneda.

Etiquetas:
- **HV** = HECHO VERIFICADO: se leyó la página hoy.
- **HV-e** = HECHO visto solo en el extracto del buscador, porque la página devolvió 403 o necesitaba JavaScript.
- **IF** = INFERENCIA FUNDAMENTADA.
- **D** = DESCONOCIDO.

Se comprobaron directamente con curl, además de con los subagentes: los precios de Gemini y Veo en `ai.google.dev/gemini-api/docs/pricing`, el cierre de Imagen y el umbral de Remotion en su `LICENSE.md`.

**Qué hay que resolver.** Hay que cubrir la forma descrita en `04-narrativa/analisis-etapa-2.md` §5-7:
- un escenario continuo (0-4 cortes duros/min) con una cámara que recorre un lienzo;
- rótulos de sección, mapas y líneas de tiempo;
- material real con crédito;
- personajes 2D recurrentes y plastilina ocasional.

Todo debe sincronizarse con la voz palabra por palabra, poder generarse desde datos por un agente y renderizarse en CPU local (Linux, sin GPU dedicada).

---

## 1. Motores de composición y animación

| Motor | Licencia / costo | Cámara sobre lienzo | Rótulos | Mapas (GeoJSON/d3-geo) | Líneas de tiempo | Sincronía por palabra | Render CPU en Linux | Generable por agente |
|---|---|---|---|---|---|---|---|---|
| **Remotion** | Gratis para individuos y empresas de **≤3 empleados**; si no, Company License (ver abajo) | ●● (no tiene nodo de cámara: se hace con un `transform` sobre un contenedor grande) | ●●● | ●●● (SVG + d3-geo) | ●●● | ●●● (`@remotion/captions`) | ●●● (Chromium headless) | ●●● (React/JSON; skills y plugin oficiales para Claude Code) |
| **Revideo** | MIT, gratis | ●●● (nodo `Camera` heredado de Motion Canvas, IF) | ●●● | ●● | ●●● | ●● (la conversión de timestamps a `waitFor` hay que programarla) | ●●● (`renderVideo()` headless) | ●●● |
| **Motion Canvas** | MIT, gratis | ●●● (`Camera`: `centerOn`, `zoom`, `followCurve`) | ●●● | ●● | ●●● | ● (eventos que se arrastran a mano en el editor) | ● (el render se lanza desde el editor) | ●● |
| **Manim CE** | MIT, gratis | ●●● (`MovingCameraScene`) | ●● | ●● | ●● | ●● | ●●● (Cairo) | ●●● (Python) |
| **Lottie / Rive** | lottie-web y runtimes de Rive: MIT. Editor de Rive: Free (con *splash*), 9, 32 o 120 por puesto al mes | n/a: sirven como **piezas**, no como motor | ●● | ● | ● | ✗ | vía `@remotion/lottie` y `@remotion/rive` | ● (se hacen a mano en un editor) |
| **Blender Grease Pencil** (5.2 LTS) | GPL, gratis | ●●● | ●● | ● | ●● | ●● (keyframes desde `bpy`) | ● (pide OpenGL 4.3/Vulkan; sin GPU depende de Mesa, que es lento) | ●● |
| **After Effects** | £21,98/mes (Reino Unido, plan anual); Creative Cloud Pro £66,49 | ●●● | ●●● | ●● (plugins) | ●●● | ●● | ✗ **(no hay versión para Linux)** | ●● (ExtendScript; nexrender MIT, *workers* solo Windows/macOS) |
| Cavalry | gratis para individuos | ●●● | ●●● | ● | ●● | ● | ✗ (solo macOS/Windows) | ● |
| Editframe | gratis hasta 3 empleados; Team 49/mes; Cloud 99/mes + 0,02/min | ●● | ●●● | ●● | ●● | ●● | ●● | ●●● |
| Shotstack / Creatomate | API en la nube: Shotstack 0,20 a 0,05 por minuto renderizado | ● | ●● | ✗ | ● | ●● | ✗ (todo en la nube) | ●●● (JSON) |
| Synfig / OpenToonz | GPL-3.0 / BSD (D) | ●● | ●/●● | ✗ | ● | ✗ | ●● | ● |
| FFmpeg / MoviePy | LGPL/GPL / MIT | ● (`zoompan`) | ● | ✗ | ● | ●● | ●●● | ●● |

Escala: ●●● muy bien · ●● aceptable · ● pobre · ✗ no sirve. La escala es **IF** salvo lo que se cita en los hechos.

**Hechos**

1. **Remotion: cuándo es gratis y cuánto cuesta la licencia**
   - HV: el uso es gratuito para individuos, organizaciones sin fines de lucro y "a for-profit organization with up to 3 employees". Cualquier otra entidad necesita la Company License. https://github.com/remotion-dev/remotion/blob/main/LICENSE.md
   - HV: la Company License tiene tres modalidades: **Creators 25 por puesto al mes**, **Automators 0,01 por render con un mínimo de 100 al mes** y **Enterprise desde 500 al mes**. https://www.remotion.pro/license
   - Esto coincide con lo auditado en `01-auditoria-repo-hasan/hallazgos-clave.md` #11.
2. HV: la versión actual de Remotion es la v4.0.535 (2026-10-12). Incluye los paquetes `captions` (tipo `Caption{text,startMs,endMs,timestampMs}`, con conversores desde whisper.cpp, OpenAI Whisper y ElevenLabs), `lottie`, `rive`, `skills` y `claude-code-plugin`. https://api.github.com/repos/remotion-dev/remotion/contents/packages · https://www.remotion.dev/docs/captions/api
3. **Remotion: render sin GPU**
   - HV: las sombras, gradientes, blur y WebGL dependen de la GPU y frenan el render en máquinas sin ella; la documentación recomienda sustituirlos por imágenes precalculadas.
   - HV: la concurrencia por defecto es la mitad de los hilos de la máquina, y `npx remotion benchmark` sirve para medirla. https://www.remotion.dev/docs/performance
   - **D**: cuántos minutos de render en CPU cuesta un video de 8 min a 1080p. No hay cifras públicas fiables y el repo de Hasan tampoco las da.
4. HV: Media Parser "is being phased out" y se sustituye por Mediabunny, así que el repo de Hasan no debería depender de él. https://www.remotion.dev/docs/media-parser/
5. **Revideo**
   - HV: el repositorio se mudó a `midrender/revideo`. Es MIT; la v0.11.0 salió el 2026-07-10 y el proyecto sigue mantenido.
   - HV: su README dice que una escena "is plain TypeScript, so Claude or Codex can produce one".
   - HV: envía telemetría a PostHog, que se desactiva con `DISABLE_TELEMETRY=true`.
   - https://github.com/midrender/revideo
6. **Motion Canvas**
   - HV: el último release es la v3.17.2 (2024-12) y el último cambio de código es de 2025-02. https://api.github.com/repos/motion-canvas/motion-canvas
   - IF: el proyecto está prácticamente detenido; Revideo es su continuación práctica.
7. HV: Manim CE es MIT, la v0.22.0 salió el 2026-10-08 y es muy activo. https://docs.manim.community/en/stable/reference/manim.scene.moving_camera_scene.html
   - IF: es bueno para diagramas y datos, y pobre para ilustración con personajes recortados.
8. HV: la Lottie Simple License permite uso comercial sin atribución, pero las animaciones modificadas deben redistribuirse bajo la misma licencia. https://lottiefiles.com/page/license
9. HV: la página de planes de After Effects para Reino Unido es https://www.adobe.com/products/aftereffects/plans.html.
   - IF: en EE. UU. costaría unos 22,99/mes, según una fuente secundaria (photutorial.com).
   - HV: nexrender es MIT, pero sus *workers* solo corren en Windows y macOS. https://github.com/inlife/nexrender

**Lectura (IF)**
- Para un escenario continuo generado desde un `timeline.json`, los únicos candidatos serios en Linux y CPU son **Remotion** y **Revideo**.
- Remotion es la mejor opción en sincronía por palabra, en el ecosistema para agentes y en la reutilización del ~40 % del repo de Hasan. Revideo trae una cámara nativa y no tiene licencia comercial.
- Lottie, Rive y Manim sirven como piezas dentro del motor principal.
- After Effects y Cavalry quedan fuera porque no hay versión para Linux.

---

## 2. Imágenes con IA para ilustración 2D con estilo y personajes consistentes

| Opción | Precio por imagen (API) | Referencias para consistencia | Transparencia / vector | Propiedad y uso comercial |
|---|---|---|---|---|
| **Nano Banana 2.1** (`gemini-nano-banana-2.1`) | 1K 0,0336 · 2K 0,0504 · 4K 0,113. Por lotes (batch), la mitad | 10 objetos + **4 personajes**; sin referencia de estilo | No | Google "won't claim ownership". SynthID en todas las imágenes. En el nivel **no pagado**, Google usa los datos y hay revisión humana |
| **Gemini 3 Pro Image** (Nano Banana Pro) | 1K/2K 0,134 · 4K 0,24 (batch 0,067 / 0,12) | 6 objetos + **5 personajes + 3 de estilo** | No | igual |
| Gemini 3.1 Flash Image (Nano Banana 2) | 1K 0,067 · 2K 0,101 · 4K 0,151 | 10 objetos + 4 personajes | No | igual |
| **Gemini 3.1 Flash Lite Image** (el modelo barato del repo) | 1K 0,0336 (batch 0,0168) | 14 objetos, **sin personaje ni estilo** | No | igual |
| Imagen 4 | — | — | — | HV: **"Imagen models are shut down"** |
| **OpenAI GPT Image 2** | 1536×1024: baja 0,005 · media 0,041 · alta 0,165 | varias imágenes de entrada; la propia guía admite que "may occasionally struggle to maintain visual consistency for recurring characters" | fondo transparente documentado en los modelos 2.5 | "you own the Output" |
| **Midjourney** V8.x | solo suscripción: 10 / 30 / 60 / 120 al mes | Omni Reference: 1 imagen (V7). Edit Model: hasta 4 (V8) | No | Eres dueño; si la empresa factura más de 1M USD, plan Pro o Mega. **"You may not use automated tools"**, y no hay API |
| **Ideogram** 4.5 / 3.0 | 4.5: 0,03-0,10. Character 3.0: 0,10-0,20 | Character: **1 sola imagen** | **Sí** (endpoint transparente de la 4.0, desde 0,03) | Cede el output; la cláusula 6.2(E) es ambigua para uso comercial |
| **Recraft** V4 / V4.1 | raster 0,035-0,04 · **vector 0,05-0,08** · quitar fondo o vectorizar 0,01 | **estilo propio con 1 a 10 imágenes** (+0,005); no tiene función de personaje | **SVG nativo** | En planes pagos, propiedad y uso comercial. En el **plan gratis, las imágenes son de Recraft** |
| **FLUX.2** (BFL) | klein 4B desde 0,014 · pro 0,03 (edición 0,045) · max 0,07. En fal: pro edit, hasta 9 referencias | edición con varias referencias; **LoRA** en fal: 0,0064 por paso (~6,4 por 1.000 pasos) | No | API: comercial. Pesos [dev]: **no comercial** (el output se puede usar, pero no explotar el modelo para generar ingresos). klein 4B: Apache 2.0 |
| **Abiertos y locales** (Qwen-Image-Edit-2509 Apache 2.0, Z-Image-Turbo Apache 2.0, SDXL/SD3.5 con la Community License, que es gratis por debajo de 1M USD de ingresos) | el costo es la GPU: H100 desde 2,49 por hora en fal; Z-Image en fal: 0,005 por MP | LoRA propia; Qwen-Edit con 1 a 3 referencias | depende | Apache: libre. Stability: hay que registrarse |

Fuentes de la tabla (HV salvo que se indique otra cosa):
- Gemini: https://ai.google.dev/gemini-api/docs/pricing · https://ai.google.dev/gemini-api/docs/image-generation · https://ai.google.dev/gemini-api/docs/imagen · https://ai.google.dev/gemini-api/terms
- OpenAI: https://developers.openai.com/api/docs/guides/image-generation · https://openai.com/policies/row-terms-of-use/
- Midjourney: https://docs.midjourney.com/hc/en-us/articles/27870484040333-Comparing-Midjourney-Plans · https://docs.midjourney.com/hc/en-us/articles/32083055291277-Terms-of-Service
- Ideogram: https://ideogram.ai/pricing/?pricing_tab=api · https://developer.ideogram.ai/api-reference/api-reference/generate-v3 · https://ideogram.ai/legal/tos
- Recraft: https://www.recraft.ai/docs/api-reference/pricing · https://www.recraft.ai/pricing
- FLUX: https://docs.bfl.ai/quick_start/pricing · https://huggingface.co/black-forest-labs/FLUX.2-dev/resolve/main/LICENSE.md · https://huggingface.co/black-forest-labs/FLUX.2-klein-4B · https://fal.ai/models/fal-ai/flux-2-trainer
- Abiertos: https://huggingface.co/Qwen/Qwen-Image-Edit-2509 · https://stability.ai/community-license-agreement · https://fal.ai/pricing

**Hechos e inferencias clave**
- HV: **ninguno de los modelos de imagen de Gemini tiene nivel gratuito** según la página de precios. Cualquier prueba cuesta dinero, y lo que se genere en un nivel no pagado entrena a Google.
- IF: el repo de Hasan tiene `gemini-3.1-flash-lite-image` como opción barata, pero **ese modelo no acepta referencias de personaje**. Para personajes, el mínimo es Nano Banana 2.1.
- **Consistencia real**
  - D: no se encontró ninguna prueba independiente con personajes 2D tipo cartoon.
  - IF: las comparativas que existen son blogs de proveedores. Dzine pone a FLUX.2 por encima de Nano Banana Pro; fal y Picsart prefieren Nano Banana en ediciones de varios turnos.
  - La única evidencia útil será una prueba propia con una hoja de personaje fija.
- IF: **ningún modelo de API de esta lista entrega personajes recortados de forma nativa con calidad garantizada**, salvo Ideogram (transparente) y Recraft (SVG). Con Gemini hace falta un paso de recorte; el `cutout.py` del repo espera alfa real, y 23 de los 29 PNG del repo son en realidad JPEG.
- **Derechos de autor**
  - HV-e: el informe de la US Copyright Office, Part 2 (29-01-2025), concluye que los prompts solos no dan autoría y que lo generado solo por IA no se protege; sí se protege el aporte humano perceptible, la selección y el arreglo. https://www.copyright.gov/ai/ y resúmenes en https://copyrightalliance.org/ai-report-part-2-copyrightability/
  - IF: **un personaje de marca generado solo con prompts no es protegible**, aunque los términos del proveedor digan "eres dueño". Si el diseño lo hace o lo retoca un artista humano, sí lo es.
  - Chile: la Ley 17.336 exige autoría humana y el proyecto de ley de IA (Boletín 16.821-19) está en trámite. Esto se vio solo en extractos y su estado es **D**.
- IF: los modelos locales necesitan GPU de 12-24 GB o más. **En CPU no son viables** para generar 100-300 imágenes por video; si se quiere una vía abierta, alquilar GPU por horas sale más barato.

---

## 3. Video con IA

Referencia auditada (repo de Hasan, julio de 2026): Seedance 1.5 Pro a 1080p sin audio cuesta **0,0583 por segundo** de lista. El **costo efectivo fue de 0,124 por segundo**: 36,4 s costaron 4,51, incluidos el bakeoff y los re-rolls. Eso es un **factor de ×2,1 sobre la lista**, o ×1,5 sin contar el bakeoff (`evaluacion-critica.md` §5).

| Modelo / vía | Precio por segundo a 1080p (720p) | Clip máximo | Primer/último fotograma | Nota |
|---|---|---|---|---|
| **Veo 3.1 Lite**, Vertex, sin audio | **0,05** (0,03) | 8 s | Sí | HV. En la Gemini API el audio es "always on": 0,08 (0,05) |
| **Seedance 1.5 Pro**, fal, sin audio | **0,0583** (~0,026, cálculo propio) | 12 s | Sí | HV en tarifa. Es el modelo del repo |
| Seedance 1.0 Pro Fast, fal | 0,049 | D | No aparece | HV |
| Kling 2.5 Turbo Pro / 2.6 Pro, fal, sin audio | 0,07 | 10 s | Sí | HV |
| Kling 3.0 Pro, fal, sin audio | 0,112 | 15 s | Sí | HV. Es el mejor valorado en texto legible (IF, blogs) |
| Veo 3.1 Fast, Vertex, sin audio | 0,10 (0,08) | 8 s, ampliable a +7 s | Sí | HV |
| Hailuo 02 Pro / Pika 2.2, fal | 0,08 / 0,09 | 6 s / D | Sí / — | HV |
| Runway API gen4_turbo / gen4.5 / aleph2 | 0,05 / 0,12 / 0,28 | — | — | HV. Los términos permiten **entrenar con tus inputs y outputs** |
| Luma Ray3.2 | 0,24 (0,06) | 10 s | 16 fotogramas clave | HV |
| Seedance 2.0, fal (incluye audio) | 0,682 (0,30) | 15 s | Sí | HV. Es **×12 más caro que la 1.5** |
| Veo 3.1 estándar, sin audio | 0,20 | 8 s | Sí | HV |
| Wan 2.2 local | GPU de ≥24 GB | — | — | Apache 2.0. No es viable en CPU |
| **Sora 2 API** | — | — | — | HV: **retirada el 24-09-2026** |

Fuentes:
- Google: https://cloud.google.com/vertex-ai/generative-ai/pricing · https://ai.google.dev/gemini-api/docs/veo
- fal: https://fal.ai/models/fal-ai/bytedance/seedance/v1.5/pro/image-to-video · https://fal.ai/models/bytedance/seedance-2.0/image-to-video · https://fal.ai/models/fal-ai/kling-video/v2.5-turbo/pro/image-to-video
- Otros: https://docs.dev.runwayml.com/guides/pricing/ · https://lumalabs.ai/api/pricing · https://developers.openai.com/api/docs/deprecations · https://github.com/Wan-Video/Wan2.2

**Utilidad para 2D educativo y riesgo de "slop"**
- IF: los problemas reportados se concentran en el 2D plano, siempre según blogs de proveedores:
  - el parpadeo y la deriva hacia el fotorrealismo se notan más en estilo plano, por eso se recomiendan clips de 2-4 s;
  - el texto sale ilegible o se mueve, por eso se recomienda generar la escena sin texto y rotular en el motor.
  - HV: una revisión en arXiv (https://arxiv.org/html/2501.06250v5) da por **abiertos** los problemas de coherencia temporal y de estilo.
- IF: el escenario continuo de CuriosaMente se basa en movimientos de cámara y de capas, y eso **un motor programático lo hace exacto, gratis y sin deriva**. El video IA aporta poco ahí. Solo tiene sentido para planos puntuales: un objeto que se transforma, plastilina simulada o un "momento wow".
- **Políticas de YouTube**
  - HV: desde el 15-07-2025 la política de monetización llama a esto "inauthentic content" y excluye "AI-generated content made with generic or unoriginal templates giving the impression of mass production" y "image slideshows… with minimal or no narrative". https://support.google.com/youtube/answer/1311392
  - HV: la divulgación de contenido sintético es obligatoria **solo para contenido realista**; la animación claramente irreal no la requiere. https://support.google.com/youtube/answer/14328491
  - HV: el 27-05-2026 YouTube anunció que la etiqueta se mostrará bajo el reproductor en contenido fotorrealista, que detectará automáticamente lo no declarado y que, según YouTube, la etiqueta no afecta a la monetización. https://blog.youtube/news-and-events/improving-ai-labels-viewers-creators/
- IF: el riesgo real no está en la etiqueta sino en la **plantilla repetida y la producción masiva**. Hay reportes secundarios de desmonetizaciones que afectan a canales enteros.

---

## 4. Ilustración humana

| Concepto | Rango | Fuente y etiqueta |
|---|---|---|
| Video explicativo 2D, freelancer | 500-3.000 por minuto | HV-e https://vidico.com/explainer-video-production/explainer-video-cost |
| Estudio pequeño (Europa del Este o Asia) | 1.500-8.000 por minuto | HV https://zelios.agency/pricing-guide-cost-of-2d-animation-per-minute-worldwide/ (la página se contradice en el rango de freelancers) |
| Estudio medio (EE. UU. o Europa Occidental) / animación 2D de personajes | 5.000-15.000 / 3.000-12.000 por minuto | HV (misma fuente) |
| **Chile, animación 2D** | **CLP 20.000-50.000 por segundo** (CLP 1,2-3 M por minuto); hora profesional desde CLP 20.000 | HV https://www.cronoshare.cl/cuanto-cuesta/servicio-animacion-2d-3d |
| Chile, personaje vectorial con 5 poses | CLP 82.000 | HV-e https://www.2x3.cl/servicios/articulo/ST3WiBx-ilustracion-personaje-vectorial-poses-2d-lineal-plano |
| Por hora, animadores freelance | 20-40 inicial; 40-75 intermedio | HV-e Upwork (https://www.upwork.com/hire/animators/cost/) y goLance |
| Hoja de personaje con vistas (Fiverr) | 100-200; 240-380 fuera de plataforma | HV-e Fiverr |
| Rig 2D (Moho), cuerpo entero | 400-1.200 | HV-e Fiverr y portafolio de un *rigger* |
| Tarifarios de gremios chilenos (APECH, ANIMA), Workana | — | D (no se encontraron públicos) |
| Equipo y costo de CuriosaMente (Estudio Haini) | — | D. Como contraste, Kurzgesagt declara ~45 personas y más de 1.200 horas por video (HV-e, AMA de Reddit 2021) |

**Modelo mixto** (el artista define, la máquina compone):
- **Kit de estilo.** El artista entrega una sola vez: biblia de estilo, paleta, 2-4 personajes con hoja de vistas y expresiones, y 5-10 fondos o texturas. IF: cuesta entre **2.000 y 6.000** con freelancers de gama media.
- **Generación.** La IA genera las variantes usando el kit como referencia de personaje y de estilo.
- **Composición.** El motor programático compone, mueve la cámara y sincroniza con la voz.
- **Retoque.** El artista retoca o aprueba lo que se va a publicar.

Ventajas (IF):
- da **autoría humana** al diseño de personajes, lo que importa para la protección del personaje;
- mejora la consistencia, porque la referencia es la misma en todos los videos;
- se aleja de la "plantilla genérica" que penaliza YouTube.

---

## 5. Material real y de archivo

| Fuente | Licencia | ¿Uso comercial? | Atribución | Etiqueta |
|---|---|---|---|---|
| **Smithsonian Open Access** | CC0 | Sí | no se exige | HV-e https://www.si.edu/termsofuse |
| **The Met Open Access** | CC0 (solo obras marcadas) | Sí | no se exige | HV-e https://www.metmuseum.org/policies/image-resources |
| **Art Institute of Chicago** | CC0 | Sí | de cortesía | HV https://www.artic.edu/open-access/open-access-images |
| **Rijksmuseum** | PD/CC0; algunas CC BY 4.0 | Sí | obligatoria en las CC BY | HV https://data.rijksmuseum.nl/policy |
| **Natural Earth** (mapas) | Dominio público | Sí | "unnecessary" | HV https://www.naturalearthdata.com/about/terms-of-use/ |
| **NASA** | en general sin copyright en EE. UU. | Sí, sin sugerir respaldo | "NASA should be acknowledged". Logo e insignia restringidos; **el logo no puede ir junto a imágenes IA**; material de terceros marcado aparte | HV https://www.nasa.gov/nasa-brand-center/images-and-media/ |
| **ESO** | CC BY 4.0 | Sí | crédito visible "ESO/Autor"; indicar los cambios **y si se usó IA**. Sin logo ni música | HV https://www.eso.org/public/copyright/ |
| **ESA** | términos propios; solo algunos ítems son CC BY-SA 3.0 IGO | **No sin permiso escrito**, salvo los ítems CC BY-SA | "©ESA" | HV https://www.esa.int/ESA_Multimedia/Terms_and_Conditions_of_Use_of_Images_and_Videos_Available_on_the_esa_Website |
| **USGS** / **NOAA** | PD | Sí. Los **videos** de NOAA suelen incluir material de terceros | "USGS" / "NOAA" + autor | HV https://www.usgs.gov/information-policies-and-instructions/copyrights-and-credits / HV-e NOAA |
| **Biodiversity Heritage Library** | PD si la obra tiene más de 95 años; si no, a menudo CC BY-NC-SA | PD sí; **NC no** | fórmula de crédito propia | HV https://about.biodiversitylibrary.org/help/copyright-and-reuse/ |
| **Wikimedia Commons** | **por archivo** (PD, CC BY, CC BY-SA…) | según el archivo | autor real + licencia + enlace, "razonable al medio" | HV https://commons.wikimedia.org/wiki/Commons:Reusing_content_outside_Wikimedia |
| **Library of Congress** | por ítem; "No known restrictions" **no garantiza** que no haya derechos | evaluación propia | línea de crédito por ítem | HV https://guides.loc.gov/p-and-p-rights-and-restrictions/introduction |
| **OpenStreetMap** | ODbL | Sí | **en video**: crédito en la esquina mientras se lea + créditos o descripción | HV https://osmfoundation.org/wiki/Licence/Attribution_Guidelines |
| **Memoria Chilena / BN Digital** | obras PD utilizables "respetando paternidad e integridad"; textos del sitio CC BY-SA 3.0 | IF: sí, pero el derecho moral de integridad puede limitar recortes o alteraciones | autor y obra | HV https://www.memoriachilena.gob.cl/602/w3-article-123834.html |
| Europeana / Internet Archive | por ítem | según el ítem | — | D (Europeana devolvió 403) |
| Pexels / Pixabay / Unsplash | licencias propias | Sí, salvo revender sin cambios | no se exige | HV https://www.pexels.com/license/ · https://pixabay.com/service/license-summary/ · https://unsplash.com/license |

**Riesgos y contenido protegido**
- HV-e: según YouTube, el material de dominio público no es elegible para Content ID (https://support.google.com/youtube/answer/2605065). Aun así hay reclamos falsos documentados, como el del video de NASA de Curiosity en 2012, según Techdirt.
- IF: conviene guardar en un *sidecar* de cada recurso la URL, la licencia, la fecha y el crédito, para poder disputar reclamos y generar los créditos de forma automática.
- IF, específico del piloto "Los arqueólogos del año 5000": los superhéroes de Marvel y DC tienen copyright y son marcas registradas. Habría que usar héroes genéricos dibujados, cómics de dominio público verificados uno por uno, o cerámica y relieves antiguos CC0 (Met, AIC) como contraste. Chile no tiene el "fair use" de EE. UU., y el alcance de sus excepciones para cita o parodia en video es **D** (no investigado aquí).

---

## 6. Tipografía e íconos

| Recurso | Licencia | ¿Comercial o video? | Atribución |
|---|---|---|---|
| **Google Fonts** | OFL 1.1 la mayoría; algunas Apache 2.0 | Sí. La OFL no restringe su uso en video | no; solo prohíbe vender los archivos de la fuente (HV-e https://developers.google.com/fonts/faq) |
| Adobe Fonts | términos de Adobe | Sí, incluido broadcast y YouTube (HV-e). Qué pasa con videos ya renderizados tras cancelar la suscripción: **D** (solo hay opiniones en foros) | no |
| **Lucide** (ISC) / **Phosphor** / **Tabler** / **Heroicons** (MIT) / **Material Symbols** (Apache 2.0) | permisivas | Sí | IF: el aviso solo aplica a copias del software, no a un video. HV en el LICENSE de cada repo |
| Font Awesome Free | íconos CC BY 4.0 | Sí | **sí** (HV https://raw.githubusercontent.com/FortAwesome/Font-Awesome/6.x/LICENSE.txt) |
| Twemoji / OpenMoji | CC BY 4.0 / **CC BY-SA 4.0** | Sí | sí; en OpenMoji los derivados heredan la licencia |
| Flaticon / Noun Project | gratis con atribución; de pago sin ella | Sí | HV-e. En Flaticon, al vencer el plan Premium vuelven los términos gratuitos, así que hay que **guardar el PDF de la licencia** |
| Iconify | licencia **por set** | según el set | revisar cada set |

IF: un juego de recursos sin fricción para video comercial sería Google Fonts, Lucide, Phosphor, Tabler, Natural Earth y las colecciones CC0 de museos. Todo lo que sea CC BY se resuelve con un bloque de créditos estándar en pantalla y en la descripción.

---

## 7. Costo por minuto de video (solo la parte visual)

**Supuestos (IF, explícitos)**
- **Video tipo:** 8 min, escenario continuo.
- **Imágenes generadas por minuto:** entre **12 y 25 utilizables**, con **2 a 2,5 intentos por cada una**, es decir **25-60 generaciones por minuto**. Esto equivale a las 100-300 imágenes por video de la auditoría.
- **Resolución:** 2K.
- **Re-rolls de video IA:** ×1,5-2,1, tomado del repo.
- **Remotion:** gratis mientras la productora tenga ≤3 empleados. Con 4 o más, Creators cuesta 25 por puesto al mes. Repartido en 4 videos de 8 min al mes (32 min), da ~0,8 por minuto y puesto, o ~3,1 por minuto con el mínimo de Automators (100/mes).
- **Render en CPU propia:** se toma como ≈0 en dinero; el tiempo de render es **D**.
- **Archivo, fuentes e íconos:** 0 en licencias; tienen costo en tiempo de curaduría.
- **Fuera de este cálculo:** voz, música y SFX (paso B2) y el tiempo humano de dirección y revisión.
- **Tipo de cambio:** 1 USD ≈ 950 CLP, **no verificado**.

| Escenario | Componentes | USD por minuto | USD por video de 8 min |
|---|---|---|---|
| **A. Programático + imágenes IA + archivo** | Nano Banana 2.1 en batch (0,0252 por imagen 2K) × 25-60 | **0,6-1,5** | 5-12 |
| A′ (otros modelos de imagen) | Nano Banana 2.1 estándar 1,3-3 · Recraft vector 1,3-4,8 · GPT Image 2 medio 1-2,5 · Gemini 3 Pro 3,4-8 | 1-8 | 8-64 |
| **B. A + 10-25 % de la pantalla con video IA** | Veo 3.1 Lite 0,05/s o Seedance 1.5 Pro 0,0583/s × 60 × proporción × 1,5-2,1 | A + **0,45-1,9** | 9-27 |
| C. 100 % video IA (método del repo de Hasan) | Seedance 1.5 Pro a 0,124/s real = 7,4/min; Veo Lite 4,5-6,3; Kling 3.0 10-14; Seedance 2.0 61-86 | 4,5-86 | 36-690 |
| **D. Modelo mixto con artista** | kit de 2.000-6.000 amortizado en 160 min (20 videos) = 12,5-37,5/min; retoque 1-2 h por minuto × 20-40/h = 20-80/min; IA A/B 1-3/min | **~35-120** | ~280-960 |
| E. Animación 2D externalizada completa | freelancer 500-3.000; estudio pequeño 1.500-8.000; Chile CLP 1,2-3 M (≈1.250-3.150) | 500-8.000 | 4.000-64.000 |

**Lectura (IF)**
- El dinero en IA es marginal en A y B: menos de 30 por video.
- El costo dominante será el **tiempo humano** de dirección, curaduría y retoque, y la **licencia de Remotion** si se pasa de 3 empleados.
- El escenario C solo es razonable con los modelos baratos, y aun así es el que más riesgo de "slop" tiene.
- D cuesta 10-50 veces menos que E, y es la única vía que da personajes protegibles y un estilo propio.

---

## 8. Riesgos principales

1. **Dependencia de proveedor y modelos que se retiran.** Ya se retiraron Imagen (fecha **D**), Gemini 2.5 Flash Image (2-10-2026) y la API de Sora 2 (24-09-2026); los tres retiros son HV. IF: el pipeline debe tratar el modelo como un parámetro y guardar *sidecars* con modelo, prompt, referencias y fecha.
2. **Consistencia de personajes no demostrada en 2D cartoon.** **D**: no hay pruebas independientes. El propio Hasan pospuso el caso de varios personajes (`IDEAS.md:138-140`).
3. **Derechos.**
   - Los personajes generados solo por IA no son protegibles (IF, basado en la USCO).
   - En el plan gratis de Recraft, las imágenes pertenecen a Recraft.
   - Midjourney prohíbe la automatización.
   - Los pesos de FLUX.2 [dev] no son comerciales.
   - Runway entrena con tus outputs.
   - En el nivel gratuito de Gemini hay revisión humana de los datos.
4. **Monetización.** La política de YouTube sobre plantillas repetidas y producción masiva (HV) obliga a que cada video tenga un relato y una dirección propios, no solo un ensamblado automático.
5. **Render en CPU.** Sombras, blur y WebGL ralentizan Remotion sin GPU (HV). El tiempo real es **D**: hay que medirlo.
6. **Material de archivo.** Las licencias son por ítem (Commons, LoC, Europeana). ESA no permite uso comercial por defecto. NASA prohíbe su logo junto a imágenes IA. Existe el riesgo de reclamos falsos de Content ID.

---

## 9. Qué recomendaría probar en el MVP (hipótesis, no decisión)

Ninguna de estas pruebas está autorizada todavía: las que cuestan dinero requieren el visto bueno del usuario.

1. **Prueba técnica de motor, de 60 s, con el piloto "Los arqueólogos del año 5000".**
   - Un lienzo continuo de 3-4 "estaciones" con cámara, un rótulo de sección, una línea de tiempo y un mapa con Natural Earth y d3-geo, sincronizados por palabra con `@remotion/captions`.
   - Hacerlo en **Remotion** (gratis mientras se tengan ≤3 empleados; reutiliza el repo de Hasan) y en paralelo un mínimo en **Revideo** (MIT, cámara nativa).
   - Medir el tiempo de render en CPU por minuto y las líneas de código o datos por escena.
   - Hipótesis: Remotion gana por ecosistema; Revideo es el plan B si la licencia o la cámara molestan.
2. **Consistencia de personaje: 1 personaje × 20 poses × 3 vías.**
   - Las tres vías: Nano Banana 2.1 con referencias de personaje, Recraft con estilo propio en vector, y GPT Image 2 o FLUX.2 pro edit.
   - Costo estimado: **< 10 USD**.
   - Medir la deriva con evaluación humana del usuario, no con puntajes de LLM (lección de la Etapa 3).
3. **Kit de estilo humano mínimo antes de escalar.**
   - Una hoja de personaje y una paleta encargadas a un ilustrador, por unos 100-400.
   - Usarlas como referencia de la prueba 2 y comparar "IA sola" frente a "IA + referencia humana".
   - Hipótesis: la referencia humana mejora la consistencia y además da autoría.
4. **Video IA: 0 % por defecto en el MVP.** Como máximo 1-2 planos "wow" (Veo 3.1 Lite o Seedance 1.5 Pro, menos de 5 USD), y solo si la prueba 1 muestra que el movimiento programático se queda corto.
5. **Lista blanca de archivo y recursos.**
   - Fuentes: Smithsonian, Met, AIC y Rijksmuseum (CC0), Natural Earth, NASA, ESO y Commons con el filtro de licencia.
   - Tipografía e íconos: Google Fonts y Lucide, Phosphor o Tabler.
   - Un *sidecar* de licencia por recurso que genere automáticamente los créditos en pantalla y en la descripción.
6. **Qué no probar en el MVP:**
   - Midjourney, porque prohíbe la automatización.
   - After Effects y Cavalry, porque no tienen versión para Linux.
   - Generación local de imagen o video, porque no hay GPU.
   - Seedance 2.0, porque es 12 veces más caro sin evidencia de que mejore el 2D.
