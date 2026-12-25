from flask import Flask, request, redirect, url_for, render_template, session, flash
import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DATABASE = BASE_DIR / "lab.db"

app = Flask(__name__)
app.secret_key = "local-lab-only-change-me"


def get_db():
    connection = sqlite3.connect(DATABASE)
    connection.row_factory = sqlite3.Row
    return connection


def init_db():
    with get_db() as db:
        db.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT NOT NULL,
                password TEXT NOT NULL
            )
        """)
        db.execute("""
            CREATE TABLE IF NOT EXISTS comments (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                body TEXT NOT NULL
            )
        """)
        count = db.execute("SELECT COUNT(*) FROM users").fetchone()[0]
        if count == 0:
            db.execute(
                "INSERT INTO users (username, password) VALUES (?, ?)",
                ("student", "lab123")
            )


@app.route("/")
def index():
    return render_template("index.html", username=session.get("username"))


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username", "")
        password = request.form.get("password", "")

        # INTENTIONALLY VULNERABLE FOR THIS LOCAL SECURITY LAB:
        # user input is concatenated into SQL instead of being parameterized.
        query = (
            "SELECT * FROM users "
            f"WHERE username = '{username}' AND password = '{password}'"
        )
        with get_db() as db:
            user = db.execute(query).fetchone()

        if user:
            session["username"] = user["username"]
            return redirect(url_for("index"))

        flash("Неверный логин или пароль.")

    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("index"))


@app.route("/comments", methods=["GET", "POST"])
def comments():
    if request.method == "POST":
        body = request.form.get("body", "").strip()
        if body:
            with get_db() as db:
                db.execute("INSERT INTO comments (body) VALUES (?)", (body,))
            return redirect(url_for("comments"))

    with get_db() as db:
        all_comments = db.execute(
            "SELECT id, body FROM comments ORDER BY id DESC"
        ).fetchall()

    # The template deliberately marks comments as safe, demonstrating stored XSS.
    return render_template("comments.html", comments=all_comments)


if __name__ == "__main__":
    init_db()
    # Keep this service bound to localhost. Do not expose the vulnerable lab publicly.
    app.run(host="127.0.0.1", port=5000, debug=False)
