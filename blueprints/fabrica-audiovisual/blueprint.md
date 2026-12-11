# Fábrica audiovisual eficiente — Blueprint

> Architect · 2026-10-21 · BROWNFIELD confirmado por Felipe.
> Shape: CLI/pipeline local; capacidad multimedia secundaria. Runtime: Python existente.
> Emission mode: bundle · Blueprint version: 1 · Versiones: procedencia §11.

Este es el nuevo plan ejecutable. Las 18 tareas comienzan pendientes: no se ejecutó la mejora ni se produjo 002 al redactarlo.

## 1. Project Overview & Non-Goals

### Vision
Reforzar la fábrica local de Felipe para producir videos completos en español con trazabilidad, identidad vocal y recuperación por escena. El segundo video prioriza emoción sin perder el clon B. El build entrega coordinación fiable y preparación creativa; completar el build no significa que 002 esté producido.

### Users
| Persona | Trabajo | Frecuencia |
|---|---|---|
| Felipe | Dirigir, escuchar, aprobar y publicar | Cada episodio |
| Agente constructor | Mantener herramientas y verificar offline | Por tarea |

### Goals — v1 scope
Preflight antes de gastar, procedencia por artefacto, cache contextual, crédito recuperable, reanudación y QA técnico. Medir capacidad para llegar a tres videos aprobados antes del estreno y reponer uno semanalmente.

### Non-Goals — explicitly out of scope for v1
| No construir | Razón | Revisitar cuando |
|---|---|---|
| Web/SaaS/cuentas/DB | Operación local suficiente | Varias personas simultáneas |
| Cola distribuida | Sobrecoste sin necesidad | Saturación local medida |
| Reescritura guionista | Sus gates pasan | Defecto concreto |
| Actualización masiva dependencias | Desvía 002 | Incompatibilidad verificada |
| Clon nuevo o procesamiento agresivo | Prioridad es emoción | Identidad falla por escucha |
| Publicación automática | Revisión editorial humana | Usuario la solicite |
| Browser/CDP nuevo | Herramientas actuales disponibles por etapa | Falta funcional demostrada |

### Success metrics
| Métrica | Objetivo | Medición |
|---|---|---|
| Integridad técnica | Ningún fallo conocido aceptado como entrega | Regresiones H01–H07 |
| Trazabilidad | Cada derivado con hashes/revisión | Manifiesto |
| Emoción/identidad | Validación de Felipe sobre mismo pasaje | Checklist posterior |
| Banco/cadencia | Tres entregas listas y una por semana | Registro operacional, objetivo sin garantía |

## 2. Tech Stack

Track Python brownfield; forma primaria CLI/pipeline local (`cli-library-mcp.md`), secundaria generación multimedia. Mantener herramientas existentes y añadir productor stdlib. No adoptar scaffold FastAPI ni gestor nuevo del runtime-track genérico.

| Capa | Elección | Razón |
|---|---|---|
| Coordinación | Python stdlib/argparse/unittest | Disponible; sin servicio |
| Render | Node + HyperFrames/GSAP existente | Escenas reutilizables |
| Audio | FFmpeg + NumPy existente | Cadena actual preservada |
| Estado | JSON/JSONL local atómico | Inspección y recuperación |
| Tests | unittest nuevo + pytest guionista | Cero dependencia nueva |
| Lint | Ruff existente, ámbito productor explícito | Evitar deuda legacy ajena |
| Distribución | Repo local | No publicación de paquete |

### Compatibility check
Comprobado contra `knowledge/stack-compatibility.md`: no combinación conocida problemática aplicable; no React/SSR/ORM. Compatibilidad real del brownfield se prueba mediante gates existentes y medios sintéticos; un registro no certifica integración.

## 3. Directory Structure

```text
fabrica/productor/                 # paquete coordinador nuevo
  productor/                      # módulos propiedad de §9/tasks.json
  tests/                          # unittest por paso, fixtures temporales
  fixtures/base.json              # inventario sintético emitido workspace
  fixtures/entrada.txt            # entrada sintética emitida workspace
  plantillas/                     # fichas JSON pasos14/16
  ruff.toml                      # config emitida workspace
  CONTRATO.md                    # CLI declarada y congelada paso2
  README.md                      # operación pasos17/18
  aceptar.py                     # gate paso18
fabrica/herramientas/             # scripts conservados; cambios quirúrgicos declarados
fabrica/episodios/                # formatos editoriales congelados
  .../produccion/control/         # estado técnico generado solo en ejecución autorizada
blueprints/fabrica-audiovisual/   # plan; excluido de descubrimiento/lint
  tasks.json                     # estado de construcción
  epics/                         # tres epics, seis tareas cada uno
  workspace/                     # configuraciones; nunca aplicación ya construida
```

Cada archivo de aplicación tiene propietario en tasks.json; los configs/fixtures se emiten en §19.6. El árbol es resumen, la lista exhaustiva de archivos es la unión de `tasks.json[].files` y workspace. Productor no importa guionista ni modifica editoriales; llama herramientas por adaptadores y argumentos lista. Imports reconciliados en §19.6.

## 4. Data Model

### Entities
| Entidad | Campos obligatorios | Ciclo |
|---|---|---|
| Input | path, sha256, kind, provenance | Existente/ausente/modificado |
| Artefacto | id, escena, path, sha256, config_hash, inputs[], state | pendiente/vigente/obsoleto/fallido |
| Revisión | artifact_id, artifact_hash, autor, fecha, decisión, motivo | pendiente/aprobada/rechazada/obsoleta |
| Intento | run_id, request_hash, attempt_id, state, estimated, observed, attribution | reservado/enviado/completado/fallido/incierto |
| Corrida | id, episodio, etapa, lock_owner, outputs[], timestamps | activa/interrumpida/completa |
| Sesión | run_id, minutos_activos, transcurridos, retrabajo, categoría | append-only |

### Relationships
Input→artefacto→derivados es DAG explícito; revisión apunta al hash exacto. Ningún borrado en cascada. Audio cambiado invalida palabras/anclas/escenas/mezcla/máster/revisiones solo si dependientes. La caché legacy vive fuera de v2 y no prueba contexto.

### Indexes
Mapas por id, request_hash y artifact_hash en memoria; archivos son persistencia. Sin base de datos.

### Schema
Contrato JSON técnico completo por entidad: `schema_version:1`, tipos de tabla, rutas relativas canónicas, hashes hex SHA256, timestamps UTC ISO8601, números finitos no negativos, `null` para observaciones desconocidas. Manifiesto raíz:
```json
{"schema_version":1,"episode_id":"fixture","inputs":[],"artifacts":[],"reviews":[],"runs":[]}
```
Entrada inicial del paso1 es deliberadamente menor: `{schema_version:1,inputs:[ruta]}` y salida `{schema_version:1,ok:true,inputs:[{path,sha256}]}`. Paso1 solo escribe JSON en `.cache-productor/` o temporal externo al repo; rechaza inputs/editoriales y error escritura es3 con final previo intacto. No cambiar esa interfaz al extender preflight. Cache request tiene `schema_version:2`; su clave es SHA256 JSON sort_keys y separators canónicos de la petición efectiva, sidecar incluye configuración/procedencia.

### Migrations
Versiones explícitas; rechazar schema futuro con código2. Migración opt-in copia a destino nuevo y deja original intacto. Nunca reescribir manifest de paquetes ni caches legacy.

### Seed data
`fabrica/productor/fixtures/base.json` y `entrada.txt` emitidos; CLI preflight produce primer informe real. Tests posteriores crean datos sintéticos propios en TemporaryDirectory. No requieren 001/002 ni medios privados.

## 5. API Design

Superficie CLI local, sin HTTP. Paso1: `productor preflight INVENTARIO --salida INFORME`. Paso2 declara/congela comandos futuros con error `capacidad_no_construida` código3 hasta su implementación; tests de ayuda no afirman que funcionen.

| Comando | Paso funcional | Efecto |
|---|---|---|
| preflight/diagnostico | 1/2 | Informe sin red |
| plan | 8 | DAG y costo, no ejecución |
| ejecutar/reanudar | 11 | Solo seleccionados; paid protegido |
| qa-visual | 12 | Importar/validar evidencias |
| preparar-ab | 13 | Kit/estimación sin generar |
| comparar | 14 | Fichas y dataset |
| respaldo/recuperar | 15 | Destino explícito, sin borrar |
| operacion | 16 | Registro/informe |

JSON válido solamente en stdout; diagnóstico stderr saneado. Códigos 0 éxito, 2 uso/schema/ruta inválida, 3 bloqueo técnico/entrada/etapa fallida, 4 lock activo o intento incierto. OSError de ejecución capturado como 3. Sin prompts interactivos. Flags ganan a config técnica por episodio y defaults explícitos; secretos solo al adaptador pagado autorizado, jamás al diagnóstico. Contrato de comandos/JSON aditivo tras congelación paso2; cambios incompatibles requieren nota y versión mayor del contrato, sin romper pruebas anteriores.

