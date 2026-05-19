import sqlite3
import string
import random

from flask import Flask, render_template, request, redirect

app = Flask(__name__)

DATABASE = "shortener.db"


# -------------------------
# Database setup
# -------------------------

def init_db():
    """
    Initialize SQLite database.
    """
    with sqlite3.connect(DATABASE) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS urls (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                original_url TEXT NOT NULL,
                short_code TEXT UNIQUE NOT NULL,
                access_count INTEGER DEFAULT 0
            )
        """)


# -------------------------
# Generate short code
# -------------------------

def generate_short_code(length=6):
    """
    Generate random short code.
    """
    characters = string.ascii_letters + string.digits

    return "".join(random.choice(characters) for _ in range(length))


# -------------------------
# Home page
# -------------------------

@app.route("/", methods=["GET", "POST"])
def index():

    short_url = None

    if request.method == "POST":

        original_url = request.form["url"]

        short_code = generate_short_code()

        with sqlite3.connect(DATABASE) as conn:
            conn.execute(
                "INSERT INTO urls (original_url, short_code) VALUES (?, ?)",
                (original_url, short_code)
            )

        short_url = request.host_url + short_code

    return render_template("index.html", short_url=short_url)


# -------------------------
# Redirect short URL
# -------------------------

@app.route("/<short_code>")
def redirect_url(short_code):

    with sqlite3.connect(DATABASE) as conn:

        cursor = conn.execute(
            "SELECT original_url, access_count FROM urls WHERE short_code = ?",
            (short_code,)
        )

        row = cursor.fetchone()

        if row:

            original_url, access_count = row

            conn.execute(
                "UPDATE urls SET access_count = ? WHERE short_code = ?",
                (access_count + 1, short_code)
            )

            return redirect(original_url)

    return "URL not found", 404


# -------------------------
# Analytics page
# -------------------------

@app.route("/analytics")
def analytics():

    with sqlite3.connect(DATABASE) as conn:

        cursor = conn.execute("""
            SELECT original_url, short_code, access_count
            FROM urls
            ORDER BY access_count DESC
        """)

        rows = cursor.fetchall()

    return render_template("index.html", analytics=rows)


# -------------------------
# Main
# -------------------------

if __name__ == "__main__":

    init_db()

    app.run(debug=True)