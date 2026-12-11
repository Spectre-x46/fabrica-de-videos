# Tablas de la Etapa 2 por canal (generadas; n = videos codificados)

Lectura: valores de la API de Gemini salvo `ppm_subtitulos` (subtítulos reales). INFERENCIA DE MODELO agregada; ver fichas para el detalle.


## Gancho

| Canal | n | Frecuencias |
|---|---|---|
| CuriosaMente | 10 | afirmacion cotidiana 3/10, error ajeno o mito 3/10, escena narrativa 2/10, pregunta personal al espectador 2/10 |
| TED-Ed | 5 | epigrafe o cita 3/5, escena narrativa 2/5 |
| Academia Play | 2 | otro 2/2 |
| Destripando la Historia | 2 | otro 2/2 |
| Kurzgesagt | 2 | escena narrativa 1/2, dato sorprendente 1/2 |
| OverSimplified | 2 | escena narrativa 1/2, otro 1/2 |
| QuantumFracture | 2 | error ajeno o mito 1/2, afirmacion cotidiana 1/2 |

## Esqueleto

| Canal | n | Frecuencias |
|---|---|---|
| CuriosaMente | 10 | lista 2/10, problema con protagonista 2/10, cronologia 2/10, preguntas encadenadas 2/10 |
| TED-Ed | 5 | cronologia 3/5, relato lineal 1/5, mitos vs ciencia 1/5 |
| Academia Play | 2 | cronologia 1/2, taxonomia con rotulos 1/2 |
| Destripando la Historia | 2 | relato lineal 2/2 |
| Kurzgesagt | 2 | preguntas encadenadas 1/2, relato lineal 1/2 |
| OverSimplified | 2 | relato lineal 2/2 |
| QuantumFracture | 2 | juicio o debate 1/2, preguntas encadenadas 1/2 |

## Protagonista

| Canal | n | Frecuencias |
|---|---|---|
| CuriosaMente | 10 | ninguno 5/10, persona real 2/10, personaje inventado 2/10, objeto o concepto 1/10 |
| TED-Ed | 5 | ninguno 2/5, objeto o concepto 1/5, personaje mitico 1/5, personaje inventado 1/5 |
| Academia Play | 2 | ninguno 1/2, objeto o concepto 1/2 |
| Destripando la Historia | 2 | personaje mitico 2/2 |
| Kurzgesagt | 2 | objeto o concepto 2/2 |
| OverSimplified | 2 | persona real 1/2, ninguno 1/2 |
| QuantumFracture | 2 | narrador 2/2 |

## Técnica visual

| Canal | n | Frecuencias |
|---|---|---|
| CuriosaMente | 10 | mixto 6/10, 2D plano 4/10 |
| TED-Ed | 5 | 2D con texturas 3/5, 2D plano 2/5 |
| Academia Play | 2 | pizarra 1/2, mixto 1/2 |
| Destripando la Historia | 2 | 2D plano 2/2 |
| Kurzgesagt | 2 | 2D plano 2/2 |
| OverSimplified | 2 | mixto 2/2 |
| QuantumFracture | 2 | mixto 2/2 |

## Cámara

| Canal | n | Frecuencias |
|---|---|---|
| CuriosaMente | 10 | paneos 4/10, fija 2/10, paneos y zooms dinamicos sobre ilustraciones digitales 1/10, fija con frecuentes zooms y desplazamientos laterales en mapas 1/10 |
| TED-Ed | 5 | no determinable (composiciones centradas sugieren cámara mayormente fija: INFERIDO) 1/5, encuadres variados de plano general a primer plano de rostro (02:45 perfil en primer término, 03:00 y 04:30 primer plano de Creonte); movimiento no determinable 1/5, paneos y zooms dinámicos laterales y verticales 1/5, paneos horizontales y zooms lentos 1/5 |
| Academia Play | 2 | paneos 1/2, fija 1/2 |
| Destripando la Historia | 2 | no determinable 2/2 |
| Kurzgesagt | 2 | paneos 1/2, zooms y paneos (INFERIDO: sin cortes en el cuerpo y encuadres que cambian de escala entre fotogramas) 1/2 |
| OverSimplified | 2 | zooms 2/2 |
| QuantumFracture | 2 | fija 1/2, zooms 1/2 |

## Material real

