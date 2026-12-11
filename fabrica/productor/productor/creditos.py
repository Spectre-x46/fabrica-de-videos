"""Diario durable por intento y límites locales, sin inferir cargos de cuenta."""

from datetime import datetime, timezone
import json
import math
import os
from pathlib import Path
import re
import urllib.error
import uuid


class ErrorDiario(ValueError):
    def __init__(self, codigo, salida=3):
        super().__init__(codigo)
        self.codigo, self.salida = codigo, salida


class Diario:
    def __init__(self, ruta, max_caracteres=None, max_peticiones=None, run_id=None, proyecto=None):
        self.ruta = Path(ruta).resolve()
        if self.ruta.suffix != ".jsonl" or any(
            p.startswith(".env") for r in (Path(ruta), self.ruta) for p in r.parts
        ):
            raise ErrorDiario("ruta_diario_invalida", 2)
        self.run_id = run_id or uuid.uuid4().hex
        self.max_caracteres, self.max_peticiones = max_caracteres, max_peticiones
        self.proyecto = proyecto
        self.eventos, self.ultimos, self.incompleto = [], {}, False
        if not re.fullmatch(r"[A-Za-z0-9_-]{1,100}", self.run_id):
            raise ErrorDiario("run_id_invalido", 2)
        if any(
            v is not None and (type(v) is not int or v < 0)
            for v in (max_caracteres, max_peticiones)
        ):
            raise ErrorDiario("limite_invalido", 2)
        if self.ruta.exists():
            lineas = self.ruta.read_bytes().splitlines(keepends=True)
            for indice, linea in enumerate(lineas):
                if indice == len(lineas) - 1 and not linea.endswith(b"\n"):
                    self.incompleto = True
                    continue
                try:
                    self._incorporar(json.loads(linea))
                except (ValueError, KeyError, TypeError):
                    raise ErrorDiario("diario_corrupto", 4) from None

    def _incorporar(self, evento):
        if (
            not isinstance(evento, dict)
            or type(evento.get("schema_version")) is not int
            or evento["schema_version"] != 1
            or not isinstance(evento.get("attempt_id"), str)
            or not re.fullmatch(r"[a-f0-9]{64}", evento.get("request_hash", ""))
        ):
            raise ErrorDiario("evento_invalido", 2)
        if evento in self.eventos:
            return
        previo = self.ultimos.get(evento["attempt_id"])
        permitidos = {
            None: {"reservado"},
            "reservado": {"enviado", "fallido"},
            "enviado": {"completado", "fallido", "incierto"},
            "incierto": {"completado", "fallido"},
            "completado": set(),
            "fallido": set(),
        }
        if evento.get("state") not in permitidos.get(previo["state"] if previo else None, set()):
            raise ErrorDiario("transicion_contradictoria", 4)
        if previo and (
            evento["request_hash"] != previo["request_hash"] or evento["run_id"] != previo["run_id"]
        ):
            raise ErrorDiario("identidad_intento_distinta", 4)
        estimado, observado = evento["estimated"], evento["observed"]
        if not isinstance(estimado, dict) or not isinstance(observado, dict):
            raise ErrorDiario("consumo_invalido", 2)
        if any(
            type(estimado.get(c)) is not int or estimado[c] < 0 for c in ("characters", "requests")
        ) or any(
            v is not None
            and (
                not isinstance(v, (int, float))
                or isinstance(v, bool)
                or not math.isfinite(v)
                or v < 0
            )
            for v in observado.values()
        ):
            raise ErrorDiario("consumo_invalido", 2)
        self.eventos.append(evento)
        self.ultimos[evento["attempt_id"]] = evento

    def _agregar(self, evento):
        if self.incompleto:
            raise ErrorDiario("diario_incompleto_requiere_conciliacion", 4)
        self._incorporar(evento)
        self.ruta.parent.mkdir(parents=True, exist_ok=True)
        with self.ruta.open("ab") as archivo:
            archivo.write((json.dumps(evento, ensure_ascii=False, allow_nan=False) + "\n").encode())
            archivo.flush()
            os.fsync(archivo.fileno())

    def bloquear_inciertos(self):
        if self.incompleto:
            raise ErrorDiario("diario_incompleto_requiere_conciliacion", 4)
        pendientes = [e for e in self.ultimos.values() if e["state"] in ("enviado", "incierto")]
        for evento in pendientes:
            if evento["state"] == "enviado":
                self.cambiar(evento["attempt_id"], "incierto", "interrupcion_sin_resultado")
        if pendientes:
            raise ErrorDiario("intento_incierto_requiere_conciliacion", 4)

    def comprobar_limite(self, caracteres):
        reservas = [
            e for e in self.eventos if e["state"] == "reservado" and e["run_id"] == self.run_id
        ]
        if (
            self.max_peticiones is not None
            and len(reservas) >= self.max_peticiones
            or self.max_caracteres is not None
            and sum(e["estimated"]["characters"] for e in reservas) + caracteres
            > self.max_caracteres
        ):
            raise ErrorDiario("presupuesto_excedido")

    def reservar(self, request_hash, caracteres):
        self.bloquear_inciertos()
        self.comprobar_limite(caracteres)
        identificador = uuid.uuid4().hex
        self._agregar(
            dict(
                schema_version=1,
                run_id=self.run_id,
                request_hash=request_hash,
                attempt_id=identificador,
                state="reservado",
                at=datetime.now(timezone.utc).isoformat(),
                estimated=dict(
                    characters=caracteres, requests=1, money=None, currency=None, tariff_source=None
                ),
                observed=dict(credits=None, account_balance=None),
                attribution="incierta",
                error_code=None,
                metadata=dict(project=self.proyecto),
            )
        )
        return identificador

    def cambiar(self, intento, estado, error=None, evidencia=None):
        evento = dict(
            self.ultimos[intento],
            state=estado,
            at=datetime.now(timezone.utc).isoformat(),
            error_code=error,
        )
        evento["metadata"] = dict(evento.get("metadata", {}), **(evidencia or {}))
        self._agregar(evento)

    def conciliar(self, intento, estado, evidencia):
        if (
            estado not in ("completado", "fallido")
            or not isinstance(evidencia, dict)
            or not evidencia.get("source")
        ):
            raise ErrorDiario("evidencia_de_conciliacion_requerida", 2)
        if self.ultimos.get(intento, {}).get("state") != "incierto":
            raise ErrorDiario("intento_no_incierto", 2)
        observados = evidencia.get("observed", self.ultimos[intento]["observed"])
        if (
            not isinstance(observados, dict)
            or set(observados) != {"credits", "account_balance"}
            or any(
                v is not None and (type(v) not in (int, float) or not math.isfinite(v) or v < 0)
                for v in observados.values()
            )
        ):
            raise ErrorDiario("consumo_observado_invalido", 2)
        evento = dict(
            self.ultimos[intento],
            state=estado,
            observed=observados,
            at=datetime.now(timezone.utc).isoformat(),
            error_code=None,
        )
        evento["metadata"] = dict(evento.get("metadata", {}), reconciliation=evidencia)
        self._agregar(evento)


