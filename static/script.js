// ---------- Elements ----------

const searchForm = document.getElementById("search-form");
const searchInput = document.getElementById("name-input");
const searchResult = document.getElementById("result");

const customerForm = document.getElementById("customer-form");
const customerNameInput = document.getElementById("customer-name");
const customerMessage = document.getElementById("customer-message");

const customersBody = document.getElementById("customers-body");
const customerSelects = [
    document.getElementById("credit-customer"),
    document.getElementById("payment-customer"),
];


// ---------- Helpers ----------

// Send JSON to the backend and return { ok, data }.
async function postJson(url, body) {
    try {
        const response = await fetch(url, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(body),
        });
        const data = await response.json();
        return { ok: response.ok, data: data };
    } catch (error) {
        return { ok: false, data: { error: "Could not reach the server" } };
    }
}

// Fetch every customer and redraw the table and the two dropdowns.
async function loadCustomers() {
    const response = await fetch("/api/customers");
    const customers = await response.json();

    // The table. textContent (not innerHTML) keeps typed names from being read as HTML.
    customersBody.replaceChildren();
    for (const customer of customers) {
        const row = document.createElement("tr");

        const nameCell = document.createElement("td");
        nameCell.textContent = customer.customer;

        const balanceCell = document.createElement("td");
        balanceCell.textContent = customer.balance;

        row.append(nameCell, balanceCell);
        customersBody.append(row);
    }

    // The dropdowns. Remember the current choice so it survives the redraw.
    for (const select of customerSelects) {
        const previous = select.value;
        select.replaceChildren();

        const placeholder = document.createElement("option");
        placeholder.value = "";
        placeholder.textContent = "Choose customer";
        select.append(placeholder);

        for (const customer of customers) {
            const option = document.createElement("option");
            option.value = customer.customer;
            option.textContent = customer.customer;
            select.append(option);
        }

        select.value = previous;
    }
}

// Wire up a credit or payment form. "prefix" is "credit" or "payment".
function setupTransactionForm(prefix, url) {
    const form = document.getElementById(prefix + "-form");
    const select = document.getElementById(prefix + "-customer");
    const amountInput = document.getElementById(prefix + "-amount");
    const message = document.getElementById(prefix + "-message");

    form.addEventListener("submit", async function (event) {
        event.preventDefault();

        const result = await postJson(url, {
            name: select.value,
            amount: Number(amountInput.value),
        });

        if (result.ok) {
            message.textContent =
                result.data.customer + " now owes KES " + result.data.balance;
            amountInput.value = "";
            await loadCustomers();
        } else {
            message.textContent = result.data.error;
        }
    });
}


// ---------- Check a balance ----------

searchForm.addEventListener("submit", async function (event) {
    event.preventDefault();

    const name = searchInput.value;
    const response = await fetch("/api/balance?name=" + encodeURIComponent(name));
    const data = await response.json();

    if (response.ok) {
        searchResult.textContent = data.customer + " owes KES " + data.balance;
    } else {
        searchResult.textContent = data.error;
    }
});


// ---------- Add a customer ----------

customerForm.addEventListener("submit", async function (event) {
    event.preventDefault();

    const result = await postJson("/api/customers", { name: customerNameInput.value });

    if (result.ok) {
        customerMessage.textContent = "Added " + result.data.customer;
        customerNameInput.value = "";
        await loadCustomers();
    } else {
        customerMessage.textContent = result.data.error;
    }
});


// ---------- Record credit and payments ----------

setupTransactionForm("credit", "/api/credit");
setupTransactionForm("payment", "/api/payments");


// ---------- Start ----------

loadCustomers();