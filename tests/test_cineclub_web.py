"""Tests de las pantallas web del Cine Club (Flask test_client)."""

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
        "capacidad": 3,
    },
    {
        "id": 2,
        "pelicula": "El Padrino",
        "sala": "Sala Varda",
        "fecha_hora": "2026-12-13T19:00:00-04:00",
        "precio": 200.0,
        "capacidad": 60,
    },
]

COMPRA = {
    "cantidad": "2",
    "cedula": "V-12345678",
    "telefono": "0414-1234567",
    "banco_origen": "Banesco",
    "referencia": "REF001",
}


class WebCineClubTests(unittest.TestCase):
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

    def comprar(self, funcion_id=1, **cambios):
        datos = {**COMPRA, **cambios}
        return self.client.post(
            f"/cineclub/funcion/{funcion_id}/comprar", data=datos
        )

    def test_cartelera_lista_las_funciones(self):
        respuesta = self.client.get("/cineclub")

        self.assertEqual(respuesta.status_code, 200)
        pagina = respuesta.get_data(as_text=True)
        self.assertIn("Cine Club", pagina)
        self.assertIn("Ocho y Medio", pagina)
        self.assertIn("El Padrino", pagina)
        self.assertIn("Quedan 3 entradas", pagina)

    def test_detalle_de_funcion_muestra_el_formulario(self):
        respuesta = self.client.get("/cineclub/funcion/1")

        self.assertEqual(respuesta.status_code, 200)
        pagina = respuesta.get_data(as_text=True)
        self.assertIn("Ocho y Medio", pagina)
        self.assertIn("Comprar entrada", pagina)
        self.assertIn('name="cantidad"', pagina)
        self.assertIn('name="cedula"', pagina)
        self.assertIn('name="telefono"', pagina)
        self.assertIn('name="banco_origen"', pagina)
        self.assertIn('name="referencia"', pagina)

    def test_detalle_de_funcion_inexistente(self):
        respuesta = self.client.get("/cineclub/funcion/999")

        self.assertEqual(respuesta.status_code, 404)

    def test_compra_web_confirma_y_redirige(self):
        respuesta = self.comprar()

        self.assertEqual(respuesta.status_code, 303)
        self.assertIn("/cineclub/entrada/REF001", respuesta.headers["Location"])

        confirmacion = self.client.get(respuesta.headers["Location"])
        self.assertEqual(confirmacion.status_code, 200)
        pagina = confirmacion.get_data(as_text=True)
        self.assertIn("REF001", pagina)
        self.assertIn("Ocho y Medio", pagina)
        self.assertIn("confirmada", pagina.lower())
        self.assertRegex(pagina, r"ANI-[A-HJ-NP-Z2-9]{5}")

    def test_compra_web_sin_cupo_vuelve_al_formulario(self):
        self.comprar(cantidad="1")

        respuesta = self.comprar(cantidad="5", referencia="REF002")

        self.assertEqual(respuesta.status_code, 409)
        pagina = respuesta.get_data(as_text=True)
        self.assertIn("No hay cupo suficiente", pagina)
        self.assertIn('name="referencia"', pagina)
        self.assertIn('value="V-12345678"', pagina)

    def test_compra_web_con_campos_vacios_muestra_error(self):
        respuesta = self.comprar(cedula="")

        self.assertEqual(respuesta.status_code, 400)
        self.assertIn("La cédula es obligatoria.", respuesta.get_data(as_text=True))

    def test_funcion_agotada_no_muestra_formulario(self):
        self.comprar(cantidad="3")

        respuesta = self.client.get("/cineclub/funcion/1")

        self.assertEqual(respuesta.status_code, 200)
        pagina = respuesta.get_data(as_text=True)
        self.assertIn('<h2 class="bloque-titulo">Función agotada</h2>', pagina)
        self.assertNotIn("Comprar entrada", pagina)
        self.assertNotIn('name="referencia"', pagina)

    def test_consulta_web_de_entrada(self):
        self.comprar()
        referencia = self.client.get("/cineclub/entrada/REF001")

        self.assertEqual(referencia.status_code, 200)
        self.assertIn("360,00 Bs", referencia.get_data(as_text=True))

    def test_consulta_web_de_referencia_inexistente(self):
        respuesta = self.client.get("/cineclub/entrada/FANTASMA")

        self.assertEqual(respuesta.status_code, 404)

    def test_la_home_enlaza_al_cine_club(self):
        respuesta = self.client.get("/")

        self.assertEqual(respuesta.status_code, 200)
        self.assertIn('href="/cineclub"', respuesta.get_data(as_text=True))

    def test_el_detalle_de_pelicula_enlaza_al_cine_club(self):
        respuesta = self.client.get("/pelicula/0")

        self.assertEqual(respuesta.status_code, 200)
        self.assertIn('href="/cineclub"', respuesta.get_data(as_text=True))


if __name__ == "__main__":
    unittest.main()