### Contratos ejecutables de coordinación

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

## 6. Frontend Architecture

NOT APPLICABLE — no interfaz web nueva. HTML de escenas y kits existentes se conservan y prueban como artefactos, no frontend de aplicación.

## 7. Design System

Sistema visual existente `fabrica/componentes/base.css` y `base.js`; no redefinir tokens o identidad en esta mejora. Fichas explican decisión, legibilidad temporal y continuidad por escena. Criterios técnicos de texto/cámara/quietud van al QA; comprensión y emoción requieren revisión posterior humana. S01 dos latas comparables, S03 anticlimax, S04/S06 mecanismo y S05 composición recuperada son dirección del 002, no nuevos hechos narrados.

## 8. Authentication & Authorization

NOT APPLICABLE — CLI local sin cuentas. Credenciales de proveedores ya existentes son configuración de ejecución externa; acceso y no exposición se especifican en §14.

## 9. BUILD ORDER

18 pasos = 18 tasks = 18 bloques en tres epics de seis tareas. Orden del array es orden de ejecución. Dependencias secuenciales intencionales por extensiones acumulativas al CLI/estado y gates de seguridad. Cada tarea contiene tres criterios (uno feliz y dos de fallo/borde), máximo cinco archivos. No regenerar medios reales ni gastar durante construcción. Ejecutar gates previos al cerrar cada paso; no exigir clean tree pues los marcadores tasks y cambios de Felipe son legítimos.

#### Step 1 — Arrancar productor y registrar procedencia

**Do** — Copiar los cuatro literales de §19.6. El preflight inicial lee el inventario declarado, calcula SHA256 y publica informe JSON atómico. Capturar hashes del código/editoriales explícitamente seleccionados del 001 y 002 sin tocar sus archivos. La fixture permite verificar lectura y escritura hoy, sin medios.

**Files touched**
- `fabrica/productor/productor/__init__.py`
- `fabrica/productor/productor/__main__.py`
- `fabrica/productor/productor/base.py`
- `fabrica/productor/tests/test_01_base.py`

**Done when**
1. WHEN un inventario válido se procesa THE SYSTEM SHALL escribir un informe schema_version=1 con hashes SHA256 de sus entradas y ok=true.
2. WHEN falta una entrada declarada THE SYSTEM SHALL devolver código 3 y conservar cualquier informe final anterior.
3. WHEN una entrada apunta a .env o sale de la raíz THE SYSTEM SHALL devolver código 2 sin leerla.

**Verify**

```bash
.venv-productor/bin/python -I -m unittest discover -s fabrica/productor/tests -p test_01_base.py -v
.venv-productor/bin/python -I -m productor --help
.venv-productor/bin/python -I -m productor preflight fabrica/productor/fixtures/base.json --salida .cache-productor/preflight-smoke.json
```

**Checkpoint**

```bash
git add -- fabrica/productor/productor/__init__.py fabrica/productor/productor/__main__.py fabrica/productor/productor/base.py fabrica/productor/tests/test_01_base.py
git commit -m "E1-T1: Arrancar productor y registrar procedencia"
git tag av-step-01-base
```

#### Step 2 — Agregar diagnóstico y contrato CLI

**Do** — Agregar diagnostico y preflight --modo preview|produccion. Diagnóstico usa shutil.which/versiones locales y manifiestos existentes, sin red ni credenciales; declara análisis, Whisper y browser opcionales por etapa. Declarar y congelar superficie CLI en CONTRATO.md con tests que comparan comandos argparse. El preflight real agrega editorial, inputs y estados; no necesita audio para ayuda/diagnóstico.

**Files touched**
- `fabrica/productor/productor/preflight.py`
- `fabrica/productor/productor/__main__.py`
- `fabrica/productor/tests/test_02_preflight.py`
- `fabrica/productor/CONTRATO.md`

**Done when**
1. WHEN diagnostico corre sin credenciales THE SYSTEM SHALL emitir JSON válido con capacidad disponible/no_disponible por etapa.
2. WHEN producción carece de entrada obligatoria THE SYSTEM SHALL devolver 3 con ruta y etapa que bloquea.
3. WHEN un argumento desconocido llega al CLI THE SYSTEM SHALL devolver exactamente 2 y no escribir salidas.

**Verify**

```bash
.venv-productor/bin/python -I -m unittest discover -s fabrica/productor/tests -p test_02_preflight.py -v
```

**Checkpoint**

```bash
git add -- fabrica/productor/productor/preflight.py fabrica/productor/productor/__main__.py fabrica/productor/tests/test_02_preflight.py fabrica/productor/CONTRATO.md
git commit -m "E1-T2: Agregar diagnóstico y contrato CLI"
git tag av-step-02-preflight
```

#### Step 3 — Rechazar recursos ausentes y obsoletos

**Do** — Validar recursos publicados, rutas canónicas y colisiones antes de copiar. Construir en directorio temporal hermano y sustituir el proyecto solo al finalizar; conservar versión anterior mediante rename de respaldo. No mezclar recurso obsoleto del destino. Fixtures temporales simulan componentes y GSAP; no depender de instalación web en este gate.

**Files touched**
- `fabrica/herramientas/armar_escena.py`
- `fabrica/productor/productor/recursos.py`
- `fabrica/productor/tests/test_03_recursos.py`

**Done when**
1. WHEN una escena con todos sus recursos se arma THE SYSTEM SHALL publicar HTML y manifiesto de copias con hashes concordantes.
2. WHEN falta un recurso requerido THE SYSTEM SHALL devolver 3 antes de modificar el destino anterior.
3. WHEN el destino contiene recursos de otra versión THE SYSTEM SHALL publicar solo el inventario actual y conservar respaldo identificable.

**Verify**

```bash
.venv-productor/bin/python -I -m unittest discover -s fabrica/productor/tests -p test_03_recursos.py -v
```

**Checkpoint**

```bash
git add -- fabrica/herramientas/armar_escena.py fabrica/productor/productor/recursos.py fabrica/productor/tests/test_03_recursos.py
git commit -m "E1-T3: Rechazar recursos ausentes y obsoletos"
git tag av-step-03-recursos
```

#### Step 4 — Separar anclas medidas y preview

**Do** — Agregar --modo preview|produccion; producción exige anclas medidas y rechaza interpoladas, preview las identifica como estimadas. Default producción en ruta final y flag explícito preview en trabajo; invocaciones antiguas válidas con tiempos medidos siguen funcionando. Excepción manual requiere id, tiempo finito, motivo, autor y hashes de voz/transcripción, en archivo técnico separado. Validar arrays vacíos y límites ordenados.

**Files touched**
- `fabrica/herramientas/anclas.py`
- `fabrica/herramientas/armar_escena.py`
- `fabrica/productor/productor/anclas.py`
- `fabrica/productor/tests/test_04_anclas.py`

**Done when**
1. WHEN anclas medidas delimitan una escena THE SYSTEM SHALL conservar tiempos y armar producción sin estimaciones.
2. WHEN queda un ancla interpolada sin excepción vigente THE SYSTEM SHALL devolver 3 y no publicar un proyecto final.
3. WHEN las palabras están vacías o tienen tiempos invertidos THE SYSTEM SHALL devolver 2 con diagnóstico estructurado.

**Verify**

```bash
.venv-productor/bin/python -I -m unittest discover -s fabrica/productor/tests -p test_04_anclas.py -v
```

**Checkpoint**

```bash
git add -- fabrica/herramientas/anclas.py fabrica/herramientas/armar_escena.py fabrica/productor/productor/anclas.py fabrica/productor/tests/test_04_anclas.py
git commit -m "E1-T4: Separar anclas medidas y preview"
git tag av-step-04-anclas
```

#### Step 5 — Validar ensamblado antes de publicar

**Do** — Leer ffprobe JSON por stream: fps racional, codec/profile/pix_fmt, resolución, color_primaries/color_transfer/color_space/range, sample rate/channels y duración. Perfil esperado configurable por episodio; valor de color ausente se informa desconocido, no se inventa BT709. Subtítulos: archivo externo vigente con hash y alcance temporal, o estado explícito sin_subtitulos que bloquea entrega final hasta revisión humana; no incrustar silenciosamente. Comparar cada escena contra intervalos cuantizados, suma contra mezcla y máster final. Tolerancia temporal máxima dos cuadros al fps declarado; rechazar fps distinto o formatos incompatibles. Quitar -shortest como remedio; ffmpeg escribe temporal hermano con extensión .mp4, validar y os.replace. Salida liviana también atómica.

**Files touched**
- `fabrica/herramientas/ensamblar_episodio.py`
- `fabrica/productor/productor/media.py`
- `fabrica/productor/tests/test_05_ensamblado.py`

**Done when**
1. WHEN escenas y mezcla sintéticas compatibles se ensamblan THE SYSTEM SHALL emitir máster H264/AAC de duración dentro de dos cuadros al fps declarado.
2. WHEN la mezcla es más corta que el video THE SYSTEM SHALL devolver 3 y conservar el máster anterior sin truncarlo.
3. WHEN una escena tiene otro fps o codec incompatible THE SYSTEM SHALL devolver 3 antes de ejecutar concatenación.

