from datetime import datetime

from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import check_password_hash, generate_password_hash

db = SQLAlchemy()


class Prijava(db.Model):
    __tablename__ = "prijava"

    id = db.Column(db.Integer, primary_key=True)
    ime = db.Column(db.Text, nullable=False)
    priimek = db.Column(db.Text, nullable=False)
    email = db.Column(db.Text, unique=True, nullable=False)
    razred = db.Column(db.Text, nullable=False)
    st_oseb = db.Column(db.Integer, nullable=False, default=1)
    st_vegetarijansko = db.Column(db.Integer, nullable=False, default=0)
    st_vegansko = db.Column(db.Integer, nullable=False, default=0)
    st_brez_glutena = db.Column(db.Integer, nullable=False, default=0)
    st_brez_laktoze = db.Column(db.Integer, nullable=False, default=0)
    alergije = db.Column(db.Text)
    opombe = db.Column(db.Text)
    ustvarjeno = db.Column(db.DateTime, nullable=False, default=datetime.now)

    __table_args__ = (
        db.CheckConstraint("st_oseb BETWEEN 1 AND 11", name="st_oseb_1_11"),
    )

    def __repr__(self):
        return f"<Prijava {self.ime} {self.priimek} ({self.razred})>"


class Admin(db.Model):
    __tablename__ = "admin"

    id = db.Column(db.Integer, primary_key=True)
    uporabnisko_ime = db.Column(db.Text, unique=True, nullable=False)
    geslo_hash = db.Column(db.Text, nullable=False)

    def nastavi_geslo(self, geslo):
        self.geslo_hash = generate_password_hash(geslo)

    def preveri_geslo(self, geslo):
        return check_password_hash(self.geslo_hash, geslo)

    def __repr__(self):
        return f"<Admin {self.uporabnisko_ime}>"
