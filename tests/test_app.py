import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "app"))

from app import app


def test_index():
    client = app.test_client()
    response = client.get("/")
    assert response.status_code == 200
    assert "Maturantski ples" in response.get_data(as_text=True)


def test_health():
    client = app.test_client()
    response = client.get("/health")
    assert response.status_code == 200


def test_uspeh_primer():
    client = app.test_client()
    response = client.get("/prijava/uspeh?primer=1")
    html = response.get_data(as_text=True)
    assert response.status_code == 200
    assert "Prijava je oddana" in html
    assert "1× vegetarijansko" in html
    assert "1× brez glutena" in html
    assert "1× običajni meni" in html
    assert "vegansko" not in html


def test_uspeh_brez_prijave_preusmeri_na_obrazec():
    client = app.test_client()
    response = client.get("/prijava/uspeh")
    assert response.status_code == 302
    assert response.headers["Location"].endswith("/prijava")
