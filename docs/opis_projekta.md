# Opis projekta – Škola stranih jezika

## Cilj aplikacije

Cilj aplikacije je unapređenje evidencije i upravljanja
kursevima, terminima, prijavama, uplatama i upisom
polaznika u školi stranih jezika.

Aplikacija je namenjena administrativnom radniku škole
u kojoj se nastava odvija uživo.

## Učesnici sistema

- Administrator – upravlja podacima i poslovnim procesima.
- Polaznik – dostavlja lične podatke, bira kurs i termin
  i vrši uplatu.
- Predavač – realizuje nastavu prema dodeljenim kursevima
  i terminima.
- Finansijska služba – učestvuje u poslovnom procesu uplate,
  ali nema poseban korisnički nalog u aplikaciji.

Administrator je neposredni korisnik aplikacije.
Polaznici i predavači nemaju mogućnost samostalnog
prijavljivanja u sistem.

## Osnovne funkcionalnosti

- Prijavljivanje i odjavljivanje administratora.
- Registracija, pregled, pretraga, izmena i brisanje polaznika.
- Evidencija, pretraga i izmena podataka o predavačima.
- Kreiranje i izmena ponude kurseva.
- Povezivanje predavača sa kursevima koje predaju.
- Definisanje termina, predavača, datuma održavanja
  i maksimalnog broja polaznika.
- Prijavljivanje registrovanih polaznika na kurseve.
- Provera raspoloživih mesta i sprečavanje duplih prijava.
- Evidentiranje uplata i potvrđivanje upisa.
- Pregled i štampanje spiska upisanih polaznika
  za određeni termin kursa.
- Pregled osnovnih podataka o poslovanju škole.

## Tok poslovnog procesa

Polaznik dolazi u školu stranih jezika i dostavlja
neophodne lične podatke administratoru.

Administrator registruje polaznika, nakon čega
polaznik bira jezik, nivo kursa, raspoloživi termin
i odgovarajućeg predavača.

Prijava se evidentira sa statusom "Na čekanju".

Nakon što administrator evidentira primljenu uplatu,
status prijave se menja u "Upisan".

Zvanično upisani polaznik pojavljuje se na spisku
polaznika za izabrani termin kursa.

## Korišćene tehnologije

- Python – programski jezik.
- Flask – radni okvir za razvoj veb-aplikacije.
- SQLAlchemy – rad sa relacionom bazom podataka.
- MariaDB/MySQL – sistem za upravljanje bazom podataka.
- HTML i CSS – korisnički interfejs.
- Jinja2 – dinamičko generisanje HTML stranica.
- JavaScript – filtriranje dostupnih predavača i termina
  i potvrđivanje korisničkih akcija.
- Git i GitHub – upravljanje verzijama projekta.

## Obim aplikacije

Aplikacija realizuje prvi proces iz dijagrama
dekompozicije: Upravljanje kursevima i upisom.

Obuhvaćeni su registracija polaznika, formiranje ponude
kurseva, prijavljivanje na termine, evidencija uplata,
potvrđivanje upisa i priprema spiska polaznika
za početak nastave.

Realizacija nastave, evidencija prisustva, nastavni
materijali, testiranje znanja, obračun predavača
i elektronsko plaćanje nisu obuhvaćeni aplikacijom.

- Pregled, pretraga i sabiranje evidentiranih uplata.