/* CafeOS Phase 4.1 POS UI starter. Uses existing global api(), escapeHtml(), and $(). */
async function posTab(root) {
  const items = (await api('/api/menu')).filter(x => x.available);
  let cart = [];
  let category = 'All';
  let discount = 0;
  const money = n => '₹' + Number(n).toLocaleString('en-IN', {minimumFractionDigits:2, maximumFractionDigits:2});
  const categories = ['All', ...new Set(items.map(x => x.category || 'General'))];
  const safe = s => escapeHtml(String(s ?? ''));

  function totals() {
    const subtotal = cart.reduce((s, x) => s + x.price * x.quantity, 0);
    const discountAmount = Math.min(subtotal, Math.max(0, discount));
    const taxable = subtotal - discountAmount;
    const tax = taxable * 0.05;
    return {subtotal, discountAmount, tax, total: taxable + tax};
  }
  function render() {
    const visible = items.filter(x => (category === 'All' || (x.category || 'General') === category));
    const t = totals();
    root.innerHTML = `
      <div class="section-head"><div><h3>POS Billing</h3><p>Counter billing · menu items are loaded from your café workspace.</p></div><span class="category">PHASE 4.1</span></div>
      <div class="pos-layout" style="display:grid;grid-template-columns:minmax(0,1.5fr) minmax(280px,1fr);gap:22px;align-items:start">
        <section><input id="posSearch" placeholder="Search products…" style="width:100%;padding:13px;border:1px solid #ddd;border-radius:10px;margin-bottom:12px">
          <div class="pos-categories" style="display:flex;gap:8px;flex-wrap:wrap;margin-bottom:16px">${categories.map(c=>`<button class="small-btn" data-cat="${safe(c)}" aria-pressed="${category===c}">${safe(c)}</button>`).join('')}</div>
          <div class="item-grid" id="posProducts">${visible.map(x=>`<article class="data-card" data-product="${x.id}" data-name="${safe(x.name.toLowerCase())}"><span class="category">${safe(x.category)}</span><h4>${safe(x.name)}</h4><p>${safe(x.description || '')}</p><b>${money(x.price)}</b><div class="card-actions"><button class="small-btn" data-add="${x.id}">+ Add</button></div></article>`).join('') || '<div class="empty">No available menu items. Add items in Menu management first.</div>'}</div>
        </section>
        <aside class="data-card" style="position:sticky;top:16px"><h3>Current bill</h3><div id="posCart">${cart.map(x=>`<div style="display:flex;justify-content:space-between;gap:10px;padding:10px 0;border-bottom:1px solid #eee"><div><b>${safe(x.name)}</b><div>${money(x.price)} each</div><button class="small-btn" data-minus="${x.id}">−</button> <b>${x.quantity}</b> <button class="small-btn" data-plus="${x.id}">+</button></div><b>${money(x.price*x.quantity)}</b></div>`).join('') || '<p class="empty">Your cart is empty.</p>'}</div>
          <label style="display:block;margin:14px 0 6px">Discount amount (₹)<input id="posDiscount" type="number" min="0" step="0.01" value="${discount}" style="width:100%;padding:10px;margin-top:5px"></label>
          <div style="display:grid;gap:7px;margin:14px 0"><div style="display:flex;justify-content:space-between"><span>Subtotal</span><b>${money(t.subtotal)}</b></div><div style="display:flex;justify-content:space-between"><span>Discount</span><b>−${money(t.discountAmount)}</b></div><div style="display:flex;justify-content:space-between"><span>Tax preview (5%)</span><b>${money(t.tax)}</b></div><div style="display:flex;justify-content:space-between;font-size:1.15em"><b>Total</b><b>${money(t.total)}</b></div></div>
          <label style="display:block;margin-bottom:12px">Payment method<select id="posPayment" style="width:100%;padding:11px;margin-top:5px"><option>Cash</option><option>UPI</option></select></label>
          <p class="empty">Checkout is not enabled in this starter. The backend needs a secure counter-order endpoint and payment fields before orders can be saved.</p>
          <button class="primary" id="posPrint" ${cart.length?'':'disabled'}>Print bill preview</button>
          <button class="small-btn" id="posClear" style="margin-left:8px" ${cart.length?'':'disabled'}>Clear cart</button>
        </aside>
      </div>`;
    root.querySelectorAll('[data-add]').forEach(b=>b.onclick=()=>{const p=items.find(x=>x.id==b.dataset.add);const found=cart.find(x=>x.id===p.id);if(found)found.quantity++;else cart.push({...p,quantity:1});render();});
    root.querySelectorAll('[data-plus]').forEach(b=>b.onclick=()=>{const x=cart.find(i=>i.id==b.dataset.plus);x.quantity++;render();});
    root.querySelectorAll('[data-minus]').forEach(b=>b.onclick=()=>{const x=cart.find(i=>i.id==b.dataset.minus);x.quantity--;if(x.quantity<1)cart=cart.filter(i=>i.id!==x.id);render();});
    root.querySelectorAll('[data-cat]').forEach(b=>b.onclick=()=>{category=b.dataset.cat;render();});
    $('posSearch').oninput=e=>{const q=e.target.value.toLowerCase();root.querySelectorAll('[data-product]').forEach(el=>el.style.display=el.dataset.name.includes(q)?'':'none');};
    $('posDiscount').onchange=e=>{discount=Math.max(0,Number(e.target.value)||0);render();};
    $('posClear').onclick=()=>{cart=[];discount=0;render();};
    $('posPrint').onclick=()=>{const p=$('posPayment').value;const z=totals();const w=window.open('','_blank','width=420,height=650');if(!w){alert('Allow pop-ups to print the bill preview.');return;}w.document.write(`<html><head><title>CafeOS Bill Preview</title><style>body{font:14px Arial;padding:24px}h2{text-align:center}hr{border:0;border-top:1px dashed #888}table{width:100%;border-collapse:collapse}td{padding:7px 0}</style></head><body><h2>CafeOS</h2><p>Bill preview · ${new Date().toLocaleString()}</p><hr><table>${cart.map(x=>`<tr><td>${safe(x.name)} × ${x.quantity}</td><td style="text-align:right">${money(x.price*x.quantity)}</td></tr>`).join('')}</table><hr><p>Subtotal: ${money(z.subtotal)}</p><p>Discount: ${money(z.discountAmount)}</p><p>Tax preview (5%): ${money(z.tax)}</p><h3>Total: ${money(z.total)}</h3><p>Selected method: ${p}</p><small>Preview only — no payment has been processed and no order has been saved.</small><script>window.onload=()=>window.print()</script></body></html>`);w.document.close();};
  }
  render();
}
