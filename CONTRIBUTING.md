# Pravila dela

## Potek dela (GitHub Flow)

1. Vzemi nalogo v Projectu (issue) in se dodaj kot **Assignee**. Status premakni na **In Progress**.
2. Posodobi `main` in naredi svojo vejo:
   ```
   git checkout main
   git pull
   git checkout -b feature/12-obrazec-za-prijavo
   ```
3. Delaj in sproti commitaj.
4. Pošlji vejo na GitHub in odpri Pull Request (PR) v `main`.
5. V opis PR napiši `Closes #12`, da se naloga ob združitvi sama zapre.
6. Status naloge premakni na **In Review** in prosi enega člana za pregled.
7. Ko je PR odobren in so testi zeleni, ga združi (Squash and merge). Veja se izbriše sama.

Na `main` ne pushamo direktno. To je tudi zaklenjeno v nastavitvah repozitorija.

## Imena vej

- `feature/<št-naloge>-kratek-opis` – nova funkcionalnost
- `fix/<št-naloge>-kratek-opis` – popravek napake
- `docs/<št-naloge>-kratek-opis` – dokumentacija

Primer: `feature/14-validacija-prijave`

## Commit sporočila

Oblika: `tip: kratek opis (#št-naloge)`

- `feat:` nova funkcionalnost
- `fix:` popravek
- `docs:` dokumentacija
- `test:` testi
- `chore:` nastavitve, Docker, CI

Primeri:
```
feat: dodan obrazec za prijavo (#12)
fix: preverjanje stevila oseb (#15)
docs: navodila za zagon (#30)
```

## Pregled kode (code review)

- Vsak PR mora odobriti vsaj 1 član, ki ga ni napisal.
- Testi (GitHub Actions) morajo biti zeleni.
- Pregledovalec preveri: ali koda dela, ali je razumljiva, ali je kaj ostalo (izpisi za razhroščevanje, gesla …).
- Komentarji naj bodo konkretni in prijazni.
- PR naj ne bo prevelik. Raje več manjših.

## Tedenska poročila

Vsako sredo (razen 30. 12.) oddamo poročilo. Do torka zvečer vsak član v Wiki stran **Tedenska poročila** napiše 2–3 stavke, kaj je naredil ta teden, s povezavami na svoje naloge in PR.
