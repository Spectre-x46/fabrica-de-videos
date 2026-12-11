# Diagnóstico: CuriosaMente frente a nuestro primer minuto

Fecha: 2026-10-14. Objetivo: entender por qué los videos de CuriosaMente tienen tanto dinamismo con pocos recursos, compararlo con el minuto 1 (`fabrica/prueba-motores`, render v1 de HyperFrames) y decidir qué mejoras aportan de verdad.

Evidencia:
- Fichas de la Etapa 1 (`03-fichas-audiovisuales/fichas-curiosamente.md`).
- Análisis de la Etapa 2 (`04-narrativa/analisis-etapa-2.md`).
- Sonido (`06-sonido/identidad-sonora-curiosamente.md`).
- Anatomía de capas (`11-etapa-5/anatomia-de-capas.md`).
- **Una medición nueva:** `herramientas/dinamismo.py`, aplicada a tramos de 2 min de 5 videos de CuriosaMente y a nuestro minuto (`datos/*.json`).

Etiquetas: MEDICIÓN · HECHO (fotograma) · INFERENCIA.

## 1. La medición que faltaba: qué se mueve y cada cuánto pasa algo

`dinamismo.py` compara fotogramas consecutivos (10 por segundo, a 320×180) y clasifica cada instante:
- **quieto:** nada cambia;
- **local:** cambia una zona, como un objeto, un personaje o un texto;
- **global:** cambia casi toda la imagen, como un paneo, un zoom o un fundido;
- **corte:** cambio de plano.

Un **evento** es un cambio que llega después de al menos 0,3 s de calma: "pasa algo nuevo".

| Video (tramo de 2 min) | Quieto | Local | Global | Eventos/min | Área de cada cambio | Quietud más larga |
|---|---|---|---|---|---|---|
| Aztecas vs Mayas (0:40) | 73 % | 26 % | 1 % | 18 | 11 % del cuadro | 9,6 s |
| Apellido (1:30) | 68 % | 30 % | 2 % | 24 | 13 % | 5,4 s |
| Planetas (0:03) | 49 % | 48 % | 2 % | 7 | 5 % | 18 s |
| Cristiada (2:00) | 48 % | 47 % | 2 % | 36 | 19 % | 15 s |
| Ep1 (1:00) | 54 % | 45 % | 1 % | 25 | 12 % | 5,4 s |
| **Nuestro minuto 1** | **11 %** | **82 %** | 7 % | **2,1** | **1,5 %** | 2,9 s |

**Lectura (MEDICIÓN + INFERENCIA):**
- **El dinamismo de CuriosaMente no es movimiento continuo; es cambio frecuente con sentido.** La imagen está quieta la mitad o más del tiempo. Cada 2-3 s, en sus videos expositivos, ocurre un cambio grande (10-20 % del cuadro): entra un objeto, aparece un rótulo, se suma una foto.
- **Nuestro minuto hace lo contrario.** Casi siempre se mueve un poco (polvo, niebla, deriva de cámara: 1,5 % del cuadro), pero casi nunca pasa algo nuevo: 2 eventos por minuto contra 18-36. Por eso se siente "bonito pero lento": atmósfera sin acontecimientos.
- Casi no mueven la cámara (global 1-2 %). Planetas, más lento en eventos, compensa con animación continua de objetos (48 % local).

## 2. Cómo construyen la secuencia (HECHO, fotogramas antes y después de cada evento en Aztecas 0:40-1:40)

1. **Base fija + acumulación.** Mapa → las regiones se colorean → aparecen los rótulos "Aztecas" y "Mayas" → una línea marca la frontera → aparece una línea de tiempo al pie → cambio a fondo de papel → entra una pirámide dibujada → una foto real → otra foto que reemplaza a la primera → una tercera → entra un personaje → rótulo "Mexicas" → otra foto encima. El collage **crece por capas y luego se limpia**.
2. **Cada adición coincide con una idea de la voz** (la ficha CM-1 ya notaba que la imagen ilustra literalmente la frase que se oye).
3. **Un elemento persistente** (la línea de tiempo del pie) sobrevive a varios cambios de base y orienta al espectador.
4. **Pocos recursos, muchos usos:** el mismo mapa sirve para 5 eventos, el mismo fondo de papel para 8, y el personaje entra y sale.
5. **Entradas con carácter:** las cosas aparecen, se deslizan o crecen, no solo se funden.
6. **Texto como capa:** rótulos de palabras clave, nombres, cifras y créditos de las fotos.
7. **Material real con crédito** en 14 de 15 videos (Etapa 2): fotos de museo y de lugares, siempre con su fuente.

