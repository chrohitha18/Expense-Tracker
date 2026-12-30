"""Run with python app.py. Flask serves both the UI and JSON API."""
import csv
import io
import os
import secrets
import sqlite3
from datetime import date
from pathlib import Path
from flask import Flask, g, jsonify, request, session, render_template, Response, send_from_directory
from werkzeug.security import generate_password_hash, check_password_hash
from backend.database import db, close_db, initialize
from backend.operations import CATEGORIES, cents, validate, summarize, search_sort

ROOT = Path(__file__).resolve().parent.parent
FRONTEND = ROOT / "frontend"

def create_app(config=None):
    app = Flask(__name__, template_folder=str(FRONTEND), static_folder=None)
    data_dir = Path(os.environ.get("EXPENSE_DATA_DIR", ROOT / "instance"))
    app.config.update(DATABASE=str(data_dir / "expense.sqlite"), DATABASE_URL=os.environ.get("DATABASE_URL"), SECRET_KEY=os.environ.get("SECRET_KEY"),
                      SESSION_COOKIE_HTTPONLY=True, SESSION_COOKIE_SAMESITE="Lax",
                      SESSION_COOKIE_SECURE=os.environ.get("HTTPS_ONLY") == "1", MAX_CONTENT_LENGTH=65536)
    if config:
        app.config.update(config)
    if not app.config["SECRET_KEY"]:
        data_dir.mkdir(parents=True, exist_ok=True)
        key_file = data_dir / "session.key"
        try:
            with key_file.open("x") as file:
                file.write(secrets.token_hex(32))
        except FileExistsError:
            pass
        app.config["SECRET_KEY"] = key_file.read_text()
    app.teardown_appcontext(close_db)
    with app.app_context():
        initialize()

    @app.before_request
    def protect():
        if request.path.startswith("/api/"):
            if request.method not in ("GET", "HEAD") and (not session.get("csrf") or request.headers.get("X-CSRF-Token") != session["csrf"]):
                return jsonify(error="Refresh the page and try again."), 403
            if request.path not in ("/api/session", "/api/login", "/api/register", "/api/health") and not session.get("user"):
                return jsonify(error="Please sign in."), 401

    @app.get("/")
    def home():
        return render_template("dashboard.html", categories=CATEGORIES)

    @app.get("/assets/<name>")
    def assets(name):
        if name not in ("style.css", "script.js"):
            return "", 404
        return send_from_directory(FRONTEND, name)

    @app.get("/api/health")
    def health():
        db().execute("SELECT 1")
        return jsonify(status="ok", storage="postgresql" if app.config.get("DATABASE_URL") else "sqlite")

    @app.get("/api/session")
    def status():
        if "csrf" not in session:
            session["csrf"] = secrets.token_hex(24)
        return jsonify(username=session.get("username"), csrf=session["csrf"])

    @app.post("/api/register")
    @app.post("/api/login")
    def login():
        data = request.get_json(silent=True) or {}
        if not isinstance(data, dict):
            return jsonify(error="Invalid request data."), 400
        username = str(data.get("username", "")).strip().lower()
        password = str(data.get("password", ""))
        if not 3 <= len(username) <= 50 or not 8 <= len(password) <= 128:
            return jsonify(error="Use a username of 3–50 characters and a password of 8–128 characters."), 400
        if request.path.endswith("register"):
            try:
                db().execute("INSERT INTO users(username,password) VALUES (?,?)",
                             (username, generate_password_hash(password)))
                db().commit()
            except sqlite3.IntegrityError:
                return jsonify(error="Username already exists."), 409
        user = db().execute("SELECT * FROM users WHERE username=?", (username,)).fetchone()
        if not user or not check_password_hash(user["password"], password):
            return jsonify(error="Incorrect username or password."), 401
        session.clear()
        session.update(user=user["id"], username=username, csrf=secrets.token_hex(24))
        return jsonify(username=username, csrf=session["csrf"])

    @app.post("/api/logout")
    def logout():
        session.clear()
        return jsonify(ok=True)

    def rows():
        return [dict(row) for row in db().execute("SELECT id,title,kind,category,amount,date FROM transactions WHERE user_id=?", (session["user"],))]

    @app.get("/api/transactions")
    def transactions():
        items = rows()
        month = request.args.get("month", "")
        if month:
            items = [row for row in items if row["date"].startswith(month)]
        summary = summarize(items)
        filtered = search_sort(items, request.args.get("q", ""), request.args.get("category", ""),
                               request.args.get("sort", "newest"), request.args.get("kind", ""))
        budget = db().execute("SELECT amount FROM budgets WHERE user_id=? AND month=?",
                              (session["user"], month or date.today().strftime("%Y-%m"))).fetchone()
        return jsonify(items=filtered, summary=summary, budget=budget["amount"] if budget else None)

    @app.post("/api/transactions")
    @app.put("/api/transactions/<int:item_id>")
    def save(item_id=None):
        try:
            data = request.get_json(silent=True) or {}
            if not isinstance(data, dict):
                raise ValueError("Invalid data")
            values = validate(data)
        except (ValueError, TypeError):
            return jsonify(error="Enter a valid description, category, type, date and positive amount (2 decimals max)."), 400
        if item_id is None:
            db().execute("INSERT INTO transactions(title,kind,category,amount,date,user_id) VALUES (?,?,?,?,?,?)",
                         (*values, session["user"]))
        else:
            result = db().execute("UPDATE transactions SET title=?,kind=?,category=?,amount=?,date=? WHERE id=? AND user_id=?",
                                  (*values, item_id, session["user"]))
            if not result.rowcount:
                return jsonify(error="Transaction not found."), 404
        db().commit()
        return jsonify(ok=True), 201 if item_id is None else 200

    @app.delete("/api/transactions/<int:item_id>")
    def delete(item_id):
        result = db().execute("DELETE FROM transactions WHERE id=? AND user_id=?", (item_id, session["user"]))
        db().commit()
        return jsonify(ok=True) if result.rowcount else (jsonify(error="Transaction not found."), 404)

    @app.post("/api/budget")
    def budget():
        data = request.get_json(silent=True) or {}
        if not isinstance(data, dict):
            return jsonify(error="Invalid request data."), 400
        try:
            month = date.fromisoformat(data.get("month", "") + "-01").strftime("%Y-%m")
            amount = cents(data.get("amount"))
        except (ValueError, TypeError):
            return jsonify(error="Enter a month and positive budget."), 400
        db().execute("INSERT INTO budgets VALUES (?,?,?) ON CONFLICT(user_id,month) DO UPDATE SET amount=excluded.amount",
                     (session["user"], month, amount))
        db().commit()
        return jsonify(ok=True)

    @app.get("/api/export")
    def export():
        output = io.StringIO()
        writer = csv.writer(output)
        writer.writerow(["Date", "Description", "Type", "Category", "Amount (INR)"])
        for row in search_sort(rows()):
            title = row["title"]
            if title.lstrip().startswith(("=", "+", "-", "@")):
                title = "'" + title
            writer.writerow([row["date"], title, row["kind"], row["category"], f'{row["amount"]/100:.2f}'])
        return Response(output.getvalue(), mimetype="text/csv",
                        headers={"Content-Disposition": "attachment; filename=transactions.csv"})
    return app

if __name__ == "__main__":
    create_app().run(port=int(os.environ.get("PORT", 5000)))
