# Tensión en los cortos: por qué explicar no basta (06-11-2026)

**Origen:** Felipe, al ver C1-C3 del ep. 004: «estamos explicando algo y eso es todo… no me llaman la atención en el sentido de quedarte con la duda». La edición mejoraba con cada video; el guion se quedaba atrás.

## Lo que dicen los datos propios (Sombra, 06-11-2026)

Informe en `~/.codex/visualizations/2026/10/27/01a17c0f-…/sombra-06nov-para-claude.md` (Codex, fuera del repo; resumen aquí):

| Corto | Shorts | Instagram (vistas / media) | Facebook (vistas / media) | Apertura |
|---|---:|---:|---:|---|
| 002-V2 Metal y madera | 1.423 (50,7 % eligió mirar, +5 suscriptores) | 1.409 / 12 s | 269 / 7 s | **Contradicción que se siente:** «están a la misma temperatura» mientras la mano siente frío el metal; cierre «la mano miente» |
| 001-V4 Patito | 1.213 | 136 / 8 s | 346 / 4 s | Rareza visual (el dios de nuestra época) |
| 002-V4 Ampolleta | 531 | 141 / 5 s | 287 / 4 s | Equivalencia, misma composición 3-5 s |
| 001-V3 Inodoro | 308 | 564 / 16 s | 280 / 7 s | Rareza legible desde el cuadro 0 |
| 002-V3 Gorros | 4 | 459 / 10 s | 265 / 10 s | Contexto (fecha y lugar) a los 6-8 s: la curva cae de 76 % a 42 % |
| 002-V1 Latas | 8 | 218 / 13 s | 316 / 17 s | Planteo largo sobre el mismo plano |

- 0 comentarios en 18 publicaciones: nadie quedó con una pregunta.
- Muestra chica, edades distintas, sin asignación aleatoria: pistas, no pruebas.

## Lo que dice la investigación

| Hallazgo | Fuente | Tipo |
|---|---|---|
| La curiosidad aparece al **notar** un hueco en lo que uno sabe; es mayor cuando la respuesta llega de golpe y se espera pronto | Loewenstein (1994), *The Psychology of Curiosity* | evidencia |
| Una explicación clara y directa puede ser peor que nada: el espectador no cambia su idea errónea y queda más seguro. Presentar la idea errónea y desarmarla enseña más | Muller (2008), tesis doctoral, Universidad de Sydney (Veritasium) | evidencia |
| Nombrar la idea errónea y refutarla: efecto moderado y estable (g = 0,41) | Schroeder y Kucera (2022), metaanálisis de 44 comparaciones | evidencia |
| Predecir antes de saber → sorpresa → más atención y memoria | Brod, Hasselhorn y Bunge (2018) | evidencia |
| Los «open loops» no se apoyan en Zeigarnik (no replica), sí en Ovsiankina: tendencia a volver a terminar lo interrumpido | Ghibellini y Meier (2025), metaanálisis | evidencia |
| Saber *qué* pasó no mata el interés si sigue abierto *por qué* o *cómo* | Leavitt y Christenfeld (2011) | evidencia (mixta) |
| Entre dos momentos cabe «pero» o «por lo tanto», nunca «y entonces» | Parker y Stone (NYU) | oficio |
| Gancho: tema → «pero» → giro que contradice lo esperado; volver a enganchar | Kallaway | oficio |
| Cumplir lo que prometen título y miniatura; no anunciar el final antes | Documento de producción de MrBeast (2024) | oficio |

Las fuentes miden aprendizaje, no retención en una plataforma: que también retengan es una extrapolación, coherente con el corto del metal.

## Lo que cambió en el motor

- **`guionista cortos "$EP"`** escribe los tres cortos de una idea en `historia/vN/cortos.md` y `cortos.json` (prompt `prompts/cortos.md`).
- **Cada corto sigue esta estructura:**
  1. choque contra lo que el espectador cree o siente;
  2. escalera de una a tres explicaciones que el espectador daría, cada una tumbada por un hecho con ID; la primera cae antes del 40 %;
  3. (el giro está en el hecho, no en la palabra «pero»);
  4. la pieza que falta;
  5. una respuesta corta en el último tercio;
  6. remate que retoma la primera frase (bucle).
