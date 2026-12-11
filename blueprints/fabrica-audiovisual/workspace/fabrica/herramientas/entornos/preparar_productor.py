"""Fusiona configuración brownfield y prepara runtime stdlib, offline e idempotente."""

import json
from pathlib import Path
import shutil
import subprocess
import venv


def main():
    source = Path(__file__).resolve().parents[3]
    root = Path.cwd().resolve()
    if not (root / "CLAUDE.md").is_file():
        raise SystemExit("Ejecutar desde raíz brownfield con CLAUDE.md")
    marker = "<!-- fabrica-audiovisual -->"
    for name in ("CLAUDE.md", "AGENTS.md"):
        destination = root / name
        previous = destination.read_text() if destination.exists() else ""
        addition = (source / name).read_text()
        if marker not in previous:
            merged = previous.rstrip() + "\n\n" + marker + "\n" + addition
            if name == "CLAUDE.md" and len(merged.splitlines()) >= 200:
                raise SystemExit(
                    "CLAUDE.md excedería límite: fusionar manualmente preservando reglas"
                )
            destination.write_text(merged)
    ignore = root / ".gitignore"
    prior = ignore.read_text() if ignore.exists() else ""
    for line in (source / ".gitignore").read_text().splitlines():
        if line not in prior.splitlines():
            prior = prior.rstrip() + "\n" + line + "\n"
    ignore.write_text(prior)
    for item in sorted(source.rglob("*")):
        if not item.is_file():
            continue
        relative = item.relative_to(source)
        if str(relative) in {"CLAUDE.md", "AGENTS.md", ".gitignore"}:
            continue
        destination = root / relative
        destination.parent.mkdir(parents=True, exist_ok=True)
        if str(relative) == ".claude/settings.json" and destination.exists():
            current = json.loads(destination.read_text())
            desired = json.loads(item.read_text())
            permissions = current.setdefault("permissions", {})
            allowed = permissions.setdefault("allow", [])
            for entry in desired["permissions"]["allow"]:
                if entry not in allowed:
                    allowed.append(entry)
            destination.write_text(json.dumps(current, indent=2) + "\n")
        elif not destination.exists():
            shutil.copy2(item, destination)
    environment = root / ".venv-productor"
    if not environment.exists():
        venv.EnvBuilder(with_pip=False).create(environment)
    executable = environment / "bin/python"
    result = subprocess.run(
        [str(executable), "-I", "-c", "import sysconfig; print(sysconfig.get_path('purelib'))"],
        check=True,
        capture_output=True,
        text=True,
    )
    site = Path(result.stdout.strip())
    if not site.resolve().is_relative_to(environment.resolve()):
        raise SystemExit("site-packages fuera del entorno productor")
    (site / "productor.pth").write_text(str(root / "fabrica/productor") + "\n")
    print("bootstrap_productor_ok")


if __name__ == "__main__":
    main()
