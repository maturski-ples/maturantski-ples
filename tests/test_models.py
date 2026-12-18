import sys
import os

import pytest
from sqlalchemy.exc import IntegrityError

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "app"))

from app import app
from models import db, Prijava, Admin


@pytest.fixture
def baza():
    with app.app_context():
        db.create_all()
        yield db
        db.session.rollback()
        db.drop_all()


def nova_prijava(**polja):
    podatki = dict(ime="Ana", priimek="Novak", email="ana@example.com", razred="4.a", st_oseb=2)
    podatki.update(polja)
    return Prijava(**podatki)


def test_prijava_se_shrani(baza):
    baza.session.add(nova_prijava())
    baza.session.commit()

    p = Prijava.query.one()
    assert p.st_vegetarijansko == 0
    assert p.ustvarjeno is not None


def test_email_je_unikaten(baza):
    baza.session.add(nova_prijava())
    baza.session.commit()
    baza.session.add(nova_prijava(ime="Maja"))
    with pytest.raises(IntegrityError):
        baza.session.commit()


def test_st_oseb_najvec_11(baza):
    baza.session.add(nova_prijava(st_oseb=12))
    with pytest.raises(IntegrityError):
        baza.session.commit()


def test_admin_geslo_je_hashirano(baza):
    admin = Admin(uporabnisko_ime="admin")
    admin.nastavi_geslo("skrivnost")
    assert admin.geslo_hash != "skrivnost"
    assert admin.preveri_geslo("skrivnost")
    assert not admin.preveri_geslo("napacno")


def test_ukaz_ustvari_admina(baza):
    runner = app.test_cli_runner()
    rezultat = runner.invoke(args=["ustvari-admina", "--uporabnisko-ime", "admin", "--geslo", "skrivnost"])
    assert "je ustvarjen" in rezultat.output
    assert Admin.query.filter_by(uporabnisko_ime="admin").one().preveri_geslo("skrivnost")


def test_seed_doda_30_prijav(baza):
    runner = app.test_cli_runner()
    runner.invoke(args=["seed"])
    assert Prijava.query.count() == 30
    assert len({p.razred for p in Prijava.query.all()}) > 1

    # drugič ne doda še enkrat
    runner.invoke(args=["seed"])
    assert Prijava.query.count() == 30
