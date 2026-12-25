
const modal = document.getElementById('authModal');
const form = document.getElementById('authForm');
let mode = 'register';

const $ = id => document.getElementById(id);
const token = () => localStorage.getItem('cafeos_token');

function toast(msg) {
    $('toast').textContent = msg;
    $('toast').classList.add('show');
    setTimeout(() => $('toast').classList.remove('show'), 2600);
}

async function api(path, opts = {}) {
    const res = await fetch(path, {
        ...opts,
        headers: {
            'Content-Type': 'application/json',
            ...(token() ? { Authorization: 'Bearer ' + token() } : {}),
            ...(opts.headers || {})
        }
    });

    let out = {};
    try { out = await res.json(); } catch {}

    if (res.status === 401) {
        localStorage.removeItem('cafeos_token');
        localStorage.removeItem('cafeos_cafe');
        throw new Error(out.detail || 'Session expired. Please sign in again.');
    }

    if (!res.ok) throw new Error(out.detail || 'Request failed');
    return out;
}

function escapeHtml(s) {
    return String(s ?? '').replace(/[&<>"']/g, c => ({
        '&': '&amp;',
        '<': '&lt;',
        '>': '&gt;',
        '"': '&quot;',
        "'": '&#39;'
    }[c]));
}

// AUTHENTICATION

function openAuth(next) {
    mode = next;
    modal.classList.remove('hidden');

    $('registerFields').style.display =
        mode === 'register' ? 'block' : 'none';

    $('modalKicker').textContent =
        mode === 'register' ? 'GET STARTED' : 'WELCOME BACK';

    $('modalTitle').textContent =
        mode === 'register' ? 'Create your café' : 'Sign in to CafeOS';

    $('modalSub').textContent =
        mode === 'register'
            ? 'Set up your private workspace in a few steps.'
            : 'Pick up where you left off.';

    $('submitBtn').innerHTML =
        mode === 'register'
            ? 'Create workspace <span>→</span>'
            : 'Sign in <span>→</span>';

    $('switchMode').innerHTML =
        mode === 'register'
            ? 'Already have an account? <button type="button" id="switchBtn">Sign in</button>'
            : 'New to CafeOS? <button type="button" id="switchBtn">Create an account</button>';

    $('switchBtn').onclick = () =>
        openAuth(mode === 'register' ? 'login' : 'register');

    $('formError').textContent = '';
}

$('getStarted').onclick = () => openAuth('register');
$('navLogin').onclick = () => openAuth('login');
$('heroLogin').onclick = () => openAuth('login');

$('closeModal').onclick = () => modal.classList.add('hidden');
$('closeBackdrop').onclick = () => modal.classList.add('hidden');

form.onsubmit = async e => {
    e.preventDefault();

    const data = Object.fromEntries(new FormData(form));
    const endpoint = mode === 'register'
        ? '/api/auth/register'
        : '/api/auth/login';

    $('submitBtn').disabled = true;
    $('submitBtn').textContent = 'Please wait…';
    $('formError').textContent = '';

    try {
        const out = await api(endpoint, {
            method: 'POST',
            body: JSON.stringify(data)
        });

        localStorage.setItem('cafeos_token', out.access_token);
        localStorage.setItem('cafeos_cafe', JSON.stringify(out.cafe));

        modal.classList.add('hidden');
        await showDashboard(out.cafe);
        toast('CafeOS workspace is ready.');

    } catch (err) {
        $('formError').textContent = err.message;
    } finally {
        $('submitBtn').disabled = false;
        $('submitBtn').innerHTML =
            mode === 'register'
                ? 'Create workspace <span>→</span>'
                : 'Sign in <span>→</span>';
    }
};

async function signOut() {
    try {
        await api('/api/auth/logout', { method: 'POST' });
    } catch {}

    localStorage.removeItem('cafeos_token');
    localStorage.removeItem('cafeos_cafe');
    location.reload();
}

// DASHBOARD

