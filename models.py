from flask_sqlalchemy import SQLAlchemy
from datetime import date

db = SQLAlchemy()


predavaci_kursevi = db.Table(
    "predavaci_kursevi",

    db.Column(
        "id_predavaca",
        db.Integer,
        db.ForeignKey("predavaci.id_predavaca"),
        primary_key=True
    ),

    db.Column(
        "id_kursa",
        db.Integer,
        db.ForeignKey("kursevi.id_kursa"),
        primary_key=True
    )
)


class Polaznik(db.Model):
    __tablename__ = "polaznici"

    id_polaznika = db.Column(db.Integer, primary_key=True)
    ime = db.Column(db.String(50), nullable=False)
    prezime = db.Column(db.String(50), nullable=False)
    telefon = db.Column(db.String(30))
    email = db.Column(db.String(120), unique=True, nullable=False)
    datum_rodjenja = db.Column(db.Date)
    datum_registracije = db.Column(db.Date, default=date.today, nullable=False)


class Predavac(db.Model):
    __tablename__ = "predavaci"

    id_predavaca = db.Column(db.Integer, primary_key=True)
    ime = db.Column(db.String(50), nullable=False)
    prezime = db.Column(db.String(50), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    telefon = db.Column(db.String(30))

    kursevi = db.relationship(
        "Kurs",
        secondary=predavaci_kursevi,
        lazy="selectin"
    )


class Kurs(db.Model):
    __tablename__ = "kursevi"

    id_kursa = db.Column(db.Integer, primary_key=True)
    naziv = db.Column(db.String(100), nullable=False)
    jezik = db.Column(db.String(50), nullable=False)
    nivo = db.Column(db.String(10), nullable=False)
    cena = db.Column(db.Numeric(10, 2), nullable=False)
    opis = db.Column(db.Text)

    __table_args__ = (
        db.CheckConstraint("cena > 0", name="provera_cene"),
    )


class TerminKursa(db.Model):
    __tablename__ = "termini_kurseva"

    id_termina = db.Column(db.Integer, primary_key=True)

    id_kursa = db.Column(
        db.Integer, db.ForeignKey("kursevi.id_kursa"), nullable=False
    )

    id_predavaca = db.Column(
        db.Integer, db.ForeignKey("predavaci.id_predavaca"), nullable=False
    )

    datum_pocetka = db.Column(db.Date, nullable=False)
    datum_zavrsetka = db.Column(db.Date, nullable=False)
    kapacitet = db.Column(db.Integer, nullable=False)
    status_termina = db.Column(db.String(30), default="Otvoren", nullable=False)

    __table_args__ = (
        db.CheckConstraint("kapacitet > 0", name="provera_kapaciteta"),
        db.CheckConstraint(
            "datum_zavrsetka >= datum_pocetka",
            name="provera_datuma"
        ),
    )


class Upis(db.Model):
    __tablename__ = "upisi"

    id_upisa = db.Column(db.Integer, primary_key=True)

    id_polaznika = db.Column(
        db.Integer, db.ForeignKey("polaznici.id_polaznika"), nullable=False
    )

    id_termina = db.Column(
        db.Integer, db.ForeignKey("termini_kurseva.id_termina"), nullable=False
    )

    datum_prijave = db.Column(db.Date, default=date.today, nullable=False)
    status_upisa = db.Column(db.String(30), default="Na cekanju", nullable=False)
    datum_potvrde = db.Column(db.Date)

    __table_args__ = (
        db.UniqueConstraint(
            "id_polaznika", "id_termina",
            name="jedinstveni_upis"
        ),
    )


class Uplata(db.Model):
    __tablename__ = "uplate"

    id_uplate = db.Column(db.Integer, primary_key=True)

    id_upisa = db.Column(
        db.Integer, db.ForeignKey("upisi.id_upisa"),
        unique=True, nullable=False
    )

    datum_uplate = db.Column(db.Date, default=date.today, nullable=False)
    iznos = db.Column(db.Numeric(10, 2), nullable=False)
    status_uplate = db.Column(db.String(30), default="Evidentirana", nullable=False)

    __table_args__ = (
        db.CheckConstraint("iznos > 0", name="provera_iznosa"),
    )


class Administrator(db.Model):
    __tablename__ = "administratori"

    id_administratora = db.Column(db.Integer, primary_key=True)
    ime = db.Column(db.String(50), nullable=False)
    prezime = db.Column(db.String(50), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    lozinka_hash = db.Column(db.String(255), nullable=False)