- **Chequeos puros (`chequeos/cortos.py`), sin LLM:**

  | Código | Gravedad | Qué revisa |
  |---|---|---|
  | C21 | error | El banner dice la respuesta |
  | C22 | aviso | Abre con contexto (fecha o lugar) |
  | C23 | error | La primera explicación fallida no cae antes del 40 %, o cae por un hecho que no existe (estructural: no busca la palabra «pero») |
  | C24 | error | La respuesta llega antes del 60 %, o nunca |
  | C25 | aviso | La respuesta no cabe en una frase corta |
  | C26 | aviso | La última frase no retoma la primera |
  | C27 | error | Dos cortos comparten respuesta |
  | C28 | error | Más de 110 palabras |
  | C29 | aviso | El bloque que tumba una explicación no cita el hecho que la tumba |

- **Hechos:** además, el juez de hechos y las citas (C01) y dígitos (C07) de siempre.
- **Ningún chequeo predice la curiosidad** (regla 10 del repo): solo impiden los errores que se sabe que la matan. La lectura de Felipe y lo publicado deciden.

## Revisión de un dato que salió de esto

C2 dice «billones de veces menos de lo que necesitarías para un anillo». El CERN dice «billones» (en inglés, *trillions*) para «una joya» en general; frente a un anillo de unos 3 gramos, 29 picogramos son unas cien mil millones de veces. Además, el oro no se «juntó»: se deshace al chocar con la máquina, y la cifra suma los cuatro experimentos. A10 de `fabrica/episodios/004-plomo-en-oro/fuentes.md` quedó corregida; C2 está cerrado y se publica con esa frase solo si Felipe lo decide.

## Lo que aportó GitHub (28 repos leídos por dentro, no solo el README)

Los repos con muchas estrellas sirven poco: casi todos son de marketing, de producción o de microdramas. Lo adoptado viene de repos chicos y de un artículo:

| Fuente | Qué se adoptó |
|---|---|
| Xie y Riedl, *Creating Suspenseful Stories* (EACL 2024), §3.2 | La **escalera de explicaciones fallidas**: de la más a la menos probable, cada una sabiendo que la anterior falló, cada una tumbada por un hecho. Campo `fallidas` del corto |
| [newcarrotgames/fable-teller](https://github.com/newcarrotgames/fable-teller) (0★, MIT) | El enlace entre momentos como **dato**, no como palabra: C23 revisa el hecho que tumba la explicación, no busca «pero» |
| [eternityspring/shuohao-skills](https://github.com/eternityspring/shuohao-skills) (6.143★) y [kaomei/stickman-video-director](https://github.com/kaomei/stickman-video-director) (4.535★) | **Gancho en movimiento** (el sujeto hace algo, no posa) y «la voz no repite lo que la imagen muestra» |
| [lixiaoxiao9888-create/short-drama-factory](https://github.com/lixiaoxiao9888-create/short-drama-factory) (554★) | Avisos para la **regla cumplida con trampa**: C29 (un giro sin el hecho que lo sostiene) |
| [Anil-matcha/zack-d-films-ai-video-generator](https://github.com/Anil-matcha/zack-d-films-ai-video-generator) (45★) | Ejemplo de la escalera aplicada a un corto explicativo («Myth-Buster Loop») |

**Queda por probar:** el chequeo del *Spoiler Alert* (arXiv 2604.09854). Consiste en cortar el guion bloque a bloque y pedirle a un modelo que adivine la respuesta. Si la adivina antes de tiempo, el hueco se cerró temprano. Solo serviría como aviso, nunca para aprobar.

Los repos públicos de Felipe (Spectre-x46) no tratan de guiones ni de video. Los números de retención que citan los repos («65 % a los 3 s») no tienen fuente.
