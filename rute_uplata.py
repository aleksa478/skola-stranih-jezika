from flask import render_template, request
from decimal import Decimal
from models import db, Uplata, Upis, Polaznik, TerminKursa, Kurs


def registruj_rute_uplata(app):

    @app.route("/uplate")
    def uplate():

        pretraga = request.args.get("pretraga", "").strip()

        upit = (
            db.select(Uplata, Polaznik, Kurs)
            .select_from(Uplata)
            .join(
                Upis,
                Uplata.id_upisa == Upis.id_upisa
            )
            .join(
                Polaznik,
                Upis.id_polaznika == Polaznik.id_polaznika
            )
            .join(
                TerminKursa,
                Upis.id_termina == TerminKursa.id_termina
            )
            .join(
                Kurs,
                TerminKursa.id_kursa == Kurs.id_kursa
            )
        )

        if pretraga:

            upit = upit.where(
                db.or_(
                    Polaznik.ime.ilike(f"%{pretraga}%"),
                    Polaznik.prezime.ilike(f"%{pretraga}%"),
                    db.func.concat(
                        Polaznik.ime, " ", Polaznik.prezime
                    ).ilike(f"%{pretraga}%"),
                    Kurs.jezik.ilike(f"%{pretraga}%"),
                    Kurs.nivo.ilike(f"%{pretraga}%")
                )
            )

        upit = upit.order_by(
            Uplata.datum_uplate.desc(),
            Uplata.id_uplate.desc()
        )

        lista_uplata = db.session.execute(upit).all()

        ukupan_iznos = sum(
            (uplata.iznos for uplata, polaznik, kurs in lista_uplata),
            Decimal("0.00")
        )

        return render_template(
            "uplate.html",
            uplate=lista_uplata,
            pretraga=pretraga,
            ukupan_iznos=ukupan_iznos
        )