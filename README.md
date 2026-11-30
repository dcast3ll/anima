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
- `data/` — datos del catálogo en JSON: `peliculas`, `directores` y `festivales`.
- `templates/` — plantillas Jinja2: `lista.html` y `detalle.html`.
- `static/` — CSS propio y logo.

## Estado

- Lista de películas: lista.
- Detalle de película: lista.
- Buscador en el cliente: pendiente.

## Datos

100% local y sin base de datos: el catálogo vive en los archivos JSON dentro
de `data/`.