**Verify**

```bash
.venv-productor/bin/python -I -m unittest discover -s fabrica/productor/tests -p test_05_ensamblado.py -v
```

**Checkpoint**

```bash
git add -- fabrica/herramientas/ensamblar_episodio.py fabrica/productor/productor/media.py fabrica/productor/tests/test_05_ensamblado.py
git commit -m "E1-T5: Validar ensamblado antes de publicar"
git tag av-step-05-ensamblado
```

#### Step 6 — Versionar petición efectiva de voz

**Do** — Extraer resolución pura de la petición efectiva del adaptador existente: proveedor, endpoint/versionado, modelo resuelto incluido fallback, voice_id clon B, texto transformado enviado, previous_text/next_text, etiquetas y parámetros efectivos con procedencia. Clave SHA256 de JSON canónico schema=2. Separar procesamiento local (tempo/ganancia/pausas/recorte) con hash propio. Si ElevenLabs responde400 y se reenvía sin previous_text/next_text, registrar intento y petición realmente enviada como contexto_degradado, con clave distinta; jamás guardar audio degradado bajo clave contextual original. Cache v2 y sidecar por toma; legado queda inventariado sin presumir contexto ni borrar o migrar masivamente.

**Files touched**
- `fabrica/herramientas/voz_dirigida.py`
- `fabrica/productor/productor/voz_peticion.py`
- `fabrica/productor/tests/test_06_cache.py`

**Done when**
1. WHEN se repite una petición efectiva idéntica THE SYSTEM SHALL reutilizar exactamente la toma v2 sin llamada al proveedor falso.
2. WHEN cambia texto vecino o parámetro efectivo THE SYSTEM SHALL cambiar la clave y enumerar solo los vecinos afectados en estimación.
3. WHEN existe una toma legacy sin procedencia THE SYSTEM SHALL marcarla legacy_no_verificado y no sobrescribirla ni certificarla como v2.

**Verify**

```bash
.venv-productor/bin/python -I -m unittest discover -s fabrica/productor/tests -p test_06_cache.py -v
```

**Checkpoint**

```bash
git add -- fabrica/herramientas/voz_dirigida.py fabrica/productor/productor/voz_peticion.py fabrica/productor/tests/test_06_cache.py
git commit -m "E1-T6: Versionar petición efectiva de voz"
git tag av-step-06-cache
```

#### Step 7 — Persistir intentos y límites de crédito

**Do** — Escribir diario JSONL fsync por intento: reservado→enviado→completado|fallido|incierto, run_id/request_hash, estimación y observado por separado, timestamp y saldo opcional de cuenta con atribución incierta. --max-caracteres/--max-peticiones bloquean antes de enviar. Registrar antes y después de cada llamada. --estimar no pide saldo ni clave ni crea cache. Incierto exige reconciliación explícita; sin retry pagado automático cuando no se conoce respuesta.

**Files touched**
- `fabrica/herramientas/voz_dirigida.py`
- `fabrica/productor/productor/creditos.py`
- `fabrica/productor/tests/test_07_creditos.py`

**Done when**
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

#### Step 8 — Modelar manifiesto e invalidación selectiva

**Do** — Manifiesto técnico separado en produccion/control/manifiesto.json: inputs artefactos/revisiones y DAG según §4. Hash del contenido y configuración efectiva de cada nodo. plan --json describe stale y costo estimado sin ejecutar. revisión humana vinculada al hash, nunca autoaprobar; al cambiar input la revisión queda obsoleta. Recorrido descendiente por escena evita invalidación global. Rechazar ciclos, rutas fuera del episodio y referencias inexistentes.

**Files touched**
- `fabrica/productor/productor/manifiesto.py`
- `fabrica/productor/productor/esquemas.py`
- `fabrica/productor/productor/__main__.py`
- `fabrica/productor/tests/test_08_manifiesto.py`
- `fabrica/productor/tests/test_02_preflight.py`

**Done when**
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

#### Step 9 — Reproducir rutas y diagnosticar herramientas

**Do** — Eliminar default absoluto antiguo en instalar_whisper.sh derivando raíz del script y conservando overrides explícitos. No ejecutar instalación en Verify. Registrar ejecutables resueltos y manifests hashes. Detectar Playwright externo como dependencia opcional no reproducida y ruta configurable; no agregar CDP ni motor browser nuevo. Diagnóstico no abre .env ni imprime entorno completo. Fake executables prueban rutas con espacios.

**Files touched**
- `fabrica/herramientas/entornos/instalar_whisper.sh`
- `fabrica/productor/productor/entornos.py`
- `.claude/skills/revision-audiovisual/scripts/revisar_textos.cjs`
- `.claude/skills/revision-audiovisual/scripts/revisar_camara.cjs`
- `fabrica/herramientas/capturar_html.cjs`
- `fabrica/productor/productor/preflight.py`
- `fabrica/productor/tests/test_09_entornos.py`
- `fabrica/herramientas/entornos/README.md`

**Done when**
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

#### Step 10 — Robustecer mezcla y medir entrega final

**Do** — Corregir bucle para archivos menores al fundido: fundido acotado a longitud, progreso positivo, audio vacío error. Mantener stems separados, pausas intencionales y ausencia de ducking global automático. Medir ebur128/true peak decodificando AAC final; objetivo técnico configurable -14 LUFS ±1 LU y TP<=-1 dBTP para material no silencioso. Silencio total se informa como no_medible y no se normaliza a infinito. Duración/stems coherentes y salida atómica.

**Files touched**
- `fabrica/herramientas/mezclar_escena.py`
- `fabrica/productor/productor/mezcla.py`
- `fabrica/productor/productor/media.py`
- `fabrica/productor/tests/test_05_ensamblado.py`
- `fabrica/productor/tests/test_10_mezcla.py`

**Done when**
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

#### Step 11 — Planear y reanudar etapas por escena

**Do** — CLI plan/ejecutar/reanudar usa DAG/manifiesto: solo ejecutar nodos stale seleccionados con argumentos lista sin shell. Dry-run por defecto para proveedores pagados; modo offline ejecuta únicamente adaptadores falsos. Lock por episodio con O_EXCL y dueño/pid/run_id; recuperación explícita verifica proceso activo, no borra lock por edad solamente. Validar outputs y hashes antes de completar; browser batch exige resultados por trabajo aunque exit0. Estado atómico con fallo parcial, nunca duplicate paid retry.

**Files touched**
- `fabrica/productor/productor/ejecucion.py`
- `fabrica/productor/productor/creditos.py`
- `fabrica/productor/productor/manifiesto.py`
- `fabrica/productor/productor/bloqueos.py`
- `fabrica/productor/productor/adaptadores.py`
- `fabrica/productor/productor/__main__.py`
- `fabrica/productor/tests/test_11_reanudacion.py`

**Done when**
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

#### Step 12 — Unificar QA visual con evidencia

**Do** — Adaptar kits existentes: importar y parsear findings JSON de revisar_textos.cjs/revisar_camara.cjs/quietud por escena y hashes del render/config; exit0 del proceso no basta. Crear carpeta de revisión por hash o temporal, nunca reutilizar fotogramas de kit_escena.py sin verificar inventario. Define informe de observaciones con timecode, regla/umbral y evidencia; quietud puede ser intencional con motivo, nunca sinónimo automático de aburrimiento. Fixtures JSON y fotogramas sintéticos sin capturas reales en gate; validar parsing resultados. No introducir browser nuevo; producción exige herramienta local disponible y cobertura temporal declarada, no muestreo ficticio.

**Files touched**
- `fabrica/productor/productor/visual.py`
- `fabrica/productor/productor/hallazgos.py`
- `.claude/skills/revision-audiovisual/scripts/quietud.py`
- `.claude/skills/revision-audiovisual/scripts/revisar_textos.cjs`
- `.claude/skills/revision-audiovisual/scripts/revisar_camara.cjs`
- `fabrica/productor/productor/__main__.py`
- `fabrica/productor/tests/test_12_visual.py`
- `.claude/skills/revision-audiovisual/SKILL.md`

**Done when**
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

#### Step 13 — Preparar dirección y A/B de voz sin red

**Do** — preparar-ab toma pasaje continuo S03 30–45s alrededor de «agua a punto de hervir» y «A la mañana siguiente: veinte grados. Todos», desde tiempos/versiones reales si existen; si faltan no inventar duración, producir pendiente_de_recorte. A referencia aprobada; B conserva exactamente los tokens narrados y los IDs de A, permitiendo solo puntuación/agrupación/pausas; C opcional una variable. Ficha intención por bloque con giro/palabra foco/aire espectador, identidad clon B/config efectiva/procedencia. Validar invariancia de tokens narrados (normalización Unicode NFC/casefold, quitar solo puntuación y marcas de pausa, conservar palabras/números en orden e IDs de fuentes); no afirmar fact-check semántico automático. Matices expresivos requieren escucha humana posterior. Actualizar la skill etiquetando costos/cuotas anteriores como históricos y corrigiendo ruta de runtime sin afirmar precios actuales. Estimar caracteres y vecinos/cache antes de autorizar generación, créditos desconocidos null sin tarifa inventada. Exportar kit ciego aleatorizado semilla y formulario identidad/emoción/naturalidad, sin registrar aprobado automáticamente.

