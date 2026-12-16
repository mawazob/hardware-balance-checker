from flask import Flask, jsonify, render_template_string, request

app = Flask(__name__)

SHOP_NAME = "Amoiti Hardware"

# Names are stored in lowercase so searching is not case-sensitive.
BALANCES = {
    "frank mbui": 4500,
    "mary nyaga": 12800,
    "peter ronoh": 0,
    "alex mwinzi": 5500,
    "alice atieno": 15850,
}

HOME_PAGE = """
<!doctype html>
<html>
<head>
    <title>{{ shop_name }}</title>
</head>
<body>
    <h1>{{ shop_name }}</h1>
    <p>Type a customer name to see how much they owe.</p>
    <form action="/api/balance" method="get">
        <input type="text" name="name" placeholder="Customer name" required>
        <button type="submit">Search</button>
    </form>
</body>
</html>
"""


@app.route("/")
def home():
    return render_template_string(HOME_PAGE, shop_name=SHOP_NAME)


@app.route("/api/balance")
def balance():
    name = request.args.get("name", "").strip()

    if not name:
        return jsonify({"error": "Please provide a customer name"}), 400

    amount = BALANCES.get(name.lower())

    if amount is None:
        return jsonify({"error": f"No customer found named '{name}'"}), 404

    return jsonify({"customer": name, "balance": amount})


if __name__ == "__main__":
    app.run(debug=True)