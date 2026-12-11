# Productor audiovisual

Coordinación local sobre las herramientas de la fábrica. El guionista mantiene
sus formatos y límites; el productor guarda su estado técnico separado en
`EP/produccion/control/manifiesto.json`. No cambia `episodio.json`.

Estado documental del 21-10-2026: **001: produccion_cerrada** y **002:
listo_para_produccion**, según los expedientes. El registro del primero declara
máster aprobado; no se importa como una aprobación nueva ni demuestra por sí
solo que el archivo local siga vigente. El segundo conserva su escucha aprobada,
y requiere nueva escucha dirigida y pilotos antes de expandir la producción.

**Build y lanzamiento son decisiones separadas.** `build_ready` certifica los
gates del software con fixtures sintéticas. No certifica identidad, emoción,
licencias, calidad narrativa, aprobación del episodio 002 o publicación.

## Arranque y requisitos

Desde la raíz del repositorio:

```bash
python3 fabrica/herramientas/entornos/preparar_productor.py
.venv-productor/bin/python -I -m productor --help
```

El bootstrap crea un runtime stdlib y fusiona instrucciones, sin paquetes ni
proveedores. FFmpeg/ffprobe son necesarios para medios; NumPy usa
`.venv-analisis/bin/python`. Alinear requiere Whisper y su modelo ya disponibles.
Render/QA requieren Node, la instalación HyperFrames existente, Chrome y
Playwright externo. `HF_CHROME` y `PRODUCTOR_PLAYWRIGHT` seleccionan rutas.
`PRODUCTOR_WHISPER_ENTORNO` selecciona su entorno. El diagnóstico no descarga
modelos ni repara instalaciones. El pin externo HyperFrames sigue no verificado;
no actualizar ni reinstalar su lock como parte del gate.

<!-- ejemplo-productor diagnostico exit=0 keys=schema_version,ok,capabilities,manifest_hashes -->
```bash
.venv-productor/bin/python -I -m productor diagnostico --json
```

`ok` aquí indica que terminó el diagnóstico, no que estén todas las capacidades.
Cada fila `available=false` tiene etapa y motivo. Los errores públicos son JSON:
0 operación terminada, 2 uso/schema/ruta inválida, 3 bloqueo técnico/evidencia,
4 lock o resultado incierto. Los logs de proveedores no se vuelcan a stdout.

<!-- ejemplo-productor preflight exit=0 keys=schema_version,ok,inputs -->
```bash
.venv-productor/bin/python -I -m productor preflight fabrica/productor/fixtures/base.json --salida .cache-productor/documentacion-preflight.json
```

Este inventario mínimo verifica rutas/hash explícitos, sin consumir ni modificar
los inputs. La salida se limita a informes técnicos permitidos; un fallo no
sustituye un informe anterior.

## Manifiesto y primer plan sintético

Inputs: ID, ruta relativa al episodio, SHA256, tipo y procedencia/fecha. Artefactos:
ID, escena o null, ruta, SHA256 o null, config_hash, dependencias y estado. Los
estados son pendiente, vigente, obsoleto, fallido, incierto. Revisiones: artefacto
y hash, autor/fecha/decisión/motivo. `metadata` guarda configuración efectiva y
hashes de dependencias; un archivo existente sin procedencia no se certifica.

Este ejemplo autocontenido crea solo una fixture temporal. Se puede ejecutar con
`.venv-productor/bin/python -I` y pegar el bloque; no prepara un episodio real.

<!-- ejemplo-productor plan-reanudar exit=0 keys=schema_version,ok,plan,run,resume -->
```python
import json
from pathlib import Path
import tempfile
from productor.manifiesto import nuevo, registrar_input, guardar, plan
from productor.ejecucion import ejecutar
from productor.voz_peticion import huella

with tempfile.TemporaryDirectory() as carpeta:
    ep = Path(carpeta)
    (ep / "guion.md").write_text("Fixture sintética; no guion del canal")
    documento = registrar_input(nuevo("ejemplo-sintetico"), ep, "texto", "guion.md", "editorial", "fixture")
    config = {"adapter": "falso", "content": {"synthetic": True}}
    documento["artifacts"].append({"id": "nota", "scene": "S01", "path": "produccion/nota.json", "sha256": None,
        "config_hash": huella(config), "inputs": ["texto"], "state": "pendiente", "metadata": {"config": config}})
    guardar(ep, documento)
    previo = plan(ep, "S01")
    corrida = ejecutar(ep, "S01", offline=True)
    retomada = ejecutar(ep, run_id=corrida["run_id"])
    print(json.dumps({"schema_version": 1, "ok": True, "plan": previo, "run": corrida, "resume": retomada}))
```

