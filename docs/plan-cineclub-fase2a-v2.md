# Plan Cine Club Fase 2a — versión simple

Reemplaza al plan extenso del 2026-12-11. El objetivo de la fase es **aprender MCP** (2b);
el Cine Club es el caso de uso, no el producto. Se recorta todo lo que no aporte a eso.

## Decisiones (cerradas por David)

| Pregunta | Decisión | Motivo |
|---|---|---|
| D1 · ¿Ocultar funciones pasadas? | **No** (mostrar todas) | Cero código, la demo no caduca; se retoma en 2c con datos dinámicos |
| D2 · Ruta del POST web | `POST /cineclub/funcion/<id>/comprar` | El id va en la URL, no en un campo oculto |
| D3 · Herramienta de tests | **unittest** (lo que ya funciona) | No se aprende pytest; no se instala nada |
| D4 · Capa de almacenamiento | **No** crear `almacen.py` | No encaja con Supabase; se resolverá en 2c |
| D5 · Ids | **Enteros** (como están) | Ya funcionan; el id de la entrada hace de código |

## Cambios concretos (v1 → final)

Solo seis cosas, todas pequeñas:

1. **`total` en la entrada**, congelado al comprar (`cantidad × precio`). Evita que una
   compra vieja cambie si mañana sube el precio.
2. **Código visible con formato** `ANI-XXXXX` (alfabeto sin caracteres confundibles), en
   vez de seis caracteres hex. El `id` de la entrada **es** el código: un solo campo.
3. **`agotada`** en la lista/detalle de funciones.
4. **Errores de API estructurados**:
   `{"error": {"codigo": "sin_cupo", "campo": "cantidad", "mensaje": "Solo quedan 2 cupos."}}`
   Códigos: `validacion` (400), `no_existe` (404), `sin_cupo` y `referencia_duplicada` (409).
5. **Validaciones en el servicio** (no en la plantilla): cantidad entera 1–6, banco de la
   lista fija, referencia 4–12 alfanuméricos en mayúsculas y única. Cédula y teléfono
   siguen siendo "no vacíos" (suficiente para la demo).
6. **Semilla**: 7 funciones, 3 salas, 4 películas del catálogo, precios 120–180 Bs,
   horarios con `-04:00`, **una función con capacidad 2** para demostrar "agotada".

Además: `POST /api/entradas` responde `{entrada, funcion}`; el POST web responde 303;
enlace "Cine Club" también en el detalle de película; `specifications.md` gana su sección.

## Lo que se descarta (y por qué)

- **Ocultar funciones pasadas**: regla extra + tests con fechas relativas; no aporta a MCP.
- **Cartelera agrupada por día**: cosmético.
- **Sinopsis en la ficha**: cosmético.
- **CSS en archivo aparte**: cosmético; se queda en `estilos.css`.
- **`services/almacen.py`**: abstracción prematura (ver D4).
- **pytest, `requirements-dev.txt`**: no hace falta para la fase.
- **Ids `F-001`/`E-0001`, campos `precio_bs`/`total_bs`, estados `anulada`**: nomenclatura;
  la moneda queda documentada como Bs.
- **Test de concurrencia con threads**: el `threading.Lock` se queda (3 líneas), el test no.
- **Cédula/teléfono con formato venezolano**: regla de producto, no de arquitectura.

## Contrato final

`GET /api/funciones?pelicula=&fecha=` → `[{..., vendidas, disponibles, agotada}]`
`GET /api/funciones/<id>` → `{...}` · 404 `no_existe`
`GET /api/funciones/<id>/disponibilidad` → `{capacidad, vendidas, disponibles}`
`POST /api/entradas` → `201 {entrada, funcion}`
`GET /api/entradas/<referencia>` → `{entrada, funcion}` · 404

Web: `/cineclub`, `/cineclub/funcion/<id>`, `POST /cineclub/funcion/<id>/comprar` (303),
`/cineclub/entrada/<referencia>`. Errores del formulario: se re-renderiza con mensaje y
valores conservados.

## Trabajo (sin prisa: cada bloque se cierra y se reporta)

| Bloque | Qué | Evidencia |
|---|---|---|
| B1 | Semilla nueva + servicio (`total`, código, validaciones, `agotada`, lock) | tests de servicio |
| B2 | API (errores estructurados, `{entrada, funcion}`) | tests de API |
| B3 | Web (303, total en confirmación, enlace en detalle) | tests de web |
| B4 | `specifications.md`, `README.md` | suite completa |

## Git (automático)

Rama `feature/cineclub-contrato-v2` desde `develop`, un commit por bloque, merge `--no-ff`
a `develop`, promoción a `qa`, y **un solo PR** `qa → main` al final. La protección de
`main` se queda como está (PR obligatorio, 0 aprobaciones). `VERSION` 0.2.0.

## Aceptación

Suite verde (≈44 tests), `git status` limpio tras una compra, y en pantalla: compra con
código y total, función de capacidad 2 que se agota, error de referencia duplicada visible.
