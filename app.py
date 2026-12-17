import sqlite3
from pathlib import Path

from flask import Flask, jsonify, render_template, request

app = Flask(__name__)

SHOP_NAME = "Amoiti Hardware"
DB_PATH = Path(__file__).parent / "shop.db"

# Balance = all credit given minus all payments received.
BALANCE_SELECT = """
SELECT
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


def is_valid_amount(amount):
    """An amount must be a whole number above zero (True/False are not accepted)."""
    return isinstance(amount, int) and not isinstance(amount, bool) and amount > 0


def record_transaction(kind):
    """Shared by /api/credit and /api/payments: save one transaction, return the new balance."""
    data = get_json_body()
    name = str(data.get("name", "")).strip()
    amount = data.get("amount")

    if not name:
        return jsonify({"error": "Please provide a customer name"}), 400

    if not is_valid_amount(amount):
        return jsonify({"error": "Amount must be a whole number above zero"}), 400

    conn = get_db()
    try:
        customer = conn.execute(
            "SELECT id FROM customers WHERE name = ?", (name,)
        ).fetchone()

        if customer is None:
            return jsonify({"error": f"No customer found named '{name}'"}), 404

        with conn:  # saves the new row, or undoes it if something fails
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
    return render_template("index.html", shop_name=SHOP_NAME)


@app.route("/api/balance")
def balance():
    name = request.args.get("name", "").strip()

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
    name = str(data.get("name", "")).strip()

    if not name:
        return jsonify({"error": "Please provide a customer name"}), 400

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