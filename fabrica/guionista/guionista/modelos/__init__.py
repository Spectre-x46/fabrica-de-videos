"""Modelos de datos del guionista: la forma de todo lo que circula entre etapas.

Toda salida de un LLM se valida contra uno de estos modelos antes de usarse.
"""

from pathlib import Path
from typing import Literal, get_args

from pydantic import BaseModel, ConfigDict, Field

Forma = Literal[
    "Error intuitivo",
    "Misterio de evidencias",
    "Caso histórico",
    "Viaje de un objeto/material",
    "Experimento participativo",
    "Cambio de escala/perspectiva",
]
FORMAS: tuple[str, ...] = get_args(Forma)

Criterio = Literal[
    "gancho",
    "tension",
    "giros",
    "personajes",
    "analogias",
    "atmosfera",
    "humor",
    "desenlace",
    "oralidad",
    "originalidad",
]
CRITERIOS: tuple[str, ...] = get_args(Criterio)

Carga = Literal["+", "-"]
Severidad = Literal["error", "aviso"]
Alcance = Literal["frase", "escena", "plan"]
TipoApertura = Literal["escena", "contradiccion", "prueba"]

ID_ESCENA = r"^S\d{2}$"


class Modelo(BaseModel):
    """Base común: ignora claves extra que agregue un LLM y recorta espacios en los textos."""

    model_config = ConfigDict(extra="ignore", str_strip_whitespace=True)


class Afirmacion(Modelo):
    id: str = Field(pattern=r"^[A-Z]\d{2,3}$")
    redaccion: str
    tipo: str
    fuentes: list[str] = []
    escenas: list[str] = []
    estado: str = ""
    es_ficcion: bool = False


class Expediente(Modelo):
    dir: Path
    meta: dict
    brief: str
    afirmaciones: list[Afirmacion]
    narrativa: str

    def ids(self) -> list[str]:
        return [afirmacion.id for afirmacion in self.afirmaciones]

    def por_id(self) -> dict[str, Afirmacion]:
        return {afirmacion.id: afirmacion for afirmacion in self.afirmaciones}


class Personaje(Modelo):
    nombre: str
    rol: str
    deseo: str
    obstaculo: str
    voz: str
    arco: str


class Analogia(Modelo):
    id: str = Field(pattern=r"^AN\d{2}$")
    cotidiano: str
    mecanismo: str
    donde_falla: str


class Hito(Modelo):
    id: str = Field(pattern=r"^H\d{2}$")
    descripcion: str
    afirmaciones: list[str] = []
    precondiciones: list[str] = []
    postcondiciones: list[str] = []


class Atmosfera(Modelo):
    registro: str
    paleta_sensorial: list[str]
    motivos: list[str]
    ritmo: str


class Tono(Modelo):
    humor: str
    prohibido: list[str] = []


class Biblia(Modelo):
    idea_rectora: str
    pregunta: str
    promesa: str
    antes: str
    despues: str
    transferencia: str
    forma: Forma
    conductor: str
    personajes: list[Personaje] = []
    analogias: list[Analogia] = []
    atmosfera: Atmosfera
    tono: Tono
    hitos: list[Hito] = []


class PlanHitos(Modelo):
    hitos: list[Hito] = Field(min_length=1)


class Hilo(Modelo):
    id: str = Field(pattern=r"^T\d{2}$")
    descripcion: str


class Chiste(Modelo):
    id: str = Field(pattern=r"^J\d{2}$")
    preparacion: str
    remate: str


class FichaEscena(Modelo):
    id: str = Field(pattern=ID_ESCENA)
    titulo: str
    pregunta_local: str
    expectativa: str
    resultado: str
    valor_en_juego: str
    carga_inicial: Carga
    carga_final: Carga
    giro: str = Field(min_length=1)
    tension: int = Field(ge=0, le=10)
    analogia: str | None = None
    preparaciones: list[str] = []
    remates: list[str] = []
    hilos_abre: list[str] = []
    hilos_cierra: list[str] = []
    afirmaciones: list[str] = []
    hitos: list[str] = []
    intencion_visual: str
    enlace: str


