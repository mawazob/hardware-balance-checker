## Hardware Shop Balance Checker

A simple Flask app for a hardware shop in Eldoret that sells on credit. The owner types in a customer name and sees how much that customer owes, replacing the notebook lookup.

### Features

- Home page with the shop name and a search form
- Balance lookup by customer name (not case-sensitive)
- JSON endpoint at `/balance` for the lookup
- Clear error messages for missing or unknown names

### Requirements

- Python 3
- Flask

### Setup

1. Install Flask:

   ```
   pip install flask
   ```

2. Run the app:

   ```
   python app.py
   ```

3. Open `http://127.0.0.1:5000` in your browser.

### Routes

| Route | Description |
|-------|-------------|
| `/` | Home page with the shop name and search form |
| `/api/balance?name=<customer name>` | Returns the customer's balance as JSON |

**— Example**

Request:

```
/api/balance?name=Alice Atieno
```

Response:

```json
{"customer": "Alice Atieno", "balance": 15850}
```

**— Errors**

| Status | When | Response |
|--------|------|----------|
| 400 | No name provided | `{"error": "Please provide a customer name"}` |
| 404 | Customer not found | `{"error": "No customer found named '...'"}` |

### Customizing

- **Shop name:** change `SHOP_NAME` at the top of `app.py`.
- **Customers and balances:** edit the `BALANCES` dictionary in `app.py`. Use lowercase names, with amounts in KES.

### Pricing

For a hardware shop owner who needs a similar but customized tool, I charge a one-time setup fee of USD 80. 

### Notes

Balances are currently sample data stored in the code, so they reset whenever the app restarts. A future step is to store them in a file or database so customers can be added and updated.

## By

Brian Mawazo