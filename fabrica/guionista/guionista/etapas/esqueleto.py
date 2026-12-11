"""Etapa `esqueleto`: la forma de un video de referencia, sin sus hechos (`relato --referencia`).

Viene del curso System Academy: «misma estructura, sin copiar» (09-11-2026). La transcripción
entra SOLO al prompt `esqueleto`; el escritor del relato recibe el esqueleto ya abstraído
(pasos, proporciones, recursos y cierre, sin el título de la referencia), así no puede copiar
frases ni hechos ajenos. Los hechos siguen saliendo solo de `fuentes.md`.
"""

from pathlib import Path

from guionista.chequeos import tabla_markdown
from guionista.chequeos.esqueleto import c37_fugas
from guionista.expediente import ErrorExpediente
from guionista.llm import ErrorDefinitivo
from guionista.llm.estructurado import Gateway
from guionista.modelos import EsqueletoReferencia
from guionista.plantillas import cargar_plantilla, esquema_de

AVISO_FUGAS = (
    "\n\nTu esqueleto anterior arrastra nombres o frases de la referencia (C37):\n{tabla}\n"
    "Reescribe esos pasos en abstracto, por lo que hacen con el espectador."
)


def leer_referencia(ruta: Path) -> str:
    """Texto de la transcripción; error de entrada (exit 2) si no existe o está vacía."""
    if not ruta.is_file():
        raise ErrorExpediente(f"no existe la referencia {ruta}")
    texto = ruta.read_text(encoding="utf-8").strip()
    if not texto:
        raise ErrorExpediente(f"la referencia {ruta} está vacía")
    return texto


def extraer_esqueleto(gateway: Gateway, transcripcion: str) -> EsqueletoReferencia:
    """Pide el esqueleto; si C37 ve fugas, pide una corrección y, si persisten, falla."""
    plantilla = cargar_plantilla("esqueleto")
    sistema, mensaje = plantilla.render(
        transcripcion=transcripcion, esquema=esquema_de(EsqueletoReferencia)
    )
    esqueleto = gateway.pedir("esqueleto", EsqueletoReferencia, sistema, mensaje, plantilla.version)
    fugas = c37_fugas(esqueleto, transcripcion)
    if not fugas:
        return esqueleto
    mensaje += AVISO_FUGAS.format(tabla=tabla_markdown(fugas))
    esqueleto = gateway.pedir("esqueleto", EsqueletoReferencia, sistema, mensaje, plantilla.version)
    fugas = c37_fugas(esqueleto, transcripcion)
    if fugas:
        raise ErrorDefinitivo(
            "esqueleto: sigue copiando la referencia tras una corrección: "
            + "; ".join(v.detalle for v in fugas)
        )
    return esqueleto


def formatear_esqueleto(esqueleto: EsqueletoReferencia) -> str:
    """Lo que ve el escritor: pasos, recursos y cierre; nunca el título de la referencia."""
    lineas = [
        f"{p.orden}. [{round(p.inicio * 100)} %] {p.funcion} — {p.que_hace}"
        for p in esqueleto.pasos
    ]
    if esqueleto.recursos:
        lineas += ["", "Recursos que repite:", *(f"- {r}" for r in esqueleto.recursos)]
    lineas += ["", f"Cómo cierra: {esqueleto.cierre}"]
    return "\n".join(lineas)


def bloques_forma(esqueleto: EsqueletoReferencia | None) -> tuple[str, str]:
    """Reglas (sistema) y esqueleto (mensaje) para el prompt del relato; vacíos sin referencia."""
    if esqueleto is None:
        return "", ""
    reglas, bloque = cargar_plantilla("relato-forma").render(
        esqueleto=formatear_esqueleto(esqueleto)
    )
    return f"\n\n{reglas}", f"\n\n{bloque}"