**Files touched**
- `fabrica/productor/productor/direccion.py`
- `fabrica/productor/productor/pasajes.py`
- `fabrica/productor/productor/__main__.py`
- `fabrica/productor/tests/test_13_direccion.py`
- `.claude/skills/direccion-locucion/SKILL.md`

**Done when**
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

#### Step 14 — Preparar pilotos y comparación 001/002

**Do** — Fichas piloto S01 dos latas comparables + pasaje S03 humor/anticlimax: pregunta→información→emoción→acción visible→pausa/sonido→evidencia/recreación. Enlazar recursos/escenas/anclas y revisiones por hash; referenciar continuidad S04/S06 mecanismo y S05 regreso composición. Dataset compara medición001 y002 con fuente/fecha/rango/incertidumbre, null para histórico ausente. Baseline001 técnico no implica juicio creativo nuevo; A/B mismo texto permite aislar voz, temas distintos no prueba causalidad.

**Files touched**
- `fabrica/productor/productor/comparacion.py`
- `fabrica/productor/productor/__main__.py`
- `fabrica/productor/tests/test_14_comparacion.py`
- `fabrica/productor/plantillas/piloto.json`

**Done when**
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

#### Step 15 — Inventariar medios y ensayar recuperación

**Do** — Inventario opt-in de medios ignorados seleccionados: ruta relativa, tamaño/hash, licencia conocida o pendiente, generación original y destino de respaldo autorizado. Nunca .env ni credenciales ni clon exportado por defecto. Copiar backups sin borrar fuente y verificar hashes; recuperar en carpeta temporal vacía, nunca sobre aprobados. Simular audio sintético y bit corrupto; no subir nada. Versionar solo inventario textual con referencias de localización no sensibles.

**Files touched**
- `fabrica/productor/productor/respaldo.py`
- `fabrica/productor/productor/__main__.py`
- `fabrica/productor/tests/test_15_backup.py`

**Done when**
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

#### Step 16 — Registrar operación, costo y capacidad

**Do** — Registro JSONL de sesión: episodio/etapa minutos humanos activos, transcurrido, retrabajo/categoría y run_id; consumo estimado/observado/atribuible separado del registro histórico. Agregar informe banco (máster+revisión+empaque vigentes) y capacidad con horas disponibles explícitas. Meta tres videos listos y publicación semanal se presenta como objetivo; insuficiencia de datos sale no_estimable, nunca promedio inventado. No tocar estado editorial ni publicar.

**Files touched**
- `fabrica/productor/productor/operacion.py`
- `fabrica/productor/productor/__main__.py`
- `fabrica/productor/tests/test_16_operacion.py`
- `fabrica/productor/plantillas/sesion.json`

**Done when**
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

#### Step 17 — Actualizar entrada operativa y ejemplos probados

**Do** — Actualizar estado documental desde expediente y manifiesto sin reescribir episodio.json. Documentar comandos ejecutables diagnóstico/preflight/plan offline y recuperación, su JSON semántico y códigos, requisitos por etapa y checklist humano. Test ejecuta ejemplos en fixtures y verifica claves/exit; no comparar mensajes de argparse de runtime. Mantener skills vigentes y formatos. README debe explicar qué hace cada gate y qué requiere Felipe antes de pagar/renderizar/publicar.

**Files touched**
- `README.md`
- `fabrica/README.md`
- `fabrica/productor/README.md`
- `fabrica/productor/tests/test_17_documentacion.py`
- `.claude/skills/produccion-audiovisual/SKILL.md`

**Done when**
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

#### Step 18 — Cerrar integración y recuperación de fallos

**Do** — Prueba E2E offline en TemporaryDirectory: inputs→preflight→plan→proveedor falso/cache/diario→anclas→escena→render sintético FFmpeg→mezcla→ensamblado→QA/manifiesto. Romper entrada/kill tras intento/lock/stale y reanudar sin doble llamada, salida anterior preservada. aceptar.py ejecuta suites no vacías sin skips, gates guionista, Ruff solo productor con config explícita, ejemplos y verifica checkpoints previos; modo --sin-checkpoints para gate tarea18 antes de su commit, --final exige todos después. Informe build_ready no convierte episodio a aprobado.

**Files touched**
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

**Done when**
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

### 9.1 Parity and cutover

#### Parity set
| Conducta/fixture | Baseline | Contrato mejorado | Harness/comando literal desde raíz |
|---|---|---|---|
| CLI/editorial | Formatos actuales | Inventario fuente intacto y JSON con hash | `.venv-productor/bin/python -I -m unittest discover -s fabrica/productor/tests -p test_01_base.py -v` |
| Recursos completos/ausentes/stale | Ausente continuaba | Válido equivalente; faltante bloquea3 | `.venv-productor/bin/python -I -m unittest discover -s fabrica/productor/tests -p test_03_recursos.py -v` |
| Anclas medidas/interpoladas | Estimada continuaba | Medida conserva tiempo; preview explícito; final bloquea3 | `.venv-productor/bin/python -I -m unittest discover -s fabrica/productor/tests -p test_04_anclas.py -v` |
| Escena/mezcla compatible y corta | Corta truncaba | Válida equivalente; corta/fps/codec bloquea3 | `.venv-productor/bin/python -I -m unittest discover -s fabrica/productor/tests -p test_05_ensamblado.py -v` |
| Petición/contexto/cache | Contexto omitido en hash | Cache efectiva2 y legado conservado | `.venv-productor/bin/python -I -m unittest discover -s fabrica/productor/tests -p test_06_cache.py -v` |
| Intento interrumpido | Registro tardío | Diario durable sin retry incierto | `.venv-productor/bin/python -I -m unittest discover -s fabrica/productor/tests -p test_07_creditos.py -v` |
| Invocación directa scripts | Argumentos documentados | Inputs válidos conservan interfaz, rechazos nuevos explícitos | `.venv-productor/bin/python -I -m unittest discover -s fabrica/productor/tests -p test_17_documentacion.py -v` |
| Motor editorial existente | Contratos guionista actuales | Sin cambios | `.venv-guionista/bin/python -I -m pytest fabrica/guionista/tests -q` |

Fixtures temporales sintéticas evalúan outputs semánticos/duración sin usar máster001. Argumentos actuales se conservan como fixtures de argv; rechazo de faltantes/desajustes es cambio intencional. Cada comando debe salir0, tener pruebas no vacías y cero skips. Estos harness se ejecutan en su paso propietario y al cierre; escribir el blueprint no los ejecuta ni completa.

#### Cutover
Tres fases exclusivamente técnicas, ejecutadas con fixtures offline después de existir sus harness. Responsable de entrada, aborto y rollback durante build: agente constructor. No fase exige respuesta de Felipe, servicios reales o juicio creativo.

**Fase1 — lectura e inventario en sombra.** Entrada: bootstrap y pasos1–5 implementados. Done when: preflight escribe informe con hashes reales en cache sintética, input conserva bytes, missing/stale bloquean y no hay red ni cambio editorial. Comandos:
```bash
.venv-productor/bin/python -I -m productor preflight fabrica/productor/fixtures/base.json --salida .cache-productor/preflight-smoke.json
.venv-productor/bin/python -I -m unittest discover -s fabrica/productor/tests -p test_01_base.py -v
.venv-productor/bin/python -I -m unittest discover -s fabrica/productor/tests -p test_03_recursos.py -v
.venv-productor/bin/python -I -m unittest discover -s fabrica/productor/tests -p test_04_anclas.py -v
.venv-productor/bin/python -I -m unittest discover -s fabrica/productor/tests -p test_05_ensamblado.py -v
```
Rollback: desactivar coordinador para fixture, conservar informe para diagnóstico y usar comandos directos legacy con entradas válidas; restaurar solo código propio afectado desde checkpoint previo según §12, no archivos editoriales ni medios.

**Fase2 — coexistencia de cache legacy/v2.** Entrada: fase1 y pasos6–7 verdes. Done when: petición v2 idéntica no llama proveedor falso, cambio de vecino afecta clave selectiva, legacy conserva hash y bytes y petición degradada usa identidad distinta. Comandos:
```bash
.venv-productor/bin/python -I -m unittest discover -s fabrica/productor/tests -p test_06_cache.py -v
.venv-productor/bin/python -I -m unittest discover -s fabrica/productor/tests -p test_07_creditos.py -v
```
Rollback: seleccionar explícitamente toma legacy aprobada como input del manifiesto fixture conservando estado legacy_no_verificado; detener generación y volver adaptador anterior para reproducción, sin borrar v2, sidecars ni diario. Nunca afirmar contexto legacy certificado ni reenviar un intento incierto.

