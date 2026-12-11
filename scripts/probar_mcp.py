"""Prueba de humo del servidor MCP del Cine Club por stdio.

Levanta `mcp_server.py` como subproceso, sobre una copia temporal de la semilla,
lista funciones, compra una entrada y la consulta. No toca los datos reales.

Uso:
    .\\.venv\\Scripts\\python.exe scripts\\probar_mcp.py
"""

import asyncio
import json
import os
import sys
import tempfile
from pathlib import Path

from mcp import Client, StdioServerParameters

RAIZ = Path(__file__).resolve().parent.parent


def datos(resultado):
    """El SDK devuelve el JSON como texto en el primer bloque."""
    if resultado.is_error:
        raise SystemExit(f"El servidor devolvió un error: {resultado.content[0].text}")
    return json.loads(resultado.content[0].text)


async def main():
    with tempfile.TemporaryDirectory() as tmp:
        directorio = Path(tmp)
        (directorio / "cineclub_funciones.json").write_text(
            (RAIZ / "data" / "cineclub_funciones.json").read_text(encoding="utf-8"),
            encoding="utf-8",
        )

        parametros = StdioServerParameters(
            command=sys.executable,
            args=[str(RAIZ / "mcp_server.py")],
            env={**os.environ, "ANIMA_DATA_DIR": str(directorio)},
            cwd=RAIZ,
        )

        async with Client(parametros) as cliente:
            herramientas = await cliente.list_tools()
            print("Herramientas:", ", ".join(t.name for t in herramientas.tools))

            funciones = datos(
                await cliente.call_tool("listar_funciones", {})
            )["funciones"]
            print(f"Funciones: {len(funciones)}")
            print(
                "  primera:",
                funciones[0]["pelicula"],
                "·",
                funciones[0]["fecha_hora"],
                "· disponibles:",
                funciones[0]["disponibles"],
            )

            entrada = datos(
                await cliente.call_tool(
                    "comprar_entrada",
                    {
                        "funcion_id": 1,
                        "cantidad": 2,
                        "cedula": "V-12345678",
                        "telefono": "04141234567",
                        "banco_origen": "Banesco",
                        "referencia": "PRUEBA01",
                    },
                )
            )["entrada"]
            print("Compra:", entrada["id"], "· total:", entrada["total"], "Bs")

            consulta = datos(
                await cliente.call_tool(
                    "consultar_entrada", {"referencia": entrada["referencia"]}
                )
            )
            print(
                "Consulta:",
                consulta["entrada"]["estado"],
                "·",
                consulta["funcion"]["pelicula"],
            )
            print("OK: el servidor MCP responde por stdio.")


if __name__ == "__main__":
    asyncio.run(main())
