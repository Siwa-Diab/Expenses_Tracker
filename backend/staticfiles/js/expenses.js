// ==================== Modals ====================
const addExpenseModal = document.getElementById("add-expense-modal");
const editExpenseModal = document.getElementById("edit-expense-modal");
const addExpenseBtn = document.getElementById("add-expense-btn");
const closeAddExpense = document.getElementById("close-add-expense");
const closeEditExpense = document.getElementById("close-edit-expense");

addExpenseBtn.onclick = () => addExpenseModal.style.display = "block";
closeAddExpense.onclick = () => addExpenseModal.style.display = "none";
closeEditExpense.onclick = () => editExpenseModal.style.display = "none";

window.onclick = (event) => {
    if (event.target === addExpenseModal) addExpenseModal.style.display = "none";
    if (event.target === editExpenseModal) editExpenseModal.style.display = "none";
};

// ==================== Fetch Categories ====================
const fetchCategories = async () => {
    try {
        const response = await fetch("https://finance-tracker-backend-dupe.onrender.com/api/categories/", {
            headers: {
                "Authorization": "Token YOUR_TOKEN_HERE", // Replace with actual token
                "Content-Type": "application/json",
            },
        });

        if (!response.ok) throw new Error(`HTTP error! status: ${response.status}`);

        const categories = await response.json();

        const addCategorySelect = document.getElementById("add-category");
        const editCategorySelect = document.getElementById("edit-category");

        addCategorySelect.innerHTML = "<option value=''>--Select Category--</option>";
        editCategorySelect.innerHTML = "<option value=''>--Select Category--</option>";

        categories.forEach(category => {
            const option1 = document.createElement("option");
            option1.value = category.id; // Use id if backend expects it
            option1.textContent = category.name;
            addCategorySelect.appendChild(option1);

            const option2 = document.createElement("option");
            option2.value = category.id;
            option2.textContent = category.name;
            editCategorySelect.appendChild(option2);
        });

    } catch (error) {
        console.error("Error fetching categories:", error);
        alert("Failed to load categories. Check console for details.");
    }
};

// ==================== Fetch Expenses ====================
const fetchExpenses = async () => {
    const userId = "USER_ID"; // Replace with actual user ID
    const year = document.getElementById("year").value;
    const month = document.getElementById("month").value;
    const categoryId = document.getElementById("category_name")?.value || "";

    let url = `https://finance-tracker-backend-dupe.onrender.com/api/expenses/${userId}/?`;
    if (year) url += `year=${year}&`;
    if (month) url += `month=${month}&`;
    if (categoryId) url += `category_id=${categoryId}&`;

    try {
        const response = await fetch(url, {
            headers: {
                "Authorization": "Token YOUR_TOKEN_HERE", // Replace with actual token
                "Content-Type": "application/json",
            },
        });

        if (!response.ok) throw new Error(`HTTP error! status: ${response.status}`);

        const expenses = await response.json();
        const tableBody = document.getElementById("expenses-table-body");
        tableBody.innerHTML = "";

        expenses.forEach(expense => {
            const row = document.createElement("tr");
            row.innerHTML = `
                <td>${expense.amount}</td>
                <td>${expense.description}</td>
                <td>${expense.category.name || expense.category}</td>
                <td>${expense.expense_date}</td>
                <td>${expense.location}</td>
                <td>
                    <button onclick="openEditModal('${expense.id}')">Edit</button>
                </td>
            `;
            tableBody.appendChild(row);
        });
    } catch (error) {
        console.error("Error fetching expenses:", error);
        alert("Failed to load expenses. Check console for details.");
    }
};

// ==================== Open Edit Modal ====================
const openEditModal = async (expenseId) => {
    try {
        const response = await fetch(`https://finance-tracker-backend-dupe.onrender.com/api/expenses/update/${expenseId}/`, {
            headers: {
                "Authorization": "Token YOUR_TOKEN_HERE",
                "Content-Type": "application/json",
            },
        });

        if (!response.ok) throw new Error(`HTTP error! status: ${response.status}`);

        const expense = await response.json();

        document.getElementById("edit-expense-id").value = expense.id;
        document.getElementById("edit-budget").value = expense.amount;
        document.getElementById("edit-description").value = expense.description;
        document.getElementById("edit-category").value = expense.category.id; // assuming id
        document.getElementById("edit-date").value = expense.expense_date;
        document.getElementById("edit-location").value = expense.location;

        editExpenseModal.style.display = "block";

    } catch (error) {
        console.error("Error opening edit modal:", error);
        alert("Failed to load expense data.");
    }
};

// ==================== Add Expense ====================
document.getElementById("add-expense-form").onsubmit = async (event) => {
    event.preventDefault();
    const userId = "USER_ID"; // Replace with actual user ID
    const formData = new FormData(event.target);

    const data = Object.fromEntries(formData);

    try {
        const response = await fetch(`https://finance-tracker-backend-dupe.onrender.com/api/expenses/add/${userId}/`, {
            method: "POST",
            body: JSON.stringify(data),
            headers: {
                "Authorization": "Token YOUR_TOKEN_HERE",
                "Content-Type": "application/json",
            },
        });

        if (!response.ok) throw new Error(`HTTP error! status: ${response.status}`);

        addExpenseModal.style.display = "none";
        fetchExpenses();
    } catch (error) {
        console.error("Error adding expense:", error);
        alert("Failed to add expense.");
    }
};

// ==================== Edit Expense ====================
document.getElementById("edit-expense-form").onsubmit = async (event) => {
    event.preventDefault();
    const expenseId = document.getElementById("edit-expense-id").value;
    const formData = new FormData(event.target);

    const data = Object.fromEntries(formData);

    try {
        const response = await fetch(`https://finance-tracker-backend-dupe.onrender.com/api/expenses/update/${expenseId}/`, {
            method: "PUT",
            body: JSON.stringify(data),
            headers: {
                "Authorization": "Token YOUR_TOKEN_HERE",
                "Content-Type": "application/json",
            },
        });

        if (!response.ok) throw new Error(`HTTP error! status: ${response.status}`);

        editExpenseModal.style.display = "none";
        fetchExpenses();
    } catch (error) {
        console.error("Error editing expense:", error);
        alert("Failed to edit expense.");
    }
};

// ==================== Initialize ====================
fetchCategories();
fetchExpenses();