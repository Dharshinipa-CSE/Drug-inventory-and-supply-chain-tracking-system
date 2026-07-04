const API = "/api";

// ---------------- LOGIN / SIGNUP TOGGLE ----------------
function toggleAuth(mode) {
  document.getElementById("login-error").innerText = "";
  document.getElementById("signup-error").innerText = "";
  document.getElementById("signup-success").innerText = "";

  if (mode === "signup") {
    document.getElementById("login-form-box").classList.add("hidden");
    document.getElementById("signup-form-box").classList.remove("hidden");
  } else {
    document.getElementById("signup-form-box").classList.add("hidden");
    document.getElementById("login-form-box").classList.remove("hidden");
  }
}

async function signup() {
  const username = document.getElementById("signup-username").value.trim();
  const password = document.getElementById("signup-password").value;
  const confirm = document.getElementById("signup-confirm").value;

  document.getElementById("signup-error").innerText = "";
  document.getElementById("signup-success").innerText = "";

  if (!username || !password) {
    document.getElementById("signup-error").innerText = "Username and password are required.";
    return;
  }
  if (password !== confirm) {
    document.getElementById("signup-error").innerText = "Passwords do not match.";
    return;
  }

  const res = await fetch(`${API}/signup`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ username, password }),
  });
  const data = await res.json();

  if (res.ok) {
    document.getElementById("signup-success").innerText = data.message;
    document.getElementById("login-username").value = username;
    document.getElementById("login-password").value = "";
    setTimeout(() => toggleAuth("login"), 1200);
  } else {
    document.getElementById("signup-error").innerText = data.error;
  }
}

// ---------------- LOGIN / SESSION ----------------
async function checkSession() {
  const res = await fetch(`${API}/session`);
  const data = await res.json();
  if (data.logged_in) {
    showDashboard(data.username);
  } else {
    document.getElementById("login-screen").classList.remove("hidden");
    document.getElementById("dashboard-screen").classList.add("hidden");
  }
}

async function login() {
  const username = document.getElementById("login-username").value;
  const password = document.getElementById("login-password").value;
  const res = await fetch(`${API}/login`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ username, password }),
  });
  const data = await res.json();
  if (res.ok) {
    showDashboard(data.username);
  } else {
    document.getElementById("login-error").innerText = data.error;
  }
}

async function logout() {
  await fetch(`${API}/logout`, { method: "POST" });
  location.reload();
}

function showDashboard(username) {
  document.getElementById("login-screen").classList.add("hidden");
  document.getElementById("dashboard-screen").classList.remove("hidden");
  document.getElementById("welcome-user").innerText = `Hi, ${username}`;
  loadAll();
}

// ---------------- TABS ----------------
function switchTab(tab) {
  document.querySelectorAll(".tab-content").forEach(el => el.classList.add("hidden"));
  document.querySelectorAll(".tab-btn").forEach(el => el.classList.remove("active"));
  document.getElementById(`tab-${tab}`).classList.remove("hidden");
  event.target.classList.add("active");

  if (tab === "all") loadDrugs();
  if (tab === "low") loadLowStock();
  if (tab === "expiry") loadExpiry();
}

function loadAll() {
  loadSummary();
  loadDrugs();
}

// ---------------- SUMMARY ----------------
async function loadSummary() {
  const res = await fetch(`${API}/drugs/summary`);
  const data = await res.json();
  document.getElementById("total-drugs").innerText = data.total_drugs;
  document.getElementById("total-units").innerText = data.total_units;
  document.getElementById("total-value").innerText = `$${data.total_value}`;
  document.getElementById("low-stock-count").innerText = data.low_stock_count;
}

// ---------------- ALL DRUGS TABLE ----------------
async function loadDrugs() {
  const res = await fetch(`${API}/drugs`);
  const drugs = await res.json();
  const body = document.getElementById("drugs-table-body");
  body.innerHTML = "";

  drugs.forEach(d => {
    const lowClass = d.quantity <= 10 ? "low-stock-badge" : "";
    body.innerHTML += `
      <tr>
        <td>${d.name}</td>
        <td>${d.category || "-"}</td>
        <td class="${lowClass}">${d.quantity}</td>
        <td>$${d.price.toFixed(2)}</td>
        <td>${d.expiry_date}</td>
        <td>${d.supplier || "-"}</td>
        <td>
          <button class="action-btn edit-btn" onclick='openEditForm(${JSON.stringify(d)})'>Edit</button>
          <button class="action-btn delete-btn" onclick="deleteDrug(${d.id})">Delete</button>
          <button class="action-btn order-btn" onclick="openOrderModal(${d.id}, '${d.name.replace(/'/g, "")}')">Order</button>
        </td>
      </tr>`;
  });
}

