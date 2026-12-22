# Poslovna pravila

## Administrator

1. Aplikaciji može pristupiti samo prijavljeni administrator.

2. Svaki administrator ima jedinstvenu e-mail adresu.

3. Lozinke administratora čuvaju se u heširanom obliku.

## Polaznici

4. Svaki polaznik ima jedinstvenu e-mail adresu
   u evidenciji polaznika.

5. Datum rođenja polaznika ne može biti u budućnosti.

6. Polaznik koji ima evidentirane upise ne može
   biti obrisan iz baze podataka.

## Predavači i kursevi

7. Svaki predavač ima jedinstvenu e-mail adresu
   u evidenciji predavača.

8. Jedan predavač može predavati više kurseva,
   a jedan kurs može imati više predavača.

9. Predavaču mora biti dodeljen najmanje jedan kurs
   prilikom dodavanja ili izmene njegovih podataka.

10. Nije dozvoljeno kreiranje više kurseva sa istim
    jezikom i nivoom.

11. Dozvoljeni nivoi kurseva su A1, A2, B1, B2, C1 i C2.

12. Cena kursa mora biti veća od nule.

## Termini kurseva

13. Jedan kurs može imati više termina.

14. Svaki termin pripada jednom kursu i jednom predavaču.

15. Predavač može biti dodeljen samo terminu kursa
    koji se nalazi među njegovim dodeljenim kursevima.

16. Maksimalan broj polaznika mora biti veći od nule.

17. Datum završetka termina ne može biti pre
    datuma početka termina.

18. Termin može imati status Otvoren, Zatvoren ili Završen.

19. Kapacitet termina ne može biti smanjen ispod
    broja već evidentiranih prijava.

20. Kurs kojem termin pripada ne može biti promenjen
    ako za taj termin postoje prijavljeni polaznici.

21. Predavaču se ne može ukloniti dodeljeni kurs
    za koji već postoji njegov termin.

## Prijave i upisi

22. Samo registrovani polaznik može biti prijavljen na kurs.

23. Polaznik se može prijaviti na više različitih termina.

24. Polaznik se ne može dva puta prijaviti na isti termin.

25. Prijava je moguća samo na otvorene termine
    koji još nisu završeni i imaju slobodnih mesta.

26. Broj prijavljenih polaznika ne sme premašiti
    kapacitet termina.

27. Nova prijava dobija status "Na cekanju".

28. Prijava koja čeka uplatu zauzima jedno mesto
    u okviru kapaciteta termina.

## Uplate

29. Jedan upis može imati najviše jednu evidentiranu uplatu.

30. Evidentirana uplata mora odgovarati punoj ceni kursa
    u trenutku potvrde uplate.

31. Potvrđivanjem uplate status prijave se menja
    u "Upisan".

32. Prilikom potvrde upisa evidentiraju se iznos uplate,
    datum uplate i datum potvrde upisa.

33. Ponovno evidentiranje uplate za isti upis
    nije dozvoljeno.

## Spisak polaznika

34. Spisak polaznika formira se za određeni termin kursa.

35. Na spisku se prikazuju samo polaznici čiji je
    status upisa "Upisan".

## Validacija podataka

36. Sva obavezna polja moraju biti ispravno popunjena.

37. Podaci koji ne ispunjavaju pravila validacije
    ne mogu biti sačuvani u bazi.

## Ograničenja i pretpostavke

- Uplate se evidentiraju ručno, bez elektronskog plaćanja.
- Predviđena je jednokratna uplata pune cene kursa.
- Pretpostavlja se da administrator ne menja cenu kursa
  dok postoje prijave koje čekaju uplatu.
  Ova pretpostavka nije automatski kontrolisana.
- Otkazivanje prijave i povraćaj uplate nisu obuhvaćeni
  trenutnom verzijom aplikacije.