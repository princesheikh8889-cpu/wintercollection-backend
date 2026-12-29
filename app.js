// State
let products = [];
let cart = JSON.parse(localStorage.getItem("ft_cart")) || [];
let wishlist = JSON.parse(localStorage.getItem("ft_wishlist")) || [];
let currentUser = JSON.parse(localStorage.getItem("ft_currentUser")) || null;
let adminPassword = sessionStorage.getItem("ft_adminPw") || "";

let activeCategory = "all";
const selectedSizes = {};

function saveLocal() {
  localStorage.setItem("ft_cart", JSON.stringify(cart));
  localStorage.setItem("ft_wishlist", JSON.stringify(wishlist));
  localStorage.setItem("ft_currentUser", JSON.stringify(currentUser));
}

function formatRs(num) {
  return "Rs. " + Number(num).toLocaleString();
}

function showToast(msg) {
  const t = document.getElementById("toast");
  t.textContent = msg;
  t.classList.add("show");
  setTimeout(() => t.classList.remove("show"), 2600);
}

async function api(url, options = {}) {
  const headers = { "Content-Type": "application/json", ...(options.headers || {}) };
  if (adminPassword) headers["X-Admin-Password"] = adminPassword;
  const res = await fetch(url, { ...options, headers });
  const data = await res.json().catch(() => ({}));
  if (!res.ok) throw new Error(data.error || "Request failed");
  return data;
}

// Load Products from MongoDB
async function loadProducts() {
  try {
    products = await api("/api/products");
    renderProducts();
  } catch (err) {
    showToast("Failed to load products: " + err.message);
  }
}

function filterCategory(cat) {
  activeCategory = cat;
  document.querySelectorAll(".pill").forEach(p => {
    p.classList.toggle("active", p.dataset.cat === cat);
  });
  renderProducts();
}

function selectSize(prodId, size) {
  selectedSizes[prodId] = size;
  renderProducts();
}

function renderProducts() {
  const grid = document.getElementById("productGrid");
  const query = document.getElementById("searchInput").value.toLowerCase().trim();
  const sort = document.getElementById("sortSelect").value;

  let list = products.filter(p => {
    const matchesCat =
      activeCategory === "all" ||
      (activeCategory === "wishlist" ? wishlist.includes(p.id) : p.category === activeCategory);
    const matchesSearch =
      !query || p.name.toLowerCase().includes(query) || p.desc.toLowerCase().includes(query);
    return matchesCat && matchesSearch;
  });

  if (sort === "price-asc") list.sort((a, b) => a.price - b.price);
  if (sort === "price-desc") list.sort((a, b) => b.price - a.price);

  if (!list.length) {
    grid.innerHTML = `<p style="grid-column:1/-1;text-align:center;color:var(--muted);padding:40px;">No products found.</p>`;
    return;
  }

  grid.innerHTML = list.map(p => {
    const isSaved = wishlist.includes(p.id);
    const currentSize = selectedSizes[p.id] || (p.sizes && p.sizes[0]) || "M";
    return `
      <div class="product-card">
        <div class="product-img">
          <span class="cat-badge">${p.category}</span>
          <button class="wishlist-btn" onclick="toggleWishlist(${p.id})" title="Save">${isSaved ? "❤️" : "🤍"}</button>
          <img src="${p.image || ""}" alt="${p.name}" onerror="this.style.display='none'; this.nextElementSibling.style.display='block';" />
          <span class="img-fallback" style="display:none;">${p.icon || "🧥"}</span>
        </div>
        <div class="product-body">
          <h3>${p.name}</h3>
          <p class="product-desc">${p.desc}</p>
          <div class="size-row">
            ${(p.sizes || ["M"]).map(s => `<button class="size-chip ${s === currentSize ? "selected" : ""}" onclick="selectSize(${p.id}, '${s}')">${s}</button>`).join("")}
          </div>
          <div class="product-footer">
            <span class="price">${formatRs(p.price)}</span>
            <button class="btn btn-primary btn-sm" onclick="addToCart(${p.id})">Add to Cart</button>
          </div>
        </div>
      </div>
    `;
  }).join("");
}

function toggleWishlist(id) {
  if (wishlist.includes(id)) {
    wishlist = wishlist.filter(x => x !== id);
    showToast("Removed from Saved");
  } else {
    wishlist.push(id);
    showToast("Saved to Wishlist ❤️");
  }
  saveLocal();
  updateUI();
  renderProducts();
}