async function showDashboard(cafe) {
    document.querySelector('.hero-copy h1').innerHTML =
        'Welcome to<br><em>' + escapeHtml(cafe.name) + '</em>.';

    document.querySelector('.lead').textContent =
        'Manage your menu, tables, customer orders and kitchen from one workspace.';

    document.querySelector('.trust').innerHTML =
        '<span>CAFEOS WORKSPACE<br><strong>One café. One workspace.</strong></span>';

    document.querySelector('.actions').innerHTML = `
        <button class="primary" id="openWorkspace">
            Open workspace <span>→</span>
        </button>
        <button class="text-btn" id="signOut">Sign out</button>
    `;

    $('openWorkspace').onclick = renderWorkspace;
    $('signOut').onclick = signOut;

    await renderWorkspace();
}

async function renderWorkspace() {
    document.querySelector('.preview-wrap').innerHTML = '';

    const strip = document.querySelector('.bottom-strip');
    strip.className = 'workspace';

    strip.innerHTML = `
        <div class="workspace-head">
            <div>
                <div class="eyebrow"><i></i> CAFEOS WORKSPACE</div>
                <h2>Operations overview</h2>
                <p>Everything your team needs for service.</p>
            </div>
            <button class="text-btn" id="refreshBtn">↻ Refresh</button>
        </div>

        <div class="workspace-tabs">
            <button class="tab active" data-tab="menu">Menu</button>
            <button class="tab" data-tab="tables">Tables & QR</button>
            <button class="tab" data-tab="orders">Orders</button>
            <button class="tab" data-tab="kitchen">Kitchen display</button>
            <button class="tab" data-tab="inventory">Inventory</button>
            <button class="tab" data-tab="staff">Staff</button>
            <button class="tab" data-tab="expenses">Expenses</button>
            <button class="tab" data-tab="pos">POS Billing</button>
            <button class="tab" data-tab="analytics">Analytics</button>
        </div>

        <div id="workspaceContent" class="workspace-content">
            <div class="loading">Loading your workspace…</div>
        </div>
    `;

    $('refreshBtn').onclick = renderWorkspace;

    document.querySelectorAll('.tab').forEach(b => {
        b.onclick = () => {
            document.querySelectorAll('.tab').forEach(x =>
                x.classList.remove('active')
            );
            b.classList.add('active');
            loadTab(b.dataset.tab);
        };
    });

    await loadTab('menu');
}

async function loadTab(tab) {
    const root = $('workspaceContent');
    root.innerHTML = '<div class="loading">Loading…</div>';

    try {
        if (tab === 'menu') await menuTab(root);
        if (tab === 'tables') await tablesTab(root);
        if (tab === 'orders') await ordersTab(root, false);
        if (tab === 'kitchen') await ordersTab(root, true);
        if (tab === 'inventory') await inventoryTab(root);
        if (tab === 'staff') await staffTab(root);
        if (tab === 'expenses') await expensesTab(root);
        if (tab === 'analytics') await analyticsTab(root);
        if (tab === 'pos') await posTab(root);
    } catch (e) {
        root.innerHTML =
            '<p class="error">' + escapeHtml(e.message) + '</p>';
    }
}

// PHASE 2: MENU

async function menuTab(root) {
    const items = await api('/api/menu');

    root.innerHTML = `
        <div class="section-head">
            <div>
                <h3>Menu management</h3>
                <p>Add items and control what customers can order.</p>
            </div>
            <button class="primary" id="addItem">+ Add item</button>
        </div>

        <div class="item-grid">
            ${items.map(x => `
                <article class="data-card">
                    <div class="card-top">
                        <span class="category">${escapeHtml(x.category)}</span>
                        <span class="price">₹${Number(x.price).toFixed(2)}</span>
                    </div>
                    <h4>${escapeHtml(x.name)}</h4>
                    <p>${escapeHtml(x.description || 'No description')}</p>
                    <div class="card-actions">
                        <label class="availability">
                            <input type="checkbox" data-toggle="${x.id}" ${x.available ? 'checked' : ''}>
                            Available
                        </label>
                        <button class="small-btn" data-edit="${x.id}">Edit</button>
                        <button class="small-btn danger" data-delete="${x.id}">Delete</button>
                    </div>
                </article>
            `).join('') || '<div class="empty">Your menu is empty. Add your first item.</div>'}
        </div>
    `;

    $('addItem').onclick = () => itemDialog();

    root.querySelectorAll('[data-edit]').forEach(b =>
        b.onclick = () => itemDialog(items.find(x => x.id == b.dataset.edit))
    );

    root.querySelectorAll('[data-delete]').forEach(b =>
        b.onclick = async () => {
            if (confirm('Delete this menu item?')) {
                await api('/api/menu/' + b.dataset.delete, { method: 'DELETE' });
                loadTab('menu');
            }
        }
    );

    root.querySelectorAll('[data-toggle]').forEach(c =>
        c.onchange = async () => {
            const x = items.find(i => i.id == c.dataset.toggle);
            await api('/api/menu/' + x.id, {
                method: 'PUT',
                body: JSON.stringify({ ...x, available: c.checked })
            });
        }
    );
}

