import sqlite3
from pathlib import Path

from flask import Flask, jsonify, render_template, request

app = Flask(__name__)

SHOP_NAME = "Amoiti Hardware"
DB_PATH = Path(__file__).parent / "shop.db"

# Balance = all credit given minus all payments received.
BALANCE_QUERY = """
SELECT
    customers.name,
    COALESCE(SUM(CASE transactions.type
        WHEN 'credit' THEN transactions.amount
        WHEN 'payment' THEN -transactions.amount
    END), 0) AS balance
FROM customers
LEFT JOIN transactions ON transactions.customer_id = customers.id
WHERE customers.name = ?
GROUP BY customers.id
"""


def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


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


if __name__ == "__main__":
    app.run(debug=True)