**Fase3 — coordinación/reanudación por escena.** Entrada: fases1–2 y pasos8–18 implementados. Done when: interrupción fixture reanuda solo pendientes, ninguna llamada falsa duplicada, lock activo bloquea4 y resource/hash stale bloquea3 preservando máster anterior. Comandos:
```bash
.venv-productor/bin/python -I -m unittest discover -s fabrica/productor/tests -p test_11_reanudacion.py -v
.venv-productor/bin/python -I -m unittest discover -s fabrica/productor/tests -p test_18_integracion.py -v
.venv-productor/bin/python -I fabrica/productor/aceptar.py --sin-checkpoints
```
Rollback: desactivar productor para fixture y ejecutar herramientas directas compatibles sobre datos sintéticos, seleccionar manifiesto/outputs previos por hash y conservar salidas fallidas en recuperación. Restaurar únicamente rutas de código propias desde checkpoint previo, nunca borrar medios ni resetear árbol.

**Umbral de avance/aborto:** cero llamadas reales de red, cero cambios de formato editorial, cero sobrescrituras de inputs/editoriales/másters aprobados, cero duplicate paid retries. Un caso observado o cualquier Verify rojo aborta fase y bloquea build_ready; constructor preserva evidencia y aplica rollback acotado. Gates de fase salen0 solo si esas invariantes están comprobadas por tests. Producción002, presupuesto, escucha y pilotos humanos están exclusivamente en checklist20.1 posterior; su responsable es Felipe y no bloquean terminación del build técnico. Ninguna fase implica tarea completada al redactar este documento.

#### Abort criteria
Formato editorial cambiado, secreto leído/logueado, gasto sin presupuesto, recurso missing/stale aceptado, duración fuera tolerancia o gate rojo: parar y conservar evidencia. No promover estado por exit0 de browser. Rollback es por rutas propias, preserva dirty ajeno y medios.

#### Data migration
Ninguna migración obligatoria editorial/paquetes. Manifiesto técnico nuevo referencia entradas existentes; legacy no verificado conservado separado de v2. No invalidación masiva ni reescritura de episodio.json. Hash anterior de revisión queda obsoleto, no se borra.

#### Decommission
No retirada en v1 ni tarea bloqueada esperando soak. Responsable Felipe decide tras producir002/003 y ensayar recuperación si la vía legacy puede retirarse; soak sugerido: dos episodios completos sin discrepancia de procedencia/recuperación. Criterio futuro de retirada: inventarios y backups verificados, cero consumidores directos no migrados y aprobación explícita. Hasta entonces ambas rutas permanecen disponibles. No hay fecha ni promesa automática.

## 10. Environment Setup

### Prerequisites
Linux local y HEAD Git brownfield existente. Conservar árbol dirty de Felipe y medios ignorados. Python con venv/stdlib; FFmpeg/ffprobe para pruebas audiovisuales; .venv-analisis para NumPy de herramientas y .venv-guionista para gates previos/Ruff. No instalar durante bootstrap o Verify. Si falta un entorno, diagnóstico debe identificarlo y detener etapa afectada; reparación por instalador existente es acción separada autorizada, no salto silencioso de gate.

### Accounts to create first
Ninguna para build offline. Sesiones de servicios solo antes de producción real posterior.

### Environment variables
| Variable | Requerida por paso | Carga |
|---|---|---|
| Ninguna en gates | Nunca | No leer .env |
| ELEVENLABS_API_KEY/GEMINI_API_KEY existentes | Solo ejecución real posterior | Adaptador actual según instrucción vigente, nunca exportar valor a logs |
| Override ruta browser | Diagnóstico9, opcional | Flag/config explícitos, no acceso browser nuevo |

### Files that must be committed
Solo código/config/tests/docs y manifiestos de dependencias ya versionados sin cambios. Ignorar runtime nuevo y cache técnica antes de crear. No commitear medios, cachés, clones, secretos, entornos ni salidas temporales.

### Bootstrap
Desde raíz, ejecutar dos veces es seguro:
```bash
python3 blueprints/fabrica-audiovisual/workspace/fabrica/herramientas/entornos/preparar_productor.py
```
Configuración emitida también debe quedar versionada sin absorber dirty ajeno: antes de tareas, registrar baseline de hashes/diff de CLAUDE/AGENTS/.gitignore/settings y revisar su diff después de bootstrap. Commit de configuración separado de los18pasos (sin tag de tarea): agregar únicamente archivos nuevos indicados y hunks de suplemento que no existían en baseline. Si raíz ya tenía cambios de Felipe, usar índice temporal por archivo o parche index-only de los hunks del suplemento; nunca `git add CLAUDE.md` completo que absorba cambios ajenos. Inspeccionar `git diff --cached` antes de commit; preservar working tree original. Rutas nuevas explícitas:
```text
.claude/rules/productor-estado.md
.claude/rules/productor-pruebas.md
.claude/rules/productor-medios.md
.claude/skills/construir-productor/SKILL.md
fabrica/productor/ruff.toml
fabrica/productor/fixtures/base.json
fabrica/productor/fixtures/entrada.txt
fabrica/herramientas/entornos/preparar_productor.py
```
CLAUDE.md, AGENTS.md, .gitignore y .claude/settings.json se fusionan y se stagean solo sus hunks propios. Los manifests requirements/package-lock preexistentes nunca se agregan por bootstrap. Este commit registra configuración sin declarar una tarea de aplicación completada; no aparece en el conteo18/checkpoints. En smoke scratch no se crea commit ni repo.

El script fusiona suplementos de CLAUDE/AGENTS con marcador único, preserva claves y listas settings, agrega ignore faltante y copia solo archivos ausentes. Nunca `cp -R` sobre instrucciones raíz. No requiere git init/commit: HEAD existe; no obliga árbol limpio. No reescribe manifests, entornos existentes ni aplicación. Crea .venv-productor sin pip y .pth únicamente del productor. Si CLAUDE fusionado alcanza 200 líneas, parar y compactar solo suplemento preservando reglas preexistentes. La fusión conserva deny existentes: si alguno bloquea un comando, reportar conflicto y no borrarlo.

## 11. Dependencies

### Runtime
No dependencias nuevas ni upgrades. Instalación de los pins existentes pertenece a instaladores/manifiestos ya presentes del repo, nunca workspace ni Verify. Bootstrap crea exclusivamente venv sin pip. Fecha de comprobación externa: 2026-10-21; no se afirma latest.

| Componente/pin existente | Registro/fuente | Estado/procedencia | Installed by |
|---|---|---|---|
| Python 3.13.5 | https://www.python.org/downloads/release/python-3135/ | VERIFIED runtime local y release | Sistema ya existente, no instalar aquí |
| Node v24.20.0 | https://nodejs.org/dist/index.json | VERIFIED runtime local/registro | Sistema ya existente |
| FFmpeg 7.1.5-0+deb13u1 | https://ffmpeg.org/releases/ | Upstream7.1.5 VERIFIED; revisión Debian UNVERIFIED | Sistema existente |
| numpy 2.5.4 | https://pypi.org/pypi/numpy/2.5.4/json | VERIFIED, publicado2026-10-10 | requirements-analisis.txt existente |
| librosa 1.0.0 | https://pypi.org/pypi/librosa/1.0.0/json | VERIFIED, publicado2026-08-11 | requirements-analisis.txt existente |
| faster-whisper 1.2.1 | https://pypi.org/pypi/faster-whisper/1.2.1/json | VERIFIED, publicado2025-10-31 | requirements-whisper.txt existente |
| gsap 3.15.0 | https://registry.npmjs.org/gsap | VERIFIED, publicado2026-04-13 | HyperFrames package-lock.json existente |
| hyperframes 0.8.155 | https://registry.npmjs.org/hyperframes/0.8.155 | UNVERIFIED: endpoint inaccesible; mantener integridad lock, verificar antes de instalación futura | HyperFrames package-lock.json existente |
| pydantic 2.14.1 | https://pypi.org/pypi/pydantic/2.14.1/json | VERIFIED, publicado2026-10-11 | requirements-guionista.txt existente |
| httpx 0.28.1 | https://pypi.org/pypi/httpx/0.28.1/json | VERIFIED, publicado2024-12-06 | requirements-guionista.txt existente |

### Development
| Componente/pin | Fuente | Estado | Installed by |
|---|---|---|---|
| pytest 9.1.1 | https://pypi.org/pypi/pytest/9.1.1/json | VERIFIED, publicado2026-06-19 | requirements-guionista.txt existente |
| ruff 0.17.1 | https://pypi.org/pypi/ruff/0.17.1/json | VERIFIED, publicado2026-10-15 | requirements-guionista.txt existente |
| Resto transitivas | Manifiestos/locks repo | UNVERIFIED externamente; conservar pins | Instaladores existentes, no ejecutados aquí |