function itemDialog(item) {
    const name = prompt('Item name', item?.name || '');
    if (name === null) return;

    const price = prompt('Price in INR', item?.price || '');
    if (price === null) return;

    const category = prompt('Category', item?.category || 'Coffee');
    if (category === null) return;

    const description = prompt('Short description', item?.description || '');
    if (description === null) return;

    const payload = {
        name,
        price: Number(price),
        category,
        description,
        available: item?.available ?? true
    };

    if (!name.trim() || !Number.isFinite(payload.price) || payload.price <= 0) {
        alert('Enter a valid name and price.');
        return;
    }

    api(item ? '/api/menu/' + item.id : '/api/menu', {
        method: item ? 'PUT' : 'POST',
        body: JSON.stringify(payload)
    }).then(() => loadTab('menu')).catch(e => alert(e.message));
}

// TABLES AND QR

async function tablesTab(root) {
    const tables = await api('/api/tables');

    root.innerHTML = `
        <div class="section-head">
            <div>
                <h3>Tables & QR menu links</h3>
                <p>Create a table and share its unique menu link.</p>
            </div>
            <button class="primary" id="addTable">+ Add table</button>
        </div>

        <div class="table-list">
            ${tables.map(t => `
                <article class="data-card table-card">
                    <div>
                        <span class="category">TABLE</span>
                        <h4>${escapeHtml(t.label)}</h4>
                        <a target="_blank" rel="noopener" href="${escapeHtml(t.menu_url)}">
                            ${escapeHtml(location.origin + t.menu_url)}
                        </a>
                    </div>
                    <button class="small-btn" data-copy="${escapeHtml(t.menu_url)}">Copy link</button>
                </article>
            `).join('') || '<div class="empty">No tables yet.</div>'}
        </div>
    `;

    $('addTable').onclick = async () => {
        const label = prompt('Table name or number (e.g. Table 1)');
        if (label?.trim()) {
            try {
                await api('/api/tables', {
                    method: 'POST',
                    body: JSON.stringify({ label })
                });
                tablesTab(root);
            } catch (e) {
                alert(e.message);
            }
        }
    };

    root.querySelectorAll('[data-copy]').forEach(b =>
        b.onclick = async () => {
            await navigator.clipboard.writeText(location.origin + b.dataset.copy);
            toast('Menu link copied');
        }
    );
}

// ORDERS AND KITCHEN

async function ordersTab(root, kitchen) {
    const orders = await api(
        kitchen ? '/api/kitchen/summary' : '/api/orders'
    );

    root.innerHTML = `
        <div class="section-head">
            <div>
                <h3>${kitchen ? 'Kitchen display' : 'Customer orders'}</h3>
                <p>${kitchen
                    ? 'Live service queue. Update each order.'
                    : 'Orders placed through your café QR menu.'}
                </p>
            </div>
            <button class="small-btn" id="ordersRefresh">↻ Refresh</button>
        </div>

        <div class="order-list">
            ${orders.map(o => `
                <article class="data-card order-card">
                    <div class="order-head">
                        <div>
                            <span class="category">${escapeHtml(o.order_number)}</span>
                            <h4>${escapeHtml(o.customer_name)} · ${o.table ? 'Table ' + o.table : 'Takeaway'}</h4>
                        </div>
                        <span class="status status-${escapeHtml(o.status.toLowerCase())}">
                            ${escapeHtml(o.status)}
                        </span>
                    </div>

                    <div class="order-lines">
                        ${o.items.map(i => `
                            <div>
                                <span>${i.quantity} × ${escapeHtml(i.name)}</span>
                                <b>₹${(i.quantity * i.unit_price).toFixed(2)}</b>
                            </div>
                        `).join('')}
                    </div>

                    <div class="order-foot">
                        <b>Total ₹${Number(o.total).toFixed(2)}</b>
                        <select data-status="${o.id}">
                            ${['New', 'Preparing', 'Ready', 'Served', 'Cancelled'].map(s =>
                                `<option ${o.status === s ? 'selected' : ''}>${s}</option>`
                            ).join('')}
                        </select>
                    </div>
                </article>
            `).join('') || '<div class="empty">No orders yet.</div>'}
        </div>
    `;

    $('ordersRefresh').onclick = () =>
        loadTab(kitchen ? 'kitchen' : 'orders');

    root.querySelectorAll('[data-status]').forEach(s =>
        s.onchange = async () => {
            try {
                await api('/api/orders/' + s.dataset.status + '/status', {
                    method: 'PATCH',
                    body: JSON.stringify({ status: s.value })
                });
                toast('Order status updated');
                loadTab(kitchen ? 'kitchen' : 'orders');
            } catch (e) {
                alert(e.message);
            }
        }
    );
}

