const form = document.getElementById("itemForm");
const tableBody = document.querySelector("#itemsTable tbody");

// Fetch items from backend and populate table
async function fetchItems() {
  const res = await fetch("http://127.0.0.1:5000/items");
  const data = await res.json();

  const tableBody = document.querySelector("#itemsTable tbody");
  tableBody.innerHTML = ""; // clear table

  data.forEach((item, index) => { // index starts from 0
    const tr = document.createElement("tr");
    tr.innerHTML = `
      <td>${index + 1}</td>          <!-- Serial number for user -->
      <td>${item.name}</td>
      <td>${item.quantity}</td>
      <td>${item.date ? new Date(item.date).toLocaleDateString() : ""}</td>
      <td>${item.reminder || ""}</td>
      <td>${item.status || ""}</td>
      <td>
        <button onclick="updateItem(${item.id})">Update</button>
        <button onclick="deleteItem(${item.id})">Delete</button>
      </td>
    `;
    tableBody.appendChild(tr);
  });
}


// Add new item
form.addEventListener("submit", async e => {
  e.preventDefault();
  const name = document.getElementById("name").value;
  const quantity = document.getElementById("quantity").value;
  const date = document.getElementById("date").value;
  const reminder = document.getElementById("reminder").value;

  const response = await fetch("http://127.0.0.1:5000/add_product", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ name, quantity, date, reminder })
  });

  const result = await response.json();
  if (result.message) {
    alert(result.message); // optional: show confirmation
    form.reset();           // clear form
    fetchItems();           // refresh table
  } else {
    alert(result.error || "Something went wrong");
  }
});

// Delete item
async function deleteItem(id) {
  const res = await fetch(`http://127.0.0.1:5000/delete/${id}`, { method: "DELETE" });
  const result = await res.json();
  alert(result.message || result.error);
  fetchItems();
}

// Update item
async function updateItem(id) {
  const name = prompt("Enter new name (leave blank to keep same):");
  const quantity = prompt("Enter new quantity (leave blank to keep same):");
  const date = prompt("Enter new date (YYYY-MM-DD) (leave blank to keep same):");
  const reminder = prompt("Enter new reminder (leave blank to keep same):");

  // If user cancels all
  if (name === null && quantity === null && date === null && reminder === null) {
    return;
  }

  const res = await fetch(`http://127.0.0.1:5000/update/${id}`, {
    method: "PUT",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      name: name || "",
      quantity: quantity || "",
      date: date || "",
      reminder: reminder || ""
    })
  });

  const result = await res.json();
  alert(result.message || result.error);
  fetchItems();
}

