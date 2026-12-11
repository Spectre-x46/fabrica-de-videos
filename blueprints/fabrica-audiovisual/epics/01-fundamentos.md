# Epic 01: fundamentos

> Coordinación audiovisual brownfield; seis tareas ejecutables offline.

| Campo | Valor |
|---|---|
| Epic id | `01-fundamentos` |
| Tasks | `E1-T1` … `E1-T6` |
| Depends on | Nada: empezar aquí |
| Unlocks | 02-control |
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

### `E1-T1` — Arrancar productor y registrar procedencia

**Depends on:** nothing · **Priority:** p0

Copiar los cuatro literales de §19.6. El preflight inicial lee el inventario declarado, calcula SHA256 y publica informe JSON atómico. Capturar hashes del código/editoriales explícitamente seleccionados del 001 y 002 sin tocar sus archivos. La fixture permite verificar lectura y escritura hoy, sin medios.

**Files**
- `fabrica/productor/productor/__init__.py`
- `fabrica/productor/productor/__main__.py`
- `fabrica/productor/productor/base.py`
- `fabrica/productor/tests/test_01_base.py`

**Acceptance**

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

### `E1-T2` — Agregar diagnóstico y contrato CLI

**Depends on:** E1-T1 · **Priority:** p0

Agregar diagnostico y preflight --modo preview|produccion. Diagnóstico usa shutil.which/versiones locales y manifiestos existentes, sin red ni credenciales; declara análisis, Whisper y browser opcionales por etapa. Declarar y congelar superficie CLI en CONTRATO.md con tests que comparan comandos argparse. El preflight real agrega editorial, inputs y estados; no necesita audio para ayuda/diagnóstico.

**Files**
- `fabrica/productor/productor/preflight.py`
- `fabrica/productor/productor/__main__.py`
- `fabrica/productor/tests/test_02_preflight.py`
- `fabrica/productor/CONTRATO.md`

**Acceptance**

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

### `E1-T3` — Rechazar recursos ausentes y obsoletos

**Depends on:** E1-T2 · **Priority:** p0

Validar recursos publicados, rutas canónicas y colisiones antes de copiar. Construir en directorio temporal hermano y sustituir el proyecto solo al finalizar; conservar versión anterior mediante rename de respaldo. No mezclar recurso obsoleto del destino. Fixtures temporales simulan componentes y GSAP; no depender de instalación web en este gate.

**Files**
- `fabrica/herramientas/armar_escena.py`
- `fabrica/productor/productor/recursos.py`
- `fabrica/productor/tests/test_03_recursos.py`

**Acceptance**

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

### `E1-T4` — Separar anclas medidas y preview

**Depends on:** E1-T3 · **Priority:** p0

Agregar --modo preview|produccion; producción exige anclas medidas y rechaza interpoladas, preview las identifica como estimadas. Default producción en ruta final y flag explícito preview en trabajo; invocaciones antiguas válidas con tiempos medidos siguen funcionando. Excepción manual requiere id, tiempo finito, motivo, autor y hashes de voz/transcripción, en archivo técnico separado. Validar arrays vacíos y límites ordenados.

**Files**
- `fabrica/herramientas/anclas.py`
- `fabrica/herramientas/armar_escena.py`
- `fabrica/productor/productor/anclas.py`
- `fabrica/productor/tests/test_04_anclas.py`

**Acceptance**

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

### `E1-T5` — Validar ensamblado antes de publicar

**Depends on:** E1-T4 · **Priority:** p0

Leer ffprobe JSON por stream: fps racional, codec/profile/pix_fmt, resolución, color_primaries/color_transfer/color_space/range, sample rate/channels y duración. Perfil esperado configurable por episodio; valor de color ausente se informa desconocido, no se inventa BT709. Subtítulos: archivo externo vigente con hash y alcance temporal, o estado explícito sin_subtitulos que bloquea entrega final hasta revisión humana; no incrustar silenciosamente. Comparar cada escena contra intervalos cuantizados, suma contra mezcla y máster final. Tolerancia temporal máxima dos cuadros al fps declarado; rechazar fps distinto o formatos incompatibles. Quitar -shortest como remedio; ffmpeg escribe temporal hermano con extensión .mp4, validar y os.replace. Salida liviana también atómica.

**Files**
- `fabrica/herramientas/ensamblar_episodio.py`
- `fabrica/productor/productor/media.py`
- `fabrica/productor/tests/test_05_ensamblado.py`

**Acceptance**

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

### `E1-T6` — Versionar petición efectiva de voz

**Depends on:** E1-T5 · **Priority:** p0

Extraer resolución pura de la petición efectiva del adaptador existente: proveedor, endpoint/versionado, modelo resuelto incluido fallback, voice_id clon B, texto transformado enviado, previous_text/next_text, etiquetas y parámetros efectivos con procedencia. Clave SHA256 de JSON canónico schema=2. Separar procesamiento local (tempo/ganancia/pausas/recorte) con hash propio. Si ElevenLabs responde400 y se reenvía sin previous_text/next_text, registrar intento y petición realmente enviada como contexto_degradado, con clave distinta; jamás guardar audio degradado bajo clave contextual original. Cache v2 y sidecar por toma; legado queda inventariado sin presumir contexto ni borrar o migrar masivamente.

**Files**
- `fabrica/herramientas/voz_dirigida.py`
- `fabrica/productor/productor/voz_peticion.py`
- `fabrica/productor/tests/test_06_cache.py`

**Acceptance**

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

## Complete literals for E1-T1

Emitir los cuatro archivos siguientes como primera implementación; config/fixtures vienen del bootstrap, no se implementan de nuevo.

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
