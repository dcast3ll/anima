"""Capa de servicio del Cine Club: única para Flask y (después) MCP.

Datos en JSON local. La compra es simulada y se auto-confirma, así que todas
las entradas se guardan con estado "confirmada".
"""

import json
import os
import re
import secrets
import threading
import unicodedata
from datetime import datetime
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
RUTA_DATOS = Path(os.environ.get("ANIMA_DATA_DIR", BASE_DIR / "data"))

ARCHIVO_FUNCIONES = "cineclub_funciones.json"
ARCHIVO_ENTRADAS = "cineclub_entradas.json"
ESTADO_CONFIRMADA = "confirmada"

CANTIDAD_MINIMA = 1
CANTIDAD_MAXIMA = 6

BANCOS = (
    "Banesco",
    "Mercantil",
    "Provincial",
    "Banco de Venezuela",
    "BNC",
    "Banplus",
    "Bicentenario",
    "Banco Exterior",
    "Otro",
)

_REFERENCIA_VALIDA = re.compile(r"^[A-Z0-9]{4,12}$")
_ALFABETO_CODIGO = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"
_LARGO_CODIGO = 5


class ErrorCineClub(Exception):
    """Error de negocio con código HTTP, código de error y campo afectado."""

    status = 400
    codigo = "validacion"

    def __init__(self, mensaje, campo=None):
        super().__init__(mensaje)
        self.mensaje = mensaje
        self.campo = campo


class ErrorValidacion(ErrorCineClub):
    status = 400
    codigo = "validacion"


class NoEncontrado(ErrorCineClub):
    status = 404
    codigo = "no_existe"


class SinCupo(ErrorCineClub):
    status = 409
    codigo = "sin_cupo"


class ReferenciaDuplicada(ErrorCineClub):
    status = 409
    codigo = "referencia_duplicada"


def _normalizar(texto):
    """Minúsculas y sin tildes, para búsquedas tolerantes."""
    descompuesto = unicodedata.normalize("NFKD", str(texto))
    return "".join(c for c in descompuesto if not unicodedata.combining(c)).lower()


def _entero(valor, mensaje, campo):
    if valor is None or valor == "" or isinstance(valor, bool):
        raise ErrorValidacion(mensaje, campo)
    try:
        return int(str(valor).strip())
    except (TypeError, ValueError):
        raise ErrorValidacion(mensaje, campo) from None


def _texto(valor, mensaje, campo):
    texto = str(valor).strip() if valor is not None else ""
    if not texto:
        raise ErrorValidacion(mensaje, campo)
    return texto


def _banco(valor):
    texto = _texto(valor, "El banco de origen es obligatorio.", "banco_origen")
    for banco in BANCOS:
        if banco.lower() == texto.lower():
            return banco
    raise ErrorValidacion("El banco de origen no es válido.", "banco_origen")


def _referencia(valor):
    texto = _texto(
        valor, "La referencia de Pago Móvil es obligatoria.", "referencia"
    ).upper()
    if not _REFERENCIA_VALIDA.fullmatch(texto):
        raise ErrorValidacion(
            "La referencia debe tener entre 4 y 12 caracteres alfanuméricos.",
            "referencia",
        )
    return texto


