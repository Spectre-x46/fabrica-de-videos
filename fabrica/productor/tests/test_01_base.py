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
    def setUp(self):
        for target in (
            "socket.create_connection",
            "socket.socket.connect",
            "urllib.request.urlopen",
        ):
            self.enterContext(patch(target, side_effect=AssertionError("red_prohibida_en_pruebas")))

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

    def test_invalid_schema_preserves_output(self):
        invalid = [
            {"schema_version": True, "inputs": []},
            {"schema_version": 1.0, "inputs": []},
            {"schema_version": 2, "inputs": []},
            {"schema_version": 1, "inputs": [], "desconocido": True},
            {"schema_version": 1, "inputs": [], "metadata": []},
            {"schema_version": 1, "inputs": "entrada.txt"},
            [],
            None,
        ]
        with tempfile.TemporaryDirectory(dir=base.RAIZ) as directory:
            inventory = Path(directory) / "inventory.json"
            output = Path(directory) / "output.json"
            output.write_text("anterior")
            for config in invalid:
                with self.subTest(config=config):
                    inventory.write_text(json.dumps(config))
                    _, code = base.preflight(inventory, output)
                    self.assertEqual(code, 2)
                    self.assertEqual(output.read_text(), "anterior")

    def test_invalid_input_not_read(self):
        invalid = [
            ".env",
            "../fuera",
            "fabrica/../CLAUDE.md",
            str(base.RAIZ / "CLAUDE.md"),
            "",
        ]
        with tempfile.TemporaryDirectory(dir=base.RAIZ) as directory:
            inventory = Path(directory) / "inventory.json"
            for item in invalid:
                with self.subTest(item=item):
                    inventory.write_text(json.dumps({"schema_version": 1, "inputs": [item]}))
                    with patch("pathlib.Path.read_bytes", side_effect=AssertionError("no_leer")):
                        _, code = base.preflight(inventory, Path(directory) / "out.json")
                    self.assertEqual(code, 2)

    def test_json_input_cannot_be_output(self):
        cache = base.RAIZ / ".cache-productor"
        cache.mkdir(exist_ok=True)
        with tempfile.TemporaryDirectory(dir=cache) as directory:
            source = Path(directory) / "entrada.json"
            source.write_text('{"conservar": true}')
            inventory = Path(directory) / "inventory.json"
            inventory.write_text(
                json.dumps({"schema_version": 1, "inputs": [str(source.relative_to(base.RAIZ))]})
            )
            _, code = base.preflight(inventory, source)
            self.assertEqual(code, 2)
            self.assertEqual(source.read_text(), '{"conservar": true}')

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
