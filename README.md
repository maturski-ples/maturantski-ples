# Maturantski ples

Spletna prijava na maturantski ples. Dijak skenira QR kodo in izpolni obrazec, organizatorji pa vidijo prijave, statistiko in izvozijo seznam v CSV.

Skupinski projekt pri predmetu Razvoj programske opreme (FERI, 2026/27).

Uporabljamo Python 3.12 (Flask), PostgreSQL 16, Bootstrap 5, Docker in GitHub Actions.

## Zagon

```
cp .env.example .env
docker compose up --build
```

- aplikacija: http://localhost:5000
- stanje baze: http://localhost:5000/health
- Adminer: http://localhost:8080 (strežnik `db`, uporabnik in geslo iz `.env`)

Ustaviš s `Ctrl+C` ali `docker compose down`.

## Testi

```
pip install -r requirements.txt
pytest
```

## Dokumentacija

Dokumentacija je v Wiki, naloge v Projects, pravila dela pa v `CONTRIBUTING.md`.
