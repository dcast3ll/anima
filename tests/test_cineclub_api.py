"""Tests de la API JSON del Cine Club (Flask test_client)."""

import json
import tempfile
import unittest
from pathlib import Path

import app as app_module
from services.cineclub import CineClub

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
        "sala": "Sala Lumière",
        "fecha_hora": "2026-12-13T19:00:00-04:00",
        "precio": 200.0,
        "capacidad": 60,
    },
]

COMPRA = {
    "funcion_id": 1,
    "cantidad": 2,
    "cedula": "V-12345678",
    "telefono": "0414-1234567",
    "banco_origen": "Banesco",
    "referencia": "REF001",
}


class ApiCineClubTests(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        directorio = Path(self._tmp.name)
        (directorio / "cineclub_funciones.json").write_text(
            json.dumps(FUNCIONES, ensure_ascii=False), encoding="utf-8"
        )
        app_module.app.config.update(
            TESTING=True, CINECLUB=CineClub(directorio)
        )
        self.client = app_module.app.test_client()

    def comprar(self, **cambios):
        datos = {**COMPRA, **cambios}
        return self.client.post("/api/entradas", json=datos)

    def test_listar_funciones(self):
        respuesta = self.client.get("/api/funciones")

        self.assertEqual(respuesta.status_code, 200)
        funciones = respuesta.get_json()
        self.assertEqual(len(funciones), 2)
        self.assertEqual(funciones[0]["disponibles"], 5)
        self.assertFalse(funciones[0]["agotada"])
        self.assertEqual(funciones[0]["precio"], 180.0)

    def test_listar_funciones_filtra_por_pelicula(self):
        respuesta = self.client.get("/api/funciones?pelicula=ocho")

        self.assertEqual(respuesta.status_code, 200)
        self.assertEqual([f["id"] for f in respuesta.get_json()], [1])

    def test_detalle_de_funcion(self):
        respuesta = self.client.get("/api/funciones/1")

        self.assertEqual(respuesta.status_code, 200)
        funcion = respuesta.get_json()
        self.assertEqual(funcion["pelicula"], "Ocho y Medio")
        self.assertEqual(funcion["disponibles"], 5)

    def test_detalle_de_funcion_inexistente(self):
        respuesta = self.client.get("/api/funciones/999")

        self.assertEqual(respuesta.status_code, 404)
        self.assertEqual(
            respuesta.get_json()["error"],
            {
                "codigo": "no_existe",
                "campo": "funcion_id",
                "mensaje": "La función no existe.",
            },
        )

    def test_disponibilidad(self):
        respuesta = self.client.get("/api/funciones/1/disponibilidad")

        self.assertEqual(respuesta.status_code, 200)
        self.assertEqual(
            respuesta.get_json(),
            {"capacidad": 5, "vendidas": 0, "disponibles": 5},
        )

    def test_compra_confirmada(self):
        respuesta = self.comprar()

        self.assertEqual(respuesta.status_code, 201)
        datos = respuesta.get_json()
        entrada = datos["entrada"]
        self.assertEqual(datos["funcion"]["id"], 1)
        self.assertEqual(datos["funcion"]["disponibles"], 3)
        self.assertEqual(entrada["estado"], "confirmada")
        self.assertEqual(entrada["referencia"], "REF001")
        self.assertEqual(entrada["cantidad"], 2)
        self.assertEqual(entrada["total"], 360.0)
        self.assertRegex(entrada["id"], r"^ANI-[A-HJ-NP-Z2-9]{5}$")

        disponibilidad = self.client.get(
            "/api/funciones/1/disponibilidad"
        ).get_json()
        self.assertEqual(disponibilidad["vendidas"], 2)
        self.assertEqual(disponibilidad["disponibles"], 3)

    def test_compra_sin_cupo(self):
        self.comprar(cantidad=4)

        respuesta = self.comprar(referencia="REF002")

        self.assertEqual(respuesta.status_code, 409)
        error = respuesta.get_json()["error"]
        self.assertEqual(error["codigo"], "sin_cupo")
        self.assertEqual(error["campo"], "cantidad")
        self.assertIn("cupo", error["mensaje"])

    def test_compra_con_referencia_duplicada(self):
        self.comprar()

        respuesta = self.comprar(cantidad=1)

        self.assertEqual(respuesta.status_code, 409)
        error = respuesta.get_json()["error"]
        self.assertEqual(error["codigo"], "referencia_duplicada")
        self.assertEqual(error["campo"], "referencia")

    def test_compra_con_cantidad_invalida(self):
        respuesta = self.comprar(cantidad=0)

        self.assertEqual(respuesta.status_code, 400)
        error = respuesta.get_json()["error"]
        self.assertEqual(error["codigo"], "validacion")
        self.assertEqual(error["campo"], "cantidad")

    def test_compra_con_banco_desconocido(self):
        respuesta = self.comprar(banco_origen="Banco Inventado")

        self.assertEqual(respuesta.status_code, 400)
        error = respuesta.get_json()["error"]
        self.assertEqual(error["codigo"], "validacion")
        self.assertEqual(error["campo"], "banco_origen")

    def test_compra_sin_campos_obligatorios(self):
        for campo in ("cedula", "telefono", "banco_origen", "referencia"):
            with self.subTest(campo=campo):
                datos = {**COMPRA}
                del datos[campo]
                respuesta = self.client.post("/api/entradas", json=datos)
                self.assertEqual(respuesta.status_code, 400)
                self.assertEqual(respuesta.get_json()["error"]["campo"], campo)

    def test_compra_sin_cuerpo_json(self):
        respuesta = self.client.post("/api/entradas")

        self.assertEqual(respuesta.status_code, 400)
        error = respuesta.get_json()["error"]
        self.assertEqual(error["codigo"], "validacion")
        self.assertIsNone(error["campo"])

    def test_consulta_de_entrada_por_referencia(self):
        self.comprar()

        respuesta = self.client.get("/api/entradas/REF001")

        self.assertEqual(respuesta.status_code, 200)
        datos = respuesta.get_json()
        self.assertEqual(datos["entrada"]["referencia"], "REF001")
        self.assertEqual(datos["funcion"]["pelicula"], "Ocho y Medio")

    def test_consulta_de_referencia_inexistente(self):
        respuesta = self.client.get("/api/entradas/FANTASMA")

        self.assertEqual(respuesta.status_code, 404)
        self.assertEqual(
            respuesta.get_json()["error"]["codigo"], "no_existe"
        )

    def test_catalogo_principal_sigue_funcionando(self):
        self.assertEqual(self.client.get("/").status_code, 200)
        self.assertEqual(self.client.get("/pelicula/0").status_code, 200)


if __name__ == "__main__":
    unittest.main()
