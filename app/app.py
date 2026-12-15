import os
from flask import Flask, render_template
from sqlalchemy import text
from models import db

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


if __name__ == "__main__":
    with app.app_context():
        db.create_all()
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))
