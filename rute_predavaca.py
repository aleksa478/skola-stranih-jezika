from flask import render_template, request, redirect, url_for, flash
from models import db, Predavac


def procitaj_formu_predavaca():
    return {
        "ime": request.form.get("ime", "").strip(),
        "prezime": request.form.get("prezime", "").strip(),
        "email": request.form.get("email", "").strip().lower(),
        "telefon": request.form.get("telefon", "").strip()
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

        forma = {
            "ime": "",
            "prezime": "",
            "email": "",
            "telefon": ""
        }

        greske = []

        if request.method == "POST":

            forma = procitaj_formu_predavaca()
            podaci, greske = proveri_formu_predavaca(forma)

            if not greske:

                predavac = Predavac(**podaci)
                db.session.add(predavac)

                if sacuvaj_promene():
                    flash("Predavac je uspesno dodat.")
                    return redirect(url_for("predavaci"), code=303)

                greske.append("Cuvanje predavaca nije uspelo.")

                return render_template(
                    "forma_predavaca.html",
                    naslov="Dodavanje predavaca",
                    forma=forma,
                    greske=greske
                ), 500

        return render_template(
            "forma_predavaca.html",
            naslov="Dodavanje predavaca",
            forma=forma,
            greske=greske
        ), (400 if greske else 200)


    @app.route(
        "/predavaci/<int:id_predavaca>/izmena",
        methods=["GET", "POST"]
    )
    def izmeni_predavaca(id_predavaca):

        predavac = db.get_or_404(Predavac, id_predavaca)

        forma = {
            "ime": predavac.ime,
            "prezime": predavac.prezime,
            "email": predavac.email,
            "telefon": predavac.telefon or ""
        }

        greske = []

        if request.method == "POST":

            forma = procitaj_formu_predavaca()

            podaci, greske = proveri_formu_predavaca(
                forma, id_predavaca
            )

            if not greske:

                predavac.ime = podaci["ime"]
                predavac.prezime = podaci["prezime"]
                predavac.email = podaci["email"]
                predavac.telefon = podaci["telefon"]

                if sacuvaj_promene():
                    flash("Podaci predavaca su uspesno izmenjeni.")
                    return redirect(url_for("predavaci"), code=303)

                greske.append("Izmena podataka nije uspela.")

                return render_template(
                    "forma_predavaca.html",
                    naslov="Izmena predavaca",
                    forma=forma,
                    greske=greske
                ), 500

        return render_template(
            "forma_predavaca.html",
            naslov="Izmena predavaca",
            forma=forma,
            greske=greske
        ), (400 if greske else 200)