Para un expediente con manifiesto registrado, los comandos equivalentes son:

```bash
.venv-productor/bin/python -I -m productor plan "$EP" --escena S01 --json
.venv-productor/bin/python -I -m productor ejecutar "$EP" --escena S01 --offline --json
.venv-productor/bin/python -I -m productor reanudar "$EP" --run-id "$RUN_ID" --offline --json
```

Sin manifiesto, `plan` devuelve 3 `manifiesto_ausente`; no lo inicializa desde
hechos inferidos. Para importar un episodio real, registrar inputs actuales y
DAG explícito con las funciones del ejemplo. Agregar nodos pendientes con config;
solo `registrar_artefacto` tras validar una salida guarda hashes de dependencias.
Un cambio de audio invalida tiempos y descendientes de esa escena; no las otras.
Las revisiones quedan obsoletas por hash y nunca se autoaprueban.

Los adaptadores reales usan `metadata.config.adapter`: voz (guion/provider/
voice_id/model explícitos), anclas (anclas/palabras y locucion/segmentos), escena
(produccion; salida index.html), render (html_dir), mezcla (produccion/scene),
ensamblado (produccion/mezcla/subtitulos/entrega). Todas las rutas son relativas
al episodio. Offline admite voz sintética con caché/diario aislados, render de
color FFmpeg y falso JSON; no ejecuta proveedores ni sustituye el render browser.
Un artefacto offline no puede promoverse como entrega real.

## Voz, presupuesto e interrupciones

`plan` describe dependencias, estado/motivo y caracteres declarados por nodo;
dinero es null sin tarifa verificable. Conservar su JSON completo como PLAN.
Generación real requiere guion/voz aprobados y una configuración explícita:

```bash
.venv-productor/bin/python -I -m productor ejecutar "$EP" --escena S01 --real --presupuesto "$PLAN" --max-caracteres 1500 --max-peticiones 4 --json
```

Ese comando puede consumir; los gates no lo invocan. El plan se compara con
hashes y configuración actuales. Límites se aplican antes de enviar y se acumulan
por run_id. Estimación de voz directa: `.venv-analisis/bin/python -I
fabrica/herramientas/voz_dirigida.py GUION SALIDA.wav --proveedor elevenlabs
--voz VOICE_ID --modelo MODELO --sin-etiquetas --estimar`; no lee claves ni `.env`.
La caché v2 considera petición efectiva, modelo, voz, parámetros y vecinos; pausas
locales no fuerzan una llamada nueva. Legacy se conserva sin certificar/migrar.

Si hay lock, no borrarlo por antigüedad. `liberar-lock EP --run-id ID` verifica
proceso local muerto y dueño coincidente; otro host requiere comprobación manual.
Si hay intento incierto, no regenerar. `reconciliar EP --attempt-id ID --resultado
resultado.json` ingiere `{state: completado|fallido, source: evidencia explícita,
observed: {credits: número|null, account_balance: número|null}}`. Conserva copia
íntegra si repara una cola truncada conciliable. No infiere consumos del saldo
completo ni reenvía peticiones. Resultados confirmados y cacheados se reutilizan.

## QA y pilotos

Producción rechaza anclas interpoladas; preview las identifica. La excepción
manual requiere tiempo finito, autor, motivo y hashes vigentes de voz/transcripción.
El armador comprueba recursos y genera inventario por escena, en carpeta nueva,
conservando la anterior. Mezcla limita el fundido al largo de la cama, conserva
stems y pausas y emite niveles del AAC de control. Ensamblado comprueba duración,
fps, perfil y AAC final; `--entrega` bloquea audio fuera de -14 LUFS ±1 LU,
TP mayor que -1 dBTP o silencio no medible. Las mediciones no certifican emoción.

