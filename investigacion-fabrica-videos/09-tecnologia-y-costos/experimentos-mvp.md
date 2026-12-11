# Experimentos para validar la oportunidad (Etapa 4, paso F)

Fecha: 2026-10-13. Diseños, **no ejecutados**. Todo gasto, cuenta nueva o instalación requiere autorización del usuario (indicado en la columna "Requiere"). El orden va de lo barato y rápido a lo caro.

| # | Experimento | Pregunta que responde | Cómo | Métrica | Costo estimado | Requiere |
|---|---|---|---|---|---|---|
| E1 | **Prueba técnica de 60 s** del piloto "año 5000" | ¿Podemos hacer escenario continuo con cámara, rótulos y sincronía con voz en esta máquina? | Mismo minuto en Remotion y en Revideo, con recursos provisionales | tiempo de render en CPU, horas humanas, calidad percibida | 0 USD | revisar e instalar Remotion o Revideo (npm) |
| E2 | **Consistencia de personaje** | ¿La IA mantiene un personaje 2D propio en 20 poses? | 1 personaje × 20 poses con 3 modelos; juicio de personas a ciegas | % de poses aceptadas por persona | < 10 USD (+ 100-400 USD si se encarga una hoja de personaje humana) | cuenta y gasto en API de imágenes |
| E3 | **Voz a ciegas** | ¿Qué voz sintética suena natural y hace bien los apartes en voz baja? | Guion de 90 s en ElevenLabs, Azure es-MX y Gemini; medición con `medir_stems.py` + escucha a ciegas | palabras/min, pausas, rango de tono, preferencia humana | centavos (capas gratuitas) | cuentas en esos servicios |
| E4 | **Música** | ¿Las camas generadas pasan el control de calidad de la guía? | Audio Library frente a cues de ElevenLabs Music o Stable Audio | criterios medibles de la guía musical §9 + escucha | 0-12 USD | cuenta si se prueba IA musical |
| E5 | **Piloto completo "Los arqueólogos del año 5000"** | ¿Cuánto cuesta de verdad un video y qué calidad logramos? | Producción completa con el mecanismo v2 y los resultados de E1-E4 | **horas humanas por tarea**, dinero, lista de control de calidad, revisión del usuario | 18-42 USD (S2) + 32-62 h | E1-E4 |
| E6 | **Prueba de premisas con personas** | ¿Lo fascinante interesa más allá del usuario? | Las frases de la lista corta, con las 5 preguntas, a 5-10 lectores (la mitad fuera de Chile, algunos en edad escolar con permiso de sus adultos) | proporción de "sí" por frase | 0 USD | reclutar lectores |
| E7 | **Publicación y lectura de conducta** | ¿La gente hace clic y se queda? | Publicar el piloto (y luego 2-3 más) como "no creado para niños" | CTR, duración media vista, curva de retención, comentarios con preguntas | 0 USD | decisión de publicar, canal y marca |
| E8 | **Aprendizaje** (opcional) | ¿El estilo entretenido enseña el OA? | 3-5 preguntas sobre el OA antes y después de ver el video, con voluntarios | diferencia de aciertos | 0 USD | voluntarios |

**Criterios para continuar, modificar o descartar:** se fijan con el usuario en la Etapa 5, a partir de lo que midan E5-E7. No se proponen umbrales ahora porque no tenemos datos propios con qué compararlos.