### Deliberately not used
Sin servicios, DB, gestor de colas, SDK nuevo, pytest en entorno análisis ni paquetes adicionales. Modelos/cuotas/precios de servicios no son paquetes y no se certifican; preservar config efectiva aprobada. Comprobar existencia no implica compatibilidad: los gates locales la evalúan. Pins antiguos no implican abandono.

## 12. Deployment Strategy

### Hosting
Local. No servicio nuevo, registro ni publicación automática. Distribución es repo actual con herramientas versionadas y medios respaldados por separado.

### Environments
Tests: TemporaryDirectory y proveedores falsos. Producción: episodios reales solo tras checklist; aprobados previos preservados.

### CI/CD
Gate local aceptar.py; CI remoto no requerido porque runtimes/medios privados son locales. Sin descargas automáticas.

### Release and rollback
Checkpoints `av-step-NN-slug` evitan colisión con blueprint guionista. Primero verificar, inspeccionar staged ajeno, agregar solo rutas propias, commit y tag; nunca git add -A/. ni reset --hard. Guardar hashes/copias de rutas dirty propias antes de editar. Rollback por rutas del paso desde tag anterior solo si no pisa trabajo ajeno; archivos nuevos se apartan a recuperación, nunca borrar audios/renders ni outputs aprobados. Primer paso vuelve a baseline registrada, no restaura árbol entero. No ejecutar rollback automático sobre artefactos de Felipe.

### Domain, DNS, TLS
NOT APPLICABLE — sin despliegue web.

## 13. Testing Strategy

### Critical flows to cover E2E
H01 duración/fps/codec por escena/total y conservación del máster; H02 recurso faltante/stale; H03 contexto/config efectiva/cache legacy; H04 preview vs estricto; H05 diario parcial/límites/incierto; H06 relocación/rutas; H07 batch exit0 incompleto. Añadir mezcla corta, silencio, AAC final, locks y reanudación. Tests deben interceptar toda red con socket/urllib falso y verificar cero llamadas reales.

### Test data
Fixture emitida + TemporaryDirectory, wave stdlib para tonos/silencio y FFmpeg color/anullsrc cuando corresponda. Tests del productor importan con .pth; al importar herramientas NumPy usar subprocess de .venv-analisis, no pip ni pytest ausente. Subprocesos deben ser timeout-bounded y fallar por código exacto. No assertions contra mensajes de argparse dependientes de versión. Usar unittest runner que asegura countTestCases()>0, cero skips en aceptar.py; no gates vacíos.

### What is deliberately not tested
Integración usa render sintético de FFmpeg: ni ese gate ni el smoke de adopción certifican HyperFrames/browser reales, rendimiento del render ni composición creativa. Esa validación ocurre con pilotos reales S01/S03 del checklist posterior y su diagnóstico disponible; no ampliar el build con servicios o descargas. No certificar gusto, emoción, identidad por MFCC ni audiencia por LUFS; no pagar servicios para verificar código. Servicios y pilotos reales van en checklist posterior. Baseline guionista conserva sus comandos originales sin alteración.

## 14. Security & Secrets

No abrir .env ni imprimir secretos, cuerpos de error crudos del proveedor o entorno completo. Rutas de inputs canónicas con allowlist por tipo, bloquear traversal y symlinks fuera de raíz; expediente puede referenciar recursos compartidos solo mediante raíz/repositorio permitida y declarada, nunca rutas arbitrarias. Subprocess listas, sin shell=True. Locks y archivos temporales hermanos; os.replace solo tras validación. Muestras/clon y medios fuera de Git; backups opt-in con destino local explícito. No envío externo ni publicación durante build.

## 15. Accessibility

### Baseline requirements
Mantener subtítulos, español legible y niveles de voz inteligibles; QA reporta texto cortado/tamaño/tiempo de lectura con evidencia y umbral configurado. Conservar diseño existente sin proclamar conformidad WCAG no medida.

### WCAG 2.2 additions — the ones most often missed
No UI interactiva nueva; foco/touch targets no aplican a CLI/video. Subtítulos y comprensión visual sí requieren revisión editorial sobre final.

### Verification
Tests de parser QA y cobertura de evidencia; revisión real de subtítulos y escucha AAC en checklist. Un test de layout no demuestra comprensión.

## 16. Observability & Cost

### Instrumentation
run_id/episode_id/escena/etapa/request_hash/estado, tiempos y error code saneado. JSONL durable por intento; separar estimación, consumo observado, cargos adicionales y saldo de cuenta potencialmente ajeno. Hashes de entradas/config/config versión en informe. No texto privado completo ni claves en logs.

### The metrics that matter for this project
Minutos humanos activos, tiempo transcurrido, retrabajo por causa, caracteres/peticiones, nodos reusados, renders repetidos y tamaño banco aprobado. Horas históricas desconocidas quedan null.

### Health check
diagnostico no abre sesiones ni red; disponible por etapa con razón/ruta resuelta. Preflight devuelve bloqueos antes de gasto.

### Cost model
Tarifas/cuotas actuales no certificadas; no convertir caracteres a dinero sin tarifa vigente suministrada y fecha. --estimar muestra caracteres/bloques/vecinos y presupuesto, coste monetario null si desconocido. Costos históricos no son precios actuales. Sin auto-retries pagados de estado incierto. Capacidad semanal solo estimada si hay horas disponibles y reposición medida del 002/003.

## 17. Model Routing

### Routing table
| Uso | Ruta | Regla |
|---|---|---|
| Guion | Motor existente | No cambios ni llamadas en este build |
| Voz | Proveedor/config/clon B aprobados | Petición efectiva versionada, no cambiar modelo por moda |
| Tests | Fake local determinista | Cero red/créditos |
| Recursos visuales | Herramientas actuales | Inspeccionar resultado por trabajo |

### Prompt and context strategy
La ficción organiza y no prueba. Toda frase factual conserva ID fuentes.md. Pausas/puntuación en B no crean hechos ni relleno. Mantener contexto real anterior/siguiente incluso recortando A/B.

### Cost controls
Estimación por petición efectiva y vecindad antes de generación; límites por corrida y diario durable. No regenerar episodio completo para probar emoción.

### Failure handling
Fallo conocido registra estado; respuesta desconocida marca incierto, bloquea repetición y exige conciliación; no fallback de modelo oculto. Config resuelta incluye fallback si se solicita.

### Evaluation
Kit A/B mismo texto/normalización comparable, voz sola y luego acompañamiento; identidad/emoción/naturalidad por Felipe con marcas temporales. MFCC es descriptor acústico, no porcentaje de identidad ni emoción.

## 18. Skills to Use During Build

Leer skills locales vigentes `.claude/skills/direccion-locucion/SKILL.md`, `produccion-audiovisual/SKILL.md`, `revision-audiovisual/SKILL.md`, `episodio/SKILL.md`, `empaque-youtube/SKILL.md` según área. El bundle agrega `construir-productor` local. Registro de Architect consultado; no instalar skills de catálogo ni plugins para este build. Precedencia: instrucciones explícitas del usuario y AGENTS/CLAUDE preservados; conflicto concreto se reporta, nunca se relaja formato editorial.

## 19. Agent Workspace

BROWNFIELD: workspace contiene suplementos completos de área, no reemplazos de reglas raíz. El bootstrap fusiona con marcador y preserva reglas anteriores; nunca copia recursivamente encima de CLAUDE/AGENTS/settings/manifests. Los archivos del bundle y secciones19.x son una sola fuente: usar bytes de archivos listados, no recrearlos de memoria.

### 19.1 `CLAUDE.md`
Fuente literal: `workspace/CLAUDE.md`. Suplemento de comandos y arquitectura; fusión conserva comandos/7 reglas existentes y límite<200 líneas total.

### 19.2 `AGENTS.md`
Fuente literal: `workspace/AGENTS.md`. Misma fusión segura, puntero a CLAUDE raíz y reglas existentes preservadas.

### 19.3 `.claude/settings.json`
Fuente literal: `workspace/.claude/settings.json`; allow exactos para todos Verify/global gates. Fusión por listas, no sobrescribe deny/otros permisos. No wildcard de intérprete/red. Ejecución Git sigue reglas raíz e inspección del índice ajeno.

### 19.4 Project skills — `.claude/skills/<name>/SKILL.md`
Fuente: `workspace/.claude/skills/construir-productor/SKILL.md`. No .claude/commands. No instala nuevas skills externas.

### 19.5 `.claude/rules/*.md`
Tres fuentes emitidas: productor-estado.md, productor-pruebas.md, productor-medios.md; paths frontmatter, cada una<60líneas. Mantener reglas existentes.

### 19.6 Verify-critical config and local infrastructure

| Fuente bajo workspace | Destino/función |
|---|---|
| fabrica/herramientas/entornos/preparar_productor.py | Bootstrap offline/fusión/runtime .pth |
| fabrica/productor/ruff.toml | Ruff explícito, excludes blueprints y venv |
| fabrica/productor/fixtures/base.json | Primer inventario ejecutable |
| fabrica/productor/fixtures/entrada.txt | Bytes sintéticos de entrada |
| .gitignore | Añadir solo líneas faltantes antes de crear venv |

