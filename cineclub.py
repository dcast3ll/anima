"""Blueprint del Cine Club: pantallas web y API JSON.

La lógica vive en `services.cineclub`; aquí solo se traduce HTTP.
"""

from datetime import datetime

from flask import (
    Blueprint,
    abort,
    current_app,
    jsonify,
    redirect,
    render_template,
    request,
    url_for,
)

from services.cineclub import ErrorCineClub, ErrorValidacion

bp = Blueprint("cineclub", __name__)

_DIAS = ("lun", "mar", "mié", "jue", "vie", "sáb", "dom")
_MESES = (
    "ene",
    "feb",
    "mar",
    "abr",
    "may",
    "jun",
    "jul",
    "ago",
    "sep",
    "oct",
    "nov",
    "dic",
)


def _servicio():
    return current_app.config["CINECLUB"]


def _error_json(error):
    return (
        jsonify(
            {
                "error": {
                    "codigo": error.codigo,
                    "campo": error.campo,
                    "mensaje": error.mensaje,
                }
            }
        ),
        error.status,
    )


@bp.app_template_filter("fecha_cine")
def fecha_cine(valor):
    """2026-12-12T18:30:00 -> 'sáb 12 dic 2026 · 18:30'."""
    fecha = datetime.fromisoformat(str(valor))
    dia = _DIAS[fecha.weekday()]
    return (
        f"{dia} {fecha.day} {_MESES[fecha.month - 1]} {fecha.year} · "
        f"{fecha:%H:%M}"
    )


@bp.app_template_filter("precio_bs")
def precio_bs(valor):
    """180.0 -> '180,00 Bs' (formato venezolano)."""
    return (
        f"{float(valor):,.2f} Bs".replace(",", "X").replace(".", ",").replace("X", ".")
    )


# --- Pantallas web ---


@bp.get("/cineclub")
def cartelera():
    return render_template("cineclub_lista.html", funciones=_servicio().listar_funciones())


@bp.get("/cineclub/funcion/<int:funcion_id>")
def funcion(funcion_id):
    try:
        datos = _servicio().obtener_funcion(funcion_id)
    except ErrorCineClub as error:
        abort(error.status)
    return render_template(
        "cineclub_detalle.html", funcion=datos, error=None, formulario={}
    )


@bp.post("/cineclub/funcion/<int:funcion_id>/comprar")
def comprar(funcion_id):
    formulario = request.form.to_dict()
    try:
        entrada = _servicio().comprar_entrada(
            funcion_id=funcion_id,
            cantidad=formulario.get("cantidad"),
            cedula=formulario.get("cedula"),
            telefono=formulario.get("telefono"),
            banco_origen=formulario.get("banco_origen"),
            referencia=formulario.get("referencia"),
        )
    except ErrorCineClub as error:
        try:
            datos = _servicio().obtener_funcion(funcion_id)
        except ErrorCineClub:
            abort(error.status)
        return (
            render_template(
                "cineclub_detalle.html",
                funcion=datos,
                error=error.mensaje,
                formulario=formulario,
            ),
            error.status,
        )

    return redirect(
        url_for("cineclub.entrada", referencia=entrada["referencia"]), code=303
    )


@bp.get("/cineclub/entrada/<referencia>")
def entrada(referencia):
    try:
        datos = _servicio().consultar_entrada(referencia)
    except ErrorCineClub as error:
        abort(error.status)
    return render_template("cineclub_entrada.html", **datos)


# --- API JSON ---


@bp.get("/api/funciones")
def api_funciones():
    funciones = _servicio().listar_funciones(
        pelicula=request.args.get("pelicula"), fecha=request.args.get("fecha")
    )
    return jsonify(funciones)


@bp.get("/api/funciones/<int:funcion_id>")
def api_funcion(funcion_id):
    try:
        return jsonify(_servicio().obtener_funcion(funcion_id))
    except ErrorCineClub as error:
        return _error_json(error)


@bp.get("/api/funciones/<int:funcion_id>/disponibilidad")
def api_disponibilidad(funcion_id):
    try:
        return jsonify(_servicio().disponibilidad(funcion_id))
    except ErrorCineClub as error:
        return _error_json(error)


@bp.post("/api/entradas")
def api_comprar():
    datos = request.get_json(silent=True)
    if not isinstance(datos, dict):
        error = ErrorValidacion(
            "El cuerpo de la petición debe ser un objeto JSON con la compra."
        )
        return _error_json(error)

    try:
        entrada = _servicio().comprar_entrada(
            funcion_id=datos.get("funcion_id"),
            cantidad=datos.get("cantidad"),
            cedula=datos.get("cedula"),
            telefono=datos.get("telefono"),
            banco_origen=datos.get("banco_origen"),
            referencia=datos.get("referencia"),
        )
    except ErrorCineClub as error:
        return _error_json(error)

    return (
        jsonify(
            {
                "entrada": entrada,
                "funcion": _servicio().obtener_funcion(entrada["funcion_id"]),
            }
        ),
        201,
    )


@bp.get("/api/entradas/<referencia>")
def api_entrada(referencia):
    try:
        return jsonify(_servicio().consultar_entrada(referencia))
    except ErrorCineClub as error:
        return _error_json(error)
