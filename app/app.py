import os
import io
import qrcode

import click
from flask import Flask, render_template, send_file, request, redirect, url_for
from sqlalchemy import text
from sqlalchemy.exc import IntegrityError
from models import db, Admin, Prijava
from dotenv import load_dotenv
import seed
load_dotenv()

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


@app.route("/prijava", methods=["GET", "POST"])
def prijava():
    if request.method == "GET":
        return render_template("prijava.html", podatki={}, napake={}, razredi=RAZREDI)

    ime = request.form.get("ime", "").strip()
    priimek = request.form.get("priimek", "").strip()
    email = request.form.get("email", "").strip().lower()
    razred = request.form.get("razred", "").strip()
    alergije = request.form.get("alergije", "").strip() or None
    opombe = request.form.get("opombe", "").strip() or None

    podatki = {
        "ime": ime,
        "priimek": priimek,
        "email": email,
        "razred": razred,
        "st_oseb": request.form.get("st_oseb", "1"),
        "prehrana_vegetarijansko": request.form.get("prehrana_vegetarijansko", "0"),
        "prehrana_vegansko": request.form.get("prehrana_vegansko", "0"),
        "prehrana_brez_glutena": request.form.get("prehrana_brez_glutena", "0"),
        "prehrana_brez_laktoze": request.form.get("prehrana_brez_laktoze", "0"),
        "alergije": alergije or "",
        "opombe": opombe or "",
    }

    napake = {}

    if not ime:
        napake["ime"] = "Vpiši ime."
    if not priimek:
        napake["priimek"] = "Vpiši priimek."
    if not email or "@" not in email or "." not in email.split("@")[-1]:
        napake["email"] = "Vpiši veljaven email naslov."
    elif Prijava.query.filter_by(email=email).first():
        napake["email"] = "Ta email je že prijavljen."
    if razred not in RAZREDI:
        napake["razred"] = "Izberi svoj razred."

    def pretvori_int(vrednost, privzeto=0):
        try:
            return int(vrednost)
        except (TypeError, ValueError):
            return privzeto

    st_oseb = pretvori_int(podatki["st_oseb"], privzeto=0)
    if not (1 <= st_oseb <= 11):
        napake["st_oseb"] = "Število oseb mora biti med 1 in 11."

    st_vegetarijansko = pretvori_int(podatki["prehrana_vegetarijansko"], privzeto=-1)
    st_vegansko = pretvori_int(podatki["prehrana_vegansko"], privzeto=-1)
    st_brez_glutena = pretvori_int(podatki["prehrana_brez_glutena"], privzeto=-1)
    st_brez_laktoze = pretvori_int(podatki["prehrana_brez_laktoze"], privzeto=-1)

    diete = [st_vegetarijansko, st_vegansko, st_brez_glutena, st_brez_laktoze]
    if any(x < 0 for x in diete):
        napake["prehrana"] = "Število posebnih obrokov ne sme biti negativno."
    elif 1 <= st_oseb <= 11 and sum(diete) > st_oseb:
        napake["prehrana"] = "Posebnih obrokov je več kot oseb. Zmanjšaj število pri prehrani ali povečaj število oseb."

    if napake:
        return render_template("prijava.html", podatki=podatki, napake=napake, razredi=RAZREDI), 400

    nova_prijava = Prijava(
        ime=ime,
        priimek=priimek,
        email=email,
        razred=razred,
        st_oseb=st_oseb,
        st_vegetarijansko=st_vegetarijansko,
        st_vegansko=st_vegansko,
        st_brez_glutena=st_brez_glutena,
        st_brez_laktoze=st_brez_laktoze,
        alergije=alergije,
        opombe=opombe,
    )

    try:
        db.session.add(nova_prijava)
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        napake["email"] = "Ta email je že prijavljen."
        return render_template("prijava.html", podatki=podatki, napake=napake, razredi=RAZREDI), 400

    return redirect(url_for("prijava_uspeh"))
@app.route("/prijava/uspeh")
def prijava_uspeh():
    return render_template("uspeh.html")
    #placeholder dok ne res naredimo uspeh,html, todo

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
