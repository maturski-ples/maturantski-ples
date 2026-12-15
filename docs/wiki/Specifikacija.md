# Specifikacija produkta

## Funkcionalnosti

Prioritete po MoSCoW: **Must** = obvezno, **Should** = naredimo, če je čas (izbrali smo jih), **Won't** = ne bomo delali.

### Prijava dijaka (Must)

- QR koda vodi na obrazec za prijavo. Admin lahko QR kodo prikaže in natisne.
- Obrazec vsebuje:
  - ime, priimek, email
  - razred (izbira s seznama, npr. 4.a, 4.b, 4.c …)
  - število oseb (dijak + spremljevalci, 1–4)
  - prehrana: brez posebnosti / vegetarijansko / vegansko / brez glutena / brez laktoze
  - alergije (prosto besedilo, ni obvezno)
  - opombe (ni obvezno)
- Preverjanje: obvezna polja izpolnjena, pravilen email, število oseb v mejah, en email = ena prijava.
- Po oddaji stran s potrditvijo in povzetkom prijave.

### Administracija (Must)

- Prijava administratorja z uporabniškim imenom in geslom (geslo shranjeno kot hash).
- Seznam vseh prijav, filter po razredu, iskanje po imenu ali emailu.
- Statistika: skupno število prijav in oseb, število oseb po razredih, število posameznih vrst prehrane.
- Izvoz vseh prijav v CSV.

### Administracija (Should – izbrano)

- Urejanje in brisanje prijave.
- Rok za prijave in največje število oseb. Po roku ali ko je kapaciteta polna, obrazec ne sprejema več prijav in to izpiše.

### Infrastruktura (Must)

- Zagon z `docker compose up` (aplikacija + PostgreSQL).
- Testi v GitHub Actions ob vsakem pushu.

## Obseg

**Vključeno:** vse zgoraj.

**Ni vključeno (Won't):**

- email potrdila
- spletno plačilo in stanje plačila
- osebne QR vstopnice in vstop na dogodku
- razpored po mizah
- mobilna aplikacija (je spletna stran, ki dela na telefonu)
- povezava s šolskimi sistemi (eAsistent ipd.)

## Nefunkcionalne zahteve

- Dela na telefonu in računalniku (Bootstrap, odziven dizajn).
- Gesla in skrivnosti niso v repozitoriju (`.env`).
- Vmesnik je v slovenščini.
