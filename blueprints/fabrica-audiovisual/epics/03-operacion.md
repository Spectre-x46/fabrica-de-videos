# Epic 03: operacion

> Coordinación audiovisual brownfield; seis tareas ejecutables offline.

| Campo | Valor |
|---|---|
| Epic id | `03-operacion` |
| Tasks | `E3-T1` … `E3-T6` |
| Depends on | 02-control |
| Unlocks | Gate y checklist posterior |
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

### `E3-T1` — Preparar dirección y A/B de voz sin red

**Depends on:** E2-T6 · **Priority:** p1

preparar-ab toma pasaje continuo S03 30–45s alrededor de «agua a punto de hervir» y «A la mañana siguiente: veinte grados. Todos», desde tiempos/versiones reales si existen; si faltan no inventar duración, producir pendiente_de_recorte. A referencia aprobada; B conserva exactamente los tokens narrados y los IDs de A, permitiendo solo puntuación/agrupación/pausas; C opcional una variable. Ficha intención por bloque con giro/palabra foco/aire espectador, identidad clon B/config efectiva/procedencia. Validar invariancia de tokens narrados (normalización Unicode NFC/casefold, quitar solo puntuación y marcas de pausa, conservar palabras/números en orden e IDs de fuentes); no afirmar fact-check semántico automático. Matices expresivos requieren escucha humana posterior. Actualizar la skill etiquetando costos/cuotas anteriores como históricos y corrigiendo ruta de runtime sin afirmar precios actuales. Estimar caracteres y vecinos/cache antes de autorizar generación, créditos desconocidos null sin tarifa inventada. Exportar kit ciego aleatorizado semilla y formulario identidad/emoción/naturalidad, sin registrar aprobado automáticamente.

**Files**
- `fabrica/productor/productor/direccion.py`
- `fabrica/productor/productor/pasajes.py`
- `fabrica/productor/productor/__main__.py`
- `fabrica/productor/tests/test_13_direccion.py`
- `.claude/skills/direccion-locucion/SKILL.md`

**Acceptance**

1. WHEN se prepara A/B con tiempos válidos y texto trazable THE SYSTEM SHALL emitir kit con pasaje 30–45s, hashes A/B, configuración efectiva y estimación sin llamadas.
2. WHEN faltan tiempos o referencia aprobada THE SYSTEM SHALL emitir pendiente_de_recorte o referencia_faltante sin inventar audio ni duración.
3. WHEN B modifica tokens narrados, cifras o IDs de fuentes respecto de A THE SYSTEM SHALL rechazar preparación con 3 y conservar A; puntuación, agrupación y pausas son las únicas ediciones permitidas offline.

**Verify**

```bash
.venv-productor/bin/python -I -m unittest discover -s fabrica/productor/tests -p test_13_direccion.py -v
```

**Checkpoint**

```bash
git add -- fabrica/productor/productor/direccion.py fabrica/productor/productor/__main__.py fabrica/productor/tests/test_13_direccion.py .claude/skills/direccion-locucion/SKILL.md
git commit -m "E3-T1: Preparar dirección y A/B de voz sin red"
git tag av-step-13-direccion
```

### `E3-T2` — Preparar pilotos y comparación 001/002

**Depends on:** E3-T1 · **Priority:** p1

Fichas piloto S01 dos latas comparables + pasaje S03 humor/anticlimax: pregunta→información→emoción→acción visible→pausa/sonido→evidencia/recreación. Enlazar recursos/escenas/anclas y revisiones por hash; referenciar continuidad S04/S06 mecanismo y S05 regreso composición. Dataset compara medición001 y002 con fuente/fecha/rango/incertidumbre, null para histórico ausente. Baseline001 técnico no implica juicio creativo nuevo; A/B mismo texto permite aislar voz, temas distintos no prueba causalidad.

**Files**
- `fabrica/productor/productor/comparacion.py`
- `fabrica/productor/productor/__main__.py`
- `fabrica/productor/tests/test_14_comparacion.py`
- `fabrica/productor/plantillas/piloto.json`

**Acceptance**

