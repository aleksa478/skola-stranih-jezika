from flask import Flask, render_template
from sqlalchemy import URL
from models import db, Polaznik, Predavac, Kurs, Upis

app = Flask(__name__, instance_relative_config=True)

app.config.from_pyfile("config.py")

app.config["SQLALCHEMY_DATABASE_URI"] = URL.create(
    "mysql+pymysql",
    username=app.config["DB_USER"],
    password=app.config["DB_PASSWORD"],
    host=app.config["DB_HOST"],
    port=app.config["DB_PORT"],
    database=app.config["DB_NAME"],
    query={"charset": "utf8mb4"}
)

app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db.init_app(app)


@app.cli.command("init-db")
def init_db():
    db.create_all()
    print("Tabele su uspesno kreirane.")


@app.route("/")
def pocetna():
    broj_polaznika = db.session.scalar(
        db.select(db.func.count(Polaznik.id_polaznika))
    )

    broj_predavaca = db.session.scalar(
        db.select(db.func.count(Predavac.id_predavaca))
    )

    broj_kurseva = db.session.scalar(
        db.select(db.func.count(Kurs.id_kursa))
    )

    broj_upisa = db.session.scalar(
        db.select(db.func.count(Upis.id_upisa))
    )

    return render_template(
        "pocetna.html",
        broj_polaznika=broj_polaznika,
        broj_predavaca=broj_predavaca,
        broj_kurseva=broj_kurseva,
        broj_upisa=broj_upisa
    )


if __name__ == "__main__":
    app.run(debug=True)