def generar(solicitud, enviar, diario, cache, procesamiento, huella, degradar):
    """Persistir el audio antes de cerrar el intento; nunca repetir un resultado incierto."""
    efectiva = solicitud
    for _ in range(2):
        guardado = cache.leer(efectiva)
        if guardado is not None:
            ficha = cache.guardar(efectiva, guardado[0], solicitud, procesamiento)
            return guardado[0], ficha
        intento = diario.reservar(huella(efectiva), len(efectiva["text"]))
        diario.cambiar(intento, "enviado")
        try:
            datos = enviar(efectiva)
            ficha = cache.guardar(efectiva, datos, solicitud, procesamiento)
            diario.cambiar(
                intento,
                "completado",
                evidencia=dict(audio_sha256=ficha["audio_sha256"], cache_key=ficha["key"]),
            )
            return datos, ficha
        except urllib.error.HTTPError as error:
            try:
                mensaje = error.read().decode(errors="replace")[:1000]
            except OSError:
                mensaje = ""
            estado = "incierto" if error.code >= 500 else "fallido"
            diario.cambiar(intento, estado, "http_" + str(error.code))
            if (
                error.code == 400
                and efectiva["provider"] == "elevenlabs"
                and efectiva["context_mode"] == "full"
                and ("previous_text" in mensaje or "next_text" in mensaje)
            ):
                efectiva = degradar(efectiva)
                continue
            raise ErrorDiario(
                "proveedor_http_" + str(error.code), 4 if estado == "incierto" else 3
            ) from None
        except Exception:
            diario.cambiar(intento, "incierto", "respuesta_o_persistencia_no_confirmada")
            raise ErrorDiario("resultado_incierto", 4) from None
    raise ErrorDiario("contexto_no_admitido")