// Cart Logic
function addToCart(id) {
  const prod = products.find(p => p.id === id);
  if (!prod) return;
  const size = selectedSizes[id] || (prod.sizes && prod.sizes[0]) || "M";
  const existing = cart.find(c => c.id === id && c.size === size);
  if (existing) {
    existing.qty += 1;
  } else {
    cart.push({ id: prod.id, name: prod.name, price: prod.price, image: prod.image, icon: prod.icon, size, qty: 1 });
  }
  saveLocal();
  updateUI();
  showToast(`${prod.name} (${size}) added to cart!`);
}

function updateCartQty(idx, delta) {
  cart[idx].qty += delta;
  if (cart[idx].qty <= 0) cart.splice(idx, 1);
  saveLocal();
  updateUI();
}

function toggleCart(open) {
  document.getElementById("cartDrawer").classList.toggle("open", open);
  document.getElementById("cartOverlay").classList.toggle("open", open);
}

function getCartTotals() {
  const subtotal = cart.reduce((sum, item) => sum + item.price * item.qty, 0);
  const shipping = subtotal === 0 || subtotal >= 5000 ? 0 : 250;
  return { subtotal, shipping, total: subtotal + shipping };
}

function renderCart() {
  const container = document.getElementById("cartItems");
  if (!cart.length) {
    container.innerHTML = `<p style="text-align:center;color:var(--muted);padding:40px 0;">Your cart is empty.</p>`;
  } else {
    container.innerHTML = cart.map((item, idx) => `
      <div class="cart-item">
        <div class="cart-item-icon">
          ${item.image ? `<img src="${item.image}" alt="${item.name}" />` : (item.icon || "🧥")}
        </div>
        <div class="cart-item-info">
          <h4>${item.name}</h4>
          <span>Size: ${item.size} • ${formatRs(item.price)}</span>
        </div>
        <div class="qty-controls">
          <button onclick="updateCartQty(${idx}, -1)">-</button>
          <span>${item.qty}</span>
          <button onclick="updateCartQty(${idx}, 1)">+</button>
        </div>
      </div>
    `).join("");
  }

  const { subtotal, shipping, total } = getCartTotals();
  document.getElementById("cartSubtotal").textContent = formatRs(subtotal);
  document.getElementById("cartShipping").textContent = shipping === 0 ? "FREE" : formatRs(shipping);
  document.getElementById("cartTotal").textContent = formatRs(total);
}

// Modals
function openModal(id) {
  document.getElementById(id).classList.add("open");
  if (id === "walletModal") renderWallet();
  if (id === "adminModal") renderAdminModal();
}

function closeModal(id) {
  document.getElementById(id).classList.remove("open");
}

// Checkout
function openCheckout() {
  if (!cart.length) {
    showToast("Your cart is empty!");
    return;
  }
  toggleCart(false);
  if (currentUser) {
    document.getElementById("chkName").value = currentUser.name;
    document.getElementById("chkPhone").value = currentUser.phone;
    document.getElementById("chkAddress").value = currentUser.address;
  }
  const { total } = getCartTotals();
  document.getElementById("chkOrderTotal").textContent = formatRs(total);
  document.getElementById("chkWalletBalance").textContent = formatRs(currentUser ? currentUser.walletBalance : 0);
  openModal("checkoutModal");
}

function togglePaymentDetails() {
  const method = document.querySelector('input[name="paymentMethod"]:checked').value;
  document.getElementById("onlinePaymentFields").classList.toggle("hidden", method !== "Online");
}

async function placeOrder(e) {
  e.preventDefault();
  const method = document.querySelector('input[name="paymentMethod"]:checked').value;
  const { total } = getCartTotals();
  const paymentLabel = method === "Online" ? `Online (${document.getElementById("onlineGateway").value})` : method;

  try {
    const order = await api("/api/orders", {
      method: "POST",
      body: JSON.stringify({
        customer: document.getElementById("chkName").value,
        phone: document.getElementById("chkPhone").value,
        city: document.getElementById("chkCity").value,
        address: document.getElementById("chkAddress").value,
        email: currentUser ? currentUser.email : "Guest",
        paymentMethod: paymentLabel,
        items: cart,
        total
      })
    });

    if (method === "Wallet" && currentUser) {
      currentUser.walletBalance -= total;
      currentUser.walletTx.unshift({ title: "Order Payment", amount: total, type: "debit", date: new Date().toISOString().slice(0, 10) });
    }

    cart = [];
    saveLocal();
    updateUI();
    closeModal("checkoutModal");
    showToast(`Order ${order.id} placed via ${order.paymentMethod}!`);
  } catch (err) {
    showToast(err.message);
  }
}

// Account / Auth
function openAccountModal() {
  renderAccountModal();
  openModal("accountModal");
}

