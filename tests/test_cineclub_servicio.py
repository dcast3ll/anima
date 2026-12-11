"""Tests de la capa de servicio del Cine Club (JSON local)."""

import json
import tempfile
import unittest
from pathlib import Path

from services.cineclub import (
    CineClub,
    ErrorValidacion,
    NoEncontrado,
    ReferenciaDuplicada,
    SinCupo,
)

FUNCIONES = [
    {
        "id": 1,
        "pelicula": "Ocho y Medio",
        "sala": "Sala Lumière",
        "fecha_hora": "2026-12-12T18:30:00",
        "precio": 180.0,
        "capacidad": 5,
    },
    {
        "id": 2,
        "pelicula": "El Padrino",
        "sala": "Sala Lumière",
        "fecha_hora": "2026-12-13T19:00:00",
        "precio": 200.0,
        "capacidad": 60,
    },
]


class ServicioCineClubTests(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.directorio = Path(self._tmp.name)
        (self.directorio / "cineclub_funciones.json").write_text(
            json.dumps(FUNCIONES, ensure_ascii=False), encoding="utf-8"
        )
        self.cineclub = CineClub(self.directorio)

    def comprar(self, **cambios):
        datos = {
            "funcion_id": 1,
            "cantidad": 2,
            "cedula": "V-12345678",
            "telefono": "0414-1234567",
            "banco_origen": "Banesco",
            "referencia": "REF-001",
        }
        datos.update(cambios)
        return self.cineclub.comprar_entrada(**datos)

    def test_listar_funciones_incluye_disponibles(self):
        funciones = self.cineclub.listar_funciones()

        self.assertEqual(len(funciones), 2)
        self.assertEqual(funciones[0]["disponibles"], 5)
        self.assertEqual(funciones[0]["vendidas"], 0)
        self.assertEqual(funciones[1]["pelicula"], "El Padrino")

    def test_listar_funciones_filtra_por_pelicula_sin_tildes(self):
        funciones = self.cineclub.listar_funciones(pelicula="ocho y medio")

        self.assertEqual([f["id"] for f in funciones], [1])

    def test_listar_funciones_filtra_por_fecha(self):
        funciones = self.cineclub.listar_funciones(fecha="2026-12-13")

        self.assertEqual([f["id"] for f in funciones], [2])

    def test_obtener_funcion_inexistente_lanza_no_encontrado(self):
        with self.assertRaises(NoEncontrado):
            self.cineclub.obtener_funcion(999)

    def test_disponibilidad_refleja_las_vendidas(self):
        self.comprar()

        disponibilidad = self.cineclub.disponibilidad(1)

        self.assertEqual(
            disponibilidad,
            {"funcion_id": 1, "capacidad": 5, "vendidas": 2, "disponibles": 3},
        )

    def test_comprar_dentro_del_cupo(self):
        entrada = self.comprar()

        self.assertEqual(entrada["estado"], "confirmada")
        self.assertEqual(entrada["funcion_id"], 1)
        self.assertEqual(entrada["cantidad"], 2)
        self.assertEqual(entrada["referencia"], "REF-001")
        self.assertTrue(entrada["id"])
        self.assertTrue(entrada["creado_en"])
        self.assertEqual(self.cineclub.disponibilidad(1)["disponibles"], 3)

    def test_comprar_rechaza_sin_cupo(self):
        self.comprar(cantidad=4)

        with self.assertRaises(SinCupo):
            self.comprar(referencia="REF-002")

        self.assertEqual(self.cineclub.disponibilidad(1)["disponibles"], 1)

    def test_comprar_rechaza_referencia_duplicada(self):
        self.comprar()

        with self.assertRaises(ReferenciaDuplicada):
            self.comprar(cantidad=1)

        self.assertEqual(self.cineclub.disponibilidad(1)["disponibles"], 3)

    def test_comprar_rechaza_cantidad_invalida(self):
        for cantidad in (0, -1, "dos", 2.5, None):
            with self.subTest(cantidad=cantidad):
                with self.assertRaises(ErrorValidacion):
                    self.comprar(cantidad=cantidad)

    def test_comprar_rechaza_campos_vacios(self):
        for campo in ("cedula", "telefono", "banco_origen", "referencia"):
            with self.subTest(campo=campo):
                with self.assertRaises(ErrorValidacion):
                    self.comprar(**{campo: "   "})

    def test_comprar_rechaza_funcion_inexistente(self):
        with self.assertRaises(NoEncontrado):
            self.comprar(funcion_id=999)

    def test_comprar_persiste_en_el_archivo_json(self):
        entrada = self.comprar()

        recargado = CineClub(self.directorio)
        resultado = recargado.consultar_entrada(entrada["referencia"])

        self.assertEqual(resultado["entrada"]["id"], entrada["id"])
        self.assertEqual(resultado["funcion"]["pelicula"], "Ocho y Medio")

    def test_consultar_entrada_inexistente_lanza_no_encontrado(self):
        with self.assertRaises(NoEncontrado):
            self.cineclub.consultar_entrada("REF-FANTASMA")


if __name__ == "__main__":
    unittest.main()
