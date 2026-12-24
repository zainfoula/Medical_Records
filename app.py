from flask import Flask, render_template, request, redirect, url_for
import sqlite3

app = Flask(__name__)

def get_db():
    db = sqlite3.connect("records.db")
    db.row_factory = sqlite3.Row
    return db


def init_db():
    with get_db() as db:
        db.execute("""
            CREATE TABLE IF NOT EXISTS records (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                date TEXT,
                name TEXT,
                number TEXT,
                diagnosis TEXT,
                medications TEXT,
                interventions TEXT
            )
        """)


@app.route("/")
def home():
    with get_db() as db:
        records = db.execute(
            "SELECT * FROM records ORDER BY id DESC"
        ).fetchall()

    return render_template("index.html", records=records)


@app.route("/add", methods=["POST"])
def add():

    date = request.form["date"]
    name = request.form["name"]
    number = request.form["number"]
    diagnosis = request.form["diagnosis"]
    medications = request.form["medications"]
    interventions = request.form["interventions"]

    with get_db() as db:
        db.execute("""
            INSERT INTO records
            (date, name, number, diagnosis, medications, interventions)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (date, name, number, diagnosis,
              medications, interventions))

    return redirect(url_for("home"))


@app.route("/edit/<int:id>", methods=["GET", "POST"])
def edit(id):

    with get_db() as db:
        record = db.execute(
            "SELECT * FROM records WHERE id=?", (id,)
        ).fetchone()

        if record is None:
            return "Record not found", 404

        if request.method == "POST":

            db.execute("""
                UPDATE records
                SET date=?, name=?, number=?,
                    diagnosis=?, medications=?, interventions=?
                WHERE id=?
            """, (
                request.form["date"],
                request.form["name"],
                request.form["number"],
                request.form["diagnosis"],
                request.form["medications"],
                request.form["interventions"],
                id
            ))

            return redirect(url_for("home"))

    return render_template("edit.html", record=record)


@app.route("/delete/<int:id>", methods=["POST"])
def delete(id):

    with get_db() as db:
        db.execute("DELETE FROM records WHERE id=?", (id,))

    return redirect(url_for("home"))


if __name__ == "__main__":
    init_db()
    app.run(debug=True)