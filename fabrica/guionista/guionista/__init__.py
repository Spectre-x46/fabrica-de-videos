"""Guionista: motor de ingeniería narrativa de la fábrica de videos."""

from pathlib import Path

__version__ = "0.1.0"

# Raíz del repo, derivada de este archivo (<raíz>/fabrica/guionista/guionista/__init__.py).
# El guionista nunca usa rutas absolutas fijas.
RAIZ_REPO = Path(__file__).resolve().parents[3]
RUTA_CONFIG = RAIZ_REPO / "fabrica" / "guionista" / "guionista.toml"
RUTA_NARRATIVA = RAIZ_REPO / ".claude" / "skills" / "episodio" / "references" / "narrativa.md"
RUTA_VOZ_DIRIGIDA = RAIZ_REPO / "fabrica" / "herramientas" / "voz_dirigida.py"
