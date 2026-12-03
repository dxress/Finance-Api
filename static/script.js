const API_URL = "/transactions";

let transactions = [];
let editingId = null;

const form = document.getElementById("transaction-form");
const descriptionInput = document.getElementById("description");
const amountInput = document.getElementById("amount");
const typeInput = document.getElementById("type");
const transactionList = document.getElementById("transactions-list");
const feedback = document.getElementById("feedback");

const submitButton = document.getElementById("submit-button");
const cancelButton = document.getElementById("cancel-edit");

const currency = new Intl.NumberFormat("pt-BR", {
    style: "currency",
    currency: "BRL"
});

function showFeedback(message, type) {
    feedback.textContent = message;
    feedback.className = type;
}

function formatMoney(value) {
    return currency.format(value);
}

async function getErrorMessage(response) {
    try {
        const data = await response.json();

        if (Array.isArray(data.detail)) {
            return data.detail.map(error => error.msg).join(" | ");
        }

        return data.detail || "Ocorreu um erro.";
    } catch {
        return "Não foi possível completar a operação.";
    }
}

async function loadTransactions() {
    try {
        const response = await fetch(API_URL);

        if (!response.ok) {
            throw new Error(await getErrorMessage(response));
        }

        transactions = await response.json();

        renderTransactions();

    } catch (error) {
        showFeedback(error.message, "error");
    }
}

function renderTransactions() {
    const income = transactions
        .filter(item => item.type === "income")
        .reduce((total, item) => total + Number(item.amount), 0);

    const expenses = transactions
        .filter(item => item.type === "expense")
        .reduce((total, item) => total + Number(item.amount), 0);

    document.getElementById("balance").textContent =
        formatMoney(income - expenses);

    document.getElementById("income-total").textContent =
        formatMoney(income);

    document.getElementById("expense-total").textContent =
        formatMoney(expenses);

    document.getElementById("transaction-count").textContent =
        transactions.length;

    transactionList.replaceChildren();

    if (transactions.length === 0) {
        const row = document.createElement("tr");
        const cell = document.createElement("td");

        cell.colSpan = 4;
        cell.className = "empty-state";
        cell.textContent = "Nenhuma transação cadastrada.";

        row.appendChild(cell);
        transactionList.appendChild(row);

        return;
    }

    [...transactions].reverse().forEach(item => {
        const row = document.createElement("tr");
        row.dataset.id = item.id;

        const description = document.createElement("td");
        description.textContent = item.description;

        const type = document.createElement("td");
        const badge = document.createElement("span");

        badge.className = item.type === "income"
            ? "badge badge-income"
            : "badge badge-expense";

        badge.textContent = item.type === "income"
            ? "Receita"
            : "Despesa";

        type.appendChild(badge);

        const amount = document.createElement("td");

        amount.className = item.type === "income"
            ? "amount-income"
            : "amount-expense";

        amount.textContent =
            (item.type === "income" ? "+ " : "- ") +
            formatMoney(item.amount);

        const actions = document.createElement("td");

        const editButton = document.createElement("button");
        editButton.type = "button";
        editButton.className = "action-button edit-button";
        editButton.dataset.action = "edit";
        editButton.textContent = "Editar";

        const deleteButton = document.createElement("button");
        deleteButton.type = "button";
        deleteButton.className = "action-button delete-button";
        deleteButton.dataset.action = "delete";
        deleteButton.textContent = "Excluir";

        actions.append(editButton, deleteButton);
        row.append(description, type, amount, actions);

        transactionList.appendChild(row);
    });
}

form.addEventListener("submit", async function(event) {
    event.preventDefault();

    const payload = {
        description: descriptionInput.value.trim(),
        amount: Number(amountInput.value),
        type: typeInput.value
    };

    const isEditing = editingId !== null;

    try {
        const response = await fetch(
            isEditing ? `${API_URL}/${editingId}` : API_URL,
            {
                method: isEditing ? "PUT" : "POST",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify(payload)
            }
        );

        if (!response.ok) {
            throw new Error(await getErrorMessage(response));
        }

        showFeedback(
            isEditing
                ? "Transação atualizada com sucesso!"
                : "Transação cadastrada com sucesso!",
            "success"
        );

        resetForm();
        await loadTransactions();

    } catch (error) {
        showFeedback(error.message, "error");
    }
});

transactionList.addEventListener("click", async function(event) {
    const button = event.target.closest("button[data-action]");

    if (!button) return;

    const row = button.closest("tr");
    const id = Number(row.dataset.id);

    if (button.dataset.action === "edit") {
        const transaction = transactions.find(item => item.id === id);

        if (!transaction) return;

        editingId = id;

        descriptionInput.value = transaction.description;
        amountInput.value = transaction.amount;
        typeInput.value = transaction.type;

        document.getElementById("form-title").textContent =
            "Editar transação";

        submitButton.textContent = "Salvar alterações";
        cancelButton.hidden = false;

        return;
    }

    if (button.dataset.action === "delete") {
        if (!confirm("Deseja realmente excluir esta transação?")) {
            return;
        }

        try {
            const response = await fetch(`${API_URL}/${id}`, {
                method: "DELETE"
            });

            if (!response.ok) {
                throw new Error(await getErrorMessage(response));
            }

            showFeedback("Transação excluída com sucesso!", "success");

            if (editingId === id) {
                resetForm();
            }

            await loadTransactions();

        } catch (error) {
            showFeedback(error.message, "error");
        }
    }
});

function resetForm() {
    form.reset();
    editingId = null;

    document.getElementById("form-title").textContent =
        "Nova transação";

    submitButton.textContent = "+ Adicionar transação";
    cancelButton.hidden = true;
}

cancelButton.addEventListener("click", resetForm);

document.getElementById("refresh-button")
    .addEventListener("click", loadTransactions);

loadTransactions();