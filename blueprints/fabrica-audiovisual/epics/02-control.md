# Epic 02: control

> Coordinación audiovisual brownfield; seis tareas ejecutables offline.

| Campo | Valor |
|---|---|
| Epic id | `02-control` |
| Tasks | `E2-T1` … `E2-T6` |
| Depends on | 01-fundamentos |
| Unlocks | 03-operacion |
| Parallel with | Ninguno: CLI/estado compartidos y gates acumulativos |

## Stack
Python stdlib; FFmpeg/ffprobe; NumPy en .venv-analisis existente. unittest productor; pytest/Ruff en .venv-guionista preservados. No instalar, red, medios privados ni créditos. Versiones vienen de manifests/locks existentes, no reescribir.

## Commands
Bootstrap: `python3 blueprints/fabrica-audiovisual/workspace/fabrica/herramientas/entornos/preparar_productor.py`.
Prueba: `.venv-productor/bin/python -I -m unittest discover -s fabrica/productor/tests -v`.
Los Verify por tarea son autoritativos y se ejecutan completos desde raíz; no desde bundle.

## Scope and contracts
Productor coordina herramientas existentes; CLI JSON stdout, diagnóstico saneado stderr. Códigos 0 éxito,2 uso/schema/ruta,3 bloqueo/fallo técnico,4 lock/incierto. Imports absolutos productor.* mediante .pth stdlib venv, RAIZ deriva parents[3]. Manifiesto técnico separado de editoriales: schema_version1 inputs/artifacts/reviews/runs, hashes SHA256 y DAG; cache request schema2 con petición efectiva/contexto. Revisión vincula hash y nunca se autoaprueba. Cada input modificado invalida solo descendientes afectados. Tools NumPy se prueban con .venv-analisis, sin pytest allí. Los tests usan TemporaryDirectory y proveedores falsos; ningún gate exige medios reales. Tests no vacíos/sin skips; errores con códigos exactos.

## Rules
Preservar formato de guion.md/guion-lectura.md/guion-locucion.md/episodio.json; no hechos sin fuentes ni relleno. Guionista historia/vN y adopción hasta guion_en_revision. Clon B conservado. No editar .env ni registrar claves. No borrar cachés legacy, medios ni outputs aprobados. Bootstrap fusiona suplementos/settings sin sobrescribir instrucciones. AGENTS/CLAUDE raíz y reglas productor siguen vigentes.

## Resume and checkpoint
Elegir primera ready en orden array tasks.json; marcar in_progress antes del trabajo. Ejecutar todos Verify y gates previos; no cambiar comandos para ocultar fallos. Dirty ajeno y tasks status permitidos. Antes de git add inspeccionar staged, no incluir trabajo ajeno; guardar baseline de rutas propias dirty. Usar rutas explícitas y av-step literal; no add -A/. ni reset --hard. Rollback solo rutas propias desde tag anterior con copia de recuperación, nunca borrar medios. Marcar done tras commit/tag. Los scripts de aplicación del paso1 están reproducidos completos al final de este epic; no inventar el arranque.

## Produced
Módulos y tests enumerados por tarea; CLI/contracts aditivos. El siguiente epic consume archivos de este. Nada declara video002 aprobado; escuchar/pilotos/licencias/publicar requieren checklist humano posterior.

## Contratos ejecutables de coordinación

### Datos exactos y validación
Todos los objetos rechazan campos desconocidos salvo `metadata` (mapa JSON opcional); schema_version entero1. JSON UTF8, timestamps UTC ISO8601, rutas relativas sin traversal, symlinks resueltos dentro de raíces declaradas, hashes64hex y números finitos. Estados técnicos `pendiente|vigente|obsoleto|fallido|incierto`; reviews `pendiente|aprobada|rechazada|obsoleta`. El único objeto con schema_version2 es petición de caché. Los campos opcionales no observados son null, nunca cero inventado.

