# Maturantski ples – spletna prijava

Spletna aplikacija za prijavo dijakov na maturantski ples. Dijak skenira QR kodo, odpre se obrazec, kjer vpiše svoje podatke, razred, število oseb in prehranske zahteve. Organizatorji v administraciji vidijo vse prijave, statistiko in lahko izvozijo seznam v CSV.

Skupinski projekt pri predmetu Razvoj programske opreme (FERI, 2026/27).

## Tehnologije

- Python 3.12 + Flask
- PostgreSQL 16
- HTML + Bootstrap 5 (Jinja predloge)
- Docker in Docker Compose
- GitHub Actions (testi in gradnja)

## Zagon z Dockerjem

```
cp .env.example .env
docker compose up --build
```

- aplikacija: http://localhost:5000
- preverjanje baze: http://localhost:5000/health
- Adminer (pregled baze): http://localhost:8080 (sistem PostgreSQL, strežnik `db`, uporabnik in geslo iz `.env`)

Ustavljanje: `Ctrl+C` ali `docker compose down`. Brisanje baze: `docker compose down -v`.

## Testi

```
pip install -r requirements.txt
pytest
```

## Kje je kaj

- `app/` – Flask aplikacija (`app.py`, `models.py`, predloge v `templates/`)
- `tests/` – testi (pytest)
- `docs/wiki/` – vsebina za GitHub Wiki
- `CONTRIBUTING.md` – pravila dela (veje, commiti, pregled kode)

Načrt dela je v zavihku **Projects**, dokumentacija pa v **Wiki**. Novi člani naj najprej preberejo stran **Prvi koraki** v Wikiju.
