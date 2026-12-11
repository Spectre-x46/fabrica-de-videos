# Minuto 2: de funcional a dirigido

Fecha: 2026-10-14. Parte del diagnóstico `diagnostico-curiosamente-vs-minuto-1.md`. Se trabajó sobre el mismo minuto, con el mismo motor (HyperFrames), la misma voz provisional y las mismas 5 imágenes de Gemini.

Video: `fabrica/prueba-motores/resultados/v2/minuto-v2.mp4`. Versión liviana para ver: `minuto-v2-liviano.mp4`.

## 1. Qué cambió (y qué no)

| | Minuto 1 | Minuto 2 |
|---|---|---|
| Imágenes de IA | 5 | **5 (las mismas)** |
| Recursos nuevos | — | solo código: etiquetas, signo "?", sello, destello, manual vacío, ficha de museo, sombras de contacto |
| Anclas a la voz | 11 | **25** (una por idea) |
| Respiros de sección | ninguno | **+3,55 s** insertados automáticamente (0,3-0,8 s) en los cambios de sección y antes del remate |
| SFX | 7, en transiciones | 30, sobre las apariciones (los menores a bajo volumen) |
| Cama musical | continua | **se apaga en el aparte** (remate en silencio) y vuelve |
| Duración | 56,0 s | 59,6 s |
| Render (HyperFrames + RTX) | 78,9 s | 83,9 s; **el mismo costo por segundo** (1,41) |

## 2. Técnicas aplicadas (adaptadas de CuriosaMente, con identidad propia)

1. **Un evento por idea:** cada frase trae un cambio visible anclado a su palabra:
   - "AÑO 5000": el título se convierte en sello;
   - "un equipo de arqueólogos": entra la arqueóloga;
   - "excava": la cámara se acerca al pozo;
   - "increíble": destello;
   - "cientos": el grupo de figuritas más 14 copias pequeñas en ráfaga;
   - "capa", "vuelan", "murciélago": una etiqueta de hallazgo por frase;
   - "¿Qué concluirían?": la arqueóloga se inclina y aparece un "?";
   - "dioses": rótulo;
   - "rezábamos": la cámara baja a los fieles;
   - "enormes templos": la cámara se abre;
   - "cine": barrido y proyección;
   - "Batman": revelación en silencio;
   - "objetos sin instrucciones": aparece un manual vacío;
   - "la gente": recuerdo del cine en el cielo;
   - "escrita": el campo "Significado" parpadea vacío.
2. **Acumulación sobre una base fija:** la excavación se queda y se va llenando (arqueóloga → destello → figuritas → copias → etiquetas → duda).
3. **Quietud con propósito:** la cámara ya no deriva todo el tiempo. Se mueve solo cuando la frase lo pide y luego se queda quieta, con un movimiento rápido al inicio que se asienta.
4. **Reutilización de recursos:**
   - Batman es un recorte (`clip-path`) de la misma imagen de figuritas.
   - Las figuritas se proyectan en la pantalla del cine: la analogía de la voz se dibuja literal.
   - El cine reaparece como recuerdo detrás de la arqueóloga.
   - Las copias pequeñas son el mismo recorte.
5. **Transiciones con sentido:** las figuritas crecen hasta fundirse con las estatuas del templo, y el cine entra con un barrido.
6. **Elemento persistente:** el sello "AÑO 5000" acompaña al futuro y desaparece al llegar al presente (el cine).
7. **Texto como capa:** etiquetas de hallazgo, "¿DIOSES?", "(al menos, no la mayoría)" y la ficha de museo, todo hecho por código.
8. **Sonido que acompaña las apariciones** y una cama editada por bloques (silencio en el aparte).
9. **Se mantiene la identidad propia:** niebla en dos capas, polvo, rayos de luz, grano y viñeta. No se usa el papel, la tipografía ni la paleta de CuriosaMente.

## 3. Medición antes y después (`herramientas/dinamismo.py`)

| | Minuto 1 | **Minuto 2** | CuriosaMente (5 tramos de 2 min) |
|---|---|---|---|
| Eventos nuevos por minuto | 2,1 | **33** | 7-36 (18-36 en los expositivos) |
| Tiempo con la imagen quieta | 11 % | **42 %** | 47-73 % |
| Fotogramas con un cambio > 5 % del cuadro | 25 % | 26 % | 17 % (Aztecas) |
| Eventos a ≤ 0,7 s de una idea de la voz | — | **82 %** (al azar: 45 %) | — |
| Loudness / pico | −14,1 LUFS / −1,0 | −14,1 LUFS / −1,0 | −17 a −24 LUFS |

**Lectura:**
- El minuto 2 queda dentro del rango de eventos de CuriosaMente y sus cambios siguen a la voz.
- Está algo menos quieto que ellos (42 % frente a 47-73 %) por la atmósfera continua, que es una decisión de identidad, no un defecto.
- Que la medición se acerque **no prueba** que sea más entretenido: eso lo decide la mirada del usuario y, después, la retención real.

## 4. Pendientes y límites

- **La voz es provisional** (Gemini, 132 palabras/min). Con la voz final (Ignacio u otra) el sistema se recalcula solo: `alinear.py` → `tiempos.py` → `generar.py` → `mezclar.py` → render.
- **Las figuritas siguen siendo personajes con marca registrada** (Superman, Wonder Woman, Batman): no publicables. El recorte de Batman deja ver el puño de la figura de al lado.
- **Material real con crédito** (firma de CuriosaMente en 14 de 15 videos) quedó fuera para no sumar recursos. Una foto real de arqueólogos de dominio público en "arqueólogos de verdad" es la siguiente mejora de más valor.
- Los SFX y la cama son sintéticos y provisionales.
- La cifra de eventos por minuto es una pauta de partida, no una meta fija: un tema más reflexivo puede pedir menos eventos y más quietud.
