"""Chequeos de tensión del largo (C30-C36): estructura verificable, no gusto.

Base (06-11-2026, ep. 004): el largo v3 pasó todos los chequeos y Felipe notó que no deja
pegado: sus casos se encadenaban con «y además». Evidencia y oficio en
`investigacion-fabrica-videos/04-narrativa/tension-en-largos-2026-11-06.md`:
- preguntas que se abren y cierran por escena (grafo `raises`/`resolves`, arXiv 2610.21468,
  71 lectores) y preguntas entre tramos (Szpunar 2013);
- escalera de intentos fallidos que se profundizan (Xie y Riedl 2024; Sanderson);
- «pero / por eso» entre momentos, nunca «y entonces» (Parker y Stone);
- causa y consecuencia se recuerdan, los callejones sin salida no (Trabasso);
- tras la respuesta, ningún dato nuevo y un solo final (Fredrickson y Kahneman 1993).
Ningún chequeo predice la curiosidad: solo impiden errores que se sabe que la matan.
"""

from guionista.chequeos.cortos import CONTEXTO_INICIAL, _aparece, _oraciones, _palabras
from guionista.modelos import Relato, Violacion

POS_PRIMER_PELDANO = 0.4
ORACIONES_APERTURA = 3
NGRAMA = 5


def _v(codigo: str, severidad: str, escena: str | None, detalle: str) -> Violacion:
    return Violacion(
        codigo=codigo, severidad=severidad, escena=escena, detalle=detalle, alcance="plan"
    )


def c30_preguntas(relato: Relato) -> list[Violacion]:
    """Cada pregunta se abre en una escena y la cierra otra posterior; nunca queda un vacío."""
    orden = [e.id for e in relato.guion.escenas]
    pos = {s: i for i, s in enumerate(orden)}
    resultado: list[Violacion] = []
    validas = []
    for p in relato.plan.preguntas:
        if p.abre not in pos or p.cierra not in pos:
            resultado.append(_v("C30", "error", p.abre, f"{p.id} usa una escena que no existe"))
        elif pos[p.cierra] <= pos[p.abre]:
            resultado.append(
                _v("C30", "error", p.abre, f"{p.id} se cierra en {p.cierra}, no después de abrirse")
            )
        else:
            validas.append((pos[p.abre], pos[p.cierra]))
    for i, escena in enumerate(orden[:-1]):
        if not any(a <= i < c for a, c in validas):
            resultado.append(
                _v(
                    "C30",
                    "aviso",
                    escena,
                    "termina sin ninguna pregunta pendiente: ahí se puede ir",
                )
            )
    return resultado


def c31_enlaces(relato: Relato, ids: set[str] | None = None) -> list[Violacion]:
    """De una escena a la siguiente se pasa por «pero» o «por eso», con el hecho que lo provoca."""
    escenas = relato.guion.escenas
    por_destino = {e.hacia: e for e in relato.plan.enlaces}
    resultado: list[Violacion] = []
    for anterior, escena in zip(escenas, escenas[1:], strict=False):
        enlace = por_destino.get(escena.id)
        if enlace is None:
            resultado.append(_v("C31", "aviso", escena.id, "no declara por qué viene esta escena"))
        elif enlace.tipo == "y_ademas":
            resultado.append(
                _v("C31", "error", escena.id, "llega por «y además»: la anterior no la provoca")
            )
        elif enlace.hecho is None or (ids is not None and enlace.hecho not in ids):
            resultado.append(
                _v(
                    "C31",
                    "aviso",
                    escena.id,
                    f"«{enlace.tipo}» sin un hecho válido que lo provoque",
                )
            )
        elif enlace.hecho not in {*anterior.ids_afirmaciones(), *escena.ids_afirmaciones()}:
            resultado.append(
                _v(
                    "C31",
                    "aviso",
                    escena.id,
                    f"el enlace se apoya en {enlace.hecho}, que no se dice",
                )
            )
    return resultado


def c32_escalera(relato: Relato, ids: set[str] | None = None) -> list[Violacion]:
    """Los intentos fallidos van en escenas distintas, en orden, y todos antes de la respuesta."""
    escenas = relato.guion.escenas
    pos = {e.id: i for i, e in enumerate(escenas)}
    plan = relato.plan
    resultado: list[Violacion] = []
    previa = -1
    for p in plan.escalera:
        if p.escena not in pos:
            resultado.append(
                _v("C32", "error", p.escena, "el intento cae en una escena que no existe")
            )
            continue
        if ids is not None and p.hecho not in ids:
            resultado.append(
                _v("C32", "error", p.escena, f"el intento cae por {p.hecho}, que no existe")
            )
        elif p.hecho not in escenas[pos[p.escena]].ids_afirmaciones():
            resultado.append(_v("C32", "aviso", p.escena, f"tumba un intento sin citar {p.hecho}"))
        if pos[p.escena] <= previa:
            resultado.append(
                _v(
                    "C32",
                    "error",
                    p.escena,
                    "dos intentos en la misma escena o fuera de orden: es lista",
                )
            )
        if plan.escena_respuesta in pos and pos[p.escena] >= pos[plan.escena_respuesta]:
            resultado.append(
                _v("C32", "error", p.escena, "un intento fallido después de la respuesta")
            )
        previa = max(previa, pos[p.escena])
    palabras_antes, total = _inicios(relato)
    primero = plan.escalera[0].escena
    if primero in palabras_antes and palabras_antes[primero] > total * POS_PRIMER_PELDANO:
        resultado.append(
            _v("C32", "aviso", primero, "el primer intento fallido llega pasado el 40 %")
        )
    return resultado


