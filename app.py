from flask import Flask

app = Flask(__name__)


@app.route("/")
def pocetna():
    return "Škola stranih jezika"


if __name__ == "__main__":
    app.run(debug=True)