// PHASE 3: INVENTORY

async function inventoryTab(root) {
    const a = await api('/api/inventory');

    root.innerHTML = `
        <div class="section-head">
            <div>
                <h3>Inventory</h3>
                <p>Track ingredients and receive low-stock warnings.</p>
            </div>
            <button class="primary" id="addInv">+ Add stock item</button>
        </div>

        <div class="item-grid">
            ${a.map(x => `
                <article class="data-card">
                    <span class="category">${x.low_stock ? 'LOW STOCK' : 'IN STOCK'}</span>
                    <h4>${escapeHtml(x.name)}</h4>
                    <p>${x.quantity} ${escapeHtml(x.unit)} available · Alert at ${x.low_stock_at}</p>
                    <b>₹${Number(x.unit_cost).toFixed(2)} / unit</b>
                    <div class="card-actions">
                        <button class="small-btn" data-inv-edit="${x.id}">Update</button>
                        <button class="small-btn danger" data-inv-del="${x.id}">Delete</button>
                    </div>
                </article>
            `).join('') || '<div class="empty">No stock items added yet.</div>'}
        </div>
    `;

    $('addInv').onclick = () => {
        const name = prompt('Ingredient / stock name');
        if (!name) return;

        const unit = prompt('Unit (kg, litre, pcs)', 'pcs') || 'pcs';
        const quantity = Number(prompt('Current quantity', '0'));
        const low_stock_at = Number(prompt('Low-stock alert level', '5'));
        const unit_cost = Number(prompt('Cost per unit in INR', '0'));

        api('/api/inventory', {
            method: 'POST',
            body: JSON.stringify({ name, unit, quantity, low_stock_at, unit_cost })
        }).then(() => loadTab('inventory')).catch(e => alert(e.message));
    };

    root.querySelectorAll('[data-inv-edit]').forEach(b =>
        b.onclick = () => {
            const x = a.find(i => i.id == b.dataset.invEdit);
            const quantity = Number(prompt('Update quantity', x.quantity));

            if (!Number.isFinite(quantity) || quantity < 0) return;

            api('/api/inventory/' + x.id, {
                method: 'PUT',
                body: JSON.stringify({ ...x, quantity })
            }).then(() => loadTab('inventory')).catch(e => alert(e.message));
        }
    );

    root.querySelectorAll('[data-inv-del]').forEach(b =>
        b.onclick = () => {
            if (confirm('Delete stock item?')) {
                api('/api/inventory/' + b.dataset.invDel, {
                    method: 'DELETE'
                }).then(() => loadTab('inventory')).catch(e => alert(e.message));
            }
        }
    );
}

// STAFF MANAGEMENT