| Canal | n | Frecuencias |
|---|---|---|
| CuriosaMente | 10 | sí 10/10 |
| TED-Ed | 5 | no 5/5 |
| Academia Play | 2 | no 1/2, sí 1/2 |
| Destripando la Historia | 2 | sí 2/2 |
| Kurzgesagt | 2 | no 1/2, sí 1/2 |
| OverSimplified | 2 | sí 2/2 |
| QuantumFracture | 2 | sí 2/2 |

## Cierre

| Canal | n | Frecuencias |
|---|---|---|
| CuriosaMente | 10 | llamado a la accion|patrocinador|tarjeta de videos 2/10, frase memorable|llamado a la accion|patrocinador|creditos 1/10, pregunta abierta|llamado a la accion|tarjeta de videos 1/10, chiste|patrocinador|creditos|llamado a la accion 1/10 |
| TED-Ed | 5 | chiste|frase memorable|dato extra|tarjeta de videos 1/5, frase memorable|llamado a la accion|tarjeta de videos 1/5, pregunta abierta|llamado a la accion|creditos 1/5, frase memorable|llamado a la accion|creditos 1/5 |
| Academia Play | 2 | dato extra|llamado a la accion 1/2, llamado a la accion 1/2 |
| Destripando la Historia | 2 | frase memorable|llamado a la accion 1/2, chiste|llamado a la accion 1/2 |
| Kurzgesagt | 2 | frase memorable|llamado a la accion 1/2, frase memorable|pregunta abierta|patrocinador|llamado a la accion 1/2 |
| OverSimplified | 2 | chiste|dato extra|patrocinador|llamado a la accion|creditos 1/2, frase memorable|tarjeta de videos 1/2 |
| QuantumFracture | 2 | pregunta abierta|llamado a la accion 1/2, frase memorable|llamado a la accion|tarjeta de videos|creditos 1/2 |

## Medianas

| Canal | n | secciones | analogías | % dibujadas | chistes/min | texto % | ppm subtítulos | ppm modelo | cortes/min (modelo) | cortes duros/min (medidos) | LUFS (medido) | personajes | voces |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| CuriosaMente | 10 | 8.0 (n=10) | 2.0 (n=10) | 100 % | 0.4 (n=10) | 40 % | n/d | 140.0 (n=10) | 6.4 (n=10) | n/d | n/d | 5.0 (n=10) | 1.0 (n=10) |
| TED-Ed | 5 | 9.0 (n=5) | 1.0 (n=5) | 100 % | 0.6 (n=5) | 25 % | 135.5 (n=2) | 135.0 (n=5) | 11.0 (n=5) | 15.2 (n=2) | -19.5 (n=2) | 4.0 (n=5) | 1.0 (n=5) |
| Academia Play | 2 | 9.0 (n=2) | 3.0 (n=2) | 50 % | 0.2 (n=2) | 62 % | 160.0 (n=2) | 162.0 (n=2) | 0.7 (n=2) | 0.7 (n=2) | -19.5 (n=2) | 3.0 (n=2) | 1.0 (n=2) |
| Destripando la Historia | 2 | 10.0 (n=2) | 0.5 (n=2) | 100 % | 4.3 (n=2) | 8 % | 103.0 (n=2) | 105.0 (n=2) | 30.6 (n=2) | 30.6 (n=2) | -15.4 (n=2) | 9.5 (n=2) | 2.0 (n=2) |
| Kurzgesagt | 2 | 9.5 (n=2) | 5.0 (n=2) | 60 % | 1.0 (n=2) | 30 % | 159.0 (n=2) | 160.0 (n=2) | 2.4 (n=2) | 2.4 (n=2) | -17.9 (n=2) | 5.5 (n=2) | 1.0 (n=2) |
| OverSimplified | 2 | 11.0 (n=2) | 3.0 (n=2) | 83 % | 1.8 (n=2) | 40 % | 217.5 (n=2) | 218.5 (n=2) | 10.8 (n=2) | 10.9 (n=2) | -25.0 (n=2) | 7.0 (n=2) | 1.0 (n=2) |
| QuantumFracture | 2 | 9.0 (n=2) | 5.5 (n=2) | 27 % | 0.9 (n=2) | 42 % | 183.5 (n=2) | 184.5 (n=2) | 1.6 (n=2) | 1.6 (n=2) | -20.1 (n=2) | 4.0 (n=2) | 1.0 (n=2) |
