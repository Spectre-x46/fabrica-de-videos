#!/usr/bin/env python3
"""Lectura honesta de un video publicado: separa distribución, elección y consumo, y dice cuánto se puede concluir.

Uso: python3 -I embudo.py --impresiones N --clics N [--inicios N --siguen-30s N] [--tipo largo|corto]
Calcula intervalos de Wilson al 95 %. Con pocos datos el intervalo es enorme: eso significa «todavía no sabemos».
Las métricas generan hipótesis; no prueban causas. Una caída puede ser aburrimiento, un remate cumplido o un título
que prometía otra cosa. Nunca cambiar una regla del motor por un solo video.
"""
import argparse, math

Z = 1.96


def wilson(exitos, total):
    if total <= 0:
        return None
    p = exitos / total
    d = 1 + Z * Z / total
    c = (p + Z * Z / (2 * total)) / d
    m = Z * math.sqrt(p * (1 - p) / total + Z * Z / (4 * total * total)) / d
    return p, max(0.0, c - m), min(1.0, c + m)


def linea(nombre, exitos, total):
    r = wilson(exitos, total)
    if r is None:
        return f"{nombre}: sin datos"
    p, a, b = r
    aviso = " · demasiado ancho para concluir" if b - a > 0.10 else ""
    return f"{nombre}: {p:.1%} (entre {a:.1%} y {b:.1%}; {exitos}/{total}){aviso}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--impresiones", type=int, default=0); ap.add_argument("--clics", type=int, default=0)
    ap.add_argument("--inicios", type=int, default=0); ap.add_argument("--siguen-30s", type=int, default=0)
    a = ap.parse_args()
    print(f"Distribución: {a.impresiones} impresiones" + (" · YouTube casi no lo ha mostrado: no juzgar la portada" if a.impresiones < 1000 else ""))
    print(linea("Elección (clics/impresiones)", a.clics, a.impresiones))
    print(linea("Consumo inicial (siguen a los 30 s)", a.siguen_30s, a.inicios))


if __name__ == "__main__":
    main()
