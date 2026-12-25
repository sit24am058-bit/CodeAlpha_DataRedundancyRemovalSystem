import re
import sqlite3
from contextlib import closing
from flask import Flask, render_template, request, redirect, url_for, flash

app = Flask(__name__)
app.secret_key = "change-this-secret"
DB = "records.db"
EMAIL = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")

def query(sql, args=()):
    with closing(sqlite3.connect(DB)) as con, con:
        con.row_factory = sqlite3.Row
        return con.execute(sql, args).fetchall()

query("CREATE TABLE IF NOT EXISTS users(id INTEGER PRIMARY KEY, name TEXT NOT NULL, email TEXT NOT NULL UNIQUE)")
query("CREATE TABLE IF NOT EXISTS blocked(id INTEGER PRIMARY KEY, email TEXT)")

@app.route("/")
def index():
    q = request.args.get("q", "").strip()
    like = f"%{q}%"
    users = query("SELECT * FROM users WHERE name LIKE ? OR email LIKE ? ORDER BY id DESC", (like, like))
    total = query("SELECT COUNT(*) FROM users")[0][0]
    blocked = query("SELECT COUNT(*) FROM blocked")[0][0]
    return render_template("index.html", users=users, q=q, total=total, blocked=blocked)

@app.post("/add")
def add():
    name = " ".join(request.form.get("name", "").split())
    email = request.form.get("email", "").strip().lower()
    if not name or not EMAIL.match(email):
        flash("Enter a name and a valid email address.", "error")
    else:
        try:
            query("INSERT INTO users(name, email) VALUES(?, ?)", (name, email))
            flash(f"Added {name}.", "ok")
        except sqlite3.IntegrityError:
            query("INSERT INTO blocked(email) VALUES(?)", (email,))
            flash(f"Duplicate blocked: {email} is already stored.", "error")
    return redirect(url_for("index"))

@app.post("/delete/<int:user_id>")
def delete(user_id):
    query("DELETE FROM users WHERE id = ?", (user_id,))
    flash("Record deleted.", "ok")
    return redirect(url_for("index"))

if __name__ == "__main__":
    app.run(debug=True)
