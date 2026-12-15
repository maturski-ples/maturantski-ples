# Pravila dela

1. V Projectu si izberi nalogo, dodaj se kot Assignee in daj status na In Progress.
2. Naredi svojo vejo:
   ```
   git checkout main
   git pull
   git checkout -b feature/12-obrazec-za-prijavo
   ```
3. Ko končaš, pošlji vejo na GitHub in odpri Pull Request v `main`. V opis napiši `Closes #12`.
4. Status daj na In Review in prosi nekoga za pregled.
5. Ko je PR odobren in so testi zeleni, klikni Squash and merge.

Na `main` ne pushamo direktno.

## Veje

- `feature/<št>-opis` za nove stvari
- `fix/<št>-opis` za popravke
- `docs/<št>-opis` za dokumentacijo

## Commiti

`tip: kratek opis (#št)`, tip je `feat`, `fix`, `docs`, `test` ali `chore`.

```
feat: dodan obrazec za prijavo (#12)
fix: preverjanje stevila oseb (#15)
```

## Pregled kode

- PR odobri vsaj 1 član, ki ga ni pisal
- testi morajo biti zeleni
- poglej, če koda dela, če jo razumeš in če ni v njej gesel
- raje več manjših PR kot en velik
