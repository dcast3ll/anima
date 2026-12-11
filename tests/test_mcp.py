"""Tests del servidor MCP (en memoria, sin subproceso)."""

import json
import tempfile
import unittest
from pathlib import Path

from mcp import Client

import mcp_server
import services.cineclub as servicio

FUNCIONES = [
    {
        "id": 1,
        "pelicula": "Ocho y Medio",
        "sala": "Sala Lumière",
        "fecha_hora": "2026-12-12T18:30:00-04:00",
        "precio": 180.0,
        "capacidad": 5,
    },
    {
        "id": 2,
        "pelicula": "El Padrino",
        "sala": "Sala Varda",
        "fecha_hora": "2026-12-13T19:00:00-04:00",
        "precio": 200.0,
        "capacidad": 2,
    },
]

COMPRA = {
    "funcion_id": 1,
    "cantidad": 2,
    "cedula": "V-12345678",
    "telefono": "04141234567",
    "banco_origen": "Banesco",
    "referencia": "REF001",
}


def datos(resultado):
    return json.loads(resultado.content[0].text)


class McpCineClubTests(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        directorio = Path(self._tmp.name)
        (directorio / "cineclub_funciones.json").write_text(
            json.dumps(FUNCIONES, ensure_ascii=False), encoding="utf-8"
        )
        servicio._servicio = servicio.CineClub(directorio)

    async def test_expone_las_cuatro_herramientas(self):
        async with Client(mcp_server.mcp) as cliente:
            herramientas = await cliente.list_tools()

        nombres = sorted(h.name for h in herramientas.tools)
        self.assertEqual(
            nombres,
            [
                "comprar_entrada",
                "consultar_disponibilidad",
                "consultar_entrada",
                "listar_funciones",
            ],
        )

    async def test_listar_funciones(self):
        async with Client(mcp_server.mcp) as cliente:
            resultado = await cliente.call_tool("listar_funciones", {})

        self.assertFalse(resultado.is_error)
        funciones = datos(resultado)["funciones"]
        self.assertEqual(len(funciones), 2)
        self.assertEqual(funciones[0]["disponibles"], 5)

    async def test_listar_funciones_filtra_por_pelicula(self):
        async with Client(mcp_server.mcp) as cliente:
            resultado = await cliente.call_tool(
                "listar_funciones", {"pelicula": "padrino"}
            )

        funciones = datos(resultado)["funciones"]
        self.assertEqual([f["id"] for f in funciones], [2])

    async def test_consultar_disponibilidad(self):
        async with Client(mcp_server.mcp) as cliente:
            resultado = await cliente.call_tool(
                "consultar_disponibilidad", {"funcion_id": 2}
            )

        self.assertEqual(
            datos(resultado),
            {"capacidad": 2, "vendidas": 0, "disponibles": 2},
        )

    async def test_comprar_y_consultar_entrada(self):
        async with Client(mcp_server.mcp) as cliente:
            compra = await cliente.call_tool("comprar_entrada", COMPRA)
            self.assertFalse(compra.is_error)
            entrada = datos(compra)["entrada"]
            self.assertEqual(entrada["cantidad"], 2)
            self.assertEqual(entrada["total"], 360.0)
            self.assertRegex(entrada["id"], r"^ANI-[A-HJ-NP-Z2-9]{5}$")

            consulta = await cliente.call_tool(
                "consultar_entrada", {"referencia": "REF001"}
            )
            self.assertFalse(consulta.is_error)
            self.assertEqual(
                datos(consulta)["entrada"]["id"], entrada["id"]
            )

    async def test_error_de_negocio_no_rompe_el_servidor(self):
        async with Client(mcp_server.mcp) as cliente:
            resultado = await cliente.call_tool(
                "consultar_entrada", {"referencia": "NOEXISTE"}
            )

        self.assertTrue(resultado.is_error)
        self.assertIn("No hay una compra", resultado.content[0].text)

    async def test_sin_cupo(self):
        async with Client(mcp_server.mcp) as cliente:
            await cliente.call_tool(
                "comprar_entrada", {**COMPRA, "funcion_id": 2, "referencia": "REF002"}
            )
            resultado = await cliente.call_tool(
                "comprar_entrada",
                {
                    **COMPRA,
                    "funcion_id": 2,
                    "cantidad": 1,
                    "referencia": "REF003",
                },
            )

        self.assertTrue(resultado.is_error)
        self.assertIn("cupo", resultado.content[0].text)


if __name__ == "__main__":
    unittest.main()
