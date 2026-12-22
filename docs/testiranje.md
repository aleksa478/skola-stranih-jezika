# Testiranje aplikacije

## Okruženje za testiranje

Testiranje je sprovedeno lokalno, na operativnom
sistemu Windows, korišćenjem Flask aplikacije,
MariaDB baze podataka, phpMyAdmin-a i veb-pregledača.

## Funkcionalni testovi

| ID | Predmet testiranja | Postupak | Očekivani rezultat | Rezultat |
|---|---|---|---|---|
| T01 | Prijavljivanje administratora | Unos ispravnih podataka | Uspešna prijava | Uspešno |
| T02 | Neispravna lozinka | Unos pogrešne lozinke | Prijava je odbijena | Uspešno |
| T03 | Zaštita pristupa | Pristup zaštićenoj stranici nakon odjave | Preusmeravanje na prijavljivanje | Uspešno |
| T04 | Registracija polaznika | Unos ispravnih podataka | Polaznik je sačuvan | Uspešno |
| T05 | Dupliranje e-mail adrese | Ponovna registracija iste adrese | Unos je odbijen | Uspešno |
| T06 | Pretraga polaznika | Unos kriterijuma pretrage | Prikaz odgovarajućih polaznika | Uspešno |
| T07 | Izmena polaznika | Promena postojećih podataka | Izmene su sačuvane | Uspešno |
| T08 | Brisanje polaznika | Brisanje polaznika bez upisa | Polaznik je obrisan | Uspešno |
| T09 | Dodavanje kursa | Unos ispravnih podataka | Kurs je sačuvan | Uspešno |
| T10 | Dupliranje kursa | Unos postojećeg jezika i nivoa | Unos je odbijen | Uspešno |
| T11 | Evidencija predavača | Dodavanje i izmena predavača | Podaci su sačuvani | Uspešno |
| T12 | Povezivanje predavača i kursa | Izbor odgovarajućeg kursa | Veza je evidentirana | Uspešno |
| T13 | Kreiranje termina | Unos kursa, predavača i datuma | Termin je sačuvan | Uspešno |
| T14 | Validacija datuma | Datum završetka pre datuma početka | Unos je odbijen | Uspešno |
| T15 | Prijava na kurs | Izbor polaznika i termina | Prijava čeka uplatu | Uspešno |
| T16 | Dupla prijava | Ponovna prijava na isti termin | Prijava je odbijena | Uspešno |
| T17 | Popunjen termin | Pokušaj prijave na popunjen termin | Termin nije dostupan za izbor | Uspešno |
| T18 | Izmena kapaciteta | Smanjenje ispod broja prijava | Izmena je odbijena | Uspešno |
| T19 | Evidentiranje uplate | Potvrđivanje primljene uplate | Uplata je sačuvana i upis potvrđen | Uspešno |
| T20 | Zaštita povezanih podataka | Brisanje polaznika sa upisom | Brisanje je odbijeno | Uspešno |
| T21 | Spisak polaznika | Pregled i štampanje spiska termina | Samo potvrđeni upisi na spisku | Uspešno |
| T22 | Pregled uplata | Otvaranje evidencije i pretraga | Prikaz evidentiranih uplata | Uspešno |
| T23 | Ukupan iznos uplata | Poređenje prikaza sa SQL upitom | Iznosi se poklapaju | Uspešno |

## Provera podataka u bazi

Dodatnom proverom u phpMyAdmin-u utvrđeno je da
se podaci pravilno čuvaju u povezanim tabelama.

U trenutku provere 20.12.2026. godine, za termin
sa identifikatorom 1 evidentirane su dve prijave.

Jedna prijava bila je potvrđena uplatom od
18.000 RSD, dok je druga čekala uplatu.

Kapacitet termina iznosio je šest mesta,
a broj raspoloživih mesta četiri.

## Provera ukupnog iznosa uplata

Za poređenje podataka iz aplikacije sa stanjem
u bazi korišćen je sledeći SQL upit:

    SELECT
        COUNT(*) AS broj_uplata,
        COALESCE(SUM(iznos), 0) AS ukupan_iznos
    FROM uplate;

## Zaključak

Ručnim funkcionalnim testiranjem i proverom
podataka u bazi potvrđen je rad osnovnih
funkcionalnosti aplikacije u testiranim scenarijima.

Testiranje je obuhvatilo CRUD operacije,
validaciju podataka, poslovna pravila,
prijavljivanje administratora, upise i uplate.

Rezultati su zasnovani na ručnim proverama.
Automatizovani testovi, testovi opterećenja
i detaljno bezbednosno testiranje nisu sprovedeni.

## Provera pokretanja iz čiste kopije

Provera je sprovedena 21. i 22.12.2026. godine
kloniranjem GitHub repozitorijuma u novi folder
skola-provera.

Kreirano je novo virtuelno okruženje, instalirane
su biblioteke iz requirements.txt i formirana je
posebna MariaDB baza podataka.

Uspešno su provereni:

- Kreiranje tabela i administratorskog naloga.
- Pokretanje aplikacije i prijavljivanje.
- Glavni poslovni proces prijave i upisa polaznika.
- Sprečavanje duplih prijava.
- Evidencija uplata i pregled upisanih polaznika.
- Trajnost podataka nakon ponovnog pokretanja.

Rezultat provere: uspešno.

Aplikacija ne zavisi od originalne lokalne baze
podataka niti od prethodno instaliranog okruženja.