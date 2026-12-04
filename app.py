
import os
import time

import psycopg
from psycopg.rows import dict_row
from flask import Flask, render_template, request, redirect, url_for, flash

app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY", "campus-notes-development-key")


def get_db_connection():
    return psycopg.connect(
        host=os.getenv("DB_HOST", "db"),
        port=os.getenv("DB_PORT", "5432"),
        dbname=os.getenv("POSTGRES_DB", "campus_notes"),
        user=os.getenv("POSTGRES_USER", "campus_user"),
        password=os.getenv("POSTGRES_PASSWORD", "change_this_password"),
        row_factory=dict_row
    )


def init_db():
    for attempt in range(20):
        try:
            with get_db_connection() as conn:
                conn.execute("""
                    CREATE TABLE IF NOT EXISTS notes (
                        id SERIAL PRIMARY KEY,
                        title VARCHAR(200) NOT NULL,
                        content TEXT NOT NULL,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    )
                """)
            print("PostgreSQL database initialized successfully.")
            return
        except psycopg.OperationalError:
            if attempt == 19:
                raise
            print("Waiting for PostgreSQL to become ready...")
            time.sleep(2)


@app.route("/")
def index():
    with get_db_connection() as conn:
        notes = conn.execute(
            "SELECT * FROM notes ORDER BY created_at DESC"
        ).fetchall()

    return render_template("index.html", notes=notes)


@app.route("/add", methods=["POST"])
def add_note():
    title = request.form.get("title", "").strip()
    content = request.form.get("content", "").strip()

    if title and content:
        with get_db_connection() as conn:
            conn.execute(
                "INSERT INTO notes (title, content) VALUES (%s, %s)",
                (title, content)
            )
        flash("Note added successfully!")
    else:
        flash("Please provide both a title and content.")

    return redirect(url_for("index"))


@app.route("/delete/<int:note_id>", methods=["POST"])
def delete_note(note_id):
    with get_db_connection() as conn:
        conn.execute(
            "DELETE FROM notes WHERE id = %s",
            (note_id,)
        )

    flash("Note deleted successfully!")
    return redirect(url_for("index"))


if __name__ == "__main__":
    init_db()
    app.run(
    host=os.getenv("APP_HOST", "127.0.0.1"),
    port=5000,
    debug=False
)

