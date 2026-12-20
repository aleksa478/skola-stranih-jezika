from flask import render_template, request, redirect, url_for, flash
from datetime import date
from models import db, TerminKursa, Kurs, Predavac, Upis, Polaznik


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

    kurs = None
    predavac = None

    try:
        id_kursa = int(forma["id_kursa"])

        if 1 <= id_kursa <= 2147483647:
            kurs = db.session.get(Kurs, id_kursa)

        if kurs is None:
            greske.append("Izabrani kurs ne postoji.")

    except ValueError:
        greske.append("Izaberite kurs.")

    try:
        id_predavaca = int(forma["id_predavaca"])

        if 1 <= id_predavaca <= 2147483647:
            predavac = db.session.get(Predavac, id_predavaca)

        if predavac is None:
            greske.append("Izabrani predavač ne postoji.")

    except ValueError:
        greske.append("Izaberite predavača.")

    if kurs is not None and predavac is not None:

        if kurs not in predavac.kursevi:
            greske.append(
                "Izabrani predavač nije dodeljen izabranom kursu."
            )

    try:
        datum_pocetka = date.fromisoformat(
            forma["datum_pocetka"]
        )

        datum_zavrsetka = date.fromisoformat(
            forma["datum_zavrsetka"]
        )

        if datum_zavrsetka < datum_pocetka:
            greske.append(
                "Datum završetka ne može biti pre datuma početka."
            )

    except ValueError:
        greske.append("Unesite ispravne datume.")

    try:
        kapacitet = int(forma["kapacitet"])

        if not 1 <= kapacitet <= 2147483647:
            greske.append(
                "Maksimalan broj polaznika nije ispravan."
            )

    except ValueError:
        greske.append(
            "Maksimalan broj polaznika mora biti ceo broj."
        )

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
        db.select(Kurs).order_by(Kurs.jezik, Kurs.nivo)
    ).all()

    predavaci = db.session.scalars(
        db.select(Predavac).order_by(
            Predavac.prezime, Predavac.ime
        )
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
                    flash("Termin kursa je uspešno dodat.")
                    return redirect(url_for("termini"), code=303)

                greske.append("Čuvanje termina nije uspelo.")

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
                        "Kapacitet ne može biti manji od broja prijava."
                    )

                if broj_upisa > 0 and podaci["id_kursa"] != termin.id_kursa:
                    greske.append(
                        "Kurs se ne može promeniti nakon prijave polaznika."
                    )

            if not greske:

                termin.id_kursa = podaci["id_kursa"]
                termin.id_predavaca = podaci["id_predavaca"]
                termin.datum_pocetka = podaci["datum_pocetka"]
                termin.datum_zavrsetka = podaci["datum_zavrsetka"]
                termin.kapacitet = podaci["kapacitet"]
                termin.status_termina = podaci["status_termina"]

                if sacuvaj_promene():
                    flash("Termin kursa je uspešno izmenjen.")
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


    @app.route("/termini/<int:id_termina>/polaznici")
    def spisak_polaznika(id_termina):

        termin = db.get_or_404(TerminKursa, id_termina)

        kurs = db.get_or_404(Kurs, termin.id_kursa)

        predavac = db.get_or_404(
            Predavac, termin.id_predavaca
        )

        upit = (
            db.select(Polaznik)
            .join(
                Upis,
                Polaznik.id_polaznika == Upis.id_polaznika
            )
            .where(
                Upis.id_termina == id_termina,
                Upis.status_upisa == "Upisan"
            )
            .order_by(
                Polaznik.prezime,
                Polaznik.ime
            )
        )

        polaznici = db.session.scalars(upit).all()

        broj_na_cekanju = db.session.scalar(
            db.select(db.func.count(Upis.id_upisa))
            .where(
                Upis.id_termina == id_termina,
                Upis.status_upisa == "Na cekanju"
            )
        )

        ukupan_broj_prijava = db.session.scalar(
            db.select(db.func.count(Upis.id_upisa))
            .where(
                Upis.id_termina == id_termina
            )
        )

        slobodna_mesta = max(
            0, termin.kapacitet - ukupan_broj_prijava
        )

        return render_template(
            "spisak_polaznika.html",
            termin=termin,
            kurs=kurs,
            predavac=predavac,
            polaznici=polaznici,
            broj_na_cekanju=broj_na_cekanju,
            slobodna_mesta=slobodna_mesta
        )