- Manifiesto: `{schema_version,episode_id:string,inputs:Input[],artifacts:Artifact[],reviews:Review[],runs:Run[]}`.
- Input: `{id:string,path:string,sha256:string,kind:editorial|voz|tiempos|recurso|config|codigo,provenance:{source:string,checked_at:string}}`.
- Artifact: `{id:string,scene:string|null,path:string,sha256:string|null,config_hash:string,inputs:string[],state:string}`; inputs referencia IDs únicos Input o Artifact; DAG acíclico. Duraciones/fps y medidas via metadata.
- Review: `{id:string,artifact_id:string,artifact_hash:string,author:string|null,at:string|null,decision:string,reason:string|null}`. Solo ingestión explícita de decisión humana genera aprobada; cambios invalidan por hash.
- Run: `{id:string,episode_id:string,stage:string,state:string,started_at:string,ended_at:string|null,outputs:string[],lock_owner:{pid:int,host:string}}`.
- Intent JSONL: `{schema_version,run_id:string,request_hash:string,attempt_id:string,state:reservado|enviado|completado|fallido|incierto,at:string,estimated:{characters:int,requests:int,money:number|null,currency:string|null,tariff_source:string|null},observed:{credits:number|null,account_balance:number|null},attribution:propia|incierta,error_code:string|null}`. Append fsync; no texto completo ni claves.
- Sesión JSONL: `{schema_version,run_id:string,episode_id:string,stage:string,active_minutes:number,elapsed_minutes:number,rework_minutes:number,category:string,at:string}`; rework<=active<=elapsed.
- Request caché: `{schema_version:2,provider:string,endpoint:string,model:string,voice_id:string,text:string,previous_text:string,next_text:string,settings:object,context_mode:full|degraded}`. Canonical JSON ensure_ascii=false, sort_keys=true, separators=(",",":"). Hash sólo petición real; intención original y procedencia resuelta en sidecar `{schema_version:2,key:string,request:Request,intended_request_hash:string,config_sources:object,audio_sha256:string,processing_hash:string,created_at:string}`.
- QA: `{schema_version,scene:string,render_hash:string,config_hash:string,coverage:{start:number,end:number,sample_times:number[]},findings:[{id:string,kind:texto|camara|quietud,severity:error|marca_intencion,start:number,end:number,rule:string,evidence_path:string,evidence_hash:string}],exceptions:[{finding_id:string,render_hash:string,author:string,reason:string,start:number,end:number}]}`. Error sin excepción técnica permitida bloquea; marca de intención exige motivo, no aprobación automática. Evidencia ausente o stale bloquea3.
- Piloto/ficha: `{schema_version,episode_id,scene,question,information,emotion,visible_action,sound_pause,evidence_ids:string[],recreation:bool,resource_ids:string[],anchor_ids:string[],state}`; strings no vacíos salvo state pendiente. Plantilla es ejemplo sintético no hecho del canal.
- Comparación: `{schema_version,episodes:[{id:string,metrics:[{name:string,value:number|null,unit:string,source:string|null,checked_at:string|null,range:number[]|null,uncertainty:string}],pilot_ids:string[]}],causality_claim:false}`.
- Backup inventario: `{schema_version,items:[{path:string,size:int,sha256:string,license:string|null,origin:string,backup_path:string|null}],checked_at:string}`. Generación/clon/audio reales nunca en fixture Git.

### CLI exacto y salidas
Paso2 argparse declara comandos siguientes (preparación sin implementación responde3 `capacidad_no_construida`); freeze prueba nombres y flags documentados. Primer preflight INVENTARIO se conserva. Comandos futuros aceptan `--json` opcional, stdout siempre JSON sin logs; `--salida` permite informe técnico JSON en `.cache-productor/` o `EP/produccion/control/`, jamás archivo editorial/input/audio/master. Los tests usan EP temporal sintético. Config y salidas atómicas con previos preservados.