class Escaleta(Modelo):
    escenas: list[FichaEscena] = Field(min_length=1)
    hilos: list[Hilo] = []
    chistes: list[Chiste] = []


class Apertura(Modelo):
    tipo: TipoApertura
    texto: str
    por_que_engancha: str


class Aperturas(Modelo):
    aperturas: list[Apertura] = Field(min_length=3, max_length=3)


class VariantesEscena(Modelo):
    variantes: list[FichaEscena] = Field(min_length=2, max_length=2)


class EleccionVariante(Modelo):
    escena: str = Field(pattern=ID_ESCENA)
    indice: int = Field(ge=0, le=1)
    justificacion: str


class Seleccion(Modelo):
    apertura: TipoApertura
    justificacion_apertura: str
    elecciones: list[EleccionVariante] = []


class Bloque(Modelo):
    intenciones: list[str] = []
    texto: str = Field(min_length=1)
    afirmaciones: list[str] = []
    pausa: float | None = None


class EscenaGuion(Modelo):
    id: str = Field(pattern=ID_ESCENA)
    titulo: str
    bloques: list[Bloque] = Field(min_length=1)
    intencion: str = ""
    accion_visible: list[str] = []
    recursos: list[str] = []
    sonido: list[str] = []
    anclas: list[tuple[str, str]] = []
    enlace: str = ""

    def ids_afirmaciones(self) -> list[str]:
        vistas: list[str] = []
        for bloque in self.bloques:
            for identificador in bloque.afirmaciones:
                if identificador not in vistas:
                    vistas.append(identificador)
        return vistas

    def narracion(self) -> str:
        return "\n\n".join(bloque.texto for bloque in self.bloques)


class EscenaEscrita(Modelo):
    escena: EscenaGuion
    resumen: str


class Guion(Modelo):
    titulo: str
    pregunta: str = ""
    promesa: str = ""
    antes: str = ""
    despues: str = ""
    transferencia: str = ""
    forma: str = ""
    escenas: list[EscenaGuion] = Field(min_length=1)


class Premisa(Modelo):
    pregunta: str = Field(min_length=1)
    revelacion: str = Field(min_length=1)
    demostracion_visual: str = Field(min_length=1)
    quien_o_que_cambia: str = Field(min_length=1)
    protagonista: str = Field(min_length=1)
    progresion: list[str] = Field(min_length=4, max_length=8)
    titulos: list[str] = Field(min_length=3, max_length=3)
    miniatura: str = Field(min_length=1)
    riesgo: str = Field(min_length=1)


class Premisas(Modelo):
    premisas: list[Premisa] = Field(min_length=1)


class Violacion(Modelo):
    codigo: str = Field(pattern=r"^C\d{2}$")
    severidad: Severidad
    escena: str | None = None
    bloque: int | None = None
    detalle: str
    alcance: Alcance


class Puntaje(Modelo):
    criterio: Criterio
    valor: int = Field(ge=1, le=5)
    cita: str
    justificacion: str


class Rubrica(Modelo):
    puntajes: list[Puntaje] = []


class FraseSinRespaldo(Modelo):
    escena: str = Field(pattern=ID_ESCENA)
    frase: str
    dato_que_falta: str | None = None
    motivo: str


class FrasesSinRespaldo(Modelo):
    frases: list[FraseSinRespaldo] = []


class Diagnostico(Modelo):
    ok: bool


# Los modelos de tensión (cortos, plan del relato y esqueleto) viven en modelos/tension.py y se
# reexportan aquí: se importan siempre desde `guionista.modelos`.
from guionista.modelos.tension import (  # noqa: E402, F401
    Corto,
    Cortos,
    Enlace,
    EsqueletoReferencia,
    Fallida,
    PasoEsqueleto,
    Peldano,
    PlanRelato,
    PreguntaAbierta,
    Relato,
)
