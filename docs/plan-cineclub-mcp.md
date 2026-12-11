# Plan — Cine Club + MCP (Anima Cinema · Fase 2)

## Contexto
- Proyecto: **Anima Cinema** — Flask, 100% local, datos JSON. Catálogo de cine de autor
  con lista + detalle + buscador + favoritos + orden.
- Repo: https://github.com/dcast3ll/anima
- Ramas: `main` (protegida, solo PR), `develop` (integración), `qa` (pre-release).
- Estado: app **v0.1.1**. `main` c3acb11 · `qa` 6a7c177 · `develop` 04fd881.
- Objetivo de la fase: **aprender MCP** con un feature real, sin distraerse con infraestructura.

## Objetivo
Añadir un **Cine Club ficticio** dentro de Anima:
- Cartelera/horarios y compra de entradas **simulada** con Pago Móvil (VE).
- Control por **cupos de sala** (sin selección de asientos).
- **APIs** sencillas.
- Servidor **MCP** (local, `stdio`) que exponga las mismas capacidades.
- Luego **deploy** (VPS) y MCP remoto (`streamable HTTP`).

## Decisiones
- Almacenamiento v1: **JSON local** (migración a Supabase en el deploy).
- **Capa de servicio única** (`services/cineclub.py`) compartida por Flask y MCP.
- Compra simulada, **auto-confirmada**; `referencia` única.
- **Blueprint Flask** `cineclub` para separar rutas web y `/api`.
- Sin pagos reales; no hay autenticación de usuarios en v1.

## Arquitectura
- Flask (web + API) → `services/cineclub.py` → storage (JSON ahora / Supabase después).
- Servidor MCP (FastMCP, Python) → `services/cineclub.py` (misma lógica).
- Transporte MCP: `stdio` (local) → `streamable HTTP` (deploy).

## Modelo de datos (JSON)
### `data/cineclub_funciones.json`
`id`, `pelicula`, `sala`, `fecha_hora` (ISO), `precio`, `capacidad`

### `data/cineclub_entradas.json`
`id`, `funcion_id`, `cantidad`, `cedula`, `telefono`, `banco_origen`, `referencia`,
`estado`, `creado_en`

- Disponibilidad = `capacidad - sum(cantidad de entradas confirmadas de la función)`.

## API (v1)
- `GET /api/funciones` → lista con `disponibles`.
- `GET /api/funciones/<id>` → detalle + `disponibles`.
- `GET /api/funciones/<id>/disponibilidad` → `{capacidad, vendidas, disponibles}`.
- `POST /api/entradas` → compra simulada.
  Body: `{funcion_id, cantidad, cedula, telefono, banco_origen, referencia}`.
  Valida cupo y `referencia` única; devuelve entrada + código.
- `GET /api/entradas/<referencia>` → estado de la compra.
- Errores: `400` validación · `404` no existe · `409` sin cupo / referencia duplicada.

## Tools MCP
- `listar_funciones(pelicula?, fecha?)`
- `consultar_disponibilidad(funcion_id)`
- `comprar_entrada(funcion_id, cantidad, cedula, telefono, banco_origen, referencia)`
- `consultar_entrada(referencia)`

## UI (Cine Club)
- Opción "Cine Club" en el menú de la home.
- Pantalla de cartelera (funciones con disponibles).
- Detalle de función + formulario de compra (Pago Móvil simulado: cédula, teléfono,
  banco origen, referencia).
- Confirmación con código de entrada.
- Reutiliza la identidad visual (paleta y fuentes).

## Fases y tareas

### Fase 2a — Cine Club web + JSON + APIs
1. Datos semilla `data/cineclub_funciones.json` (funciones ficticias del catálogo).
2. `services/cineclub.py`: cargar/guardar JSON, listar, disponibilidad, comprar (validaciones).
3. Blueprint `cineclub`: rutas web (cartelera, detalle) + `/api/*`.
4. Templates `cineclub_lista.html`, `cineclub_detalle.html`; estilos.
5. Enlace "Cine Club" en la lista principal.
6. Verificación con `test_client` (200 + casos límite de cupo/referencia).

**Criterio de aceptación:** se listan funciones, se compra dentro del cupo, se rechaza
sin cupo o con referencia duplicada, y se consulta por referencia.

### Fase 2b — MCP local
1. `mcp_server.py` con FastMCP; tools mapeadas a `services`.
2. Probar con **MCP Inspector** o **Claude Desktop** (`stdio`).
3. Documentar cómo conectarlo.

**Criterio:** el cliente MCP lista funciones y compra una entrada (simulada) de punta a punta.

### Fase 2c — Deploy + MCP remoto
1. Supabase: tablas `funciones` y `entradas`; migrar la capa de storage.
2. Deploy Flask en el VPS (Caddy para HTTPS).
3. MCP remoto `streamable HTTP` + token.
4. Conectar cliente remoto.

**Criterio:** API pública y MCP remoto funcionan con persistencia.

## Git (Fase 2)
- La IA ejecuta ramas/commits y te informa de las movidas.
- Flujo: `feature → develop → qa → main` (`main` protegida).
- Para que la IA cree/mergee PRs sola: instalar `gh` (GitHub CLI) y autenticar.
  Si no, los merges a `main` los confirmas tú en la web.

## Supuestos / a validar
- Pago Móvil simulado: aceptamos cualquier referencia no vacía y única.
- Salas y horarios ficticios; definir moneda (USD o Bs).
- Sin login de usuarios en v1; consulta de compra por `referencia`.

## Próximo paso
Empezar **Fase 2a** en la sesión nueva (JSON local).
