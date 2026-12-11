"""Servidor MCP local del Cine Club (transporte stdio).

Las herramientas solo traducen; toda la lógica vive en `services/cineclub.py`.
"""

import logging
import sys

from mcp.server import MCPServer
from mcp.server.mcpserver.exceptions import ToolError

import services.cineclub as servicio
from services.cineclub import ErrorCineClub

logger = logging.getLogger("cineclub.mcp")

mcp = MCPServer("Anima Cine Club")


def _ejecutar(accion, *args, **kwargs):
    """Convierte los errores de negocio en ToolError legibles para el cliente."""
    try:
        return accion(*args, **kwargs)
    except ErrorCineClub as error:
        logger.info("Error de negocio: %s", error.mensaje)
        raise ToolError(error.mensaje) from error


@mcp.tool()
def listar_funciones(pelicula: str | None = None, fecha: str | None = None) -> dict:
    """Lista las funciones del Cine Club con cupos disponibles.

    Args:
        pelicula: filtra por título (sin distinguir mayúsculas ni tildes).
        fecha: filtra por día, formato YYYY-MM-DD.
    """
    return {
        "funciones": _ejecutar(
            servicio.listar_funciones, pelicula=pelicula, fecha=fecha
        )
    }


@mcp.tool()
def consultar_disponibilidad(funcion_id: int) -> dict:
    """Devuelve capacidad, entradas vendidas y disponibles de una función."""
    return _ejecutar(servicio.disponibilidad, funcion_id)


@mcp.tool()
def comprar_entrada(
    funcion_id: int,
    cantidad: int,
    cedula: str,
    telefono: str,
    banco_origen: str,
    referencia: str,
) -> dict:
    """Compra simulada de entradas (auto-confirmada, sin pago real).

    Args:
        funcion_id: id de la función.
        cantidad: entero entre 1 y 6.
        cedula: cédula del comprador (no vacía).
        telefono: teléfono de contacto (no vacío).
        banco_origen: banco de Pago Móvil (Banesco, Mercantil, Provincial,
            Banco de Venezuela, BNC, Banplus, Bicentenario, Banco Exterior, Otro).
        referencia: 4 a 12 caracteres alfanuméricos, única en el club.
    """
    entrada = _ejecutar(
        servicio.comprar_entrada,
        funcion_id=funcion_id,
        cantidad=cantidad,
        cedula=cedula,
        telefono=telefono,
        banco_origen=banco_origen,
        referencia=referencia,
    )
    return {"entrada": entrada}


@mcp.tool()
def consultar_entrada(referencia: str) -> dict:
    """Devuelve la entrada y su función a partir de la referencia de Pago Móvil."""
    return _ejecutar(servicio.consultar_entrada, referencia)


def main():
    logging.basicConfig(
        level=logging.INFO,
        stream=sys.stderr,
        format="%(asctime)s %(name)s %(levelname)s %(message)s",
    )
    logger.info("Servidor MCP del Cine Club escuchando por stdio")
    mcp.run()


if __name__ == "__main__":
    main()