| Comando/flags | Contrato stdout |
|---|---|
| `diagnostico [--json]` | `{schema_version:1,ok:boolean,capabilities:[{stage,name,available,reason,path:null|string}],manifest_hashes:object}` |
| `preflight INVENTARIO --salida INFORME [--modo preview|produccion] [--json]` | Contrato paso1 más `blocks` opcional solo en modo extendido; entrada antigua conserva campos originales |
| `plan EP [--escena Sxx] [--json]` | `{schema_version:1,ok:boolean,nodes:[{id,scene,state,reason,depends_on:[],estimated_characters:int}],estimated_money:null|number}` |
| `ejecutar EP --escena Sxx --offline [--json]` | `{schema_version:1,ok,run_id,nodes:[],state}`; solo adaptadores falsos |
| `ejecutar EP --escena Sxx --real --presupuesto PLAN --max-caracteres N --max-peticiones N [--json]` | mismo; hash PLAN vigente, límites obligatorios, sin aprobación inventada; este modo no se invoca en gates |
| `reanudar EP --run-id ID --offline [--json]` | mismo; respeta lock y nodos vigentes |
| `qa-visual EP --informe JSON [--modo preview|produccion] [--json]` | `{schema_version:1,ok,scene,blocks:[],observations:[],review_state:pendiente}` |
| `preparar-ab EP --pasaje JSON --referencia JSON --semilla N --salida INFORME [--json]` | `{schema_version:1,ok,state,variants:[],effective_config:object,estimated_characters:int,estimated_money:null|number,review_state:pendiente}` |
| `comparar --base JSON --actual JSON --salida INFORME [--json]` | objeto Comparación anterior |
| `respaldo EP --inventario JSON --destino DIR [--json]` | `{schema_version:1,ok,verified:[],blocked:[]}` |
| `recuperar --inventario JSON --destino DIR [--json]` | mismo; destino vacío obligatorio |
| `operacion registrar --sesion JSON --registro JSONL [--json]` | `{schema_version:1,ok,run_id}` |
| `operacion informe --registro JSONL --manifiestos JSON --horas-disponibles N [--json]` | `{schema_version:1,ok,active_minutes,rework_minutes,bank_ready:int,weekly_capacity:number|null,capacity_state:estimable|no_estimable}` |

Errores consistentes `{ok:false,code:string,stage:string|null,path:string|null}` y exit2/3/4 según tabla; primer CLI inicial puede omitir stage/path ausentes (compatibilidad). Añadir `reconciliar EP --attempt-id ID --resultado JSON` y `liberar-lock EP --run-id ID` en paso11, solo acciones explícitas documentadas: reconciliación verifica evidencia/hash, liberación rechaza proceso activo. No `--force` que borra ambigüedad.

### Un mecanismo de carga legacy
CLI/test productor usan .venv-productor/.pth. Productor nunca importa scripts de herramientas top-level (ensamblar parsea argv y voz importa NumPy); adaptadores los llaman por subprocess con su runtime. Cuando una herramienta necesita lógica pura nueva, el único loader permitido es importlib.util.spec_from_file_location de ruta derivada de `Path(__file__)` hacia `fabrica/productor/productor/<helper>.py`, module_from_spec y exec_module; registrar nombre privado en sys.modules antes de exec si dataclasses lo requiere. Helpers así cargados importan solo stdlib, jamás `productor.*` ni relativos; pasar dependencias/config por argumentos. Misma función loader local de 8líneas en cada script que la necesita, sin sys.path cambios ni .pth en análisis; test aplica importlib igual y test de subprocess real con -I. Mantener helper stdlib evita duplicación de negocio, loader mecánico se prueba con relocación. No modificar .venv-analisis ni guionista.

### A/B, excepciones y límites: ejemplos decidibles
`--pasaje` lee `{schema_version:1,scene:"S03",source_text_path:string,source_text_hash:string,start:number|null,end:number|null,text:string,source_ids:string[],intents:[{block:int,feeling:string,focus_word:string,viewer_pause:string}]}`. `--referencia` lee `{schema_version:1,variant_a:{audio_path:string,audio_hash:string,review_hash:string},voice:{provider:string,model:string,voice_id:string,settings:object,config_sources:object},variant_b:{text:string,group_breaks:int[],pauses:[{after_token:int,seconds:number}]},budget:{max_characters:int,max_requests:int,tariff_source:string|null,money_limit:number|null}}`. Números no negativos; voice_id y settings exactamente los resueltos del clon B elegido, no ID inventado del constructor. No incluir secretos. source_ids deben existir en fuentes del expediente y en las referencias del pasaje seleccionado; no agregar/quitar IDs al construir B.

