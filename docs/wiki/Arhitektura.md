# Arhitektura in zasnova

## Zgradba

```
Telefon / brskalnik
        |
        v
+----------------------+        +------------------+
|  web (Flask, :5000)  | -----> |  db (PostgreSQL) |
|  Python 3.12         |        |  :5432           |
+----------------------+        +------------------+
                                        ^
                                        |
                              +------------------+
                              | adminer (:8080)  |
                              +------------------+
```

Vse tri storitve so v `docker-compose.yml`. Podatki baze so v Docker volumnu `pgdata`.

## Tehnologije

| Del | Tehnologija |
| --- | --- |
| Backend | Python 3.12, Flask, Flask-SQLAlchemy |
| Baza | PostgreSQL 16 |
| Frontend | Jinja predloge, Bootstrap 5 |
| QR koda | knjižnica `qrcode` |
| Infrastruktura | Docker, Docker Compose |
| CI | GitHub Actions |

## Strani (načrt)

| Pot | Kaj dela |
| --- | --- |
| `GET /` | domača stran |
| `GET/POST /prijava` | obrazec in oddaja prijave |
| `GET /prijava/uspeh` | potrditev |
| `GET /qr` | QR koda za tiskanje (samo admin) |
| `GET/POST /admin/login`, `/admin/logout` | prijava admina |
| `GET /admin` | seznam prijav, filter, iskanje |
| `GET /admin/statistika` | statistika |
| `GET /admin/izvoz.csv` | izvoz |
| `GET/POST /admin/prijava/<id>/uredi` | urejanje |
| `POST /admin/prijava/<id>/izbrisi` | brisanje |
| `GET/POST /admin/nastavitve` | rok in največje število oseb |
| `GET /health` | preverjanje, ali dela baza |

## Podatkovni model (osnutek)

**prijava**

| Polje | Tip | Opomba |
| --- | --- | --- |
| id | integer | primarni ključ |
| ime, priimek | text | obvezno |
| email | text | obvezno, unikatno |
| razred | text | npr. 4.a |
| st_oseb | integer | 1–4 |
| prehrana | text | ena od možnosti |
| alergije | text | ni obvezno |
| opombe | text | ni obvezno |
| ustvarjeno | timestamp | čas prijave |

**admin**: id, uporabnisko_ime (unikatno), geslo_hash

**nastavitve**: id, rok_prijave (datum in čas), max_oseb (integer)

Model dokončno potrdi skrbnik baze (naloga v Projectu).