class CineClub:
    """Acceso a funciones y entradas del cine club."""

    def __init__(self, directorio=None):
        self.directorio = Path(directorio) if directorio else RUTA_DATOS
        self._lock = threading.Lock()

    # --- Almacenamiento ---

    def _leer(self, nombre, defecto=None):
        ruta = self.directorio / nombre
        if not ruta.exists():
            return [] if defecto is None else defecto
        with ruta.open(encoding="utf-8") as archivo:
            return json.load(archivo)

    def _escribir(self, nombre, datos):
        ruta = self.directorio / nombre
        temporal = ruta.with_suffix(".tmp")
        with temporal.open("w", encoding="utf-8") as archivo:
            json.dump(datos, archivo, ensure_ascii=False, indent=2)
            archivo.write("\n")
        os.replace(temporal, ruta)

    def _funciones(self):
        return self._leer(ARCHIVO_FUNCIONES)

    def _entradas(self):
        return self._leer(ARCHIVO_ENTRADAS)

    # --- Consultas ---

    def _con_disponibles(self, funcion, entradas=None):
        entradas = self._entradas() if entradas is None else entradas
        vendidas = sum(
            entrada["cantidad"]
            for entrada in entradas
            if entrada["funcion_id"] == funcion["id"]
            and entrada.get("estado") == ESTADO_CONFIRMADA
        )
        disponibles = max(funcion["capacidad"] - vendidas, 0)
        return {
            **funcion,
            "vendidas": vendidas,
            "disponibles": disponibles,
            "agotada": disponibles == 0,
        }

    def listar_funciones(self, pelicula=None, fecha=None):
        entradas = self._entradas()
        funciones = [self._con_disponibles(f, entradas) for f in self._funciones()]

        if pelicula:
            buscado = _normalizar(pelicula)
            funciones = [f for f in funciones if buscado in _normalizar(f["pelicula"])]
        if fecha:
            funciones = [f for f in funciones if f["fecha_hora"].startswith(str(fecha))]

        return sorted(funciones, key=lambda f: f["fecha_hora"])

    def obtener_funcion(self, funcion_id):
        numero = _entero(funcion_id, "La función es obligatoria.", "funcion_id")
        for funcion in self._funciones():
            if funcion["id"] == numero:
                return self._con_disponibles(funcion)
        raise NoEncontrado("La función no existe.", "funcion_id")

    def disponibilidad(self, funcion_id):
        funcion = self.obtener_funcion(funcion_id)
        return {
            "capacidad": funcion["capacidad"],
            "vendidas": funcion["vendidas"],
            "disponibles": funcion["disponibles"],
        }

    def consultar_entrada(self, referencia):
        buscada = _texto(
            referencia, "La referencia es obligatoria.", "referencia"
        ).upper()
        for entrada in self._entradas():
            if entrada["referencia"] == buscada:
                return {
                    "entrada": entrada,
                    "funcion": self.obtener_funcion(entrada["funcion_id"]),
                }
        raise NoEncontrado("No hay una compra con esa referencia.", "referencia")

    # --- Compra simulada ---

    def comprar_entrada(
        self,
        funcion_id,
        cantidad,
        cedula,
        telefono,
        banco_origen,
        referencia,
    ):
        with self._lock:
            funcion = self.obtener_funcion(funcion_id)

            cantidad = _entero(
                cantidad,
                "La cantidad debe ser un entero entre 1 y 6.",
                "cantidad",
            )
            if not CANTIDAD_MINIMA <= cantidad <= CANTIDAD_MAXIMA:
                raise ErrorValidacion(
                    "La cantidad debe ser un entero entre 1 y 6.", "cantidad"
                )

            datos = {
                "cedula": _texto(
                    cedula, "La cédula es obligatoria.", "cedula"
                ),
                "telefono": _texto(
                    telefono, "El teléfono es obligatorio.", "telefono"
                ),
                "banco_origen": _banco(banco_origen),
                "referencia": _referencia(referencia),
            }

            entradas = self._entradas()
            if any(
                entrada["referencia"] == datos["referencia"] for entrada in entradas
            ):
                raise ReferenciaDuplicada(
                    "La referencia ya fue usada en otra compra.", "referencia"
                )

            disponibles = self._con_disponibles(funcion, entradas)["disponibles"]
            if cantidad > disponibles:
                raise SinCupo(
                    f"No hay cupo suficiente: quedan {disponibles} entradas "
                    f"disponibles para esta función.",
                    "cantidad",
                )

            entrada = {
                "id": self._nuevo_codigo(entradas),
                "funcion_id": funcion["id"],
                "cantidad": cantidad,
                **datos,
                "total": round(cantidad * funcion["precio"], 2),
                "estado": ESTADO_CONFIRMADA,
                "creado_en": datetime.now().astimezone().isoformat(timespec="seconds"),
            }
            entradas.append(entrada)
            self._escribir(ARCHIVO_ENTRADAS, entradas)
            return entrada

    @staticmethod
    def _nuevo_codigo(entradas):
        usados = {entrada["id"] for entrada in entradas}
        while True:
            sufijo = "".join(
                secrets.choice(_ALFABETO_CODIGO) for _ in range(_LARGO_CODIGO)
            )
            codigo = f"ANI-{sufijo}"
            if codigo not in usados:
                return codigo


_servicio = CineClub()


def listar_funciones(pelicula=None, fecha=None):
    return _servicio.listar_funciones(pelicula=pelicula, fecha=fecha)


def obtener_funcion(funcion_id):
    return _servicio.obtener_funcion(funcion_id)


def disponibilidad(funcion_id):
    return _servicio.disponibilidad(funcion_id)


def consultar_entrada(referencia):
    return _servicio.consultar_entrada(referencia)


def comprar_entrada(funcion_id, cantidad, cedula, telefono, banco_origen, referencia):
    return _servicio.comprar_entrada(
        funcion_id=funcion_id,
        cantidad=cantidad,
        cedula=cedula,
        telefono=telefono,
        banco_origen=banco_origen,
        referencia=referencia,
    )
