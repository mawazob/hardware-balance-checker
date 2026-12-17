import sqlite3
from pathlib import Path

from flask import Flask, jsonify, render_template, request

app = Flask(__name__)

SHOP_NAME = "Amoiti Hardware"
DB_PATH = Path(__file__).parent / "shop.db"

# Limits that guard against typos and bad data.
MAX_NAME_LENGTH = 100
MAX_AMOUNT = 10_000_000  # KES per credit or payment

# Balance = all credit given minus all payments received.
BALANCE_SELECT = """
SELECT
    customers.id,
    customers.name,
    COALESCE(SUM(CASE transactions.type
        WHEN 'credit' THEN transactions.amount
        WHEN 'payment' THEN -transactions.amount
    END), 0) AS balance
FROM customers
LEFT JOIN transactions ON transactions.customer_id = customers.id
"""

# One customer's balance.
BALANCE_QUERY = BALANCE_SELECT + """
WHERE customers.name = ?
GROUP BY customers.id
"""

# Every customer's balance, in alphabetical order.
ALL_BALANCES_QUERY = BALANCE_SELECT + """
GROUP BY customers.id
ORDER BY customers.name
"""


def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def get_json_body():
    """Return the JSON sent with the request as a dictionary (empty if missing or invalid)."""
    data = request.get_json(silent=True)
    return data if isinstance(data, dict) else {}


def clean_name(value):
    """Tidy a typed name: trim it and collapse repeated spaces. Anything but text becomes empty."""
    if not isinstance(value, str):
        return ""
    return " ".join(value.split())


def is_valid_amount(amount):
    """An amount must be a whole number from 1 up to MAX_AMOUNT (True/False are not accepted)."""
    return (
        isinstance(amount, int)
        and not isinstance(amount, bool)
        and 1 <= amount <= MAX_AMOUNT
    )


def record_transaction(kind):
    """Shared by /api/credit and /api/payments: save one transaction, return the new balance."""
    data = get_json_body()
    name = clean_name(data.get("name"))
    amount = data.get("amount")

    if not name:
        return jsonify({"error": "Please provide a customer name"}), 400

    if not is_valid_amount(amount):
        return jsonify(
            {"error": f"Amount must be a whole number from 1 to {MAX_AMOUNT:,}"}
        ), 400

    conn = get_db()
    try:
        with conn:  # saves everything inside, or undoes it if something fails
            # Lock the database before reading the balance, so two payments
            # arriving at the same moment can't both pass the check below.
            conn.execute("BEGIN IMMEDIATE")

            customer = conn.execute(BALANCE_QUERY, (name,)).fetchone()

            if customer is None:
                return jsonify({"error": f"No customer found named '{name}'"}), 404

            if kind == "payment" and amount > customer["balance"]:
                if customer["balance"] <= 0:
                    message = f"{customer['name']} owes nothing, so there is nothing to pay"
                else:
                    message = (
                        f"{customer['name']} only owes KES {customer['balance']:,}, "
                        f"so a payment of KES {amount:,} is too much"
                    )
                return jsonify({"error": message}), 409

            conn.execute(
                "INSERT INTO transactions (customer_id, type, amount) VALUES (?, ?, ?)",
                (customer["id"], kind, amount),
            )

            row = conn.execute(BALANCE_QUERY, (name,)).fetchone()
    finally:
        conn.close()

    return jsonify({"customer": row["name"], "balance": row["balance"]}), 201


@app.route("/")
def home():
    return render_template(
        "index.html",
        shop_name=SHOP_NAME,
        max_name_length=MAX_NAME_LENGTH,
        max_amount=MAX_AMOUNT,
    )


@app.route("/api/balance")
def balance():
    name = clean_name(request.args.get("name", ""))

    if not name:
        return jsonify({"error": "Please provide a customer name"}), 400

    conn = get_db()
    try:
        row = conn.execute(BALANCE_QUERY, (name,)).fetchone()
    finally:
        conn.close()

    if row is None:
        return jsonify({"error": f"No customer found named '{name}'"}), 404

    return jsonify({"customer": row["name"], "balance": row["balance"]})


@app.route("/api/customers", methods=["GET"])
def list_customers():
    conn = get_db()
    try:
        rows = conn.execute(ALL_BALANCES_QUERY).fetchall()
    finally:
        conn.close()

    customers = [{"customer": row["name"], "balance": row["balance"]} for row in rows]
    return jsonify(customers)


@app.route("/api/customers", methods=["POST"])
def add_customer():
    data = get_json_body()
    name = clean_name(data.get("name"))

    if not name:
        return jsonify({"error": "Please provide a customer name"}), 400

    if len(name) > MAX_NAME_LENGTH:
        return jsonify(
            {"error": f"Name must be {MAX_NAME_LENGTH} characters or fewer"}
        ), 400

    conn = get_db()
    try:
        with conn:
            conn.execute("INSERT INTO customers (name) VALUES (?)", (name,))
    except sqlite3.IntegrityError:
        return jsonify({"error": f"A customer named '{name}' already exists"}), 409
    finally:
        conn.close()

    return jsonify({"customer": name, "balance": 0}), 201


@app.route("/api/credit", methods=["POST"])
def add_credit():
    return record_transaction("credit")


@app.route("/api/payments", methods=["POST"])
def add_payment():
    return record_transaction("payment")


if __name__ == "__main__":
    app.run(debug=True)