Definición de invariancia: NFC+casefold, retirar `<short pause>`/`<long pause>` únicamente y puntuación Unicode categoría P; separar por whitespace y comparar secuencia completa de tokens alfanuméricos, conservando diacríticos, cifras y orden. Agrupación/pausas viven en campos separados, no cambian texto fuente. Cualquier palabra/cifra/ID adicional, borrada o modificada bloquea3; esto verifica preservación léxica, no verdad semántica ni emoción. group_breaks y after_token dentro de límites de tokens, pausas finitas en0..3s; variantes no exceden max_characters/max_requests contando vecinos afectados. Si start/end son null emitir pendiente_de_recorte (sin afirmar30–45s); si presentes exigir30<=end-start<=45 y rango dentro del audio/hash. Referencia sin revisión vigente bloquea referencia_faltante. A intacta en todos los fallos.

Salida A/B variants: `[{label:string,source:A|B,request_hash:string|null,audio_hash:string|null,text_hash:string,state:referencia|preparado|pendiente_de_recorte}]`; kit ciego permuta labels mediante semilla suministrada y guarda mapeo privado local. review_state siempre pendiente hasta ingestión humana por hash. Valid: A/B mismo texto, salto de grupo y pausa0.6s, rango35s con evidencia, presupuesto suficiente. Invalid: B agrega «siempre», cambia «veinte» por «treinta», ID ausente, rango25s o presupuesto insuficiente; tests cada caso3 sin llamada. Sin transcripción/timecodes suficientes se prepara ficha y bloqueo, no se inventa posición de S03.

Excepción de ancla separada: `{schema_version:1,items:[{anchor_id:string,time:number,reason:string,author:string,voice_hash:string,transcript_hash:string}]}`. time dentro de límites de escena/audio y finito; hashes actuales y autor/motivo no vacíos. Valid excepción misma voz y tiempo en intervalo; invalid hash viejo/tiempo negativo/motivo vacío bloquea3. Esta excepción técnica no aprueba creatividad. QA exception valida finding_id existente, mismo render_hash, intervalo incluido en finding y autor/motivo no vacíos; finding técnico texto cortado no puede eximirse como quietud intencional. Marca de quietud con motivo vigente se informa sin autoaprobar revisión.

Diario: una línea reservado antes envío y una completado después con mismo attempt_id; truncamiento de última línea por crash se conserva y reporta incierto, no se ignora como éxito. Invalid state/schema, attempt_id duplicado con resultado contradictorio o observed negativo bloquea2/4 respectivamente; identidad JSON canónica repetida del mismo evento permite replay idempotente sin doble contabilización. Manifiesto inválido: duplicate id, dangling dependency, ciclo o revisión apuntando a hash no vigente no pasa producción. Un input desconocido puede ser diagnóstico preview, jamás producción aprobada.

Loader legacy exacto (imports stdlib y helper sin imports `productor.*`):
```python
import importlib.util
from pathlib import Path
import sys

def cargar_helper(nombre):
    permitidos = {"recursos", "anclas", "media", "voz_peticion", "creditos", "mezcla"}
    if nombre not in permitidos:
        raise ValueError("helper_no_permitido")
    ruta = Path(__file__).resolve().parents[1] / "productor" / "productor" / (nombre + ".py")
    spec = importlib.util.spec_from_file_location("_productor_" + nombre, ruta)
    modulo = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = modulo
    spec.loader.exec_module(modulo)
    return modulo
```
Para test loader usar mismo script/herramienta real por subprocess -I; productor normal usa imports absolutos y no necesita esta función. No importar ensamblar_episodio.py top-level: subprocess o refactor main guard en su tarea; no importar voz_dirigida.py en CLI stdlib.

## Tasks

### `E2-T1` — Persistir intentos y límites de crédito

**Depends on:** E1-T6 · **Priority:** p0

