from flask import render_template, request, redirect, url_for, flash
from datetime import date
from models import db, TerminKursa, Kurs, Predavac, Upis


def procitaj_formu_termina():

    return {
        "id_kursa": request.form.get("id_kursa", "").strip(),
        "id_predavaca": request.form.get("id_predavaca", "").strip(),
        "datum_pocetka": request.form.get("datum_pocetka", ""),
        "datum_zavrsetka": request.form.get("datum_zavrsetka", ""),
        "kapacitet": request.form.get("kapacitet", "").strip(),
        "status_termina": request.form.get("status_termina", "")
    }


def proveri_formu_termina(forma):

    greske = []

    id_kursa = None
    id_predavaca = None
    datum_pocetka = None
    datum_zavrsetka = None
    kapacitet = None

    try:
        id_kursa = int(forma["id_kursa"])

        if (
            not 1 <= id_kursa <= 2147483647
            or db.session.get(Kurs, id_kursa) is None
        ):
            greske.append("Izabrani kurs ne postoji.")

    except ValueError:
        greske.append("Izaberite kurs.")


    try:
        id_predavaca = int(forma["id_predavaca"])

        if (
            not 1 <= id_predavaca <= 2147483647
            or db.session.get(Predavac, id_predavaca) is None
        ):
            greske.append("Izabrani predavac ne postoji.")

    except ValueError:
        greske.append("Izaberite predavaca.")


    try:
        datum_pocetka = date.fromisoformat(
            forma["datum_pocetka"]
        )

        datum_zavrsetka = date.fromisoformat(
            forma["datum_zavrsetka"]
        )

        if datum_zavrsetka < datum_pocetka:
            greske.append(
                "Datum zavrsetka ne moze biti pre datuma pocetka."
            )

    except ValueError:
        greske.append("Unesite ispravne datume.")


    try:
        kapacitet = int(forma["kapacitet"])

        if not 1 <= kapacitet <= 2147483647:
            greske.append("Kapacitet grupe nije ispravan.")

    except ValueError:
        greske.append("Kapacitet mora biti ceo broj.")


    dozvoljeni_statusi = ["Otvoren", "Zatvoren", "Završen"]

    if forma["status_termina"] not in dozvoljeni_statusi:
        greske.append("Izaberite ispravan status termina.")


    podaci = {
        "id_kursa": id_kursa,
        "id_predavaca": id_predavaca,
        "datum_pocetka": datum_pocetka,
        "datum_zavrsetka": datum_zavrsetka,
        "kapacitet": kapacitet,
        "status_termina": forma["status_termina"]
    }

    return podaci, greske


def prikazi_formu_termina(naslov, forma, greske, status=200):

    kursevi = db.session.scalars(
        db.select(Kurs).order_by(Kurs.naziv)
    ).all()

    predavaci = db.session.scalars(
        db.select(Predavac).order_by(Predavac.prezime)
    ).all()

    return render_template(
        "forma_termina.html",
        naslov=naslov,
        forma=forma,
        greske=greske,
        kursevi=kursevi,
        predavaci=predavaci
    ), status


def registruj_rute_termina(app, sacuvaj_promene):

    @app.route("/termini")
    def termini():

        upit = (
            db.select(TerminKursa, Kurs, Predavac)
            .join(Kurs, TerminKursa.id_kursa == Kurs.id_kursa)
            .join(
                Predavac,
                TerminKursa.id_predavaca == Predavac.id_predavaca
            )
            .order_by(TerminKursa.datum_pocetka)
        )

        lista_termina = db.session.execute(upit).all()

        return render_template(
            "termini.html",
            termini=lista_termina
        )


    @app.route("/termini/novi", methods=["GET", "POST"])
    def novi_termin():

        forma = {
            "id_kursa": "",
            "id_predavaca": "",
            "datum_pocetka": "",
            "datum_zavrsetka": "",
            "kapacitet": "",
            "status_termina": "Otvoren"
        }

        greske = []

        if request.method == "POST":

            forma = procitaj_formu_termina()
            podaci, greske = proveri_formu_termina(forma)

            if not greske:

                termin = TerminKursa(**podaci)
                db.session.add(termin)

                if sacuvaj_promene():
                    flash("Termin kursa je uspesno dodat.")
                    return redirect(url_for("termini"), code=303)

                greske.append("Cuvanje termina nije uspelo.")

                return prikazi_formu_termina(
                    "Dodavanje termina", forma, greske, 500
                )

        return prikazi_formu_termina(
            "Dodavanje termina",
            forma,
            greske,
            400 if greske else 200
        )


    @app.route(
        "/termini/<int:id_termina>/izmena",
        methods=["GET", "POST"]
    )
    def izmeni_termin(id_termina):

        termin = db.get_or_404(TerminKursa, id_termina)

        forma = {
            "id_kursa": str(termin.id_kursa),
            "id_predavaca": str(termin.id_predavaca),
            "datum_pocetka": termin.datum_pocetka.isoformat(),
            "datum_zavrsetka": termin.datum_zavrsetka.isoformat(),
            "kapacitet": str(termin.kapacitet),
            "status_termina": termin.status_termina
        }

        greske = []

        if request.method == "POST":

            forma = procitaj_formu_termina()
            podaci, greske = proveri_formu_termina(forma)

            if not greske:

                broj_upisa = db.session.scalar(
                    db.select(db.func.count(Upis.id_upisa))
                    .where(Upis.id_termina == id_termina)
                )

                if podaci["kapacitet"] < broj_upisa:
                    greske.append(
                        "Kapacitet ne moze biti manji od broja prijava."
                    )

                if broj_upisa > 0 and podaci["id_kursa"] != termin.id_kursa:
                    greske.append(
                        "Kurs se ne moze promeniti nakon prijave polaznika."
                    )

            if not greske:

                termin.id_kursa = podaci["id_kursa"]
                termin.id_predavaca = podaci["id_predavaca"]
                termin.datum_pocetka = podaci["datum_pocetka"]
                termin.datum_zavrsetka = podaci["datum_zavrsetka"]
                termin.kapacitet = podaci["kapacitet"]
                termin.status_termina = podaci["status_termina"]

                if sacuvaj_promene():
                    flash("Termin kursa je uspesno izmenjen.")
                    return redirect(url_for("termini"), code=303)

                greske.append("Izmena termina nije uspela.")

                return prikazi_formu_termina(
                    "Izmena termina", forma, greske, 500
                )

        return prikazi_formu_termina(
            "Izmena termina",
            forma,
            greske,
            400 if greske else 200
        )