function switchAuthTab(tab) {
  document.getElementById("loginForm").classList.toggle("hidden", tab !== "login");
  document.getElementById("registerForm").classList.toggle("hidden", tab !== "register");
  document.querySelectorAll("#authSection .tab-btn").forEach((b, i) => {
    b.classList.toggle("active", (tab === "login" && i === 0) || (tab === "register" && i === 1));
  });
}

async function handleLogin(e) {
  e.preventDefault();
  try {
    const user = await api("/api/auth/login", {
      method: "POST",
      body: JSON.stringify({
        email: document.getElementById("loginEmail").value.trim(),
        password: document.getElementById("loginPassword").value
      })
    });
    currentUser = user;
    saveLocal();
    updateUI();
    renderAccountModal();
    showToast(`Welcome back, ${user.name}!`);
  } catch (err) {
    showToast(err.message);
  }
}

async function handleRegister(e) {
  e.preventDefault();
  try {
    const user = await api("/api/auth/register", {
      method: "POST",
      body: JSON.stringify({
        name: document.getElementById("regName").value.trim(),
        email: document.getElementById("regEmail").value.trim(),
        phone: document.getElementById("regPhone").value.trim(),
        address: document.getElementById("regAddress").value.trim(),
        password: document.getElementById("regPassword").value
      })
    });
    currentUser = user;
    saveLocal();
    updateUI();
    renderAccountModal();
    showToast("Account created with Rs. 5,000 welcome bonus!");
  } catch (err) {
    showToast(err.message);
  }
}

function logoutUser() {
  currentUser = null;
  saveLocal();
  updateUI();
  renderAccountModal();
  showToast("Logged out");
}

async function renderAccountModal() {
  const authSec = document.getElementById("authSection");
  const profSec = document.getElementById("profileSection");
  if (!currentUser) {
    authSec.classList.remove("hidden");
    profSec.classList.add("hidden");
    document.getElementById("accountModalTitle").textContent = "Login / Create Account";
    return;
  }
  authSec.classList.add("hidden");
  profSec.classList.remove("hidden");
  document.getElementById("accountModalTitle").textContent = "My Profile";
  document.getElementById("profileAvatar").textContent = currentUser.name[0].toUpperCase();
  document.getElementById("profileName").textContent = currentUser.name;
  document.getElementById("profileEmail").textContent = currentUser.email;
  document.getElementById("profilePhone").textContent = currentUser.phone;
  document.getElementById("profileAddress").textContent = currentUser.address;

  try {
    const myOrders = await api(`/api/orders/my?email=${encodeURIComponent(currentUser.email)}`);
    document.getElementById("userOrdersList").innerHTML = myOrders.length
      ? myOrders.map(o => `
          <div class="order-card">
            <div class="order-top"><span>${o.id}</span><span class="status-badge">${o.status}</span></div>
            <div>${o.items.length} item(s) • ${formatRs(o.total)} • ${o.paymentMethod}</div>
          </div>
        `).join("")
      : `<p style="color:var(--muted);font-size:0.85rem;">No orders yet.</p>`;
  } catch {
    document.getElementById("userOrdersList").innerHTML = `<p style="color:var(--muted);font-size:0.85rem;">Could not load orders.</p>`;
  }
}

// Wallet
function renderWallet() {
  const bal = currentUser ? currentUser.walletBalance : 0;
  const txs = currentUser ? currentUser.walletTx : [];
  document.getElementById("walletBalanceDisplay").textContent = formatRs(bal);
  document.getElementById("walletHistory").innerHTML = txs.length
    ? txs.map(tx => `
        <div class="tx-item">
          <div class="order-top">
            <span>${tx.title}</span>
            <strong style="color:${tx.type === "credit" ? "var(--success)" : "var(--danger)"}">
              ${tx.type === "credit" ? "+" : "-"}${formatRs(tx.amount)}
            </strong>
          </div>
          <span style="color:var(--muted);font-size:0.75rem;">${tx.date}</span>
        </div>
      `).join("")
    : `<p style="color:var(--muted);font-size:0.85rem;">Login to view &amp; use your Wallet.</p>`;
}

async function addWalletFunds(e) {
  e.preventDefault();
  if (!currentUser) {
    showToast("Please login first to add funds to your Wallet!");
    return;
  }
  const amt = Number(document.getElementById("topupAmount").value);
  try {
    const updatedUser = await api("/api/wallet/topup", {
      method: "POST",
      body: JSON.stringify({ email: currentUser.email, amount: amt })
    });
    currentUser = updatedUser;
    document.getElementById("topupAmount").value = "";
    saveLocal();
    updateUI();
    renderWallet();
    showToast(`${formatRs(amt)} added to your Wallet!`);
  } catch (err) {
    showToast(err.message);
  }
}