// ---------------- LOW STOCK TABLE ----------------
async function loadLowStock() {
  const res = await fetch(`${API}/drugs/low-stock`);
  const drugs = await res.json();
  const body = document.getElementById("low-stock-body");
  body.innerHTML = "";
  drugs.forEach(d => {
    body.innerHTML += `
      <tr>
        <td>${d.name}</td>
        <td>${d.category || "-"}</td>
        <td class="low-stock-badge">${d.quantity}</td>
        <td>${d.supplier || "-"}</td>
      </tr>`;
  });
}

// ---------------- EXPIRY TABLE ----------------
async function loadExpiry() {
  const res = await fetch(`${API}/drugs/expiring`);
  const drugs = await res.json();
  const body = document.getElementById("expiry-body");
  body.innerHTML = "";
  drugs.forEach(d => {
    let badge = `<span class="ok-badge">OK</span>`;
    if (d.is_expired) badge = `<span class="expired-badge">Expired</span>`;
    else if (d.days_left !== null && d.days_left <= 30) badge = `<span class="soon-badge">Expiring Soon</span>`;

    body.innerHTML += `
      <tr>
        <td>${d.name}</td>
        <td>${d.expiry_date}</td>
        <td>${d.days_left !== null ? d.days_left : "-"}</td>
        <td>${badge}</td>
      </tr>`;
  });
}

// ---------------- ADD / EDIT FORM ----------------
function openAddForm() {
  document.getElementById("form-title").innerText = "Add New Drug";
  document.getElementById("drug-id").value = "";
  document.getElementById("f-name").value = "";
  document.getElementById("f-category").value = "";
  document.getElementById("f-quantity").value = "";
  document.getElementById("f-price").value = "";
  document.getElementById("f-expiry").value = "";
  document.getElementById("f-supplier").value = "";
  document.getElementById("drug-form").classList.remove("hidden");
}

function openEditForm(drug) {
  document.getElementById("form-title").innerText = "Edit Drug";
  document.getElementById("drug-id").value = drug.id;
  document.getElementById("f-name").value = drug.name;
  document.getElementById("f-category").value = drug.category || "";
  document.getElementById("f-quantity").value = drug.quantity;
  document.getElementById("f-price").value = drug.price;
  document.getElementById("f-expiry").value = drug.expiry_date;
  document.getElementById("f-supplier").value = drug.supplier || "";
  document.getElementById("drug-form").classList.remove("hidden");
  window.scrollTo(0, 0);
}

function closeForm() {
  document.getElementById("drug-form").classList.add("hidden");
}

async function saveDrug() {
  const id = document.getElementById("drug-id").value;
  const payload = {
    name: document.getElementById("f-name").value,
    category: document.getElementById("f-category").value,
    quantity: document.getElementById("f-quantity").value,
    price: document.getElementById("f-price").value,
    expiry_date: document.getElementById("f-expiry").value,
    supplier: document.getElementById("f-supplier").value,
  };

  if (!payload.name || !payload.expiry_date) {
    alert("Drug name and expiry date are required.");
    return;
  }

  const url = id ? `${API}/drugs/${id}` : `${API}/drugs`;
  const method = id ? "PUT" : "POST";

  await fetch(url, {
    method,
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });

  closeForm();
  loadAll();
}

async function deleteDrug(id) {
  if (!confirm("Are you sure you want to delete this drug?")) return;
  await fetch(`${API}/drugs/${id}`, { method: "DELETE" });
  loadAll();
}

// ---------------- ORDER DRUG ----------------
function openOrderModal(id, name) {
  document.getElementById("order-drug-id").value = id;
  document.getElementById("order-drug-name").innerText = `Order: ${name}`;
  document.getElementById("order-qty").value = "";
  document.getElementById("order-error").innerText = "";
  document.getElementById("order-modal").classList.remove("hidden");
}

function closeOrderModal() {
  document.getElementById("order-modal").classList.add("hidden");
}

async function placeOrder() {
  const id = document.getElementById("order-drug-id").value;
  const qty = document.getElementById("order-qty").value;

  const res = await fetch(`${API}/drugs/${id}/order`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ order_quantity: qty }),
  });
  const data = await res.json();

  if (res.ok) {
    closeOrderModal();
    loadAll();
    alert(data.message);
  } else {
    document.getElementById("order-error").innerText = data.error;
  }
}

// ---------------- INIT ----------------
checkSession();
