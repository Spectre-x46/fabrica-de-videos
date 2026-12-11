# Contrato CLI del productor — versión 1

Comandos desde la raíz con `.venv-productor/bin/python -I -m productor`.
La superficie de comandos y opciones se conserva aditivamente durante el blueprint.
Las capacidades aún no construidas devuelven código 3 `capacidad_no_construida`.
Ayuda/diagnóstico/inventario no requieren cuentas, claves ni modelos de voz.

Códigos: 0 éxito; 2 uso, schema o ruta inválida; 3 entrada ausente/bloqueo/fallo técnico;
4 lock activo o intento de resultado incierto. JSON en stdout, mensajes de uso en stderr.
Preflight acepta inventario `{schema_version:1,inputs:[ruta relativa],metadata?:objeto}`.
Emite `{schema_version:1,ok:true,inputs:[{path,sha256}]}`; ante fallo preserva salida anterior.
`--modo produccion` agrega etapa y bloqueos al diagnóstico de entrada faltante.
Diagnóstico devuelve `capabilities` con stage/name/available/reason/path y `manifest_hashes`.
No interpreta disponibilidad parcial como éxito de render ni aprueba episodios.

Contrato exacto de flags (incluye ayuda estándar y operaciones anidadas):

```json
{
  "productor": [
    "--help",
    "-h"
  ],
  "preflight": [
    "--help",
    "--json",
    "--modo",
    "--salida",
    "-h"
  ],
  "diagnostico": [
    "--help",
    "--json",
    "-h"
  ],
  "plan": [
    "--escena",
    "--help",
    "--json",
    "-h"
  ],
  "ejecutar": [
    "--escena",
    "--help",
    "--json",
    "--max-caracteres",
    "--max-peticiones",
    "--offline",
    "--presupuesto",
    "--real",
    "-h"
  ],
  "reanudar": [
    "--help",
    "--json",
    "--offline",
    "--run-id",
    "-h"
  ],
  "qa-visual": [
    "--help",
    "--informe",
    "--json",
    "--modo",
    "-h"
  ],
  "preparar-ab": [
    "--help",
    "--json",
    "--pasaje",
    "--referencia",
    "--salida",
    "--semilla",
    "-h"
  ],
  "respaldo": [
    "--destino",
    "--help",
    "--inventario",
    "--json",
    "-h"
  ],
  "reconciliar": [
    "--attempt-id",
    "--help",
    "--json",
    "--resultado",
    "-h"
  ],
  "liberar-lock": [
    "--help",
    "--json",
    "--run-id",
    "-h"
  ],
  "comparar": [
    "--actual",
    "--base",
    "--help",
    "--json",
    "--salida",
    "-h"
  ],
  "recuperar": [
    "--destino",
    "--help",
    "--inventario",
    "--json",
    "-h"
  ],
  "operacion": [
    "--help",
    "-h"
  ],
  "operacion registrar": [
    "--help",
    "--json",
    "--registro",
    "--sesion",
    "-h"
  ],
  "operacion informe": [
    "--help",
    "--horas-disponibles",
    "--json",
    "--manifiestos",
    "--registro",
    "-h"
  ]
}
```
