from flask import render_template, request, redirect, url_for, flash, abort
from datetime import date
from models import (
    db, Polaznik, Kurs, Predavac,
    TerminKursa, Upis, Uplata, predavaci_kursevi
)


def procitaj_id(vrednost):

    try:
        identifikator = int(vrednost)

        if 1 <= identifikator <= 2147483647:
            return identifikator

    except (ValueError, TypeError):
        pass

    return None


def prikazi_formu_upisa(forma, greske, status=200):

    polaznici = db.session.scalars(
        db.select(Polaznik).order_by(
            Polaznik.prezime, Polaznik.ime
        )
    ).all()

    kursevi = db.session.scalars(
        db.select(Kurs).order_by(Kurs.jezik, Kurs.nivo)
    ).all()

    broj_prijava = (
        db.select(
            Upis.id_termina,
            db.func.count(Upis.id_upisa).label("broj_upisa")
        )
        .group_by(Upis.id_termina)
        .subquery()
    )

    broj_upisa = db.func.coalesce(
        broj_prijava.c.broj_upisa, 0
    )

    upit = (
        db.select(TerminKursa, Kurs, Predavac, broj_upisa)
        .select_from(TerminKursa)
        .join(Kurs, TerminKursa.id_kursa == Kurs.id_kursa)
        .join(
            Predavac,
            TerminKursa.id_predavaca == Predavac.id_predavaca
        )
        .join(
            predavaci_kursevi,
            db.and_(
                predavaci_kursevi.c.id_kursa == TerminKursa.id_kursa,
                predavaci_kursevi.c.id_predavaca == TerminKursa.id_predavaca
            )
        )
        .outerjoin(
            broj_prijava,
            broj_prijava.c.id_termina == TerminKursa.id_termina
        )
        .where(
            TerminKursa.status_termina == "Otvoren",
            TerminKursa.datum_zavrsetka >= date.today(),
            broj_upisa < TerminKursa.kapacitet
        )
        .order_by(TerminKursa.datum_pocetka)
    )

    termini = db.session.execute(upit).all()

    return render_template(
        "forma_upisa.html",
        forma=forma,
        greske=greske,
        polaznici=polaznici,
        kursevi=kursevi,
        termini=termini
    ), status


def proveri_formu_upisa(forma):

    greske = []

    id_polaznika = procitaj_id(forma["id_polaznika"])
    id_kursa = procitaj_id(forma["id_kursa"])
    id_termina = procitaj_id(forma["id_termina"])

    polaznik = (
        db.session.get(Polaznik, id_polaznika)
        if id_polaznika else None
    )

    kurs = (
        db.session.get(Kurs, id_kursa)
        if id_kursa else None
    )

    termin = None

    if id_termina:

        termin = db.session.scalar(
            db.select(TerminKursa)
            .where(TerminKursa.id_termina == id_termina)
            .with_for_update()
        )

    if polaznik is None:
        greske.append("Izaberite postojećeg polaznika.")

    if kurs is None:
        greske.append("Izaberite postojeći kurs.")

    if termin is None:
        greske.append("Izaberite postojeći termin kursa.")

    if termin is not None:

        if termin.id_kursa != id_kursa:
            greske.append(
                "Izabrani termin ne pripada izabranom kursu."
            )

        if termin.status_termina != "Otvoren":
            greske.append(
                "Prijava na ovaj termin nije moguća jer termin nije otvoren."
            )

        if termin.datum_zavrsetka < date.today():
            greske.append("Termin kursa je već završen.")

        predavac = db.session.get(
            Predavac, termin.id_predavaca
        )

        if kurs is not None and (
            predavac is None or kurs not in predavac.kursevi
        ):
            greske.append(
                "Predavač nije dodeljen izabranom kursu."
            )

        prijavljeni_polaznici = db.session.scalars(
            db.select(Upis.id_polaznika)
            .where(Upis.id_termina == id_termina)
            .with_for_update()
        ).all()

        if id_polaznika in prijavljeni_polaznici:
            greske.append(
                "Polaznik je već prijavljen na ovaj termin kursa."
            )

        if len(prijavljeni_polaznici) >= termin.kapacitet:
            greske.append(
                "Nema slobodnih mesta za izabrani termin."
            )

    podaci = {
        "id_polaznika": id_polaznika,
        "id_termina": id_termina,
        "datum_prijave": date.today(),
        "status_upisa": "Na cekanju"
    }

    return podaci, greske


