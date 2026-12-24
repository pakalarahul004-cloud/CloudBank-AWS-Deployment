import os
import csv
import io
import sqlite3
import uuid
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation
from pathlib import Path

from flask import Flask, render_template, request, redirect, url_for, flash, Response

ROOT = Path(__file__).resolve().parent.parent
app = Flask(__name__, template_folder=str(ROOT / "frontend" / "templates"),
            static_folder=str(ROOT / "frontend" / "static"))
app.secret_key = os.environ.get("FLASK_SECRET_KEY", "local-classroom-demo-only")
DB = Path(os.environ.get("BANK_DB", str(ROOT / "bank.sqlite3")))
cloud = None
if os.environ.get("BANK_BACKEND") == "dynamodb":
    from database.cloud_store import CloudStore
    cloud = CloudStore()


def connect():
    db = sqlite3.connect(DB)
    db.row_factory = sqlite3.Row
    db.execute("PRAGMA foreign_keys=ON")
    db.executescript((ROOT / "database" / "schema.sql").read_text(encoding="utf-8"))
    return db


def cents(value):
    try:
        amount = Decimal(value)
        if not amount.is_finite() or amount <= 0 or amount > 1000000 or amount != amount.quantize(Decimal("0.01")):
            raise ValueError("Enter a positive amount with at most two decimal places.")
        return int(amount * 100)
    except InvalidOperation:
        raise ValueError("Enter a valid amount.") from None


def money(value):
    return f"{int(value) / 100:,.2f}"


app.jinja_env.filters["money"] = money


def record(db, user, kind, amount, peer=None):
    db.execute("INSERT INTO transactions VALUES (?,?,?,?,?,?)",
               (str(uuid.uuid4()), user, kind, amount, peer,
                datetime.now(timezone.utc).isoformat(timespec="seconds")))


def transact(user, kind, amount, peer=None):
    if kind not in ("deposit", "withdrawal", "transfer") or amount <= 0:
        raise ValueError("Invalid transaction.")
    if cloud:
        cloud.transact(user, kind, amount, peer)
        return
    db = connect()
    try:
        with db:
            db.execute("BEGIN IMMEDIATE")
            if not db.execute("SELECT 1 FROM users WHERE user_id=?", (user,)).fetchone():
                raise ValueError("Account not found.")
            if kind == "transfer":
                if not peer or peer == user or not db.execute("SELECT 1 FROM users WHERE user_id=?", (peer,)).fetchone():
                    raise ValueError("Choose another existing account.")
            if kind == "deposit":
                db.execute("UPDATE users SET balance=balance+? WHERE user_id=?", (amount, user))
            else:
                result = db.execute("UPDATE users SET balance=balance-? WHERE user_id=? AND balance>=?", (amount, user, amount))
                if result.rowcount != 1:
                    raise ValueError("Insufficient balance.")
            record(db, user, kind, amount, peer)
            if kind == "transfer":
                db.execute("UPDATE users SET balance=balance+? WHERE user_id=?", (amount, peer))
                record(db, peer, "transfer received", amount, user)
    finally:
        db.close()


@app.route("/", methods=["GET"])
def home():
    if cloud:
        users, rows, totals = cloud.overview()
        return render_template("home.html", users=users, rows=rows, totals=totals)
    with connect() as db:
        users = db.execute("SELECT * FROM users ORDER BY name").fetchall()
        rows = db.execute("SELECT t.*, u.name FROM transactions t JOIN users u USING(user_id) ORDER BY t.created_at DESC, t.transaction_id DESC").fetchall()
        totals = db.execute("SELECT kind, COUNT(*) AS count, SUM(amount) AS amount FROM transactions GROUP BY kind").fetchall()
    return render_template("home.html", users=users, rows=rows, totals=totals)


@app.post("/accounts")
def create_account():
    name = request.form.get("name", "").strip()
    if not 1 <= len(name) <= 80:
        flash("Enter a name of up to 80 characters.")
    else:
        if cloud:
            cloud.create_account(name)
        else:
            with connect() as db:
                db.execute("INSERT INTO users VALUES (?,?,0)", (str(uuid.uuid4()), name))
        flash("Demo account created.")
    return redirect(url_for("home"))


@app.post("/transactions")
def submit_transaction():
    try:
        kind = request.form.get("kind", "")
        amount = cents(request.form.get("amount", ""))
        transact(request.form.get("user_id", ""), kind, amount, request.form.get("peer"))
        if cloud:
            from database.cloud_store import notify
            notify(kind, amount)
        flash("Transaction recorded.")
    except ValueError as exc:
        flash(str(exc))
    return redirect(url_for("home"))


@app.get("/reports/transactions.csv")
def export_transactions():
    if cloud:
        _, rows, _ = cloud.overview()
    else:
        with connect() as db:
            rows = db.execute("SELECT * FROM transactions ORDER BY created_at DESC").fetchall()
    output = io.StringIO(newline="")
    writer = csv.writer(output)
    writer.writerow(["transaction_id", "user_id", "kind", "amount_cents", "created_at"])
    for row in rows:
        writer.writerow([row[k] for k in ("transaction_id", "user_id", "kind", "amount", "created_at")])
    return Response(output.getvalue(), mimetype="text/csv",
                    headers={"Content-Disposition": "attachment; filename=cloudbank-transactions.csv"})

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000)