Escribir diario JSONL fsync por intento: reservado→enviado→completado|fallido|incierto, run_id/request_hash, estimación y observado por separado, timestamp y saldo opcional de cuenta con atribución incierta. --max-caracteres/--max-peticiones bloquean antes de enviar. Registrar antes y después de cada llamada. --estimar no pide saldo ni clave ni crea cache. Incierto exige reconciliación explícita; sin retry pagado automático cuando no se conoce respuesta.

**Files**
- `fabrica/herramientas/voz_dirigida.py`
- `fabrica/productor/productor/creditos.py`
- `fabrica/productor/tests/test_07_creditos.py`

**Acceptance**

1. WHEN el proveedor falso completa un bloque y falla en el siguiente THE SYSTEM SHALL conservar diario del bloque completado y del fallido al reiniciar.
2. WHEN la siguiente petición supera el límite por corrida THE SYSTEM SHALL rechazarla con 3 sin enviarla.
3. WHEN hay intento enviado sin resultado confirmado THE SYSTEM SHALL marcar incierto y bloquear repetición pagada hasta reconciliación explícita.

**Verify**

```bash
.venv-productor/bin/python -I -m unittest discover -s fabrica/productor/tests -p test_07_creditos.py -v
```

**Checkpoint**

```bash
git add -- fabrica/herramientas/voz_dirigida.py fabrica/productor/productor/creditos.py fabrica/productor/tests/test_07_creditos.py
git commit -m "E2-T1: Persistir intentos y límites de crédito"
git tag av-step-07-creditos
```

### `E2-T2` — Modelar manifiesto e invalidación selectiva

**Depends on:** E2-T1 · **Priority:** p0

Manifiesto técnico separado en produccion/control/manifiesto.json: inputs artefactos/revisiones y DAG según §4. Hash del contenido y configuración efectiva de cada nodo. plan --json describe stale y costo estimado sin ejecutar. revisión humana vinculada al hash, nunca autoaprobar; al cambiar input la revisión queda obsoleta. Recorrido descendiente por escena evita invalidación global. Rechazar ciclos, rutas fuera del episodio y referencias inexistentes.

**Files**
- `fabrica/productor/productor/manifiesto.py`
- `fabrica/productor/productor/esquemas.py`
- `fabrica/productor/productor/__main__.py`
- `fabrica/productor/tests/test_08_manifiesto.py`
- `fabrica/productor/tests/test_02_preflight.py`

**Acceptance**

1. WHEN cambia audio de una escena THE SYSTEM SHALL invalidar sus tiempos y derivados descendientes sin invalidar una escena independiente.
2. WHEN un manifiesto contiene ciclo o ruta externa no permitida THE SYSTEM SHALL devolver 2 antes de escribir estado.
3. WHEN una revisión corresponde a hash anterior THE SYSTEM SHALL mostrar revision_obsoleta sin promover estado editorial.

**Verify**

```bash
.venv-productor/bin/python -I -m unittest discover -s fabrica/productor/tests -p test_08_manifiesto.py -v
```

**Checkpoint**

```bash
git add -- fabrica/productor/productor/manifiesto.py fabrica/productor/productor/__main__.py fabrica/productor/tests/test_08_manifiesto.py
git commit -m "E2-T2: Modelar manifiesto e invalidación selectiva"
git tag av-step-08-manifiesto
```


Ajuste de implementación: la prueba provisional del comando plan debe admitir el error específico de manifiesto ausente una vez construida la capacidad; sigue exigiendo bloqueo y nunca éxito ficticio.

### `E2-T3` — Reproducir rutas y diagnosticar herramientas

**Depends on:** E2-T2 · **Priority:** p0

Eliminar default absoluto antiguo en instalar_whisper.sh derivando raíz del script y conservando overrides explícitos. No ejecutar instalación en Verify. Registrar ejecutables resueltos y manifests hashes. Detectar Playwright externo como dependencia opcional no reproducida y ruta configurable; no agregar CDP ni motor browser nuevo. Diagnóstico no abre .env ni imprime entorno completo. Fake executables prueban rutas con espacios.

