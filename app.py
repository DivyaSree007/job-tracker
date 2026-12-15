import sqlite3
from flask import Flask, render_template, request, redirect

app = Flask(__name__)
DATABASE = "jobs.db"


def get_db():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_db()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS jobs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            company TEXT NOT NULL,
            role TEXT NOT NULL,
            date_applied TEXT NOT NULL,
            status TEXT NOT NULL,
            notes TEXT
        )
    """)
    conn.commit()
    conn.close()


@app.route("/")
def home():
    conn = get_db()
    jobs = conn.execute("SELECT * FROM jobs ORDER BY id DESC").fetchall()
    conn.close()
    return render_template("index.html", jobs=jobs)


@app.route("/add", methods=["POST"])
def add():
    conn = get_db()
    conn.execute(
        "INSERT INTO jobs (company, role, date_applied, status, notes) VALUES (?, ?, ?, ?, ?)",
        (
            request.form["company"],
            request.form["role"],
            request.form["date_applied"],
            request.form["status"],
            request.form["notes"],
        ),
    )
    conn.commit()
    conn.close()
    return redirect("/")


@app.route("/delete/<int:job_id>", methods=["POST"])
def delete(job_id):
    conn = get_db()
    conn.execute("DELETE FROM jobs WHERE id = ?", (job_id,))
    conn.commit()
    conn.close()
    return redirect("/")


@app.route("/edit/<int:job_id>", methods=["GET", "POST"])
def edit(job_id):
    conn = get_db()
    if request.method == "POST":
        conn.execute(
            "UPDATE jobs SET company=?, role=?, date_applied=?, status=?, notes=? WHERE id=?",
            (
                request.form["company"],
                request.form["role"],
                request.form["date_applied"],
                request.form["status"],
                request.form["notes"],
                job_id,
            ),
        )
        conn.commit()
        conn.close()
        return redirect("/")
    job = conn.execute("SELECT * FROM jobs WHERE id = ?", (job_id,)).fetchone()
    conn.close()
    return render_template("edit.html", job=job)


if __name__ == "__main__":
    init_db()
    app.run(debug=True)