// Admin Dashboard (Password Protected)
async function handleAdminLogin(e) {
  e.preventDefault();
  const pw = document.getElementById("adminPasswordInput").value;
  try {
    await api("/api/admin/login", { method: "POST", body: JSON.stringify({ password: pw }) });
    adminPassword = pw;
    sessionStorage.setItem("ft_adminPw", pw);
    document.getElementById("adminPasswordInput").value = "";
    renderAdminModal();
    showToast("Admin panel unlocked!");
  } catch (err) {
    showToast(err.message);
  }
}

function switchAdminTab(tab, btn) {
  document.querySelectorAll("#adminContent .tab-btn").forEach(b => b.classList.remove("active"));
  btn.classList.add("active");
  document.getElementById("adminOrdersTab").classList.toggle("hidden", tab !== "orders");
  document.getElementById("adminAddProductTab").classList.toggle("hidden", tab !== "addProduct");
  document.getElementById("adminUsersTab").classList.toggle("hidden", tab !== "users");
}

async function renderAdminModal() {
  const lock = document.getElementById("adminLockScreen");
  const content = document.getElementById("adminContent");
  if (!adminPassword) {
    lock.classList.remove("hidden");
    content.classList.add("hidden");
    return;
  }
  lock.classList.add("hidden");
  content.classList.remove("hidden");

  try {
    const [allOrders, allUsers] = await Promise.all([
      api("/api/admin/orders"),
      api("/api/admin/users")
    ]);

    document.getElementById("statProducts").textContent = products.length;
    document.getElementById("statOrders").textContent = allOrders.length;
    const rev = allOrders.reduce((s, o) => s + o.total, 0);
    document.getElementById("statRevenue").textContent = formatRs(rev);
    document.getElementById("statUsers").textContent = allUsers.length;

    document.getElementById("adminOrdersList").innerHTML = allOrders.length
      ? allOrders.map(o => `
          <div class="order-card">
            <div class="order-top">
              <span>${o.id} — ${o.customer} (${o.city})</span>
              <select onchange="updateOrderStatus('${o.id}', this.value)" style="padding:2px 6px;border-radius:6px;">
                <option ${o.status === "Pending" ? "selected" : ""}>Pending</option>
                <option ${o.status === "Shipped" ? "selected" : ""}>Shipped</option>
                <option ${o.status === "Delivered" ? "selected" : ""}>Delivered</option>
              </select>
            </div>
            <div>${formatRs(o.total)} • ${o.paymentMethod} • ${o.phone}</div>
            <div style="color:var(--muted);font-size:0.78rem;margin-top:4px;">${o.address} • ${o.date}</div>
          </div>
        `).join("")
      : `<p style="color:var(--muted);">No orders placed yet.</p>`;

    document.getElementById("adminUsersList").innerHTML = allUsers.map(u => `
      <div class="order-card">
        <div class="order-top"><span>${u.name}</span><span>${u.phone}</span></div>
        <div style="color:var(--muted);">${u.email} • ${u.address} • Wallet: ${formatRs(u.walletBalance)}</div>
      </div>
    `).join("");
  } catch (err) {
    adminPassword = "";
    sessionStorage.removeItem("ft_adminPw");
    renderAdminModal();
    showToast("Session expired or invalid password");
  }
}

async function updateOrderStatus(orderId, status) {
  try {
    await api(`/api/admin/orders/${orderId}`, {
      method: "PATCH",
      body: JSON.stringify({ status })
    });
    showToast(`Order ${orderId} marked ${status}`);
  } catch (err) {
    showToast(err.message);
  }
}

async function adminAddProduct(e) {
  e.preventDefault();
  try {
    const newProd = await api("/api/products", {
      method: "POST",
      body: JSON.stringify({
        name: document.getElementById("admProdName").value.trim(),
        category: document.getElementById("admProdCat").value,
        price: Number(document.getElementById("admProdPrice").value),
        icon: document.getElementById("admProdIcon").value || "🧥",
        desc: document.getElementById("admProdDesc").value.trim()
      })
    });
    products.unshift(newProd);
    renderProducts();
    renderAdminModal();
    e.target.reset();
    showToast(`${newProd.name} added to MongoDB!`);
  } catch (err) {
    showToast(err.message);
  }
}

// Global UI Sync
function updateUI() {
  const count = cart.reduce((s, i) => s + i.qty, 0);
  document.getElementById("cartCount").textContent = count;
  document.getElementById("wishlistCount").textContent = wishlist.length;
  document.getElementById("navWalletBalance").textContent = formatRs(currentUser ? currentUser.walletBalance : 0);
  document.getElementById("navUserLabel").textContent = currentUser ? currentUser.name.split(" ")[0] : "Account";
  renderCart();
}

// Init
updateUI();
loadProducts();