1. WHEN se prepara comparación desde fixtures de 001 y 002 THE SYSTEM SHALL emitir métricas con procedencia, incertidumbre y fichas S01/S03 sin alterar episodios.
2. WHEN no existen horas históricas o una métrica creativa THE SYSTEM SHALL mantener null y no inferir mejora ni cadencia.
3. WHEN una ficha declara hecho sin fuente o recurso requerido falta THE SYSTEM SHALL marcar bloqueo de preparación con 3.

**Verify**

```bash
.venv-productor/bin/python -I -m unittest discover -s fabrica/productor/tests -p test_14_comparacion.py -v
```

**Checkpoint**

```bash
git add -- fabrica/productor/productor/comparacion.py fabrica/productor/productor/__main__.py fabrica/productor/tests/test_14_comparacion.py fabrica/productor/plantillas/piloto.json
git commit -m "E3-T2: Preparar pilotos y comparación 001/002"
git tag av-step-14-comparacion
```

### `E3-T3` — Inventariar medios y ensayar recuperación

**Depends on:** E3-T2 · **Priority:** p1

Inventario opt-in de medios ignorados seleccionados: ruta relativa, tamaño/hash, licencia conocida o pendiente, generación original y destino de respaldo autorizado. Nunca .env ni credenciales ni clon exportado por defecto. Copiar backups sin borrar fuente y verificar hashes; recuperar en carpeta temporal vacía, nunca sobre aprobados. Simular audio sintético y bit corrupto; no subir nada. Versionar solo inventario textual con referencias de localización no sensibles.

**Files**
- `fabrica/productor/productor/respaldo.py`
- `fabrica/productor/productor/__main__.py`
- `fabrica/productor/tests/test_15_backup.py`

**Acceptance**

1. WHEN se respalda y recupera un medio sintético en destino vacío THE SYSTEM SHALL comprobar SHA256 idéntico y preservar fuente.
2. WHEN se detecta copia corrupta o destino ocupado THE SYSTEM SHALL devolver 3 sin sobrescribir aprobado.
3. WHEN la selección incluye .env o muestra privada del clon no autorizada THE SYSTEM SHALL rechazarla con 2 sin leer ni copiar su contenido.

**Verify**

```bash
.venv-productor/bin/python -I -m unittest discover -s fabrica/productor/tests -p test_15_backup.py -v
```

**Checkpoint**

```bash
git add -- fabrica/productor/productor/respaldo.py fabrica/productor/productor/__main__.py fabrica/productor/tests/test_15_backup.py
git commit -m "E3-T3: Inventariar medios y ensayar recuperación"
git tag av-step-15-backup
```

### `E3-T4` — Registrar operación, costo y capacidad

**Depends on:** E3-T3 · **Priority:** p1

Registro JSONL de sesión: episodio/etapa minutos humanos activos, transcurrido, retrabajo/categoría y run_id; consumo estimado/observado/atribuible separado del registro histórico. Agregar informe banco (máster+revisión+empaque vigentes) y capacidad con horas disponibles explícitas. Meta tres videos listos y publicación semanal se presenta como objetivo; insuficiencia de datos sale no_estimable, nunca promedio inventado. No tocar estado editorial ni publicar.

**Files**
- `fabrica/productor/productor/operacion.py`
- `fabrica/productor/productor/__main__.py`
- `fabrica/productor/tests/test_16_operacion.py`
- `fabrica/productor/plantillas/sesion.json`

**Acceptance**

1. WHEN se agregan sesiones y aprobaciones vigentes de fixtures THE SYSTEM SHALL calcular minutos/retrabajo/costo y contar solo entregas completas.
2. WHEN faltan horas disponibles o reposición observada THE SYSTEM SHALL mostrar capacidad no_estimable sin prometer una entrega semanal.
3. WHEN una sesión tiene duración negativa o hash de aprobación obsoleto THE SYSTEM SHALL rechazar entrada o excluir entrega del banco con motivo.

**Verify**

```bash
.venv-productor/bin/python -I -m unittest discover -s fabrica/productor/tests -p test_16_operacion.py -v
```

**Checkpoint**

```bash
git add -- fabrica/productor/productor/operacion.py fabrica/productor/productor/__main__.py fabrica/productor/tests/test_16_operacion.py fabrica/productor/plantillas/sesion.json
git commit -m "E3-T4: Registrar operación, costo y capacidad"
git tag av-step-16-operacion
```

