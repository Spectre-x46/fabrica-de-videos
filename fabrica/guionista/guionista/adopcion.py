"""Pasa una versión de `historia/vN/` al expediente, con respaldo de lo que reemplaza.

Es el único módulo que escribe fuera de `historia/`. Comprueba todo antes de escribir nada y nunca
sube el estado del episodio más allá de `guion_en_revision`.
"""

import json
import re
import shutil
from datetime import date
from pathlib import Path

ESTADOS_PERMITIDOS = ("investigacion", "listo_para_borrador", "guion_en_revision")
ESTADO_ADOPTADO = "guion_en_revision"
ARCHIVOS_VERSION = ("guion.md", "guion-lectura.md", "guion-locucion.md")
PATRON_VERSION = re.compile(r"^v\d+$")


class ErrorAdopcion(Exception):
    """La versión no se puede adoptar (exit 2); no se tocó ningún archivo."""


def _respaldo(destino: Path, hoy: date) -> Path:
    base = f"{destino.stem}.anterior-{hoy.isoformat()}"
    candidato = destino.with_name(f"{base}{destino.suffix}")
    n = 2
    while candidato.exists():
        candidato = destino.with_name(f"{base}-{n}{destino.suffix}")
        n += 1
    return candidato


def adoptar(
    dir_episodio: Path, version: str, *, forzar: bool = False, hoy: date | None = None
) -> list[str]:
    carpeta = Path(dir_episodio)
    hoy = hoy or date.today()

    # 1. Todo se comprueba antes de escribir.
    if not PATRON_VERSION.match(version):
        raise ErrorAdopcion(f"versión inválida: {version} (se espera v1, v2…)")
    origen = carpeta / "historia" / version
    faltan = [n for n in ARCHIVOS_VERSION if not (origen / n).is_file()]
    if faltan:
        raise ErrorAdopcion(f"a historia/{version}/ le faltan: {', '.join(faltan)}")
    ruta_meta = carpeta / "episodio.json"
    try:
        texto_meta = ruta_meta.read_text(encoding="utf-8")
        meta = json.loads(texto_meta)
    except (OSError, json.JSONDecodeError) as error:
        raise ErrorAdopcion(f"no se pudo leer {ruta_meta}: {error}") from error
    if not isinstance(meta, dict):
        raise ErrorAdopcion(f"{ruta_meta} debe contener un objeto JSON")
    estado = meta.get("estado")
    if estado not in ESTADOS_PERMITIDOS and not forzar:
        raise ErrorAdopcion(
            f"el episodio está en estado {estado!r}; solo se adopta desde "
            f"{', '.join(ESTADOS_PERMITIDOS)} (o con --forzar)"
        )

    # 2. y 3. Respaldo de cada destino existente y copia de la versión nueva.
    destinos = {
        "guion.md": carpeta / str(meta.get("guion") or "guion.md"),
        "guion-lectura.md": carpeta / str(meta.get("guion_lectura") or "guion-lectura.md"),
        "guion-locucion.md": carpeta / "locucion" / "guion-locucion.md",
    }
    acciones: list[str] = []
    for nombre, destino in destinos.items():
        destino.parent.mkdir(parents=True, exist_ok=True)
        if destino.exists():
            respaldo = _respaldo(destino, hoy)
            shutil.copy2(destino, respaldo)
            acciones.append(f"respaldo: {respaldo.relative_to(carpeta)}")
        shutil.copyfile(origen / nombre, destino)
        acciones.append(f"copiado: historia/{version}/{nombre} → {destino.relative_to(carpeta)}")

    # 4. episodio.json: solo tres claves; las demás conservan valor y posición.
    meta["version_guion"] = f"guionista-{version}"
    meta["fecha_guion"] = hoy.isoformat()
    meta["estado"] = ESTADO_ADOPTADO
    nuevo = json.dumps(meta, ensure_ascii=False, indent=1)
    if texto_meta.endswith("\n"):
        nuevo += "\n"
    ruta_meta.write_text(nuevo, encoding="utf-8")
    acciones.append(f"episodio.json: estado {ESTADO_ADOPTADO}")
    return acciones
