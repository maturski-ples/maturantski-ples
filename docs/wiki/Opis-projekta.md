# Opis projekta

## Ideja

Prijave na maturantski ples se navadno zbirajo na papirju ali po razredih, kar je počasno in pride do napak. Naša aplikacija to naredi preko spleta: dijak skenira QR kodo, izpolni obrazec, organizatorji pa imajo vse prijave na enem mestu.

## Cilji

1. Dijak se prijavi v manj kot minuti s telefonom.
2. Organizatorji vidijo število prijavljenih oseb po razredih in prehranske zahteve (za restavracijo).
3. Seznam se da izvoziti v CSV.
4. Prijave se zaprejo po roku ali ko je doseženo največje število oseb.
5. Celotna aplikacija teče v Dockerju in se zažene z enim ukazom.

## Uporabniki

- **Dijak** – izpolni prijavo.
- **Organizator (admin)** – pregleduje, ureja in briše prijave, gleda statistiko, nastavi rok in kapaciteto, izvozi seznam.

## Mejniki

| Mejnik | Datum |
| --- | --- |
| M1 Infrastruktura in specifikacija | 16. 12. 2026 |
| M2 Prijava dijaka deluje | 23. 12. 2026 |
| M3 Administracija (MVP) | 6. 1. 2027 |
| M4 Oddaja projekta | 13. 1. 2027 |