Servicios: ninguno. unittest stdlib no necesita runner config. Discovery explícito en fabrica/productor/tests nunca incluye blueprints; Ruff config también excluye bundle. No config vendorizada para scripts legacy, no requirements duplicados.

#### Resolution convention matrix
| Contexto | Resolución | Prueba |
|---|---|---|
| CLI python -I -m productor | .venv-productor/site-packages/productor.pth apunta a raíz/fabrica/productor | Step1 ayuda y lectura/escritura |
| unittest -I discover | Mismo .pth, imports absolutos productor.* | Todas suites |
| Herramientas NumPy/helpers | Subprocess .venv-analisis/bin/python -I ruta-script + importlib archivo stdlib sin imports internos | Tests focalizados/relocación |
| Guionista | Su pth/venv existente, sin cambios | Gate original |
| Config/env | Flags→config explícita→defaults; no .env en gates | Step9 secreto señuelo |
| Browser opcional | Ruta declarada y diagnóstico, no instalación | Step9/12 fixtures |

#### Cross-artifact value reconciliation
| Valor literal/familia exhaustiva | Fuente única | Cada consumidor comparado | Compared |
|---|---|---|---|
| `18` tasks / `3` epics / `6` bloques por epic | tasks.json contado | §9, tres epics y sus IDs | yes |
| Cada `tasks.json[].checkpoint` completo `av-step-NN-slug` | tasks.json | Cada Checkpoint §9 y epic; aceptar.py paso18 recibe task values | yes |
| `fabrica/productor` | Layout§3 | .pth bootstrap, imports CLI/test y matriz | yes |
| `RAIZ = Path(__file__).resolve().parents[3]` | Literal base.py | Copia epic01 y matriz de loader | yes |
| `.venv-productor` / `.venv-productor/bin/python` | Bootstrap | §10, CLAUDE/AGENTS, settings, tasks y epics | yes |
| `python3 blueprints/fabrica-audiovisual/workspace/fabrica/herramientas/entornos/preparar_productor.py` | §10 Bootstrap | workspace/CLAUDE.md, workspace/AGENTS.md, settings allow comando-específico, preámbulos epics | yes |
| `fabrica/herramientas/entornos/preparar_productor.py` | Workspace real | Bootstrap copia, lista commit configuración §10, tabla19.6 | yes |
| `fabrica/productor/fixtures/base.json` | Workspace archivo real | Contenido input fixture, test01 literal, task01 Verify, §9/§9.1/§19.6 y epic01 | yes |
| `fabrica/productor/fixtures/entrada.txt` | Workspace archivo real | base.json inputs[0], test01, lista commit§10 y tabla19.6 | yes |
| `.cache-productor/preflight-smoke.json` | task01 Verify | §9, §9.1, §19.6 smoke, epic01, settings allow | yes |
| `.venv-productor/`,`.cache-productor/`,`.productor-cache/` | Workspace .gitignore | Bootstrap fusiona antes env, §10 y path smoke | yes |
| `fabrica/productor/ruff.toml` | Archivo workspace | CLAUDE/AGENTS, settings y §20 comandos idénticos | yes |
| `schema_version:1` y fields `inputs/path/sha256/ok` | base.py/fixture | Copia literal epic01 y unittest parse semántico | yes |
| `schema_version:2` y campos request/sidecar | Contratos exactos§5 | Tres epics y tareas06/07 | yes |
| `0/2/3/4` códigos | §5 | Contratos y todos epics; primer literal implementa0/2/3 | yes |
| `productor` entrypoint `-m productor` | Literal __main__.py | Su copia epic01, .pth, CLI/settings/task01 Verify | yes |
| Los cuatro archivos literales `__init__.py`, `__main__.py`, `base.py`, `test_01_base.py` con paths completos | §19.6 código literal | Bloques epic01 y task01.files; contenido completo comparado entre ambas copias | yes |
| Cada cadena `tasks.json[].verify` sin omitir elementos | tasks.json (18 arrays) | Su bloque§9, epic correspondiente, settings allow exacto; todos comandos de fases§9.1 son reutilización de esos Verify | yes |
| `.venv-guionista/bin/python -I -m pytest fabrica/guionista/tests -q` | Gate raíz preservado | §9.1, §20, settings allow y runner futuro aceptar.py | yes |
| `.venv-guionista/bin/ruff check fabrica/guionista` / `.venv-guionista/bin/ruff format --check fabrica/guionista` | Gates raíz preservados | §20, settings allow, aceptar.py futuro | yes |
| `.venv-guionista/bin/ruff check --config fabrica/productor/ruff.toml fabrica/productor/productor fabrica/productor/tests fabrica/productor/aceptar.py` | §20 | Workspace CLAUDE/AGENTS y settings allow | yes |
| `.venv-guionista/bin/ruff format --check --config fabrica/productor/ruff.toml fabrica/productor/productor fabrica/productor/tests fabrica/productor/aceptar.py` | §20 | Workspace CLAUDE/AGENTS y settings allow | yes |
| `.venv-productor/bin/python -I fabrica/productor/aceptar.py --sin-checkpoints` | task18 Verify | §9, fase3§9.1, §20, epic03 y settings allow | yes |
| `.venv-productor/bin/python -I fabrica/productor/aceptar.py --final` | §20 post-checkpoint | Workspace CLAUDE/AGENTS, settings allow y skill construcción | yes |
| `.venv-productor/bin/python -I -m unittest discover -s fabrica/productor/tests -v` | Workspace CLAUDE | Workspace AGENTS/settings, tres epic preámbulos y estrategia13 | yes |

Comparación de familias es exhaustiva sobre los arrays de tareas, no muestra parcial; criterios/Verify se copiaron literalmente al emitir y se releyeron tras correcciones. Valores que solo existen en código futuro se validarán en su tarea, no se declara implementación ya hecha. No puerto/servicio ni artifact de empaquetado. Workspace bootstrap no fabrica aplicación; cada path futuro pertenece a task.files. Settings exactos no se convierten en wildcard de intérprete para subprocess internos.

#### Byte-exact artifact reconciliation
No golden dependiente de runtime. Fixture JSON se parsea semánticamente; hash se calcula de entrada.txt real, no hash adivinado. CLI JSON sort_keys y tests comparan objetos, no mensajes argparse ni locale/fechas. Suplementos se copian desde fuente; no doble versión contradictoria embebida.

#### Literales completos paso1 (implementación futura; NO están copiados en workspace)
Crear exactamente los siguientes cuatro archivos antes de Verify de paso1. No implementar tareas futuras para hacer pasar el smoke.

`fabrica/productor/productor/__init__.py`
```python
"""Coordinación audiovisual local sin dependencias externas."""
```

`fabrica/productor/productor/__main__.py`
```python
"""CLI inicial: preflight offline sobre inventario explícito."""

import argparse
import json

from productor.base import preflight


def main():
    parser = argparse.ArgumentParser(prog="productor")
    commands = parser.add_subparsers(dest="command", required=True)
    command = commands.add_parser("preflight", help="Inventariar inputs explícitos sin red")
    command.add_argument("inventario")
    command.add_argument("--salida", required=True)
    args = parser.parse_args()
    report, code = preflight(args.inventario, args.salida)
    print(json.dumps(report, ensure_ascii=False, sort_keys=True))
    return code


if __name__ == "__main__":
    raise SystemExit(main())
```

`fabrica/productor/productor/base.py`
```python
"""Inventario explícito con hashes y publicación atómica del informe."""

import hashlib
import json
import os
from pathlib import Path
import tempfile

RAIZ = Path(__file__).resolve().parents[3]


def preflight(inventory, output):
    """Leer únicamente inputs declarados seguros; nunca abrir credenciales."""
    inventory = Path(inventory).resolve()
    if not inventory.is_relative_to(RAIZ) or inventory.name.startswith(".env"):
        return {"ok": False, "code": "entrada_invalida"}, 2
    try:
        config = json.loads(inventory.read_text(encoding="utf-8"))
        if config["schema_version"] != 1 or not isinstance(config["inputs"], list):
            raise ValueError("schema")
        entries = []
        for item in config["inputs"]:
            if not isinstance(item, str):
                raise ValueError("ruta")
            path = (RAIZ / item).resolve()
            if not path.is_relative_to(RAIZ) or any(
                part.startswith(".env") for part in path.relative_to(RAIZ).parts
            ):
                raise ValueError("ruta")
            if not path.is_file():
                return {"ok": False, "code": "entrada_faltante", "path": item}, 3
            entries.append({"path": item, "sha256": hashlib.sha256(path.read_bytes()).hexdigest()})
        report = {"schema_version": 1, "ok": True, "inputs": entries}
    except (OSError, ValueError, KeyError, TypeError):
        return {"ok": False, "code": "entrada_invalida"}, 2
    output = Path(output).resolve()
    cache = RAIZ / ".cache-productor"
    temporary_root = Path(tempfile.gettempdir()).resolve()
    local_cache = output.is_relative_to(cache)
    external_temporary = output.is_relative_to(temporary_root) and not output.is_relative_to(RAIZ)
    protected = {inventory, *((RAIZ / entry["path"]).resolve() for entry in entries)}
    if (
        output in protected
        or output.suffix != ".json"
        or not (local_cache or external_temporary)
        or any(part.startswith(".env") for part in output.parts)
    ):
        return {"ok": False, "code": "salida_invalida"}, 2
    temporary = None
    try:
        output.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.NamedTemporaryFile(
            mode="w", encoding="utf-8", dir=output.parent, delete=False, suffix=".tmp"
        ) as handle:
            temporary = Path(handle.name)
            json.dump(report, handle, ensure_ascii=False, sort_keys=True, indent=2)
            handle.write("\n")
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temporary, output)
    except OSError:
        return {"ok": False, "code": "escritura_fallida"}, 3
    finally:
        if temporary is not None:
            try:
                temporary.unlink(missing_ok=True)
            except OSError:
                pass
    return report, 0
```

