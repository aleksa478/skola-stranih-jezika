from flask import render_template, request, redirect, url_for, flash
from decimal import Decimal, InvalidOperation
from models import db, Kurs


def procitaj_formu_kursa():
    return {
        "jezik": request.form.get("jezik", "").strip(),
        "nivo": request.form.get("nivo", "").strip(),
        "cena": request.form.get("cena", "").strip(),
        "opis": request.form.get("opis", "").strip()
    }


def proveri_formu_kursa(forma, id_kursa=None):

    greske = []

    dozvoljeni_nivoi = ["A1", "A2", "B1", "B2", "C1", "C2"]

    if not forma["jezik"] or len(forma["jezik"]) > 50:
        greske.append("Naziv jezika mora imati od 1 do 50 znakova.")

    if forma["nivo"] not in dozvoljeni_nivoi:
        greske.append("Izaberite ispravan nivo kursa.")

    if (
        forma["jezik"]
        and len(forma["jezik"]) <= 50
        and forma["nivo"] in dozvoljeni_nivoi
    ):

        upit = db.select(Kurs).where(
            db.func.lower(Kurs.jezik) == forma["jezik"].lower(),
            Kurs.nivo == forma["nivo"]
        )

        if id_kursa is not None:
            upit = upit.where(
                Kurs.id_kursa != id_kursa
            )

        if db.session.scalar(upit):
            greske.append(
                "Kurs za izabrani jezik i nivo vec postoji."
            )

    cena = None

    try:
        cena = Decimal(forma["cena"])

        if not cena.is_finite():
            greske.append("Cena mora biti ispravan broj.")

        elif cena <= 0:
            greske.append("Cena kursa mora biti veca od nule.")

        elif cena > Decimal("99999999.99"):
            greske.append("Cena kursa je previsoka.")

        elif cena.as_tuple().exponent < -2:
            greske.append("Cena moze imati najvise dve decimale.")

    except InvalidOperation:
        greske.append("Cena kursa mora biti broj.")

    naziv = f"{forma['jezik']} {forma['nivo']}"

    podaci = {
        "naziv": naziv,
        "jezik": forma["jezik"],
        "nivo": forma["nivo"],
        "cena": cena,
        "opis": forma["opis"] or None
    }

    return podaci, greske


def registruj_rute_kurseva(app, sacuvaj_promene):

    @app.route("/kursevi")
    def kursevi():

        pretraga = request.args.get("pretraga", "").strip()

        upit = db.select(Kurs)

        if pretraga:
            upit = upit.where(
                db.or_(
                    Kurs.naziv.ilike(f"%{pretraga}%"),
                    Kurs.jezik.ilike(f"%{pretraga}%"),
                    Kurs.nivo.ilike(f"%{pretraga}%")
                )
            )

        upit = upit.order_by(Kurs.jezik, Kurs.nivo)

        lista_kurseva = db.session.scalars(upit).all()

        return render_template(
            "kursevi.html",
            kursevi=lista_kurseva,
            pretraga=pretraga
        )


    @app.route("/kursevi/novi", methods=["GET", "POST"])
    def novi_kurs():

        forma = {
            "jezik": "",
            "nivo": "",
            "cena": "",
            "opis": ""
        }

        greske = []

        if request.method == "POST":

            forma = procitaj_formu_kursa()
            podaci, greske = proveri_formu_kursa(forma)

            if not greske:

                kurs = Kurs(**podaci)
                db.session.add(kurs)

                if sacuvaj_promene():
                    flash("Kurs je uspesno dodat.")
                    return redirect(url_for("kursevi"), code=303)

                greske.append("Cuvanje kursa nije uspelo.")

                return render_template(
                    "forma_kursa.html",
                    naslov="Dodavanje kursa",
                    forma=forma,
                    greske=greske
                ), 500

        return render_template(
            "forma_kursa.html",
            naslov="Dodavanje kursa",
            forma=forma,
            greske=greske
        ), (400 if greske else 200)


    @app.route(
        "/kursevi/<int:id_kursa>/izmena",
        methods=["GET", "POST"]
    )
    def izmeni_kurs(id_kursa):

        kurs = db.get_or_404(Kurs, id_kursa)

        forma = {
            "jezik": kurs.jezik,
            "nivo": kurs.nivo,
            "cena": str(kurs.cena),
            "opis": kurs.opis or ""
        }

        greske = []

        if request.method == "POST":

            forma = procitaj_formu_kursa()

            podaci, greske = proveri_formu_kursa(
                forma, id_kursa
            )

            if not greske:

                kurs.naziv = podaci["naziv"]
                kurs.jezik = podaci["jezik"]
                kurs.nivo = podaci["nivo"]
                kurs.cena = podaci["cena"]
                kurs.opis = podaci["opis"]

                if sacuvaj_promene():
                    flash("Podaci kursa su uspesno izmenjeni.")
                    return redirect(url_for("kursevi"), code=303)

                greske.append("Izmena kursa nije uspela.")

                return render_template(
                    "forma_kursa.html",
                    naslov="Izmena kursa",
                    forma=forma,
                    greske=greske
                ), 500

        return render_template(
            "forma_kursa.html",
            naslov="Izmena kursa",
            forma=forma,
            greske=greske
        ), (400 if greske else 200)