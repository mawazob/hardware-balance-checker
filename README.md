## Hardware Shop Balance Checker

A simple Flask app for a hardware shop in Eldoret that sells on credit. The owner types in a customer name and sees how much that customer owes, replacing the notebook lookup.

### Features

- Home page with the shop name and a search form
- Balance lookup by customer name (not case-sensitive)
- Balances stored in a SQLite database
- JSON endpoint at `/api/balance` for the lookup
- Results shown on the home page without leaving it (the page calls the API with JavaScript)
- Clear error messages for missing or unknown names

### Requirements

- Python 3
- Flask

### Setup

1. Install Flask:

   ```
   pip install flask
   ```

2. Create the database with sample customers:

python seed.py

3. Run the app:

   ```
   python app.py
   ```

4. Open `http://127.0.0.1:5000` in your browser.

### Routes

| Route | Description |
|-------|-------------|
| `/` | Home page with the shop name and search form |
| `/api/balance?name=<customer name>` | Returns the customer's balance as JSON |

### Usage

There are two ways to check a customer's balance:

1. **Search box:** open the home page `http://127.0.0.1:5000/`, type the customer's name (for example, `Alice Atieno`) and click Search. The balance appears on the page. Names are not case-sensitive.
2. **URL query:** add the name to the address in your browser:

   ```
   http://127.0.0.1:5000/api/balance?name=Alice Atieno
   ```

   This returns the balance as JSON.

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
- **Customers and transactions:** edit the sample data in seed.py, delete shop.db, and run python seed.py again.

### Pricing

For a hardware shop owner who needs a similar but customized tool, I charge a one-time setup fee of KES 10,000. 

### Notes

Customer data is stored in shop.db (not pushed to GitHub). The sample data is for testing only.

## By

Brian Mawazo