def registruj_rute_upisa(app, sacuvaj_promene):

    @app.route("/upisi")
    def upisi():

        pretraga = request.args.get("pretraga", "").strip()

        upit = (
            db.select(
                Upis, Polaznik, TerminKursa,
                Kurs, Predavac, Uplata
            )
            .select_from(Upis)
            .join(
                Polaznik,
                Upis.id_polaznika == Polaznik.id_polaznika
            )
            .join(
                TerminKursa,
                Upis.id_termina == TerminKursa.id_termina
            )
            .join(Kurs, TerminKursa.id_kursa == Kurs.id_kursa)
            .join(
                Predavac,
                TerminKursa.id_predavaca == Predavac.id_predavaca
            )
            .outerjoin(
                Uplata,
                Uplata.id_upisa == Upis.id_upisa
            )
        )

        if pretraga:

            upit = upit.where(
                db.or_(
                    Polaznik.ime.ilike(f"%{pretraga}%"),
                    Polaznik.prezime.ilike(f"%{pretraga}%"),
                    Polaznik.email.ilike(f"%{pretraga}%"),
                    db.func.concat(
                        Polaznik.ime, " ", Polaznik.prezime
                    ).ilike(f"%{pretraga}%"),
                    Kurs.jezik.ilike(f"%{pretraga}%"),
                    Kurs.nivo.ilike(f"%{pretraga}%")
                )
            )

        upit = upit.order_by(
            Upis.datum_prijave.desc(),
            Upis.id_upisa.desc()
        )

        lista_upisa = db.session.execute(upit).all()

        return render_template(
            "upisi.html",
            upisi=lista_upisa,
            pretraga=pretraga
        )


    @app.route("/upisi/novi", methods=["GET", "POST"])
    def novi_upis():

        forma = {
            "id_polaznika": request.args.get("id_polaznika", ""),
            "id_kursa": "",
            "id_termina": ""
        }

        greske = []

        if request.method == "POST":

            forma = {
                "id_polaznika": request.form.get("id_polaznika", ""),
                "id_kursa": request.form.get("id_kursa", ""),
                "id_termina": request.form.get("id_termina", "")
            }

            podaci, greske = proveri_formu_upisa(forma)

            if not greske:

                upis = Upis(**podaci)
                db.session.add(upis)

                if sacuvaj_promene():
                    flash(
                        "Prijava je uspešno evidentirana. Čeka se uplata."
                    )
                    return redirect(url_for("upisi"), code=303)

                greske.append("Čuvanje prijave nije uspelo.")

                return prikazi_formu_upisa(
                    forma, greske, 500
                )

            db.session.rollback()

        return prikazi_formu_upisa(
            forma,
            greske,
            400 if greske else 200
        )


    @app.route(
        "/upisi/<int:id_upisa>/potvrda-uplate",
        methods=["POST"]
    )
    def potvrdi_uplatu(id_upisa):

        upis = db.session.scalar(
            db.select(Upis)
            .where(Upis.id_upisa == id_upisa)
            .with_for_update()
        )

        if upis is None:
            abort(404)

        postojeca_uplata = db.session.scalar(
            db.select(Uplata.id_uplate)
            .where(Uplata.id_upisa == id_upisa)
            .with_for_update()
        )

        if upis.status_upisa != "Na cekanju" or postojeca_uplata is not None:

            db.session.rollback()

            flash(
                "Uplata ne može biti potvrđena jer prijava nije na čekanju "
                "ili je uplata već evidentirana."
            )

            return redirect(url_for("upisi"), code=303)

        kurs = db.session.scalar(
            db.select(Kurs)
            .join(
                TerminKursa,
                TerminKursa.id_kursa == Kurs.id_kursa
            )
            .where(
                TerminKursa.id_termina == upis.id_termina
            )
        )

        if kurs is None or kurs.cena <= 0:

            db.session.rollback()

            flash("Uplata nije evidentirana. Cena kursa nije ispravna.")

            return redirect(url_for("upisi"), code=303)

        datum = date.today()

        uplata = Uplata(
            id_upisa=id_upisa,
            datum_uplate=datum,
            iznos=kurs.cena,
            status_uplate="Evidentirana"
        )

        db.session.add(uplata)

        upis.status_upisa = "Upisan"
        upis.datum_potvrde = datum

        if sacuvaj_promene():

            flash(
                "Uplata je uspešno evidentirana. "
                "Polaznik je zvanično upisan na kurs."
            )

        else:

            flash("Evidentiranje uplate nije uspelo.")

        return redirect(url_for("upisi"), code=303)