async function staffTab(root) {
    const a = await api('/api/staff');

    root.innerHTML = `
        <div class="section-head">
            <div>
                <h3>Staff management</h3>
                <p>Keep your team details and monthly salary records.</p>
            </div>
            <button class="primary" id="addStaff">+ Add staff</button>
        </div>

        <div class="item-grid">
            ${a.map(x => `
                <article class="data-card">
                    <span class="category">${escapeHtml(x.role)}</span>
                    <h4>${escapeHtml(x.name)}</h4>
                    <p>${escapeHtml(x.phone || 'No phone added')}</p>
                    <b>₹${Number(x.salary).toFixed(2)} / month</b>
                    <div class="card-actions">
                        <button class="small-btn danger" data-staff-del="${x.id}">Remove</button>
                    </div>
                </article>
            `).join('') || '<div class="empty">No staff members added.</div>'}
        </div>
    `;

    $('addStaff').onclick = () => {
        const name = prompt('Employee name');
        if (!name) return;

        const role = prompt('Role', 'Staff') || 'Staff';
        const phone = prompt('Phone (optional)', '') || '';
        const salary = Number(prompt('Monthly salary in INR', '0'));

        api('/api/staff', {
            method: 'POST',
            body: JSON.stringify({ name, role, phone, salary })
        }).then(() => loadTab('staff')).catch(e => alert(e.message));
    };

    root.querySelectorAll('[data-staff-del]').forEach(b =>
        b.onclick = () => {
            if (confirm('Remove staff member?')) {
                api('/api/staff/' + b.dataset.staffDel, {
                    method: 'DELETE'
                }).then(() => loadTab('staff')).catch(e => alert(e.message));
            }
        }
    );
}

// EXPENSE TRACKING

async function expensesTab(root) {
    const a = await api('/api/expenses');

    root.innerHTML = `
        <div class="section-head">
            <div>
                <h3>Expense tracking</h3>
                <p>Record rent, supplies, utilities and other costs.</p>
            </div>
            <button class="primary" id="addExpense">+ Record expense</button>
        </div>

        <div class="order-list">
            ${a.map(x => `
                <article class="data-card">
                    <span class="category">${escapeHtml(x.category)}</span>
                    <h4>${escapeHtml(x.title)}</h4>
                    <b>₹${Number(x.amount).toFixed(2)}</b>
                    <p>${new Date(x.created_at).toLocaleString()}</p>
                    <button class="small-btn danger" data-exp-del="${x.id}">Delete</button>
                </article>
            `).join('') || '<div class="empty">No expenses recorded.</div>'}
        </div>
    `;

    $('addExpense').onclick = () => {
        const title = prompt('Expense title');
        if (!title) return;

        const category = prompt('Category (Rent, Supplies, Utilities...)', 'Other') || 'Other';
        const amount = Number(prompt('Amount in INR', '0'));

        api('/api/expenses', {
            method: 'POST',
            body: JSON.stringify({ title, category, amount })
        }).then(() => loadTab('expenses')).catch(e => alert(e.message));
    };

    root.querySelectorAll('[data-exp-del]').forEach(b =>
        b.onclick = () => {
            if (confirm('Delete expense?')) {
                api('/api/expenses/' + b.dataset.expDel, {
                    method: 'DELETE'
                }).then(() => loadTab('expenses')).catch(e => alert(e.message));
            }
        }
    );
}

// ANALYTICS

async function analyticsTab(root) {
    const x = await api('/api/analytics');

    const money = n =>
        '₹' + Number(n).toLocaleString('en-IN', {
            maximumFractionDigits: 2
        });

    root.innerHTML = `
        <div class="section-head">
            <div>
                <h3>Business analytics</h3>
                <p>Sales less recorded expenses. Profit is an estimate, not an accounting statement.</p>
            </div>
            <button class="small-btn" id="analyticsRefresh">↻ Refresh</button>
        </div>

        <h4>Today</h4>
        <div class="item-grid">
            <article class="data-card">
                <span class="category">SALES</span>
                <h4>${money(x.today_sales)}</h4>
            </article>
            <article class="data-card">
                <span class="category">EXPENSES</span>
                <h4>${money(x.today_expenses)}</h4>
            </article>
            <article class="data-card">
                <span class="category">EST. PROFIT</span>
                <h4>${money(x.today_estimated_profit)}</h4>
            </article>
        </div>

        <h4 style="margin-top:28px">This month</h4>
        <div class="item-grid">
            <article class="data-card">
                <span class="category">SALES</span>
                <h4>${money(x.month_sales)}</h4>
                <p>${x.month_orders} orders</p>
            </article>
            <article class="data-card">
                <span class="category">EXPENSES</span>
                <h4>${money(x.month_expenses)}</h4>
            </article>
            <article class="data-card">
                <span class="category">EST. PROFIT</span>
                <h4>${money(x.month_estimated_profit)}</h4>
            </article>
        </div>
    `;

    $('analyticsRefresh').onclick = () => loadTab('analytics');
}

