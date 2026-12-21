from rute_administratora import registruj_rute_administratora
from rute_termina import registruj_rute_termina
from rute_kurseva import registruj_rute_kurseva
from rute_predavaca import registruj_rute_predavaca
from rute_upisa import registruj_rute_upisa
from rute_uplata import registruj_rute_uplata

from flask import Flask, render_template, request, redirect, url_for, flash
from flask_wtf.csrf import CSRFProtect
from sqlalchemy import URL
from sqlalchemy.exc import SQLAlchemyError
from datetime import date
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

app.config["SESSION_COOKIE_HTTPONLY"] = True
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"

db.init_app(app)
csrf = CSRFProtect(app)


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


@app.route("/polaznici")
def polaznici():
    pretraga = request.args.get("pretraga", "").strip()

    upit = db.select(Polaznik)

    if pretraga:
        upit = upit.where(
            db.or_(
                Polaznik.ime.ilike(f"%{pretraga}%"),
                Polaznik.prezime.ilike(f"%{pretraga}%"),
                Polaznik.email.ilike(f"%{pretraga}%")
            )
        )

    upit = upit.order_by(Polaznik.prezime, Polaznik.ime)

    lista_polaznika = db.session.scalars(upit).all()

    return render_template(
        "polaznici.html",
        polaznici=lista_polaznika,
        pretraga=pretraga
    )


def procitaj_formu_polaznika():
    return {
        "ime": request.form.get("ime", "").strip(),
        "prezime": request.form.get("prezime", "").strip(),
        "telefon": request.form.get("telefon", "").strip(),
        "email": request.form.get("email", "").strip().lower(),
        "datum_rodjenja": request.form.get("datum_rodjenja", "")
    }


def proveri_formu_polaznika(forma, id_polaznika=None):
    greske = []

    if not forma["ime"] or len(forma["ime"]) > 50:
        greske.append("Ime mora imati od 1 do 50 znakova.")

    if not forma["prezime"] or len(forma["prezime"]) > 50:
        greske.append("Prezime mora imati od 1 do 50 znakova.")

    if len(forma["telefon"]) > 30:
        greske.append("Telefon ne sme imati vise od 30 znakova.")

    email = forma["email"]
    delovi = email.split("@")

    if (
        len(email) > 120
        or len(delovi) != 2
        or not all(delovi)
        or any(c.isspace() for c in email)
    ):
        greske.append("Unesite ispravnu e-mail adresu.")

    else:
        upit = db.select(Polaznik).where(
            Polaznik.email == email
        )

        if id_polaznika is not None:
            upit = upit.where(
                Polaznik.id_polaznika != id_polaznika
            )

        postojeci = db.session.scalar(upit)

        if postojeci:
            greske.append(
                "Polaznik sa ovom e-mail adresom vec postoji."
            )

    datum_rodjenja = None

    if forma["datum_rodjenja"]:
        try:
            datum_rodjenja = date.fromisoformat(
                forma["datum_rodjenja"]
            )

            if datum_rodjenja > date.today():
                greske.append(
                    "Datum rodjenja ne moze biti u buducnosti."
                )

        except ValueError:
            greske.append("Datum rodjenja nije ispravan.")

    podaci = {
        "ime": forma["ime"],
        "prezime": forma["prezime"],
        "telefon": forma["telefon"] or None,
        "email": email,
        "datum_rodjenja": datum_rodjenja
    }

    return podaci, greske


def sacuvaj_promene():
    try:
        db.session.commit()
        return True

    except SQLAlchemyError:
        db.session.rollback()
        app.logger.exception("Greska pri cuvanju podataka.")
        return False


@app.route("/polaznici/novi", methods=["GET", "POST"])
def novi_polaznik():

    forma = {
        "ime": "",
        "prezime": "",
        "telefon": "",
        "email": "",
        "datum_rodjenja": ""
    }

    greske = []

    if request.method == "POST":

        forma = procitaj_formu_polaznika()
        podaci, greske = proveri_formu_polaznika(forma)

        if not greske:

            polaznik = Polaznik(**podaci)

            db.session.add(polaznik)

            if sacuvaj_promene():
                flash("Polaznik je uspesno dodat.")
                return redirect(url_for("polaznici"), code=303)

            greske.append("Cuvanje podataka nije uspelo.")

            return render_template(
                "forma_polaznika.html",
                naslov="Dodavanje polaznika",
                forma=forma,
                greske=greske
            ), 500

    return render_template(
        "forma_polaznika.html",
        naslov="Dodavanje polaznika",
        forma=forma,
        greske=greske
    ), (400 if greske else 200)


@app.route(
    "/polaznici/<int:id_polaznika>/izmena",
    methods=["GET", "POST"]
)
def izmeni_polaznika(id_polaznika):

    polaznik = db.get_or_404(Polaznik, id_polaznika)

    forma = {
        "ime": polaznik.ime,
        "prezime": polaznik.prezime,
        "telefon": polaznik.telefon or "",
        "email": polaznik.email,
        "datum_rodjenja": (
            polaznik.datum_rodjenja.isoformat()
            if polaznik.datum_rodjenja else ""
        )
    }

    greske = []

    if request.method == "POST":

        forma = procitaj_formu_polaznika()

        podaci, greske = proveri_formu_polaznika(
            forma, id_polaznika
        )

        if not greske:

            polaznik.ime = podaci["ime"]
            polaznik.prezime = podaci["prezime"]
            polaznik.telefon = podaci["telefon"]
            polaznik.email = podaci["email"]
            polaznik.datum_rodjenja = podaci["datum_rodjenja"]

            if sacuvaj_promene():
                flash("Podaci polaznika su uspesno izmenjeni.")
                return redirect(url_for("polaznici"), code=303)

            greske.append("Izmena podataka nije uspela.")

            return render_template(
                "forma_polaznika.html",
                naslov="Izmena polaznika",
                forma=forma,
                greske=greske
            ), 500

    return render_template(
        "forma_polaznika.html",
        naslov="Izmena polaznika",
        forma=forma,
        greske=greske
    ), (400 if greske else 200)


@app.route(
    "/polaznici/<int:id_polaznika>/brisanje",
    methods=["GET", "POST"]
)
def obrisi_polaznika(id_polaznika):

    polaznik = db.get_or_404(Polaznik, id_polaznika)

    if request.method == "POST":

        postojeci_upis = db.session.scalar(
            db.select(Upis.id_upisa)
            .where(Upis.id_polaznika == id_polaznika)
            .limit(1)
        )

        if postojeci_upis is not None:
            return render_template(
                "brisanje_polaznika.html",
                polaznik=polaznik,
                greska="Polaznik ima evidentirane upise i ne moze biti obrisan."
            ), 409

        db.session.delete(polaznik)

        if sacuvaj_promene():
            flash("Polaznik je uspesno obrisan.")
            return redirect(url_for("polaznici"), code=303)

        return render_template(
            "brisanje_polaznika.html",
            polaznik=polaznik,
            greska="Brisanje polaznika nije uspelo."
        ), 500

    return render_template(
        "brisanje_polaznika.html",
        polaznik=polaznik,
        greska=None
    )


registruj_rute_predavaca(app, sacuvaj_promene)

registruj_rute_kurseva(app, sacuvaj_promene)

registruj_rute_termina(app, sacuvaj_promene)

registruj_rute_upisa(app, sacuvaj_promene)

registruj_rute_uplata(app)

registruj_rute_administratora(app, sacuvaj_promene)


if __name__ == "__main__":
    app.run(debug=True)