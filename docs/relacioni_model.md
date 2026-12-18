# Relacioni model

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

## 4. TERMINI_KURSEVA

- id_termina (PK)
- id_kursa (FK)
- id_predavaca (FK)
- datum_pocetka
- datum_zavrsetka
- kapacitet
- status_termina

## 5. UPISI

- id_upisa (PK)
- id_polaznika (FK)
- id_termina (FK)
- datum_prijave
- status_upisa
- datum_potvrde

## 6. UPLATE

- id_uplate (PK)
- id_upisa (FK, UQ)
- datum_uplate
- iznos
- status_uplate

## Veze između tabela

- POLAZNICI – UPISI (1:N)
- KURSEVI – TERMINI_KURSEVA (1:N)
- PREDAVACI – TERMINI_KURSEVA (1:N)
- TERMINI_KURSEVA – UPISI (1:N)
- UPISI – UPLATE (1:0..1)

## Prilagođavanje ER modela

Za realizaciju prvog poslovnog procesa odabrano je
šest tabela iz postojećeg ER modela.

Naziv primarnog ključa id_grupe promenjen je u
id_termina radi usklađivanja sa stranim ključem
u tabeli UPISI.