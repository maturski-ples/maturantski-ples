# Navodila za razvijalce

## Zagon

```
cp .env.example .env
docker compose up --build
```

| Kaj | Naslov |
| --- | --- |
| Aplikacija | http://localhost:5000 |
| Stanje baze | http://localhost:5000/health |
| Adminer | http://localhost:8080 (PostgreSQL, strežnik `db`, podatki iz `.env`) |

Po spremembi kode: `Ctrl+C` in znova `docker compose up --build`.

## Testi

```
pip install -r requirements.txt
pytest
```

Testi tečejo tudi na GitHubu ob vsakem pushu (zavihek Actions). PR se ne da združiti, če niso zeleni.

## Struktura

```
app/
  app.py          poti (routes)
  models.py       tabele (Flask-SQLAlchemy)
  templates/      HTML predloge (Bootstrap)
  static/         CSS, slike
tests/            pytest testi
docs/             dokumentacija in vsebina wikija
```

## Pravila

Glej `CONTRIBUTING.md`: veje `feature/<št>-opis`, commiti `feat: opis (#št)`, vsak PR pregleda 1 član.

## Pogoste težave

| Težava | Rešitev |
| --- | --- |
| `port is already allocated` | nekaj že teče na tem portu, `docker ps` in `docker stop <id>` |
| `permission denied ... docker.sock` (Linux) | `sudo usermod -aG docker $USER`, odjava in prijava |
| `/health` javi napako baze | počakaj nekaj sekund, da se PostgreSQL zažene, ali `docker compose down -v` za novo bazo |
| `git push` zavrne geslo | prijava z `gh auth login` ali token |
