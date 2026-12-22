# Škola stranih jezika

Studentski projekat iz predmeta Razvoj softvera 2026/2027.

## Opis projekta

Informacioni sistem namenjen administrativnom radniku
škole stranih jezika u kojoj se nastava odvija uživo.

Aplikacija omogućava upravljanje kursevima, predavačima,
polaznicima, terminima, prijavama, upisima i uplatama.

## Funkcionalnosti

- Prijavljivanje i odjavljivanje administratora.
- Registracija, pregled, pretraga, izmena i brisanje polaznika.
- Evidencija i izmena podataka o predavačima.
- Kreiranje i izmena ponude kurseva.
- Povezivanje predavača sa kursevima.
- Kreiranje i izmena termina kurseva.
- Prijavljivanje polaznika na raspoložive termine.
- Provera kapaciteta i sprečavanje duplih prijava.
- Evidentiranje uplata i potvrđivanje upisa.
- Pregled, pretraga i sabiranje evidentiranih uplata.
- Pregled i štampanje spiska upisanih polaznika.

## Korišćene tehnologije

- Python 3.12
- Flask
- Flask-SQLAlchemy
- SQLAlchemy
- Flask-WTF
- PyMySQL
- MariaDB/MySQL
- HTML, CSS i JavaScript
- Jinja2
- Git i GitHub

## Instalacija i pokretanje aplikacije

### 1. Preduslovi

Potrebno je instalirati:

- Python 3.12
- Git
- XAMPP ili drugi lokalni MariaDB/MySQL server

### 2. Preuzimanje projekta

U terminalu izvršiti:

```powershell
git clone https://github.com/aleksa478/skola-stranih-jezika.git
cd skola-stranih-jezika
```

### 3. Kreiranje virtuelnog okruženja

```powershell
python -m venv .venv
```

### 4. Instalacija biblioteka

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

### 5. Kreiranje baze podataka

Pokrenuti MySQL servis u XAMPP Control Panel-u.

Pokrenuti i Apache servis ako se koristi phpMyAdmin.

U phpMyAdmin-u izvršiti sledeći SQL upit:

```sql
CREATE DATABASE IF NOT EXISTS skola_stranih_jezika
CHARACTER SET utf8mb4
COLLATE utf8mb4_unicode_ci;
```

### 6. Podešavanje konfiguracije

U glavnom folderu projekta kreirati folder `instance`.

Unutar foldera kreirati fajl `config.py`.

Generisati tajni ključ komandom:

```powershell
.\.venv\Scripts\python.exe -c "import secrets; print(secrets.token_hex(32))"
```

U fajl `instance/config.py` uneti:

```python
SECRET_KEY = "ovde_uneti_generisani_tajni_kljuc"

DB_HOST = "127.0.0.1"
DB_PORT = 3306
DB_USER = "root"
DB_PASSWORD = ""
DB_NAME = "skola_stranih_jezika"
```

Podatke za pristup bazi prilagoditi lokalnoj
konfiguraciji MariaDB/MySQL servera.

Prikazani korisnik i prazna lozinka predstavljaju
primer podešavanja lokalnog XAMPP okruženja.

Konfiguracioni fajl nije deo GitHub repozitorijuma
zbog zaštite poverljivih podataka.

### 7. Kreiranje tabela

```powershell
.\.venv\Scripts\python.exe -m flask --app app init-db
```

Ova komanda kreira tabele definisane u fajlu `models.py`.

### 8. Kreiranje administratorskog naloga

```powershell
.\.venv\Scripts\python.exe -m flask --app app kreiraj-administratora
```

Uneti ime, prezime, e-mail adresu i lozinku administratora.

Lozinka mora imati najmanje 10 znakova.

### 9. Pokretanje aplikacije

```powershell
.\.venv\Scripts\python.exe app.py
```

Aplikacija je dostupna na adresi:

http://127.0.0.1:5000/

Prijaviti se pomoću prethodno kreiranog
administratorskog naloga.

Aplikacija se pokreće u lokalnom razvojnom okruženju
i nije namenjena javnom produkcionom korišćenju.

## Primer korišćenja

1. Prijaviti se kao administrator.
2. Dodati kurs stranog jezika.
3. Dodati predavača i dodeliti mu kurs.
4. Kreirati otvoren termin kursa.
5. Registrovati polaznika.
6. Prijaviti polaznika na raspoloživi termin.
7. Potvrditi primljenu uplatu.
8. Proveriti evidentiranu uplatu.
9. Otvoriti spisak upisanih polaznika za termin kursa.

## Struktura projekta

- `app.py` – glavna datoteka aplikacije.
- `models.py` – modeli relacione baze podataka.
- `rute_administratora.py` – autentifikacija administratora.
- `rute_predavaca.py` – upravljanje predavačima.
- `rute_kurseva.py` – upravljanje kursevima.
- `rute_termina.py` – termini i spiskovi polaznika.
- `rute_upisa.py` – prijave i potvrđivanje upisa.
- `rute_uplata.py` – pregled i pretraga uplata.
- `templates/` – Jinja2 HTML šabloni.
- `static/` – CSS i statičke datoteke.
- `docs/` – projektna dokumentacija i testiranje.
- `requirements.txt` – potrebne Python biblioteke.
- `.gitignore` – datoteke koje Git ne prati.

## Baza podataka

Relacioni model sadrži osam tabela:

- polaznici
- predavaci
- kursevi
- predavaci_kursevi
- termini_kurseva
- upisi
- uplate
- administratori

## Dokumentacija

- [Opis projekta](docs/opis_projekta.md)
- [Poslovna pravila](docs/poslovna_pravila.md)
- [Relacioni model](docs/relacioni_model.md)
- [Rezultati testiranja](docs/testiranje.md)

## Ograničenja aplikacije

Aplikacija je namenjena administraciji škole.
Ne obuhvata izvođenje nastave, elektronsko plaćanje,
evidenciju prisustva niti ocenjivanje polaznika.

Uplate se evidentiraju ručno i predstavljaju
jednokratnu uplatu pune cene kursa.

## Probni podaci

Početni podaci mogu se uneti kroz korisnički interfejs
nakon kreiranja administratorskog naloga.

Primer:

- Kurs: Engleski, A1, cena 18000 RSD.
- Predavač: Ana Petrović, ana@example.com.
- Termin: otvoren, kapacitet 3, sa budućim datumima održavanja.
- Polaznik: Petar Jovanović, petar@example.com.

Nakon unosa podataka prijaviti polaznika na termin,
potvrditi uplatu i proveriti spisak upisanih polaznika.

Za proveru neispravnog unosa pokušati ponovnu
prijavu istog polaznika na isti termin.