**Files**
- `fabrica/herramientas/entornos/instalar_whisper.sh`
- `fabrica/productor/productor/entornos.py`
- `.claude/skills/revision-audiovisual/scripts/revisar_textos.cjs`
- `.claude/skills/revision-audiovisual/scripts/revisar_camara.cjs`
- `fabrica/herramientas/capturar_html.cjs`
- `fabrica/productor/productor/preflight.py`
- `fabrica/productor/tests/test_09_entornos.py`
- `fabrica/herramientas/entornos/README.md`

**Acceptance**

1. WHEN se mueve una fixture del repositorio a ruta con espacios THE SYSTEM SHALL resolver herramientas y datos desde la nueva raíz sin /home fijo.
2. WHEN no existe browser o Whisper opcional THE SYSTEM SHALL informar no_disponible y bloquear solo la etapa que lo requiere.
3. WHEN se ejecuta diagnóstico con secreto señuelo en el entorno THE SYSTEM SHALL no incluir valor ni volcado de entorno en stdout/stderr.

**Verify**

```bash
.venv-productor/bin/python -I -m unittest discover -s fabrica/productor/tests -p test_09_entornos.py -v
```

**Checkpoint**

```bash
git add -- fabrica/herramientas/entornos/instalar_whisper.sh fabrica/productor/productor/entornos.py fabrica/productor/tests/test_09_entornos.py fabrica/herramientas/entornos/README.md
git commit -m "E2-T3: Reproducir rutas y diagnosticar herramientas"
git tag av-step-09-entornos
```

### `E2-T4` — Robustecer mezcla y medir entrega final

**Depends on:** E2-T3 · **Priority:** p0

Corregir bucle para archivos menores al fundido: fundido acotado a longitud, progreso positivo, audio vacío error. Mantener stems separados, pausas intencionales y ausencia de ducking global automático. Medir ebur128/true peak decodificando AAC final; objetivo técnico configurable -14 LUFS ±1 LU y TP<=-1 dBTP para material no silencioso. Silencio total se informa como no_medible y no se normaliza a infinito. Duración/stems coherentes y salida atómica.

**Files**
- `fabrica/herramientas/mezclar_escena.py`
- `fabrica/productor/productor/mezcla.py`
- `fabrica/productor/productor/media.py`
- `fabrica/productor/tests/test_05_ensamblado.py`
- `fabrica/productor/tests/test_10_mezcla.py`

**Acceptance**

1. WHEN una cama dura menos de dos segundos THE SYSTEM SHALL mezclar una escena sintética sin excepción ni bucle infinito y con longitud prevista.
2. WHEN el archivo musical está vacío o no se decodifica THE SYSTEM SHALL devolver 3 conservando salida previa.
3. WHEN el AAC final supera los límites configurados o es silencio total THE SYSTEM SHALL emitir error de nivel o estado no_medible sin afirmar calidad emocional.

**Verify**

```bash
.venv-productor/bin/python -I -m unittest discover -s fabrica/productor/tests -p test_10_mezcla.py -v
```

**Checkpoint**

```bash
git add -- fabrica/herramientas/mezclar_escena.py fabrica/productor/productor/mezcla.py fabrica/productor/tests/test_10_mezcla.py
git commit -m "E2-T4: Robustecer mezcla y medir entrega final"
git tag av-step-10-mezcla
```

### `E2-T5` — Planear y reanudar etapas por escena

**Depends on:** E2-T4 · **Priority:** p0

CLI plan/ejecutar/reanudar usa DAG/manifiesto: solo ejecutar nodos stale seleccionados con argumentos lista sin shell. Dry-run por defecto para proveedores pagados; modo offline ejecuta únicamente adaptadores falsos. Lock por episodio con O_EXCL y dueño/pid/run_id; recuperación explícita verifica proceso activo, no borra lock por edad solamente. Validar outputs y hashes antes de completar; browser batch exige resultados por trabajo aunque exit0. Estado atómico con fallo parcial, nunca duplicate paid retry.

**Files**
- `fabrica/productor/productor/ejecucion.py`
- `fabrica/productor/productor/creditos.py`
- `fabrica/productor/productor/manifiesto.py`
- `fabrica/productor/productor/bloqueos.py`
- `fabrica/productor/productor/adaptadores.py`
- `fabrica/productor/productor/__main__.py`
- `fabrica/productor/tests/test_11_reanudacion.py`

