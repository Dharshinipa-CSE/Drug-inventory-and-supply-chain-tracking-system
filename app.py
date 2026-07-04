"""
Drug Inventory Management System - Backend
Built with Flask + SQLite (database is created automatically in this file,
no separate database server needed).

Run with: python app.py
"""

from flask import Flask, request, jsonify, session, send_from_directory
from datetime import datetime, date
import sqlite3
import os

app = Flask(__name__, static_folder="static", template_folder="templates")
app.secret_key = "change-this-secret-key-in-production"

DB_NAME = "drug_inventory.db"
LOW_STOCK_THRESHOLD = 10


# ---------------------------------------------------------------------
# DATABASE SETUP (in-built — runs automatically when app.py starts)
# ---------------------------------------------------------------------
def get_db():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_db()
    cur = conn.cursor()

    cur.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS drugs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            category TEXT,
            quantity INTEGER NOT NULL DEFAULT 0,
            price REAL NOT NULL DEFAULT 0,
            expiry_date TEXT NOT NULL,
            supplier TEXT
        )
    """)

    # No default user is created — users must sign up via the Sign Up form.

    # A couple of sample drugs so the dashboard isn't empty on first run
    cur.execute("SELECT COUNT(*) FROM drugs")
    if cur.fetchone()[0] == 0:
        sample_drugs = [
            ("Paracetamol 500mg", "Painkiller", 100, 2.50, "2026-12-31", "MedSupply Co"),
            ("Amoxicillin 250mg", "Antibiotic", 8, 5.00, "2026-09-15", "PharmaPlus"),
            ("Cough Syrup", "Cold & Flu", 25, 3.75, "2026-07-20", "HealthCorp"),
        ]
        cur.executemany(
            "INSERT INTO drugs (name, category, quantity, price, expiry_date, supplier) VALUES (?,?,?,?,?,?)",
            sample_drugs,
        )

    conn.commit()
    conn.close()


# ---------------------------------------------------------------------
# AUTH HELPERS
# ---------------------------------------------------------------------
def login_required(func):
    from functools import wraps

    @wraps(func)
    def wrapper(*args, **kwargs):
        if "user" not in session:
            return jsonify({"error": "Unauthorized. Please log in."}), 401
        return func(*args, **kwargs)

    return wrapper


# ---------------------------------------------------------------------
# FRONTEND ROUTE
# ---------------------------------------------------------------------
@app.route("/")
def home():
    return send_from_directory("templates", "index.html")


# ---------------------------------------------------------------------
# AUTH ROUTES
# ---------------------------------------------------------------------
@app.route("/api/signup", methods=["POST"])
def signup():
    data = request.get_json()
    username = (data.get("username") or "").strip()
    password = data.get("password") or ""

    if not username or not password:
        return jsonify({"error": "Username and password are required"}), 400

    if len(password) < 4:
        return jsonify({"error": "Password must be at least 4 characters"}), 400

    conn = get_db()
    existing = conn.execute(
        "SELECT * FROM users WHERE username = ?", (username,)
    ).fetchone()

    if existing:
        conn.close()
        return jsonify({"error": "Username already exists. Please log in instead."}), 409

    conn.execute(
        "INSERT INTO users (username, password) VALUES (?, ?)",
        (username, password),
    )
    conn.commit()
    conn.close()

    return jsonify({"message": "Account created successfully. Please log in."}), 201


@app.route("/api/login", methods=["POST"])
def login():
    data = request.get_json()
    username = data.get("username", "")
    password = data.get("password", "")

    conn = get_db()
    user = conn.execute(
        "SELECT * FROM users WHERE username = ? AND password = ?",
        (username, password),
    ).fetchone()
    conn.close()

    if user:
        session["user"] = username
        return jsonify({"message": "Login successful", "username": username})
    return jsonify({"error": "Invalid username or password"}), 401


@app.route("/api/logout", methods=["POST"])
def logout():
    session.pop("user", None)
    return jsonify({"message": "Logged out"})


@app.route("/api/session", methods=["GET"])
def check_session():
    if "user" in session:
        return jsonify({"logged_in": True, "username": session["user"]})
    return jsonify({"logged_in": False})


# ---------------------------------------------------------------------
# DRUG CRUD ROUTES
# ---------------------------------------------------------------------
@app.route("/api/drugs", methods=["GET"])
@login_required
def get_drugs():
    conn = get_db()
    drugs = conn.execute("SELECT * FROM drugs ORDER BY id DESC").fetchall()
    conn.close()
    return jsonify([dict(d) for d in drugs])


@app.route("/api/drugs", methods=["POST"])
@login_required
def add_drug():
    data = request.get_json()
    conn = get_db()
    conn.execute(
        "INSERT INTO drugs (name, category, quantity, price, expiry_date, supplier) VALUES (?,?,?,?,?,?)",
        (
            data.get("name"),
            data.get("category"),
            int(data.get("quantity", 0)),
            float(data.get("price", 0)),
            data.get("expiry_date"),
            data.get("supplier"),
        ),
    )
    conn.commit()
    conn.close()
    return jsonify({"message": "Drug added successfully"}), 201


@app.route("/api/drugs/<int:drug_id>", methods=["PUT"])
@login_required
def edit_drug(drug_id):
    data = request.get_json()
    conn = get_db()
    conn.execute(
        """UPDATE drugs SET name=?, category=?, quantity=?, price=?, expiry_date=?, supplier=?
           WHERE id=?""",
        (
            data.get("name"),
            data.get("category"),
            int(data.get("quantity", 0)),
            float(data.get("price", 0)),
            data.get("expiry_date"),
            data.get("supplier"),
            drug_id,
        ),
    )
    conn.commit()
    conn.close()
    return jsonify({"message": "Drug updated successfully"})


@app.route("/api/drugs/<int:drug_id>", methods=["DELETE"])
@login_required
def delete_drug(drug_id):
    conn = get_db()
    conn.execute("DELETE FROM drugs WHERE id=?", (drug_id,))
    conn.commit()
    conn.close()
    return jsonify({"message": "Drug deleted successfully"})


# ---------------------------------------------------------------------
# ORDER DRUG (reduces stock quantity to simulate placing an order)
# ---------------------------------------------------------------------
@app.route("/api/drugs/<int:drug_id>/order", methods=["POST"])
@login_required
def order_drug(drug_id):
    data = request.get_json()
    order_qty = int(data.get("order_quantity", 0))

    conn = get_db()
    drug = conn.execute("SELECT * FROM drugs WHERE id=?", (drug_id,)).fetchone()

    if not drug:
        conn.close()
        return jsonify({"error": "Drug not found"}), 404

    if order_qty <= 0:
        conn.close()
        return jsonify({"error": "Order quantity must be greater than 0"}), 400

    if order_qty > drug["quantity"]:
        conn.close()
        return jsonify({"error": "Not enough stock available"}), 400

    new_qty = drug["quantity"] - order_qty
    conn.execute("UPDATE drugs SET quantity=? WHERE id=?", (new_qty, drug_id))
    conn.commit()
    conn.close()

    return jsonify({"message": f"Order placed for {order_qty} unit(s) of {drug['name']}", "remaining_quantity": new_qty})


# ---------------------------------------------------------------------
# DASHBOARD ANALYTICS ROUTES
# ---------------------------------------------------------------------
@app.route("/api/drugs/low-stock", methods=["GET"])
@login_required
def low_stock():
    conn = get_db()
    drugs = conn.execute(
        "SELECT * FROM drugs WHERE quantity <= ? ORDER BY quantity ASC",
        (LOW_STOCK_THRESHOLD,),
    ).fetchall()
    conn.close()
    return jsonify([dict(d) for d in drugs])


@app.route("/api/drugs/expiring", methods=["GET"])
@login_required
def expiring_soon():
    conn = get_db()
    drugs = conn.execute("SELECT * FROM drugs ORDER BY expiry_date ASC").fetchall()
    conn.close()

    today = date.today()
    result = []
    for d in drugs:
        d = dict(d)
        try:
            exp = datetime.strptime(d["expiry_date"], "%Y-%m-%d").date()
            d["days_left"] = (exp - today).days
            d["is_expired"] = d["days_left"] < 0
        except ValueError:
            d["days_left"] = None
            d["is_expired"] = False
        result.append(d)
    return jsonify(result)


@app.route("/api/drugs/summary", methods=["GET"])
@login_required
def inventory_summary():
    conn = get_db()
    total_drugs = conn.execute("SELECT COUNT(*) FROM drugs").fetchone()[0]
    total_units = conn.execute("SELECT COALESCE(SUM(quantity),0) FROM drugs").fetchone()[0]
    total_value = conn.execute("SELECT COALESCE(SUM(quantity * price),0) FROM drugs").fetchone()[0]
    low_stock_count = conn.execute(
        "SELECT COUNT(*) FROM drugs WHERE quantity <= ?", (LOW_STOCK_THRESHOLD,)
    ).fetchone()[0]
    conn.close()
    return jsonify({
        "total_drugs": total_drugs,
        "total_units": total_units,
        "total_value": round(total_value, 2),
        "low_stock_count": low_stock_count,
    })


# ---------------------------------------------------------------------
# RUN APP
# ---------------------------------------------------------------------
if __name__ == "__main__":
    init_db()
    print("Database ready ->", os.path.abspath(DB_NAME))
    print("No default account exists. Use the Sign Up page to create your login.")
    app.run(debug=True, port=5000)
