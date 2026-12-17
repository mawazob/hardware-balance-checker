import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).parent
DB_PATH = BASE_DIR / "shop.db"
SCHEMA_PATH = BASE_DIR / "schema.sql"

# (customer name, [(type, amount in KES), ...])
SAMPLE_DATA = [
    ("Frank Mbui", [("credit", 4500)]),
    ("Mary Nyaga", [("credit", 15000), ("payment", 2200)]),
    ("Peter Ronoh", [("credit", 3000), ("payment", 3000)]),
    ("Alex Mwinzi", [("credit", 5500)]),
    ("Alice Atieno", [("credit", 15850)]),
]


def main():
    conn = sqlite3.connect(DB_PATH)
    conn.executescript(SCHEMA_PATH.read_text())

    count = conn.execute("SELECT COUNT(*) FROM customers").fetchone()[0]
    if count > 0:
        print("Database already has customers, nothing added.")
        conn.close()
        return

    for name, transactions in SAMPLE_DATA:
        cursor = conn.execute("INSERT INTO customers (name) VALUES (?)", (name,))
        customer_id = cursor.lastrowid
        for kind, amount in transactions:
            conn.execute(
                "INSERT INTO transactions (customer_id, type, amount) VALUES (?, ?, ?)",
                (customer_id, kind, amount),
            )

    conn.commit()
    conn.close()
    print("Database created with sample customers.")


if __name__ == "__main__":
    main()