# Prvi koraki

Če še nisi delal z Gitom, GitHubom ali Dockerjem, pojdi lepo po vrsti. Če se kje zatakne, vprašaj v Discordu.

## 1. Računi in povabilo

1. Naredi račun na github.com (če ga še nimaš) in pošlji svoje uporabniško ime vodji projekta.
2. Sprejmi povabilo v organizacijo (pride na email ali na github.com/notifications).

## 2. Namesti programe

| Program | Windows | Linux |
| --- | --- | --- |
| Git | git-scm.com/download/win | paket `git` |
| Docker | Docker Desktop (docker.com) | paketa `docker` in `docker-compose`, nato `sudo systemctl enable --now docker` |
| Urejevalnik | VS Code ali kaj drugega | VS Code, Zed … |

Na Windows po namestitvi Docker Desktop ponovno zaženi računalnik in odpri Docker Desktop, da teče v ozadju.

Nastavi Git (enkrat):

```
git config --global user.name "Ime Priimek"
git config --global user.email "tvoj@email.com"
```

Email naj bo isti kot na GitHubu, da se commiti pravilno pripišejo tebi (to rabimo za poročilo).

## 3. Prenesi projekt in ga zaženi

```
git clone https://github.com/maturski-ples/maturantski-ples.git
cd maturantski-ples
cp .env.example .env
docker compose up --build
```

Odpri http://localhost:5000. Če piše "Aplikacija teče", je vse v redu. Ustaviš s `Ctrl+C`.

Pri `git push` GitHub ne sprejme gesla. Uporabi GitHub Desktop, VS Code prijavo ali `gh auth login` (GitHub CLI).

## 4. Prvi Pull Request (vaja)

1. Na tabli v Projects najdi nalogo **"Prvi PR: dodaj se v docs/ekipa.md"** in se dodaj kot Assignee.
2. Naredi vejo:
   ```
   git checkout -b docs/ime-priimek
   ```
3. V datoteko `docs/ekipa.md` dodaj vrstico s svojim imenom, GitHub imenom in vlogo.
4. Commit in push:
   ```
   git add docs/ekipa.md
   git commit -m "docs: dodan clan Ime Priimek"
   git push -u origin docs/ime-priimek
   ```
5. Na GitHubu klikni **Compare & pull request**, napiši kratek opis in prosi nekoga za pregled.

Ko to narediš, znaš vse, kar rabiš za ostale naloge. Pravila so v `CONTRIBUTING.md`.

## 5. Kako delam na nalogi

1. Projects → izberi nalogo za trenutni sprint, ki ima tvoje področje (label).
2. Dodaj se kot Assignee, Status → In Progress.
3. Veja, delo, commit, push, PR (`Closes #številka`).
4. Status → In Review, ko PR odobrijo in se združi, gre naloga sama v Done.
