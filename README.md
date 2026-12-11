# Anima Cinema

Catálogo local de cine de autor hecho con Flask. Dos pantallas: la lista de
películas (con sus estilos) y el detalle de cada una (director, sinopsis y
festivales/premios).

Proyecto didáctico: la primera fase sirve para aprender Git de verdad; la
segunda lo convierte en un producto que evoluciona.

## Requisitos

- Python 3.14+
- Dependencias en `requirements.txt`

## Puesta en marcha

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
flask --app app run
```

Luego abre <http://127.0.0.1:5000>.

## Estructura

- `app.py` — aplicación Flask (rutas `/` y `/pelicula/<id>`).
- `cineclub.py` — blueprint del Cine Club (pantallas web y `/api/*`).
- `services/cineclub.py` — lógica compartida del Cine Club sobre JSON local.
- `data/` — datos del catálogo en JSON: `peliculas`, `directores`, `festivales`
  y `cineclub_funciones`.
- `templates/` — plantillas Jinja2: `lista.html`, `detalle.html` y las del
  Cine Club (`cineclub_lista.html`, `cineclub_detalle.html`, `cineclub_entrada.html`).
- `tests/` — pruebas con `unittest` y el `test_client` de Flask.
- `static/` — CSS propio y logo.

## Cine Club

Cartelera ficticia con compra simulada por Pago Móvil y cupos por sala. Los precios
están en bolívares (Bs) y cada compra guarda su total.

- `/cineclub` — cartelera con las funciones, precios y cupos disponibles.
- `/cineclub/funcion/<id>` — detalle de la función y formulario de compra.
- `/cineclub/entrada/<referencia>` — confirmación con código `ANI-XXXXX`, referencia y total.

API JSON:

- `GET /api/funciones` (filtros opcionales `pelicula` y `fecha`); incluye `vendidas`,
  `disponibles` y `agotada`.
- `GET /api/funciones/<id>` — detalle.
- `GET /api/funciones/<id>/disponibilidad` — `capacidad`, `vendidas`, `disponibles`.
- `POST /api/entradas` — compra simulada (`funcion_id`, `cantidad`, `cedula`,
  `telefono`, `banco_origen`, `referencia`); responde `201 {entrada, funcion}`.
- `GET /api/entradas/<referencia>` — estado de la compra.

Los errores usan una forma única:
`{"error": {"codigo": "...", "campo": "...", "mensaje": "..."}}` con `400`, `404` o `409`.

## Pruebas

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -t .
```

## Estado

- Lista de películas: lista.
- Detalle de película: lista.
- Buscador en el cliente: listo.
- Cine Club (cartelera, compra simulada y API JSON): listo (fase 2a).

## Datos

100% local y sin base de datos: el catálogo vive en los archivos JSON dentro
de `data/`.
