import click

from flask import (
    render_template, request, redirect,
    url_for, session, g
)

from werkzeug.security import (
    generate_password_hash,
    check_password_hash
)

from models import db, Administrator


def registruj_rute_administratora(app, sacuvaj_promene):

    @app.cli.command("kreiraj-administratora")
    def kreiraj_administratora():

        ime = click.prompt("Ime").strip()
        prezime = click.prompt("Prezime").strip()
        email = click.prompt("Email").strip().lower()

        lozinka = click.prompt(
            "Lozinka",
            hide_input=True,
            confirmation_prompt=True
        )

        if not ime or len(ime) > 50:
            raise click.ClickException("Ime nije ispravno.")

        if not prezime or len(prezime) > 50:
            raise click.ClickException("Prezime nije ispravno.")

        delovi = email.split("@")

        if (
            len(email) > 120
            or len(delovi) != 2
            or not all(delovi)
            or any(c.isspace() for c in email)
        ):
            raise click.ClickException("Email nije ispravan.")

        if not 10 <= len(lozinka) <= 128:
            raise click.ClickException(
                "Lozinka mora imati od 10 do 128 znakova."
            )

        postojeci = db.session.scalar(
            db.select(Administrator).where(
                Administrator.email == email
            )
        )

        if postojeci:
            raise click.ClickException(
                "Administrator sa ovim emailom vec postoji."
            )

        administrator = Administrator(
            ime=ime,
            prezime=prezime,
            email=email,
            lozinka_hash=generate_password_hash(lozinka)
        )

        db.session.add(administrator)

        if not sacuvaj_promene():
            raise click.ClickException(
                "Kreiranje administratora nije uspelo."
            )

        click.echo("Administrator je uspesno kreiran.")

    @app.before_request
    def proveri_prijavu():

        if request.endpoint in ("prijava", "static", None):
            return

        id_administratora = session.get("id_administratora")

        if id_administratora is not None:
            g.administrator = db.session.get(
                Administrator,
                id_administratora
            )

            if g.administrator is not None:
                return

        session.clear()

        return redirect(url_for("prijava"), code=303)

    @app.route("/prijava", methods=["GET", "POST"])
    def prijava():

        greska = None
        email = ""

        if request.method == "POST":

            email = request.form.get("email", "").strip().lower()
            lozinka = request.form.get("lozinka", "")

            administrator = db.session.scalar(
                db.select(Administrator).where(
                    Administrator.email == email
                )
            )

            if (
                administrator
                and len(lozinka) <= 128
                and check_password_hash(
                    administrator.lozinka_hash,
                    lozinka
                )
            ):
                session.clear()

                session["id_administratora"] = (
                    administrator.id_administratora
                )

                return redirect(url_for("pocetna"), code=303)

            greska = "Pogresna email adresa ili lozinka."

        return render_template(
            "prijava.html",
            greska=greska,
            email=email
        ), (401 if greska else 200)

    @app.route("/odjava", methods=["POST"])
    def odjava():

        session.clear()

        return redirect(url_for("prijava"), code=303)