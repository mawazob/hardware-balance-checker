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

// 15850 becomes "15,850".
function formatAmount(amount) {
    return Number(amount).toLocaleString("en-KE");
}

// "Frank Mbui owes KES 4,500". After a change, "justChanged" gives "now owes".
function describeBalance(name, balance, justChanged) {
    const verb = justChanged ? "now owes" : "owes";

    if (balance === 0) {
        return name + " " + verb + " nothing";
    }
    return name + " " + verb + " KES " + formatAmount(balance);
}

// Show text in a message paragraph. Errors get the "is-error" class, which the CSS colors red.
function showMessage(element, text, isError) {
    element.textContent = text;
    element.classList.toggle("is-error", isError);
}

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

    if (customers.length === 0) {
        const row = document.createElement("tr");
        const cell = document.createElement("td");
        cell.colSpan = 2;
        cell.className = "empty";
        cell.textContent = "No customers yet. Add the first one to get started.";
        row.append(cell);
        customersBody.append(row);
    }

    for (const customer of customers) {
        const row = document.createElement("tr");

        const nameCell = document.createElement("td");
        nameCell.textContent = customer.customer;

        const balanceCell = document.createElement("td");
        balanceCell.textContent = formatAmount(customer.balance);
        if (customer.balance === 0) {
            balanceCell.classList.add("is-settled");
        }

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
            showMessage(
                message,
                describeBalance(result.data.customer, result.data.balance, true),
                false
            );
            amountInput.value = "";
            await loadCustomers();
        } else {
            showMessage(message, result.data.error, true);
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
        showMessage(searchResult, describeBalance(data.customer, data.balance, false), false);
    } else {
        showMessage(searchResult, data.error, true);
    }
});


// ---------- Add a customer ----------

customerForm.addEventListener("submit", async function (event) {
    event.preventDefault();

    const result = await postJson("/api/customers", { name: customerNameInput.value });

    if (result.ok) {
        showMessage(customerMessage, "Added " + result.data.customer, false);
        customerNameInput.value = "";
        await loadCustomers();
    } else {
        showMessage(customerMessage, result.data.error, true);
    }
});


// ---------- Record credit and payments ----------

setupTransactionForm("credit", "/api/credit");
setupTransactionForm("payment", "/api/payments");


// ---------- Start ----------

loadCustomers();