from flask import render_template, request, redirect, url_for, flash
from models import db, Predavac, Kurs, TerminKursa


def procitaj_formu_predavaca():
    return {
        "ime": request.form.get("ime", "").strip(),
        "prezime": request.form.get("prezime", "").strip(),
        "email": request.form.get("email", "").strip().lower(),
        "telefon": request.form.get("telefon", "").strip(),
        "id_kurseva": request.form.getlist("id_kurseva")
    }


def proveri_formu_predavaca(forma, id_predavaca=None):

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

        upit = db.select(Predavac).where(
            Predavac.email == email
        )

        if id_predavaca is not None:
            upit = upit.where(
                Predavac.id_predavaca != id_predavaca
            )

        if db.session.scalar(upit):
            greske.append(
                "Predavac sa ovom e-mail adresom vec postoji."
            )

    podaci = {
        "ime": forma["ime"],
        "prezime": forma["prezime"],
        "email": email,
        "telefon": forma["telefon"] or None
    }

    return podaci, greske


def ucitaj_kurseve():

    return db.session.scalars(
        db.select(Kurs).order_by(Kurs.jezik, Kurs.nivo)
    ).all()


def proveri_kurseve(forma, svi_kursevi, id_predavaca=None):

    greske = []

    dostupni = {
        str(k.id_kursa): k for k in svi_kursevi
    }

    izabrani = [
        k for k in svi_kursevi
        if str(k.id_kursa) in forma["id_kurseva"]
    ]

    if any(
        id_kursa not in dostupni
        for id_kursa in forma["id_kurseva"]
    ):
        greske.append("Izabran je nepostojeci kurs.")

    if not izabrani:
        greske.append("Izaberite najmanje jedan kurs.")

    if id_predavaca is not None:

        postojeci_termini = db.session.scalars(
            db.select(TerminKursa.id_kursa)
            .where(TerminKursa.id_predavaca == id_predavaca)
            .distinct()
        ).all()

        izabrani_id = {k.id_kursa for k in izabrani}

        if any(
            id_kursa not in izabrani_id
            for id_kursa in postojeci_termini
        ):
            greske.append(
                "Ne mozete ukloniti kurs za koji predavac "
                "ima evidentiran termin."
            )

    return izabrani, greske


def registruj_rute_predavaca(app, sacuvaj_promene):

    @app.route("/predavaci")
    def predavaci():

        pretraga = request.args.get("pretraga", "").strip()

        upit = db.select(Predavac)

        if pretraga:
            upit = upit.where(
                db.or_(
                    Predavac.ime.ilike(f"%{pretraga}%"),
                    Predavac.prezime.ilike(f"%{pretraga}%"),
                    Predavac.email.ilike(f"%{pretraga}%")
                )
            )

        upit = upit.order_by(Predavac.prezime, Predavac.ime)

        lista_predavaca = db.session.scalars(upit).all()

        return render_template(
            "predavaci.html",
            predavaci=lista_predavaca,
            pretraga=pretraga
        )


    @app.route("/predavaci/novi", methods=["GET", "POST"])
    def novi_predavac():

        svi_kursevi = ucitaj_kurseve()

        forma = {
            "ime": "",
            "prezime": "",
            "email": "",
            "telefon": "",
            "id_kurseva": []
        }

        greske = []

        if request.method == "POST":

            forma = procitaj_formu_predavaca()

            podaci, greske = proveri_formu_predavaca(forma)

            izabrani_kursevi, greske_kurseva = proveri_kurseve(
                forma, svi_kursevi
            )

            greske.extend(greske_kurseva)

            if not greske:

                predavac = Predavac(**podaci)
                predavac.kursevi = izabrani_kursevi

                db.session.add(predavac)

                if sacuvaj_promene():
                    flash("Predavac je uspesno dodat.")
                    return redirect(url_for("predavaci"), code=303)

                greske.append("Cuvanje predavaca nije uspelo.")

                return render_template(
                    "forma_predavaca.html",
                    naslov="Dodavanje predavaca",
                    forma=forma,
                    kursevi=svi_kursevi,
                    greske=greske
                ), 500

        return render_template(
            "forma_predavaca.html",
            naslov="Dodavanje predavaca",
            forma=forma,
            kursevi=svi_kursevi,
            greske=greske
        ), (400 if greske else 200)


    @app.route(
        "/predavaci/<int:id_predavaca>/izmena",
        methods=["GET", "POST"]
    )
    def izmeni_predavaca(id_predavaca):

        predavac = db.get_or_404(Predavac, id_predavaca)

        svi_kursevi = ucitaj_kurseve()

        postojeci_termini = db.session.scalars(
            db.select(TerminKursa.id_kursa)
            .where(TerminKursa.id_predavaca == id_predavaca)
            .distinct()
        ).all()

        povezani_id = {k.id_kursa for k in predavac.kursevi}
        povezani_id.update(postojeci_termini)

        forma = {
            "ime": predavac.ime,
            "prezime": predavac.prezime,
            "email": predavac.email,
            "telefon": predavac.telefon or "",
            "id_kurseva": [str(id_kursa) for id_kursa in povezani_id]
        }

        greske = []

        if request.method == "POST":

            forma = procitaj_formu_predavaca()

            podaci, greske = proveri_formu_predavaca(
                forma, id_predavaca
            )

            izabrani_kursevi, greske_kurseva = proveri_kurseve(
                forma, svi_kursevi, id_predavaca
            )

            greske.extend(greske_kurseva)

            if not greske:

                predavac.ime = podaci["ime"]
                predavac.prezime = podaci["prezime"]
                predavac.email = podaci["email"]
                predavac.telefon = podaci["telefon"]

                predavac.kursevi = izabrani_kursevi

                if sacuvaj_promene():
                    flash("Podaci predavaca su uspesno izmenjeni.")
                    return redirect(url_for("predavaci"), code=303)

                greske.append("Izmena podataka nije uspela.")

                return render_template(
                    "forma_predavaca.html",
                    naslov="Izmena predavaca",
                    forma=forma,
                    kursevi=svi_kursevi,
                    greske=greske
                ), 500

        return render_template(
            "forma_predavaca.html",
            naslov="Izmena predavaca",
            forma=forma,
            kursevi=svi_kursevi,
            greske=greske
        ), (400 if greske else 200)