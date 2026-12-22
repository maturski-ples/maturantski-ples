import os
import io
import qrcode

import click
from flask import Flask, render_template, send_file, request
from sqlalchemy import text
from models import db, Admin
from dotenv import load_dotenv
import seed

app = Flask(__name__)
app.config["SQLALCHEMY_DATABASE_URI"] = os.environ.get("DATABASE_URL", "sqlite:///lokalna.db")
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "dev-kljuc")
db.init_app(app)


@app.route("/")
def index():
    return render_template("index.html")

load_dotenv()
QR_BASE_URL = os.environ.get("QR_BASE_URL","http://127.0.0.1:5000")

@app.route("/qr-koda")
def qr_koda():
    prijava_url = f"{QR_BASE_URL.rstrip('/')}/prijava"
    qr = qrcode.make(prijava_url)
    img_io = io.BytesIO()
    qr.save(img_io, format="PNG")
    img_io.seek(0)
    return send_file(img_io, mimetype="image/png")

@app.route("/qr")
def prikaz_qr():
    return render_template("qr.html")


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
