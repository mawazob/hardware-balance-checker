const form = document.getElementById("search-form");
const input = document.getElementById("name-input");
const result = document.getElementById("result");

form.addEventListener("submit", async function (event) {
    event.preventDefault();

    const name = input.value;
    const response = await fetch("/api/balance?name=" + encodeURIComponent(name));
    const data = await response.json();

    if (response.ok) {
        result.textContent = data.customer + " owes KES " + data.balance;
    } else {
        result.textContent = data.error;
    }
});