#!/usr/bin/env python3
"""Une escenas verificadas y mezcla sin recortar; conserva versiones anteriores.

Uso: python3 -I ensamblar_episodio.py <produccion/> <mezcla.wav> <salida.mp4>
     [--liviano salida-liviana.mp4] [--fps 30] [--perfil perfil.json]
     [--subtitulos subtitulos.srt] [--entrega]
Las duraciones por escena/total y streams se comprueban antes de publicar.
La salida técnica no equivale a aprobación creativa o editorial.
"""

import argparse
import importlib.util
import json
from pathlib import Path
import subprocess
import sys


def cargar_helper():
    ruta = Path(__file__).resolve().parents[1] / "productor/productor/media.py"
    spec = importlib.util.spec_from_file_location("_productor_media", ruta)
    modulo = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = modulo
    spec.loader.exec_module(modulo)
    return modulo


MEDIA = cargar_helper()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("produccion")
    parser.add_argument("mezcla")
    parser.add_argument("salida")
    parser.add_argument("--liviano")
    parser.add_argument("--fps", type=float, default=30)
    parser.add_argument("--perfil")
    parser.add_argument("--subtitulos")
    parser.add_argument("--entrega", action="store_true")
    args = parser.parse_args()
    perfil = json.loads(Path(args.perfil).read_text()) if args.perfil else None
    informe = MEDIA.ensamblar(args.produccion, args.mezcla, args.salida, args.liviano,
                             args.fps, perfil, args.subtitulos, args.entrega)
    print(json.dumps(informe, ensure_ascii=False))


if __name__ == "__main__":
    try:
        main()
    except MEDIA.ErrorMedia as error:
        print(json.dumps(dict(ok=False, code=error.codigo)), file=sys.stderr)
        raise SystemExit(error.salida)
    except (ValueError, KeyError, TypeError):
        print(json.dumps(dict(ok=False, code="entrada_invalida")), file=sys.stderr)
        raise SystemExit(2)
    except (OSError, subprocess.SubprocessError):
        print(json.dumps(dict(ok=False, code="media_o_escritura_fallida")), file=sys.stderr)
        raise SystemExit(3)
