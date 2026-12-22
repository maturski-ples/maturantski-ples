import os

import click
from flask import Flask, redirect, render_template, request, session, url_for
from sqlalchemy import text
from models import db, Admin, Prijava
import seed

app = Flask(__name__)
app.config["SQLALCHEMY_DATABASE_URI"] = os.environ.get("DATABASE_URL", "sqlite:///lokalna.db")
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "dev-kljuc")
db.init_app(app)


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/health")
def health():
    try:
        db.session.execute(text("SELECT 1"))
        return {"status": "ok", "database": "ok"}
    except Exception as e:
        return {"status": "error", "database": str(e)}, 500
    

RAZREDI = ["4.a", "4.b", "4.c", "4.d"]


@app.route("/prijava")
def prijava():
    # Zaenkrat samo prikaže obrazec. Shranjevanje (POST) doda backend v #25.
    return render_template("prijava.html", podatki={}, napake={}, razredi=RAZREDI)


PRIMER_PRIJAVE = {
    "ime": "Janez", "priimek": "Novak", "email": "janez.novak@gmail.com",
    "razred": "4.b", "st_oseb": 3,
    "st_vegetarijansko": 1, "st_vegansko": 0, "st_brez_glutena": 1, "st_brez_laktoze": 0,
    "alergije": "Oreščki", "opombe": None,
}


@app.route("/prijava/uspeh")
def uspeh():
    # Potrditev po oddani prijavi (#27).
    # Backend (#25) po shranjevanju nastavi session["prijava_id"] in preusmeri sem.
    # /prijava/uspeh?primer=1 pokaže stran s testnimi podatki (za pregled dizajna).
    if request.args.get("primer"):
        return render_template("uspeh.html", prijava=PRIMER_PRIJAVE)
    prijava_id = session.get("prijava_id")
    prijava = db.session.get(Prijava, prijava_id) if prijava_id else None
    if prijava is None:
        return redirect(url_for("prijava"))
    return render_template("uspeh.html", prijava=prijava)


@app.cli.command("ustvari-admina")
@click.option("--uporabnisko-ime", prompt="Uporabniško ime")
@click.password_option("--geslo", prompt="Geslo", confirmation_prompt="Ponovi geslo")
def ustvari_admina(uporabnisko_ime, geslo):
    """Naredi novega admina."""
    db.create_all()
    if Admin.query.filter_by(uporabnisko_ime=uporabnisko_ime).first():
        click.echo(f"Admin {uporabnisko_ime} že obstaja.")
        return
    admin = Admin(uporabnisko_ime=uporabnisko_ime)
    admin.nastavi_geslo(geslo)
    db.session.add(admin)
    db.session.commit()
    click.echo(f"Admin {uporabnisko_ime} je ustvarjen.")


@app.cli.command("seed")
def seed_ukaz():
    """Doda okoli 30 testnih prijav."""
    db.create_all()
    dodano = seed.napolni()
    if dodano:
        click.echo(f"Dodanih {dodano} testnih prijav.")
    else:
        click.echo("V bazi že so prijave, nisem dodal nič.")


if __name__ == "__main__":
    with app.app_context():
        db.create_all()
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))