## 3. Sonido y narración

| Rasgo | CuriosaMente (MEDICIÓN de la Etapa 2) | Nuestro minuto 1 (MEDICIÓN) | Diferencia |
|---|---|---|---|
| Distancia voz-cama | 14 dB (Cristiada) a 27 dB (Planetas) | 14,4 dB | en rango |
| Ducking | ninguno: la cama va a nivel fijo por bloques | nivel fijo | en rango |
| Cama editada por bloques | sube en el título, **desaparece** en ciertos bloques y vuelve | una sola cama continua | **falta** |
| SFX | 7,5/min, **en ráfagas sobre apariciones animadas**, casi ninguno sobre fotos | 7 en 56 s, en las transiciones | cantidad en rango; **mal ubicados**: no acompañan apariciones |
| Velocidad de la voz | 145-175 palabras/min | 132 (voz provisional) | algo lenta; depende de la voz final |
| Pausas | 0,5-0,9 s entre oraciones; **1,2-2 s en cambios de sección** | máximo 0,76 s | **faltan respiros de sección** |
| Aparte cómico | más bajo y cayendo al grave | susurro | parecido |

## 4. Diferencias concretas y decisión

| # | Diferencia | ¿Aporta valor corregirla? | Cómo, sin imágenes nuevas |
|---|---|---|---|
| D1 | 2 eventos/min contra 18-36 | **sí, es la principal** | un cambio visible en cada idea de la voz, anclado a su palabra (más anclas) |
| D2 | Cada escena es una imagen con cámara lenta; nada se acumula | **sí** | acumulación sobre la base: personaje, figuritas, copias pequeñas ("cientos"), etiquetas, signos |
| D3 | Cambios diminutos (1,5 % del cuadro) | **sí** | cambios grandes (entradas de recortes, rótulos, encuadres de cámara que reencuadran) |
| D4 | Cámara siempre a la deriva, sin intención | **sí** | quietud más movimientos de cámara con propósito en los momentos clave (acercar al pozo, bajar a los fieles, subir a las estatuas) |
| D5 | Recursos usados una sola vez | **sí** | reutilizar: recortar a Batman de la imagen de figuritas con `clip-path`, proyectar las figuritas en la pantalla del cine (la analogía literal), usar el cine como recuerdo detrás de la arqueóloga |
| D6 | SFX en transiciones, no en apariciones | **sí** | SFX en cada aparición importante (pop, brillo, whoosh), a bajo volumen |
| D7 | Cama continua | **sí** (barato) | silencio musical en el aparte (remate cómico) y regreso después |
| D8 | Sin respiros de sección | **sí** (barato, automático) | insertar silencios de 0,4-0,8 s en los cambios de sección usando los tiempos por palabra |
| D9 | Sin elemento persistente | sí, moderado | un sello "AÑO 5000" pequeño que acompaña las escenas del futuro y desaparece en el presente |
| D10 | Sin texto de apoyo | sí, moderado | etiquetas de hallazgo hechas por código ("CAPA", "VUELAN", "MURCIÉLAGO") y una ficha de museo en el cierre |
| D11 | Recortes que "flotan" | sí, barato | sombra de contacto bajo los pies |
| D12 | Sin material real con crédito | **valor alto, pero es un recurso nuevo** | no se agrega en esta pasada. Una foto real de arqueólogos (dominio público) en "arqueólogos de verdad" sería lo más CuriosaMente posible; queda propuesta |
| D13 | Voz lenta (132 palabras/min) | depende de la voz final | no se toca: la voz es provisional |

**No se copia de CuriosaMente** su papel de fondo, su tipografía manuscrita ni su paleta: la identidad propia (atmósfera, niebla, luz, grano) se mantiene. Lo que se adopta es la **gramática**: evento por idea, acumulación, quietud con propósito, reutilización y sonido que acompaña las apariciones.

**Meta medible para el minuto 2:** 15-25 eventos/min, 35-60 % del tiempo quieto (sin contar la atmósfera, que sigue viva), cambios de 5-20 % del cuadro y ninguna imagen nueva de Gemini.
