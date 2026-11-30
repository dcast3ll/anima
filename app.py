import json
from pathlib import Path

from flask import Flask, render_template

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"

app = Flask(__name__)


def cargar_json(nombre):
    with (DATA_DIR / nombre).open(encoding="utf-8") as archivo:
        return json.load(archivo)


@app.route("/")
def lista():
    peliculas = cargar_json("peliculas.json")
    return render_template("lista.html", peliculas=peliculas)


if __name__ == "__main__":
    app.run(debug=True)
