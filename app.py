import os
import sqlite3
from functools import wraps

from flask import Flask, render_template, request, redirect, session
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "dev-secret-change-me")
DATABASE = "jobs.db"
STATUSES = ["Applied", "Interview", "Offer", "Rejected"]


def get_db():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_db()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL
        )
    """)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS jobs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            company TEXT NOT NULL,
            role TEXT NOT NULL,
            date_applied TEXT NOT NULL,
            status TEXT NOT NULL,
            notes TEXT
        )
    """)
    conn.commit()
    conn.close()


def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if "user_id" not in session:
            return redirect("/login")
        return view(*args, **kwargs)
    return wrapped


@app.route("/register", methods=["GET", "POST"])
def register():
    error = None
    if request.method == "POST":
        username = request.form["username"].strip()
        password = request.form["password"]
        if not username or len(password) < 6:
            error = "Enter a username and a password of at least 6 characters."
        else:
            conn = get_db()
            try:
                conn.execute(
                    "INSERT INTO users (username, password_hash) VALUES (?, ?)",
                    (username, generate_password_hash(password)),
                )
                conn.commit()
                conn.close()
                return redirect("/login")
            except sqlite3.IntegrityError:
                conn.close()
                error = "That username is already taken."
    return render_template("register.html", error=error)


@app.route("/login", methods=["GET", "POST"])
def login():
    error = None
    if request.method == "POST":
        username = request.form["username"].strip()
        password = request.form["password"]
        conn = get_db()
        user = conn.execute(
            "SELECT * FROM users WHERE username = ?", (username,)
        ).fetchone()
        conn.close()
        if user and check_password_hash(user["password_hash"], password):
            session.clear()
            session["user_id"] = user["id"]
            session["username"] = user["username"]
            return redirect("/")
        error = "Wrong username or password."
    return render_template("login.html", error=error)


@app.route("/logout")
def logout():
    session.clear()
    return redirect("/login")


@app.route("/")
@login_required
def home():
    user_id = session["user_id"]
    status = request.args.get("status", "")
    search = request.args.get("search", "").strip()

    query = "SELECT * FROM jobs WHERE user_id = ?"
    params = [user_id]
    if status in STATUSES:
        query += " AND status = ?"
        params.append(status)
    if search:
        query += " AND (company LIKE ? OR role LIKE ?)"
        params.extend([f"%{search}%", f"%{search}%"])
    query += " ORDER BY id DESC"

    conn = get_db()
    jobs = conn.execute(query, params).fetchall()

    counts = {s: 0 for s in STATUSES}
    for row in conn.execute(
        "SELECT status, COUNT(*) AS c FROM jobs WHERE user_id = ? GROUP BY status",
        (user_id,),
    ):
        counts[row["status"]] = row["c"]
    total = sum(counts.values())
    conn.close()

    return render_template(
        "index.html",
        jobs=jobs,
        counts=counts,
        total=total,
        statuses=STATUSES,
        selected_status=status,
        search=search,
        username=session["username"],
    )


@app.route("/add", methods=["POST"])
@login_required
def add():
    conn = get_db()
    conn.execute(
        "INSERT INTO jobs (user_id, company, role, date_applied, status, notes) "
        "VALUES (?, ?, ?, ?, ?, ?)",
        (
            session["user_id"],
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
@login_required
def delete(job_id):
    conn = get_db()
    conn.execute(
        "DELETE FROM jobs WHERE id = ? AND user_id = ?",
        (job_id, session["user_id"]),
    )
    conn.commit()
    conn.close()
    return redirect("/")


@app.route("/edit/<int:job_id>", methods=["GET", "POST"])
@login_required
def edit(job_id):
    conn = get_db()
    if request.method == "POST":
        conn.execute(
            "UPDATE jobs SET company=?, role=?, date_applied=?, status=?, notes=? "
            "WHERE id=? AND user_id=?",
            (
                request.form["company"],
                request.form["role"],
                request.form["date_applied"],
                request.form["status"],
                request.form["notes"],
                job_id,
                session["user_id"],
            ),
        )
        conn.commit()
        conn.close()
        return redirect("/")
    job = conn.execute(
        "SELECT * FROM jobs WHERE id = ? AND user_id = ?",
        (job_id, session["user_id"]),
    ).fetchone()
    conn.close()
    if job is None:
        return redirect("/")
    return render_template("edit.html", job=job)


init_db()

if __name__ == "__main__":
    app.run(debug=True)