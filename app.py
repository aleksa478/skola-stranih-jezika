from flask import Flask
from sqlalchemy import URL
from models import db, Polaznik

app = Flask(__name__, instance_relative_config=True)

app.config.from_pyfile("config.py")

app.config["SQLALCHEMY_DATABASE_URI"] = URL.create(
    "mysql+pymysql",
    username=app.config["DB_USER"],
    password=app.config["DB_PASSWORD"],
    host=app.config["DB_HOST"],
    port=app.config["DB_PORT"],
    database=app.config["DB_NAME"],
    query={"charset": "utf8mb4"}
)

app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db.init_app(app)


@app.cli.command("init-db")
def init_db():
    db.create_all()
    print("Tabele su uspesno kreirane.")


@app.route("/")
def pocetna():
    return "Škola stranih jezika"


if __name__ == "__main__":
    app.run(debug=True)