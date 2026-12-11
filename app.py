import json
from pathlib import Path

from flask import Flask, abort, render_template

from cineclub import bp as cineclub_bp
from services.cineclub import CineClub

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
VERSION_FILE = BASE_DIR / "VERSION"

app = Flask(__name__)
app.config["CINECLUB"] = CineClub(DATA_DIR)
app.register_blueprint(cineclub_bp)


def cargar_json(nombre):
    with (DATA_DIR / nombre).open(encoding="utf-8") as archivo:
        return json.load(archivo)


def leer_version():
    try:
        return VERSION_FILE.read_text(encoding="utf-8").strip()
    except FileNotFoundError:
        return ""


@app.context_processor
def inyectar_version():
    return {"version": leer_version()}


@app.route("/")
def lista():
    peliculas = cargar_json("peliculas.json")
    return render_template("lista.html", peliculas=peliculas)


@app.route("/pelicula/<int:id>")
def detalle(id):
    peliculas = cargar_json("peliculas.json")
    if not 0 <= id < len(peliculas):
        abort(404)
    pelicula = peliculas[id]

    directores = cargar_json("directores.json")
    director = next(
        (d for d in directores if d["nombre"] == pelicula["director"]), None
    )

    festivales = cargar_json("festivales.json")
    premios = [
        {"festival": festival["nombre"], "ciudad": festival["ciudad"], **premio}
        for festival in festivales
        for premio in festival.get("premios", [])
        if premio["pelicula"] == pelicula["titulo"]
    ]

    return render_template(
        "detalle.html", pelicula=pelicula, director=director, premios=premios
    )


if __name__ == "__main__":
    app.run(debug=True)