// PHASE 4: POS BILLING

async function posTab(root) {
    const items = (await api('/api/menu')).filter(x => x.available);

    let cart = [];
    let category = 'All';
    let discount = 0;

    const money = n =>
        '₹' + Number(n).toLocaleString('en-IN', {
            minimumFractionDigits: 2,
            maximumFractionDigits: 2
        });

    const categories = [
        'All',
        ...new Set(items.map(x => x.category || 'General'))
    ];

    const safe = s => escapeHtml(String(s ?? ''));

    function totals() {
        const subtotal = cart.reduce(
            (s, x) => s + x.price * x.quantity, 0
        );

        const discountAmount = Math.min(
            subtotal,
            Math.max(0, discount)
        );

        const taxable = subtotal - discountAmount;
        const tax = taxable * 0.05;

        return {
            subtotal,
            discountAmount,
            tax,
            total: taxable + tax
        };
    }

    function render() {
        const visible = items.filter(x =>
            category === 'All' ||
            (x.category || 'General') === category
        );

        const t = totals();

        root.innerHTML = `
            <div class="section-head">
                <div>
                    <h3>POS Billing</h3>
                    <p>Counter billing · Menu items from your café workspace.</p>
                </div>
                <span class="category">PHASE 4</span>
            </div>

            <div class="pos-layout"
                style="display:grid;grid-template-columns:minmax(0,1.5fr) minmax(280px,1fr);gap:22px;align-items:start">

                <section>
                    <input id="posSearch"
                        placeholder="Search products…"
                        style="width:100%;padding:13px;border:1px solid #ddd;border-radius:10px;margin-bottom:12px">

                    <div class="pos-categories"
                        style="display:flex;gap:8px;flex-wrap:wrap;margin-bottom:16px">

                        ${categories.map(c => `
                            <button class="small-btn"
                                data-cat="${safe(c)}"
                                aria-pressed="${category === c}">
                                ${safe(c)}
                            </button>
                        `).join('')}
                    </div>

                    <div class="item-grid" id="posProducts">
                        ${visible.map(x => `
                            <article class="data-card"
                                data-product="${x.id}"
                                data-name="${safe(x.name.toLowerCase())}">

                                <span class="category">${safe(x.category)}</span>
                                <h4>${safe(x.name)}</h4>
                                <p>${safe(x.description || '')}</p>
                                <b>${money(x.price)}</b>

                                <div class="card-actions">
                                    <button class="small-btn" data-add="${x.id}">
                                        + Add
                                    </button>
                                </div>
                            </article>
                        `).join('') ||
                        '<div class="empty">No available menu items. Add items in Menu management first.</div>'}
                    </div>
                </section>

                <aside class="data-card" style="position:sticky;top:16px">
                    <h3>Current bill</h3>

                    <div id="posCart">
                        ${cart.map(x => `
                            <div style="display:flex;justify-content:space-between;gap:10px;padding:10px 0;border-bottom:1px solid #eee">
                                <div>
                                    <b>${safe(x.name)}</b>
                                    <div>${money(x.price)} each</div>
                                    <button class="small-btn" data-minus="${x.id}">−</button>
                                    <b>${x.quantity}</b>
                                    <button class="small-btn" data-plus="${x.id}">+</button>
                                </div>
                                <b>${money(x.price * x.quantity)}</b>
                            </div>
                        `).join('') ||
                        '<p class="empty">Your cart is empty.</p>'}
                    </div>

                    <label style="display:block;margin:14px 0 6px">
                        Discount amount (₹)
                        <input id="posDiscount"
                            type="number"
                            min="0"
                            step="0.01"
                            value="${discount}"
                            style="width:100%;padding:10px;margin-top:5px">
                    </label>

                    <div style="display:grid;gap:7px;margin:14px 0">
                        <div style="display:flex;justify-content:space-between">
                            <span>Subtotal</span>
                            <b>${money(t.subtotal)}</b>
                        </div>

                        <div style="display:flex;justify-content:space-between">
                            <span>Discount</span>
                            <b>−${money(t.discountAmount)}</b>
                        </div>

                        <div style="display:flex;justify-content:space-between">
                            <span>Tax preview (5%)</span>
                            <b>${money(t.tax)}</b>
                        </div>

                        <div style="display:flex;justify-content:space-between;font-size:1.15em">
                            <b>Total</b>
                            <b>${money(t.total)}</b>
                        </div>
                    </div>

                    <label style="display:block;margin-bottom:12px">
                        Payment method
                        <select id="posPayment" style="width:100%;padding:11px;margin-top:5px">
                            <option>Cash</option>
                            <option>UPI</option>
                        </select>
                    </label>

                    <p class="empty">
                        Checkout is not enabled yet. This version supports bill preview only.
                        No payment is processed and no POS order is saved.
                    </p>

                    <button class="primary" id="posPrint" ${cart.length ? '' : 'disabled'}>
                        Print bill preview
                    </button>

                    <button class="small-btn" id="posClear"
                        style="margin-left:8px" ${cart.length ? '' : 'disabled'}>
                        Clear cart
                    </button>
                </aside>
            </div>
        `;

        root.querySelectorAll('[data-add]').forEach(b =>
            b.onclick = () => {
                const p = items.find(x => x.id == b.dataset.add);
                if (!p) return;

                const found = cart.find(x => x.id === p.id);

                if (found) found.quantity++;
                else cart.push({ ...p, quantity: 1 });

                render();
            }
        );

        root.querySelectorAll('[data-plus]').forEach(b =>
            b.onclick = () => {
                const x = cart.find(i => i.id == b.dataset.plus);
                if (x) x.quantity++;
                render();
            }
        );

        root.querySelectorAll('[data-minus]').forEach(b =>
            b.onclick = () => {
                const x = cart.find(i => i.id == b.dataset.minus);
                if (!x) return;

                x.quantity--;

                if (x.quantity < 1) {
                    cart = cart.filter(i => i.id !== x.id);
                }

                render();
            }
        );

        root.querySelectorAll('[data-cat]').forEach(b =>
            b.onclick = () => {
                category = b.dataset.cat;
                render();
            }
        );

        $('posSearch').oninput = e => {
            const q = e.target.value.toLowerCase();

            root.querySelectorAll('[data-product]').forEach(el => {
                el.style.display =
                    el.dataset.name.includes(q) ? '' : 'none';
            });
        };

        $('posDiscount').onchange = e => {
            discount = Math.max(0, Number(e.target.value) || 0);
            render();
        };

        $('posClear').onclick = () => {
            cart = [];
            discount = 0;
            render();
        };

        $('posPrint').onclick = () => {
            const payment = $('posPayment').value;
            const z = totals();

            const w = window.open(
                '',
                '_blank',
                'width=420,height=650'
            );

            if (!w) {
                alert('Allow pop-ups to print the bill preview.');
                return;
            }

            w.document.write(`
                <html>
                <head>
                    <title>CafeOS Bill Preview</title>
                    <style>
                        body { font:14px Arial; padding:24px }
                        h2 { text-align:center }
                        hr { border:0; border-top:1px dashed #888 }
                        table { width:100%; border-collapse:collapse }
                        td { padding:7px 0 }
                    </style>
                </head>
                <body>
                    <h2>CafeOS</h2>
                    <p>Bill preview · ${new Date().toLocaleString()}</p>
                    <hr>

                    <table>
                        ${cart.map(x => `
                            <tr>
                                <td>${safe(x.name)} × ${x.quantity}</td>
                                <td style="text-align:right">
                                    ${money(x.price * x.quantity)}
                                </td>
                            </tr>
                        `).join('')}
                    </table>

                    <hr>
                    <p>Subtotal: ${money(z.subtotal)}</p>
                    <p>Discount: ${money(z.discountAmount)}</p>
                    <p>Tax preview (5%): ${money(z.tax)}</p>
                    <h3>Total: ${money(z.total)}</h3>
                    <p>Selected method: ${safe(payment)}</p>

                    <small>
                        Preview only — no payment has been processed
                        and no order has been saved.
                    </small>

                    <script>
                        window.onload = () => window.print();
                    <\/script>
                </body>
                </html>
            `);

            w.document.close();
        };
    }

    render();
}

// RESTORE SESSION

const saved = localStorage.getItem('cafeos_cafe');

if (saved && token()) {
    try {
        showDashboard(JSON.parse(saved)).catch(e => {
            console.error('Dashboard loading failed:', e);
        });
    } catch {
        localStorage.removeItem('cafeos_cafe');
    }
}