**Acceptance**

1. WHEN se interrumpe una corrida offline tras una escena completa THE SYSTEM SHALL reanudar solo nodos pendientes conservando hashes y llamadas ya realizadas.
2. WHEN otro proceso tiene lock activo THE SYSTEM SHALL devolver 4 y no ejecutar ninguna etapa.
3. WHEN un lote browser termina 0 con trabajo faltante THE SYSTEM SHALL marcar etapa fallida y no completar el nodo.

**Verify**

```bash
.venv-productor/bin/python -I -m unittest discover -s fabrica/productor/tests -p test_11_reanudacion.py -v
```

**Checkpoint**

```bash
git add -- fabrica/productor/productor/ejecucion.py fabrica/productor/productor/__main__.py fabrica/productor/tests/test_11_reanudacion.py
git commit -m "E2-T5: Planear y reanudar etapas por escena"
git tag av-step-11-reanudacion
```

### `E2-T6` — Unificar QA visual con evidencia

**Depends on:** E2-T5 · **Priority:** p1

Adaptar kits existentes: importar y parsear findings JSON de revisar_textos.cjs/revisar_camara.cjs/quietud por escena y hashes del render/config; exit0 del proceso no basta. Crear carpeta de revisión por hash o temporal, nunca reutilizar fotogramas de kit_escena.py sin verificar inventario. Define informe de observaciones con timecode, regla/umbral y evidencia; quietud puede ser intencional con motivo, nunca sinónimo automático de aburrimiento. Fixtures JSON y fotogramas sintéticos sin capturas reales en gate; validar parsing resultados. No introducir browser nuevo; producción exige herramienta local disponible y cobertura temporal declarada, no muestreo ficticio.

**Files**
- `fabrica/productor/productor/visual.py`
- `fabrica/productor/productor/hallazgos.py`
- `.claude/skills/revision-audiovisual/scripts/quietud.py`
- `.claude/skills/revision-audiovisual/scripts/revisar_textos.cjs`
- `.claude/skills/revision-audiovisual/scripts/revisar_camara.cjs`
- `fabrica/productor/productor/__main__.py`
- `fabrica/productor/tests/test_12_visual.py`
- `.claude/skills/revision-audiovisual/SKILL.md`

**Acceptance**

1. WHEN se importa informe de texto/cámara/quietud vigente THE SYSTEM SHALL emitir resumen por escena con timecodes y hashes de evidencia.
2. WHEN el informe carece de evidencia o usa render anterior THE SYSTEM SHALL rechazarlo con 3 en modo producción.
3. WHEN una quietud tiene excepción motivada ligada a hash THE SYSTEM SHALL registrar la excepción sin afirmar aprobación creativa.

**Verify**

```bash
.venv-productor/bin/python -I -m unittest discover -s fabrica/productor/tests -p test_12_visual.py -v
```

**Checkpoint**

```bash
git add -- fabrica/productor/productor/visual.py fabrica/productor/productor/__main__.py fabrica/productor/tests/test_12_visual.py .claude/skills/revision-audiovisual/SKILL.md
git commit -m "E2-T6: Unificar QA visual con evidencia"
git tag av-step-12-visual
```

## Epic acceptance

WHEN todas las suites del epic se ejecutan THE SYSTEM SHALL terminar en0 con pruebas no vacías y cero skips.
WHEN una entrada inválida de cada tarea se prueba THE SYSTEM SHALL conservar salidas previas y devolver el código documentado.

Ejecutar cada Verify listado arriba en orden y suites previas. No se requiere gusto humano ni llamada externa para terminar epic.

## Pitfalls
No confundir exit0 del browser con resultado completo; no usar interpolación final sin excepción vigente; no atribuir saldo de cuenta completo a corrida; no medir emoción con LUFS/MFCC; no migrar cache legacy globalmente.

## Before moving on
- Cada tarea done, todos Verify verdes y tags literales creados.
- Sin cambios fuera del alcance ni outputs/secretos en commit.
- Contratos consumidos siguen disponibles, tests anteriores siguen pasando.
- Checklist creativo permanece pendiente y separado del build.