Textos/cámara producen JSON ligados al inventario y cobertura. Quietud admite
`--salida quietud.json` con hash del render. `productor.visual.importar` recibe EP,
escena, render relativo, inventario relativo y tres referencias `{kind,path,sha256}`
(texto/camara/quietud), verifica resultados y crea capturas nuevas por hash.
`qa-visual EP --informe INFORME --modo produccion` bloquea evidencia obsoleta,
cobertura incompleta o herramientas ausentes. Marcas de intención admiten motivo
de autor ligado a hash/intervalo; errores técnicos de texto deben corregirse.

`preparar-ab` requiere pasaje JSON y referencia JSON (contratos en pasajes.py).
Pasaje: schema_version1, scene S03, guion_path/guion_sha256, source_path/source_sha256,
blocks, start_block/end_block, variants A/B/(C), timing. Cada bloque tiene text,
source_ids, intention, direction {turn,focus,air} y pause_after. Config por variante:
provider, voice_id, model, stability, seseo, tags=false. A coincide con original;
B conserva palabras/cifras/IDs y config, cambia puntuación/agrupación/pausas; C
cambia una variable manteniendo voz. Timing {path,sha256,audio_sha256} enlaza
segmentos reales {texto,ini,fin} de esos bloques. Referencia: schema_version1,
approved, author, at, audio_path/audio_sha256, blocks_hash y config. Faltantes
producen referencia_faltante o pendiente_de_recorte. No se inventan 30–45 s.
El kit ciego tiene semilla, formulario sin puntajes y clave técnica separada;
solo A se recorta localmente. B/C quedan pendientes de generación y escucha.

Comparación: `comparar --base BASE --actual ACTUAL --salida INFORME` recibe
schema_version1, episode_id, metrics y pilots S01/S03, metadata.episode_path.
Métrica: name/value/unit/source/checked_at/range/uncertainty; la evidencia en
metadata.metric_evidence vincula nombre a {sha256,field:[claves JSON]} de source.
Sin evidencia, horas e identidad/emoción permanecen null. Pilotos usan la
plantilla `plantillas/piloto.json`, con evidencia, recursos y anclas por hash,
continuidad S04/S06 (mecanismo) y S05 (regreso a composición), y revisión explícita.
Los temas distintos no prueban causalidad. Una ficha sintética no prueba hechos.

## Respaldo seleccionado y recuperación

No hay descubrimiento/exportación masiva. El inventario opt-in tiene
schema_version1, checked_at e items {path,size,sha256,license,origin,backup_path}.
Licencia desconocida es null; origin documenta la generación. El destino local
se selecciona explícitamente y debe estar vacío. Nunca se sube ni borra nada.

<!-- ejemplo-productor respaldo-recuperacion exit=0 keys=schema_version,ok,verified,blocked -->
```python
import json
from pathlib import Path
import tempfile
import wave
from productor.manifiesto import ahora, sha_archivo
from productor.respaldo import respaldar, recuperar

with tempfile.TemporaryDirectory() as carpeta:
    raiz = Path(carpeta)
    ep = raiz / "episodio"
    ep.mkdir()
    audio = ep / "sintetica.wav"
    with wave.open(str(audio), "wb") as w:
        w.setparams((1, 2, 24000, 0, "NONE", "not compressed"))
        w.writeframes(b"\0\0" * 2400)
    inventario = ep / "inventario.json"
    inventario.write_text(json.dumps({"schema_version": 1, "checked_at": ahora(), "items": [
        {"path": "sintetica.wav", "size": audio.stat().st_size, "sha256": sha_archivo(audio),
         "license": None, "origin": "fixture_sintetica", "backup_path": None}]}))
    respaldar(ep, inventario, raiz / "backup")
    resultado = recuperar(raiz / "backup/inventario.json", raiz / "recuperado")
    print(json.dumps(resultado))
```

