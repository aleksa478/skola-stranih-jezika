# Relacioni model

## Oznake

- PK – primarni ključ
- FK – strani ključ
- UQ – ograničenje jedinstvenosti
- CHECK – ograničenje dozvoljenih vrednosti

## 1. POLAZNICI

- id_polaznika (PK)
- ime
- prezime
- telefon
- email (UQ)
- datum_rodjenja
- datum_registracije

## 2. PREDAVACI

- id_predavaca (PK)
- ime
- prezime
- email (UQ)
- telefon

## 3. KURSEVI

- id_kursa (PK)
- naziv
- jezik
- nivo
- cena
- opis

Ograničenje:
- cena > 0 (CHECK)

Naziv kursa se automatski formira na osnovu jezika
i nivoa kursa.

Jedinstvenost kombinacije jezika i nivoa proverava
se u aplikaciji.

## 4. TERMINI_KURSEVA

- id_termina (PK)
- id_kursa (FK -> KURSEVI.id_kursa)
- id_predavaca (FK -> PREDAVACI.id_predavaca)
- datum_pocetka
- datum_zavrsetka
- kapacitet
- status_termina

Ograničenja:
- kapacitet > 0 (CHECK)
- datum_zavrsetka >= datum_pocetka (CHECK)

## 5. UPISI

- id_upisa (PK)
- id_polaznika (FK -> POLAZNICI.id_polaznika)
- id_termina (FK -> TERMINI_KURSEVA.id_termina)
- datum_prijave
- status_upisa
- datum_potvrde

Ograničenje:
- UQ (id_polaznika, id_termina)

Ovo ograničenje sprečava višestruko prijavljivanje
istog polaznika na isti termin kursa.

## 6. UPLATE

- id_uplate (PK)
- id_upisa (FK -> UPISI.id_upisa, UQ)
- datum_uplate
- iznos
- status_uplate

Ograničenje:
- iznos > 0 (CHECK)

Jedinstvenost stranog ključa id_upisa omogućava
najviše jednu uplatu za svaki upis.

## 7. PREDAVACI_KURSEVI

- id_predavaca (PK, FK -> PREDAVACI.id_predavaca)
- id_kursa (PK, FK -> KURSEVI.id_kursa)

Složeni primarni ključ:
- PK (id_predavaca, id_kursa)

Tabela realizuje vezu više prema više između
predavača i kurseva.

## 8. ADMINISTRATORI

- id_administratora (PK)
- ime
- prezime
- email (UQ)
- lozinka_hash

Tabela služi za autentifikaciju administratora.

Administrator nije direktno povezan stranim ključevima
sa ostalim tabelama, jer aplikacija ne evidentira
koji je administrator izvršio pojedinačnu operaciju.

## Veze između tabela

- POLAZNICI – UPISI (1:N)
- KURSEVI – TERMINI_KURSEVA (1:N)
- PREDAVACI – TERMINI_KURSEVA (1:N)
- TERMINI_KURSEVA – UPISI (1:N)
- UPISI – UPLATE (1:0..1)
- PREDAVACI – PREDAVACI_KURSEVI (1:N)
- KURSEVI – PREDAVACI_KURSEVI (1:N)

Veza PREDAVACI – KURSEVI je tipa N:M.
Realizovana je pomoću vezne tabele PREDAVACI_KURSEVI.

## Prilagođavanje prvobitnog ER modela

Za realizaciju poslovnog procesa upravljanja kursevima
i upisom odabrano je šest tabela iz prvobitnog ER modela.

Model je proširen tabelom ADMINISTRATORI radi
prijavljivanja i zaštite pristupa aplikaciji.

Dodata je tabela PREDAVACI_KURSEVI radi definisanja
kurseva koje pojedinačni predavači mogu predavati.

Naziv primarnog ključa id_grupe promenjen je u
id_termina radi dosledne primene naziva termin kursa.

Tabela UPISI obuhvata prijave koje čekaju uplatu i
potvrđene upise, koji se razlikuju na osnovu statusa.

Tabela UPLATE služi za evidenciju jednokratne uplate
pune cene kursa.