### `E3-T5` — Actualizar entrada operativa y ejemplos probados

**Depends on:** E3-T4 · **Priority:** p1

Actualizar estado documental desde expediente y manifiesto sin reescribir episodio.json. Documentar comandos ejecutables diagnóstico/preflight/plan offline y recuperación, su JSON semántico y códigos, requisitos por etapa y checklist humano. Test ejecuta ejemplos en fixtures y verifica claves/exit; no comparar mensajes de argparse de runtime. Mantener skills vigentes y formatos. README debe explicar qué hace cada gate y qué requiere Felipe antes de pagar/renderizar/publicar.

**Files**
- `README.md`
- `fabrica/README.md`
- `fabrica/productor/README.md`
- `fabrica/productor/tests/test_17_documentacion.py`
- `.claude/skills/produccion-audiovisual/SKILL.md`

**Acceptance**

1. WHEN se ejecutan ejemplos documentados con fixtures THE SYSTEM SHALL obtener JSON y códigos documentados sin red ni medios reales.
2. WHEN un ejemplo apunta a ruta antigua o cambia un comando CLI THE SYSTEM SHALL fallar el test con ubicación del ejemplo.
3. WHEN documentación afirma video2 listo por aprobar tests THE SYSTEM SHALL fallar comprobación documental de separación build/lanzamiento.

**Verify**

```bash
.venv-productor/bin/python -I -m unittest discover -s fabrica/productor/tests -p test_17_documentacion.py -v
```

**Checkpoint**

```bash
git add -- README.md fabrica/README.md fabrica/productor/README.md fabrica/productor/tests/test_17_documentacion.py .claude/skills/produccion-audiovisual/SKILL.md
git commit -m "E3-T5: Actualizar entrada operativa y ejemplos probados"
git tag av-step-17-documentacion
```

### `E3-T6` — Cerrar integración y recuperación de fallos

**Depends on:** E3-T5 · **Priority:** p1

Prueba E2E offline en TemporaryDirectory: inputs→preflight→plan→proveedor falso/cache/diario→anclas→escena→render sintético FFmpeg→mezcla→ensamblado→QA/manifiesto. Romper entrada/kill tras intento/lock/stale y reanudar sin doble llamada, salida anterior preservada. aceptar.py ejecuta suites no vacías sin skips, gates guionista, Ruff solo productor con config explícita, ejemplos y verifica checkpoints previos; modo --sin-checkpoints para gate tarea18 antes de su commit, --final exige todos después. Informe build_ready no convierte episodio a aprobado.

**Files**
- `fabrica/productor/tests/test_18_integracion.py`
- `fabrica/productor/tests/soporte_integracion.py`
- `fabrica/productor/productor/ejecucion.py`
- `fabrica/productor/productor/esquemas.py`
- `fabrica/productor/productor/manifiesto.py`
- `fabrica/productor/productor/mezcla.py`
- `fabrica/productor/productor/base.py`
- `fabrica/productor/productor/visual.py`
- `fabrica/productor/aceptar.py`
- `fabrica/productor/README.md`

**Acceptance**

1. WHEN la integración offline completa y reanuda una escena THE SYSTEM SHALL producir máster sintético verificable con manifiesto vigente y cero llamadas de red.
2. WHEN un recurso cambia o una revisión queda obsoleta THE SYSTEM SHALL bloquear entrega hasta rehacer solo descendientes afectados.
3. WHEN cualquier suite falla o tiene cero pruebas o skips THE SYSTEM SHALL devolver no cero y no marcar build_ready.

**Verify**

```bash
.venv-productor/bin/python -I -m unittest discover -s fabrica/productor/tests -p test_18_integracion.py -v
.venv-productor/bin/python -I fabrica/productor/aceptar.py --sin-checkpoints
```

**Checkpoint**

```bash
git add -- fabrica/productor/tests/test_18_integracion.py fabrica/productor/aceptar.py fabrica/productor/README.md
git commit -m "E3-T6: Cerrar integración y recuperación de fallos"
git tag av-step-18-integracion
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
