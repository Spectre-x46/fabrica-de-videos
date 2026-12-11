"""Inventario explícito con hashes y publicación atómica del informe."""

import hashlib
import json
import os
from pathlib import Path
import tempfile

RAIZ = Path(__file__).resolve().parents[3]


def preflight(inventory, output):
    """Leer únicamente inputs declarados seguros; nunca abrir credenciales."""
    try:
        inventory = Path(inventory).resolve()
        if not inventory.is_relative_to(RAIZ) or any(
            part.startswith(".env") for part in inventory.relative_to(RAIZ).parts
        ):
            raise ValueError("ruta")
        config = json.loads(inventory.read_text(encoding="utf-8"))
        if (
            not isinstance(config, dict)
            or set(config) - {"schema_version", "inputs", "metadata"}
            or type(config.get("schema_version")) is not int
            or config["schema_version"] != 1
            or not isinstance(config.get("inputs"), list)
            or ("metadata" in config and not isinstance(config["metadata"], dict))
        ):
            raise ValueError("schema")
        entries = []
        for item in config["inputs"]:
            if (
                not isinstance(item, str)
                or not item.strip()
                or Path(item).is_absolute()
                or ".." in Path(item).parts
                or any(part.startswith(".env") for part in Path(item).parts)
            ):
                raise ValueError("ruta")
            path = (RAIZ / item).resolve()
            if not path.is_relative_to(RAIZ) or any(
                part.startswith(".env") for part in path.relative_to(RAIZ).parts
            ):
                raise ValueError("ruta")
            if not path.is_file():
                return {"ok": False, "code": "entrada_faltante", "path": item}, 3
            with path.open("rb") as entrada:
                digest = hashlib.file_digest(entrada, "sha256").hexdigest()
            entries.append({"path": item, "sha256": digest})
        report = {"schema_version": 1, "ok": True, "inputs": entries}
    except (OSError, ValueError, KeyError, TypeError):
        return {"ok": False, "code": "entrada_invalida"}, 2
    try:
        output = Path(output).resolve()
    except (OSError, ValueError, TypeError):
        return {"ok": False, "code": "salida_invalida"}, 2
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