def _inicios(relato: Relato) -> tuple[dict[str, int], int]:
    inicios, acumulado = {}, 0
    for e in relato.guion.escenas:
        inicios[e.id] = acumulado
        acumulado += len(_palabras(e.narracion()))
    return inicios, max(1, acumulado)


def c33_respuesta(relato: Relato) -> list[Violacion]:
    """La respuesta no se filtra antes de su escena, y su escena la dice."""
    plan = relato.plan
    ids = [e.id for e in relato.guion.escenas]
    if plan.escena_respuesta not in ids:
        return [_v("C33", "error", plan.escena_respuesta, "la escena de la respuesta no existe")]
    i = ids.index(plan.escena_respuesta)
    antes = _palabras(" ".join(e.narracion() for e in relato.guion.escenas[:i]))
    propia = _palabras(relato.guion.escenas[i].narracion())
    resultado = []
    filtrados = [t for t in plan.terminos_respuesta if _aparece(t, antes) is not None]
    if filtrados:
        resultado.append(
            _v(
                "C33",
                "error",
                plan.escena_respuesta,
                f"la respuesta se dice antes: {', '.join(filtrados)}",
            )
        )
    if not any(_aparece(t, propia) is not None for t in plan.terminos_respuesta):
        resultado.append(
            _v("C33", "error", plan.escena_respuesta, "la escena de la respuesta no la dice")
        )
    return resultado


def c34_tras_respuesta(relato: Relato) -> list[Violacion]:
    """Tras la respuesta, un dato nuevo solo si cierra una pregunta; el cierre no trae datos."""
    escenas = relato.guion.escenas
    ids = [e.id for e in escenas]
    if relato.plan.escena_respuesta not in ids:
        return []
    i = ids.index(relato.plan.escena_respuesta)
    vistos = {a for e in escenas[: i + 1] for a in e.ids_afirmaciones()}
    cierran = {p.cierra for p in relato.plan.preguntas}
    resultado = []
    for e in escenas[i + 1 :]:
        nuevos = [a for a in e.ids_afirmaciones() if a not in vistos]
        if nuevos and e.id not in cierran:
            detalle = "datos nuevos tras la respuesta sin cerrar ninguna pregunta (vuelve clase)"
            resultado.append(_v("C34", "aviso", e.id, f"{detalle}: {', '.join(nuevos)}"))
        vistos.update(e.ids_afirmaciones())
    ultima = escenas[-1]
    antes = {a for e in escenas[:-1] for a in e.ids_afirmaciones()}
    antes.update(a for b in ultima.bloques[:-1] for a in b.afirmaciones)
    nuevos = [a for a in ultima.bloques[-1].afirmaciones if a not in antes]
    if nuevos and len(escenas) - 1 > i:
        detalle = f"el cierre trae datos nuevos (segundo final): {', '.join(nuevos)}"
        resultado.append(_v("C34", "aviso", ultima.id, detalle))
    return resultado


def c35_repeticion(relato: Relato) -> list[Violacion]:
    """Ningún trozo de cinco palabras se repite entre escenas (salvo el inicio en el final)."""
    escenas = relato.guion.escenas
    vistos: dict[tuple[str, ...], str] = {}
    resultado = []
    for k, e in enumerate(escenas):
        p = _palabras(e.narracion())
        for j in range(len(p) - NGRAMA + 1):
            g = tuple(p[j : j + NGRAMA])
            origen = vistos.get(g)
            if (
                origen
                and origen != e.id
                and not (k == len(escenas) - 1 and origen == escenas[0].id)
            ):
                resultado.append(_v("C35", "aviso", e.id, f"repite «{' '.join(g)}» de {origen}"))
                break
            vistos.setdefault(g, e.id)
    return resultado


def c36_contexto(relato: Relato) -> list[Violacion]:
    """Las primeras oraciones no abren con fecha o lugar: primero el choque, después el contexto."""
    texto = " ".join(e.narracion() for e in relato.guion.escenas)
    for o in _oraciones(texto)[:ORACIONES_APERTURA]:
        if CONTEXTO_INICIAL.search(" ".join(_palabras(o)[:10])):
            return [
                _v("C36", "aviso", relato.guion.escenas[0].id, f"contexto en la apertura: «{o}»")
            ]
    return []


def chequear_relato(relato: Relato, ids: set[str] | None = None) -> list[Violacion]:
    return [
        *c30_preguntas(relato),
        *c31_enlaces(relato, ids),
        *c32_escalera(relato, ids),
        *c33_respuesta(relato),
        *c34_tras_respuesta(relato),
        *c35_repeticion(relato),
        *c36_contexto(relato),
    ]
