# Postavitev GitHuba (samo za vodjo, enkrat)

Skripta `setup_github.py` z GitHub CLI (`gh`) ustvari vse za projekt: repozitorij, oznake, mejnike, ekipe za vloge, GitHub Project s polji in sprinti ter vse naloge s podnalogami. Naloge so v `naloge.py`.

```
gh auth refresh -h github.com -s admin:org,project,workflow
python setup/setup_github.py --org IME-ORGANIZACIJE
```

Skripto se da pognati večkrat, kar je že narejeno, preskoči (stanje v `setup/.stanje.json`).