CLI: `respaldo EP --inventario INVENTARIO --destino DIR` y `recuperar --inventario
BACKUP/inventario.json --destino DIR_VACIO`. `.env`, credenciales, escapes y muestras
privadas del clon no autorizadas se rechazan antes de leer medios. Una muestra
privada necesita metadata.private_sample_authorized {author,at,reason} explícita;
no se selecciona por defecto. Copia corrupta o destino ocupado devuelve 3.
Mover el backup completo conserva rutas relativas de recuperación.

## Operación y gates

`operacion registrar --sesion SESION --registro REGISTRO.jsonl` agrega una sesión
validada de `plantillas/sesion.json`: tiempo observado, nunca ceros históricos
inventados. Retrabajo ≤ activo ≤ transcurrido. Una repetición idéntica no suma dos
veces; contradicciones o cola truncada bloquean. `operacion informe --registro
REGISTRO --manifiestos SELECCION --horas-disponibles N` recibe selección
{schema_version:1,episodes:[{path:EP}],metadata opcional}. Diarios de consumo
opcionales: metadata.ledgers [{episode_path,path}]. Estimado, observado y atribución
permanecen separados; sin diarios seleccionados, el consumo es desconocido.

El manifiesto declara metadata.roles {master: ID, packaging: ID}, distintos.
Solo cuenta el banco si ambos artefactos están vigentes y su última revisión
resuelta por hash está aprobada. Offline se excluye. Una sesión con
metadata.measurement_scope=episode_complete declara reposición completa medida;
sin esa observación y horas disponibles devuelve `capacity_state=no_estimable` y
`weekly_capacity=null`. La meta de tres
videos y una publicación semanal no se convierte en una promesa del motor.

```bash
.venv-productor/bin/python -I -m unittest discover -s fabrica/productor/tests -v
.venv-guionista/bin/python -I -m pytest fabrica/guionista/tests -q
.venv-guionista/bin/ruff check --config fabrica/productor/ruff.toml fabrica/productor/productor fabrica/productor/tests fabrica/productor/aceptar.py
.venv-guionista/bin/ruff format --check --config fabrica/productor/ruff.toml fabrica/productor/productor fabrica/productor/tests fabrica/productor/aceptar.py
```

Las suites verifican contratos, errores, conservación de salidas, caché/diario,
sincronía, niveles, hashes, reanudación y ejemplos. Se ejecutan sin red, modelos ni
medios privados, con cero skips y al menos una prueba por suite. El guionista
conserva sus pruebas/lint/formato. El gate de construcción se ejecuta con
`.venv-productor/bin/python -I fabrica/productor/aceptar.py --sin-checkpoints`:
comprueba las 18 suites y los 17 checkpoints previos, omitiendo únicamente el
checkpoint propio del paso 18. Tras commit/tag y estado done, ejecutar
`.venv-productor/bin/python -I fabrica/productor/aceptar.py --final`; exige las
18 tareas/checkpoints. Un fallo, suite vacía o skip devuelve no cero y
`build_ready=false`. El resumen apunta al informe completo en `.cache-productor/`.

La integración usa proveedor y browser falsos, caché/diario y herramientas
locales reales: anclas, armado, render sintético FFmpeg, mezcla, AAC final y QA.
Interrumpe/reanuda sin repetir voz, mata un proceso tras enviar un intento y
comprueba la conciliación y el lock. Una invalidación se guarda antes de
recalcular: una revisión obsoleta no resucita aunque vuelvan los mismos bytes.
Los hashes de medios grandes se calculan por bloques. Este ensayo no verifica
el render DOM real de HyperFrames ni la interpretación del clon; ambos siguen
en los pilotos y la revisión humana de producción.

Antes de pagar: guion y voz de referencia aprobados, configuración y presupuesto
vigentes, límites y muestras cortas. Antes de expandir render: pilotos S01/S03,
intención por frase, recursos/licencias, browser disponible y QA con evidencias.
Antes de publicar: escucha humana de identidad/emoción/naturalidad, revisión
visual/musical, licencias/créditos, subtítulos y empaque aprobados por hash. Los
formatos editoriales permanecen intactos y el motor no publica ni autoaprueba.
