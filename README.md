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
- `mcp_server.py` — servidor MCP local (stdio) con las tools del Cine Club.
- `opencode.json` — registra el servidor MCP para que OpenCode lo conecte.
- `services/cineclub.py` — lógica compartida del Cine Club sobre JSON local.
- `scripts/probar_mcp.py` — cliente de prueba por stdio.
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

## Servidor MCP local

El Cine Club también está expuesto por MCP (`stdio`), reutilizando el mismo servicio y
el mismo JSON que la web. Las herramientas son `listar_funciones`,
`consultar_disponibilidad`, `comprar_entrada` y `consultar_entrada`; los errores de
negocio (sin cupo, referencia duplicada, función inexistente) llegan al cliente como
error de la tool, con su mensaje.

El servidor se puede lanzar a mano (habla MCP por `stdin`/`stdout`, no es una web):

```powershell
.\.venv\Scripts\python.exe mcp_server.py
```

### Conectarlo a OpenCode

El repositorio incluye `opencode.json`, que registra el servidor para este proyecto con
la ruta relativa al venv. Al abrir el proyecto, OpenCode lo conecta y expone las cuatro
herramientas.

Para registrarlo a mano en otro equipo:

```powershell
opencode mcp add anima-cineclub -- .venv\Scripts\python.exe mcp_server.py
opencode mcp list
```

### Prueba de humo

Sin Node ni clientes externos: levanta el servidor, lista funciones, compra una entrada
y la consulta sobre datos temporales.

```powershell
.\.venv\Scripts\python.exe scripts\probar_mcp.py
```

### Claude Desktop (alternativa)

Si lo usas, en `claude_desktop_config.json`:

```json
{
  "mcpServers": {
    "anima-cineclub": {
      "command": "C:\\web\\anima\\.venv\\Scripts\\python.exe",
      "args": ["C:\\web\\anima\\mcp_server.py"]
    }
  }
}
```

El servidor lee los datos de `data/`; para usar otra carpeta, define `ANIMA_DATA_DIR`.
Los logs van a `stderr` para no romper el protocolo.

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
