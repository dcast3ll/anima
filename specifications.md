# Anima Cinema — specifications.md

## Proyecto

- **Nombre:** Anima Cinema. Versión corta del logo: **Anima**, sin tilde (está en italiano).
- **Origen del nombre:** juego de palabras con "Asa Nisi Masa", la palabra mágica de la infancia de Guido en *8½* de Fellini, que se resuelve en **a-ni-ma**: el alma.
- **Logo:** versión marquesina de cine (Anima en crema itálica con sombra magenta, CINEMA en rosa slab-serif, fondo ciruela con bombillos). El asset es `logo.jpg` y se muestra en el header de la lista.
- **Carpeta raíz:** `anima/`

## Visión

Proyecto de aprendizaje que nace **didáctico** y se gradúa a **funcional**.

- **Fase 1 (didáctica):** el objetivo real es aprender Git de verdad. David ejecuta personalmente cada comando; la IA solo guía.
- **Fase 2 (funcional):** una vez dominado Git, el proyecto pasa a ser un producto normal que evoluciona: nuevas features, y más adelante hello-worlds de MCP y RAG.

## Qué hace (v1)

Catálogo local de cine de autor con dos pantallas:

1. **Lista de películas** con un buscador que filtra sin recargar la página. Filtra por título, director y año, insensible a mayúsculas y tildes.
2. **Detalle de película**: ficha completa con su director y festivales relacionados.

## Alcance

- 100% local: corre con `flask run` en la PC. Sin deploy ni hosting.
- Sin login, sin base de datos: los datos viven en archivos JSON.
- El deploy online queda **fuera de alcance** por ahora (posible feature de la fase funcional).

## Datos (3 archivos JSON en `data/`)

- **peliculas.json**: título, título original, año, director, país, idioma, género, sinopsis
- **directores.json**: nombre, país, bio corta, películas en catálogo (`peliculas_en_catalogo[]`)
- **festivales.json**: nombre, ciudad, premios (`premios[]`: `{pelicula, premio, año}`)

Relaciones entre archivos:

- Directores se enlazan por `nombre` con `peliculas.director`.
- "Festivales relacionados" en el detalle = entradas de `premios[]` donde `pelicula == titulo`.

## Tecnología

- Python + Flask, una ruta por pantalla
- `templates/` (Jinja2): `lista.html` y `detalle.html`
- `static/css/estilos.css` — CSS propio, sin framework ni build step; Google Fonts vía `<link>` (Playfair Display Italic para el logo, Roboto Slab para "CINEMA", Inter para el cuerpo)
- `static/js/buscador.js` — el filtro de la lista en el cliente (la pizca de JavaScript)
- `app.py` en la raíz

## Estructura de carpetas

```
anima/
├── app.py
├── cineclub.py
├── specifications.md
├── data/
│   ├── peliculas.json
│   ├── directores.json
│   ├── festivales.json
│   └── cineclub_funciones.json
├── services/
│   └── cineclub.py
├── tests/
│   ├── test_cineclub_servicio.py
│   ├── test_cineclub_api.py
│   └── test_cineclub_web.py
├── templates/
│   ├── lista.html
│   ├── detalle.html
│   ├── cineclub_lista.html
│   ├── cineclub_detalle.html
│   └── cineclub_entrada.html
└── static/
    ├── css/
    │   └── estilos.css
    └── js/
        └── buscador.js
```

## Contrato didáctico (Fase 1)

- David ejecuta personalmente cada comando de Git. La IA solo indica qué comando sigue y explica qué hace.
- Paciencia y repetición las veces que haga falta. Esto es parte del proyecto, no un obstáculo.
- Progresión de Git, cada paso practicado con una mejora real del catálogo:
  1. `init` / `add` / `commit` / `log` / `diff`
  2. `branch` / `switch`
  3. `merge` con un conflicto pequeño provocado a propósito
  4. `push` / `pull` con GitHub
  5. Pull request
  6. Convención de ramas `main` / `develop` / `qa`

## Cine Club (Fase 2a)

Cartelera ficticia, compra simulada con Pago Móvil y control por cupos de sala.
Sin login y sin pagos reales.

**Datos** (`data/`, JSON local):

- `cineclub_funciones.json` — `id`, `pelicula` (título exacto del catálogo), `sala`,
  `fecha_hora` (ISO con offset `-04:00`), `precio` (Bs), `capacidad`.
- `cineclub_entradas.json` — `id` (`ANI-XXXXX`, es el código visible), `funcion_id`,
  `cantidad`, `cedula`, `telefono`, `banco_origen`, `referencia` (mayúsculas),
  `total` (Bs, congelado al comprar), `estado` (`confirmada`), `creado_en`.
  Es estado local y no va a Git.

Disponibilidad = `capacidad - suma de cantidad` de las entradas confirmadas. Una función
con `disponibles = 0` se marca `agotada`.

**Validaciones (en el servicio, no en la plantilla):** cantidad entera 1–6; banco de la
lista fija (Banesco, Mercantil, Provincial, Banco de Venezuela, BNC, Banplus,
Bicentenario, Banco Exterior, Otro); referencia de 4 a 12 caracteres alfanuméricos,
única; cupo suficiente; cédula y teléfono no vacíos.

**API:** `/api/funciones`, `/api/funciones/<id>`, `/api/funciones/<id>/disponibilidad`,
`POST /api/entradas` (responde `{entrada, funcion}`), `/api/entradas/<referencia>`.
Errores: `{"error": {"codigo", "campo", "mensaje"}}` con `validacion` (400),
`no_existe` (404), `sin_cupo` y `referencia_duplicada` (409).

**Web:** `/cineclub` (cartelera), `/cineclub/funcion/<id>` (ficha y formulario),
`POST /cineclub/funcion/<id>/comprar` (303 a la confirmación) y
`/cineclub/entrada/<referencia>` (código, referencia y total).

**Tests:** `tests/` con `unittest` y el `test_client` de Flask. Comando:
`.\.venv\Scripts\python.exe -m unittest discover -s tests -t .`

## Fase 2 (funcional)

- Arranca cuando David domine la progresión de Git.
- La IA retoma los commits y el ritmo normal de desarrollo.
- El proyecto evoluciona: nuevas features del catálogo y, más adelante, hello-worlds de MCP y RAG.

## Fuera de alcance (v1)

- Base de datos
- Login / usuarios
- Deploy
