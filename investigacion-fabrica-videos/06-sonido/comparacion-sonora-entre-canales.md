# Comparación sonora entre canales: ¿la "cama bajo la voz" es de CuriosaMente o del género?

Fecha: 2026-10-13. Medición aproximada (separación Demucs, con fugas) sobre 14 archivos aportados por el usuario (2 de CuriosaMente ya medidos + 12 de la Etapa 2), separados con Demucs htdemucs en voz / resto, y medidos con `herramientas/comparar_sonido_canales.py` (mismas reglas de detección de voz que `analizar_musica.py`). Datos: `06-sonido/datos/comparacion_sonido_canales.json`.

## Resultado

| Video | Voz (dBFS) | Distancia voz–cama (dB) | Ducking (dB) | r voz–cama 1 s | Cama presente | Energía de la cama < 700 Hz | En 2-5 kHz |
|---|---|---|---|---|---|---|---|
| CuriosaMente planetas (2018) | −26,6 | 27,5 | no (−7,9) | −0,10 | 80 % | 88 % | 0,8 % |
| CuriosaMente Cristiada (2026) | −21,8 | 15,9 | leve (5,0) | −0,01 | 97 % | 94 % | 1,8 % |
| TED-Ed helado (2024) | −20,8 | 13,7 | leve (4,6) | 0,01 | 93 % | 94 % | 0,4 % |
| TED-Ed Antígona (2025) | −21,9 | 13,9 | no (−0,2) | 0,16 | 96 % | 91 % | 1,8 % |
| Kurzgesagt sistema inmune | −18,1 | 14,5 | no (1,9) | −0,13 | 100 % | 93 % | 0,5 % |
| Kurzgesagt colapso | −21,1 | 14,1 | no (2,1) | −0,09 | 99 % | 97 % | 0,2 % |
| OverSimplified WW1 | −33,5 | 10,3 | no (−1,4) | 0,24 | 98 % | 94 % | 0,8 % |
| OverSimplified Mini-Guerras 3 | −21,7 | 19,2 | no (−14,1) | 0,23 | 83 % | 96 % | 0,5 % |
| Academia Play Guerra Fría | −21,0 | 21,8 | leve (3,5) | 0,06 | 91 % | 76 % | 2,7 % |
| Academia Play romanos | −22,6 | 19,6 | leve (3,9) | −0,03 | 94 % | 82 % | 0,2 % |
| QuantumFracture Tierra plana | −22,8 | 20,8 | no (−0,4) | 0,10 | 93 % | 98 % | 0,7 % |
| QuantumFracture nivel del mar | −20,5 | 16,6 | no (1,2) | −0,05 | 90 % | 98 % | 0,5 % |
| Destripando Afrodita | −25,0 | 0,2 | — | −0,04 | 97 % | 96 % | 1,4 % |
| Destripando Ulises | −18,1 | −0,4 | — | 0,41 | 99 % | 91 % | 3,7 % |

Lectura de columnas: "ducking" = nivel de la cama en las pausas internas de la voz (0,3-3 s) menos su nivel bajo la voz; > 3 dB sugiere que la música baja cuando entra la voz; valores negativos se deben a fuga de voz en el stem de cama. "Cama presente" = % del tiempo con cama a menos de 35 dB de la voz media.

## Qué significa

1. **La cama musical continua bajo la voz es una convención del género, no un rasgo de CuriosaMente.** 12 de 12 videos hablados de 6 canales llevan cama el 80-100 % del tiempo. Medición aproximada sobre separación Demucs.
2. **Ningún canal hace ducking marcado.** El mayor efecto es de 3,5-5 dB (CuriosaMente 2026, TED-Ed helado, Academia Play), compatible con compresión del bus o automatización suave; la correlación voz–cama a 1 s está entre −0,13 y +0,24 en todos. Lo normal es **nivel fijo por bloque**. MEDICIÓN.
3. **Todos dejan vacío el rango de la inteligibilidad.** La energía de la cama en 2-5 kHz está entre 0,2 % y 2,7 % en todos los canales, y entre 76 % y 98 % está por debajo de 700 Hz. MEDICIÓN. Es la regla técnica más universal de la muestra.
4. **La distancia voz–cama tiene un rango estándar de 14-22 dB.** TED-Ed y Kurzgesagt van más altos (≈ 14 dB), Academia Play y QuantumFracture más bajos (≈ 20 dB); CuriosaMente pasó de 27,5 dB (2018) a 15,9 dB (2026), es decir, se acercó a la norma de TED-Ed y Kurzgesagt.
5. **Contraejemplo: Destripando la Historia** no tiene cama bajo la voz: es un musical cantado (la voz cantada y la pista están al mismo nivel, 0 dB). Su modelo sonoro es otro formato, no una variante.
6. **Consecuencia para la identidad sonora de CuriosaMente** (`identidad-sonora-curiosamente.md`): lo que la distingue no es el *procedimiento de mezcla* (que es del género), sino el *material musical*: compositores fijos y la misma música de cierre desde 2018. Para nuestra productora: el procedimiento es una convención disponible, no una obligación; si se usa música, la identidad vendría del material musical propio. Ninguna de estas mediciones dice que la cama musical cause que un video funcione mejor.

## Límites

- Separación con fugas (Demucs): la voz se filtra a la cama y viceversa; las cifras de ducking negativas son ese artefacto. La escucha humana sigue siendo la referencia.
- Los niveles absolutos (dBFS) dependen del archivo descargado; las comparaciones válidas son las relativas (distancia, bandas, correlación).
- 2 videos por canal: suficiente para ver la convención compartida, no para afirmar el estilo de cada canal.