`fabrica/productor/tests/test_01_base.py`
```python
"""Pruebas iniciales de lectura real y salidas seguras."""

import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from productor import base


class PreflightTest(unittest.TestCase):
    def test_read_write(self):
        inventory = base.RAIZ / "fabrica/productor/fixtures/base.json"
        source = base.RAIZ / "fabrica/productor/fixtures/entrada.txt"
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "informe.json"
            report, code = base.preflight(inventory, output)
            self.assertEqual(code, 0)
            self.assertEqual(report, json.loads(output.read_text()))
            self.assertEqual(report["schema_version"], 1)
            self.assertEqual(
                report["inputs"][0]["sha256"], hashlib.sha256(source.read_bytes()).hexdigest()
            )

    def test_missing_preserves_output(self):
        with tempfile.TemporaryDirectory(dir=base.RAIZ) as directory:
            path = Path(directory)
            inventory = path / "inventory.json"
            inventory.write_text(json.dumps({"schema_version": 1, "inputs": ["missing.fake"]}))
            output = path / "output.json"
            output.write_text("anterior")
            _, code = base.preflight(inventory, output)
            self.assertEqual(code, 3)
            self.assertEqual(output.read_text(), "anterior")

    def test_sensitive_path(self):
        with tempfile.TemporaryDirectory(dir=base.RAIZ) as directory:
            inventory = Path(directory) / "inventory.json"
            for item in (".env", "../fuera"):
                inventory.write_text(json.dumps({"schema_version": 1, "inputs": [item]}))
                _, code = base.preflight(inventory, Path(directory) / "out.json")
                self.assertEqual(code, 2)

    def test_protected_output(self):
        inventory = base.RAIZ / "fabrica/productor/fixtures/base.json"
        targets = [inventory, base.RAIZ / "guion.md"]
        for target in targets:
            before = target.read_bytes() if target.exists() else None
            _, code = base.preflight(inventory, target)
            self.assertEqual(code, 2)
            self.assertEqual(target.read_bytes() if target.exists() else None, before)

    def test_write_failure_preserves_output(self):
        inventory = base.RAIZ / "fabrica/productor/fixtures/base.json"
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "informe.json"
            output.write_text("anterior")
            with patch("productor.base.os.replace", side_effect=OSError("simulado")):
                report, code = base.preflight(inventory, output)
            self.assertEqual(code, 3)
            self.assertEqual(report["code"], "escritura_fallida")
            self.assertEqual(output.read_text(), "anterior")

    def test_usage(self):
        for arguments, expected in ((["--help"], 0), (["--desconocido"], 2)):
            result = subprocess.run(
                [sys.executable, "-I", "-m", "productor", *arguments],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(result.returncode, expected)


if __name__ == "__main__":
    unittest.main()
```

#### Smoke de adopción (solo scratch; no prueba implementación actual)
Desde una copia temporal brownfield que contenga CLAUDE.md/AGENTS.md/.gitignore y este bundle, ejecutar bootstrap dos veces. Después crear los cuatro archivos anteriores y correr:
```bash
.venv-productor/bin/python -I -m productor --help
.venv-productor/bin/python -I -m unittest discover -s fabrica/productor/tests -p test_01_base.py -v
.venv-productor/bin/python -I -m productor preflight fabrica/productor/fixtures/base.json --salida .cache-productor/preflight-smoke.json
```
Son lectura real de fixture y escritura atómica real, no mocks del CLI. Ruff para estos cuatro archivos usa binario existente .venv-guionista y config explícita; en scratch se permite ruta absoluta de ese binario como herramienta de comprobación, sin instalar. El gate normal permanece relativo a raíz.

## 20. Acceptance Gate, Risks & Decision Log

### 20.1 Global acceptance gate
Build listo requiere suites no vacías y cero skips, regresiones focalizadas, ejemplos, integración offline y gates previos. No contar una prueba que reproduce defecto como calidad. Antes del checkpoint18:
```bash
.venv-productor/bin/python -I fabrica/productor/aceptar.py --sin-checkpoints
.venv-guionista/bin/python -I -m pytest fabrica/guionista/tests -q
.venv-guionista/bin/ruff check fabrica/guionista
.venv-guionista/bin/ruff format --check fabrica/guionista
.venv-guionista/bin/ruff check --config fabrica/productor/ruff.toml fabrica/productor/productor fabrica/productor/tests fabrica/productor/aceptar.py
.venv-guionista/bin/ruff format --check --config fabrica/productor/ruff.toml fabrica/productor/productor fabrica/productor/tests fabrica/productor/aceptar.py
```
Después commit/tag18 y marcar done:
```bash
.venv-productor/bin/python -I fabrica/productor/aceptar.py --final
```
aceptar.py verifica cada tag esperado leyendo tasks.json, coincide con contenido de commits de rutas propias y acepta dirty ajeno/estado tasks. --sin-checkpoints solo omite comprobación de tags, no tests. --final exige todos done/tags, por eso jamás se usa como Verify antes del checkpoint propio. --final no publica ni autoaprueba episodios.

#### Post-build launch checklist — humano/servicios reales, fuera de tareas
1. Felipe confirma config efectiva del clon B, saldo/tarifa vigente y presupuesto del pasaje. Estimación offline no consume. Crear A/B del S03 solo tras esta decisión; conservar A aprobada.
2. Escucha ciega voz sola nivel comparable y luego acompañamiento; identidad, emoción perceptible, naturalidad, palabras forzadas y marcas temporales. Si no mejora A, conservarla. No autoaprobar ni usar MFCC como juez.
3. Resolver tiempos reales y revisar pilotos S01 y S03 con comprensión de apuesta/humor/anticlimax. Herramientas/browser/render reales deben estar diagnosticados, cada trabajo con output verificable. Aprobar fichas/pilotos antes de expandir.
4. Producir resto002 selectivamente, controlar gasto y reintentos, revisar texto/mecanismo/imagen/silencio/inteligibilidad del AAC final/subtítulos. Verificar licencias y fuentes; no es cobertura automática de pruebas.
5. Registrar revisión humana por hash y empaque/miniatura/título/descripcion/capítulos. Publicación separada y autorizada. No modificar formatos ni promover estado desde productor.
6. Probar backup/recovery de medios reales con destino autorizado. Medir horas/retrabajo/costos002 y003; solo contar tres másters+revisiones+empaques vigentes antes de estreno. Decidir cadencia semanal por capacidad medida, no por completar software.

### 20.2 Risk register
| Riesgo | Señal | Respuesta |
|---|---|---|
| Infraestructura desplaza002 | Nuevos servicios/alcance | Mantener coordinador pequeño/pilotos |
| Emoción pierde identidad | B cambia voz/acento | Conservar A y clon B |
| Cache regenera todo | Vecindad inesperada | Plan y presupuesto antes de gasto |
| Créditos inciertos | Intento enviado sin resultado | Conciliar; no retry automático |
| Backup solo inventario | No recuperación probada | Recovery en destino vacío |
| Cadencia no cabe | Reposición supera horas | Ajustar alcance/frecuencia |
| Registro inaccesible | HyperFrames no verificado | Lock conservado, verificar antes instalación |

### 20.3 Decision log
2026-10-21: Felipe confirmó arquitectura y pidió blueprint nuevo. Prioridad: voz se parece a él pero falta emoción. Conservar brownfield, formatos, clon B y pins; cero deps nuevas. Excepción de plantilla: tags av-step en lugar step para evitar colisiones; instrucciones brownfield se fusionan, no reemplazan; no git init/commit inicial por HEAD preexistente. Build técnico y lanzamiento creativo son entregas separadas.

### 20.4 What to build next
Ejecutar primera tarea ready tras revisar bundle, manteniendo estado inmediato. No abrir otro proyecto ni ampliar a SaaS. Tras build, checklist real del002 y medición003; otras mejoras requieren evidencia. Nada de este plan certifica aún que el002 esté producido o emocione más.
